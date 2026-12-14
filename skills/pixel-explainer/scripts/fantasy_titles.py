"""Localize a five-second fantasy short without covering the pilot close-up."""

from math import cos, pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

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
    name = "msyhbd.ttc" if lang == "zh" else "georgiab.ttf"
    return _fit_font(text, name, size, available)


def _fit_font(text, name, size, available, gap=0, stroke=0, scale=1):
    path = font_path(name)
    while size > 24:
        f = ImageFont.truetype(path, scale * size)
        width = f.getlength(text) + (len(text) - 1) * gap * scale
        if width + 2 * stroke <= available * scale:
            return f
        size -= 2
    raise ValueError("Shorten the title so it fits at phone size")


# Wash colors chosen to match each world's shadows.
INK = dict(zip(range(40, 60), (
    "100929", "211720", "0a1731", "081435", "191037",
    "0a181c", "0c201c", "431c46", "260c1a", "101334",
    "211629", "0a2245", "100b2e", "251829", "2d111a",
    "170a29", "341920", "041f22", "0a1836", "150f38",
)))
BRIGHT = {41, 47, 51, 54}
W, H = 1080, 530


def _rgb(hex_color):
    return tuple(bytes.fromhex(hex_color))


def _mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def _wash(world):
    # Keep the bridge visible above the type and return some color below it.
    peak = 213 if world in BRIGHT else 176
    band = Image.new("L", (1, H))
    band.putdata([
        round(peak * _ease(y / 252) * (1 - 0.35 * _ease((y - 345) / 210)))
        for y in range(H)
    ])
    im = Image.new("RGBA", (W, H), _rgb(INK[world]))
    im.putalpha(band.resize((W, H)))
    return im


def _face(world, lang):
    if world in {44, 47, 52, 58}:
        return "msyhbd.ttc" if lang == "zh" else "arialbd.ttf"
    if lang == "en":
        return "georgiab.ttf"
    return "simkai.ttf" if world in {41, 51, 54, 57, 59} else "simsun.ttc"


def _lettering(world, text, lang, closing, accent):
    # Lay out at double resolution. Measure ink, not font ascenders, to
    # center the lines across Latin descenders and different CJK metrics.
    zh = lang == "zh"
    name = _face(world, lang)
    size = (63 if closing else 112) if zh else (54 if closing else 86)
    gap = (6 if closing else 17) if zh else (0 if closing else 1.5)
    stroke = 3 if name.startswith("sim") else 0
    font = _fit_font(text, name, size, 920, gap, stroke, scale=2)
    mask = Image.new("L", (W * 2, 380))
    pen = ImageDraw.Draw(mask)
    if gap:
        x = 32
        for i, ch in enumerate(text):
            pen.text((x, 180), ch, anchor="lm", font=font, fill=255, stroke_width=stroke)
            pair = text[i:i+2]
            x += font.getlength(pair) - font.getlength(pair[1:]) + gap * 2
            if ch == "，":
                x -= 0.41 * font.size
    else:
        pen.text((32, 180), text, anchor="lm", font=font, fill=255, stroke_width=stroke)
    box = mask.getbbox()
    mask = mask.crop(box)
    w, h = (mask.width + 1) // 2, (mask.height + 1) // 2
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)
    # Pearl face with a warmer lower edge and an engraved bevel.
    pearl = (255, 252, 241)
    ramp = Image.new("RGB", (1, h))
    ramp.putdata([_mix(pearl, accent, 0.62 * _ease((y / h - 0.42) / 0.6))
                  for y in range(h)])
    glyphs = ramp.resize((w, h))
    glyphs.putalpha(mask)
    tile = Image.new("RGBA", (w + 64, h + 64))
    shadow = Image.new("L", tile.size)
    shadow.paste(mask, (32, 36))
    for radius, strength in ((9, 0.88), (2, 0.75)):
        shade = Image.new("RGBA", tile.size, (4, 4, 15))
        shade.putalpha(shadow.filter(ImageFilter.GaussianBlur(radius)).point(lambda x: x * strength))
        tile.alpha_composite(shade)
    rim = Image.new("RGBA", mask.size, _mix(accent, (62, 32, 25), 0.59))
    rim.putalpha(mask)
    tile.alpha_composite(rim, (32, 34))
    tile.alpha_composite(glyphs, (32, 32))
    return tile, mask


