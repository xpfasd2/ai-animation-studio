"""Render any of the 31 curated soda films with local narration and synthesized music."""

from pathlib import Path
import argparse
import importlib
import json
import os
import subprocess as sp
import sys
import tempfile
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from finishing import focus, handoff, rise, emphasis
from voice import FF
from narrate import cues
from ensemble import read, store

ASSETS = Path(__file__).resolve().parents[1] / "assets"
sys.path.insert(0, str(ASSETS / "stylebook"))
from font_paths import font_path

TIMES = [0, 3.5, 7.5, 10, 14, 19, 23, 27, 30]
FACES = json.loads((ASSETS / "subtitles.json").read_text("utf8"))
MODULES = "aaabbbccddeeefffgghhiiijjjkkll"


def score(n):
    if n > 20:
        from ensemble3 import score as song
    else:
        from ensemble import score as song
    return song(n)


def mix(n, lang):
    speech = read(ASSETS / "audio" / f"{lang}.wav")
    return speech + score(n)


@lru_cache(128)
def caption(n, lang, s):
    face, size, color, edge, w = FACES[n]
    lines = [s.rstrip("，。")]
    if lang == "en":
        face = "georgiab.ttf" if n in (2, 10, 13, 14, 16, 18, 21, 22, 23, 29) else "arialbd.ttf"
        size = 54
        advance = ImageFont.truetype(font_path(face), size).getlength
        if advance(s) > 976 and " " in s:

            def cost(i):
                left, right = s[:i], s[i + 1 :]
                split = (left.split()[-1] + " " + right.split()[0]).lower()
                penalty = 950 if split in {"dew point,", "humid air.", "water vapor"} else 0
                if left.split()[-1].lower() in {"a", "the", "in", "to", "of"}:
                    penalty += 140
                return penalty + abs(advance(left) - advance(right))

            cut = min((i for i, c in enumerate(s) if c == " "), key=cost)
            lines = [s[:cut], s[cut + 1 :]]
    while True:
        font = ImageFont.truetype(font_path(face), size)
        if max(font.getlength(x) for x in lines) < 985:
            break
        size -= 1
    plate = Image.new("RGBA", (1040, 180))
    d = ImageDraw.Draw(plate)
    for j, part in enumerate(lines):
        d.text(
            (520, 88 + (j - (len(lines) - 1) * 0.5) * (size + 6)),
            part,
            font=font,
            anchor="mm",
            fill=color,
            stroke_width=w,
            stroke_fill=edge,
        )
        emphasis(d, part, 520, 88 + (j - (len(lines) - 1) * 0.5) * (size + 6), font, n)
    return plate.crop(plate.getbbox())


def render(n, lang, directory, draft=False, clean=False):
    os.environ["PIXEL_LANG"] = lang
    dest = Path(directory) / lang
    dest.mkdir(parents=True, exist_ok=True)
    stem = dest / f"{n:02}"
    print("start", lang, n, flush=True)
    if n == 0:
        from studio import produce

        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            tmp = Path(tmp)
            produce(
                ASSETS / "soda", tmp, "demo", draft, 24, clean, "en.json" if lang == "en" else "plan.json"
            )
            Image.open(tmp / "cover.png").save(stem.with_suffix(".jpg"), quality=94)
            (tmp / "preview.jpg").replace(dest / "00-preview.jpg")
            if not draft:
                (tmp / "film.mp4").replace(stem.with_suffix(".mp4"))
        print("saved", lang, n, flush=True)
        return
    module = importlib.import_module("art_" + MODULES[n - 1])
    sub = list(cues(ASSETS / "audio" / f"{lang}.srt")) if not clean else []

    @lru_cache(2)
    def last_still(idx):
        t = TIMES[idx + 1] - 1 / 24
        u = 1 - (1 / 24) / (TIMES[idx + 1] - TIMES[idx])
        return focus(module.draw(n, idx, u, t).convert("RGB"), n, idx, u)

    def frame(t, cover=False):
        j = max(i for i, start in enumerate(TIMES[:-1]) if t >= start)
        u = (t - TIMES[j]) / (TIMES[j + 1] - TIMES[j])
        pic = module.draw(n, j, u, t)
        if pic.size != (1080, 1920):
            raise ValueError(pic.size)
        if pic.mode != "RGB":
            pic = pic.convert("RGB")
        if not cover:
            pic = focus(pic, n, j, u)
            local = t - TIMES[j]
            if j in (3, 6) and local < 0.375:
                pic = handoff(pic, last_still(j - 1), n, j, local)
            for a, b, text in sub:
                if a <= t < b:
                    tile = caption(n, lang, text)
                    pic.paste(tile, ((1080 - tile.width) // 2, 1620 - tile.height // 2 + rise(t - a)), tile)
                    break
        return pic

    frame(1.35, True).save(stem.with_suffix(".jpg"), quality=95, subsampling=0)
    sheet = Image.new("RGB", (1080, 960))
    for i, t in enumerate([1.86, 6.78, 8.75, 12.6, 18.26, 21.13, 25.65, 28.5]):
        sheet.paste(frame(t).resize((270, 480), Image.Resampling.LANCZOS), (270 * (i % 4), 480 * (i // 4)))
    sheet.save(dest / f"{n:02}-preview.jpg", quality=93)
    if draft:
        return
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        wav = store(Path(tmp) / "mix.wav", mix(n, lang))
        mp4 = Path(tmp) / "movie.mp4"
        cmd = [
            FF,
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            "24",
            "-i",
            "-",
            "-i",
            str(wav),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-threads",
            "3",
            "-filter_threads",
            "1",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(mp4),
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as writer:
            try:
                for f in range(720):
                    writer.stdin.write(frame(f / 24).tobytes())
            finally:
                writer.stdin.close()
            if writer.wait():
                raise RuntimeError(f"Encoder failed on style {n}")
        mp4.replace(stem.with_suffix(".mp4"))
    print("saved", lang, n, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("ids", type=int, nargs="+", choices=range(31))
    p.add_argument("--lang", choices=["zh", "en", "both"], default="both")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--draft", action="store_true")
    p.add_argument("--clean", action="store_true")
    opts = p.parse_args()
    for lang in ["zh", "en"] if opts.lang == "both" else [opts.lang]:
        # Art modules cache language-dependent glyphs. Use separate workers per language.
        with ProcessPoolExecutor(max_workers=opts.jobs) as pool:
            tasks = [
                pool.submit(render, n, lang, opts.out.resolve(), opts.draft, opts.clean)
                for n in dict.fromkeys(opts.ids)
            ]
            for task in tasks:
                task.result()


if __name__ == "__main__":
    main()
