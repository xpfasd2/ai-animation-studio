"""Build Moonbound's bilingual reels, posters, gallery encodes and verification reports."""

import hashlib
import json
import subprocess
import sys
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/night"
SKILL = ROOT / "skills/pixel-explainer"
sys.path.insert(0, str(SKILL / "assets/nightshift"))
sys.path.insert(0, str(SKILL / "assets/stylebook"))
from font_paths import font_path
from render import TITLES

FF = imageio_ffmpeg.get_ffmpeg_exe()
KEYS = [str(i) for i in range(31, 40)]
LOCALES = ["zh", "en"]
BASE = [
    FF,
    "-hide_banner",
    "-y",
    "-v",
    "error",
    "-xerror",
    "-filter_threads",
    "1",
    "-filter_complex_threads",
    "1",
]
COLORS = "-pix_fmt yuv420p -color_primaries bt709 -colorspace bt709 -color_trc bt709".split()


def typeface(lang, size):
    return ImageFont.truetype(font_path("msyhbd.ttc" if lang == "zh" else "arialbd.ttf"), size)


def covers(out):

    chart = Image.new("RGB", (1216, 2266), "#101323")
    pen = ImageDraw.Draw(chart)
    pen.text((35, 65), "MOONBOUND    /    奔月计划", font=typeface("zh", 52), anchor="lm", fill="#fff5dd")
    pen.text((1180, 70), "31 — 39", font=typeface("en", 34), anchor="rm", fill="#ffb363")
    for lang in LOCALES:
        (SITE / lang).mkdir(exist_ok=True, parents=True)
        small = Image.new("RGB", (1080, 1920), "#0a0b11")
        for i, key in enumerate(KEYS):
            img = Image.open(out / lang / f"{key}.jpg").convert("RGB")
            img.resize((540, 960), Image.Resampling.LANCZOS).save(SITE / lang / f"{key}.jpg", quality=88)
            thumb = img.resize((360, 640), Image.Resampling.LANCZOS)
            small.paste(thumb, (360 * (i % 3), 640 * (i // 3)))
            if lang == "zh":
                x, y = 35 + 391 * (i % 3), 129 + 701 * (i // 3)
                chart.paste(thumb, (x, y))
                cn, en = TITLES[i]
                pen.text((x, y + 665), key, font=typeface("en", 24), fill="#ffb363", anchor="lm")
                pen.text((x + 41, y + 664), cn, font=typeface("zh", 24), fill="#fff5dd", anchor="lm")
                pen.text((x + 360, y + 665), en, font=typeface("en", 19), fill="#bfcbe2", anchor="rm")
        small.save(out / lang / "reel.jpg", quality=92)
        small.resize((540, 960), Image.Resampling.LANCZOS).save(SITE / lang / "reel.jpg", quality=89)

    chart.save(SITE / "styles.jpg", quality=92, subsampling=0)
    chart.save(out / "styles.jpg", quality=92, subsampling=0)
    chart.resize((912, 1700), Image.Resampling.LANCZOS).save(SKILL / "references/moonbound.jpg", quality=90)


def reel(out, lang):
    """Use successive four-second intervals, preserving all six trials on the same clock."""
    folder = out / lang
    name = folder / "reel.tmp.mp4"
    with TemporaryDirectory() as td:
        inputs = []
        filters = []
        parts = []
        for i, key in enumerate(KEYS):
            path = Path(td) / f"{key}.png"
            plate = Image.new("RGBA", (1080, 118))
            pen = ImageDraw.Draw(plate)
            label = TITLES[i][int(lang == "en")]
            f = typeface(lang, 46)
            left = int(540 - (f.getlength(label) + 122) * 0.5)
            pen.rounded_rectangle((left - 28, 3, 1108 - left, 114), radius=18, fill=(6, 9, 24, 229))
            # Each number shares its ink with a mark on the nine-stop path.
            accent = (
                "#ffd57c",
                "#75ffbb",
                "#ffbd73",
                "#b4ecff",
                "#e5bc89",
                "#ffab64",
                "#73eef9",
                "#b4f68c",
                "#dabdff",
            )[i]
            pen.text((left, 54), key, font=typeface("en", 45), anchor="lm", fill=accent)
            for step in range(len(KEYS)):
                px = 540 + (step - 4) * 23
                if step == i:
                    pen.polygon([(px, 85), (px + 6, 92), (px, 99), (px - 6, 92)], fill=accent)
                else:
                    pen.line((px - 5, 92, px + 5, 92), fill=accent if step < i else "#666878", width=3)
            pen.line((left + 82, 29, left + 82, 73), fill=accent, width=2)
            pen.text((left + 122, 52), label, font=f, anchor="lm", fill="white")
            plate.save(path)
            inputs += [
                "-ss",
                str(4 * i),
                "-t",
                "4",
                "-threads",
                "1",
                "-i",
                str(folder / f"{key}.mp4"),
                "-i",
                str(path),
            ]
            filters.append(
                f"[{i * 2}:v][{i * 2 + 1}:v]overlay=0:1640+14*max(0\\,1-t/0.24)*max(0\\,1-t/0.24),trim=end_frame=120,setpts=PTS-STARTPTS[v{i}]"
            )
            parts.append(f"[v{i}]")
        filters.append("".join(parts) + "concat=n=9:v=1:a=0[v]")
        cmd = [
            *BASE,
            *inputs,
            "-i",
            str(folder / "31.mp4"),
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[v]",
            "-map",
            "18:a",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-g",
            "60",
            "-threads",
            "3",
            *COLORS,
            "-movflags",
            "+faststart",
            "-c:a",
            "copy",
            "-t",
            "36",
            str(name),
        ]
        subprocess.run(cmd, check=True)
    name.replace(folder / "reel.mp4")


def web(master, dest):
    dest.parent.mkdir(exist_ok=True, parents=True)
    tmp = dest.with_suffix(".tmp.mp4")
    cmd = [
        *BASE,
        "-threads",
        "2",
        "-i",
        str(master),
        "-vf",
        "scale=720:1280:flags=lanczos,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-g",
        "60",
        "-threads",
        "2",
        "-maxrate",
        "2600k",
        "-bufsize",
        "4M",
        *COLORS,
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    subprocess.run(cmd, check=True)
    tmp.replace(dest)


def check(base, name, width):
    path = base / name
    # Decode every frame with the original time base, and all audio samples.
    with TemporaryDirectory() as td:
        audio = Path(td) / "audio.raw"
        result = subprocess.run(
            [
                *BASE,
                "-threads",
                "2",
                "-i",
                str(path),
                "-map",
                "0:v",
                "-vf",
                "scale=54:96:flags=area",
                "-fps_mode",
                "passthrough",
                "-pix_fmt",
                "gray",
                "-f",
                "rawvideo",
                "-",
                "-map",
                "0:a",
                "-f",
                "s16le",
                str(audio),
            ],
            stdout=subprocess.PIPE,
            check=True,
        )
        frames = np.frombuffer(result.stdout, "u1").reshape((-1, 96, 54))
        samples = np.fromfile(audio, "<i2").reshape(-1, 2).astype(np.float32) / 32768
    header = subprocess.run([FF, "-hide_banner", "-i", str(path)], stderr=subprocess.PIPE).stderr.decode(
        errors="replace"
    )
    height = width * 16 // 9
    dimensions = f"{width}x{height}"
    expected = [dimensions, "30 fps", "44100 Hz", "stereo", "Video: h264", "Audio: aac", "00:00:36.00"]
    if (
        any(label not in header for label in expected)
        or len(frames) != 1080
        or abs(len(samples) / 44100 - 36) > 0.05
    ):
        raise ValueError((path, header, frames.shape, samples.shape))
    rms = np.sqrt(np.mean(samples**2, axis=0))
    motion = np.abs(frames[6:].astype(float) - frames[:-6]).mean((1, 2))
    if (
        rms.min() < 0.015
        or min(frames.std((1, 2))) < 4
        or min(x.mean() for x in np.array_split(motion, 18)) < 0.15
    ):
        raise ValueError(f"Check motion, contrast or audio {path}")
    return {
        "file": name,
        "format": dimensions,
        "frames": 1080,
        "seconds": 36,
        "fps": 30,
        "bytes": path.stat().st_size,
        "rms_db": [round(float(20 * np.log10(v)), 2) for v in rms],
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def run_one(out, name, keep=False):
    if not keep:
        web(out / name, SITE / name)
    hd = check(out, name, 1080)
    stream = check(SITE, name, 720)
    print(name, hd["format"], stream["format"], "OK", flush=True)
    return hd, stream


def reports(out, rows):
    for i, path in enumerate((out / "checks.json", ROOT / "night-checks.json")):
        data = sorted([row[i] for row in rows], key=lambda item: item["file"])
        if len({v["sha256"] for v in data}) != 20:
            raise RuntimeError("Expected 20 unique videos")
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Folder containing the en/ and zh/ 1080p renders")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument(
        "--verify", action="store_true", help="Decode the existing videos without re-encoding"
    )
    args = parser.parse_args()
    if args.out.resolve() == SITE.resolve():
        parser.error("Keep the masters separate from docs/night")
    with ThreadPoolExecutor(max_workers=args.jobs) as workers:
        if not args.verify:
            covers(args.out)
            list(workers.map(lambda lang: reel(args.out, lang), LOCALES))
        files = [f"{lang}/{n}.mp4" for n in [*KEYS, "reel"] for lang in LOCALES]
        reports(args.out, list(workers.map(lambda p: run_one(args.out, p, args.verify), files)))
