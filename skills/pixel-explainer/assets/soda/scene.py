"""Orange pop. All sprites are original pixel geometry, in canvas pixels."""

from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from math import pi, tau, sin, cos
from random import Random
from coast import draw_coast
from font_paths import font_path

ink = "#25203c"
milk = "#fff9d6"
white = "#ffffff"
yellow = "#ffec64"
sea = "#0be8ec"
NN = Image.Resampling.NEAREST


def sat(x):
    return min(1, max(0, x))


def ease(x):
    x = sat(x)
    return x * x * (3 - 2 * x)


def oval(d, x, y, w, h, c, edge=None, b=1):
    d.ellipse((round(x - w), round(y - h), round(x + w), round(y + h)), c, edge, b)


def star(d, x, y, r, c=milk):
    r = round(r)
    if r <= 0:
        return
    for i in range(r):
        a = int((r - i) ** 2 / r * 0.38) if i else r
        d.line((x - a, y + i, x + a, y + i), c)
        d.line((x - a, y - i, x + a, y - i), c)
    d.point((x, y), white)


def leaf(d, x, y, s):
    def poly(coords, c):
        d.polygon([(x + round(a * s), y + round(b * abs(s))) for a, b in coords], c)

    poly([(0, 0), (1, -8), (9, -15), (18, -16), (25, -17), (22, -8), (15, -1), (4, 1)], "#123b43")
    poly([(2, -2), (4, -9), (11, -14), (22, -15), (13, -7)], "#80d032")
    poly([(2, -1), (20, -12), (16, -5), (11, -1)], "#14975a")
    poly([(4, -9), (10, -14), (19, -14), (11, -12)], "#deee51")


