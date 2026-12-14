"""Shared order, metadata and paths for the README cards and the web player."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
PUBLIC = "https://xpfasd2.github.io/ai-animation-studio/"
WATCH = SITE / "watch"
DIRECTIONS = ROOT / "skills/pixel-explainer/assets/directions.json"
TITLES = {row["id"]: row for row in json.loads(DIRECTIONS.read_text("utf8"))}
TITLES.update(
    R1={"en": "Science Reel", "zh": "科普混剪"},
    R2={"en": "Moonbound Reel", "zh": "奔月混剪"},
)
SECTIONS = (
    ("fantasy", [str(i) for i in range(40, 60)]),
    ("moonbound", [str(i) for i in range(31, 40)] + ["R2"]),
    ("gallery", [f"{i:02}" for i in range(31)] + ["R1"]),
    ("bonus", ["moon", "shadow"]),
)


def films():
    for section, keys in SECTIONS:
        folder = {"fantasy": "fantasy/", "moonbound": "night/"}.get(section, "")
        for key in keys:
            stem = "reel" if key in ("R1", "R2") else key
            seconds = {"fantasy": 5, "moonbound": 36, "gallery": 30}.get(section)
            yield {
                "id": key,
                "zh": TITLES[key]["zh"],
                "en": TITLES[key]["en"],
                "seconds": seconds or {"moon": 9, "shadow": 10}[key],
                "enPath": f"../{folder}en/{stem}.mp4",
                "zhPath": f"../{folder}zh/{stem}.mp4",
            }


def catalog():
    return "const FILMS = " + json.dumps(list(films()), indent=2, ensure_ascii=False) + ";\n"


def save_catalog():
    WATCH.mkdir(parents=True, exist_ok=True)
    (WATCH / "catalog.js").write_text(catalog(), encoding="utf8")


if __name__ == "__main__":
    save_catalog()
