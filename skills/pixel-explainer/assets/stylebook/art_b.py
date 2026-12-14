"""Original motion design plates 04–06. Software vector rendering, 540 × 960 logical units."""

from functools import lru_cache
from math import pi, tau, cos, sin, sqrt
from random import Random
from PIL import Image
import skia as s
import os

if __package__:
    from . import refine_first
    from .font_paths import font_path
    from .vapor import closeup
else:
    import refine_first
    from font_paths import font_path
    from vapor import closeup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"
EN_LABELS = {
    "密封": "Sealed",
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "水分子": "Water molecule",
    "罐壁": "Wall",
    "罐壁温度": "Surface temp.",
    "露点 18°C": "Dew point 18°C",
    "温度示例": "Example",
    "气态": "Vapor",
    "液态": "Liquid",
    "汽水": "Soda",
    "罐外空气": "Outside air",
    "微小水滴": "Tiny droplets",
    "凝成水珠": "Drops form",
    "水滴": "Drops",
    "气态 → 液态": "Gas → liquid",
    "冷镜片  +  暖湿空气": "Cold lenses + humid air",
    "冷镜片 × 暖湿空气": "Cold lenses + humid air",
    "冷镜片碰上暖湿空气": "Cold lenses + humid air",
    "热力学图解": "SECTION VIEW",
}


@lru_cache(None)
def face(name):
    return s.Typeface.MakeFromFile(font_path(name))


@lru_cache(130)
def font(name, size):
    f = s.Font(face(name), size)
    f.setSubpixel(True)
    f.setEdging(s.Font.Edging.kAntiAlias)
    return f


def rgba(color, opacity=1):
    return (round(max(0, min(1, opacity)) * 255) << 24) | (color & 0xFFFFFF)


def ink(color, w=0, a=1):
    p = s.Paint(AntiAlias=True)
    if isinstance(color, int):
        p.setColor(rgba(color, a))
    else:
        p.setShader(color)
        p.setAlphaf(a)
    if w:
        p.setStrokeWidth(w)
        p.setStrokeCap(s.Paint.kRound_Cap)
        p.setStrokeJoin(s.Paint.kRound_Join)
        p.setStyle(s.Paint.kStroke_Style)
    return p


def grad(x, y, x2, y2, *cols, pos=None):
    return s.GradientShader.MakeLinear([(x, y), (x2, y2)], [rgba(c) for c in cols], pos)


def glow(c, x, y, r, col, a):
    brush = s.GradientShader.MakeRadial(
        (x, y), r, [rgba(col, a), rgba(col, a * 0.38), rgba(col, 0)], [0, 0.44, 1]
    )
    c.drawCircle(x, y, r, ink(brush))


def box(c, x, y, w, h, col, sw=0, a=1, r=0):
    c.drawRoundRect(s.Rect.MakeXYWH(x, y, w, h), r, r, ink(col, sw, a))


def oval(c, x, y, rx, ry, col, w=0, a=1):
    c.drawOval(s.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry), ink(col, w, a))


def circ(c, x, y, r, col, w=0, a=1):
    if r > 0.1:
        c.drawCircle(x, y, r, ink(col, w, a))


def arc(c, x, y, r, start, angle, col, w=1, a=1, ry=None):
    ry = r if ry is None else ry
    c.drawArc(s.Rect.MakeXYWH(x - r, y - ry, 2 * r, 2 * ry), start, angle, False, ink(col, w, a))


def line(c, x1, y1, x2, y2, col, w=1, a=1):
    c.drawLine(x1, y1, x2, y2, ink(col, w, a))


def poly(c, pts, col, w=0, a=1, close=True):
    path = s.Path()
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    if close:
        path.close()
    c.drawPath(path, ink(col, w, a))


def label(c, x, y, text, size, col, fo="msyhbd.ttc", align=0, a=1, sw=0):
    if EN:
        text = EN_LABELS.get(text, text)
        if fo == "msyhbd.ttc":
            fo = "arialbd.ttf"
        if fo == "Dengb.ttf":
            fo = "consolab.ttf"
    f = font(fo, size)
    width = f.measureText(text)
    if EN:
        limit = 470
        if text == "Dew point 18°C":
            limit = 123 if size == 18 else 224
        elif text == "Outside air":
            limit = 114
        elif text == "Drops":
            limit = 115
        elif text == "Drops form" and size < 30:
            limit = 196
        elif text == "Tiny droplets":
            limit = 138
        if width > limit:
            size = round(size * limit / width, 1)
            f = font(fo, size)
            width = f.measureText(text)
    # CJK and Latin text share a centerline
    c.drawString(
        text,
        x - width * (align + 1) / 2,
        y + size * (0.365 if text.isascii() else 0.377),
        f,
        ink(col, sw, a),
    )


def transform(c, x, y, z=1, theta=0):
    c.save()
    c.translate(x, y)
    c.rotate(theta)
    c.scale(z, z)


def clip(c, x, y, w, h):
    c.save()
    c.clipRect(s.Rect.MakeXYWH(x, y, w, h))


def ease(v):
    v = max(0, min(1, v))
    return v * v * (3 - 2 * v)


def star(c, x, y, r, col, w=1):
    line(c, x - r, y, x + r, y, col, w)
    line(c, x, y - r, x, y + r, col, w)


def metal(c, y=0):
    return grad(-105, y, 105, y, 0x203258, 0x7DCCEE, 0xFFFFFF, 0x608BB8, 0x45326A, 0xFFB5DF, 0x122049)


def canbody():
    p = s.Path()
    p.moveTo(-92, -176)
    p.cubicTo(-93, -160, -110, -163, -110, -143)
    p.lineTo(-110, 145)
    p.cubicTo(-110, 160, -100, 162, -94, 174)
    p.cubicTo(-88, 201, 88, 201, 94, 174)
    p.cubicTo(100, 162, 110, 160, 110, 145)
    p.lineTo(110, -143)
    p.cubicTo(110, -163, 93, -160, 92, -176)
    p.close()
    return p