def citrus(d, x, y, r):
    oval(d, x, y, r + 1, r + 1, "#af3221")
    oval(d, x, y, r, r, "#ff9e1f")
    oval(d, x, y - 1, r - 1, r - 1, "#ffdc56")
    oval(d, x, y - 1, r - 3, r - 3, "#fffacb")
    rng = Random(12)
    for j in range(8):
        a = tau * j / 8 + 0.16

        def pt(t, dist):
            return x + round(cos(a + t) * dist), y - 1 + round(sin(a + t) * dist)

        d.polygon(
            [pt(0.39, 2)] + [pt(i * 0.11 + 0.06, r - 5) for i in range(7)],
            ["#ff8f11", "#ffb30b", "#ff7814"][j % 3],
        )
        d.polygon([pt(0.29, 4), pt(0.11, r - 6), pt(0.41, r - 5)], "#ffcc28")
        for k in range(r // 4):
            d.point(
                pt(rng.uniform(0.1, 0.66), rng.uniform(4, r - 6)),
                rng.choice(["#ffdd49", "#fff990", "#ff730e"]),
            )
    oval(d, x, y - 1, 2, 2, "#fffdce")
    d.arc((x - r + 2, y - r + 1, x + r - 2, y + r - 3), 193, 265, white, 1)


def bead(d, x, y, r):
    # transparent core, caustic at base, double glint
    if r <= 0:
        return
    if r == 1:
        d.line((x, y, x, y + 1), "#90314b")
        d.point((x, y), white)
        return
    oval(d, x, y + 1, r, r, None, "#8e3546")
    oval(d, x, y, r, r, None, "#73283c")
    d.arc((x - r + 1, y - r + 1, x + r - 1, y + r - 1), -20, 162, "#93edfb", max(1, round(r * 0.43)))
    oval(d, x - r * 0.34, y - r * 0.39, r // 4, r // 4, white)
    d.point((x + 1, y + r - 1), white)
    if r >= 4:
        d.arc((x - r + 1, y - r + 1, x + r - 1, y + r - 1), 196, 248, "#ffd6bd")
        d.point((x + 2, y - 2), milk)


def lettering(d):
    parts = [
        ["0111110", "1100011", "1100000", "0111100", "0000111", "0000011", "1100011", "0111110"],
        ["0111110", "1100011", "1100011", "1100011", "1100011", "1100011", "1100011", "0111110"],
        ["1111100", "1100110", "1100011", "1100011", "1100011", "1100011", "1100110", "1111100"],
        ["0011100", "0111110", "1100011", "1100011", "1111111", "1111111", "1100011", "1100011"],
    ]
    for oy, pad, c in [(3, 2, "#922139"), (0, 1, "#b41b2d"), (0, 0, "#fffada")]:
        for k, letter in enumerate(parts):
            for j, row in enumerate(letter):
                for i, b in enumerate(row):
                    if b == "1":
                        x = 16 + 16 * k + 2 * i + (8 - j) // 2
                        y = 59 + 3 * j - (k * 8 + i) // 3 + oy
                        d.rectangle((x - pad, y - pad, x + 1 + pad, y + 2 + pad), c)


@lru_cache(1)
def body():
    a = Image.new("RGBA", (101, 197))
    d = ImageDraw.Draw(a)
    # Rolled base and shoulder
    oval(d, 50, 183, 43, 12, "#6b6a80", ink, 2)
    oval(d, 50, 181, 42, 12, "#dedbcf")
    oval(d, 50, 179, 41, 12, "#89899a")
    d.arc((12, 167, 88, 193), 68, 135, white, 2)
    d.rounded_rectangle((1, 12, 99, 189), radius=17, fill=ink)
    d.rectangle((1, 28, 99, 173), ink)
    oval(d, 50, 174, 49, 16, ink)
    cols = [
        (3, "#a82933"),
        (5, "#d93326"),
        (9, "#ff5d27"),
        (13, "#ff8032"),
        (19, "#ff9852"),
        (22, "#ff7830"),
        (28, "#ff6122"),
        (36, "#ff5021"),
        (59, "#f63b1c"),
        (70, "#ec3020"),
        (77, "#d72726"),
        (83, "#bd202b"),
        (89, "#941f34"),
        (94, "#c53536"),
        (96, "#ff8459"),
    ]
    for i, (x, c) in enumerate(cols):
        for j in range(x, cols[i + 1][0] if i + 1 < len(cols) else 98):
            f = abs(j - 50) / 47
            h = round(9 * (1 - f**2))
            d.line((j, 20 + round(12 * f**12), j, 178 + h - round(8 * f**13)), c)
            d.line((j, 31 + h, j, 33 + h), "#ffb252" if j < 72 else "#e85427")
            d.line((j, 169 + h, j, 173 + h), "#ffae2c" if j < 72 else "#f36023")
            d.line((j, 174 + h, j, 175 + h), milk if j < 72 else "#ed9e51")
            if j < 32 or j > 65:
                k = round(120 - 0.68 * (j - 50) + 4 * cos(j / 9))
                d.line((j, k - 10, j, k + 10), milk if j < 80 else "#f9c985")
                d.line((j, k + 13, j, k + 16), "#ffc12d")
    d.polygon([(3, 31), (10, 14), (89, 14), (97, 31), (81, 25), (45, 28), (13, 24)], "#be3024")
    d.polygon([(5, 31), (11, 14), (54, 19), (37, 27), (22, 27), (12, 25)], "#ff8a3a")
    d.polygon([(9, 28), (15, 15), (29, 19), (16, 30)], "#ffcf6c")
    d.line((6, 30, 10, 17), ink, 2)
    d.line((95, 28, 90, 15), ink, 2)
    d.line((13, 40, 13, 84), "#ffbd76", 2)
    d.line((8, 45, 8, 54), "#ffc466", 1)
    d.line((6, 147, 6, 165), "#ff9953")
    # metal lid, scored opening, rivet, pull tab
    oval(d, 50, 14, 43, 12, "#4c475f", ink, 2)
    oval(d, 50, 12, 43, 11, "#e1eff5", ink, 2)
    oval(d, 50, 12, 39, 8, "#95a3b8", "#424761")
    oval(d, 50, 13, 36, 6, "#dae5ed", "#728aa2")
    oval(d, 45, 15, 13, 4, "#91a7b7", "#535a78")
    oval(d, 44, 15, 11, 3, "#c5dce4")
    d.polygon([(41, 11), (51, 6), (65, 5), (68, 8), (59, 13), (45, 14)], "#54506a")
    d.polygon([(41, 10), (51, 5), (65, 4), (67, 7), (58, 11), (45, 12)], "#f8fffb")
    oval(d, 59, 7, 5, 2, "#535973")
    oval(d, 48, 10, 2, 1, "#68617c")
    d.arc((8, 2, 92, 22), 78, 160, white, 2)
    d.line((14, 21, 21, 23), "#96abb8")
    d.line((26, 24, 33, 24), white)
    rng = Random(820)
    for _ in range(50):
        x, y = rng.randint(8, 90), rng.randint(42, 168)
        r = rng.choice([0, 0, 1, 2, 3])
        oval(d, x, y, r, r, None, "#ffc054" if x < 73 else "#e67447")
    leaf(d, 51, 96, 1.17)
    leaf(d, 52, 98, -0.84)
    citrus(d, 49, 118, 25)
    lettering(d)
    for x, y, r in [(23, 97, 5), (77, 130, 4), (67, 145, 2), (27, 44, 3), (82, 46, 2), (28, 147, 3)]:
        star(d, x, y, r)
    f = ImageFont.truetype(font_path("arialbd.ttf"), 8)
    d.text((50, 158), "O R A N G E", font=f, anchor="mm", fill="#ac2632")
    d.text((50, 157), "O R A N G E", font=f, anchor="mm", fill="#fff7c6")
    d.line((37, 165, 63, 165), "#ffb442")
    return a


@lru_cache(1)
def dots():
    rng = Random(4)
    return [
        (
            rng.randint(6, 94),
            rng.randint(27, 176),
            rng.choices([1, 2, 3, 4], [12, 6, 3, 1])[0],
            rng.random(),
        )
        for _ in range(88)
    ]


def rolling_lens(a, d, y, size, fall):
    """Magnify a moving patch of the actual painted label beneath a bead."""
    x = 81
    if size < 3:
        bead(d, x, y, size)
        return
    r = size + 1
    h = r + round(3 * sin(pi * fall))
    ink = a.load()
    scan = []
    for dy in range(-h, h + 1):
        for dx in range(-r, r + 1):
            rr = (dx / r) ** 2 + (dy / h) ** 2
            if rr >= 0.92 or y + dy >= a.height:
                continue
            # A convex front bends the edge rays more than the centre.
            k = 0.51 + rr * 0.25
            color = ink[round(x + dx * k), round(y + dy * k)]
            if color[3]:
                caustic = max(0, (dy / h - 0.17)) * 150
                color = tuple(min(255, round(v * 0.66 + bump + caustic)) for v, bump in zip(color, (16, 38, 56)))
            else:
                color = "#70dbf3"
            scan.append((x + dx, y + dy, color))
    oval(d, x + 1, y + 2, r, h, "#903747")
    oval(d, x, y, r, h, "#472850")
    for xx, yy, color in scan:
        d.point((xx, yy), color)
    d.arc((x-r+1, y-h+1, x+r-1, y+h-1), 25, 113, "#95faff", 2)
    d.arc((x-r+1, y-h+1, x+r-1, y+h-1), 193, 279, "#fffeea")
    oval(d, x - 2, y - h + 3, 1, 1, white)
    d.point((x + r - 2, y - 1), white)


def splash(d, x, y, z, q):
    """Two curling sheets recoil into a central jet before the ripples spread."""
    if q >= 0.185:
        return
    def pos(dx, dy):
        return round(x + dx * z), round(y - dy * z)
    u = q / 0.185
    for side in (-1, 1):
        p = sat(u * 1.7)
        h = (12 if side == -1 else 9) * sin(pi * p) ** 1.2
        if h > 0.7:
            w = (6 + 16 * p) * side
            pts = [pos(0, 0), pos(w * .5, h * .33), pos(w, h),
                   pos(w * .82, h * .25), pos(w * 1.18, 0)]
            d.polygon(pts, "#43b5e4", "#364777")
            d.line(pts[:3], "#f9ffff", 2)
    v = sat((u - .18) / .82)
    lift = 16 * sin(pi * v) ** 1.5
    if lift > 1:
        d.polygon([pos(-7, 0), pos(-2, lift * .38), pos(0, lift),
                   pos(2, lift * .36), pos(7, 0)], "#86ecff", "#365786")
        d.line([pos(-4, 1), pos(0, lift)], white)
        bead(d, *pos(0, lift + sin(pi * v) * 4), round(3 * (1 - v)) + 1)
    for i in (0, 1):
        v = sat((u - i * .21) * 1.34)
        r = 3 + 25 * v
        if 0 < v < 1:
            d.arc((*pos(-r, 4 * v), *pos(r, -5 * v)), 6, 166, (242, 255, 252, round(255 * (1 - v))))


def can(im, x, bottom, z, t, wet):
    a = body().copy()
    d = ImageDraw.Draw(a)
    # A narrow specular lobe follows the can curvature. The lid glint passes the tab.
    phase = t * tau / 5
    sx = round(51 + 38 * sin(phase))
    crest = round(12 - 8 * max(0, 1 - ((sx - 50) / 41) ** 2) ** 0.5)
    if cos(phase) > 0.12:
        d.line((sx - 4, crest, sx + 4, crest), white)
        star(d, sx, crest, 2 + cos(phase) * 2)
    shine = ImageDraw.Draw(a)
    centre = x
    for stripe in range(3):
        x = 14 + round(70 * (0.5 + 0.49 * cos(phase + stripe * 0.078)))
        k = round(cos(phase * 2) * 2)
        for y0, y1 in [(29, 43), (83, 95), (167, 178)]:
            if 29 < x < 72 and y0 == 83:
                continue
            shine.line((x, y0 + k, x + 1, y1 + k), ("#ffa854", "#ffc880", "#ff9649")[stripe])
    x = centre
    for bx, by, r, f in dots():
        if (
            (14 < bx < 81 and 48 < by < 79)
            or (23 < bx < 78 and 151 < by < 162)
            or (72 < bx < 90 and 65 < by < 172)
        ):
            continue
        bead(d, bx, by, round(r * ease((wet - f * 0.65) * 3)))
    if wet > 0:
        for bx, by, r in [
            (17, 99, 5),
            (29, 127, 3),
            (34, 41, 4),
            (85, 56, 4),
            (66, 84, 4),
            (12, 70, 3),
            (68, 138, 5),
        ]:
            bead(d, bx, by, round(wet * r))
        # The left bead is pinned until it gains enough volume, then picks up its neighbors.
        rcycle = (t / 2.5 + 0.42) % 1
        slide = ease((rcycle - 0.45) / 0.47)
        px = round(13 + 1.9 * sin(slide * 5))
        py = round(88 + 77 * slide)
        wetness = wet * min(1, rcycle * 11, (1 - rcycle) * 17)
        if py > 92:
            d.line((13, 90, 14, min(108, py), px, py), "#ee7045", 1)
        for yy in (115, 138, 157):
            if yy > py + 4:
                bead(d, 13, yy, round(2 * wet))
        bead(d, px, py, round(wetness * (2 + slide * 3)))
        p = (t / 3 + 0.16) % 1
        y = 83 + round(88 * ease((p - 0.37) / 0.47))
        if y > 89:
            d.line((81, max(85, y - 29), 81, y - 1), "#ee5c43", 2)
        for j in [107, 130, 147]:
            if y < j - 3:
                bead(d, 81, j, round(wet * 3))
        # The bead gathers adjacent droplets, hangs at the rolled rim, then falls.
        fall = sat((p - 0.84) / 0.16)
        y += round(28 * fall * fall)
        size = round(wet * (3 + 3 * p) * min(1, p * 14))
        if size > 2 and fall > 0:
            oval(d, 81, y - 3, size - 2, size + 1, "#82edff", "#274c80")
        rolling_lens(a, d, y, size, fall)
        for j, (bx, by) in enumerate([(17, 97), (82, 55), (34, 40), (68, 138)]):
            star(d, bx - 1, by - 1, max(0, sin(t * 5.1 - j * 1.6)) ** 8 * 7 * wet, white)
    w, h = round(101 * z), round(197 * z)
    ox, oy = round(x - w / 2), round(bottom - h)
    sh = ImageDraw.Draw(im, "RGBA")
    oval(sh, x + w * 0.35, bottom - h * 0.025, w * 0.8, h * 0.07, (99, 39, 74, 75))
    oval(sh, x, bottom - h * 0.026, w * 0.52, h * 0.05, (66, 29, 60, 112))
    if wet > 0.45:
        for j in range(6):
            k = sin(j * 18) * 0.6
            px = round(x + w * k)
            py = round(bottom + cos(j * 14) * h * 0.024)
            oval(sh, px, py, z * 6 * wet, z * 2 * wet, "#bf7658")
            oval(sh, px, py - 1, z * 5 * wet, z * 1.5 * wet, "#ffcb86", "#fffdd9")
        # Tiny rings run out over the varnished wood as a hanging drop lets go.
        ripple = (t / 3 + 0.16) % 1
        if ripple < 0.46 and z < 1.22:
            f = ripple / 0.46
            x0 = round(x + w * 0.33)
            y0 = round(bottom + 2)
            rw = round(z * (3 + 15 * f))
            rh = round(z * (1 + 3 * f))
            sh.arc((x0 - rw, y0 - rh, x0 + rw, y0 + rh), 5, 166, (255, 255, 227, round((1 - f) * 230)))
            if f < 0.5:
                for side in (-1, 1):
                    oval(sh, x0 + side * (3 + 14 * f), y0 - 8 * sin(2 * pi * f), 1, 1, white)
    a = a.resize((w, h), NN)
    im.paste(a, (ox, oy), a)
    if wet > 0.45 and z < 1.22:
        # Splash is in front of the rolled rim. Shorter arcs follow the first one.
        q = (t / 3 + 0.16) % 1
        splash(sh, x + 31 * z, bottom + 2, z, q)
        if q < 0.15:
            for j in range(5):
                k = sat((q - j * 0.009) / 0.112)
                if 0 < k < 1:
                    dx = (-1 if j % 2 else 1) * (3 + (14 + j * 2) * k)
                    dy = (16 - j * 2) * 4 * k * (1 - k)
                    px, py = round(x + (32 + dx) * z), round(bottom + 2 - dy * z)
                    bead(sh, px, py, 2 if j < 3 and k < 0.72 else 1)
        if q > 0.98:
            bead(sh, round(x + 31 * z), round(bottom - 2 * z), round(4 * wet))


def hero(t, z=1):
    im = draw_coast(t)
    d = ImageDraw.Draw(im, "RGBA")
    oval(d, 35, 287, 34, 6, (94, 35, 55, 90))
    leaf(d, 34, 265, -1.5)
    leaf(d, 35, 272, 0.87)
    citrus(d, 34, 267, 22)
    # Narrow shoreline colours reflect in the wet wood. The broken highlights
    # share the impact time and centre of the falling bead on the right rim.
    p = (t / 3 + 0.16) % 1
    for j in range(10):
        xx = 132 + round(3 * sin(1.9 * t + 0.7 * j))
        w = round((29 - j) * (1 - (j / 10) ** 2) ** 0.5)
        yy = 289 + j
        d.line((xx - w, yy, xx + w, yy), (60, 69, 111, 98))
        d.line((xx - w + 1, yy, xx + w - 1, yy), (255, 187, 61, 143) if j % 2 else (255, 226, 148, 146))
        if j in (3, 5, 7):
            d.line((xx + w - 11, yy, xx + w, yy), "#fff7d0")
    if p < 0.24:
        w = round(2 + 18 * p / 0.24)
        d.arc((140 - w, 291, 140 + w, 298), 18, 155, (255, 255, 245, round(255 * (1 - p / 0.24))))
    # Backlit juice cells and small beads left by the freshly sliced orange.
    for i in range(5):
        a = t * tau / 3 + i * 1.26
        k = max(0, sin(a)) ** 8
        if k > 0.19:
            star(d, round(34 + 15 * cos(1.26 * i)), round(267 + 15 * sin(1.26 * i)), round(4 * k), milk)
    for x0, yy, r in [(10, 285, 2), (16, 291, 3), (48, 288, 2)]:
        oval(d, x0, yy + 1, r + 1, 1, "#bc6946")
        bead(d, x0, yy, r)
    can(im, 108, 292, z, t, 1)
    for x, y, i in [(45, 130, 0), (169, 177, 1), (51, 195, 2), (160, 114, 3), (176, 246, 4)]:
        star(d, x, y, 1 + 6 * max(0, cos(t * 3 - i * 2.3)) ** 4)
    return im


def pair(t, u):
    im = draw_coast(t)
    tags = []
    for i, x in enumerate((58, 158)):
        a = sat((u - i * 0.058) * 9)
        z = 0.79 * (0.7 + 0.30 * ease(a) + 0.11 * sin(pi * a))
        can(im, x, 286, z, t, (ease((u - 0.25) * 1.45) if i else 0))
        tags.append((x, 107, ["常温", "冰镇"][i], 13, ["#ffe578", "#a0fffe"][i]))
    return im, tags


def zoom(t, u):
    im = draw_coast(t)
    z = 0.79 + 1.04 * ease(u * 2) + 3 * ease((u - 0.69) / 0.31)
    cx = 158 - 50 * ease(u * 2) - 46 * z * ease(u * 1.75)
    can(im, cx - 100 * z / 0.79, 200 + 108 * z, z, t, 0)
    can(im, cx, 200 + 108 * z, z, t, 1)
    d = ImageDraw.Draw(im)
    if u > 0.26:
        for col, r in [(ink, 2), (milk, 1)]:
            k = round(48 - 18 * ease((u - 0.27) * 3) + 140 * ease((u - 0.71) * 3.45))
            for i in [-1, 1]:
                for j in [-1, 1]:
                    x = 108 + i * k
                    y = 192 + j * k
                    d.line([x, y - j * 13, x, y, x - i * 13, y], col, width=r * 2)
        if 0.49 < u < 0.79:
            d.line((103, 192, 113, 192), yellow)
            d.line((108, 187, 108, 197), yellow)
    return im, []


def molecule(d, x, y, ang, z):
    # Stylized H2O, two satellites at 104.5 degrees
    p = [(x + z * 6 * cos(ang + a), y + z * 6 * sin(ang + a)) for a in (0.912, -0.912)]
    for a, b in p:
        d.line((x, y, a, b), "#60bce4", max(1, round(3 * z)))
    oval(d, x, y, 4.4 * z, 4.4 * z, "#006aaf", "#072455")
    oval(d, x - 0.6 * z, y - 0.6 * z, 3.3 * z, 3.3 * z, "#03d5ed")
    oval(d, x - 1.5 * z, y - 1.6 * z, 1.45 * z, 1.25 * z, "#adfffc")
    for a, b in p:
        oval(d, a, b, 2.7 * z, 2.7 * z, "#95c8ff", "#103462")
        oval(d, a - 0.5 * z, b - 0.6 * z, 1.7 * z, 1.7 * z, "#f4ffff")


@lru_cache(1)
def macro_bg():
    im = Image.new("RGB", (216, 384), "#0c2144")
    d = ImageDraw.Draw(im)
    for r, col in [
        (187, "#11264c"),
        (152, "#0f3156"),
        (134, "#113961"),
        (102, "#0b4767"),
        (78, "#0e5875"),
    ]:
        oval(d, 100, 197, r, r + 24, col)
    # blue backlight
    for i in range(12):
        d.line((71 + i * 3, 0, 71 + i * 3, 383), ("#137294" if i < 5 else "#0c6082"), 2)
    for i in range(82, 216, 15):
        for j in range(12, 384, 15):
            d.point((i, j), "#4384a2")
    for x, c in [
        (0, "#de3c21"),
        (9, "#ef561e"),
        (20, "#ff7c1b"),
        (33, "#ffa018"),
        (43, "#ffe160"),
        (46, "#863043"),
        (49, "#232d43"),
        (51, "#74819a"),
        (54, "#c2d5df"),
        (57, "#f3ffff"),
        (59, "#a2bcca"),
        (62, "#5f7393"),
        (64, "#1e2d50"),
        (66, "#bc1d3b"),
        (68, "#ff5529"),
        (71, "#ff9165"),
        (72, "#181d3e"),
    ]:
        d.rectangle((x, 0, 73, 383), c)
    for j in range(-25, 415, 42):
        for i in (0, 4, 8):
            d.line((52, j + i, 61, j + i - 11), "#8dabbf")
        d.line((68, j, 68, j + 16), "#ff9e4a")
    return im


def puddle(d, y, r, t):
    # Spherical cap on the *air side* of x=74
    r = round(r)
    y = round(y)
    if r < 1:
        return

    def cap(rad, col, squash=1):
        if rad < 1:
            return
        d.pieslice(
            (74 - round(rad * 0.84 * squash), y - rad, 74 + round(rad * 0.84 * squash), y + rad),
            -90,
            90,
            col,
        )

    cap(r + 1, "#073e73")
    cap(r, "#a2ffff")
    cap(r - 2, "#0693dd")
    cap(r - 4, "#0460bc", 0.95)
    if r <= 6:
        return
    cap(r - 6, "#0787df", 0.83)
    d.arc((74 - int(r * 0.7), y - r + 3, 74 + int(r * 0.7), y + r - 3), -85, -22, white, max(1, r // 6))
    d.arc((74 - int(r * 0.65), y - r + 3, 74 + int(r * 0.65), y + r - 3), 24, 83, "#38fffa", max(1, r // 7))
    oval(d, 74 + r * 0.46, y - r * 0.26, max(1, r // 12), max(1, r // 10), white)
    if r >= 15:
        # The lit surface of the sea refracts into a curved band inside the drop.
        for i in range(3, round(r * 0.66)):
            yy = y + round(0.12 * r + i * i / (r * 2.2) + 1.5 * sin(4 * t + i * 0.23))
            d.line((74 + i, yy, 74 + i, yy + 2), "#19bdff")
            if i % 6 < 4:
                d.point((74 + i, yy), "#a8fcff")
    if r >= 10:
        # Refraction, a warm reflected edge and a drifting internal caustic.
        d.arc((74 - int(r * 0.69), y - r + 4, 74 + int(r * 0.69), y + r - 4), 49, 79, "#dbfffe", 2)
        d.line((76, y - round(r * 0.64), 76, y + round(r * 0.66)), "#069ac7", 1)
        for i in range(3):
            yy = round(y + r * 0.53 * sin(2 * t + i))
            d.point((78 + 2 * i, yy), "#aeedff")
    for j in range(r // 3):
        yy = round(y + sin(3 * t + j * 4) * r * 0.59)
        xx = round(76 + (r - 7) * (0.23 + 0.16 * cos(t * 3 + j * 5)))
        d.point((xx, yy), "#6ddfff")
    star(d, round(74 + r * 0.63), round(y - r * 0.55), max(0, sin(t * 6)) ** 6 * r * 0.28, white)


def inspection_lens(im, t, u):
    # Match the framing marks at the end of the push-in. Keep all of the
    # moving ticks outside the model so they cannot look like extra atoms.
    d = ImageDraw.Draw(im, "RGBA")
    radius = 42 + round(10 * (1 - ease(u * 5)))
    x, y = 146, 171
    oval(d, x, y, radius, radius, (4, 31, 75, 176), "#287790", 2)
    for i in range(4):
        a = 90 * i + t * 23
        d.arc((x - radius, y - radius, x + radius, y + radius), a, a + 49, "#87faff", 2)
        d.arc(
            (x - radius + 4, y - radius + 4, x + radius - 4, y + radius - 4), a + 29, a + 48, "#418fbc", 1
        )
        for j in range(4):
            phi = (a + 60 + 6 * j) * pi / 180
            r = radius + 1
            size = 4 if j == 0 else 2
            d.line(
                (
                    round(x + r * cos(phi)),
                    round(y + r * sin(phi)),
                    round(x + (r + size) * cos(phi)),
                    round(y + (r + size) * sin(phi)),
                ),
                "#ffe07a" if not j else "#739cc5",
            )
    d.arc((x - 32, y - 32, x + 32, y + 32), 211, 257, "#76bdd7", 2)


def joined_drop(d, progress, t, elapsed=0, descent=0):
    # Interpolate the two tangent caps into one continuous profile. Rescale
    # the rows so the projected area stays steady as the neck fills in.
    q = ease(progress)
    mid = 204
    # Recoil changes the aspect ratio. Normalize width against the *new*
    # height so the bead doesn't swell each time it rebounds.
    rebound = 0.16 * sin(17.2 * elapsed) * max(0, 1 - elapsed / 0.98) ** 2
    half = (38 - 11 * q) * (1 - rebound + 0.16 * sin(pi * descent))
    mid += 152 * descent
    rows = []
    for j in range(-round(half), round(half) + 1):
        h = j / half
        offset = (h + 1) * 38
        top = max(0, 20**2 - (offset - 20) ** 2)
        low = max(0, 18**2 - (offset - 58) ** 2)
        r = ((1 - q) * max(top, low) + q * 27**2 * max(0, 1 - h * h)) ** 0.5
        rows.append((round(mid + 3 * q + j), r * (1 + h * 0.24 * sin(pi * descent))))
    factor = 0.84 * pi * (20**2 + 18**2) / (2 * sum(r for _, r in rows))
    cy = round(mid + 3 * q)
    for y, r in rows:
        edge = 74 + max(1, round(r * factor))
        h = (y - cy) / half
        d.line((74, y, edge, y), "#0667b4" if h < .24 else "#074d9e")
        d.line((74, y, min(edge, 76), y), "#10ade0")
        if edge > 79:
            d.line((edge - 4, y, edge - 2, y), "#0f9be9")
        d.line((edge - 1, y, edge, y), "#a2ffff")
        if edge > 79 and (-0.81 < h < -0.46 or (0.08 < h < 0.24 - 0.19 * q)):
            d.line((edge - 3, y, edge - 2, y), white)
        # Two reflected horizons converge with the liquid neck. Keep
        # every row inside the silhouette, including the first thin bridge.
        if edge > 81:
            offset = round((-16 if h < 0 else 17) * (1 - q))
            band = ("#16a6de", "#65e8ff", "#fff4ac", "#ffbd54", "#0fcde3")
            for x in range(77, edge - 3):
                p = (x-74) / (edge-74)
                level = y - cy - offset - round(3 + 5*p*p + sin(4*t + x*.34))
                if -6 <= level <= 4:
                    index = 0 if level < -2 else 1 if level < 0 else min(level + 2, 4)
                    d.point((x, y), band[index])
                elif 0.5 < h < 0.8 and p > 0.72:
                    d.point((x, y), "#39fdec")
    oval(d, 83 + 3 * q, cy - round(22 - 15*q), 2, 2, white)
    star(d, 75 + round(19 * q), cy, 4 * sin(pi * q), white)


def dew_gauge(d, temp, chill, t):
    """A live glass capillary with a brass collar at the example dew point."""
    color = "#65fbff" if temp < 18 else "#ffaf48"
    # Reverse the drawing transform for the live level. The readout is rounded.
    level = round(264 - 4.7 * (26 - 20 * chill))
    dew = round(264 - 4.7 * 18)
    d.rounded_rectangle((117, 108, 209, 296), 9, "#071532", "#12659a")
    d.rounded_rectangle((119, 109, 207, 293), 8, "#0b2246", "#51afd0")
    for x in (124, 202):
        for y in (114, 287):
            oval(d, x, y, 2, 2, "#b58043", "#522e38")
            d.line((x - 1, y, x + 1, y - 1), "#fff2a9")
    d.rounded_rectangle((126, 118, 151, 278), 11, "#040e2d", "#324471")
    d.rounded_rectangle((133, 124, 145, 261), 6, "#17355a", "#80ccff")
    d.line((135, 131, 135, 256), "#5485b7", 2)
    d.line((144, 135, 144, 258), "#305487")
    d.rectangle((136, level, 142, 264), "#1a95e1" if temp < 18 else "#dd5327")
    d.rectangle((137, level, 140, 264), color)
    d.line((138, level + 1, 138, 259), "#f3fcff")
    d.line((135, level - 1, 137, level, 141, level, 143, level - 1), white)
    d.line((134, 136, 134, 151), "#e3fdff")
    for j in range(1, 30):
        yy = round(264 - j * 4.7)
        d.line((128 if j % 5 == 0 else 130, yy, 132, yy), "#94bed6")
    for radius, shade in [(12, "#3c5181"), (11, "#88cde7"), (10, "#17345b"), (8, color)]:
        oval(d, 139, 263, radius, radius, shade)
    oval(d, 136, 260, 2, 2, white)
    d.arc((132, 256, 146, 270), 36, 137, "#318bcc" if temp < 18 else "#db6338", 2)
    d.rounded_rectangle((155, 120, 204, 163), 4, "#051731", "#235381")
    for x in range(150, 202, 5):
        d.line((x, dew, x + 2, dew), yellow)
    d.line((125, dew, 132, dew), yellow, 2)
    d.line((145, dew, 150, dew), yellow, 2)
    d.polygon([(146, level), (152, level - 3), (152, level + 3)], color)
    # A spring-loaded marker snaps against its stop as the column crosses.
    on = ease((chill - .40) * 12)
    ax = 197 + round(4 * on)
    oval(d, ax, dew, 4, 4, "#04162a", "#cd954d")
    oval(d, ax, dew, 2, 2, "#7deafa" if on > .5 else "#ce6c39")
    # A submerged seascape appears behind the first condensate icon.
    for r, shade in [(21, "#05132a"), (20, "#986333"), (19, "#ffd176"), (17, "#153260")]:
        oval(d, 177, 248, r, r, shade)
    for j in range(-15, 16):
        w = int((16**2 - j*j)**.5)
        water = 7 - 8*on + 1.6*sin(t*3.8 + j*.31)
        y0 = round(max(-w, water))
        if y0 < w:
            d.line((177+j, 248+y0, 177+j, 248+w), "#144f8c")
            d.point((177+j, 248+y0), "#63e1ed")
    d.arc((160, 231, 194, 265), 201, 254, "#e4ffff")
    return color


def macro(kind, u, t):
    im = macro_bg().copy()
    d = ImageDraw.Draw(im)
    rng = Random(571)
    b = kind == "beads"
    c = kind == "cool"
    chill = 1 if b else ease((u - 0.24) / 0.65) if c else 0
    for j in range(45):
        x = round(rng.uniform(0, 43) + sin(t * 3 + j) * 1.6)
        y = round((rng.uniform(0, 384) - rng.uniform(12, 48) * t) % 384)
        r = rng.choice([1, 1, 2, 3, 4, 5])
        oval(d, x, y, r, r, None, "#ffd161")
        d.arc((x - r, y - r, x + r, y + r), 190, 272, milk)
        if r > 2:
            d.point((x + 1, y + 1), "#ffda51")
    if chill:
        # A thin layer of cooled air grows out from the wall, never into the drink.
        for i in range(13):
            dx = round(3.5 * i * chill)
            opacity = round(61 * chill * (1 - i / 13) ** 2)
            if opacity:
                im.paste((30, 224, 255), (75 + dx, 0, 79 + dx, 384), Image.new("L", (4, 384), opacity))
        im.paste((61, 208, 255), (52, 0, 72, 384), Image.new("L", (20, 384), round(chill * 116)))
        for j in range(10):
            y = round(89 + j * 23 + 6 * sin(t * 4 + j))
            d.line((74, y, 74, y + 11), "#93f7ff", 1)
    for j in range(60):
        x = 76 + (rng.random() * 143 - t * rng.uniform(4, 14)) % 143
        y = rng.uniform(-5, 389) + sin(t + j) * 7
        d.point((round(x), round(y)), "#5694b0")
    for j in range(18):
        z = rng.choice([0.54, 0.78, 0.95, 1.15])
        v = rng.uniform(9, 24)
        k = (rng.random() * 255 - t * v) % 254
        x = 84 + abs(127 - k)
        y = 28 + j * 19 + 13 * sin(j * 13.6 + t * 1.35)
        if (c and 90 < y < 294 and x > 115) or (not b and not c and 133 < y < 238 and 98 < x < 191):
            continue
        molecule(d, x, y, j + t, z)
    labels = [(24, 92, "汽水", 10, "#ffe069"), (143, 92, "罐外空气", 10, "#c9ffff")]
    if not b and not c:
        a = 1 + 0.07 * sin(t * 4)
        inspection_lens(im, t, u)
        molecule(d, 146, 171, 1.3 + sin(t * 1.8) * 0.57, 3.45 * a)
        labels.extend([(145, 229, "水分子", 12, "#8dfffa"), (145, 246, "H2O", 9, "#fffdda")])
        d.line((61, 239, 62, 265, 87, 276), ink, 3)
        d.line((61, 239, 62, 265, 87, 276), milk, 1)
        oval(d, 61, 239, 3, 3, milk, ink)
        labels.append((111, 276, "罐壁", 11))
    if c:
        # Illustrative measured wall temperature; no universal threshold.
        temp = round(26 - 20 * chill)
        col = dew_gauge(d, temp, chill, t)
        if temp < 18:
            k = ease((chill - 0.42) * 4)
            r = round(9 * k)
            if r:
                d.polygon([(177, 249 - round(r * 1.63)), (177 - r, 250), (177 + r, 250)], "#45dbfc")
                oval(d, 177, 251, r, r, "#45dbfc")
                d.arc((177 - r + 1, 252 - r, 177 + r - 1, 250 + r), 30, 139, "#158be2", 2)
                oval(d, 174, 248, 1, 2, white)
                if r > 7:
                    star(d, 181, 246, 3 * max(0, sin(6 * t)) ** 5, white)
        labels.extend(
            [
                (179, 131, "罐壁", 9),
                (179, 150, f"{temp}°C", 13, col),
                (176, 194, "露点", 9, yellow),
                (176, 210, "18°C", 11, yellow),
                (174, 277, "示例", 8, "#bdd6ef"),
            ]
        )
    if b or (c and temp < 18):
        p = 1 if b else ease((chill - 0.43) * 1.77)
        g = u if b else 0
        for yy, rad in [(16, 12), (61, 5), (111, 10), (135, 6), (269, 7), (304, 11), (345, 6), (373, 12)]:
            puddle(d, yy, rad * p * (1 + 0.38 * g), t)
        for i, yy in enumerate((172, 222, 112, 300, 60)):
            f = (t * 1.12 + i * 0.29) % 1
            if i == 1 and g > 0.64:
                continue
            if c and i > 1:
                continue
            molecule(
                d,
                (110 - 26 * f) if c else (147 - 64 * f),
                yy - 9 * sin(f * pi),
                t * 5 + i,
                1.13 - f * 0.54,
            )
        if g < 0.565:
            approach = ease((g - 0.22) / 0.345)
            puddle(d, 170 + 17 * approach, p * (8 + 12 * ease(g * 1.94)), t)
            puddle(d, 224, p * (9 + 9 * ease(g * 2)), t)
        elif g < 0.645:
            joined_drop(d, (g - 0.565) / 0.08, t)
        else:
            descent = ease((g - 0.69) * 3.12)
            yy = 207 + 152 * descent
            for y in range(192, round(yy)):
                w = max(0, round(4 - (yy - y) / 24 + sin(y * .48)))
                if w:
                    d.line((74, y, 74 + w, y), "#18c2e3")
                    d.point((74+w, y), "#90ffff")
            for j in range(4):
                y = 205 + j * 16
                if y < yy - 25:
                    puddle(d, y, max(1, 4 - (yy-y) / 37), t)
            joined_drop(d, 1, t, (g - .645)*4, descent)
            if g < 0.743:
                kr = round(5 + 29 * ease((g - 0.645) * 10.3))
                d.arc((74 - kr, 207 - kr, 74 + kr, 207 + kr), -70, 70, "#b9faff", 1)
        if b:
            labels.extend(
                [
                    (161, 145, "水蒸气", 10, "#c2fcff"),
                    (156, 237 if g < 0.645 else 260, "小水滴" if g < 0.645 else "合成大水滴", 10, yellow),
                ]
            )
            x0 = round(115 + 7 * cos(t * 5))
            for offset in (0, 10):
                d.line((x0 + offset + 6, 184, x0 + offset, 190, x0 + offset + 6, 196), "#97ebff", 2)
            if g < 0.645:
                tip = round(81 + 8 * ease(g * 2))
                d.line((tip, 223, 115, 236, 132, 236), yellow, 1)
                oval(d, tip, 223, 1, 1, yellow)
            elif yy <= 286:
                d.line((97, round(yy), 117, 258, 126, 258), yellow, 1)
                oval(d, 97, yy, 1, 1, yellow)
    # Keep the text areas quiet at the top and bottom.
    for j in range(8):
        alpha = round(221 - 21 * j)
        for y0, y1 in [
            (0 if j == 0 else 55 + 4 * j, 59 + 4 * j),
            (306 - 4 * j, 384 if j == 0 else 310 - 4 * j),
        ]:
            im.paste((9, 22, 51), (0, y0, 216, y1), Image.new("L", (216, y1 - y0), alpha))
    return im, labels


def clearing(d, coast, x, y, side, u):
    """Two beads touch. The larger drop drains a narrow window into the mist."""
    birth = 0.35 if side == -1 else 0.425
    grow = ease((u - birth) / 0.21)
    if not grow:
        return
    join = ease((u - birth - 0.16) / 0.12)
    fall = sat((u - birth - 0.27) / 0.29)
    offset = -12 + round(34 * fall**1.7)

    def track(j):
        return x + side * round(8 + 3 * sin(j / 8) + 0.17 * j)

    # Sample the actual moving sea through the trace. Keep the specular
    # edges and the tiny satellite drops fixed to the lens, not the sky.
    for j in range(-15, offset + 1):
        half = round(join * min(7, 4 + (j + 15) * 0.7) * (1 - 0.22 * fall))
        if not half:
            continue
        cx = track(j)
        for dx in range(-half, half + 1):
            col = coast.getpixel((cx + dx, y + j))
            if abs(dx) == half:
                col = "#74c5de" if dx < 0 else "#edffff"
            d.point((cx + dx, y + j), col)
        if j in (-7, 8):
            bead(d, cx - 8, y + j, 1)
    a, b = track(offset), y + offset
    if join < 1:
        bead(d, a + round(11 * side * (1 - join)), b - round(6 * (1 - join)), round(4 * grow))
    r = round((5 + join) * grow)
    if not r:
        return
    # A convex bead inverts the local blue sky and turquoise water.
    for row in range(-r, r + 1):
        w = round((r * r - row * row) ** 0.5)
        color = coast.getpixel((a, y - 6 * row))
        d.line((a - w, b + row, a + w, b + row), color)
    oval(d, a, b, r, r, None, "#15517c")
    if r >= 3:
        d.arc((a - r + 1, b - r + 1, a + r - 1, b + r - 1), 10, 145, "#acffff", 2)
        oval(d, a - 2, b - 2, 1, 1, white)
        d.point((a + 2, b - 3), white)
    if 0 < join < 1:
        star(d, a - 3, b - 4, round(4 * sin(pi * join)), white)


def glasses(t, u):
    landscape = draw_coast(t)
    im = landscape.copy()
    d = ImageDraw.Draw(im, "RGBA")
    y = 184 + round(4 * sin(t * 3) + 55 * (1 - ease(u * 5)))
    oval(d, 108, 281, 81, 6, (113, 61, 70, 59))
    for x, k in [(61, -1), (155, 1)]:
        d.line((x + k * 45, y - 17, x + k * 14, y - 50, x - k * 6, y - 51, x - k * 13, y - 40), ink, 7)
        d.line((x + k * 44, y - 19, x + k * 14, y - 52, x - k * 6, y - 53), "#6b557b", 2)
    d.arc((91, y - 11, 125, y + 14), 185, 355, ink, 9)
    d.rectangle((11, y - 24, 22, y - 12), ink)
    d.rectangle((195, y - 24, 205, y - 12), ink)
    for x, k in [(61, -1), (155, 1)]:
        oval(d, x, y, 44, 39, (18, 101, 156, 78), ink, 6)
        oval(d, x, y, 37, 32, None, "#fffdf1", 1)
        d.arc((x - 42, y - 37, x + 42, y + 37), 208, 300, "#5d5980", 2)
        # Warm breath reaches the bridge first. Advance the mist across each
        # lens in mirrored columns, clipping the cloud to the inner ellipse.
        fog = ease((u - 0.16) * 1.85)
        for j in range(-35, 36):
            h = round(30 * (1 - (j / 35) ** 2) ** 0.5)
            q = ease((fog * 1.58 - (j + 35) / 89 + 0.05 * sin(j * 0.41)) / 0.78)
            v = x + k * j
            d.line((v, y - h, v, y + h), (222, 251, 255, round(197 * q)))
            if 0.05 < q < 0.96:
                d.line((v, y - h, v, y + h), (237, 255, 255, round(54 * sin(pi * q))))
        rng = Random(x)
        for j in range(188):
            ang = rng.random() * tau
            rr = 32 * rng.random() ** 0.5
            a = round(x + rr * cos(ang))
            b = round(y + rr * 0.86 * sin(ang))
            if fog < rng.random():
                continue
            if j % 12 == 0:
                oval(d, a, b, 2, 2, "#98d6ea", "#78bcd3")
                d.point((a - 1, b - 1), white)
                d.point((a, b + 1), white)
            else:
                d.point((a, b), white)
        d.line((x - 21, y + 8, x + 1, y - 22), (255, 255, 255, 153), 6)
        d.line((x - 11, y + 8, x + 8, y - 18), (255, 255, 255, 159), 2)
        # A wave of microdroplets forms at the periphery of each cold lens.
        for j in range(22):
            ang = tau * j / 22 + k * 0.13
            dist = 26 + 6 * sin(j * 9)
            xx = x + round(dist * cos(ang))
            yy = y + round(dist * 0.79 * sin(ang))
            r = round((1.1 + 0.88 * cos(j * 15)) * ease((fog - 0.3 - j * 0.017) * 3))
            if r:
                oval(d, xx, yy, r, r, "#b7effc", "#579ac9")
                d.point((xx - r + 1, yy - r + 1), white)
        clearing(d, landscape, x, y, k, u)
        d.rectangle((x + k * 44 - 2, y - 20, x + k * 44 + 2, y - 18), "#ffd76f")
        star(d, x + 20, y - 32, 6 * max(0, sin(t * 5 + k)), white)
    return im, [(108, 248, "冷镜片  +  暖湿空气", 11, "#fffedd")]


def draw(shot, u, t):
    key = shot["id"]
    if key == "hero":
        return hero(t, 1 + 0.058 * ease(u)), []
    if key == "return":
        return hero(t, 1 + 0.058 * (1 - ease(u))), []
    if key == "compare":
        return pair(t, u)
    if key == "push":
        return zoom(t, u)
    if key in ("vapor", "cool", "beads"):
        return macro(key, u, t)
    if key == "glasses":
        return glasses(t, u)
    raise KeyError(key)
