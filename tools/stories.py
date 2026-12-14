"""Build two additional bilingual examples and check their timing."""

import sys
import argparse
import subprocess as sp
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tempfile
import shutil
import json
from web import ASSETS, DOCS, FF, LANGS, transcode
from PIL import Image


def make(job):
    masters, topic, lang = job
    home = ASSETS.parent
    out = masters / lang
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as folder:
        tmp = Path(folder)
        plan = "plan.json" if lang == "zh" else "en.json"
        sp.run(
            [
                sys.executable,
                "-B",
                str(home / "scripts/studio.py"),
                str(ASSETS / topic),
                str(tmp),
                "--speech",
                "demo",
                "--plan",
                plan,
            ],
            check=True,
        )
        (tmp / "film.mp4").replace(out / (topic + ".mp4"))
        Image.open(tmp / "cover.png").convert("RGB").save(out / (topic + ".jpg"), quality=93)
        report = json.loads((tmp / "checks.json").read_text(encoding="utf8"))
        if report["frames"] != {"moon": 216, "shadow": 240}[topic]:
            raise RuntimeError(report)
        shutil.copyfile(tmp / "captions.srt", DOCS / lang / (topic + ".srt"))
    transcode(masters, lang, topic)
    sp.run(
        [FF, "-v", "error", "-xerror", "-i", str(DOCS / lang / (topic + ".mp4")), "-f", "null", "-"],
        check=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("masters", type=Path)
    args = p.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(make, [(args.masters, topic, lg) for topic in ("moon", "shadow") for lg in LANGS]))