def tab(c, x, y, col, edge, fill):
    transform(c, x, y, 1, -8)
    oval(c, 0, 0, 30, 8, fill)
    oval(c, 0, 0, 30, 8, col, 2)
    oval(c, 13, 0, 11, 4, edge, 1.6)
    oval(c, -14, 0, 7, 2.5, col)
    c.restore()


@lru_cache(1)
def marks():
    rng = Random(436)
    return [
        (rng.uniform(-98, 98), rng.uniform(-145, 143), rng.uniform(1.2, 6.5), rng.random())
        for _ in range(41)
    ]


def wet(c, kind, t, amount):
    refine_first.finish(c, kind, t, amount)
    if amount <= 0:
        return
    for i, (x, y, r, v) in enumerate(
        marks()
        + [
            (82, -88 + 228 * ease(((t + 0.45) % 3) / 2.95), 10, 0.02),
            (-77, 88, 8, 0.07),
            (-89, -58, 7, 0.01),
        ]
    ):
        if abs(x) < 66 and -79 < y < 86:
            continue
        r *= ease(amount * 1.52 - 0.8 * v)
        if r < 0.4:
            continue
        if kind == 4:
            circ(c, x, y, r, 0x54EAFD, 0, 0.32)
            circ(c, x, y, r, 0x95FFFF, 1.2)
            arc(c, x, y, r * 0.63, 190, 78, 0xFFFFFF, 1)
        elif kind == 5:
            oval(c, x, y + r * 0.28, r * 0.98, r * 1.09, 0x13052C, 0, 0.5)
            circ(c, x, y, r, grad(x, y - r, x, y + r, 0x131056, 0x1784AE, 0x99FFFF), 0, 0.85)
            arc(c, x, y, r * 0.83, 16, 120, 0xB8FFFF, 1.35)
            circ(c, x - r * 0.29, y - r * 0.35, r * 0.24, 0xFFFFFF)
        else:
            circ(c, x, y, r + 1, 0x244BBE)
            circ(c, x - r * 0.2, y - r * 0.29, r * 0.29, 0xFAF6E9)
        if r > 4 and kind != 6:
            k = max(0, sin(t * 5 + i * 2.54)) ** 14
            if k > 0.05:
                star(c, x - r * 0.35, y - r * 0.4, 9 * k, 0xFDFAFF, 1.8)


def mol(c, x, y, R, t, k):
    if R < 1:
        return
    stroke, hi, lo = {
        4: (0x87DFF7, 0xE4FCFF, 0x104478),
        5: (0xFF80CB, 0xFCF6FF, 0x270254),
        6: (0x111414, 0x2758D6, 0xF14524),
    }[k]
    arms = [(x + 1.48 * R * cos(t + ang), y + 1.48 * R * sin(t + ang)) for ang in (-0.912, 0.912)]
    for a, b in arms:
        line(c, x, y, a, b, stroke, max(1.3, R * 0.21))
    if k == 5 and R >= 18:
        glow(c, x, y, R * 2.2, 0x43AAFF, 0.66)
    for cx, cy, r, main in [(x, y, R, True)] + [(aa, bb, R * 0.56, False) for aa, bb in arms]:
        if k == 6:
            circ(c, cx, cy, r, lo if main else hi)
        elif k == 4:
            circ(c, cx, cy, r, 0x1A678E if main else lo)
            circ(c, cx, cy, r, hi, 1.4)
            if r > 10:
                arc(c, cx, cy, r * 0.77, 201, 84, stroke, 1.5)
                oval(c, cx, cy, r * 0.15, r, stroke, 0.7, 0.68)
                oval(c, cx, cy, r, r * 0.21, stroke, 0.7, 0.68)
        else:
            sh = s.GradientShader.MakeRadial(
                (cx - r * 0.32, cy - r * 0.42),
                1.4 * r,
                [
                    rgba(v)
                    for v in (
                        [0xFFFFFF, 0x4CFDFF, 0x2B42BB, 0xD551FF]
                        if main
                        else [0xFFFFFF, 0xFFA7DC, 0xFB278F, 0x701989]
                    )
                ],
                [0, 0.26, 0.76, 1],
            )
            circ(c, cx, cy, r, sh)
            circ(c, cx, cy, r, hi, 1, 0.68)


def fogglass(c, k, u, t):
    fog = ease((u - 0.1) * 1.6)
    x, y = 270, 475 - 41 * ease(u * 2.5) + 8 * sin(t * 2.1)
    transform(
        c,
        x,
        y,
        0.86 + ease(u * 2.5) * 0.14,
        (-12 if k == 4 else 10 if k == 5 else -16) * (1 - ease(u * 0.94)),
    )
    color = {4: 0xE6FCFF, 5: 0xFF5CC0, 6: 0x111515}[k]
    cyan = {4: 0x70E4FF, 5: 0x94FFFF, 6: 0x1847CE}[k]
    if k != 6:
        for side in (-1, 1):
            for w, col in [(9, color), (5, 0x152651)]:
                poly(
                    c,
                    [(side * 211, -35), (side * 96, -144), (side * 29, -140), (side * 12, -111)],
                    col,
                    w,
                    1,
                    False,
                )
    arc(c, 0, -12, 53, 201, 138, color, 12, 1, 34)
    for side in (-1, 1):
        xx = side * 117
        circ(c, xx, 0, 100, cyan, 0, 0.12)
        circ(c, xx, 0, 100, color, 16 if k == 6 else 11)
        if k != 6:
            circ(c, xx, 0, 100, 0x192252, 5)
            circ(c, xx, 0, 92, cyan, 1.4)
        line(c, xx + side * 100, -32, xx + side * 118, -32, color, 17)
        circ(c, xx + side * 111, -32, 0.3 if k == 6 else 3, 0x181952)
        if k != 6:
            circ(c, xx, 0, 91, 0xC3F3FF, 0, 0.73 * fog)
            arc(c, xx, 0, 78, 191, 84, 0xFFFFFF, 4, 0.94)
        rg = Random(94 + side)
        for j in range(175):
            an = rg.random() * tau
            dist = 87 * sqrt(rg.random())
            fx = xx + dist * cos(an)
            fy = dist * sin(an)
            v = ease(fog * 2 - rg.random())
            if k == 6:
                circ(c, fx, fy, rg.uniform(1, 7) * v, 0x244BCC)
            else:
                circ(c, fx, fy, rg.uniform(0.6, 3.2) * v, 0xFCFFFF)
    c.restore()


