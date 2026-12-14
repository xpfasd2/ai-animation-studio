"""Create the optional 1080p offline gallery ZIP after web.py check-hd."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import json
import argparse
import hashlib
from web import DOCS


def make(base, report, out):
    if out.resolve().is_relative_to(DOCS.resolve()):
        raise ValueError("Save large archives outside the gallery")
    rows = json.loads(report.read_text(encoding="utf8"))
    files = {item["file"]: item for item in rows}
    movies = {p.relative_to(DOCS).as_posix() for p in DOCS.glob("*/*.mp4")}
    if len(files) != 68 or set(files) != movies:
        raise ValueError("Missing or unexpected MP4s")
    root = "Pixel-Explainer-HD/"
    with ZipFile(out, "w") as z:
        for p in sorted(DOCS.rglob("*")):
            if not p.is_file() or p.suffix in (".webp",) or p.name == ".nojekyll":
                continue
            name = p.relative_to(DOCS).as_posix()
            if name == "index.html":
                # The science-only archive stands on its own without Moonbound.
                page = p.read_text(encoding="utf8")
                page = "\n".join(line for line in page.splitlines() if 'id="moonbound"' not in line)
                z.writestr(root + name, page, compress_type=ZIP_DEFLATED)
                continue
            if p.name == "show.js":
                script = p.read_text(encoding="utf8").replace(
                    "$('#moonbound').href =", "if ($('#moonbound')) $('#moonbound').href ="
                )
                z.writestr(root + name, script, compress_type=ZIP_DEFLATED)
                continue
            if name.startswith("night/"):
                continue
            if p.suffix == ".mp4":
                p = base / name
                if (
                    files[name]["format"] != "1080x1920"
                    or hashlib.sha256(p.read_bytes()).hexdigest() != files[name]["sha256"]
                ):
                    raise ValueError(name)
            z.write(
                p,
                root + name,
                compress_type=ZIP_STORED if p.suffix in (".jpg", ".mp4", ".zip") else ZIP_DEFLATED,
            )
        z.write(report, root + "checks.json", compress_type=ZIP_DEFLATED)
        z.write(DOCS.parent / "LICENSE", root + "LICENSE")
        credits = (DOCS.parent / "skills/pixel-explainer/NOTICES.md").read_text(encoding="utf8")
        z.writestr(
            root + "NOTICES.md",
            credits.split("- Science references")[0]
            + "\nRefer to pixel-explainer.zip for the complete script sources and credits.\n完整脚本来源和声明见同目录的 pixel-explainer.zip。\n",
        )
        z.writestr(
            root + "START-HERE.txt",
            "Open index.html to compare the 1080p films. English and Mandarin MP4 files are in en and zh.\n打开 index.html 观看和对比 1080p 视频。en 是英文，zh 是中文。\n",
        )
    with ZipFile(out) as z:
        if z.testzip() is not None:
            raise RuntimeError("CRC mismatch")
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("masters", type=Path)
    p.add_argument("report", type=Path)
    p.add_argument("zipfile", type=Path)
    a = p.parse_args()
    make(a.masters, a.report, a.zipfile)
