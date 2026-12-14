"""Build the illustrated style reference and the animated README strip from the new releases."""

import math
from PIL import Image, ImageDraw, ImageFont
import subprocess as sp

from fantasy import BASE, IDS, SITE, SKILL
from fantasy_titles import TITLES
from font_paths import font_path

BG = "#101022"
PAPER = "#fff7ec"


def font(size, cjk=False, serif=False):
    name = "msyhbd.ttc" if cjk else ("georgiab.ttf" if serif else "arialbd.ttf")
    return ImageFont.truetype(font_path(name), size)


def glint(d, x, y, r, color):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        z = r if i % 2 == 0 else r * 0.26
        pts.append((x + math.cos(a) * z, y + math.sin(a) * z))
    d.polygon(pts, fill=color)


def chart():
    image = Image.new("RGB", (1720, 2318), BG)
    d = ImageDraw.Draw(image)
    d.text((54, 64), "PIXEL EXPLAINER     /     40 – 59", anchor="lm", font=font(25), fill="#debe8f")
    d.text((48, 146), "Fantasy Express", anchor="lm", font=font(82, serif=True), fill=PAPER)
    d.text((1660, 74), "幻境列车  3D", anchor="rm", font=font(46, True), fill=PAPER)
    d.text((1660, 146), "20 WORLDS    /    5 s    /    30 FPS", anchor="rm", font=font(24), fill="#debe8f")
    d.line((960, 112, 1250, 112), fill="#5b5371", width=2)
    glint(d, 1278, 112, 17, "#eccb97")
    for i, key in enumerate(IDS):
        row = TITLES[key]
        x = 54 + (i % 5) * 327
        y = 231 + (i // 5) * 517
        with Image.open(SITE / f"zh/{key}.jpg") as pic:
            thumb = pic.crop((0, 87, 450, 682)).resize((304, 402), Image.Resampling.LANCZOS)
        image.paste(thumb, (x, y))
        col = "#" + row["accent"]
        d.text((x, y + 439), row["zh"], anchor="lm", font=font(29, True), fill=PAPER)
        d.text((x + 302, y + 440), key, anchor="rm", font=font(28), fill=col)
        d.text((x, y + 478), row["en"], anchor="lm", font=font(23), fill="#c7c5d8")
    image.save(SITE / "styles.jpg", quality=93, subsampling=0)
    image.resize((1290, 1738), Image.Resampling.LANCZOS).save(SKILL / "references/fantasy.jpg", quality=90)


def animation():
    # The center shot has no typography and can be shared by both READMEs.
    frames = []
    w, h = 198, 352
    nbytes = w * h * 3
    for j in range(0, len(IDS), 5):
        clips = []
        for key in IDS[j : j + 5]:
            raw = sp.check_output(
                [
                    *BASE,
                    "-ss",
                    "1.78",
                    "-i",
                    str(SITE / "en" / f"{key}.mp4"),
                    "-an",
                    "-frames:v",
                    "12",
                    "-vf",
                    f"fps=10,scale={w}:{h}:flags=lanczos",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            assert len(raw) == 12 * nbytes, key
            clips.append(raw)
        for n in range(12):
            image = Image.new("RGB", (1022, h + 12), BG)
            for k, clip in enumerate(clips):
                cell = Image.frombytes("RGB", (w, h), clip[n * nbytes : (n + 1) * nbytes])
                image.paste(cell, (6 + 203 * k, 6))
            frames.append(image)
    frames[0].save(
        SITE / "preview.webp",
        save_all=True,
        append_images=frames[1:],
        loop=0,
        duration=100,
        quality=77,
        method=3,
    )


if __name__ == "__main__":
    chart()
    animation()