def temp(u):
    return round(26 - 20 * ease((u - 0.18) / 0.72))


def drip(c, wall, top, idx, u, t, k):
    # Spherical caps grow only on the air side. Merge around t=21.55s.
    q = 0 if idx == 4 else u
    growth = ease((u - 0.48) * 2.32) if idx == 4 else 1

    def bead(yy, r):
        if r < 0.6:
            return
        fill = {4: 0x2F8EB4, 5: 0x008DBD, 6: 0x254DD1}[k]
        rim = {4: 0xA9FCFF, 5: 0xBBFFFF, 6: 0x254DD1}[k]
        if k == 5:
            fill = grad(
                wall, yy - r, wall + r * 0.5, yy + r, 0x54FFFF, 0x287FCB, 0x191876, 0x8867ED, 0x58FAFF
            )
        path = s.Path()
        path.arcTo(s.Rect.MakeXYWH(wall - r * 0.81, yy - r, 1.62 * r, 2 * r), -90, 180, True)
        path.close()
        c.drawPath(path, ink(fill))
        c.drawPath(path, ink(rim, 2))
        if k != 6 and r > 8:
            arc(c, wall, yy, 0.64 * r, -72, 36, 0xE6FFFF, max(1, 0.08 * r), 0.98, 0.77 * r)
        if k == 4 and r > 23:
            arc(c, wall, yy, 0.36 * r, -90, 180, 0xC8FAFF, 1, 0.8, r)
            arc(c, wall, yy, 0.8 * r, -90, 180, 0xC8FAFF, 1, 0.8, r * 0.24)

    for y, r in [(14, 12), (53, 21), (98, 8), (347, 19), (400, 14), (451, 28)]:
        bead(top + y, r * growth * (1 + 0.44 * q))
    if q > 0.703:
        y = top + 247 + 191 * ease((q - 0.703) / 0.287)
        line(c, wall + 3, top + 239, wall + 3, y, 0x81D6FF if k != 6 else 0x254DD1, 4)
    c.save()
    c.translate(wall, top)
    wall = 0
    refine_first.fuse(c, bead, growth, q, 0.648, 247, 57, 14, 39, 191)
    c.restore()


# 04 · Plotter paper, projection and sectional drafting
P, W, A, Y, B = 0x0A3979, 0xE2FAFF, 0x63DEFF, 0xFFDA72, 0x185393


def plate(bg):
    srf = s.Surface(1080, 1920)
    c = srf.getCanvas()
    c.scale(2, 2)
    c.clear(rgba(bg))
    return srf, c


@lru_cache(None)
def drafting():
    surf, c = plate(P)
    box(c, 0, 0, 540, 960, grad(0, 0, 520, 920, 0x0A396F, 0x10579B, 0x0D417C, 0x092D64))
    for a in range(2):
        for t in range(0, (960 if a else 540) + 1, 12):
            w = 0.75 if t % 60 == 0 else 0.47
            alpha = 0.27 if t % 60 == 0 else 0.09
            if a:
                line(c, 0, t, 540, t, A, w, alpha)
            else:
                line(c, t, 0, t, 960, A, w, alpha)
    box(c, 18, 21, 504, 916, W, 1, 0.76)
    box(c, 22, 25, 496, 908, A, 0.5, 0.64)
    for z in range(30, 529, 60):
        for h in (25, 933):
            star(c, z, h, 4, W, 0.67)
    for z in range(60, 920, 60):
        for h in (22, 518):
            star(c, h, z, 4, W, 0.67)
    for y in [75, 882]:
        line(c, 22, y, 518, y, A, 1)
    for x in [324, 430]:
        line(c, x, 882, x, 933, A, 1)
    label(c, 37, 908, "SECTION    /    CONDENSATION", 16, W, "consolab.ttf", -1)
    label(c, 377, 908, "H2O", 18, W, "consolab.ttf")
    label(c, 474, 908, "A — A", 15, W, "consolab.ttf")
    return surf.makeImageSnapshot()


def dash(c, x, y, x2, y2, col, gap=12):
    step = round(max(abs(y2 - y), abs(x2 - x)) / gap)
    for i in range(step):
        a = i / step
        b = (i + 0.59) / step
        line(c, x + a * (x2 - x), y + a * (y2 - y), x + b * (x2 - x), y + b * (y2 - y), col, 0.85, 0.72)


def arrow(c, x, y, side, clr=Y):
    poly(c, [(x, y), (x + side * 13, y - 2.4), (x + side * 13, y + 2.4)], clr)


def bcan(c, t, moist):
    body = canbody()
    c.drawPath(body, ink(P))
    c.drawPath(body, ink(W, 1.9))
    c.save()
    c.clipPath(body)
    for j in range(0, 41):
        x = 110 * cos(j * pi / 40)
        line(c, x, -154, x, 156, A, 0.7, 0.5)
    for j in range(-146, 150, 36):
        oval(c, 0, j, 110, 26, A, 0.75, 0.6)
    for j in [-142, 141]:
        arc(c, 0, j, 110, 0, 180, W, 1.8, 1, 26)
    for x in [-89, -86, 91]:
        line(c, x, -146, x, 151, W, 1)
    c.restore()
    oval(c, 0, -178, 95, 25, 0x1A5494)
    oval(c, 0, -178, 95, 25, W, 2.25)
    oval(c, 0, -178, 89, 21, A, 1)
    oval(c, -34, -174, 35, 10, W, 1.2)
    tab(c, 12, -179, W, A, P)
    arc(c, 0, -175, 95, 0, 180, W, 2, 1, 28)
    arc(c, 0, 174, 94, 0, 180, W, 1.5, 1, 24)
    circ(c, 0, 7, 64, P)
    circ(c, 0, 7, 64, A, 1.4)
    circ(c, 0, 7, 57, W, 0.8)
    label(c, 0, 2, "SODA", 38, W, "consolab.ttf")
    label(c, 0, 30, "ORANGE", 12, Y, "consolab.ttf")
    dash(c, -139, 7, -64, 7, W, 8)
    dash(c, 64, 7, 139, 7, W, 8)
    wet(c, 4, t, moist)


