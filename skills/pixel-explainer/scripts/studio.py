"""Render a trusted Pixel Lab project. Paths may be absolute or relative to cwd."""

import argparse, json, importlib.util, sys, os, subprocess, math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw
import numpy as np
from voice import mix, FF, ff, SR
from soundtrack import compose
from finishing import rise, WORDS

INK = "#102546"
WHITE = "#fffef2"
GOLD = "#ffe964"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/stylebook"))
from font_paths import font_path

FONT = os.environ.get("PIXEL_FONT", "msyhbd.ttc")


@lru_cache(maxsize=256)
def lettering(text, size, color, style, maxwidth):
    # supersample small letters, use true pixel edges on the title's extrusion
    chunks = text.split("*")
    while True:
        font = ImageFont.truetype(font_path(FONT), size)
        widths = [round(font.getlength(k)) for k in chunks]
        w = sum(widths)
        if w <= maxwidth:
            break
        size -= 1
        if size < 16:
            raise ValueError("Too long: " + text)
    border = {"title": 9, "sub": 6, "tag": 4, "plain": 0, "small": 3}[style]
    depth = {"title": 10, "sub": 5, "tag": 3, "plain": 0, "small": 2}[style]
    pad = border + depth + 6
    result = Image.new("RGBA", (w + 2 * pad, 2 * size + 2 * pad))
    draw = ImageDraw.Draw(result)
    for dy, c, stroke in [(depth, "#08152f", border), (0, INK, border), (0, None, 0)]:
        x = pad
        for i, k in enumerate(chunks):
            draw.text(
                (x, pad + size + dy),
                k,
                fill=c or (color if not i % 2 else GOLD),
                anchor="lm",
                font=font,
                stroke_width=stroke,
                stroke_fill=c,
            )
            x += widths[i]
    return result.crop(result.getbbox())


def label(im, x, y, text, size=10, color=WHITE, style="tag", width=198):
    if not text:
        return
    art = lettering(text, round(size * 5), color, style, round(width * 5))
    px, py = round(x * 5 - art.width / 2), round(y * 5 - art.height / 2)
    if px < 0 or px + art.width > im.width or py < 0 or py + art.height > im.height:
        raise ValueError("Off canvas: " + str((x, y, text)))
    im.paste(art, (px, py), art)


def check(plan):
    if not plan["shots"]:
        raise ValueError("empty plan")
    for s in plan["shots"]:
        if (
            not s.get("id")
            or not s.get("action")
            or not s["lines"]
            or not all(l.strip() for l in s["lines"])
        ):
            raise ValueError(s)
        if not 0.6 < s["seconds"] < 180:
            raise ValueError(s)
        for t, effect in s.get("sfx", []):
            if not 0 <= t < s["seconds"] or effect not in ("drop", "zoom", "sparkle", "chill", "pop"):
                raise ValueError(s)


