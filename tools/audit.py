"""Validate links, media checksums and the independently installable skill ZIP."""

from pathlib import Path
import hashlib
import json
import re
import zipfile
import ast
from urllib.parse import unquote
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/pixel-explainer"
SITE = ROOT / "docs"


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def normalized(data, path):
    return data if path.suffix in (".wav", ".jpg") else data.replace(b"\r\n", b"\n")


def check_bundle():
    entry = (SKILL / "SKILL.md").read_text("utf8")
    need(entry.startswith("---\nname: pixel-explainer\ndescription: "), "Skill frontmatter")
    files = {
        p.relative_to(SKILL.parent).as_posix(): p
        for p in SKILL.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    with zipfile.ZipFile(SITE / "pixel-explainer.zip") as z:
        need(z.testzip() is None, "Corrupt ZIP member")
        need(set(z.namelist()) == set(files), "Rebuild docs/pixel-explainer.zip with tools/package.py")
        for name, p in files.items():
            need(
                normalized(z.read(name), p) == normalized(p.read_bytes(), p),
                f"Stale archive member {name}",
            )
    for folder in (ROOT / "tools", SKILL):
        for p in folder.rglob("*.py"):
            if "__pycache__" not in p.parts:
                ast.parse(p.read_text("utf-8-sig"), filename=str(p))


def check_links():
    docs = list(ROOT.glob("*.md")) + list(SKILL.rglob("*.md"))
    for doc in docs:
        for target in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf8")):
            if target.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / unquote(target.split("#")[0])).resolve()
            need(path.is_relative_to(ROOT) and path.exists(), f"{doc} -> {target}")
    for name in ("index.html", "show.js", "catalog.js", "style.css", "mark.svg", ".nojekyll"):
        need((SITE / name).is_file(), name)


def check_media():
    cat = json.loads((SKILL / "assets/styles.json").read_text("utf8"))
    need([f["id"] for f in cat] == [f"{i:02}" for i in range(31)], "Catalog IDs")
    js = (SITE / "catalog.js").read_text("utf8").strip()
    need(json.loads(js.removeprefix("const films = ").removesuffix(";")) == cat, "Update catalog.js")
    ids = [f["id"] for f in cat] + ["moon", "shadow", "reel"]
    entries = json.loads((ROOT / "checks.json").read_text("utf8"))
    rows = {item["file"]: item for item in entries}
    need(len(rows) == len(entries) == 68, "Expected 68 videos")
    need(len({item["sha256"] for item in entries}) == 68, "Duplicate MP4")
    total = 0
    for lang in ("en", "zh"):
        page = (ROOT / ("README.md" if lang == "en" else "README.zh-CN.md")).read_text(encoding="utf8")
        with Image.open(SITE / f"{lang}.webp") as im:
            need(im.is_animated and im.n_frames > 1, "README animation")
        for key in ids:
            movie = f"{lang}/{key}.mp4"
            need(f"docs/{movie}" in page, movie)
            p = SITE / movie
            row = rows[movie]
            need(row["sha256"] == hashlib.sha256(p.read_bytes()).hexdigest(), f"Checksum: {movie}")
            seconds = {"moon": 9, "shadow": 10}.get(key, 30)
            need(
                row["frames"] == 24 * seconds
                and row["seconds"] == seconds
                and row["format"] == "720x1280"
                and row["audio_correlation"] > 0.8,
                movie,
            )
            need(0 < p.stat().st_size < 50_000_000, movie)
            total += seconds
            if key != "reel":
                with Image.open(p.with_suffix(".jpg")) as im:
                    need(im.size == (450, 800), f"Poster: {p}")
                    im.verify()
        for name in ["captions", "moon", "shadow"]:
            key = lang if name == "captions" else name + "-" + lang
            original = SKILL / "assets/audio" / f"{key}.srt"
            srt = SITE / lang / f"{name}.srt"
            need(original.read_text("utf-8-sig") == srt.read_text("utf-8-sig"), str(srt))
    print(f"OK: {len(rows)} films, {total} seconds, {len(cat)} styles in two languages")


if __name__ == "__main__":
    check_bundle()
    check_links()
    check_media()
    print(
        "OK: local links, catalog, posters, README animations, skill archive, subtitles and video hashes"
    )
