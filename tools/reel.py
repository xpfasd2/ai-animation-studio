"""A single 30 s bilingual showreel, with each of the 31 styles on screen once."""

import argparse
import sys
import subprocess as sp
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from web import ASSETS, CATALOG, FF, LANGS

sys.path.insert(0, str(ASSETS / "stylebook"))
from font_paths import font_path

# Positions are in frames. Cut on shot changes to preserve the shared narration.
EDL = [
    (0, [0, 21, 19]),
    (84, [24, 4, 13, 16]),
    (180, [7, 25, 10]),
    (240, [22, 15, 23, 8]),
    (336, [27, 6, 14, 26, 5]),
    (456, [12, 11, 29, 20]),
    (552, [17, 9, 18, 28]),
    (648, [3, 2, 1, 30]),
]
assert sorted(n for _, ids in EDL for n in ids) == list(range(31))


def reel(base, lang):
    folder = base / lang
    for i in range(31):
        if not (folder / f"{i:02}.mp4").exists():
            raise FileNotFoundError(i)
    temp = folder / "reel.tmp.mp4"
    enc = [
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
        str(folder / "00.mp4"),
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
        "-threads",
        "3",
        "-filter_threads",
        "1",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "veryfast",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    font = ImageFont.truetype(font_path("msyhbd.ttc" if lang == "zh" else "arialbd.ttf"), 35)
    index_font = ImageFont.truetype(font_path("arialbd.ttf"), 33)
    with sp.Popen(enc, stdin=sp.PIPE) as pipe:
        try:
            for j, (a, ids) in enumerate(EDL):
                length = (EDL[j + 1][0] if j + 1 < len(EDL) else 720) - a
                for k, n in enumerate(ids):
                    start = a + round(k * length / len(ids))
                    count = a + round((k + 1) * length / len(ids)) - start
                    # Give every style number a separate fixed-width field.
                    text = CATALOG[n][lang]
                    accent = ("#ffe6a5", "#8ff0da", "#ffab9c", "#abdbff")[j % 4]
                    w = int(font.getlength(text)) + 133
                    tag = Image.new("RGBA", (w, 78))
                    d = ImageDraw.Draw(tag)
                    d.rounded_rectangle((0, 0, w - 1, 75), 32, (13, 18, 29, 240), "#fff9ec", 2)
                    d.text((47, 36), f"{n:02}", font=index_font, fill=accent, anchor="mm")
                    d.line((87, 20, 87, 52), fill=accent, width=2)
                    d.text((106, 36), text, font=font, fill="#fff9ec", anchor="lm")
                    cmd = [
                        FF,
                        "-v",
                        "error",
                        "-threads",
                        "2",
                        "-ss",
                        f"{start / 24:.9f}",
                        "-i",
                        str(folder / f"{n:02}.mp4"),
                        "-frames:v",
                        str(count),
                        "-an",
                        "-f",
                        "rawvideo",
                        "-pix_fmt",
                        "rgb24",
                        "-filter_threads",
                        "1",
                        "-",
                    ]
                    with sp.Popen(cmd, stdout=sp.PIPE) as part:
                        for frame in range(count):
                            im = Image.frombytes("RGB", (1080, 1920), part.stdout.read(1080 * 1920 * 3))
                            # The line measures progress within this cut, never over the subtitle.
                            pos = 34 + round((w - 68) * (frame + 1) / count)
                            d.line((34, 73, pos, 73), fill=accent, width=4)
                            im.paste(tag, ((1080 - w) // 2, 1726), tag)
                            pipe.stdin.write(im.tobytes())
                        if part.wait():
                            raise RuntimeError(n)
        finally:
            pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("Encoding failed")
    temp.replace(folder / "reel.mp4")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("masters", type=Path)
    p.add_argument("--lang", choices=["en", "zh", "both"], default="both")
    args = p.parse_args()
    for lang in LANGS if args.lang == "both" else [args.lang]:
        reel(args.masters, lang)