def layer(c, pic):
    c.save()
    c.scale(0.5, 0.5)
    c.drawImage(pic, 0, 0)
    c.restore()


def blueprint(c, idx, u, t):
    layer(c, drafting())
    label(c, 37, 50, "THERMODYNAMICS", 18, W, "consolab.ttf", -1)
    label(c, 500, 50, "热力学图解", 16, A, "Dengb.ttf", 1)
    title = (
        [
            "Why do cans sweat?",
            "Warm vs. cold",
            "The can wall",
            "Water vapor",
            "Below the dew point",
            "Droplets merge",
            "Foggy glasses",
            "Water from the air",
        ]
        if EN
        else [
            "冰汽水也会冒汗？",
            "同一环境，两种温度",
            "放大罐壁",
            "空气里的水蒸气",
            "低于露点，就会凝结",
            "水珠逐渐汇合",
            "眼镜起雾也一样",
            "水珠来自空气",
        ]
    )[idx]
    label(c, 270, 135, title, 46 if len(title) <= 8 else 42, W, "Dengb.ttf")
    yy = 464
    if idx in (0, 7):
        # Dimension lines move in registration with the orthographic view.
        z = 1 + 0.05 * (ease(u) if idx == 0 else 1 - ease(u))
        transform(c, 270, 466, z)
        for x in (-134, 134):
            dash(c, x, -201, x, 191, A, 11)
        dash(c, 0, -253, 0, 237, W, 12)
        for r in [192, 198]:
            arc(c, 0, 0, r, 195 + t * 17, 66, A, 0.9)
            arc(c, 0, 0, r, 15 + t * 17, 66, A, 0.9)
        for y in [-202, 196]:
            line(c, 95, y, 178, y, A, 1)
        line(c, 163, -202, 163, 196, Y)
        for sign in (-1, 1):
            poly(c, [(163, sign * 197), (160, sign * 184), (166, sign * 184)], Y)
        transform(c, 189, 0, 1, -90)
        label(c, 0, 0, "HEIGHT   /   H", 15, Y, "consolab.ttf")
        c.restore()
        bcan(c, t, 1)
        # Small leader terminates at the rolled rim
        poly(c, [(-66, -189), (-113, -217), (-194, -217)], Y, 1.3, 1, False)
        circ(c, -66, -189, 2.6, Y)
        label(c, -157, -233, "密封", 17, Y)
        line(c, -110, 154, -110, 227, A, 1)
        line(c, 110, 154, 110, 227, A, 1)
        line(c, -110, 216, 110, 216, Y)
        arrow(c, -110, 216, 1)
        arrow(c, 110, 216, -1)
        label(c, 0, 235, "DIAMETER   /   D", 14, Y, "consolab.ttf")
        c.restore()
    elif idx == 1:
        for i, x in enumerate([150, 390]):
            transform(c, x, 449, 0.80 + 0.06 * ease(u * 3 - i * 0.25))
            bcan(c, t, ease((u - 0.22) * 1.5) if i else 0)
            c.restore()
            label(c, x, 675, ["常温", "冰镇"][i], 26, [W, Y][i])
        dash(c, 270, 248, 270, 687, A)
    elif idx == 2:
        focus = ease(u * 1.7)
        z = 1 + 1.35 * focus + 2.6 * ease((u - 0.68) * 3.13)
        clip(c, 25, 199, 490, 553)
        transform(c, 270 - 99 * z * focus, 469, z)
        bcan(c, t, 1)
        c.restore()
        x = 270 + (1 - focus) * 104
        for k in range(4):
            arc(c, x, 463, 74 + 20 * ease(u * 3), t * 36 + k * 90, 75, Y, 2)
        star(c, x, 463, 20, Y, 2)
        c.restore()
    elif idx in (3, 4, 5):
        clip(c, 32, 207, 475, 538)
        for j in range(38):
            x = 45 + ((j * 37) % 84) + 6 * sin(j + t * 1.4)
            y = 212 + ((j * 65 - t * 21) % 544)
            circ(c, x, y, 4 + (j * 17) % 11, A, 0.85, 0.74)
        box(c, 149, 212, 34, 536, P)
        for i in range(223, 746, 11):
            line(c, 149, i, 183, i - 27, A, 0.9)
        for x in [146, 150, 182, 186]:
            line(c, x, 204, x, 752, W, 1.6 if x in (146, 186) else 1)
        for ix in range(18):
            x = 208 + abs((ix * 171 - 27 * t) % 592 - 296)
            y = 231 + ix * 32 + 8 * sin(ix + t)
            if idx == 3 and 316 < y < 593 and x > 232:
                continue
            if idx == 4 and x > 272:
                continue
            radius = 8 + ix % 3 * 2
            if idx == 3:
                radius *= ease(max(abs(x - 349) - 113, abs(y - 621) - 21) / 20)
                radius *= ease(max(abs(x - 357) - 98, abs(y - 699) - 21) / 20)
            if idx == 5:
                for tx, ty in ((407, 319), (392, 627)):
                    radius *= ease(max(abs(x - tx) - 44, abs(y - ty) - 17) / 22)
            mol(c, x, y, radius, t + ix, 4)
        if idx == 3:
            for i in range(3):
                arc(c, 346, 442, 122, 120 * i + t * 18, 81, A, 1.3)
            with closeup(c, 4, t, 346, 442, 123):
                mol(c, 346, 442, 51, 2 + 0.43 * sin(1.5 * t), 4)
            label(c, 349, 621, "水分子", 26, Y)
            poly(c, [(165, 610), (207, 659), (243, 659)], Y, 1.2, 1, False)
            label(c, 277, 659, "罐壁", 19, Y)
        elif idx == 4:
            q = temp(u)
            box(c, 290, 300, 199, 360, P)
            box(c, 290, 300, 199, 360, A, 1)
            label(c, 390, 331, "罐壁温度", 20, W)
            label(c, 390, 387, f"{q}°C", 54, Y if q >= 18 else A, "consolab.ttf")
            for j in range(0, 31):
                y = 593 - 5 * j
                line(c, 309, y, 327 if j % 5 == 0 else 317, y, W)
            box(c, 333, 443, 17, 150, W, 1)
            box(c, 335, 593 - 5 * q, 13, 5 * q, A if q < 18 else Y)
            dash(c, 299, 503, 479, 503, Y, 8)
            label(c, 420, 481, "露点 18°C", 18, Y)
            label(c, 398, 629, "温度示例", 15, A)
        else:
            label(c, 407, 319, "气态", 22, W)
            label(c, 392, 627, "液态", 23, Y)
            for y in [408, 500]:
                line(c, 265, y, 368, y, Y, 1.8)
                arrow(c, 265, y, 1)
        if idx >= 4:
            drip(c, 187, 242, idx, u, t, 4)
        c.restore()
        for x, word in [(87, "汽水"), (350, "罐外空气")]:
            box(c, x - 61, 219, 122, 37, P)
            label(c, x, 237, word, 22, A)
    elif idx == 6:
        dash(c, 270, 222, 270, 646, A)
        dash(c, 38, 455, 503, 455, A)
        fogglass(c, 4, u, t)
        label(c, 270, 652, "冷镜片  +  暖湿空气", 26, Y)
        poly(c, [(328, 515), (363, 579), (467, 579)], Y, 1.3, 1, False)
        if u > 0.45:
            label(c, 424, 599, "微小水滴", 18, W)


