"""Validate links, media checksums and the independently installable skill ZIP."""

from pathlib import Path
import hashlib
import json
import re
import zipfile
import ast
from urllib.parse import unquote
from PIL import Image
if __package__:
    from .prompts import library, booklet
else:
    from prompts import library, booklet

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
    docs = list(ROOT.glob("*.md")) + list(SKILL.rglob("*.md")) + list((SITE / "prompts").glob("*.md"))
    for doc in docs:
        for target in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf8")):
            if target.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / unquote(target.split("#")[0])).resolve()
            need(path.is_relative_to(ROOT) and path.exists(), f"{doc} -> {target}")
    for name in ("index.html", "show.js", "catalog.js", "style.css", "mark.svg", ".nojekyll"):
        need((SITE / name).is_file(), name)


def check_prompts():
    folder = SITE / "prompts"
    need((folder / "prompts.js").read_text("utf8") == library(), "Run tools/prompts.py")
    need("prompts.js" in (folder / "index.html").read_text("utf8"), "Prompt gallery")
    for lang in ("en", "zh"):
        need((folder / f"{lang}.md").read_text("utf8") == booklet(lang), f"Outdated {lang} prompts")
    print("OK: 42 film briefs in English and Chinese, interactive gallery data and Markdown")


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


def check_stories():
    folder = SITE / "night"
    page = (folder / "index.html").read_text(encoding="utf8")
    archive = json.loads((ROOT / "night-checks.json").read_text(encoding="utf8"))
    rows = {s["file"]: s for s in archive}
    expected = {f"{l}/{k}.mp4" for l in ["zh", "en"] for k in [*range(31, 40), "reel"]}
    need(set(rows) == expected and len(archive) == 20, "Moonbound IDs")
    need(len({s["sha256"] for s in archive}) == 20, "Duplicate Moonbound video")
    for lang in ["zh", "en"]:
        with Image.open(folder / f"{lang}.webp") as preview:
            need(preview.n_frames == 32, "Moonbound preview")
    for key, row in rows.items():
        movie = folder / key
        need(hashlib.sha256(movie.read_bytes()).hexdigest() == row["sha256"], key)
        need(0 < movie.stat().st_size == row["bytes"] < 50_000_000, key)
        need(row["frames"] == 1080 and row["seconds"] == 36 and row["format"] == "720x1280", key)
        need(row["fps"] == 30 and min(row["rms_db"]) > -38, key)
        need(movie.stem in page, key)
        with Image.open(movie.with_suffix(".jpg")) as cover:
            need(cover.size == (540, 960), key)
            cover.verify()
    for path in [ROOT / "README.md", ROOT / "README.zh-CN.md"]:
        text = path.read_text(encoding="utf8")
        need(all(f"docs/night/{file}" in text for file in rows), str(path))
    print("OK: Moonbound, 20 films, 9 styles in two languages")


if __name__ == "__main__":
    check_prompts()
    check_bundle()
    check_links()
    check_media()
    check_stories()
    print("OK: local links, catalog, posters, README animations, skill archive, subtitles and video hashes")
