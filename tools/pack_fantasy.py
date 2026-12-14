"""Pack the bilingual fantasy gallery and all 60 full-resolution cuts for offline use."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

if __package__:
    from .masters import add_prompts
else:
    from masters import add_prompts

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/fantasy"


def pack(folder, out):
    if out.suffix.lower() != ".zip" or out.resolve().is_relative_to((ROOT / "docs").resolve()):
        raise ValueError("Choose a separate master ZIP outside the gallery")
    records = json.loads((folder / "checks.json").read_text(encoding="utf8"))
    expected = {f"{lg}/{key}.mp4" for lg in ("clean", "zh", "en") for key in range(40, 60)}
    if len(records) != 60 or {row["file"] for row in records} != expected:
        raise ValueError("Regenerate the reports with tools/fantasy.py")
    prefix = "Fantasy-3D-HD/"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.zip")
    with ZipFile(tmp, "w", compression=ZIP_STORED, allowZip64=True) as z:
        page = (SITE / "index.html").read_text(encoding="utf8")
        page = page.replace("../prompts/", "prompts/").replace("../mark.svg", "mark.svg")
        z.writestr(prefix + "index.html", page, compress_type=ZIP_DEFLATED)
        add_prompts(z, prefix, fantasy=True)
        for src in (
            ROOT / "LICENSE",
            ROOT / "docs/pixel-explainer.zip",
            ROOT / "docs/mark.svg",
            SITE / "styles.jpg",
            folder / "checks.json",
        ):
            z.write(src, prefix + src.name)
        for entry in records:
            film = folder / entry["file"]
            if (
                entry["format"] != "1080x1920"
                or hashlib.sha256(film.read_bytes()).hexdigest() != entry["sha256"]
            ):
                raise ValueError(f"Changed master {film}")
            z.write(film, prefix + entry["file"])
            if film.parent.name != "clean":
                for angle in ("", "-train", "-wide"):
                    pic = film.with_name(film.stem + angle + ".jpg")
                    z.write(pic, prefix + pic.relative_to(folder).as_posix())
        z.writestr(
            prefix + "START-HERE.txt",
            "解压整个文件夹，打开 index.html 选片。在提示词库中选择生成或精修，也可换主题。"
            "clean 为无字版，zh 和 en 为中英文题字版，三版均保留原创音乐和合成拟音。"
            "安装包内的 references/fantasy.md 包含 Three.js 渲染步骤。\n\n"
            "Extract this folder and open index.html for the gallery. Use Create, Polish or New topic in the prompt library. "
            "The clean, zh and en folders contain text-free, Chinese and English cuts with the same score. "
            "See references/fantasy.md in the included skill ZIP to render the Three.js scenes.\n",
        )
    with ZipFile(tmp) as z:
        if z.testzip() or len(set(z.namelist())) != len(z.namelist()):
            raise RuntimeError("Master ZIP failed integrity checks")
    tmp.replace(out)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("masters", type=Path)
    p.add_argument("archive", type=Path)
    args = p.parse_args()
    pack(args.masters, args.archive)
