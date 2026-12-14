"""Find, preview, render and compare the bundled films from one entry point."""

import argparse
import hashlib
import json
from importlib.util import find_spec
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from brief import INDEX, prompt

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS, ASSETS = ROOT / "scripts", ROOT / "assets"
GROUPS = {
    "science": [f"{n:02}" for n in range(31)],
    "moonbound": [str(n) for n in range(31, 40)],
    "fantasy": [str(n) for n in range(40, 60)],
    "bonus": ["moon", "shadow"],
}
FAMILY = {key: name for name, keys in GROUPS.items() for key in keys}
ALIASES = {"a": "moon", "b": "shadow", "科普": "science", "奔月": "moonbound",
           "魔幻": "fantasy", "3d": "fantasy", "番外": "bonus", "全部": "all"}


def resolve(value, search=False):
    word = value.strip().casefold().removeprefix("#")
    word = ALIASES.get(word, word)
    if word == "all":
        return list(INDEX)
    if word in GROUPS:
        return GROUPS[word]
    if word.zfill(2) in INDEX and word:
        return [word.zfill(2)]
    span = re.fullmatch(r"([0-9]{1,2})[-–]([0-9]{1,2})", word)
    if span:
        first, last = map(int, span.groups())
        if first <= last <= 59:
            return [f"{n:02}" for n in range(first, last + 1)]
        raise ValueError("Use an ascending range within 00–59.")
    candidates = list(INDEX)
    # Allow the series name next to the title, for example 番外月相 or 月相番外.
    for alias, group in ALIASES.items():
        if alias.isascii() or group not in GROUPS:
            continue
        if word.startswith(alias) or word.endswith(alias):
            word = word.removeprefix(alias).removesuffix(alias).strip()
            candidates = GROUPS[group]
            break
    matches = [key for key, item in INDEX.items() if key in candidates
               and word and any(word in item[lang].casefold() for lang in ("zh", "en"))]
    if search or len(matches) == 1:
        return matches
    exact = [key for key in matches if word in (INDEX[key]["zh"], INDEX[key]["en"].casefold())]
    if len(exact) == 1:
        return exact
    if matches:
        raise ValueError(f"Ambiguous title {value!r}. Choose one ID from {', '.join(matches)}.")
    raise ValueError(f"No match for {value!r}. Run films.py list to see the available IDs.")


def digest(path):
    with path.open("rb") as reader:
        return hashlib.file_digest(reader, "sha256").hexdigest()


def dependencies(keys):
    """Check the requested routes before spending time on any of the renders."""
    required = {"PIL": "Pillow", "numpy": "numpy", "imageio_ffmpeg": "imageio-ffmpeg"}
    if any(FAMILY[k] == "moonbound" or k == "shadow" or
           (FAMILY[k] == "science" and k != "00") for k in keys):
        required["skia"] = "skia-python"
    if any(FAMILY[k] == "fantasy" for k in keys):
        required["playwright"] = "playwright"
    missing = [pkg for module, pkg in required.items() if find_spec(module) is None]
    if missing:
        raise RuntimeError(f'Missing {", ".join(missing)}. Use "{sys.executable}" -m pip install '
                           + " ".join(missing))


