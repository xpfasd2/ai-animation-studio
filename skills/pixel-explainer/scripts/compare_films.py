"""Match decoded frames by presentation time and build an offline review."""

import html
import json
import math
import os
import re
import subprocess
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

SIDE = 112
LIMIT = 12
PAGE = 6


def _run(path, *args, cwd=None):
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-y", "-hide_banner", "-nostats",
        "-xerror", "-threads", "1", "-filter_threads", "1", "-protocol_whitelist", "file",
        "-f", "mov", "-i", str(path), "-map", "0:v:0", "-threads", "1",
        "-fps_mode", "passthrough", *args,
    ]
    result = subprocess.run(command, capture_output=True, cwd=cwd)
    log = result.stderr.decode("utf-8", "replace")
    if result.returncode:
        raise RuntimeError(f"Unable to decode {path.name}\n{log[-700:]}")
    return log, result.stdout.decode("ascii", "replace")


def _scan(path, raw):
    # Keep thumbnails on disk. The same pass hashes every compressed audio
    # stream, including films where there are no audio streams to map.
    log, hashes = _run(
        path, "-vf", f"showinfo=checksum=0,scale={SIDE}:{SIDE}:flags=area",
        "-pix_fmt", "rgb24", "-f", "rawvideo", str(raw),
        "-map", "0:v:0", "-map", "0:a?", "-c", "copy", "-f", "streamhash",
        "-hash", "sha256", "-",
    )
    frames = []
    step = None
    for line in log.splitlines():
        if not line.startswith("[Parsed_showinfo_"):
            continue
        base = re.search(r"config in time_base:\s*(\d+)/(\d+)", line)
        if base:
            step = int(base[1]) / int(base[2])
        frame = re.search(r"\bn:\s*\d+\s+pts:\s*(-?\d+).*? s:(\d+)x(\d+)", line)
        if frame and step:
            frames.append(int(frame[1]) * step)
            width, height = int(frame[2]), int(frame[3])
            duration = re.search(r"\bduration:\s*(\d+)", line)
            tail = int(duration[1]) * step if duration else 0
    if not frames or raw.stat().st_size != len(frames) * SIDE * SIDE * 3:
        raise RuntimeError(f"Missing frame timestamps for {path.name}")
    times = [round(x - frames[0], 9) for x in frames]
    if any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError(f"Non-increasing video timestamps in {path.name}")
    if not tail:
        if len(times) > 1:
            tail = times[-1] - times[-2]
        else:
            fps = re.search(r"frame_rate:\s*(\d+)/(\d+)", log)
            if not fps or not int(fps[1]):
                raise ValueError(f"Unknown video duration for {path.name}")
            tail = int(fps[2]) / int(fps[1])
    length = round(times[-1] + tail, 9)
    return times, dict(
        name=path.name, width=width, height=height, frames=len(times), seconds=length,
        average_fps=round(len(times) / length, 6),
        audio_sha256=re.findall(r"(?m)^\d+,a,SHA256=([a-fA-F0-9]{64})", hashes),
    )


def _delta(files, pair):
    frames = []
    size = SIDE * SIDE * 3
    for f, index in zip(files, pair):
        f.seek(index * size)
        frames.append(np.frombuffer(f.read(size), np.uint8).reshape(SIDE, SIDE, 3))
    return np.abs(frames[0].astype(np.int16) - frames[1]).max(axis=2)