def _emblem(world, accent):
    """One small engraving per setting. Coordinates are relative to the seal."""
    stamp = Image.new("RGBA", (192, 168))
    pen = ImageDraw.Draw(stamp)
    light = _mix(accent, (255, 255, 250), 0.67)

    def xy(x, y):
        return round(96 + x * 3), round(84 + y * 3)

    def line(*points, color=accent):
        pen.line([xy(*p) for p in points], fill=color, width=7, joint="curve")

    def solid(*points, color=light):
        pen.polygon([xy(*p) for p in points], fill=color)

    def circle(x, y, r, filled=False):
        pen.ellipse((xy(x-r, y-r), xy(x+r, y+r)), fill=light if filled else None,
                    outline=accent, width=7)

    def polar(r, i, n):
        a = i * 2 * pi / n
        return r * sin(a), -r * cos(a)

    if world == 40:  # Ringed planet
        circle(0, 0, 16)
        orbit = [(27*cos(i/10), 6*sin(i/10)-9*cos(i/10)) for i in range(64)]
        line(*orbit, color=light)
        circle(18, -16, 3, True)
    elif world == 41:  # Vermilion sun over two ridges
        circle(10, -10, 7, True)
        line((-26, 12), (-8, -12), (9, 12))
        solid((-8, -13), (-12, 7), (-2, -3))
        line((0, 12), (12, 0), (25, 12))
    elif world == 42:
        line((0, -22), (12, 1), (0, 22), (-12, 1), (0, -22))
        solid((0, -19), (0, 20), (9, 1))
        for d in (-1, 1):
            solid((15*d, 0), (24*d, -12), (14*d, 11))
    elif world == 43:  # Pearl on a tide
        circle(0, -9, 7, True)
        for y in (2, 10):
            line(*[(x, y + 4*sin(x/6)) for x in range(-25, 26)])
    elif world == 44:
        circle(0, 0, 19)
        line((-18, -18), (18, -18), (18, 18), (-18, 18), (-18, -18))
        solid((0, -11), (10, 7), (-10, 7))
    elif world == 45:
        circle(0, 0, 20)
        for i in range(12):
            line(polar(15, i, 12), polar(19, i, 12))
        line((0, -12), (0, 0), (8, 4), color=light)
        circle(0, 0, 2.6, True)
    elif world == 46:
        for d in (-1, 1):
            line((0, 13), (d*4, 2), (d*20, -3), (d*13, 9), (0, 13))
        line((0, 18), (0, -6))
        circle(0, -13, 5, True)
    elif world == 47:
        circle(0, 0, 20)
        line(*[(i/6*cos(i/7), i/6*sin(i/7)) for i in range(110)], color=light)
    elif world == 48:
        for d in (-1, 1):
            for i in range(3):
                solid((d*3, i*7), (d*(26-4*i), i*10-19), (d*(19-3*i), i*9-6))
        solid((0, 21), (4, 10), (0, -14), (-4, 10), color=accent)
    elif world == 49:
        circle(0, 0, 21)
        for i in range(8):
            line(polar(9, i-0.5, 8), polar(20, i, 8), polar(9, i+0.5, 8))
        circle(0, 0, 5, True)
    elif world == 50:
        for d in (-1, 1):
            line((0, 14), (d*22, 9), (d*22, -9), (d*17, -8))
            line((0, 11), (d*14, 4), (d*14, -15), (0, -7), (0, 11))
    elif world == 51:
        for d in (-1, 1):
            line((0, 15), (d*16, 9), (d*23, -7), (d*11, -4), (0, 15))
        solid((0, 12), (8, -3), (0, -21), (-8, -3))
    elif world == 52:
        for d in (-1, 1):
            line((d*23, 3*d), (10*d, 3*d), (-d, 14*d), (-15*d, 14*d))
            circle(-d*19, 14*d, 4, True)
        circle(0, 0, 4, True)
    elif world == 53:
        circle(0, -13, 7, True)
        line((-26, 15), (0, -2), (26, 15), (-26, 15))
        solid((0, -2), (-6, 15), (25, 15))
    elif world == 54:
        solid((-26, -17), (0, -4), (25, -17), (1, 11))
        line((-12, 4), (0, 15), (13, 3))
    elif world == 55:
        for d in (-1, 1):
            line((0, -5), (d*23, -14), (d*19, 6), (d*8, 11), (0, 7))
            solid((d*4, 2), (d*14, -4), (d*12, 2), (d*8, 4))
    elif world == 56:
        for r in (11, 20):
            line(*(polar(r, i, 6) for i in range(7)))
        solid((0, -10), (9, -5), (9, 5), (0, 10))
    elif world == 57:
        line((-22, 17), (19, -14))
        solid((-11, 10), (-14, -4), (-9, -21), (-7, -5))
        solid((0, 1), (16, 2), (26, 13), (10, 8))
        solid((9, -9), (14, -17), (26, -19))
    elif world == 58:
        solid((12, -23), (-15, 3), (-3, 3), (-12, 23), (16, -5), (3, -5))
    elif world == 59:
        line((0, -22), (-15, -4), (-14, 8), (0, 20), (14, 8), (15, -4), (0, -22))
        circle(0, 1, 8, True)
        for d in (-1, 1):
            line((d*18, 12), (d*24, 0), (d*21, -10))
    return stamp.resize((64, 56), Image.Resampling.LANCZOS)


