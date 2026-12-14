"""Build a local, synchronized before/after player for two sets of bilingual masters."""

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "skills/pixel-explainer/assets/directions.json"


sys.path.insert(0, str(BOOK.parents[1] / "scripts"))
from brief import prompt


def build(
    science_before,
    science_after,
    story_before,
    story_after,
    output,
    partial=False,
    fantasy=None,
    reels=False,
):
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
        row = {k: item[k] for k in ("id", "en", "zh", "focus")}
        for lang in ("zh", "en"):
            row["polish_" + lang] = prompt(key, lang, mode="polish")
        for field, folder in (("before", old), ("after", new)):
            relative = os.path.relpath(folder.resolve(), output.resolve().parent)
            row[field] = quote(Path(relative).as_posix(), safe="/.")
        items.append(row)
    if reels:
        for id_, zh, en, poster, old, new in (
            ("R1", "科普混剪", "Science reel", "00", science_before, science_after),
            ("R2", "奔月混剪", "Moonbound reel", "39", story_before, story_after),
        ):
            clips = [p / lg / "reel.mp4" for p in (old, new) for lg in ("en", "zh")]
            covers = [new / lg / (poster + ".jpg") for lg in ("en", "zh")]
            missing = [path for path in clips + covers if not path.is_file()]
            if missing:
                if partial:
                    continue
                raise FileNotFoundError(str(missing[0]))
            if clips[0].samefile(clips[2]):
                raise ValueError("Use different input folders for each version")
            row = dict(id=id_, zh=zh, en=en, stem="reel", poster=poster,
                       focus=[14.45, 16.8, 18.84] if id_ == "R1" else [24.84, 26.27, 28.4])
            for field, folder in (("before", old), ("after", new)):
                relative = os.path.relpath(folder.resolve(), output.resolve().parent)
                row[field] = quote(Path(relative).as_posix(), safe="/.")
            if id_ == "R1":
                row.update(
                    polish_zh="用 $pixel-explainer 精修 30 秒科普混剪。让 31 种画风各出现一次。保持同一条旁白，按 24 帧时间线核对放大、液桥和镜片三个切点。编号与画风名留在字幕下方，进度线随每段归零。交付中英文 MP4 和剪辑表。",
                    polish_en="Use $pixel-explainer to polish a 30-second science reel. Include each of the 31 styles once. Keep a continuous narration. Check the zoom, liquid bridge and lens cuts at 24 fps. Place the style tag under the captions and reset its timer on each cut. Deliver both languages and the edit list.",
                )
            else:
                row.update(
                    polish_zh="用 $pixel-explainer 精修 36 秒奔月混剪，每四秒换一款画风。维持原来六次试飞的时间和音效，衔接上一镜的运动方向。用九个刻度标出当前段，第六次抵达时留出片尾句。交付中英文 30 帧 MP4 和剪辑表。",
                    polish_en="Use $pixel-explainer to polish the 36-second Moonbound reel. Change style every four seconds without moving the six launches or their sound cues. Carry motion through each cut. Mark the current stop on a nine-part path, clear of the ending line. Deliver both languages at 30 fps and the edit list.",
                )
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
    parser.add_argument("--reels", action="store_true", help="Also compare the science and Moonbound reels")
    parser.add_argument("--partial", action="store_true", help="Preview complete pairs during rendering")
    parser.add_argument(
        "--fantasy", nargs=2, type=Path, metavar=("BEFORE", "AFTER"), help="Include the fantasy 3D volumes"
    )
    build(**vars(parser.parse_args()))
