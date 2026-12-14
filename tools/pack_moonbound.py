"""Pack the verified 1080p films and an offline bilingual player, without external resources."""

import hashlib
import json
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

if __package__:
    from .masters import add_prompts
else:
    from masters import add_prompts

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/night"


def pack(folder, out):
    if out.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("Keep the HD zip outside the source tree")
    expected = {f"{lang}/{key}.mp4" for key in [*range(31, 40), "reel"] for lang in ["zh", "en"]}
    movies = {
        row["file"]: row for row in json.loads((folder / "checks.json").read_text(encoding="utf8"))
    }
    if set(movies) != expected:
        raise ValueError("Regenerate the masters and reports with night.py")
    prefix = "Moonbound-HD/"
    tmp = out.with_suffix(".tmp.zip")
    with ZipFile(tmp, "w", compression=ZIP_STORED, allowZip64=True) as archive:
        page = (SITE / "index.html").read_text(encoding="utf8")
        page = page.replace("../prompts/index.html", "prompts/index.html")
        archive.writestr(prefix + "index.html", page, compress_type=ZIP_DEFLATED)
        archive.write(SITE.parent / "mark.svg", prefix + "mark.svg", compress_type=ZIP_DEFLATED)
        add_prompts(archive, prefix, moonbound=True)
        archive.write(SITE.parent / "pixel-explainer.zip", prefix + "pixel-explainer.zip")
        archive.write(ROOT / "LICENSE", prefix + "LICENSE")
        archive.write(folder / "checks.json", prefix + "checks.json")
        archive.write(folder / "styles.jpg", prefix + "styles.jpg")
        for name, row in sorted(movies.items()):
            movie = folder / name
            if (
                row["format"] != "1080x1920"
                or hashlib.sha256(movie.read_bytes()).hexdigest() != row["sha256"]
            ):
                raise ValueError(name)
            archive.write(movie, prefix + name)
            archive.write(movie.with_suffix(".jpg"), prefix + name[:-4] + ".jpg")
        archive.writestr(
            prefix + "START-HERE.txt",
            "解压后用浏览器打开 index.html。中文在 zh，英文在 en。每个目录有 9 部短片与 1 部混剪。可切换语言、单片播放或双片同步对照。\n"
            "打开 prompts/index.html，选择生成或精修，查看九组双语提示词。请保留完整目录结构。\n"
            "人物无对白。两种语言的角色名牌和片尾文字分别绘制，每款有独立的原创配乐和音效。制作说明及来源见 pixel-explainer.zip 中的 references/moonbound.md 和 NOTICES.md。\n\n"
            "Unzip and open index.html. Each language folder has nine films and one reel. Switch languages and compare synchronized cuts in the player.\n"
            "Choose Create or Polish in prompts/index.html to edit nine bilingual prompt pairs. Keep all folders together.\n"
            "The characters never speak. The moving labels and final text are localized. Each film has original music and Foley. See the guide and notices in the skill ZIP.\n",
        )
    with ZipFile(tmp) as z:
        if z.testzip() is not None or len(z.namelist()) != 49:
            raise RuntimeError("Invalid gallery archive")
    tmp.replace(out)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("masters", type=Path)
    p.add_argument("zipfile", type=Path)
    args = p.parse_args()
    pack(args.masters, args.zipfile)