def _focus(delta, info):
    # Position an equal-area crop by maximizing the local change integral.
    w, h = info["width"], info["height"]
    span = min(w, h) * SIDE * .46
    dx, dy = max(1, round(span / w)), max(1, round(span / h))
    table = np.pad(delta, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    score = table[dy:, dx:] - table[:-dy, dx:] - table[dy:, :-dx] + table[:-dy, :-dx]
    y, x = np.unravel_index(score.argmax(), score.shape)
    if not score.max():
        y, x = (SIDE - dy) // 2, (SIDE - dx) // 2
    return [round(float(i) / SIDE, 7) for i in (x, y, x + dx, y + dy)]


def _strongest(timeline, end, scores):
    """Find a full 250 ms interval with the largest time-integrated difference."""
    # Changes are piecewise constant. A maximizing window can have either
    # edge on a frame boundary, especially at variable frame rates. Work in
    # integer nanoseconds to keep the right edge exclusive at exact cuts.
    edges = np.rint(np.asarray([*timeline, end]) * 1e9).astype(np.int64)
    width = min(250_000_000, edges[-1])
    starts = np.unique(np.clip(np.r_[edges, edges - width], 0, edges[-1] - width))
    energy = np.r_[0., np.cumsum(np.diff(edges) * scores)]
    areas = np.interp(starts + width, edges, energy) - np.interp(starts, edges, energy)
    start = starts[areas.argmax()]
    stop = start + width
    first = int(edges.searchsorted(start, side="right") - 1)
    last = int(edges.searchsorted(stop))
    peak = first + int(scores[first:last].argmax())
    segment = dict(start=float(start / 1e9), end=float(stop / 1e9))
    segment["peak"] = max(segment["start"], timeline[peak])
    return segment, peak


def _inspect(raw, clocks, info, at):
    # Compare the frame displayed at each presentation event in either film.
    end = min(item["seconds"] for item in info)
    timeline = sorted(t for t in set(clocks[0]).union(clocks[1]) if t < end)
    pairs = [tuple(bisect_right(clock, t) - 1 for clock in clocks) for t in timeline]
    with raw[0].open("rb") as a, raw[1].open("rb") as b:
        scores = np.array([_delta((a, b), pair).mean() for pair in pairs])

        def inspect_time(t):
            pair = pairs[bisect_right(timeline, round(t, 9)) - 1]
            delta = _delta((a, b), pair)
            return dict(
                seconds=t, before_frame=pair[0], after_frame=pair[1],
                before_pts=clocks[0][pair[0]], after_pts=clocks[1][pair[1]],
                mean_delta=round(float(delta.mean()), 6),
                changed_percent=round(float(np.mean(delta >= LIMIT)) * 100, 4),
                crop_xyxy=_focus(delta, info[0]),
            )

        global_peak = segment = None
        peak = len(pairs) // 2
        if scores.max():
            global_peak = inspect_time(timeline[int(scores.argmax())])
            segment, peak = _strongest(timeline, end, scores)
        if at is None:
            at = [timeline[i] for i in sorted({max(0, peak - 3), peak, min(len(pairs) - 1, peak + 3)})]
            if segment:
                at[at.index(timeline[peak])] = segment["peak"]
        samples = [inspect_time(t) for t in at]
    return dict(
        comparison_events=len(timeline), strongest_segment=segment, global_peak=global_peak,
        max_mean_delta=round(float(scores.max()), 6), samples=samples,
        metric=f"Mean largest absolute RGB channel difference per {SIDE}x{SIDE} preview pixel "
               f"on a 0-255 scale. Changed pixels differ by at least {LIMIT}. "
               "Frames start at zero. Crop coordinates are fractions of the frame. "
               "global_peak is the earliest maximum across the film. strongest_segment "
               "maximizes integrated change over 250 ms or the whole film if shorter.",
    )


def _stills(path, frames, work, prefix):
    numbers = sorted(set(frames))
    select = "+".join(f"eq(n\\,{n})" for n in numbers)
    _run(path, "-loglevel", "error", "-vf", "select=" + select,
         "-frames:v", str(len(numbers)), "-c:v", "png", prefix + "%d.png", cwd=work)
    return {n: work / f"{prefix}{i}.png" for i, n in enumerate(numbers, 1)}


@lru_cache(maxsize=12)
def _font(size):
    return ImageFont.load_default(size=size)


def _board(work, samples, stills, name):
    ink, muted, accent = "#F2F3F7", "#ACB7C9", "#A0F3CF"
    board = Image.new("RGB", (1600, 175 + 416 * len(samples)), "#0D131C")
    d = ImageDraw.Draw(board)

    def label(x, y, text, size=22, color=ink):
        d.text((x, y), text, font=_font(size), anchor="lm", fill=color)

    d.rectangle((36, 32, 44, 73), fill=accent)
    label(62, 53, "Frame comparison", 40)
    label(1290, 55, "AI ANIMATION STUDIO", 23, muted)
    for x, title in [(36, "TIMELINE"), (290, "BEFORE"), (553, "AFTER"),
                     (815, "DETAIL   /   BEFORE"), (1203, "DETAIL   /   AFTER")]:
        label(x, 123, title, color=accent if "AFTER" in title else muted)
    for j, sample in enumerate(samples):
        y = 155 + j * 416
        d.line((36, y, 1564, y), fill="#293442", width=2)
        label(36, y + 73, f"{sample['seconds']:.3f} s", 34, accent)
        label(36, y + 127, f"#{sample['before_frame']}   /   #{sample['after_frame']}", 22, muted)
        label(36, y + 244, "CHANGED AREA", 20, muted)
        label(36, y + 292, f"{sample['changed_percent']:.2f}%", 34)
        for i, key in enumerate(("before_frame", "after_frame")):
            with Image.open(stills[i][sample[key]]) as image:
                scale = image.width, image.height
                crop = sample["crop_xyxy"]
                region = tuple(round(scale[k % 2] * v) for k, v in enumerate(crop))
                detail = ImageOps.contain(image.crop(region), (361, 361), Image.Resampling.LANCZOS)
                full = ImageOps.contain(image, (236, 361), Image.Resampling.LANCZOS)
                x = 290 + 263 * i + (236 - full.width) // 2
                top = y + 27 + (361 - full.height) // 2
                board.paste(full, (x, top))
                box = [(x + full.width * crop[k], top + full.height * crop[k + 1]) for k in (0, 2)]
                d.rectangle(box, outline=accent, width=2)
                board.paste(detail, (815 + 388 * i + (361 - detail.width) // 2, y + 27 + (361 - detail.height) // 2))
    board.save(work / name, quality=94, subsampling=0)


def _source(path, out):
    try:
        source = quote(Path(os.path.relpath(path, out)).as_posix(), safe="/")
    except ValueError:  # Windows paths on separate volumes.
        source = path.as_uri()
    return html.escape(source, quote=True)


def _player(paths, out, report, work):
    media = "".join(
        f'<section>{label}<video playsinline muted preload="auto" src="{_source(path, out)}"></video></section>'
        for label, path in zip(("精修前 · Before", "精修后 · After"), paths)
    )
    cues = "".join(
        f'<button data-time="{point["seconds"]}">{point["seconds"]:.3f} s</button>'
        for point in report["samples"]
    )
    sheets = " &nbsp; ".join(
        f'<a href="{name}">对照图 · Sheet {i}</a>' for i, name in enumerate(report["sheets"], 1)
    )
    segment, peak = report["strongest_segment"], report["global_peak"]
    moments = "预览帧一致 · Matching preview frames"
    if segment and peak:
        moments = (
            f'<button id="segment" data-time="{segment["peak"]}">连续变化 · Window '
            f'{segment["start"]:.3f}–{segment["end"]:.3f} s</button>'
            f'<button id="peak" data-time="{peak["seconds"]}">单帧峰值 · Peak '
            f'{peak["seconds"]:.3f} s</button>'
        )
    sound = {True: "音轨一致 · Identical audio", False: "音轨不同 · Audio differs",
             None: "无音轨 · No audio"}[report["audio_same"]]
    end = min(report[k]["seconds"] for k in ("before", "after"))
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>同帧对照 · Frame comparison</title>
<style>
body{margin:2vh auto;width:min(1120px,94vw);background:#0d131c;color:#f2f3f7;font:clamp(13px,2vw,16px) system-ui}
main{display:flex;gap:2%;margin-bottom:1em}section{width:49%;font-weight:600;letter-spacing:.08em}
section+section,output,a{color:#a0f3cf}video{display:block;width:100%;height:58vh;margin-top:.6em;background:#090d14}
button,select{padding:.7em 1em;border-radius:6px;color:inherit;background:#233043;border:none;
font:inherit;margin:.25em .35em .25em 0;cursor:pointer}button:first-of-type{background:#a0f3cf;color:#091721}
input{width:100%;accent-color:#a0f3cf}output{font-variant-numeric:tabular-nums}
aside{margin-top:1em;border-top:1px solid #344151;padding-top:.7em}
aside button:first-of-type{background:#233043;color:#a0f3cf}
small{color:#b0c4d6;display:inline-block}
@media(max-width:600px){video{height:min(47vh,82vw)}button,select{padding:.65em .7em}}
</style><main>""" + media + """</main>
<button id="toggle">播放 · Play</button>
<select id="audio" aria-label="声音 · Sound"><option>静音 · Mute</option><option>原声 · Before</option><option>新版 · After</option></select>
<output id="clock"></output>
<input id="seek" aria-label="Time" type="range" step="any" min="0" max='""" + str(end) + """'>
<nav>""" + cues + """</nav>
<aside>""" + moments + """</aside>
<p>""" + sheets + """ &nbsp; <a href="compare.json">数据 · Metrics</a> &nbsp; <small>""" + sound + """</small></p>
<script>
const [a,b]=document.querySelectorAll('video'), both=[a,b], get=id=>document.getElementById(id);
const toggle=get('toggle'), seek=get('seek'), clock=get('clock');
function stop(){both.forEach(v=>v.pause());toggle.textContent='播放 · Play'}
function jump(t){
  stop();
  both.forEach(v=>v.currentTime=Number(t));
  seek.value=t;
  clock.textContent=Number(t).toFixed(3)+' s';
}
function fail(){stop();clock.textContent='无法播放，请检查原片路径和格式。 Check the video paths and format.'}
toggle.onclick=async()=>{
  if(!a.paused){stop();return}
  if(a.ended||b.ended)jump(0);
  try{await Promise.all(both.map(v=>v.play()));toggle.textContent='暂停 · Pause'}catch{fail()}
};
get('audio').onchange=e=>both.forEach((v,i)=>v.muted=e.target.selectedIndex!==i+1);
seek.oninput=()=>jump(seek.value);
document.querySelectorAll('[data-time]').forEach(el=>el.onclick=()=>jump(el.dataset.time));
both.forEach(v=>{v.onerror=fail;v.onended=stop});
function sync(){
  if(!a.paused){
    seek.value=a.currentTime;
    clock.textContent=a.currentTime.toFixed(3)+' s';
    if(!b.seeking&&Math.abs(a.currentTime-b.currentTime)>.045)b.currentTime=a.currentTime;
  }
  requestAnimationFrame(sync);
}
jump(document.querySelector('[data-time]').dataset.time);
sync();
</script></html>"""
    (work / "compare.html").write_text(page, encoding="utf-8")


def compare(before: Path, after: Path, out: Path, at=None) -> Path:
    """Review two local MP4s at the supplied seconds, or around the strongest change."""
    paths = [Path(p).resolve(strict=True) for p in (before, after)]
    for path in paths:
        if not path.is_file() or path.suffix.lower() != ".mp4":
            raise ValueError(f"Expected a local MP4 file: {path.name}")
    if at is not None:
        if isinstance(at, (str, bytes)):
            raise ValueError("Expected a list of times in seconds")
        try:
            at = [float(t) for t in at]
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError("Expected a list of times in seconds") from error
        if not at or not all(math.isfinite(t) and t >= 0 for t in at):
            raise ValueError("Provide at least one finite, nonnegative time in seconds")
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        raw = [work / f"{i}.rgb" for i in (0, 1)]
        clocks, info = zip(*(_scan(path, data) for path, data in zip(paths, raw)))
        left, right = info
        end = min(left["seconds"], right["seconds"])
        if abs(left["seconds"] - right["seconds"]) > .001:
            raise ValueError(f'Video durations differ ({left["seconds"]} s and {right["seconds"]} s)')
        if at and max(at) >= end:
            raise ValueError(f"Review times must be less than {end:g} seconds")
        report = _inspect(raw, clocks, info, at)
        identical = left["audio_sha256"] == right["audio_sha256"]
        report.update(
            before=left,
            after=right,
            audio_same=identical if left["audio_sha256"] or right["audio_sha256"] else None,
        )
        for path in raw:
            path.unlink()
        samples = report["samples"]
        stills = [
            _stills(path, (pt[key] for pt in samples), work, str(i) + "-")
            for i, (path, key) in enumerate(zip(paths, ("before_frame", "after_frame")))
        ]
        sheets = []
        for first in range(0, len(samples), PAGE):
            name = "compare.jpg" if first == 0 else f"compare-{1 + first // PAGE}.jpg"
            _board(work, samples[first:first + PAGE], stills, name)
            sheets.append(name)
        report["sheets"] = sheets
        _player(paths, out, report, work)
        (work / "compare.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        for name in [*sheets, "compare.html", "compare.json"]:
            (work / name).replace(out / name)
    return out / "compare.json"
