"""Make the animated GitHub README headers from five clips in each language."""

import subprocess as sp
from PIL import Image, ImageDraw
from web import FF, DOCS, LANGS


def shots(lang, n):
    src = DOCS / lang / f"{n:02}.mp4"
    cuts = [0.35, 9.92, 20.72, 24.98]
    frames = []
    for t in cuts:
        cmd = [
            FF,
            "-v",
            "error",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-ss",
            str(t),
            "-i",
            str(src),
            "-an",
            "-vf",
            "fps=8,scale=180:320:flags=lanczos",
            "-pix_fmt",
            "rgb24",
            "-frames:v",
            "12",
            "-f",
            "rawvideo",
            "-",
        ]
        data = sp.check_output(cmd)
        stride = 180 * 320 * 3
        frames.extend(
            Image.frombytes("RGB", (180, 320), data[k * stride : (k + 1) * stride]) for k in range(12)
        )
    return frames


def teaser(lang):
    groups = [shots(lang, n) for n in (21, 19, 0, 28, 30)]
    cutout = Image.new("L", (180, 320))
    ImageDraw.Draw(cutout).rounded_rectangle((0, 0, 179, 319), 11, fill=255)
    frames = []
    for group in zip(*groups):
        screen = Image.new("RGB", (972, 344), "#fffaf0")
        for i, frame in enumerate(group):
            screen.paste(frame, (12 + 192 * i, 12), cutout)
        frames.append(screen)
    frames[0].save(
        DOCS / f"{lang}.webp",
        save_all=True,
        append_images=frames[1:],
        duration=125,
        loop=0,
        quality=82,
        method=3,
        minimize_size=False,
    )


if __name__ == "__main__":
    for lang in LANGS:
        teaser(lang)
