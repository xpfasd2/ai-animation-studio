"""Build a portable, offline screening room for a batch, without copying movies."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote

from brief import INDEX, prompt

HERE = Path(__file__).resolve().parent
MARKER = "<!-- pixel-explainer gallery -->"
LANGS = ("zh", "en")


def file_for(root, key, lang, kind="video"):
    """Support a mixed batch, one collection, or a directory of the three collections."""
    collection = "hd" if not key.isdecimal() or int(key) < 31 else (
        "moonbound" if int(key) < 40 else "fantasy"
    )
    if kind == "board":
        names = (f"{lang}/{key}-preview.jpg", f"{lang}/{key}-board.jpg", f"boards/{key}.jpg")
    elif kind == "cover":
        names = (f"{lang}/{key}.jpg",)
    else:
        names = (f"{lang}/{key}.mp4",)
    for folder in (root, root / collection):
        for name in names:
            f = folder / name
            if f.is_file() and f.stat().st_size and f.resolve().is_relative_to(root):
                return f


def gallery(root, keys, groups, before=None, lang="zh"):
    root = root.expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Give the batch output directory")
    if before:
        before = before.expanduser().resolve(strict=True)
        if before == root or not before.is_dir():
            raise ValueError("Use a separate directory for the previous batch")

    def url(path):
        if path:
            try:
                return quote(Path(os.path.relpath(path, root)).as_posix(), safe="/")
            except ValueError:
                return path.as_uri()

    rows, videos, pairs = [], 0, 0
    for key in keys:
        item = INDEX[key]
        editions = {}
        for lg in LANGS:
            movie = file_for(root, key, lg)
            board = file_for(root, key, lg, "board")
            if not movie and not board:
                continue
            old = file_for(before, key, lg) if before and movie else None
            if old and old.samefile(movie):
                old = None
            pairs += bool(old)
            videos += bool(movie)
            editions[lg] = dict(
                src=url(movie), board=url(board), old=url(old),
                cover=url(file_for(root, key, lg, "cover")),
                cue=item["shot_" + lg], create=prompt(key, lg),
                polish=prompt(key, lg, mode="polish"),
            )
        if editions:
            clean = file_for(root, key, "clean") if groups[key] == "fantasy" else None
            rows.append(dict(id=key, zh=item["zh"], en=item["en"], group=groups[key],
                             focus=item["focus"], editions=editions, clean=url(clean)))

    if not rows:
        raise ValueError("No selected MP4s or boards. Use the folder passed to --out.")
    if before and not pairs:
        raise ValueError("No matching earlier movies. Check IDs and language folders.")
    target = root / "screening-room.html"
    if target.is_symlink():
        raise ValueError("Choose an output directory without a linked screening-room.html")
    if target.exists():
        with target.open("rb") as reader:
            if MARKER.encode() not in reader.read(120):
                raise ValueError(f"Another file already exists at {target}")
    # Embed data as inert JSON. No fetching local files or injecting prompt HTML.
    data = json.dumps(dict(rows=rows, lang=lang), ensure_ascii=False).replace("<", "\\u003c")
    text = (HERE / "gallery.html").read_text("utf8").replace("__FILMS_JSON__", data)
    with NamedTemporaryFile("w", encoding="utf8", dir=root, delete=False) as f:
        temp = Path(f.name)
        f.write(text)
    try:
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)
    print(f"{len(rows)} titles · {videos} videos · {pairs} pairs")
    return target
