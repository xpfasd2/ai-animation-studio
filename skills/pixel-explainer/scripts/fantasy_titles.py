"""Localize a five-second fantasy short without covering the pilot close-up."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
sys.path.insert(0, str(ASSETS / "stylebook"))
from font_paths import font_path

TITLES = {
    r["id"]: r
    for r in json.loads((ASSETS / "directions.json").read_text(encoding="utf8"))
    if "closing_zh" in r
}
FF = imageio_ffmpeg.get_ffmpeg_exe()


def typeface(text, lang, size, available):
    chinese = lang == "zh"
    name = font_path("msyhbd.ttc" if chinese else "georgiab.ttf")
    while size > 24:
        f = ImageFont.truetype(name, size)
        if f.getlength(text) <= available:
            return f
        size -= 2
    raise ValueError("Shorten the title so it fits at phone size")


def plate(key, lang, closing=False):
    """Transparent 1080-wide lower third, faded only over the train or final vista."""
    row = TITLES[key]
    text = row[("closing_" if closing else "") + lang]
    accent = "#" + row["accent"]
    w, h = 1080, 530
    im = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(im)
    for y in range(h):
        u = min(1, y / 365)
        grad = 3 * u * u - 2 * u * u * u
        draw.line((0, y, w, y), fill=(6, 7, 23, int(192 * grad)))
    if closing:
        font = typeface(text, lang, 53 if lang == "zh" else 49, 930)
        title_y = 268
        mark_y, r = 345, 8
    else:
        font = typeface(text, lang, 94 if lang == "zh" else 80, 926)
        title_y = 240
        mark_y, r = 340, 10
    draw.text(
        (540, title_y + 4),
        text,
        font=font,
        fill=(4, 4, 12, 130),
        stroke_width=3,
        stroke_fill=(5, 5, 16, 75),
        anchor="mm",
    )
    draw.text(
        (540, title_y),
        text,
        font=font,
        fill="#fffbee",
        anchor="mm",
        stroke_width=1,
        stroke_fill=(10, 10, 19, 60),
    )
    if not closing:
        index = ImageFont.truetype(font_path("arialbd.ttf"), 37)
        draw.text((540, mark_y), key, anchor="mm", fill=accent, font=index)
    for sign in (1, -1):
        x = 540 + sign * (12 if closing else 56)
        end = x + sign * (76 if closing else 100)
        draw.line((x, mark_y, end, mark_y), fill=accent, width=2)
        p = end + sign * 16
        draw.polygon(
            [(p, mark_y - r), (p + r * 0.62, mark_y), (p, mark_y + r), (p - r * 0.62, mark_y)], fill=accent
        )
    return im


def localize(clean_path: Path, output_path: Path, key: str, lang: str, width: int = 1080):
    """Retain the clean soundtrack and encode exactly 150 frames."""
    clean_path, output_path = Path(clean_path), Path(output_path)
    key = str(key)
    if clean_path.resolve() == output_path.resolve():
        raise ValueError("Use a separate destination for the labeled film")
    if width not in (720, 1080) or lang not in ("zh", "en") or key not in TITLES:
        raise ValueError((width, lang, key))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output_path.parent) as scratch:
        tmp = Path(scratch)
        files = [tmp / "title.png", tmp / "end.png"]
        for end, dest in enumerate(files):
            plate(key, lang, bool(end)).save(dest)
        # Keep all copy outside the two optical transitions at 1.634 s and 3.201 s.
        graph = (
            f"[0:v]scale={width}:-2:flags=lanczos[scene];"
            f"[1:v]scale={width}:-2,format=rgba,fade=in:st=0:d=0.18:alpha=1,"
            "fade=out:st=1.27:d=0.26:alpha=1[t];"
            f"[2:v]scale={width}:-2,format=rgba,fade=in:st=3.32:d=0.24:alpha=1,"
            "fade=out:st=4.76:d=0.22:alpha=1[e];"
            "[scene][t]overlay=0:H-h+19*max(0\\,1-t/0.23)*max(0\\,1-t/0.23):shortest=1[first];"
            "[first][e]overlay=0:H-h:shortest=1,format=yuv420p[v]"
        )
        cmd = [
            FF,
            "-v",
            "error",
            "-nostdin",
            "-xerror",
            "-filter_complex_threads",
            "1",
            "-threads",
            "2",
            "-i",
            str(clean_path),
        ]
        for dest in files:
            cmd += ["-loop", "1", "-framerate", "30", "-threads", "1", "-i", str(dest)]
        rate = ["-crf", "16"] if width == 1080 else ["-crf", "19", "-maxrate", "4000k", "-bufsize", "4900k"]
        cmd += [
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-map",
            "0:a:0",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "2",
            "-g",
            "60",
            *rate,
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-c:a",
            "copy",
            "-t",
            "5",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            str(tmp / "movie.mp4"),
        ]
        subprocess.run(cmd, check=True)
        (tmp / "movie.mp4").replace(output_path)
    return output_path
