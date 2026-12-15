"""Create portable matched-frame review sheets from decoded Moving Pictures films."""

from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
import hashlib
import json
import logging
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageStat
import imageio_ffmpeg as ff

from atlas import FPS, SECONDS, frame_ids, prompt


def decoded(movie, ids):
    """Keep the actual encoded frames, including opening type and compression."""
    stream = ff.read_frames(str(movie), input_params=["-threads","1"],
                            output_params=["-threads","1","-vf","scale=480:270"])
    try:
        meta = next(stream)
        w,h = meta["source_size"]
        if (meta["fps"] != FPS or w*9 != h*16 or abs(meta["duration"]-SECONDS) > .06
                or not meta.get("audio_codec")):
            raise ValueError(f"{movie.name} must have sound, 16:9 picture, 24 fps and six seconds")
        frames, sequence = {}, set()
        count = 0
        for n, raw in enumerate(stream):
            count += 1
            sequence.add(hash(raw))
            if n in ids:
                frames[n] = Image.frombytes("RGB",(480,270),raw)
        if count != FPS*SECONDS or len(frames) != len(ids) or len(sequence) < 2:
            raise ValueError(f"Incomplete or still film {movie}")
    finally:
        stream.close()
    # Test decoded audio separately. Compare the content, not the MP4 containers.
    pcm = subprocess.check_output([ff.get_ffmpeg_exe(),"-v","error","-xerror","-i",str(movie),
                                   "-vn","-ac","2","-ar","24000","-f","s16le","-"])
    if abs(len(pcm)/96000-SECONDS)>.06 or not any(pcm):
        raise ValueError(f"Silent or truncated audio track in {movie.name}")
    return [frames[i] for i in ids], hashlib.sha256(pcm).hexdigest()


def paired_movie(previous, current, target):
    """Combine by frame number. Use one audio track to avoid phasing."""
    layout = ("[0:v]setpts=N/(24*TB),scale=640:360,setsar=1,pad=656:360:0:0:0x1d1c19[left];"
              "[1:v]setpts=N/(24*TB),scale=640:360,setsar=1[right];"
              "[left][right]hstack=inputs=2:shortest=1[pair]")
    target.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder)/"paired.mp4"
        cmd = [ff.get_ffmpeg_exe(), "-v","error","-nostdin","-xerror",
               "-threads","1","-i",str(previous),"-threads","1","-i",str(current),
               "-filter_complex_threads","1","-filter_complex",layout,
               "-map","[pair]","-map","1:a:0","-c:v","libx264","-crf","19",
               "-threads","2","-preset","veryfast","-pix_fmt","yuv420p",
               "-c:a","aac","-b:a","144k","-movflags","+faststart",str(temp)]
        subprocess.run(cmd,check=True)
        if ff.count_frames_and_secs(str(temp))[0] != FPS*SECONDS:
            raise ValueError(f"Incomplete paired movie for {current}")
        temp.replace(target)


def inspect(job):
    key, item, lang, films, before, out, pairs = job
    path = Path(lang)/f"{key}.mp4"
    ids = frame_ids(item)
    now, sound = decoded(films/path, ids)
    report = {"id":key, "lang":lang, "frames":ids, "audio_sha256":sound}
    rows = [now]
    if before:
        old, original = decoded(before/path, ids)
        rows.insert(0, old)
        report["same_audio"] = original == sound
        report["mean_channel_change"] = [
            round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3, 4)
            for a,b in zip(old,now)
        ]
        if pairs:
            paired_movie(before/path, films/path, out/"pairs"/path)
            report["pair"] = (Path("pairs")/path).as_posix()
            poster = Image.new("RGB",(972,270),"#1d1c19")
            poster.paste(old[1],(0,0))
            poster.paste(now[1],(492,0))
            poster.save((out/"pairs"/path).with_suffix(".jpg"),quality=90)
    sheet = Image.new("RGB",(1440,270*len(rows)))
    for y,frames in enumerate(rows):
        for x,image in enumerate(frames):
            sheet.paste(image,(480*x,270*y))
    image_path = out/lang/f"{key}.jpg"
    image_path.parent.mkdir(exist_ok=True)
    sheet.save(image_path,quality=94,subsampling=0)
    return report


