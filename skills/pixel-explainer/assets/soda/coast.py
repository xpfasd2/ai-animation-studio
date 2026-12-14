"""Looping seaside background. Coordinates are native pixels, time in seconds."""

import math
import random
from functools import lru_cache
from PIL import Image, ImageDraw

_W, _H = 216, 384
_TAU = math.tau


def _h(d, x, y, n, color):
    x, y = round(x), round(y)
    d.line((x, y, x + int(n) - 1, y), fill=color)


def _blob(d, x, y, w, h, c):
    d.ellipse((round(x - w), round(y - h), round(x + w), round(y + h)), fill=c)


def _poly(d, points, color):
    d.polygon([(round(x), round(y)) for x, y in points], fill=color)


def _blend(a, b, t):
    return tuple(int(av + (bv - av) * t + 0.5) for av, bv in zip(bytes.fromhex(a), bytes.fromhex(b)))


def _sky(im):
    d = ImageDraw.Draw(im)
    stops = [(0, "187ACF"), (58, "38B0EA"), (111, "66D8F7"), (160, "A6F4F7"), (186, "F4FFE7")]
    for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
        for y in range(y0, y1):
            _h(d, 0, y, _W, _blend(c0, c1, (y - y0) // 4 * 4 / (y1 - y0)))
    for x, y, w in [
        (-15, 58, 48),
        (33, 59, 15),
        (44, 56, 8),
        (4, 61, 23),
        (172, 82, 42),
        (186, 79, 32),
        (185, 84, 12),
        (141, 93, 26),
        (133, 94, 12),
        (28, 105, 24),
        (41, 106, 21),
        (59, 107, 8),
    ]:
        _h(d, x, y, w, "#92e5ff")
    return im


def _cloud(cx, base, puffs, seed, scale=1):
    """Paint the sunlit edge and broken shadows of a bank of cumulus."""
    im = Image.new("RGBA", (_W, 187))
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    colors = ["#7dc5f2", "#9cdbf9", "#c6f4fe", "#ecfffc", "#ffffed"]
    clouds = []
    for x, dy, w, h in puffs:
        clouds.append((cx + x, base + dy, w, h))
        for a in [r.random() * math.pi for _ in range(10)]:
            radius = max(2, round(r.uniform(0.1, 0.34) * w))
            clouds.append(
                (
                    cx + x + math.cos(a) * w * 0.87,
                    base + dy - math.sin(a) * h * 0.91,
                    radius,
                    radius * r.uniform(0.7, 1.3),
                )
            )
    # Staggered cloud lights
    for j, (dx, dy) in enumerate([(-4, 6), (-3, 3), (-2, 1), (0, 0), (1, -1)]):
        for x, y, w, h in clouds:
            _blob(d, x + dx * scale, y + dy * scale, w, h, colors[j])
    for x, y, w, h in clouds:
        if w < 6:
            continue
        _blob(d, x - w * 0.23, y + h * 0.39, w * 0.95, h * 0.76, colors[3])
    for j in [2, 1]:
        for x, y, w, h in clouds:
            if w < 7:
                continue
            _blob(d, x - w * 0.24, y + h * (0.58 + (2 - j) * 0.29), w * 0.93, h * 0.66, colors[j])
            for i in range(4):
                rw = r.uniform(0.1, 0.38) * w
                _blob(
                    d,
                    x + r.uniform(-0.92, 0.35) * w,
                    y + r.uniform(0.16, 0.78) * h + (2 - j) * h * 0.26,
                    rw,
                    rw * 0.8,
                    colors[j],
                )
    for x, y, w, h in clouds:
        if w >= 8:
            for i in range(3):
                _h(
                    d,
                    x + r.uniform(-1, 0.7) * w,
                    y + h * r.uniform(0.65, 1.04),
                    r.randint(3, 14),
                    r.choice(colors[:3]),
                )
    return im


def _isle(d):
    r = random.Random(77)
    _poly(
        d,
        [
            (-1, 152),
            (9, 157),
            (13, 155),
            (18, 156),
            (24, 162),
            (27, 161),
            (39, 170),
            (48, 171),
            (55, 177),
            (64, 178),
            (74, 184),
            (92, 185),
            (97, 187),
            (-1, 187),
        ],
        "#5f9fcc",
    )
    _poly(
        d,
        [
            (0, 155),
            (14, 160),
            (16, 165),
            (18, 162),
            (23, 166),
            (28, 166),
            (39, 176),
            (26, 171),
            (21, 172),
            (13, 166),
            (7, 168),
            (0, 163),
        ],
        "#82c8db",
    )
    _poly(
        d,
        [(0, 154), (13, 163), (22, 174), (29, 175), (40, 183), (60, 185), (59, 188), (0, 188)],
        "#287e9f",
    )
    for x in range(-3, 58, 2):
        y = round(161 + x * 0.47 + 2.1 * math.sin(x / 4.5))
        if y > 185:
            continue
        w = r.randint(2, 5)
        _blob(d, x, y, w, w, "#197e8c")
        _blob(d, x + 1, y - 1, w - 1, w - 1, "#31ac90")
        _h(d, x + 1, y - w, r.randint(1, 4), "#7ed989")
        d.rectangle((x, y + 2, x + 2, 187), "#197984")
    for x in [2, 8, 11, 20, 31, 41, 48]:
        w = r.randint(4, 10)
        y = round(171 + x * 0.20)
        _blob(d, x, y, w, w * 0.6, "#17697c")
        _blob(d, x + 2, y - 1, w * 0.7, w * 0.45, "#319993")
        _h(d, x, y - 3, w // 2, "#5bc894")
    _poly(
        d,
        [(0, 179), (8, 180), (9, 183), (23, 182), (27, 184), (40, 184), (45, 186), (51, 187), (0, 187)],
        "#0e736f",
    )
    for x, y in [(14, 182), (7, 180), (35, 185)]:
        d.line((x, y, x + 1, y - 6, x + 3, y - 11), "#146875")
        for s in [-1, 1]:
            for ux, uy in [(1, 3), (3, 1), (5, -1)]:
                _poly(
                    d,
                    [(x + 3, y - 11), (x + 3 + s * ux, y - 11 - uy), (x + 3 + s * (ux + 2), y - 9 - uy)],
                    "#116477",
                )
    _h(d, 0, 185, 39, "#fff8d7")
    _h(d, 0, 186, 59, "#fff2b5")
    _h(d, 0, 187, 43, "#f0c392")
    _poly(
        d,
        [(164, 186), (181, 185), (191, 181), (195, 181), (203, 175), (208, 175), (215, 171), (215, 187)],
        "#80c7d6",
    )
    _poly(d, [(184, 186), (196, 184), (207, 179), (211, 180), (215, 177), (215, 187)], "#61b2c5")


def _water(im):
    d = ImageDraw.Draw(im)
    r = random.Random(21)
    stops = [
        (186, "1387BE"),
        (195, "06ADCD"),
        (209, "05C3CD"),
        (232, "3CDDCB"),
        (248, "8EF3D9"),
        (262, "CEF8DA"),
    ]
    for (a, c), (b, e) in zip(stops, stops[1:]):
        for y in range(a, b):
            _h(d, 0, y, _W, _blend(c, e, (y - a) // 2 * 2 / (b - a)))
    _h(d, 0, 185, _W, "#408fbf")
    for i in range(135):
        x, y = r.randint(-18, 215), r.randint(188, 257)
        n = r.randint(3, 18)
        c = "#028fbd" if y < 201 else "#07b4bb" if y < 225 else "#30d7c5" if y < 246 else "#87eed0"
        _h(d, x, y, n, c)
        if n >= 12:
            _h(d, x + n * 0.5, y - 1, r.randint(3, 8), c)
    for x in range(0, 51, 4):
        _h(d, x, 189 + r.randrange(4), r.randrange(4, 11), "#1893ab")
    for i in range(52):
        x = r.randint(-9, 215)
        y = r.randint(188, 253)
        n = r.randint(2, 17)
        _h(d, x, y, n, "#48dadd" if y < 222 else "#95f4df")


def _timber(im):
    r = random.Random(98)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 262, 215, 383), "#bf7157")
    for i, (a, b, col, bright, dark) in enumerate(
        [
            (262, 280, "#ffce85", "#ffe0a0", "#edab73"),
            (281, 305, "#ffc97d", "#ffe495", "#eea16c"),
            (306, 334, "#ffc17c", "#ffda8c", "#ee9e66"),
            (335, 368, "#ffba74", "#ffd48a", "#e99665"),
            (369, 411, "#ffb76f", "#ffcf86", "#eb9966"),
        ]
    ):
        d.rectangle((0, a, 215, b - 2), col)
        _h(d, 0, a, 216, "#fff3b5")
        _h(d, 0, a + 1, 216, bright)
        _h(d, 0, b - 2, 216, dark)
        _h(d, 0, b - 1, 216, "#b86851")
        _h(d, 0, b, 216, "#db8053")
        for j in range(23):
            x, y, n = r.randint(-20, 203), r.randint(a + 2, b - 4), r.randint(3, 40)
            color = r.choice([bright, dark])
            _h(d, x, y, n, color)
            if n > 19:
                _h(d, x + n - 6, y - 1, r.randint(7, 24), color)
            if r.random() < 0.36:
                _h(d, x - 5, y + 1, r.randint(2, 9), color)
        for x in [r.randint(-4, 210) for _ in range(1 + i % 2)]:
            y = r.randint(a + 5, b - 5)
            _blob(d, x, y, 16, 3, dark)
            _blob(d, x - 2, y, 12, 2, col)
            _blob(d, x, y, 6, 1, dark)
            _h(d, x - 3, y, 6, "#d37e54")
            _h(d, x - 12, y - 2, 10, bright)
    return im


@lru_cache(1)
def _plates():
    sky = _sky(Image.new("RGB", (_W, _H)))
    _water(sky)
    _timber(sky)
    cloud1 = _cloud(
        0,
        144,
        [
            (-6, -17, 24, 24),
            (18, -2, 17, 15),
            (31, 2, 16, 21),
            (47, 14, 14, 9),
            (64, 15, 13, 10),
            (75, 28, 18, 7),
        ],
        98,
    )
    cloud2 = _cloud(
        211,
        140,
        [
            (12, -28, 21, 26),
            (-9, -14, 23, 22),
            (-31, -8, 12, 12),
            (-36, 10, 17, 11),
            (-58, 19, 16, 8),
            (-69, 15, 12, 14),
            (-84, 25, 12, 6),
        ],
        12,
    )
    # The island must be in front of the moving clouds
    island = Image.new("RGBA", (216, 188))
    _isle(ImageDraw.Draw(island))
    return sky, cloud1, cloud2, island


def _frond(d, origin, tip, arc, length, wave, seed, colors):
    """Curved central rib and folded pinnae."""
    r = random.Random(seed)
    x, y = origin
    dx = tip[0] - x
    dy = tip[1] - y
    s = 1 if dx > 0 else -1

    def rib(u):
        return (x + dx * u, y + dy * u - arc * 4 * u * (1 - u) + wave * 3 * u**2)

    n = max(12, int(math.hypot(dx, dy) / 4))
    for side in [-1, 1]:
        for i in reversed(range(n)):
            u = (i + 0.1) / n
            q = math.sin((0.1 + 0.9 * u) * math.pi) ** 0.6
            size = (q * length + 3) * r.uniform(0.7, 1.18)
            if side < 0:
                size *= 0.67
            offset = size * r.uniform(0.21, 0.84)
            a, b = rib(u)
            c, e = rib(u + 0.078)
            ex = a + s * (offset + wave * 2 * u)
            ey = b + size * side + 5 * u
            mx = a * 0.46 + ex * 0.54 + s * r.random() * 2
            my = b * 0.56 + ey * 0.44 - 2
            base = colors[0 if side > 0 else 1]
            light = colors[r.choice([1, 2]) if side > 0 else r.choice([2, 3])]
            _poly(d, [(a, b), (mx - 2 * s, my), (ex, ey), (mx + 3 * s, my + 1), (c, e)], base)
            _poly(d, [(a, b), (mx, my - 1), (ex, ey), (mx + 3 * s, my), (c, e)], light)
            if i % 3:
                d.line((round(mx), round(my), round(ex), round(ey)), colors[min(3, 2 + (i % 2))])
    d.line([tuple(map(round, rib(i / 24))) for i in range(25)], colors[0], 2)
    d.line([tuple(map(round, rib(i / 24))) for i in range(22)], colors[2])


@lru_cache(25)
def _palm(k):
    overlay = Image.new("RGBA", (216, 118))
    d = ImageDraw.Draw(overlay)
    leaf = ["#07515d", "#11806b", "#29ad6f", "#9ce25e"]
    sun = ["#0d6671", "#169977", "#54c763", "#d8f564"]
    shade = ["#113753", "#0c585c", "#178369", "#68c454"]
    wave = k / 10
    _frond(d, (-12, -2), (32, 76), 25, 20, wave, 10, sun)
    _frond(d, (-12, 10), (64, 35), 19, 17, wave, 5, leaf)
    _frond(d, (-4, -8), (91, 13), 10, 20, wave, 4, shade)
    _frond(d, (223, 24), (163, 96), 24, 19, -wave, 13, sun)
    _frond(d, (224, -2), (143, 49), 19, 16, wave, 25, leaf)
    _frond(d, (222, 17), (198, 112), 25, 22, -wave, 16, shade)
    _frond(d, (221, 1), (116, 15), 14, 23, wave, 44, shade)
    return overlay


@lru_cache(1)
def _shade():
    mask = Image.new("L", (216, 122))
    d = ImageDraw.Draw(mask)
    _frond(d, (225, 73), (142, 117), 28, 25, 0, 2, [105, 105, 105, 105])
    _frond(d, (224, 33), (143, 54), 17, 18, 0, 5, [86, 86, 86, 86])
    _frond(d, (220, 22), (167, 32), 12, 14, 0, 3, [60, 60, 60, 60])
    _frond(d, (-9, 53), (65, 80), 26, 28, 0, 39, [108, 108, 108, 108])
    _frond(d, (13, 74), (107, 121), 24, 29, 0, 63, [92, 92, 92, 92])
    _frond(d, (-8, 10), (41, 29), 12, 12, 0, 71, [67, 67, 67, 67])
    return mask


def _yacht(d, t):
    x = 184 + round(6 * math.sin(t))
    y = 204 + round(0.8 * math.sin(9 * t))
    for i in range(7):
        w = round(10 - i / 1.5 + 2 * math.sin(11 * t + i))
        _h(
            d,
            x - w // 2 + round(2 * math.sin(11 * t + i)),
            y + i + 1,
            w,
            "#7be5e6" if i % 2 else "#0e9cb3",
        )
    _poly(d, [(x - 13, y - 4), (x + 14, y - 4), (x + 8, y), (x - 8, y)], "#255386")
    _h(d, x - 11, y - 3, 23, "#fffbe0")
    _h(d, x - 9, y - 4, 18, "#c15943")
    d.line((x, y - 5, x, y - 38), "#32587c")
    _poly(d, [(x - 1, y - 34), (x - 1, y - 7), (x - 12, y - 7), (x - 5, y - 20)], "#fffdf0")
    _poly(d, [(x - 2, y - 25), (x - 2, y - 7), (x - 10, y - 7), (x - 5, y - 9)], "#b4ebf9")
    _poly(d, [(x + 2, y - 29), (x + 13, y - 8), (x + 2, y - 7), (x + 4, y - 16)], "#fffbdd")
    _poly(d, [(x + 5, y - 21), (x + 10, y - 12), (x + 5, y - 11)], "#ffac51")
    _poly(d, [(x + 1, y - 38), (x + 7, y - 37 + round(math.sin(19 * t))), (x + 1, y - 35)], "#ff6145")
    _h(d, x - 12, y + 1, 22, "#aaf7ec")


@lru_cache(1)
def _waves():
    r = random.Random(223)
    return [
        (r.randint(-12, 216), r.randint(187, 257), r.random() * _TAU, r.randint(3, 9), r.randint(3, 15))
        for _ in range(155)
    ]


def draw_coast(t: float) -> Image.Image:
    """Return a 216 x 384 RGB frame of a 30 s seamless animated loop."""
    p = (t % 30) / 30 * _TAU
    sky, cloud1, cloud2, island = _plates()
    im = sky.copy()
    im.paste(cloud1, (round(5 * math.sin(p)) - 5, 0), cloud1)
    im.paste(cloud2, (round(-5 * math.cos(p)) + 5, 0), cloud2)
    im.paste(island, (0, 0), island)
    d = ImageDraw.Draw(im)
    for x, y, phase, speed, w in _waves():
        a = p * speed + phase
        fade = 0.5 + 0.5 * math.sin(a)
        if fade < 0.2:
            continue
        x += round(7 * math.cos(a))
        _h(d, x, y, 1 + round(fade * w), "#c3ffeb" if fade > 0.8 else "#63ece0")
        if fade > 0.94 and w < 8:
            d.line((x + 1, y - 2, x + 1, y + 2), "#ffffec")
            _h(d, x - 1, y, 6, "#ffffec")
    _yacht(d, p)
    for j, (x, y, w) in enumerate([(34, 95, 6), (48, 89, 4), (56, 97, 3)]):
        x += round(9 * math.sin(p))
        y += round(4 * math.sin(2 * p - j * 0.5))
        elevation = round(2 * math.sin(6 * p + j))
        for s in [-1, 1]:
            d.line((x, y, x + s * w // 2, y - 2, x + w * s, y - 2 + elevation), "#faffed", width=1)
    mask = _shade()
    im.paste((93, 52, 85), (0, 262, 216, 384), mask)
    palm = _palm(round(7 * math.sin(p * 3) + 3 * math.sin(p * 7)))
    im.paste(palm, (0, 0), palm)
    return im
