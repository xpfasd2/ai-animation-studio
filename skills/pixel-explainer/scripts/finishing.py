"""Shot handoffs and type cues shared by the thirty illustrated condensation studies."""

import re

from PIL import Image, ImageDraw

# Light sources sampled from the individual scenes. Favor reddish inks on light stocks.
ACCENTS = (
    "ffe85f ffe246 aa402f ffb670 94f7ea 67f6ff c92e17 ffd071 b5ecff ffa4c3 b73932 "
    "f9c16f 77ffe5 93eddc 7bf7f0 ff9e84 a23332 f08f6a 76eddb ffdf73 8efbd5 "
    "ff9c61 a33e32 ffba66 86fbe2 82fff2 ffdf61 a4ffff ffea61 9effff 8bfedd"
).split()

# A single word carries each caption's emphasis. Longer phrases win when they fit.
WORDS = (
    "露点",
    "罐外",
    "水蒸气",
    "凝结",
    "小水滴",
    "来自空气",
    "肉眼",
    "放大",
    "降温",
    "起雾",
    "冰的",
    "没开罐",
    "水珠",
    "水",
    "两罐",
    "dew point",
    "vapor",
    "condenses",
    "humid air",
    "air!",
    "air",
    "sealed",
    "cools",
    "water",
    "drops",
    "cold",
    "wet",
    "humid",
    "zoom",
    "fog",
    "see",
    "cans",
)


def emphasis(draw, line, x, y, font, n):
    color = "#" + ACCENTS[n]
    for word in WORDS:
        if word.isascii():
            match = re.search(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", line, re.I)
            i = match.start() if match else -1
        else:
            i = line.find(word)
        if i >= 0:
            # Use the full line for kerning, then composite just the word's ink.
            start = round(x - font.getlength(line) / 2 + font.getlength(line) - font.getlength(line[i:]))
            draw.text((start, y), line[i : i + len(word)], fill=color, font=font, anchor="lm")
            return


def rise(seconds):
    return round(10 * (1 - min(1, max(0, seconds / 0.156))) ** 3)


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def focus(pic, n, j, u):
    """Move into the magnifier and then into the air-side of the cross section."""
    if j == 2 and u > 0.80:
        a = ease((u - 0.80) / 0.2)
        center = (0.59, 0.48)
        zoom = 1 + 0.137 * a
    elif j in (0, 7) and (u < 0.17 if j == 0 else u > 0.83):
        a = ease(1 - u / 0.17 if j == 0 else (u - 0.83) / 0.17)
        center = (0.50, 0.50)
        zoom = 1 + 0.022 * a
    else:
        return pic
    # Stepped art stays on its original grid.
    if n in (24, 25):
        return pic
    dx, dy = [(1 - 1 / zoom) * v * size for v, size in zip(center, pic.size)]
    return pic.resize(
        pic.size, Image.Resampling.BILINEAR, box=(dx, dy, dx + pic.width / zoom, dy + pic.height / zoom)
    )


def handoff(pic, old, n, j, time):
    """An optical iris at the change of scale, then a pair of apertures for the glasses."""
    if time >= 0.25:
        return pic
    p = ease((time + 0.018) / 0.268)
    mask = Image.new("L", pic.size)
    draw = ImageDraw.Draw(mask)
    out = old.copy()
    rim = ImageDraw.Draw(out, "RGBA")
    centres = [(546, 939)] if j == 3 else [(329, 913), (751, 913)]
    radius = (1195 if j == 3 else 1110) * p
    for x, y in centres:
        for size, col, w in (
            (radius + 17, "#" + ACCENTS[n] + "74", 3),
            (radius + 5, "#" + ACCENTS[n], 9),
        ):
            rim.ellipse((x - size, y - size, x + size, y + size), outline=col, width=w)
        # Specular crescents on the leading edge track the rotating lens.
        for start, span in ((202, 44), (255, 9), (27, 19)):
            angle = start + p * (37 if x < 600 else -37)
            bounds = (x - radius - 7, y - radius - 7, x + radius + 7, y + radius + 7)
            rim.arc(bounds, angle, angle + span, fill="#fffdf4ed", width=5)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=255)
    out.paste(pic, mask=mask)
    return out
