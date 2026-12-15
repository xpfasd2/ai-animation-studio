"""Validate links, media checksums and the independently installable skill ZIP."""

from html import unescape
from pathlib import Path
import hashlib
import json
import re
import zipfile
import ast
from urllib.parse import unquote
from PIL import Image

if __package__:
    from . import readmes, showcase, landscapes
    from .prompts import library, booklet
else:
    import readmes
    import landscapes
    import showcase
    from prompts import library, booklet

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/pixel-explainer"
SITE = ROOT / "docs"


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def normalized(data, path):
    return data if path.suffix in (".wav", ".jpg", ".png") else data.replace(b"\r\n", b"\n")


def check_bundle():
    entry = (SKILL / "SKILL.md").read_text("utf8")
    need(entry.startswith("---\nname: pixel-explainer\ndescription: "), "Skill frontmatter")
    files = {
        p.relative_to(SKILL.parent).as_posix(): p
        for p in SKILL.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    with zipfile.ZipFile(SITE / "pixel-explainer.zip") as z:
        for member in ("scripts/atlas.py", "scripts/atlas_review.py", "references/atlas.md",
                       "scripts/films.py", "scripts/compare_films.py", "references/batch.md",
                       "scripts/doctor.py", "scripts/gallery.py", "scripts/gallery.html"):
            need("pixel-explainer/" + member in files, f"Missing batch skill file {member}")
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


def check_showcase():
    watch = SITE / "watch"
    for name in ("index.html", "watch.css", "watch.js", "catalog.js"):
        need((watch / name).is_file(), f"Missing watch/{name}")
    need((watch / "catalog.js").read_text("utf8") == showcase.catalog(), "Run tools/readmes.py")
    films = list(showcase.films())
    ids = {film["id"] for film in films}
    need(len(ids) == len(films) == 64, "Expected 64 distinct films in the watch queue")
    previews = watch / "previews"
    need({p.stem for p in previews.glob("*.webp")} == ids, "Watch preview IDs")
    for key in sorted(ids):
        path = previews / f"{key}.webp"
        with Image.open(path) as im:
            need(im.format == "WEBP" and im.size == (200, 250) and im.n_frames > 1, str(path))
            for frame in range(im.n_frames):
                im.seek(frame)
                im.load()
    for lang, name in (("en", "README.md"), ("zh", "README.zh-CN.md")):
        text = (ROOT / name).read_text("utf8")
        need(text == readmes.readme(lang), f"Run tools/readmes.py to update {name}")
        gallery, marker, _ = text.partition('<a id="start"></a>')
        cards = re.findall(r"<td\b[^>]*>(.*?)</td>", gallery, re.S)
        need(marker and len(cards)==len(films)+len(landscapes.IDS), f"{name}: expected 98 cards before #start")
        first = len(dict(showcase.SECTIONS)["fantasy"])
        end = first + len(landscapes.IDS)
        need(first == 20 and gallery.index('id="fantasy"') < gallery.index('id="atlas"'), name)
        for key,card in zip(landscapes.IDS,cards[first:end]):
            base=showcase.PUBLIC+"atlas/"
            links=[unescape(u) for u in re.findall(r'<a href="([^"]+)"',card)]
            need(links==[base+f"?id={key}&lang={lang}",base+f"zh/{key}.mp4",base+f"en/{key}.mp4"],key)
            need(f'src="docs/atlas/{key}.webp"' in card,key)
        cards=cards[:first]+cards[end:]
        for film, card in zip(films, cards):
            key = film["id"]
            player = f"{showcase.PUBLIC}watch/?id={key}&lang={lang}"
            direct = {showcase.PUBLIC + film[v + "Path"].removeprefix("../") for v in ("en", "zh")}
            links = [unescape(url) for url in re.findall(r'<a href="([^"]+)"', card)]
            need(len(links) == 3 and links[0] == player and set(links[1:]) == direct, f"{name}: links for {key}")
            need(f'src="docs/watch/previews/{key}.webp"' in card, f"{name}: cover for {key}")
    print("OK: 98 animated covers, 98 player links and 196 MP4 links per README")


def check_prompts():
    folder = SITE / "prompts"
    directions = json.loads((SKILL / "assets/directions.json").read_text("utf8"))
    need(len(directions) == len({row["id"] for row in directions}) == 62, "Gallery cue count")
    for row in directions:
        key = row["id"]
        duration = {"moon": 9, "shadow": 10}.get(key, 30 if key < "31" else 36 if key < "40" else 5)
        start, point, end = row["focus"]
        need(0 <= start < point < end <= duration, f"Shot loop outside timeline for {key}")
        for lang in ("en", "zh"):
            need(bool(row["shot_" + lang].strip()), f"Missing {lang} shot note for {key}")
    need((folder / "prompts.js").read_text("utf8") == library(), "Run tools/prompts.py")
    need("prompts.js" in (folder / "index.html").read_text("utf8"), "Prompt gallery")
    for lang in ("en", "zh"):
        need((folder / f"{lang}.md").read_text("utf8") == booklet(lang), f"Outdated {lang} prompts")
    print("OK: 62 bilingual create and polish pairs, topic templates, gallery data and Markdown")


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
            need(showcase.PUBLIC + movie in page, movie)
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
        need(all(f"{showcase.PUBLIC}night/{file}" in text for file in rows), str(path))
    print("OK: Moonbound, 20 films, 9 styles in two languages")


def check_fantasy():
    home = SKILL / "assets/fantasy"
    site = SITE / "fantasy"
    keys = {str(i) for i in range(40, 60)}
    entries = json.loads((ROOT / "fantasy-checks.json").read_text("utf8"))
    expected = {f"{lg}/{key}.mp4" for lg in ("zh", "en") for key in keys}
    need(len(entries) == 40 and {r["file"] for r in entries} == expected, "Expected 20 pairs of 3D films")
    need(len({r["sha256"] for r in entries}) == 40, "Duplicate 3D movie")
    need(
        {p.relative_to(site).as_posix() for p in site.glob("*/*.mp4")} == expected,
        "Unexpected gallery video",
    )
    tracks = {}
    for row in entries:
        path = site / row["file"]
        need(
            path.stat().st_size == row["bytes"] < 50_000_000
            and hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"],
            str(path),
        )
        need(
            (row["frames"], row["fps"], row["format"], row["seconds"]) == (150, 30, "720x1280", 5),
            str(path),
        )
        tracks.setdefault(path.stem, set()).add(row["audio_sha256"])
        for angle in ("", "-train", "-wide"):
            with Image.open(path.with_name(path.stem + angle + ".jpg")) as poster:
                need(poster.size == (450, 800), str(path))
                poster.verify()
    need(
        all(len(v) == 1 for v in tracks.values()) and len({next(iter(v)) for v in tracks.values()}) == 20,
        "Expected one distinct soundtrack per fantasy world",
    )
    with Image.open(site / "preview.webp") as preview:
        need(preview.n_frames == 48, "Fantasy preview frames")
    for path in (ROOT / "README.md", ROOT / "README.zh-CN.md"):
        text = path.read_text("utf8")
        need(all(f"{showcase.PUBLIC}fantasy/{movie}" in text for movie in expected), str(path))
    for path in (
        "render.py",
        "requirements.txt",
        "score.py",
        "foley.py",
        "three/LICENSE",
        "three/build/three.core.js",
        "three/build/three.module.js",
        "three/examples/jsm/geometries/RoundedBoxGeometry.js",
    ):
        need((home / path).is_file(), path)
    for vol in ("vol1", "vol2", "vol3"):
        for filename in (
            "index.html",
            "pilot.js",
            "bridge.js",
            "balloon.js",
            "look.js",
            "valley.js",
            "loco.js",
            "sound.py",
        ):
            need((home / vol / filename).is_file(), vol + "/" + filename)
    need("../prompts/prompts.js" in (site / "index.html").read_text("utf8"), "Fantasy catalog")
    need("fantasy/index.html" in (SITE / "index.html").read_text("utf8"), "Missing Fantasy link")
    print("OK: Fantasy Express, 20 3D scenes, 40 videos, 20 scores and 120 shot posters")


if __name__ == "__main__":
    check_prompts()
    check_bundle()
    check_links()
    check_showcase()
    check_media()
    check_stories()
    check_fantasy()
    landscapes.verify()
    print("OK: local links, catalog, posters, README animations, skill archive, subtitles and video hashes")