def _ornament(world, key, closing, accent):
    strip = Image.new("RGBA", (540, 80))
    pen = ImageDraw.Draw(strip)
    emblem = _emblem(world, accent)
    if closing:
        strip.alpha_composite(emblem, (238, 12))
    else:
        font = ImageFont.truetype(font_path("georgiab.ttf"), 45)
        l, t, r, b = font.getbbox(key)
        pen.text((270-(l+r)/2, 40-(t+b)/2), key, font=font, fill=accent)
    for d in (-1, 1):
        if not closing:
            strip.alpha_composite(emblem if d == 1 else ImageOps.mirror(emblem),
                                  (238 + d*211, 12))
        start, stop = (46, 146) if closing else (52, 170)
        pen.line((270+d*start, 40, 270+d*stop, 40), fill=accent, width=2)
        center = 270 + d * (stop + 8 if closing else start+12)
        pen.polygon([(center-5, 40), (center, 34), (center+5, 40), (center, 46)], fill=accent)
    return strip


class _Title:
    def __init__(self, key, lang, closing=False):
        row = TITLES[key]
        text = row[("closing_" if closing else "") + lang]
        world, accent = int(key), _rgb(row["accent"])
        self.closing = closing
        self.wash = _wash(world)
        self.letters, self.mask = _lettering(world, text, lang, closing, accent)
        self.strip = _ornament(world, key, closing, accent)
        self.spark = Image.new("RGBA", (32, 32), (255, 253, 240))
        self.spark.putalpha(Image.radial_gradient("L").resize((32, 32)).point(
            lambda x: 235 * (1 - min(x/175, 1))**2))
        self.reflection = Image.new("L", (self.mask.width + 480, 1))
        self.reflection.putdata([round(180*_ease(1-abs(x-240)/170))
                                 for x in range(self.reflection.width)])

    def frame(self, elapsed):
        """Use the scene clock for all motion. The middle shot has no overlay."""
        closing = self.closing
        end, tail = (1.66, 0.22) if closing else (1.53, 0.26)
        attack = 0.24 if closing else 0.18
        opacity = _ease(elapsed / attack) * _ease((end - elapsed) / tail)
        if opacity <= 0:
            return Image.new("RGBA", (W, H))
        im = self.wash.copy()
        settle = 1 - _ease(elapsed / 0.32)
        x = (W - self.letters.width) // 2
        y = (267 if closing else 242) - self.letters.height // 2 + round(15 * settle)
        im.alpha_composite(self.letters, (x, y))
        # One reflection crosses only the ink. No moving outlines on the hold.
        u = (elapsed - 0.18) / 1.04
        if 0 < u < 1:
            w, h = self.mask.size
            offset = round((1-u) * (w+480))
            light = self.reflection.crop((offset, 0, offset+w, 1)).resize((w, h))
            im.paste((255, 255, 255), (x+32, y+32, x+32+w, y+32+h),
                     ImageChops.multiply(light, self.mask))
        strip = self.strip
        reveal = _ease((elapsed - 0.02) / 0.57)
        if reveal < 1:
            radius = 305 * reveal
            profile = Image.new("L", (540, 1))
            profile.putdata([round(255*_ease((radius-abs(i-270))/55)) for i in range(540)])
            strip = self.strip.copy()
            strip.putalpha(ImageChops.multiply(strip.getchannel("A"), profile.resize(strip.size)))
        sy = 354 if closing else 352
        im.alpha_composite(strip, (270, sy-40))
        # Two pinpoints follow the stroke, arriving as the engravings resolve.
        travel = _ease((elapsed - 0.15) / 0.44)
        if 0 < travel < 1:
            spot = self.spark.copy()
            gain = sin(pi*travel)
            spot.putalpha(spot.getchannel("A").point(lambda x: x * gain))
            for d in (-1, 1):
                px = round(540+d*(52+(101 if closing else 156)*travel))
                im.alpha_composite(spot, (px-16, sy-16))
        if opacity < 1:
            im.putalpha(im.getchannel("A").point(lambda x: x*opacity))
        return im


