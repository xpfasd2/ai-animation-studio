"""Build and validate the offline prompt library with the standard library."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/pixel-explainer"
sys.path.insert(0, str(SKILL / "scripts"))
from brief import INDEX, catalog

OUTPUT = ROOT / "docs/prompts/prompts.js"


def library():
    items = catalog()
    ids = [f"{n:02}" for n in range(60)] + ["moon", "shadow"]
    if [row["id"] for row in items] != ids:
        raise ValueError("Missing or out-of-order prompts")
    styles = json.loads((SKILL / "assets/styles.json").read_text(encoding="utf8"))
    for style, item in zip(styles, items):
        if any(item[k] != style[k] for k in ("id", "zh", "en")):
            raise ValueError(f"Mismatched style {style}")
    for lang in ("en", "zh"):
        for prefix in ("prompt_", "polish_", "topic_", "polish_topic_"):
            field = prefix + lang
            values = [row[field] for row in items]
            if len(set(values)) != len(ids):
                raise ValueError(f"Duplicate {field} prompt")
            for key, value in zip(ids, values):
                if "$pixel-explainer" not in value or len(value) < 145:
                    raise ValueError(f"Incomplete {field} prompt for {key}")
                if value.count("__TOPIC__") != int("topic" in prefix):
                    raise ValueError(f"Invalid topic placeholder for {field} {key}")
        for item in items:
            for kind in ("motion_", "detail_"):
                cue = INDEX[item["id"]][kind + lang]
                for prefix in ("prompt_", "polish_", "topic_", "polish_topic_"):
                    # Scene-specific beats belong only in the original subject.
                    if not cue.strip() or item[prefix + lang].count(cue) != int("topic" not in prefix):
                        raise ValueError(f"Check {kind}{lang} in {item['id']} {prefix}{lang}")
            if item["prompt_" + lang] == item["polish_" + lang]:
                raise ValueError(f"Missing polish direction for {item['id']} {lang}")
            if item["topic_" + lang] == item["polish_topic_" + lang]:
                raise ValueError(f"Missing polish template for {item['id']} {lang}")
    return "const PROMPTS = " + json.dumps(items, ensure_ascii=False, indent=2) + ";\n"


def booklet(lang):
    """GitHub can display Markdown even when the interactive gallery is offline."""
    zh = lang == "zh"
    title = "62 组动画提示词 · 生成与精修" if zh else "62 animation briefs · Create and polish"
    rows = catalog()
    parts = [
        "# " + title,
        "[English](en.md) · [简体中文](zh.md) · [AI Animation Studio](../../README.md)",
        (
            "每部影片有两条提示词。制作新片时复制「生成」，修改已有作品时展开「精修」并提供原片或工程。也可以在 [提示词库](index.html) 换主题。"
            if zh
            else "Choose **Create** for a new film. Expand **Polish** to work on an existing clip or project. Use the "
            "[prompt library](index.html) locally to preview and edit it."
        ),
    ]
    for start, end, heading in [
        (0, 31, "冰汽水" if zh else "Cold cans"),
        (31, 40, "奔月计划" if zh else "Moonbound"),
        (40, 60, "魔幻 3D" if zh else "Fantasy 3D"),
        (60, 62, "番外" if zh else "More subjects"),
    ]:
        links = [f"[{r['id']} {r[lang]}](#p-{r['id']})" for r in rows[start:end]]
        parts.append("**" + heading + "**　" + " · ".join(links))
    for item in rows:
        key = item["id"]
        root = "../"
        if key.isdigit() and int(key) >= 31:
            root += "fantasy/" if int(key) >= 40 else "night/"
        parts.append(f'<a id="p-{key}"></a>\n## {key} · {item[lang]}')
        parts.append(f"[中文 MP4]({root}zh/{key}.mp4) · [English MP4]({root}en/{key}.mp4)")
        parts.append("**生成**" if zh else "**Create**")
        parts.append("> " + item["prompt_" + lang].replace("\n\n", "\n>\n> "))
        label = "精修这支片子" if zh else "Polish this film"
        polish = item["polish_" + lang].replace("\n\n", "\n>\n> ")
        parts.append(
            f'<a id="polish-{key}"></a>\n<details>\n<summary>{label}</summary>\n\n> {polish}\n\n</details>'
        )
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(library(), encoding="utf8")
    for language in ("zh", "en"):
        (OUTPUT.parent / f"{language}.md").write_text(booklet(language), encoding="utf8")
    print("62 bilingual create and polish pairs written to docs/prompts/prompts.js")
