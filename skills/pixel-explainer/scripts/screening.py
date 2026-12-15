"""Build a bilingual screening page from existing films, optionally with a synced baseline."""
import argparse
import json
import os
from pathlib import Path
from urllib.parse import quote

import atlas
import brief


def entries():
    titles = {
        "night-reel": (["奔月合集", "Moonbound reel"], [4, 16, 32]),
        "reel": (["凝露合集", "Condensation reel"], [1.5, 24.8, 28.5]),
    }
    wide = atlas.catalog()
    groups = [
        ("fantasy", [str(n) for n in range(40, 60)]),
        ("atlas", list(wide)),
        ("night", [str(n) for n in range(31, 40)] + ["night-reel"]),
        ("", [f"{n:02}" for n in range(31)] + ["moon", "shadow", "reel"]),
    ]
    for folder, keys in groups:
        for key in keys:
            if key in wide:
                title, times = wide[key]["title"], wide[key]["focus"]
            elif key in titles:
                title, times = titles[key]
            else:
                item = brief.INDEX[key]
                title = [item["zh"], item["en"]]
                times = list(item["focus"])
                if folder == "night":
                    times += [31.5, 34.9]
                elif not folder and key.isdigit():
                    times += [24.8, 28.5]
                elif folder == "fantasy":
                    times = [0.8, *times, 4.2]
            fps = 30 if folder in ("fantasy", "night") else 24
            yield dict(key=key, title=title, fps=fps, folder=folder, notes=brief.CUT_NOTES[key],
                       frames=sorted({round(t*fps) for t in times}))


def build(root, before, out):
    if out.suffix.lower() != ".html":
        raise ValueError("Choose an HTML file for --out")

    def url(path):
        return quote(Path(os.path.relpath(path, out.parent)).as_posix())

    films = []
    for item in entries():
        name = "reel" if item["key"] == "night-reel" else item["key"]
        for lang in ("zh", "en"):
            path = Path(item["folder"]) / lang / (name + ".mp4")
            if not (root / path).is_file():
                continue
            item[lang] = [url(root / path)]
            if before:
                if not (before / path).is_file():
                    raise FileNotFoundError(before / path)
                item[lang].append(url(before / path))
        if "en" in item or "zh" in item:
            films.append(item)
    if not films:
        raise ValueError(f"No catalog films under {root}")
    template = Path(__file__).with_suffix(".html").read_text("utf8")
    data = json.dumps(films, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("__FILMS__", data), encoding="utf8", newline="\n")
    print(f"{len(films)} films, {sum(k in f for f in films for k in ('zh','en'))} editions → {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.root, args.before, args.out)