# 05 · Night arcade. Chromed edges against a glowing purple skyline.
N, F, H, L = 0x130731, 0xFF218E, 0x51FFFF, 0xFFFBEA


@lru_cache(1)
def city():
    surf, c = plate(N)
    box(c, 0, 0, 540, 960, grad(0, 0, 0, 725, N, 0x271458, 0x671C94, 0xB41D7A, 0x26104A))
    glow(c, 270, 430, 340, 0xFF3885, 0.82)
    p = s.Path()
    p.addCircle(270, 416, 198)
    c.save()
    c.clipPath(p, doAntiAlias=True)
    box(c, 70, 218, 400, 410, grad(0, 218, 0, 609, 0xFFED87, 0xFF7957, F, 0xC119AA))
    y = 320
    for i in range(13):
        box(c, 70, y, 400, 4 + i * 0.8, 0x721275, 0, 0.85)
        y += 28 - i * 1.27
    c.restore()
    rng = Random(564)
    for i in range(98):
        x = rng.uniform(0, 540)
        y = rng.uniform(0, 428)
        if (x - 270) ** 2 + (y - 416) ** 2 > 198**2:
            circ(c, x, y, rng.uniform(0.35, 1.1), L, 0, rng.uniform(0.25, 0.89))
    for j in range(3):
        x = -31
        while x < 540:
            w = rng.randint(22, 55)
            y = 477 + j * 42 - rng.randint(0, 216) * abs(x - 256) / 260
            col = [0x722689, 0x3B185F, 0x18092D][j]
            light = rng.choice([F, H, 0xFC9CFF, 0x8D5EFF])
            if rng.random() > 0.5:
                line(c, x + w * 0.45, y, x + w * 0.45, y - 34, col, 3)
                circ(c, x + w * 0.45, y - 34, 2, F)
            box(c, x + 4, y - 11, w * 0.57, 15, col)
            box(c, x, y, w, 625 - y, col)
            line(c, x, y, x + w, y, light, 1.1, 0.75)
            for yy in range(round(y) + 7, 604, 9):
                for xx in range(x + 4, x + w - 4, 8):
                    if rng.random() > 0.67:
                        box(c, xx, yy, 4, 2, light, 0, 0.57 if j else 0.25)
            if j == 2:
                box(c, x + 2, y, 2, 615 - y, light, 0, 0.75)
                line(c, x + 6, y + 4, x + 6, 615, light, 0.8, 0.73)
            x += w + 1
    box(c, 0, 611, 540, 360, grad(0, 611, 0, 963, 0x2F0A48, N, 0x150C3B))
    for x in range(-1750, 2400, 146):
        line(c, 270 + (x - 270) * 0.05, 612, x, 960, 0xA637F2, 1.3, 0.6)
    for i in range(14):
        line(c, 0, 611 + 2 * i * i, 540, 611 + 2 * i * i, 0xFF3CDE, 1.6, 0.61)
    for i in range(0, 960, 4):
        line(c, 0, i, 540, i, 0x110224, 0.52, 0.22)
    return surf.makeImageSnapshot()


def sign(c, x, y, text, size):
    for dx, dy, col in [(-2, -1, H), (2, 2, F), (0, 0, L)]:
        label(c, x + dx, y + dy, text, size, col)


def nova(c, x, y, t):
    glow(c, x, y, 27, H, 0.65)
    star(c, x, y, 7 + 4 * sin(5 * t + x), L, 1.8)


