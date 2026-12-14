"""Create the optional 1080p offline gallery ZIP after web.py check-hd."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

DOCS = Path(__file__).resolve().parents[1] / "docs"


def add_prompts(archive, prefix, moonbound=False, *, fantasy=False):
    """Keep only the prompt records whose posters and films ship with this player."""
    source = DOCS / "prompts"
    data = (source / "prompts.js").read_text(encoding="utf-8-sig").strip()
    declaration, sep, payload = data.partition("=")
    if not sep or declaration.strip() != "const PROMPTS":
        raise ValueError("Expected a const PROMPTS array in docs/prompts/prompts.js")
    records = json.loads(payload.strip().removesuffix(";"))
    wanted = (
        {str(i) for i in range(31, 40)}
        if moonbound
        else {f"{i:02}" for i in range(31)} | {"moon", "shadow"}
    )
    if fantasy:
        wanted = {str(i) for i in range(40, 60)}
    included = [row for row in records if row["id"] in wanted]
    if len(included) != len(wanted) or {row["id"] for row in included} != wanted:
        raise ValueError("Missing or duplicate prompt records")
    for row in included:
        for lang in ("zh", "en"):
            if (
                not row[lang]
                or not row["prompt_" + lang].strip()
                or not row["polish_" + lang].strip()
                or row["polish_topic_" + lang].count("__TOPIC__") != 1
                or row["topic_" + lang].count("__TOPIC__") != 1
            ):
                raise ValueError(f"Empty prompt for {row['id']} ({lang})")
    archive.write(source / "index.html", prefix + "prompts/index.html", compress_type=ZIP_DEFLATED)
    archive.writestr(
        prefix + "prompts/prompts.js",
        "const PROMPTS = " + json.dumps(included, ensure_ascii=False) + ";\n",
        compress_type=ZIP_DEFLATED,
    )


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
        add_prompts(z, root)
        for p in sorted(DOCS.rglob("*")):
            if not p.is_file() or p.suffix in (".webp",) or p.name == ".nojekyll":
                continue
            name = p.relative_to(DOCS).as_posix()
            if name == "index.html":
                # The science-only archive stands on its own without Moonbound.
                page = p.read_text(encoding="utf8")
                page = "\n".join(
                    line
                    for line in page.splitlines()
                    if 'id="moonbound"' not in line and 'id="fantasy"' not in line
                )
                page = page.replace(
                    "Explore 60 animation styles with AI Animation Studio. Compare 31 science explainers, nine Moonbound shorts and 20 fantasy 3D films",
                    "Explore 31 science explainers and two bonus films",
                )
                z.writestr(root + name, page, compress_type=ZIP_DEFLATED)
                continue
            if name.startswith(("night/", "prompts/", "fantasy/", "watch/")):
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
            "Open index.html to compare the 1080p films. English and Mandarin MP4 files are in en and zh.\n"
            "Use Create or Polish in prompts/index.html for 33 bilingual prompt pairs. Keep all folders together.\n"
            "打开 index.html 观看和对比 1080p 视频。en 是英文，zh 是中文。\n"
            "打开 prompts/index.html，选择生成或精修，查看 33 组双语提示词。请保留完整目录结构。\n",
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
