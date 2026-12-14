"""Build and validate the offline prompt library with the standard library."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/pixel-explainer"
sys.path.insert(0, str(SKILL / "scripts"))
from brief import catalog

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
        prompts = {row["prompt_" + lang] for row in items}
        topics = {row["topic_" + lang] for row in items}
        if len(topics) != len(ids) or any(t.count("__TOPIC__") != 1 for t in topics):
            raise ValueError(f"Invalid topic template for {lang}")
        if len(prompts) != len(ids) or not all("$pixel-explainer" in p and len(p) > 145 for p in prompts):
            raise ValueError(f"Incomplete {lang} prompts")
    return "const PROMPTS = " + json.dumps(items, ensure_ascii=False, indent=2) + ";\n"


def booklet(lang):
    """GitHub can display Markdown even when the interactive gallery is offline."""
    zh = lang == "zh"
    title = "62 条动画提示词" if zh else "62 animation briefs"
    rows = catalog()
    parts = [
        "# " + title,
        "[English](en.md) · [简体中文](zh.md) · [Pixel Explainer](../../README.md)",
        (
            "点击编号跳到提示词。整段复制给已安装 Skill 的助手，或在本地打开 [提示词库](index.html) 预览和改写。"
            if zh
            else "Jump to an ID. Copy its brief into a session with the skill installed, or open the "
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
        parts.append("> " + item["prompt_" + lang].replace("\n\n", "\n>\n> "))
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(library(), encoding="utf8")
    for language in ("zh", "en"):
        (OUTPUT.parent / f"{language}.md").write_text(booklet(language), encoding="utf8")
    print("62 bilingual briefs written to docs/prompts/prompts.js")
