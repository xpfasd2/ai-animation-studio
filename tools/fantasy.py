"""Build 20 bilingual Fantasy 3D gallery pairs from clean animation masters."""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import subprocess as sp
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/fantasy"
SKILL = ROOT / "skills/pixel-explainer"
sys.path.insert(0, str(SKILL / "scripts"))
from fantasy_titles import FF, localize

IDS = [str(n) for n in range(40, 60)]
LANGS = ("zh", "en")
BASE = [FF, "-v", "error", "-nostdin", "-xerror", "-threads", "2", "-filter_threads", "1"]
SHOTS = [("-train", 1.06), ("", 2.83), ("-wide", 4.36)]


def remux(original, wav, dest):
    """Copy only the original visual stream. All released audio comes from the score generator."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.resolve() == original.resolve():
        raise ValueError("Supply a separate clean directory")
    tmp = dest.with_suffix(".tmp.mp4")
    sp.run(
        [
            *BASE,
            "-y",
            "-i",
            str(original),
            "-i",
            str(wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-af",
            "volume=2dB",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-t",
            "5",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    tmp.replace(dest)


def frame(src, time, width):
    height = width * 16 // 9
    pixels = sp.check_output(
        [
            *BASE,
            "-ss",
            str(time),
            "-i",
            str(src),
            "-an",
            "-vf",
            f"scale={width}:{height}:flags=lanczos",
            "-frames:v",
            "1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return Image.frombytes("RGB", (width, height), pixels)


def check(movie, width):
    size = f"{width}x{width * 16 // 9}"
    info = sp.run([FF, "-hide_banner", "-i", str(movie)], stderr=sp.PIPE).stderr.decode("utf8", "ignore")
    if any(
        x not in info
        for x in (
            size,
            "30 fps",
            "Video: h264",
            "yuv420p",
            "Audio: aac",
            "48000 Hz",
            "stereo",
            "00:00:05.00",
        )
    ):
        raise ValueError(info)
    with TemporaryDirectory() as folder:
        audio_path = Path(folder) / "audio.raw"
        pixels = sp.check_output(
            [
                *BASE,
                "-i",
                str(movie),
                "-map",
                "0:v",
                "-vf",
                "scale=72:128:flags=area",
                "-fps_mode",
                "passthrough",
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
                "-map",
                "0:a",
                "-f",
                "s16le",
                str(audio_path),
            ]
        )
        audio = np.fromfile(audio_path, "<i2").reshape(-1, 2).astype(np.float32) / 32768
    images = np.frombuffer(pixels, np.uint8).reshape(-1, 128, 72, 3)
    rms = np.sqrt(np.mean(audio**2, axis=0))
    if abs(len(audio) - 240000) > 2048 or rms.min() < 0.01 or np.max(np.abs(audio)) >= 1:
        raise ValueError(f"Unexpected soundtrack in {movie}")
    if len(images) != 150 or np.std(images, (1, 2, 3)).min() < 5:
        raise ValueError(f"Unexpected frames in {movie}")
    motion = np.abs(images[4:].astype(float) - images[:-4]).mean((1, 2, 3))
    if min(float(part.mean()) for part in np.array_split(motion, 10)) < 0.19:
        raise ValueError(f"Frozen sequence in {movie}")
    data = dict(
        file=movie.parent.name + "/" + movie.name,
        format=size,
        seconds=5,
        frames=150,
        fps=30,
        bytes=movie.stat().st_size,
        sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),
        audio_sha256=hashlib.sha256(audio.tobytes()).hexdigest(),
    )
    return data, images


def compare(rows):
    songs = {x[0]["audio_sha256"] for x in rows}
    if len(songs) != 1:
        raise ValueError("Soundtracks differ across versions")
    zh, en = [pair[1].astype(float) for pair in rows[-2:]]
    delta = np.abs(zh - en)
    # Lettering at both ends differs, while the central portrait stays clear.
    if delta[11:37, 98:].mean() < 0.35 or delta[111:142, 98:].mean() < 0.18 or delta[56:89].mean() > 5:
        raise ValueError("Check title languages, framing and cut timing")


def build(key, out, original=None, scores=None, verify=False):
    clean = out / "clean" / f"{key}.mp4"
    if original is not None:
        remux(original / clean.name, scores / (key + ".wav"), clean)
    if not verify:
        for suffix, t in SHOTS:
            img = frame(clean, t, 450)
            for lang in LANGS:
                for folder in (SITE / lang, out / lang):
                    folder.mkdir(parents=True, exist_ok=True)
                    img.save(folder / (key + suffix + ".jpg"), quality=88, optimize=True)
        for lang in LANGS:
            for target, width in ((SITE, 720), (out, 1080)):
                localize(clean, target / lang / clean.name, key, lang, width)
    hd = [check(out / lang / clean.name, 1080) for lang in ("clean", *LANGS)]
    web = [check(SITE / lang / clean.name, 720) for lang in LANGS]
    compare(hd)
    compare(web)
    if hd[0][0]["audio_sha256"] != web[0][0]["audio_sha256"]:
        raise ValueError("Inconsistent soundtrack " + key)
    print("OK", key, "clean + zh/en HD and web", flush=True)
    return [r[0] for r in hd], [r[0] for r in web]


def report(rows, target, count):
    rows = sorted(rows, key=lambda row: row["file"])
    if (
        len(rows) != count
        or len({r["sha256"] for r in rows}) != count
        or len({r["audio_sha256"] for r in rows}) != 20
    ):
        raise ValueError("Expected distinct films and 20 unique soundtracks")
    target.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path, help="Masters folder containing clean/40.mp4 to clean/59.mp4")
    p.add_argument("--original", type=Path, help="Replace sound on source videos named 40.mp4 to 59.mp4")
    p.add_argument("--scores", type=Path, help="Generated WAV directory for --original")
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--verify", action="store_true", help="Only decode and verify the existing cuts")
    opt = p.parse_args()
    if opt.jobs < 1 or bool(opt.scores) != bool(opt.original) or (opt.original and opt.verify):
        p.error("Supply both --original and --scores only when building, and use positive --jobs")
    if opt.out.resolve().is_relative_to((ROOT / "docs").resolve()):
        p.error("Keep masters outside the gallery")
    with ThreadPoolExecutor(opt.jobs) as pool:
        result = list(pool.map(lambda key: build(key, opt.out, opt.original, opt.scores, opt.verify), IDS))
    report([r for hd, _ in result for r in hd], opt.out / "checks.json", 60)
    report([r for _, web in result for r in web], ROOT / "fantasy-checks.json", 40)


if __name__ == "__main__":
    main()