def plate(key, lang, closing=False):
    """Return a 1080-wide RGBA preview for the same callers as the still version."""
    return _Title(str(key), lang, closing).frame(0.75)


def _frames(key, lang):
    # Frame 46 is transparent and held through 99. Frame 100 is the first
    # sample after 3.32 s. Never transmit the empty middle 53 frames.
    for closing, start, stop, origin in ((False, 0, 47, 0), (True, 100, 150, 3.32)):
        title = _Title(key, lang, closing)
        for frame in range(start, stop):
            yield title.frame(frame / 30 - origin).tobytes()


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
        # Raw frames travel straight to FFmpeg. In the 30 Hz input time base
        # the transparent frame covers both optical cuts without resampling.
        graph = (
            f"[0:v]scale={width}:-2:flags=lanczos[scene];"
            f"[1:v]setpts='N+53*gte(N,47)',scale={width}:-2:flags=bicubic,format=yuva420p[title];"
            "[scene][title]overlay=0:H-h:shortest=1,format=yuv420p[v]"
        )
        cmd = [
            FF,
            "-v", "error",
            "-nostdin",
            "-xerror",
            "-filter_complex_threads", "1",
            "-threads", "2",
            "-i", str(clean_path),
            "-f", "rawvideo",
            "-pixel_format", "rgba",
            "-video_size", f"{W}x{H}",
            "-framerate", "30",
            "-threads", "1",
            "-i", "pipe:0",
        ]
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
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
            with process.stdin as pipe:
                for frame in _frames(key, lang):
                    pipe.write(frame)
            if process.wait():
                raise subprocess.CalledProcessError(process.returncode, cmd)
        (tmp / "movie.mp4").replace(output_path)
    return output_path