def ncan(c, t, a):
    p = canbody()
    c.drawPath(
        p,
        ink(
            grad(-110, 0, 110, 0, 0x6FFCFA, 0x2557B0, 0x281466, 0x150735, 0x2A1456, 0x802883, 0xFA559E),
            0,
            1,
        ),
    )
    c.drawPath(p, ink(0xF3FFFF, 1.7))
    c.save()
    c.clipPath(p)
    for i in range(14):
        y = 25 * i - 173
        poly(c, [(-110, y), (-34, y + 57), (48, y + 30), (110, y - 34)], 0x7364FF, 0.78, 0.65, False)
    for i in range(10):
        line(c, -125, i * 21 - 54, 129, i * 21 - 118, 0x9F27AE, 1, 0.54)
    # Brand emblem: cut sunset and angular mountain silhouettes
    circ(c, 0, -32, 74, grad(0, -112, 0, 35, 0xFFFFA4, 0xFF7039, 0xFD177C))
    for i in range(8):
        line(c, -74, -66 + 15 * i, 74, -66 + 15 * i, 0x220640, 2.8 + i * 0.4, 0.85)
    poly(
        c,
        [(-82, 24), (-47, -54), (-28, -26), (-5, -76), (36, -21), (52, -56), (88, 13), (30, 55)],
        0x211851,
    )
    poly(
        c,
        [(-82, 24), (-47, -54), (-28, -26), (-5, -76), (36, -21), (52, -56), (88, 13)],
        H,
        1.7,
        1,
        False,
    )
    transform(c, 0, 23, 1, -11)
    c.skew(-0.23, 0)
    label(c, 0, 5, "FIZZ", 76, F, "impact.ttf", 0, 1, 6)
    label(c, 0, 3, "FIZZ", 76, 0x1C0B48, "impact.ttf", 0, 1, 4)
    label(
        c,
        0,
        0,
        "FIZZ",
        76,
        grad(0, -30, 0, 30, 0xFAFFFF, 0xC6FCFF, 0x75D3FF, 0xFF60DA, 0xFFCEFD),
        "impact.ttf",
    )
    c.restore()
    label(c, 0, 94, "O R A N G E", 14, L, "arialbd.ttf")
    for i in range(3):
        arc(c, 0, 128 + 8 * i, 112, 0, 180, F if i == 1 else H, 2.5, 0.85, 21)
    for i in range(3):
        arc(c, 0, -169 + 5 * i, 103, 0, 180, H if i == 2 else F, 1.7, 0.72, 19)
    c.restore()
    arc(c, 0, 174, 94, 0, 180, metal(c), 7, 1, 21)
    oval(c, 0, -176, 94, 20, metal(c))
    oval(c, 0, -176, 94, 20, 0xE9FDFF, 2)
    oval(c, 0, -176, 84, 15, 0x433772)
    oval(c, 0, -176, 84, 15, 0xE2E2FF, 1.1)
    oval(c, -29, -174, 36, 8, 0x7D82BD)
    tab(c, 6, -176, L, 0x5A6696, 0xB4D5FF)
    arc(c, 0, -174, 94, 0, 180, metal(c), 5, 1, 21)
    line(c, -109, -140, -109, 141, H, 3.6)
    line(c, 108, -138, 108, 142, F, 3.4)
    wet(c, 5, t, a)
    nova(c, -85, -166, t)


@lru_cache(2)
def microplate(sliced):
    surf, c = plate(N)
    box(c, 0, 0, 540, 960, grad(0, 0, 365, 780, 0x070626, 0x310D5A, 0x0C0B27))
    glow(c, 336, 440, 254, 0x162FC3, 0.53)
    glow(c, 380, 681, 201, 0xC7067D, 0.21)
    if sliced:
        box(c, 0, 185, 137, 595, grad(0, 0, 137, 0, 0x9E145C, 0xFF502A, 0xFA883A))
        box(c, 137, 184, 24, 594, grad(137, 0, 161, 0, 0xFA97DE, 0x34285B, 0xEA42CF, 0x32FAFF))
    return surf.makeImageSnapshot()


def nightmicro(c, idx, u, t):
    layer(c, microplate(idx != 3))
    for i in range(96):
        x = 17 + (i * 381 + 17 * t) % 501
        y = 204 + (i * 719 - 18 * t) % 524
        circ(c, x, y, 0.7 + i % 4, 0x7DDFFF, 0, 0.22)
    if idx == 3:
        for j in range(3):
            transform(c, 270, 437, 1, j * 60 + t * 7)
            oval(c, 0, 0, 207, 122, H if j == 1 else F, 1.65, 0.71)
            x = 207 * cos(t * 1.7 + j)
            y = 122 * sin(t * 1.7 + j)
            glow(c, x, y, 32, L, 0.46)
            circ(c, x, y, 4, L)
            c.restore()
        with closeup(c, 5, t, 270, 437, 178):
            mol(c, 270, 437, 84, 1.2 + sin(t * 1.36) * 0.61, 5)
        for i in range(10):
            ang = i * tau / 10 + t * 0.18
            mol(c, 270 + 230 * cos(ang), 432 + 237 * sin(ang), 11 + 2 * sin(t + i), ang + t, 5)
        sign(c, 270, 708, "水分子", 29)
        return
    # A solid can wall, edge-lit, with luminous gas on its right.
    clip(c, 0, 185, 540, 589)
    line(c, 161, 185, 161, 791, H, 3)
    for i in range(24):
        x = 11 + ((i * 41) % 111) + 9 * sin(t + i)
        y = 198 + ((i * 83 - 53 * t) % 592)
        circ(c, x, y, 3 + i % 12, 0xFFCEE4, 1.5, 0.7)
    for i in range(16):
        x = 197 + ((i * 243 - 87 * t) % 368)
        y = 234 + 31 * i + 14 * sin(t + i)
        if idx == 4 and x > 274:
            continue
        if idx == 5 and x > 258 and 426 < y < 553:
            continue
        mol(c, x, y, 7 + (i % 5) * 2, t * 2 + i, 5)
    drip(c, 164, 245, idx, u, t, 5)
    c.restore()
    label(c, 66, 227, "汽水", 21, N)
    label(c, 279, 227, "罐外空气", 21, H)
    if idx == 4:
        q = temp(u)
        for i in range(25):
            arc(c, 388, 433, 114, 140 + i * 10, 7, H if i < q * 0.81 else 0x763174, 8)
        label(c, 386, 418, f"{q}°C", 53, L, "arialbd.ttf")
        label(c, 386, 465, "罐壁", 22, H)
        label(c, 386, 571, "露点 18°C", 29, 0xFF99DB)
        label(c, 386, 612, "温度示例", 16, L)
    else:
        sign(c, 373, 469, "凝成水珠", 27)
        for j in range(3):
            x = 288 + j * 27 - 10 * sin(t * 5)
            poly(c, [(x + 13, 505), (x, 521), (x + 13, 537)], H, 4, 0.98 - j * 0.23, False)
    for y in [183, 774]:
        box(c, 0, y - 3, 540, 6, H, 0, 0.12)
        line(c, 0, y, 540, y, H, 1.8)


