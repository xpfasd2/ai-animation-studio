"""Render one or both language editions with a shared animated background."""

import subprocess
import sys
import time
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
import skia as s
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stylebook"))
import story
from font_paths import font_path
from ink import alpha, paint, rect, smooth

TITLES = [
    ("月夜火柴人", "Moonlit Sticks"),
    ("磷光雷达", "Phosphor Radar"),
    ("朱金漆鲤", "Gilded Koi"),
    ("粉雪绘本", "Pastel Ascent"),
    ("铜版飞艇", "Etched Airship"),
    ("航空海报", "Air Rally"),
    ("透视飞鲼", "X-Ray Manta"),
    ("新艺术花庭", "Art Nouveau"),
    ("星盘列车", "Astral Express"),
]
NAMES = {"zh": ("实践派", "完美派"), "en": ("Doer", "Perfectionist")}


@lru_cache(64)
def font(lang, size):
    face = s.Typeface.MakeFromFile(font_path("msyhbd.ttc" if lang == "zh" else "arialbd.ttf"))
    if not face:
        raise RuntimeError("Cannot open font")
    f = s.Font(face, size)
    if 0 in f.textToGlyphs("实践派完美派第六次，抵达。" if lang == "zh" else "Doer"):
        raise RuntimeError("Install a supported font such as Noto Sans CJK SC")
    f.setSubpixel(True)
    return f


def stamp(buf, tags, n, t, lang):
    sf = s.Surface(
        buf, colorType=s.ColorType.kBGRA_8888_ColorType, alphaType=s.AlphaType.kPremul_AlphaType
    )
    c = sf.getCanvas()
    c.scale(buf.shape[1] / 540, buf.shape[1] / 540)
    zh = lang == "zh"
    for i, x, y in tags:
        label = NAMES[lang][i]
        f = font(lang, 20 if zh else (16 if i else 18))
        width = f.measureText(label)
        w = max(width + 21, 72)
        x = min(535 - w / 2, max(5 + w / 2, x))
        bg, fg, r, edge = [
            (0xC0080910, 0xFFFFFFFF, 2, None),
            (0xED001613, 0xFF95FFD0, 0, 0xFF2DFA92),
            (0xF782100F, 0xFFFFEBAD, 3, 0xFFECB467),
            (0xFFFDF4EC, 0xFF1B455E, 16, 0xFF88ACBD),
            (0xFFEDCF9E, 0xFF331B18, 1, 0xFF502F21),
            (0xFF103443, 0xFFFFEDBF, 0, None),
            (0xE3061939, 0xFFC3FFFB, 15, 0xFF68F5FF),
            (0xFF13372A, 0xFFFFE9B9, 11, 0xFFECCE89),
            (0xF51F1644, 0xFFFFEABA, 4, 0xFFDFB56E),
        ][n - 31]
        if n == 36:
            c.save()
            c.translate(x, y)
            c.skew(-0.23, 0)
            rect(c, -w * 0.5, -16, w, 32, bg)
            rect(c, -w * 0.5, -16, 5, 32, 0xFFF15631)
            c.restore()
        else:
            rect(c, x - w / 2, y - 16, w, 32, bg, r)
            if edge:
                rect(c, x - w / 2 + 2, y - 14, w - 4, 28, edge, r, 1.25)
        c.drawString(label, x - width / 2, y + (7 if zh else 6), f, paint(fg))
    if t >= 34.5:
        a = smooth(34.5, 34.78, t)
        line = "第六次，抵达。" if zh else "Six tries. Made it."
        f = font(lang, 24)
        width = f.measureText(line)
        y = 792 + 12 * (1 - a)
        rect(c, 270 - width * 0.5 - 22, y - 38, width + 44, 55, alpha(0xFF050611, 0.64 * a), 9)
        c.drawString(line, 270 - width * 0.5, y, f, paint(alpha(0xFFF8FAFC, a)))
    return buf


def picture(buf):
    h, w, _ = buf.shape
    return Image.frombytes("RGB", (w, h), buf, "raw", "BGRX")