def review(items, languages, films, before, out, jobs, pairs=False):
    if pairs and not before:
        raise ValueError("Choose the preceding cut with --before to generate pairs.")
    if pairs and (out/"pairs").resolve() in (films.resolve(), before.resolve()):
        raise ValueError("Use a review folder whose pairs directory is separate from the source films.")
    if before and before.resolve()==films.resolve():
        raise ValueError("Choose two different render folders or omit --before.")
    work = [(key,item,lang,films,before,out,pairs) for key,item in items.items() for lang in languages]
    for key,_,lang,*_ in work:
        for folder in (films,before):
            if folder and not (folder/lang/f"{key}.mp4").is_file():
                raise FileNotFoundError(folder/lang/f"{key}.mp4")
    # Scaling is intentional. Keep all other decoder diagnostics visible.
    logger = logging.getLogger("imageio_ffmpeg")
    def normal_resize(record):
        return not record.getMessage().startswith("The frame size for reading ")
    logger.addFilter(normal_resize)
    try:
        with ThreadPoolExecutor(jobs) as pool:
            checks = list(pool.map(inspect, work))
    finally:
        logger.removeFilter(normal_resize)
    for key in items:
        match = [r for r in checks if r["id"]==key]
        if len(match)==2 and match[0]["audio_sha256"]!=match[1]["audio_sha256"]:
            print(f"{key} audio differs by language",file=sys.stderr)
    (out/"checks.json").write_text(json.dumps(checks,indent=2)+"\n","utf8")
    pages = []
    for lang in languages:
        j = int(lang=="en")
        title = ("流动画册 · 逐镜对照","Moving Pictures · Frame review")[j]
        note = ("上排为旧版，下排为新版。点击图片查看大图。","Previous cut above, current cut below. Open a board to enlarge it.")[j]
        if not before:
            note = ("每部短片按动作节奏选取三帧。","Three frames from each finished film.")[j]
        links = " ".join(f'<a href="#{k}">{k}</a>' for k in items)
        other = '<a href="en.html">English</a>' if lang=="zh" else '<a href="zh.html">中文</a>'
        page = [f'<!doctype html><html lang="{lang}"><meta charset="utf-8">',
                '<meta name="viewport" content="width=device-width,initial-scale=1">',
                f'<title>{title}</title>',
                """<style>
                body{margin:auto;max-width:1260px;padding:3vw;background:#faf8f2;color:#25211e;font:16px/1.65 system-ui}
                h1,h2{font-family:Georgia,"Songti SC",serif;margin:0}
                a{color:#ad4124} nav a{display:inline-block;padding:.2em .5em}
                section{padding:24px 0; border-top:1px solid #d6d1c9}img{width:100%;display:block}
                b{float:right}nav{margin:20px 0}.times{display:flex;justify-content:space-around;background:#232120;color:white}
                pre{font:inherit;white-space:pre-wrap;max-width:62em}
                video{display:block;width:100%;aspect-ratio:18/5;background:#1d1c19}
                .sides{display:grid;grid-template-columns:1fr 1fr;text-align:center;margin-top:1em}
                .sides span+span{color:#ad4124}
                button{font:inherit;cursor:pointer;background:none;border:1px solid #b9ad99;border-radius:7px;padding:.15em .8em}
                button[aria-pressed=true]{background:#25211e;color:white}
                .play{display:flex;align-items:center;gap:1em;flex-wrap:wrap;margin-top:8px}
                </style><body id="top">""",
                f'<b>{other if len(languages)==2 else ""}</b><h1>{title}</h1><p>{note}</p><nav>{links}</nav>']
        for r in checks:
            if r["lang"]!=lang:
                continue
            k = r["id"]
            item = items[k]
            caption = escape(k+" · "+item["title"][j])
            times = "".join(f"<span>{n/FPS:.2f} s</span>" for n in r["frames"])
            photo = f"{lang}/{k}.jpg"
            page.append(f'<section id="{k}"><b><a href="#top">↑</a></b><h2>{caption}</h2>')
            page.append(f'<p>{escape(item["polish"][j])}</p><div class="times">{times}</div>')
            page.append(f'<a href="{photo}"><img src="{photo}" loading="lazy" alt="{caption}"></a>')
            if "pair" in r:
                left, right, slow, get = (
                    ("左 · 上一版","右 · 精修版","半速循环","下载对比视频"),
                    ("Left · Previous","Right · Revised","Loop at ½×","Download pair"))[j]
                movie = escape(r["pair"])
                page.append(f'<div class="sides"><span>{left}</span><span>{right}</span></div>')
                poster = escape(Path(r["pair"]).with_suffix(".jpg").as_posix())
                page.append(f'<video controls playsinline preload="none" poster="{poster}" src="{movie}" aria-label="{caption}"></video>')
                page.append(f'<div class="play"><button type="button" aria-pressed="false">{slow}</button>'
                            f'<a href="{movie}" download>{get}</a></div>')
            if before and not r["same_audio"]:
                page.append(("<p>两版音轨有差异，请试听。</p>","<p>Audio changed. Check by ear.</p>")[j])
            details = ("精修提示词","Polish prompt")[j]
            page.append(f'<details><summary>{details}</summary><pre>{escape(prompt(item,lang,"polish"))}</pre></details></section>')
        if pairs:
            page.append("""<script>
            for (const button of document.querySelectorAll('.play button')) {
              const v = button.parentElement.previousElementSibling;
              v.onplay = () => document.querySelectorAll('video').forEach(x => { if(x!==v) x.pause() });
              button.onclick = () => {
                v.loop = !v.loop;
                v.playbackRate = v.loop ? 0.5 : 1;
                button.setAttribute('aria-pressed',String(v.loop));
                if(v.paused) v.play().catch(()=>{});
              };
            }
            </script>""")
        page.append("</body></html>")
        doc = "\n".join(page)
        (out/f"{lang}.html").write_text(doc,"utf8")
        pages.append(doc)
    (out/"index.html").write_text(pages[0],"utf8")
    print(f"{len(checks)} boards · {out/'index.html'}")
