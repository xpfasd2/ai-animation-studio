"""Render the twenty fantasy worlds from local Three.js scenes and synthesized scores."""

import argparse
import base64
import subprocess
import sys
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

if __name__ == "__main__":
    sys.dont_write_bytecode = True

import imageio_ffmpeg
from PIL import Image
from score import generate_score, volume

ROOT = Path(__file__).resolve().parent
IDS = tuple(range(40, 60))
POSTER_FRAMES = (18, 74, 127)
ORIGIN = "https://fantasy.invalid/"


def browser_asset(route):
    """Fulfill local module requests inside Playwright without opening a server."""
    request = route.request
    path = urlsplit(request.url).path.lstrip("/")
    source = (ROOT / path).resolve()
    valid = (
        request.method == "GET"
        and request.url.startswith(ORIGIN)
        and source.is_relative_to(ROOT)
        and source.suffix in (".html", ".js")
        and source.is_file()
    )
    if not valid:
        route.abort()
        return
    mime = "text/html" if source.suffix == ".html" else "text/javascript"
    route.fulfill(body=source.read_bytes(), content_type=mime + "; charset=utf-8")


@contextmanager
def webgl(browser, software):
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError as error:
        raise RuntimeError("Install assets/fantasy/requirements.txt to draw the 3D scenes.") from error

    with sync_playwright() as engine:
        args = ["--enable-gpu", "--disable-background-timer-throttling"]
        if software:
            args.append("--use-angle=swiftshader")
        options = ("chromium", "edge") if browser == "auto" else (browser,)
        for name in options:
            try:
                launch = {"channel": "msedge"} if name == "edge" else {}
                instance = engine.chromium.launch(headless=True, args=args, **launch)
                break
            except Error as error:
                if name == options[-1]:
                    raise RuntimeError(
                        "Could not start the selected browser. Install Chromium with "
                        "'python -m playwright install chromium' or select --browser edge."
                    ) from error
        try:
            context = instance.new_context(service_workers="block")
            context.route("**/*", browser_asset)
            yield context
        finally:
            instance.close()


@contextmanager
def scene(context, key, width):
    book, style = volume(key)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    try:
        page.goto(f"{ORIGIN}{book}/index.html?w={width}&style={style}", timeout=120_000)
        if errors or not page.evaluate("window.ready === true"):
            raise RuntimeError(
                f"Could not initialize scene {key}. Check WebGL 2 or try --software.\n"
                + "\n".join(errors)[:2000]
            )

        def capture(frame, png):
            payload = page.evaluate("([f, png]) => window.capture(f, png)", [frame, png])
            if errors:
                raise RuntimeError(f"Scene {key}, frame {frame}: {errors[0]}")
            return base64.b64decode(payload, validate=True)

        yield capture
    finally:
        page.close()


def storyboard(context, key, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    board = Image.new("RGB", (3 * 540 + 16, 960), "#101121")
    with scene(context, key, 540) as capture:
        for j, number in enumerate(POSTER_FRAMES):
            with Image.open(BytesIO(capture(number, True))) as image:
                if image.size != (540, 960):
                    raise RuntimeError(f"Unexpected viewport: {image.size}")
                board.paste(image, (548 * j, 0))
    board.save(target, quality=94, subsampling=0)
    print(f"{key}  {target}", flush=True)


def encode(frames, track, target):
    """Convert the full-range canvas JPEGs to a tagged Rec.709 video."""
    target.parent.mkdir(parents=True, exist_ok=True)
    pending = frames / "encoded.mp4"
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-framerate",
        "30",
        "-start_number",
        "0",
        "-i",
        str(frames / "%03d.jpg"),
        "-i",
        str(track),
        "-vf",
        "scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
        "-t",
        "5",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "4",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-af",
        "volume=2dB",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(pending),
    ]
    subprocess.run(command, check=True)
    pending.replace(target)


def render(context, key, track, out, lang):
    clean = out / "clean" / f"{key}.mp4"
    with TemporaryDirectory(prefix=f"fantasy-{key}-", dir=out) as temporary:
        frames = Path(temporary)
        with scene(context, key, 1080) as capture:
            for i in range(150):
                jpg = capture(i, False)
                if not jpg.startswith(b"\xff\xd8"):
                    raise ValueError(f"Invalid rendering for {key}, frame {i}")
                (frames / f"{i:03d}.jpg").write_bytes(jpg)
                if (i + 1) % 30 == 0:
                    print(f"{key}  {i + 1}/150", flush=True)
        encode(frames, track, clean)
    print(f"{key}  {clean}", flush=True)
    if lang != "clean":
        sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
        from fantasy_titles import localize

        for code in ("zh", "en") if lang == "both" else (lang,):
            target = out / code / f"{key}.mp4"
            target.parent.mkdir(parents=True, exist_ok=True)
            localize(clean, target, str(key), code)
            print(f"{key}  {target}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("ids", nargs="*", type=int, help="40–59. Omit for all twenty.")
    parser.add_argument(
        "--lang",
        choices=["clean", "en", "zh", "both"],
        default="clean",
        help="Always keep the clean master. Optionally add localized MP4s.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true", help="Three camera angles per JPEG board")
    mode.add_argument(
        "--scores-only", action="store_true", help="Generate just the WAV files without a browser"
    )
    parser.add_argument("--browser", choices=["auto", "chromium", "edge"], default="auto")
    parser.add_argument("--software", action="store_true", help="Use software rendering for WebGL 2")
    args = parser.parse_args()
    keys = list(dict.fromkeys(args.ids or IDS))
    if any(key not in IDS for key in keys):
        parser.error("Choose styles 40 through 59")
    out = args.out.resolve()
    if out.is_relative_to(ROOT):
        parser.error("Use an output directory outside assets/fantasy")
    out.mkdir(parents=True, exist_ok=True)
    if not args.draft:
        for key in keys:
            generate_score(key, out / "scores" / f"{key}.wav")
    if args.scores_only:
        return
    with webgl(args.browser, args.software) as context:
        for key in keys:
            if args.draft:
                storyboard(context, key, out / "boards" / f"{key}.jpg")
            else:
                render(context, key, out / "scores" / f"{key}.wav", out, args.lang)


if __name__ == "__main__":
    main()
