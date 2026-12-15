"""Build a portable skill archive and the visual lookup sheet from gallery covers."""

from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import sys
import hashlib
from PIL import Image, ImageDraw, ImageFont
from web import ASSETS, DOCS, CATALOG

sys.path.insert(0, str(ASSETS / "stylebook"))
from font_paths import font_path

SKILL = ASSETS.parent


def chart():
    board = Image.new("RGB", (1712, 2262), "#fffaf0")
    d = ImageDraw.Draw(board)
    bold = font_path("msyhbd.ttc")
    font = lambda z: ImageFont.truetype(bold, z)
    d.text((40, 66), "PIXEL EXPLAINER", anchor="lm", font=font(56), fill="#171717")
    d.text((41, 139), "31 STYLES    /    画风图鉴", anchor="lm", font=font(30), fill="#e74417")
    d.text((906, 67), "00    Pixel Beach   海滩像素", anchor="lm", font=font(35), fill="#181818")
    d.text((906, 135), "ENGLISH    +    中文     /     30 s", anchor="lm", font=font(24), fill="#756655")
    board.paste(Image.open(DOCS / "en/00.jpg").resize((99, 176), Image.Resampling.LANCZOS), (1554, 17))
    d.line((36, 203, 1674, 203), fill="#181818", width=3)
    for i, row in enumerate(CATALOG[1:]):
        x = 36 + 274 * (i % 6)
        y = 226 + 405 * (i // 6)
        image = Image.open(DOCS / "en" / (row["id"] + ".jpg"))
        part = image.crop((0, 0, 450, 600)).resize((255, 340), Image.Resampling.LANCZOS)
        board.paste(part, (x, y))
        d.text((x, y + 363), row["id"], font=font(19), anchor="lm", fill="#d0401f")
        d.text((x + 36, y + 363), row["en"], font=font(21), anchor="lm", fill="#181818")
    board.save(SKILL / "references/styles.jpg", quality=91, subsampling=0)


def bundle():
    archive = DOCS / "pixel-explainer.zip"
    if not (SKILL / "references/styles.jpg").is_file():
        raise FileNotFoundError("Create the chart first")
    with ZipFile(archive, "w") as z:
        for f in sorted(SKILL.rglob("*")):
            if not f.is_file() or "__pycache__" in f.parts:
                continue
            if (
                f.suffix not in {".py", ".txt", ".md", ".srt", ".json", ".jpg", ".png", ".wav", ".cmd", ".yaml"}
                and f.name != "LICENSE"
                and f not in (SKILL / "scripts/gallery.html", SKILL / "scripts/screening.html")
                and not (f.is_relative_to(SKILL / "assets/fantasy") and f.suffix in {".js", ".html"})
            ):
                raise ValueError("Review unexpected file: " + str(f))
            data = f.read_bytes()
            if f.suffix not in {".wav", ".jpg", ".png"}:
                data = data.replace(b"\r\n", b"\n")
                if f.suffix == ".cmd":
                    data = data.replace(b"\n", b"\r\n")
            name = f.relative_to(SKILL.parent).as_posix()
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise RuntimeError("Archive integrity check failed")
    print(archive.name, archive.stat().st_size, hashlib.sha256(archive.read_bytes()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--chart", action="store_true", help="Rebuild the style lookup from English gallery covers"
    )
    args = p.parse_args()
    if args.chart:
        chart()
    bundle()
