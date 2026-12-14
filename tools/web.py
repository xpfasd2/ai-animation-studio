"""Prepare or check the bilingual gallery. Use a separate directory for the HD masters."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp
import argparse
import hashlib
import json
import shutil
from PIL import Image
import imageio_ffmpeg
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = ROOT / "skills/pixel-explainer/assets"
FF = imageio_ffmpeg.get_ffmpeg_exe()
CATALOG = json.loads((ASSETS / "styles.json").read_text(encoding="utf8"))
IDS = [row["id"] for row in CATALOG]
LANGS = ("zh", "en")


def transcode(source, lang, style):
    target = DOCS / lang
    target.mkdir(parents=True, exist_ok=True)
    cover = source / lang / (style + ".jpg")
    movie = source / lang / (style + ".mp4")
    output = target / movie.name
    if movie.resolve() == output.resolve():
        raise ValueError("Supply a separate HD input directory.")
    if cover.exists() and style != "reel":
        with Image.open(cover) as im:
            im.convert("RGB").resize((450, 800), Image.Resampling.LANCZOS).save(
                target / cover.name, quality=91, subsampling=0, optimize=True
            )
    tmp = output.with_suffix(".tmp.mp4")
    sp.run(
        [
            FF,
            "-v",
            "error",
            "-y",
            "-xerror",
            "-threads",
            "2",
            "-i",
            str(movie),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-map_metadata",
            "-1",
            "-vf",
            "scale=720:1280:flags=lanczos,format=yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "19",
            "-preset",
            "veryfast",
            "-maxrate",
            "1750k",
            "-bufsize",
            "2850k",
            "-threads",
            "3",
            "-filter_threads",
            "1",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    tmp.replace(output)
    print(lang, style, output.stat().st_size, flush=True)


def verify(movie, full=False):
    extra = {"moon": 9, "shadow": 10}
    seconds = extra.get(movie.stem, 30)
    prefix = movie.stem + "-" if movie.stem in extra else ""
    size = "1080x1920" if full else "720x1280"
    info = sp.run([FF, "-hide_banner", "-i", str(movie)], stderr=sp.PIPE).stderr.decode("utf8", "ignore")
    if not all(
        x in info
        for x in (size, "24 fps", "Video: h264", "Audio: aac", "44100 Hz", f"00:00:{seconds:02}.00")
    ):
        raise ValueError(info)
    threads = [FF, "-v", "error", "-xerror", "-threads", "2", "-filter_threads", "1", "-i", str(movie)]
    rgb = sp.check_output(
        threads + ["-an", "-vf", "scale=54:96", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    )
    frames = np.frombuffer(rgb, np.uint8).reshape(-1, 96, 54, 3)
    if len(frames) != seconds * 24 or np.std(frames, axis=(1, 2, 3)).min() < 4:
        raise ValueError(f"Unexpected image frames in {movie}")
    changes = []
    ranges = [
        (0, 84),
        (84, 180),
        (180, 240),
        (240, 336),
        (336, 456),
        (456, 552),
        (552, 648),
        (648, 720),
    ]
    if movie.stem == "moon":
        ranges = [(0, 54), (54, 108), (108, 216)]
    if movie.stem == "shadow":
        ranges = [(0, 72), (72, 144), (144, 240)]
    for start, end in ranges:
        changes.append(len(set(x.tobytes() for x in frames[start:end:6])))
    if min(changes) < 2:
        raise ValueError(f"Frozen shot: {movie}: {changes}")
    audio = sp.check_output(threads + ["-vn", "-ac", "1", "-ar", "44100", "-f", "f32le", "-"])
    samples = np.frombuffer(audio, dtype="<f4")
    if abs(len(samples) / 44100 - seconds) > 0.06 or not 0.08 < np.abs(samples).max() < 1:
        raise ValueError("Audio duration or peak: " + str(movie))
    ref = sp.check_output(
        [
            FF,
            "-v",
            "error",
            "-i",
            str(ASSETS / "audio" / f"{prefix}{movie.parent.name}.wav"),
            "-f",
            "f32le",
            "-",
        ]
    )
    voice = np.frombuffer(ref, dtype="<f4")
    match = float(np.corrcoef(voice, samples[: len(voice)])[0, 1])
    if not match > 0.80:
        raise ValueError(f"Language or timing mismatch in {movie}, correlation {match}")
    print("ok", movie.parent.name, movie.stem, round(match, 3), flush=True)
    return dict(
        file=movie.parent.name + "/" + movie.name,
        frames=seconds * 24,
        seconds=seconds,
        format=size,
        audio_correlation=round(match, 4),
        sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),
    )


def prepare():
    (DOCS / "catalog.js").write_text(
        "const films = " + json.dumps(CATALOG, ensure_ascii=False, indent=2) + ";\n", encoding="utf8"
    )
    for lang in LANGS:
        (DOCS / lang).mkdir(exist_ok=True)
        shutil.copyfile(ASSETS / f"audio/{lang}.srt", DOCS / lang / "captions.srt")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["build", "check", "check-hd"])
    p.add_argument("--masters", type=Path)
    p.add_argument("--lang", choices=["zh", "en", "both"], default="both")
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--report", type=Path)
    p.add_argument(
        "--ids",
        nargs="+",
        choices=IDS + ["reel", "moon", "shadow"],
        default=IDS + ["reel", "moon", "shadow"],
    )
    args = p.parse_args()
    full = args.action == "check-hd"
    if args.action != "check" and not args.masters:
        p.error("Supply --masters")
    rows = [
        (lang, style) for lang in (LANGS if args.lang == "both" else [args.lang]) for style in args.ids
    ]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        if args.action == "build":
            prepare()
            jobs = [pool.submit(transcode, args.masters, *row) for row in rows]
        else:
            jobs = [
                pool.submit(verify, (args.masters if full else DOCS) / lg / (style + ".mp4"), full)
                for lg, style in rows
            ]
        data = [job.result() for job in jobs]
        if args.action != "build":
            if len({row["sha256"] for row in data}) != len(data):
                raise ValueError("Duplicate videos")
            if args.report:
                args.report.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