def revision():
    """Fingerprint the renderer, built-in plans, sound and art, once per batch."""
    value = hashlib.sha256()
    for folder in (ASSETS, SCRIPTS):
        for path in sorted(folder.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                value.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
                value.update(bytes.fromhex(digest(path)))
    return value.hexdigest()


def current(record, out, signature):
    if not record.is_file():
        return False
    try:
        info = json.loads(record.read_text("utf8"))
        if info["signature"] != signature or not info["files"]:
            return False
        for name, expected in info["files"].items():
            path = (out / name).resolve()
            if not path.is_relative_to(out) or not path.is_file() or digest(path) != expected:
                return False
        return True
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        return False


def build(key, opts, version):
    out = opts.out
    family = FAMILY[key]
    draft = opts.mode == "draft"
    langs = ("zh", "en") if opts.lang == "both" else (opts.lang,)
    signature = [version, key, opts.mode, opts.lang]
    if family == "fantasy":
        signature.extend([opts.browser, opts.software])
    record = out / ".films" / f"{key}-{opts.mode}-{opts.lang}.json"
    if opts.resume and current(record, out, signature):
        print(f"{key}  verified, skipping", flush=True)
        return

    def run(script, *args):
        cmd = [sys.executable, "-B", str(script), *map(str, args)]
        if draft:
            cmd.append("--draft")
        subprocess.run(cmd, check=True)

    print(f"{key}  {INDEX[key]['zh']} / {INDEX[key]['en']}", flush=True)
    with tempfile.TemporaryDirectory(dir=out, prefix=f".{key}-") as temp:
        dest = Path(temp)
        if family == "bonus":
            for lang in langs:
                stage = dest / "projects" / lang / key
                plan = "plan.json" if lang == "zh" else "en.json"
                run(SCRIPTS / "studio.py", ASSETS / key, stage, "--plan", plan, "--speech", "demo")
                target = dest / lang
                target.mkdir(exist_ok=True)
                (stage / "preview.jpg").replace(target / f"{key}-preview.jpg")
                if not draft:
                    (stage / "film.mp4").replace(target / f"{key}.mp4")
        elif family == "fantasy":
            extra = ["--software"] if opts.software else []
            run(ASSETS / "fantasy/render.py", dest, key, "--lang", opts.lang, "--browser", opts.browser, *extra)
        else:
            script = SCRIPTS / "demo.py" if family == "science" else ASSETS / "nightshift/render.py"
            run(script, dest, key, "--lang", opts.lang)

        for lang in langs:
            expected = dest / lang / f"{key}.mp4"
            if draft:
                if family == "fantasy":
                    expected = dest / "boards" / f"{key}.jpg"
                else:
                    suffix = "board" if family == "moonbound" else "preview"
                    expected = dest / lang / f"{key}-{suffix}.jpg"
            if not expected.is_file() or not expected.stat().st_size:
                raise RuntimeError(f"Missing output {expected.name}")
            note = dest / "briefs" / lang / f"{key}.md"
            note.parent.mkdir(parents=True, exist_ok=True)
            titles = ("创作", "精修") if lang == "zh" else ("Create", "Polish")
            text = "\n\n".join(f"## {title}\n\n{prompt(key, lang, mode=mode)}"
                               for title, mode in zip(titles, ("create", "polish")))
            note.write_text(text + "\n", encoding="utf8")

        # Only publish a preset after all requested languages have succeeded.
        files = {}
        for path in sorted(dest.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(dest)
            target = out / rel
            if not target.resolve().is_relative_to(out):
                raise ValueError(f"Output escapes destination: {rel}")
            target.parent.mkdir(parents=True, exist_ok=True)
            files[rel.as_posix()] = digest(path)
            path.replace(target)
        record.parent.mkdir(exist_ok=True)
        pending = dest / "record.json"
        pending.write_text(json.dumps({"signature": signature, "files": files}, indent=2), encoding="utf8")
        pending.replace(record)
        print(f"{key}  saved {len(files)} files", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest="mode", required=True)
    listing = commands.add_parser("list", help="Filter the bilingual catalog by name, number or series")
    listing.add_argument("query", nargs="?", default="all")
    check = commands.add_parser("doctor", help="Test the selected renderers locally without installing packages")
    check.add_argument("ids", nargs="*", default=["all"])
    check.add_argument("--browser", choices=["auto", "edge", "chromium"], default="auto")
    check.add_argument("--software", action="store_true")
    room = commands.add_parser("gallery", help="Build an offline bilingual gallery in an output folder")
    room.add_argument("folder", type=Path)
    room.add_argument("ids", nargs="*", default=["all"], help="Optional presets or ranges")
    room.add_argument("--before", type=Path, help="An earlier batch with the same folder layout")
    room.add_argument("--lang", choices=["zh", "en"], default="zh", help="Initial interface language")
    for name in ("draft", "render"):
        cmd = commands.add_parser(name, help="Storyboard only" if name == "draft" else "Export preset MP4s")
        cmd.add_argument("ids", nargs="+", help="IDs, ranges, titles or groups: science moonbound fantasy bonus all")
        cmd.add_argument("--out", type=Path, required=True)
        cmd.add_argument("--lang", choices=["zh", "en", "both"], default="both")
        cmd.add_argument("--jobs", type=int, default=1, help="Concurrent 2D presets. 3D presets run serially.")
        cmd.add_argument("--browser", choices=["auto", "edge", "chromium"], default="auto")
        cmd.add_argument("--software", action="store_true", help="Use the software 3D renderer")
        cmd.add_argument("--resume", action="store_true", help="Skip matching, hash-verified outputs")
        cmd.add_argument("--plan", action="store_true", help="Print selections without starting any renderer")
    compare = commands.add_parser("compare", help="Inspect two real cuts at matching times")
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)
    compare.add_argument("--out", type=Path, required=True)
    compare.add_argument("--at", type=float, nargs="+", help="Optional timestamps in seconds")
    opts = ap.parse_args()
    try:
        if opts.mode in ("doctor", "gallery"):
            keys = list(dict.fromkeys(k for token in opts.ids for k in resolve(token)))
            if opts.mode == "doctor":
                from doctor import run
                if not run(keys, opts.browser, opts.software):
                    raise SystemExit(1)
            else:
                from gallery import gallery
                print(gallery(opts.folder, keys, FAMILY, opts.before, opts.lang))
            return
        if opts.mode == "compare":
            dependencies([])
            from compare_films import compare
            compare(opts.before, opts.after, opts.out, opts.at)
            print(opts.out.resolve())
            return
        if opts.mode == "list":
            keys = resolve(opts.query, search=True)
            if not keys:
                ap.error(f"No matching title for {opts.query!r}")
        else:
            if opts.jobs < 1:
                ap.error("--jobs must be positive")
            keys = list(dict.fromkeys(k for token in opts.ids for k in resolve(token)))
        for key in keys:
            print(f"{key:6} {FAMILY[key]:10} {INDEX[key]['zh']} / {INDEX[key]['en']}")
        if opts.mode == "list" or opts.plan:
            return
        dependencies(keys)
        opts.out = opts.out.expanduser().resolve()
        if opts.out == ROOT or opts.out.is_relative_to(ASSETS) or opts.out.is_relative_to(SCRIPTS):
            ap.error("Choose a destination outside the renderer and asset folders.")
        opts.out.mkdir(parents=True, exist_ok=True)
        version = revision()
        with ThreadPoolExecutor(max_workers=opts.jobs) as workers:
            jobs = [workers.submit(build, k, opts, version) for k in keys if FAMILY[k] != "fantasy"]
            for job in jobs:
                job.result()
        for key in keys:
            if FAMILY[key] == "fantasy":
                build(key, opts, version)
        print(f"{len(keys)} presets · {opts.out}")
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
