"""Optional 3×3 comparison from the nine final cuts, plus a four-second README loop."""

import subprocess
from argparse import ArgumentParser
from pathlib import Path

from night import BASE, COLORS, KEYS, LOCALES, SITE, check
from PIL import Image


def mosaic(folder, lang):
    inputs = []
    ops = []
    cells = []
    for i, key in enumerate(KEYS):
        inputs.extend(["-threads", "1", "-i", str(folder / lang / f"{key}.mp4")])
        ops.append(
            f"[{i}:v]scale=354:634:force_original_aspect_ratio=increase:flags=lanczos,crop=354:634,setsar=1[c{i}]"
        )
        cells.append(f"{360 * (i % 3)}_{640 * (i // 3)}")
    slots = "".join(f"[c{i}]" for i in range(9))
    coords = "|".join(cells)
    ops.append(
        slots
        + "xstack=inputs=9:shortest=1:fill=0x101423:layout="
        + coords
        + ",pad=1080:1920:2:2:0x101423[out]"
    )
    name = f"comparison-{lang}.mp4"
    tmp = folder / f"comparison-{lang}.tmp.mp4"
    subprocess.run(
        [
            *BASE,
            *inputs,
            "-filter_complex",
            ";".join(ops),
            "-map",
            "[out]",
            "-map",
            "0:a:0",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-g",
            "60",
            "-threads",
            "4",
            *COLORS,
            "-movflags",
            "+faststart",
            "-c:a",
            "copy",
            "-t",
            "36",
            str(tmp),
        ],
        check=True,
    )
    dest = folder / name
    tmp.replace(dest)
    print(check(folder, name, 1080), flush=True)
    preview(dest, lang)


def preview(dest, lang):
    # Keep the loop short enough for repository viewers and phones.
    w, h = 486, 864
    buf = subprocess.check_output(
        [
            *BASE,
            "-ss",
            "12.4",
            "-threads",
            "2",
            "-i",
            str(dest),
            "-an",
            "-t",
            "4",
            "-vf",
            f"fps=8,scale={w}:{h}:flags=lanczos",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    count = w * h * 3
    frames = [Image.frombytes("RGB", (w, h), buf[i : i + count]) for i in range(0, len(buf), count)]
    target = SITE / f"{lang}.webp"
    pending = target.with_suffix(".tmp.webp")
    frames[0].save(
        pending,
        save_all=True,
        append_images=frames[1:],
        duration=125,
        loop=0,
        quality=72,
        method=3,
    )
    with Image.open(pending) as img:
        if img.n_frames != 32:
            raise ValueError(img.n_frames)
    pending.replace(target)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("masters", type=Path)
    args = p.parse_args()
    for lang in LOCALES:
        mosaic(args.masters, lang)