def produce(project, out, mode, draft=False, fps=24, clean=False, manifest="plan.json"):
    out.mkdir(exist_ok=True, parents=True)
    plan = json.loads((project / manifest).read_text(encoding="utf-8-sig"))
    check(plan)
    plan["_project"] = str(project)
    os.environ["PIXEL_LANG"] = "en" if plan.get("voice", "").startswith("en") else "zh"
    sys.path.insert(0, str(project))
    spec = importlib.util.spec_from_file_location("scene", project / "scene.py")
    scene = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scene)
    shots = plan["shots"]
    starts = [0]
    story = ["# " + plan["title"], ""]
    for i, s in enumerate(shots):
        t = starts[-1]
        starts.append(t + s["seconds"])
        joiner = " " if plan.get("voice", "").startswith("en-") else ""
        story.extend(
            [
                f"## {i + 1:02}　{t:g}–{starts[-1]:g} s　" + s.get("heading", "").replace("*", ""),
                "",
                s["action"],
                "",
                joiner.join(s["lines"]),
                "",
            ]
        )
    (out / "storyboard.md").write_text(
        "\n".join(
            story
            + ["## Sources" if joiner else "## 资料", ""]
            + ["- " + v for v in plan.get("sources", [])]
        ),
        encoding="utf-8-sig",
    )
    subs = mix(plan, out, mode, compose)
    duration = starts[-1]

    def frame(t):
        i = max(i for i, b in enumerate(starts[:-1]) if t >= b)
        s = shots[i]
        u = (t - starts[i]) / s["seconds"]
        pic, labels = scene.draw(s, u, t)
        if pic.size == (216, 384):
            im = pic.convert("RGB").resize((1080, 1920), Image.Resampling.NEAREST)
        elif pic.size == (1080, 1920):
            im = pic.convert("RGB")
        else:
            raise ValueError("Use 216 x 384 pixel art or a finished 1080 x 1920 illustration")
        if plan.get("series"):
            label(im, 108, 28, plan["series"], 6.25, WHITE, "small")
        label(im, 108, 54, s.get("heading", ""), 19, WHITE, "title", 194)
        for x, y, txt, *style in labels:
            word = plan.get("labels", {}).get(txt, txt)
            # Labels remain anchored to the same objects across translations.
            if word != txt:
                limit = min(2 * min(x, 216 - x) - 5, plan.get("label_widths", {}).get(txt, 99))
                style = style + [10, WHITE, "tag", limit][len(style) :]
                style[3] = min(limit, style[3])
            label(im, x, y, word, *style)
        if not clean:
            for a, b, txt in subs:
                if a <= t < b:
                    sy = rise(t - a) / 5

                    def accent(line):
                        if "*" in line:
                            return line
                        for word in ("月球","月亮","阳光","影子","左移","右走","shadow","sunlight","moon","left","right",*WORDS):
                            start = line.casefold().find(word.casefold())
                            if start >= 0:
                                return (
                                    line[:start]
                                    + "*"
                                    + line[start : start + len(word)]
                                    + "*"
                                    + line[start + len(word) :]
                                )
                        return line

                    if len(txt) > 26 and " " in txt:
                        cuts = [i for i, k in enumerate(txt) if k == " "]
                        cut = min(cuts, key=lambda i: abs(i - len(txt) / 2))
                        for j, part in enumerate((txt[:cut], txt[cut + 1 :])):
                            label(im, 108, 314 + 15 * j + sy, accent(part), 11.7, WHITE, "sub", 190)
                    else:
                        label(im, 108, 321 + sy, accent(txt.rstrip("，。")), 13.5, WHITE, "sub", 189)
                    break
        return im

    cols = min(4, len(shots))
    sheet = Image.new("RGB", (cols * 276, math.ceil(len(shots) / cols) * 486), INK)
    for i, s in enumerate(shots):
        im = frame(starts[i] + s["seconds"] * s.get("poster", 0.61))
        if not i:
            im.save(out / "cover.png")
        sheet.paste(
            im.resize((270, 480), Image.Resampling.LANCZOS), (i % cols * 276 + 3, i // cols * 486 + 3)
        )
    sheet.save(out / "preview.jpg", quality=94, subsampling=0)
    if draft:
        return
    num = round(duration * fps)
    temp = out / "film.tmp.mp4"
    cmd = [
        FF,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-s",
        "1080x1920",
        "-pix_fmt",
        "rgb24",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(out / "mix.wav"),
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "veryfast",
        "-threads",
        "6",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for f in range(num):
                proc.stdin.write(frame(f / fps).tobytes())
                if f % (fps * 5) == 0:
                    print(f"{f} / {num}", flush=True)
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg failed")
    ff("-xerror", "-i", temp, "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    meta = ff("-i", temp, "-map", "0:v", "-c", "copy", "-f", "framecrc", "-").decode()
    if len([l for l in meta.splitlines() if l and l[0] != "#"]) != num:
        raise ValueError("frame count")
    y = np.frombuffer(ff("-i", temp, "-map", "0:a", "-ac", 1, "-ar", SR, "-f", "f32le", "-"), "<f4")
    if abs(len(y) / SR - duration) > 0.06 or np.max(np.abs(y)) < 0.001:
        raise ValueError("audio check")
    temp.replace(out / "film.mp4")
    report = dict(
        duration=duration,
        frames=num,
        fps=fps,
        size=[1080, 1920],
        audio_seconds=round(len(y) / SR, 3),
        peak_db=round(float(20 * np.log10(np.max(np.abs(y)))), 2),
        subtitles=len(subs),
        speech=mode,
        decode="OK",
    )
    (out / "checks.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(report)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--speech", choices=["local", "kokoro", "files", "demo", "edge", "none"], default="none"
    )
    p.add_argument(
        "--plan", default="plan.json", help="Alternative manifest in the same project, such as en.json"
    )
    p.add_argument("--draft", action="store_true")
    p.add_argument("--clean", action="store_true", help="omit burnt-in narration captions, keep SRT")
    p.add_argument("--fps", choices=[12, 24, 30], type=int, default=24)
    a = p.parse_args()
    produce(a.project.resolve(), a.out.resolve(), a.speech, a.draft, a.fps, a.clean, a.plan)
