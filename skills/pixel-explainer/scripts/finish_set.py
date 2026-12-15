"""Finish a selection of clean masters. Preflight all editions and resume verified jobs."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

from finish_cut import FF, check_master, render
from screening import build, entries


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, "sha256").hexdigest()


def audio(path):
    return subprocess.check_output([FF, "-v", "error", "-xerror", "-i", str(path),
                                    "-map", "0:a:0", "-c:a", "copy", "-f", "hash",
                                    "-hash", "sha256", "-"]).decode().strip()


def signature():
    scripts = Path(__file__).resolve().parent
    files = [scripts / "finish_cut.py", *sorted(scripts.glob("cut_*.py"))]
    assets = scripts.parent / "assets"
    files += [assets / "light_tracks.json", assets / "atlas/wilds.py"]
    files += sorted((assets / "nightshift").glob("*.py"))
    return sha256("".join(digest(f) for f in files).encode()).hexdigest()


def plan(args):
    catalog = {item["key"]: item["folder"] for item in entries()}
    ids = list(catalog) if args.ids == ["all"] else args.ids
    if len(ids) != len(set(ids)) or not set(ids) <= catalog.keys():
        raise ValueError("Use distinct catalog IDs or 'all' by itself.")
    for path in [args.masters, args.before]:
        if path and (args.out.resolve().is_relative_to(path.resolve()) or
                     path.resolve().is_relative_to(args.out.resolve())):
            raise ValueError("Keep output, masters and baseline in separate folders.")
    if (args.masters / ".finish").exists():
        raise ValueError("These files are already finished. Select the original masters.")
    jobs, issues = [], []
    version = signature()
    for key in ids:
        for lang in ("zh", "en") if args.lang == "both" else (args.lang,):
            name = "reel" if key == "night-reel" else key
            relative = Path(catalog[key]) / lang / (name+".mp4")
            source = args.masters / relative
            if not source.exists():
                source = args.masters / lang / (key+".mp4")
            target = args.out / relative
            receipt = args.out / ".finish" / lang / (key+".json")
            if not source.is_file():
                issues.append(f"Missing master for {key}/{lang} ({relative})")
                continue
            if args.before and not (args.before / relative).is_file():
                issues.append(f"Missing baseline {relative}")
                continue
            try:
                check_master(key, source)
            except (RuntimeError, ValueError, OSError) as error:
                issues.append(f"{relative}: {error}")
                continue
            spec = dict(id=key, lang=lang, master=digest(source), renderer=version)
            if target.exists():
                if args.resume and receipt.is_file():
                    previous = json.loads(receipt.read_text("utf8"))
                    if (previous.get("spec") == spec and previous.get("sha256") == digest(target)
                            and target.stat().st_size > 0):
                        print("Verified, skipping", relative)
                        continue
                issues.append(f"Existing or stale output {relative}. Choose a fresh directory.")
            else:
                jobs.append((spec, source, target, receipt))
    if issues:
        raise ValueError("Nothing rendered.\n" + "\n".join(issues))
    return jobs


def finish(job):
    spec, source, target, receipt = job
    target.parent.mkdir(exist_ok=True, parents=True)
    receipt.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        output = Path(temp) / target.name
        render(spec["id"], source, output)
        track = audio(output)
        if track != audio(source):
            raise RuntimeError(f"Audio mismatch in {target}")
        report = dict(spec=spec, audio=track, sha256=digest(output))
        record = Path(temp) / "result.json"
        record.write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
        if target.exists():
            raise FileExistsError(target)
        record.replace(receipt)
        output.replace(target)
    return target


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("masters", type=Path)
    cli.add_argument("ids", nargs="+", help="Film IDs or all for the complete 97-title set")
    cli.add_argument("--lang", choices=("zh", "en", "both"), default="both")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--before", type=Path, help="Previous cuts in gallery layout for a synced player")
    cli.add_argument("--jobs", type=int, default=1, choices=range(1, 9))
    cli.add_argument("--resume", action="store_true", help="Skip only unchanged, verified movies")
    cli.add_argument("--plan", action="store_true", help="Check masters without writing any files")
    args = cli.parse_args()
    try:
        jobs = plan(args)
    except (ValueError, OSError) as error:
        cli.error(str(error))
    print(len(jobs), "editions to finish")
    if args.plan:
        for _, source, target, _ in jobs:
            print(source, "→", target)
        return
    if jobs:
        with ProcessPoolExecutor(min(args.jobs, len(jobs))) as pool:
            for index, target in enumerate(pool.map(finish, jobs), 1):
                print(f"{index}/{len(jobs)}", target, flush=True)
    build(args.out, args.before, args.out / "screening.html")


if __name__ == "__main__":
    main()