@lru_cache(1)
def glassplate():
    surf, c = plate(N)
    layer(c, city())
    box(c, 0, 193, 540, 418, N, 0, 0.48)
    return surf.makeImageSnapshot()


def neon(c, idx, u, t):
    if idx not in (3, 4, 5):
        layer(c, city())
    if idx not in (3, 4, 5):
        for i in range(14):
            x = (i * 175 + 16 * t) % 560 - 10
            y = 210 + (i * 89 - 19 * t) % 422
            a = 0.5 + 0.48 * sin(i * 2 + t * 3)
            glow(c, x, y, 11, H if i % 3 else F, a)
            circ(c, x, y, 1.7, L, 0, a)
        if idx in (0, 7):
            yy = 437 + 18 * sin(t * tau / 3)
            oval(c, 270, 698, 156, 26, 0x090520, 0, 0.84)
            oval(c, 270, 695, 176 + 12 * sin(t * 2.5), 35, F, 2.4)
            oval(c, 270, 695, 159 + 8 * sin(t * 2.5), 31, H, 1.4)
            transform(c, 270, yy, 1.134 + sin(t * 2.8) * 0.025, -13 + 4 * sin(t * tau / 3))
            ncan(c, t, 1)
            c.restore()
            nova(c, 462, 327, t)
            nova(c, 81, 569, t)
        elif idx == 1:
            for j, x in enumerate([145, 395]):
                yy = 441 + 10 * sin(t * 3 + j)
                oval(c, x, 650, 112, 17, H if j else F, 2)
                transform(c, x, yy, 0.91, (-1 if j else 1) * (1 - ease(u * 3)) * 7)
                ncan(c, t, ease((u - 0.22) * 1.7) if j else 0)
                c.restore()
                sign(c, x, 700, ["常温", "冰镇"][j], 28)
        elif idx == 2:
            f = ease(u * 1.5)
            z = 1 + f * 1.45 + 1.5 * ease((u - 0.62) * 2.7)
            src = 270 - 92 * f * z
            transform(c, src, 423, z, -11 * (1 - f))
            ncan(c, t, 1)
            c.restore()
            for i in range(4):
                arc(c, 270, 445, 84, 90 * i + t * 50, 62, H, 3)
            star(c, 270, 445, 26, H, 2.4)
            y = 193 + (t * 292) % 527
            line(c, 0, y, 540, y, H, 1.9)
            box(c, 0, y - 32, 540, 32, grad(0, y - 32, 0, y, 0x210324, H), 0, 0.22)
        else:
            layer(c, glassplate())
            fogglass(c, 5, u, t)
            sign(c, 270, 689, "冷镜片 × 暖湿空气", 28)
    else:
        nightmicro(c, idx, u, t)
    title = (
        [
            "WHY DO CANS SWEAT?",
            "WHICH GETS WET?",
            "ZOOM IN",
            "HIDDEN WATER",
            "THE DEW POINT",
            "DROPS FORM",
            "FOGGY GLASSES",
            "WATER FROM THE AIR",
        ]
        if EN
        else [
            "冰汽水也会冒汗？",
            "哪一罐会湿？",
            "放大罐壁",
            "空气里藏着水",
            "关键是露点",
            "水蒸气凝结了",
            "眼镜起雾也一样",
            "水珠来自空气",
        ]
    )[idx]
    if idx == 2:
        box(c, 0, 0, 540, 177, N)
    transform(c, 270, 118, 1, -4 if idx in [0, 7] else -1.4)
    c.skew(-0.12, 0)
    sign(c, 0, 0, title, 50 if len(title) > 6 else 56)
    line(c, -197, 40, 42, 40, H, 2.6)
    line(c, 56, 40, 202, 40, F, 2.6)
    c.restore()


# 06 · Swiss poster. Large asymmetric text and restrained spot colors.
CREAM, INK, BLUE, RED = 0xF5F0E5, 0x141414, 0x244BCC, 0xF14424


def scan(c, t, m):
    body = canbody()
    c.drawPath(body, ink(RED))
    c.save()
    c.clipPath(body)
    for i, col in enumerate((CREAM, INK, CREAM)):
        poly(c, [(-118, -25 + 37 * i), (118, -134 + 37 * i), (118, -98 + 37 * i), (-118, 11 + 37 * i)], col)
    c.restore()
    arc(c, 0, 169, 95, 0, 180, INK, 6, 1, 24)
    oval(c, 0, -176, 95, 21, INK)
    oval(c, 0, -177, 88, 16, CREAM)
    oval(c, -33, -175, 30, 8, INK)
    tab(c, 8, -177, INK, CREAM, INK)
    label(c, -0.5, 85, "POP", 71, INK, "arialbd.ttf")
    label(c, 0, 133, "O R A N G E", 14, CREAM, "arialbd.ttf")
    wet(c, 6, t, m)


def blackpointer(c, x, y, z, theta=0):
    transform(c, x, y, z, theta)
    line(c, -32, 0, 32, 0, INK, 6)
    poly(c, [(16, -17), (33, 0), (16, 17)], INK, 6, 1, False)
    c.restore()