def still(n, t=28.18, lang="zh", width=720):
    buf, tags = story.image(n, t, width)
    return picture(stamp(buf, tags, n, t, lang))


COVERS = [30.55, 30.77, 30.83, 30.69, 30.76, 30.84, 30.84, 30.62, 30.83]


def video_args():
    return "-v error -stats_period 60 -y -filter_threads 1".split()


def mp4():
    return (
        "-map 0:v -map 1:a -vf scale=out_color_matrix=bt709,format=yuv420p "
        "-c:v libx264 -preset veryfast -crf 16 -threads 2 -g 60 -colorspace bt709 -color_trc bt709 "
        "-color_primaries bt709 -c:a aac -b:a 192k -movflags +faststart -t 36"
    ).split()


def render(task):
    n, args = task
    start = time.monotonic()
    base = args.out
    langs = ["zh", "en"] if args.lang == "both" else [args.lang]
    for lang in langs:
        (base / lang).mkdir(parents=True, exist_ok=True)
        font(lang, 20)
        still(n, COVERS[n - 31], lang, 720 if args.draft else 1080).save(
            base / lang / f"{n}.jpg", quality=94, subsampling=0
        )
        if args.draft:
            strip = Image.new("RGB", (360 * 5, 640 * 2))
            for idx, t in enumerate([1.45, 3.12, 6.25, 8.63, 13.22, 20.68, 27.29, 29.89, 32.45, 35.49]):
                strip.paste(still(n, t, lang, 360), ((idx % 5) * 360, (idx // 5) * 640))
            strip.save(base / lang / f"{n}-board.jpg", quality=91)
    if args.draft or args.covers:
        return
    music = args.music or base / "scores"
    music.mkdir(parents=True, exist_ok=True)
    wav = music / f"{n}.wav"
    if not args.music or not wav.is_file():
        import beats

        beats.write(music, n)
    encoders = {}
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    try:
        for lang in langs:
            path = base / lang / f"{n}.tmp.mp4"
            cmd = [
                ffmpeg,
                *video_args(),
                *"-f rawvideo -pix_fmt bgra -s 1080x1920 -r 30 -i - -i".split(),
                str(wav),
                *mp4(),
                str(path),
            ]
            encoders[lang] = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for frame in range(1080):
            t = frame / 30
            buf, tags = story.image(n, t)
            for i, (lang, proc) in enumerate(encoders.items()):
                canvas = buf.copy() if i + 1 < len(langs) and (tags or t >= 34.5) else buf
                stamp(canvas, tags, n, t, lang)
                proc.stdin.write(memoryview(canvas))
            if (frame + 1) % 180 == 0:
                print(f"{n}  {frame + 1:4}/1080   {time.monotonic() - start:.1f}s", flush=True)
        for lang, proc in encoders.items():
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f"Encoder failed for {lang}/{n}")
            (base / lang / f"{n}.tmp.mp4").replace(base / lang / f"{n}.mp4")
    finally:
        for proc in encoders.values():
            if proc.poll() is None:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("ids", nargs="*", type=int, help="31–39. Defaults to all nine.")
    ap.add_argument("--lang", choices=["zh", "en", "both"], default="both")
    ap.add_argument("--draft", action="store_true", help="Posters and ten-frame storyboards only")
    ap.add_argument("--covers", action="store_true", help="Just the posters")
    ap.add_argument("--jobs", type=int, default=1, help="Number of films to render at once")
    ap.add_argument("--music", type=Path, help="Reuse 36-second WAVs named 31.wav etc. in this directory")
    args = ap.parse_args()
    ids = list(dict.fromkeys(args.ids or range(31, 40)))
    if args.jobs < 1 or not all(31 <= n <= 39 for n in ids):
        ap.error("Use at least one job and IDs 31 through 39")
    jobs = [(n, args) for n in ids]
    if args.jobs == 1:
        for job in jobs:
            render(job)
    else:
        with ProcessPoolExecutor(max_workers=min(args.jobs, len(jobs))) as pool:
            list(pool.map(render, jobs))
