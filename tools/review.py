"""Build a local, synchronized before/after player for two sets of bilingual masters."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "skills/pixel-explainer/assets/directions.json"


def build(science_before, science_after, story_before, story_after, output, partial=False, fantasy=None):
    items = []
    for item in json.loads(BOOK.read_text(encoding="utf8")):
        key = item["id"]
        if key.isdigit() and int(key) >= 40:
            if not fantasy:
                continue
            old, new = fantasy
        elif key.isdigit() and int(key) >= 31:
            old, new = story_before, story_after
        else:
            old, new = science_before, science_after
        files = [p / lang / (key + ".mp4") for p in (old, new) for lang in ("en", "zh")]
        files.extend(new / lang / (key + ".jpg") for lang in ("en", "zh"))
        missing = [p for p in files if not p.is_file()]
        if missing:
            if partial:
                continue
            raise FileNotFoundError(str(missing[0]))
        if files[0].samefile(files[2]):
            raise ValueError("Use different input folders for each version")
        row = {k: item[k] for k in ("id", "en", "zh")}
        for field, folder in (("before", old), ("after", new)):
            relative = os.path.relpath(folder.resolve(), output.resolve().parent)
            row[field] = quote(Path(relative).as_posix(), safe="/.")
        items.append(row)
    if not items:
        raise ValueError("No pairs available")
    if output.suffix.lower() != ".html":
        raise ValueError("Choose an .html destination")
    page = Path(__file__).with_name("review.html").read_text(encoding="utf-8-sig")
    data = json.dumps(items, ensure_ascii=False).replace("<", r"\u003c")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page.replace("/*FILMS*/[]", data), encoding="utf8")
    print(f"{len(items)} bilingual pairs in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("science_before", "science_after", "story_before", "story_after", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--partial", action="store_true", help="Preview complete pairs during rendering")
    parser.add_argument(
        "--fantasy", nargs=2, type=Path, metavar=("BEFORE", "AFTER"), help="Include the fantasy 3D volumes"
    )
    build(**vars(parser.parse_args()))