def swiss(c, idx, u, t):
    c.clear(rgba(CREAM))
    box(c, 32, 36, 475, 3, INK)
    label(c, 32, 65, "Condensation", 20, INK, "arialbd.ttf", -1)
    label(c, 505, 65, "气态 → 液态", 17, INK, "msyhbd.ttc", 1)
    line(c, 32, 89, 507, 89, INK, 1.4)
    if idx in (0, 7):
        # A typographic diagonal balances the cylinder moving against the disk.
        if EN:
            txt = ("Why do cans", "sweat?") if idx == 0 else ("Water from", "the air")
        else:
            txt = ("冰汽水也会", "冒汗？") if idx == 0 else ("水珠来自", "空气")
        label(c, 30, 146 if EN else 154, txt[0], 65 if EN else 71, INK, "msyhbd.ttc", -1)
        label(
            c, 30, 222 if EN else 246, txt[1], 75 if EN else 92 if idx == 0 else 99, RED, "msyhbd.ttc", -1
        )
        circ(c, 108 + 52 * sin(t * pi / 3), 533, 207, BLUE)
        if EN:
            transform(
                c, 325 + 8 * cos(t * tau / 3), 491 + 6 * sin(t * tau / 3), 1.03, 23 + 5 * sin(t * tau / 3)
            )
        else:
            transform(
                c,
                328 + 10 * cos(t * tau / 3),
                474 + 9 * sin(t * tau / 3),
                1.16,
                23 + 5 * sin(t * tau / 3),
            )
        scan(c, t, 1)
        c.restore()
        for i in range(8):
            y = 318 + (i * 57 - t * 59) % 419
            x = 53 + (i * 71) % 83
            dot = 8 + (i % 3) * 5
            color = CREAM if (x - (108 + 52 * sin(t * pi / 3))) ** 2 + (y - 533) ** 2 < 207**2 else BLUE
            circ(c, x, y, dot, color)
    else:
        title = (
            ["", "Which can?", "Close up", "Water vapor", "Dew point", "Drops form", "Foggy lenses", ""]
            if EN
            else ["", "哪罐会湿？", "放大罐壁", "看不见的水", "露点", "凝结成水滴", "眼镜起雾", ""]
        )[idx]
        label(c, 30, 168, title, 74, INK, "msyhbd.ttc", -1)
    if idx == 1:
        circ(c, 405, 458, 158 * ease((u + 0.07) * 2), BLUE)
        for i, x in enumerate([140, 400]):
            transform(
                c,
                x,
                463 + 40 * (1 - ease((u - i * 0.055) * 4)),
                0.91,
                (-1 if i else 1) * 9 * (1 - ease(u * 3)),
            )
            scan(c, t, ease((u - 0.15) * 1.45) if i else 0)
            c.restore()
            label(c, x, 688, ["常温", "冰镇"][i], 31, [INK, BLUE][i])
        blackpointer(c, 270, 456, 0.61)
    elif idx == 2:
        clip(c, 0, 260, 540, 474)
        z = 1.07 + 2.5 * ease(u)
        transform(c, 201 - 88 * z * ease(u * 1.64), 498, z, 0)
        scan(c, t, 1)
        c.restore()
        x = 197 + 99 * z * (1 - ease(u * 1.64))
        circ(c, x, 495, 88 + 45 * ease(u * 2.4), BLUE, 12)
        blackpointer(c, 464, 493, 1.15, 180)
        c.restore()
    elif idx == 3:
        for i in range(17):
            theta = i * tau / 17 + t * 0.24
            x = 272 + 235 * cos(theta)
            y = 481 + 214 * sin(theta)
            mol(c, x, y, (7 + i % 3) * ease(max(abs(x - 267) - 110, abs(y - 647) - 22) / 18), t + i, 6)
        with closeup(c, 6, t, 270, 446, 178):
            mol(c, 270, 446, 83 + sin(t * 4) * 3, 1.2 + 0.43 * cos(t * 2), 6)
        label(c, 267, 647, "水分子", 24, INK)
    elif idx in (4, 5):
        # Orthogonal solid ribbons serve as both the liquid and the section edge.
        clip(c, 0, 245, 540, 481)
        box(c, 0, 245, 116, 481, RED)
        box(c, 116, 245, 26, 481, INK)
        for j in range(14):
            circ(c, 15 + (j * 83) % 89, 247 + (72 * j - 46 * t) % 481, 4 + 3 * (j % 3), CREAM)
        for j in range(18):
            x = 157 + (365 + j * 99 - 42 * t) % 393
            if idx == 4 and x > 218:
                continue
            if idx == 5 and 405 < j * 27 + 253 < 563 and x > 230:
                continue
            radius = (4 + 7 * (j % 3)) * ease((x - 190) / 23) if idx == 5 else 4 + 7 * (j % 3)
            circ(c, x, 253 + j * 27 + sin(j + t) * 8, radius, BLUE)
        drip(c, 143, 253, idx, u, t, 6)
        c.restore()
        if idx == 4:
            q = temp(u)
            label(c, 259, 291, "罐壁温度", 23, INK, "msyhbd.ttc", -1)
            label(c, 256, 377, f"{q}°C", 94, BLUE if q < 18 else RED, "arialbd.ttf", -1)
            line(c, 265, 476, 481, 476, INK, 3)
            line(c, 265, 476, 265 + q * 7.2, 476, BLUE if q < 18 else RED, 15)
            line(c, 394, 450, 394, 507, INK, 3)
            label(c, 392, 548, "露点 18°C", 29, INK)
            label(c, 395, 594, "温度示例", 17, INK)
        else:
            blackpointer(c, 308 + 12 * cos(t * 4), 482, 1.02, 180)
            label(c, 445, 481, "水滴", 35, BLUE)
    elif idx == 6:
        box(c, 0, 276, 540, 265, RED, 0, 1)
        box(c, 0, 541, 540, 71, RED)
        # Clean paper lenses against a vermilion stage
        y = 475 - 41 * ease(u * 2.5) + 8 * sin(t * 2.1)
        transform(c, 270, y, 0.86 + ease(u * 2.5) * 0.14, -16 * (1 - ease(u * 0.94)))
        for side in (-1, 1):
            circ(c, side * 117, 0, 99, CREAM)
        c.restore()
        fogglass(c, 6, u, t)
        label(c, 270, 673, "冷镜片碰上暖湿空气", 26, INK)
    line(c, 32, 753, 507, 753, INK, 2.4)
    line(c, 32, 889, 507, 889, INK, 1.5)
    for i in range(27):
        line(c, 32 + i * 5, 913, 32 + i * 5, 929, INK, 2 if i % 4 else 4)
    label(c, 505, 920, "H2O", 20, INK, "arialbd.ttf", 1)


def draw(n, idx, u, t):
    surf, c = plate(CREAM)
    [blueprint, neon, swiss][n - 4](c, idx, u, t)
    refine_first.scene(c, n, idx, u, t)
    data = surf.makeImageSnapshot()
    order = "BGRX" if data.colorType() == s.kBGRA_8888_ColorType else "RGBX"
    return Image.frombytes("RGB", (1080, 1920), data.tobytes(), "raw", order)
