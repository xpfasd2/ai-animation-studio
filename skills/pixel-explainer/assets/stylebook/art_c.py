"""Paper theatre and summer seaside animation, drawn as native Skia paths."""

from math import sin, cos, pi, tau
from random import Random
from functools import lru_cache
import skia as s
import numpy as np
from PIL import Image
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
    "橘": "ZEST",
    "气 泡 水": "S O D A",
    "夏色": "SUN",
    "オレンジ": "ORANGE",
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "水分子": "Water molecule",
    "汽水": "Soda",
    "罐外空气": "Air outside",
    "罐壁": "Wall",
    "露点": "Dew point",
    "示例": "Example",
    "水蒸气": "Vapor",
    "水滴长大": "Drops grow",
    "汇合滑落": "Drops merge",
    "冷镜片遇到暖湿空气": "Cold lenses + humid air",
}


cream = "fff2c9"
white = "ffffff"
navy = "142745"
ink = "163460"
red = "cf3725"
dark = "541929"
gold = "ffcc58"


def clip(x):
    return max(0, min(x, 1))


def ease(x):
    x = clip(x)
    return x * x * (3 - 2 * x)


def col(code):
    return int(code, 16) | (0xFF000000 if len(code) == 6 else 0)


def grad(x, y, X, Y, *colors):
    return s.GradientShader.MakeLinear([(x, y), (X, Y)], [col(i) for i in colors])


@lru_cache(maxsize=256)
def solid(code, w):
    p = s.Paint(AntiAlias=True, Color=col(code))
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(s.Paint.kRound_Join)
        p.setStrokeCap(s.Paint.kRound_Cap)
    return p


def brush(c, w=0):
    if type(c) is str:
        return solid(c, w)
    return s.Paint(AntiAlias=True, Shader=c)


def tr(x, y, z=1, a=0):
    C.save()
    C.translate(x, y)
    C.rotate(a)
    C.scale(z, z)


def rect(x, y, w, h, c, r=0, b=0):
    C.drawRoundRect(s.Rect.MakeXYWH(x, y, w, h), r, r, brush(c, b))


def ell(x, y, rx, ry, c, w=0):
    C.drawOval(s.Rect(x - rx, y - ry, x + rx, y + ry), brush(c, w))


def ln(x, y, X, Y, c, w=1):
    C.drawLine(x, y, X, Y, brush(c, w))


@lru_cache(512)
def vector(v):
    d = s.Path()
    i = iter(v.split())
    for op in i:
        if op == "Z":
            d.close()
        else:
            n, func = {"M": (2, d.moveTo), "L": (2, d.lineTo), "Q": (4, d.quadTo), "C": (6, d.cubicTo)}[op]
            func(*(float(next(i)) for k in range(n)))
    return d


def path(v, c, w=0):
    C.drawPath(vector(v) if isinstance(v, str) else v, brush(c, w))


def poly(points, c, w=0):
    path(s.Path().addPoly(points, True), c, w)


def arc(x, y, r, q, a, b, c, w=1):
    C.drawArc(s.Rect(x - r, y - q, x + r, y + q), a, b, False, brush(c, w))


@lru_cache(16)
def face(name):
    return s.Typeface.MakeFromFile(font_path(name))


@lru_cache(128)
def font(name, size):
    f = s.Font(face(name), size)
    f.setSubpixel(True)
    f.setEdging(s.Font.Edging.kAntiAlias)
    return f


def txt(x, y, msg, sz, c, name="msyhbd.ttc", outline=None, w=3):
    if EN:
        msg = EN_LABELS.get(msg, msg)
        if name == "simkai.ttf":
            name = "georgiab.ttf"
            limit = 148 if msg == "ZEST" else 328
        elif msg == "SUN":
            limit = 186
        elif outline:
            limit = 310 if y == -28 else 404
        else:
            limit = 450
        width = font(name, sz).measureText(msg)
        if width > limit:
            sz = round(sz * limit / width, 1)
    f = font(name, sz)
    a = x - f.measureText(msg) / 2
    if outline:
        C.drawString(msg, a, y + sz * 0.36, f, brush(outline, w))
    C.drawString(msg, a, y + sz * 0.36, f, brush(c))


def gleam(x, y, z, c=white, a=0):
    if z < 0.1:
        return
    tr(x, y, z, a)
    path("M 0 -1.4 Q 0 0 1 0 Q 0 0 0 1.4 Q 0 0 -1 0 Q 0 0 0 -1.4 Z", c)
    C.restore()


def leaf(x, y, z, a, paper):
    tr(x, y, z, a)
    sh = "M 0 0 Q -9 -53 84 -62 Q 81 9 0 0 Z"
    if paper:
        tr(3, 7)
        path(sh, "560e1725")
        C.restore()
        path(sh, "247973")
        path("M 0 0 Q -9 -53 84 -62 L 0 0", "55afa1")
        ln(0, 0, 68, -51, "cae68f", 1.4)
    else:
        path(sh, "298c77")
        path(sh, ink, 2.8)
        path("M 6 -8 Q 10 -43 76 -58 Q 52 -54 6 -8", "85d85d")
        path("M 0 0 Q 16 -20 72 -53", ink, 2.3)
    C.restore()


def orange(x, y, z, a, p):
    tr(x, y, z, a)
    if p:
        ell(4, 7, 81, 81, "551f1020")
    ell(0, 0, 80, 80, "fd8b2d" if p else "ff7b21")
    if not p:
        ell(0, 0, 80, 80, ink, 2.6)
    ell(0, 0, 72, 72, "fff9d4")
    for j in range(9):
        C.rotate(40)
        path(
            "M 6 -4 L 58 -22 Q 64 -24 65 -17 Q 69 0 65 17 Q 64 24 58 22 L 6 4 Q 1 0 6 -4",
            "ff9b23" if j % 2 else "ffbc31",
        )
        if p:
            poly([(8, 0), (63, 0), (63, 19)], "22b53218")
        else:
            ln(29, -5, 48, -11, cream, 2)
            arc(0, 0, 61, 61, -8, 16, "ffdc83", 3)
            ell(22, 3, 3, 1.2, cream)
    C.restore()


def arch(i):
    x = [-15, 8, 20, 36, 49][i]
    r = 270 - x
    shape = s.Path().addRect(s.Rect(-10, -10, 550, 970))
    shape.addRoundRect(s.Rect(x, 26 + i * 17, 540 - x, 960), r, r)
    shape.setFillType(s.PathFillType.kEvenOdd)
    tr(5, 12)
    path(shape, "42a2331c")
    C.restore()
    path(shape, ["942132", "af2430", "cd3431", "e84b31", "ff8c46"][4 - i])
    path(shape, "ffc378", 1.8)


@lru_cache(1)
def papergrain():
    a = np.random.default_rng(182).integers(0, 256, (1920, 1080), dtype="uint8")
    b = np.empty((1920, 1080, 4), "uint8")
    b[:, :, :3] = a[:, :, None]
    b[:, :, 3] = 18
    return s.Image.fromarray(b)


def fan(x, y, z, a):
    tr(x, y, z, a)
    for i in range(20):
        C.rotate(-9)
        poly([(0, 0), (135, 0), (133, 21)], ["e65622", "ffbb53"][i % 2])
    arc(0, 0, 110, 110, 180, 180, cream, 2)
    arc(0, 0, 120, 120, 180, 180, cream, 1)
    C.restore()


def paper_back(t, macro):
    rect(0, 0, 540, 960, grad(0, 0, 0, 750, "ffd795", "fff2c5", "ffca76"))
    for i in range(6):
        y = 380 + 68 * i
        for j in [-1, 1]:
            x = 270 + j * (226 + 12 * sin(t * 0.89 + i))
            ell(x, y + 7, 90, 90, "36c65036")
            ell(x, y, 90, 90, "ffc05c" if i % 2 else "ffa952")
            for r in range(50, 90, 12):
                arc(x, y, r, r, 180, 180, cream, 1.3)
    if not macro:
        ell(270, 469, 212, 212, "71ffebae")
        ell(270, 469, 204, 204, "fff4cf")
        ell(270, 469, 193, 193, "e65538", 1.2)
        ell(270, 469, 185, 185, "e65538", 0.6)
    for i in range(4, -1, -1):
        arch(i)
    for j in [-1, 1]:
        x = 270 + 252 * j
        ln(x, 80, x, 750, "ffb84a", 1.5)
        for i in range(18):
            y = 90 + 35 * i
            poly([(x - 4, y), (x, y + 9), (x + 4, y), (x, y - 9)], "ffd07c")
        for i in range(3):
            y = 520 + 65 * i
            leaf(x, y, 0.9 + i * 0.28, (-25 if j < 0 else 188) + i * j * 8 + 3 * sin(t * 1.3 + i), True)
    rect(0, 695, 540, 265, "ba2f27")
    for j in range(3):
        x = -34 + j * 18
        rect(x, 694 + j * 12, 540 - 2 * x, 210, "e75530" if j % 2 else "f58a39", 56)
        ell(270, 703 + j * 11, 296 - j * 18, 38, ["c64230", "ffb451", "ffda86"][j])
        if j == 2:
            ell(270, 710, 210, 22, "ffeaaa")
    for i in range(3):
        y = 765 + i * 69
        for j in range(-1, 9):
            x = j * 85 - 41 * (i % 2) + 5 * sin(0.9 * t + 2 * i)
            ell(x, y + 6, 65, 65, "48180718")
            ell(x, y, 65, 65, ["a52a2a", "c3372c", "9d2428"][i])
            for r in range(33, 64, 8):
                arc(x, y, r, r, 180, 180, "ffad58", 1.2)
    for j in [-1, 1]:
        fan(270 + j * 266, 810, 1.04, 0 if j < 0 else 180)
    for i in range(12):
        x = 270 + (-1) ** i * (141 + 54 * cos(i * 2.8))
        y = 197 + (i * 47) % 345 + 10 * sin(t * 2 + i)
        gleam(x, y, 4 + 3 * cos(i + 2 * t), "cc4832", 15)


def bead(x, y, z, p):
    if z < 0.1:
        return
    tr(x, y, z)
    if p:
        v = "M 0 -21 C -4 -12 -16 -3 -16 6 C -16 25 16 25 16 6 C 16 -3 6 -10 0 -21"
        tr(2, 4)
        path(v, "660a1929")
        C.restore()
        path(v, "9af0ed")
        path("M 0 -21 L 0 20 Q 16 19 16 6 Q 16 0 0 -21", "3caed3")
        ell(-6, 3, 3, 5, white)
    else:
        ell(0, 2, 13, 17, "66204681")
        ell(0, 0, 13, 16, grad(0, -16, 0, 16, "8e4893cb", "454de6fc", "bbf7ffff"))
        ell(0, 0, 13, 16, "24568c", 1.4)
        arc(0, 0, 11, 13, 33, 96, "cfffff", 2.3)
        ell(-5, -8, 3.6, 4.6, white)
        ell(1, -11, 1.8, 1.5, white)
    C.restore()


def can(t, x, y, z, a, wet, p):
    # y is the centre of the can
    tr(x, y, z, a)
    contour = "M -106 -206 L -120 -185 Q -129 -173 -129 -157 L -129 158 Q -129 176 -109 194 C -97 213 97 213 109 194 Q 129 176 129 158 L 129 -157 Q 129 -173 120 -185 L 106 -206 Z"
    if p:
        tr(7, 13)
        path(contour, "57160c21")
        C.restore()
        path(contour, "127272")
    else:
        path(contour, grad(-129, 0, 129, 0, "1340ad", "3264d9", "1c9ae7", "1568cb", "062e7a", "318bcb"))
    C.save()
    C.clipPath(vector(contour), doAntiAlias=True)
    if p:
        rect(-106, -200, 197, 408, "229c86")
        rect(-78, -186, 130, 396, "2ab29c")
        poly([(-129, -171), (129, -171), (129, -214), (-129, -214)], "145b66")
        for i in range(4):
            for j in range(-3, 3):
                for r in range(10, 32, 5):
                    arc(j * 48 + (i % 2) * 24, 98 + i * 21, r, r, 180, 180, "a6dfb6", 0.93)
        ln(-100, -176, -100, 164, "62d3a9", 1.6)
        ln(89, -171, 89, 165, "165e5d", 2.2)
        ell(4, -17, 103, 103, "91366456")
        ell(0, -25, 103, 103, "fff6df")
        ell(0, -25, 92, 92, "de4130")
        txt(0, -30, "橘", 134, cream, "simkai.ttf", cream, 3)
        rect(-74, 56, 148, 39, cream, 6)
        txt(0, 75, "气 泡 水", 24, dark)
        for h in [-154, 166]:
            ln(-129, h, 129, h, gold, 3)
            ln(-129, h + 6, 129, h + 6, gold, 1)
    else:
        poly([(-140, 0), (140, -125), (140, 96), (-140, 165)], "fff9d7")
        for i in range(3):
            ln(-140, 145 + i * 9, 140, 25 + i * 9, ["fcb327", "ff8941", "ff5827"][i], 5)
        for i in range(17):
            ell(sin(86 * i) * 96, cos(i * 3.2) * 158, 6 + i % 5, 6 + i % 5, "8eeaff", 1.5)
        ell(12, -24, 66, 66, "ff753c")
        tr(-8, -1, 1, -13)
        txt(0, -25, "夏色", 79, white, "msyhbd.ttc", "124280", 6)
        txt(0, 34, "オレンジ", 24, "1a3679")
        C.restore()
        txt(0, 143, "S P A R K L I N G", 15, cream, "arialbd.ttf")
        for x0, k, c in [
            (-117, 6, "95ffffff"),
            (-105, 13, "7fffffff"),
            (-85, 33, "40ffffff"),
            (73, 32, "33092e5e"),
            (119, 4, "98c6f7ff"),
        ]:
            rect(x0, -184, k, 371, c)
        path("M -125 -167 C -75 -149 75 -149 125 -167", white, 2)
        path("M -129 162 C -62 184 62 184 129 162", "0f2e64", 2)
        ln(-115, -173, -107, -197, white, 3.8)
    C.restore()
    path(contour, "0c6259" if p else navy, 2)
    for Y, h, w in [(-203, 22, 112), (195, 15, 112)]:
        if Y > 0:
            path(
                "M -114 190 Q -102 199 0 202 Q 102 199 114 190 L 109 202 Q 104 215 0 215 Q -104 215 -109 202 Z",
                "8fafb9" if p else "b3cde2",
            )
            path(
                "M -114 190 Q -92 201 0 201 Q 92 201 114 190 L 109 202 Q 104 215 0 215 Q -104 215 -109 202 Z",
                ink,
                2,
            )
            ln(-77, 207, -22, 210, white, 3)
        else:
            ell(0, Y + 6, w, h, "577680")
            ell(0, Y + 6, w, h, navy, 2)
            ell(0, Y, w, h, "fff4cb" if p else "ddeaf3")
            ell(0, Y, w, h, ink, 2)
            ell(0, Y, 98, 16, "a8b5ad" if p else "85abcd")
            ell(0, Y, 98, 16, ink, 1.4)
            ell(-22, Y + 4, 29, 7, "98abac", 2)
            ell(-22, Y + 4, 29, 7, ink, 1)
            ell(15, Y - 1, 29, 7, "fff5d3" if p else white)
            ell(15, Y - 1, 29, 7, ink, 1.6)
            ell(28, Y - 1, 10, 3, ink)
            ell(1, Y, 3, 2, ink)
            arc(0, Y, 107, 21, 58, 84, white, 3)
    if p:
        # Two folded citrus leaves, with their cast shadows pinned at the hinge.
        for side in (-1, 1):
            tr(-4, -120, 1, side * (17 + 4 * sin(t * tau / 3 + side)))
            C.scale(side, 1)
            leaf = "M 0 0 Q 19 -31 66 -11 Q 41 15 0 0 Z"
            tr(1, 4 + 1.4 * cos(t * tau / 3))
            path(leaf, "67231122")
            C.restore()
            path(leaf, "cee782")
            path("M 0 0 L 66 -11 Q 41 15 0 0 Z", "61a85c")
            ln(0, 0, 59, -10, cream, 1.6)
            for j in range(3):
                xx = 13 + j * 10
                ln(xx, -xx / 6, xx + 8, -xx / 6 - 8, "fff6ba", 1)
            C.restore()
        for side in (-1, 1):
            for j in range(4):
                h = 104 + 11 * j
                arc(
                    68 * side,
                    h,
                    23 + j * 3,
                    13 + j * 2,
                    195 + 11 * sin(t * tau / 3 + j),
                    133,
                    "ded177",
                    1.6,
                )
    else:
        # Bright cloud banks are reflected only above the diagonal label.
        tr(-28 + 27 * cos(t * tau / 3), -103, 1, -4)
        path(
            "M -69 0 Q -63 -12 -38 -11 Q -27 -38 -8 -27 Q 6 -24 6 -10 Q 25 -24 38 -9 Q 60 -7 64 0 Z",
            "92d9faff",
        )
        path("M -56 0 Q -35 -8 -27 -5 Q 1 -16 1 -4 Q 18 -7 34 0 Z", "93ffffff")
        ln(-51, 5, 36, 5, "a4ffecc3", 2)
        C.restore()
        x1 = 92 * sin(t * tau / 3)
        gleam(x1, 85 - 0.428 * x1, 13 * abs(cos(t * tau / 3)), white, 16)
    refine_first.finish(C, 7 if p else 8, t, wet)
    if wet > 0:
        rng = Random(408)
        for i in range(32):
            dx = rng.uniform(-114, 114)
            dy = rng.uniform(-162, 169)
            r = rng.uniform(0.22, 0.67)
            if abs(dx) < 90 and -105 < dy < 74:
                continue
            if 73 < dx < 109 and dy > 0:
                continue
            bead(dx, dy + 2 * sin(t + i), r * ease(1.7 * wet - i / 42), p)
        phase = ((t + 0.27) % 3) / 3
        pos = -66 + 226 * ease((phase - 0.25) * 1.5)
        bead(93, pos, 1.12 * wet * clip((1 - phase) * 13), p)
        for h in (10, 91):
            if h > pos + 14:
                bead(97, h, 0.51 * wet, p)
        for i, (dx, dy) in enumerate([(-89, 74), (-71, -121), (23, 109), (70, -142)]):
            bead(dx, dy, (0.74 + 0.12 * sin(t * 3 + i)) * wet, p)
            gleam(dx - 3, dy - 5, 13 * max(0, sin(t * 4 + i)) ** 5 * wet, white, 14)
    C.restore()


def shore(t):
    rect(0, 0, 540, 960, grad(0, 0, 0, 490, "3054a8", "317fd7", "45bbef", "93edfb", "ffeacc"))
    rng = Random(543)
    for i in range(54):
        x = rng.uniform(-195, 540) + (sin(t * 0.21 + i) * 11)
        y = 260 + 171 * sin(3 * i)
        ln(x, y, x + rng.uniform(1, 165), y - 2, "37d7feff", rng.uniform(0.5, 3))
    # high cauliflower clouds with sharp blue shadow planes
    for x, y, z in [
        (-40, 320, 0.95),
        (510, 308, 1.2),
        (430, 400, 0.58),
        (87, 410, 0.65),
        (244, 416, 0.38),
    ]:
        tr(x + 18 * cos(0.21 * t + x), y, z)
        for j in range(25):
            a, b, r = rng.uniform(-121, 127), rng.uniform(-62, 91), rng.uniform(27, 73)
            ell(a, b, r, r * 0.94, "fffbea")
            ell(a - 10, b + 13, r, r * 0.82, "c8edff")
            ell(a - 14, b + 19, r * 0.94, r * 0.8, "a7dbff")
        for k in range(11):
            a, b = rng.uniform(-161, 130), rng.uniform(-36, 112)
            ell(a, b, rng.uniform(11, 34), rng.uniform(11, 34), "d7f4ff")
        C.restore()
    rect(0, 439, 540, 263, grad(0, 440, 0, 693, "418edb", "49dfea", "259ecd", "0c528e"))
    ln(0, 439, 540, 439, "e4fdff", 2)
    path("M -8 377 L 82 408 L 135 398 L 224 449 L 173 473 L -10 480", "588bcc")
    path("M 550 385 L 482 411 L 438 408 L 374 429 L 329 455 L 552 462", "6698cc")
    path("M 0 381 L 86 444 L 96 436 L 175 475 L 140 486 L 0 491", "356da6")
    path("M 0 394 L 36 419 L 46 415 L 95 462 L 127 461 L 145 478 L 0 485", "277a84")
    for j in range(48):
        x = rng.uniform(-19, 160)
        y = 464 + x * 0.12
        h = rng.uniform(5, 34)
        w = rng.uniform(8, 27)
        rect(x, y - h, w, h, "accbd8")
        rect(x, y - h, w * 0.62, h, cream)
        rect(x - 1, y - h - 3, w + 2, 4, "7c6294" if j % 2 else "4a74a1")
        for q in range(int(h / 8)):
            rect(x + 2, y - h + 3 + q * 8, w * 0.39, 3, "49769b")
    for i in range(145):
        a = rng.random() * tau
        x = rng.uniform(-24, 540) + 9 * sin(t * 1.4 + a)
        y = rng.uniform(456, 656)
        w = rng.uniform(4, 44)
        ln(x, y, x + w, y, "8fb8fffe" if i % 2 else "451e6ab3", rng.uniform(0.4, 2.8))
        if i % 5 == 0:
            gleam(x, y, 8 * max(0, sin(4 * t + i)) ** 5, white, 30)
    for j in range(3):
        tr(408 + 45 * j + 36 * sin(t * 0.34), 206 + 12 * j + 9 * cos(t + j), 0.88 - j * 0.15, -8)
        h = 12 * sin(7 * t + j)
        path(s.Path().moveTo(-20, h).quadTo(-2, -3, 0, 5).quadTo(4, -3, 19, h - 4), white, 2.9)
        C.restore()
    # Coastal rail crossing, overhead wires and fence
    for x, y in [(23, 211), (138, 339), (192, 399)]:
        w = (530 - y) * 0.067
        rect(x - w / 2, y, w, 668 - y, "244278")
        rect(x + w / 3, y, w / 4, 661 - y, "feeab3")
        for v in (1.15, 2.4, 4.0):
            rect(x - 2.4 * w, y + v * w, w * 4.8, 4, ink)
        for j in [-2, -1, 1, 2]:
            rect(x + j * w, y + w * 0.6, 4, 11, ink)
    for i in range(3):
        tr(0, i * 15)
        path("M -35 93 Q 4 202 23 221 Q 97 327 138 351 Q 190 419 271 437", "202f5d", 1.6)
        path("M 23 227 Q 290 337 608 45", "213564", 1.45)
        C.restore()
    for j in range(12):
        rect(-3 + j * 50, 569, 6, 113, "1a4b72")
    for yy in (554, 621):
        rect(0, yy, 540, 14, "143263")
        rect(0, yy + 1, 540, 4, "89bff0")
    rect(0, 651, 540, 309, grad(0, 651, 0, 920, "f7d497", "e6ad7b", "cf8d75"))
    for i in range(30):
        y = rng.uniform(653, 950)
        x = rng.uniform(-80, 511)
        ln(x, y, x + 123, y + 1, "70ffe4b6", rng.uniform(0.6, 4))
    for y in (692, 747, 852):
        ln(0, y, 540, y + 3, "93536a", 4)
        ln(0, y + 4, 540, y + 6, "ffe7b1", 3)
    for i in range(14):
        x = rng.randrange(-65, 125)
        y = rng.randrange(789, 1005)
        ell(x + 13 * sin(t + i), y, 108, 24, "3342385c")
    for i in range(15):
        x = rng.randrange(468, 648)
        y = rng.randrange(818, 973)
        ell(x + 8 * sin(t + i), y, 84, 34, "2142385c")
    for i in range(8):
        leaf(
            551 + 24 * sin(i * 2),
            39 + i * 19,
            0.65 + 0.55 * cos(i * 4) ** 2,
            151 + i * 8 + 6 * sin(t * 2 + i),
            False,
        )
    for i in range(6):
        leaf(-21, 7 + 21 * i, 0.88, 58 + i * 9 + 5 * sin(t * 2 + i), False)
    for i in range(10):
        a = t * (0.18 + 0.03 * i) + i
        x = (561 + a * 104) % 652 - 76
        y = (a * 235) % 882
        tr(x, y, 0.23 + 0.1 * sin(t * 4 + i), 360 * sin(0.7 * t + 0.3 * i))
        ell(0, 0, 29, 10, "d6fff6f3")
        C.restore()
    ell(408, 260, 83, 83, "15fbfaff")
    ell(387, 284, 23, 23, "37fbffff")
    ell(371, 308, 9, 9, "79ffeffe")


def title(idx, p):
    if p:
        lines = (
            [
                "Why do cans sweat?",
                "Which gets wet?",
                "Look closer",
                "Water in the air",
                "Below the dew point",
                "Drops form",
                "Foggy lenses",
                "Water from the air",
            ]
            if EN
            else [
                "冰汽水也会冒汗？",
                "哪一罐湿了？",
                "放大看罐壁",
                "空气里有水",
                "罐壁低于露点",
                "水汽凝结成珠",
                "眼镜也会起雾",
                "水珠来自空气",
            ]
        )
        x = 270
        for j in [-1, 1]:
            x0 = x + 178 * j
            ln(x0, 1, x0, 134, cream, 2)
            ell(x0, 115, 8, 8, gold)
        tr(x, 135)
        for j in [-1, 1]:
            C.save()
            C.scale(j, 1)
            path("M 131 -24 L 230 -27 L 211 9 L 233 42 L 140 40 Z", "b82b29")
            poly([(182, 4), (152, 40), (130, 13)], dark)
            C.restore()
        rect(-185, -40, 370, 85, "5aac2f33", 14)
        rect(-185, -48, 370, 84, "ca3327", 14)
        rect(-180, -43, 360, 74, "ffd478", 12, 2)
        txt(0, -6, lines[idx], 40 if idx else 36, cream, "simkai.ttf", cream, 1.4)
        C.restore()
        for x0 in (170, 370):
            gleam(x0, 211, 9, "c94427")
    else:
        a = (
            [
                "Why do",
                "Which can",
                "Take a",
                "Water in",
                "The key is",
                "Water vapor",
                "Glasses",
                "Water from",
            ]
            if EN
            else ["冰汽水", "哪一罐", "放大看", "空气里", "关键是", "水蒸气", "眼镜", "水珠来自"]
        )
        b = (
            [
                "cans sweat?",
                "gets wet?",
                "closer look",
                "the air",
                "the dew point",
                "condenses",
                "fog up too",
                "the air",
            ]
            if EN
            else ["也会冒汗？", "会湿？", "罐壁", "藏着水", "露点", "凝结了", "也起雾了", "空气"]
        )
        tr(272, 141, 1, -5)
        txt(-50, -28, a[idx], 53, white, "msyhbd.ttc", "163e79", 5)
        txt(25, 36, b[idx], 62, "ffe670", "msyhbd.ttc", "143968", 7)
        path("M -166 87 Q -7 68 187 74 Q 9 76 -166 87", white)
        gleam(118, -34, 18, "ffde60")
        gleam(152, -52, 8, white)
        C.restore()


def tag(x, y, text, p, sz=22):
    if EN:
        text = EN_LABELS.get(text, text)
    if p:
        w = font("msyhbd.ttc", sz).measureText(text) + 32
        rect(x - w / 2 + 3, y - 17, w, 42, "64561c23", 10)
        rect(x - w / 2, y - 21, w, 42, cream, 10)
        rect(x - w / 2, y - 21, w, 42, "b02d24", 10, 1.7)
        txt(x, y - 1, text, sz, dark)
    else:
        txt(x, y, text, sz, white, "msyhbd.ttc", navy, 5)


def cans(idx, u, t, p):
    if idx in (0, 7):
        if p:
            leaf(114, 680, 1.57, -85, p)
            leaf(422, 670, 1.64, -27, p)
            orange(418, 660, 1.06, -42, p)
        else:
            poly([(0, 697), (134, 666), (370, 683), (359, 727), (0, 815)], "7537366a")
            leaf(119, 665, 1.08, -112, p)
        ell(271, 708, 193, 23, "55432b43")
        phase = ease(u) if idx == 0 else 1 - ease(u)
        can(t, 270, 469, 1.1 + phase * 0.045, 0 if p else -4 + 1.3 * sin(t * tau / 3), 1, p)
        if p:
            orange(112, 663, 0.85, t * 2, p)
            leaf(405, 722, 0.78, 12 + 4 * sin(3 * t), p)
        else:
            orange(410, 702, 0.83, -10, p)
            leaf(438, 669, 0.94, -5 + 7 * sin(t * 2), p)
            gleam(126, 392, 23 * max(0, cos(t * 3)), white, 28)
        for i, (x, y) in enumerate([(97, 344), (426, 298), (459, 538), (98, 534)]):
            gleam(x, y, 13 + 8 * sin(t * 2 + i), white, 12)
    else:
        zoom = ease(u * 0.95) if idx == 2 else 0
        for j in range(2):
            x = (146 if p else 140) + j * (248 if p else 260)
            x += (-640 if j == 0 else -222) * zoom
            z = (0.8 if p else 0.86) + 1.94 * zoom
            y = 520 + 74 * zoom
            if idx == 1:
                y -= 68 * (1 - ease((u - j * 0.056) * 8))
            ell(x, y + 215 * z, 145 * z, 18 * z, "58322a43")
            can(
                t,
                x,
                y,
                z,
                (0 if p else (-5 if not j else 4) * (1 - zoom)),
                (1 if idx == 2 else ease((u - 0.16) * 1.37)) * j,
                p,
            )
            if idx == 1:
                tag(x, 281, ["常温", "冰镇"][j], p, 27)
        if idx == 2:
            x = 388 - 60 * zoom
            for i in range(4):
                arc(x, 460, 75 + u * 41, 75 + u * 41, i * 90 + t * 63, 64, white, 4)
            for i in (-1, 1):
                ln(x + 10 * i, 460, x + 38 * i, 460, white, 3)
                ln(x, 460 + 10 * i, x, 460 + 38 * i, white, 3)


def mol(x, y, z, a, p):
    tr(x, y, z, a)
    if p:
        ell(3, 6, 29, 29, "531e2a42")
        ell(0, 0, 29, 29, "28a394")
        path("M 0 -29 L 0 29 Q 56 0 0 -29", "81d7c4")
    else:
        ell(0, 0, 29, 29, "2587de")
        ell(0, 0, 29, 29, "96dfff", 2)
        arc(0, 0, 22, 22, 21, 162, "1458b8", 7)
        ell(-8, -16, 8, 5, white)
    for sign in (-1, 1):
        x1 = sign * 28
        ell(x1, 21, 17, 17, "ffecba" if p else white)
        ell(x1, 21, 17, 17, "9c5034" if p else "71b3de", 1.4)
        if not p:
            arc(x1, 21, 12, 12, 5, 116, "a9d2ee", 5)
    C.restore()


def panel(p):
    if p:
        rect(41, 236, 458, 466, "5d902225", 62)
        rect(37, 227, 462, 466, cream, 62)
        rect(46, 236, 444, 447, "df532e", 54, 3)
        r = s.Path().addRoundRect(s.Rect(52, 243, 484, 676), 50, 50)
        C.save()
        C.clipPath(r, doAntiAlias=True)
        rect(52, 243, 432, 433, "ffd588")
    else:
        C.save()
    for k in range(18):
        x = 200 + k * 19
        ln(x, 272, x + 250, 666, "2dfff9ce" if p else "185feaff", 1.4)


def micro(idx, u, t, p):
    panel(p)
    z = 1 if p else 1.18
    x0 = 173 if p else 132
    tr(x0, 444, z, 0 if p else 8)
    rect(-300, -560, 300, 1130, "fa803e" if p else grad(-128, 0, 0, 0, "f76f31", "ffc344"))
    for k in range(42):
        x = -37 - 116 * (0.5 + 0.5 * sin(k * 70))
        y = ((k * 41 - t * (11 + k % 23)) % 770) - 370
        r = 3 + k % 11
        ell(x, y, r, r, "ffedb3", 1.6)
        if r > 7:
            ell(x - r * 0.37, y - r * 0.49, 2, 2, white)
    rect(-36, -550, 36, 1100, "89312a" if p else ink)
    rect(-31, -550, 23, 1100, "e0b364" if p else "aecfe2")
    rect(-28, -550, 7, 1100, cream if p else white)
    rect(-11, -550, 8, 1100, "5d8669" if p else "3577b3")
    for k in range(70):
        ln(-17, k * 18 - 550, -10, k * 18 - 559, "79fffbdb", 1.2)
    temp = 26 - 20 * ease((u - 0.11) * 1.48) if idx == 4 else (26 if idx == 3 else 6)
    cond = ease((18 - temp) / 10)
    if cond:
        rect(-5, -550, 5, 1100, "91eeef")
    for k in range(14):
        a = k * 7.4 + t
        x = 28 + abs((k * 137 - t * (13 + k * 1.9)) % 516 - 258)
        y = -181 + k * 31 + 21 * cos(t + 7 * k)
        if idx == 3 and 48 < x < 234 and -86 < y < 121:
            continue
        if idx == 4 and x > 86:
            continue
        if idx == 5 and x < 98:
            continue
        mol(x, y, 0.21 + 0.13 * sin(a) ** 2, a, p)
    if idx == 3:
        with closeup(C, 7 if p else 8, t, 144, -6, 98):
            mol(144, -6, 1.61 + 0.18 * sin(t * 3.0), -16 + 24 * sin(t * 1.6), p)
        for k in range(4):
            arc(144, -6, 85, 85, k * 90 + t * 30, 58, "bb4927" if p else white, 1.6)
    g = u if idx == 5 else 0
    if cond:
        for k in range(8):
            y = -135 + k * 34
            if -90 < y < 105:
                continue
            r = cond * (10 + 6 * sin(k * 4) + g * 10)
            bead(r * 0.82, y, r / (20 if p else 16), p)
        for k in range(3):
            a = (k * 0.33 + t * 0.79) % 1
            mol(
                125 - a * (53 if idx == 5 else 89),
                (-61, 35, 114)[k] - 7 * sin(a * pi),
                0.38 - 0.22 * a,
                t * 71,
                p,
            )
        if g > 0.695:
            y = -5 + 201 * ease((g - 0.695) / 0.295)
            ln(3, -14, 3, y, "a2effc", 4)

        def cap(pos, r):
            bead(0.82 * r, pos, r / (20 if p else 16), p)

        refine_first.fuse(C, cap, cond, g, 0.64, -5, 52, 12, 34, 201)
    C.restore()
    C.restore()
    if p:
        tag(101, 298, "汽水", p, 20)
        tag(344, 298, "罐外空气", p, 21)
    else:
        tag(74, 278, "汽水", p, 23)
        tag(363, 275, "罐外空气", p, 26)
    if idx == 3:
        tag(323 if p else 297, 585, "水分子", p, 24)
        x = x0 - 17 - (31 if not p else 0)
        ln(x, 511, x, 597, white, 2)
        ln(x, 597, x + 21, 625, white, 2)
        ell(x, 511, 5, 5, "ee4122" if p else white)
        tag(x + 59, 635, "罐壁", p, 19)
    elif idx == 4:
        x = 291 if p else 273
        y = 334
        rect(x - 20, y, 199, 286, "ffeebf" if p else "bf124483", 24)
        rect(x - 20, y, 199, 286, "bc4733" if p else white, 24, 2)
        rect(x + 4, 369, 26, 205, white, 13)
        cold = temp < 18
        c = "269fd0" if cold else "fb6639"
        bar = 558 - temp * 6.95
        rect(x + 9, bar, 16, 582 - bar, c, 8)
        ell(x + 17, 571, 24, 24, white)
        ell(x + 17, 571, 18, 18, c)
        for j in range(20):
            ln(x + 4, 379 + j * 9, x + 9, 379 + j * 9, ink, 1)
        tx = dark if p else white
        txt(x + 106, 374, "罐壁", 20, tx)
        txt(
            x + 106,
            407,
            str(round(temp)) + "°C",
            32,
            ("167ca3" if p else "85eeff") if cold else ("d54324" if p else "ffc25d"),
        )
        for j in range(15):
            ln(x - 10 + j * 12, 433, x - 4 + j * 12, 433, tx, 1.6)
        txt(x + 106, 469, "露点", 20, tx)
        txt(x + 106, 506, "18°C", 31, tx)
        txt(x + 106, 563, "示例", 18, tx)
    else:
        tag(381, 392, "水蒸气", p, 21)
        for i in range(3):
            x = 279 + i * 17 + 6 * cos(t * 5)
            path(
                s.Path().moveTo(x + 11, 444).lineTo(x, 457).lineTo(x + 11, 470),
                "b23a2b" if p else white,
                3.5,
            )
        tag(360, 569, "水滴长大" if g < 0.64 else "汇合滑落", p, 24)


def lenses(t, u, p):
    if p:
        tr(270, 471 + 11 * sin(t * 2), 1, -6 + 4 * sin(t))
        for i in (-1, 1):
            C.save()
            C.scale(i, 1)
            path("M 193 -14 L 156 -112 Q 148 -125 119 -115 L 81 -93", "512434", 17)
            path("M 193 -14 L 156 -112 Q 148 -125 119 -115 L 81 -93", "ed6b33", 7)
            C.restore()
        path("M -32 -17 Q 0 -41 32 -17", "582434", 21)
        for i in (-1, 1):
            x = i * 102
            ell(x + 6, 9, 98, 98, "6d77242a")
            ell(x, 0, 98, 98, "6b2532")
            ell(x, 0, 91, 91, "f47b35")
            ell(x, 0, 85, 85, "aee2cf")
            ell(x, 0, 85, 85, dark, 3)
            ell(x + 96 * i, -26, 7, 7, cream)
        lens_z = 1
    else:
        tr(270, 523 + 6 * sin(t * 2), 1.12, 2 * sin(t))
        # Wind-blown bob, shirt, neck and the cheek contour
        hair = "192855"
        skin = "ffe2c7"
        path(
            "M -210 128 Q -207 14 -201 -63 C -220 -353 202 -356 208 -56 Q 194 124 244 177 L 89 126 L 71 156 L -89 164 L -166 142 L -224 163 Z",
            hair,
        )
        path("M -68 139 L -75 201 L -193 256 L -240 427 L 245 427 L 201 252 L 70 192 L 63 122 Z", skin)
        path("M -64 119 L -67 192 Q -14 229 64 146 L 53 96 Z", "ee9f8d")
        path(
            "M -229 286 Q -216 246 -175 231 L -78 193 Q 0 310 76 193 L 183 230 Q 239 260 260 417 L -265 417 Z",
            white,
        )
        path("M -179 233 L -87 188 L 0 280 L 87 188 L 167 229 L 33 304 L -35 304 Z", "294e97")
        for i in (-1, 1):
            ell(166 * i, -7, 31, 45, skin)
            ell(176 * i, -3, 18, 26, "f7a18a")
        v = "M -175 -59 C -159 36 -145 95 -110 121 Q -19 179 0 178 Q 24 179 115 119 Q 162 79 173 -59 Q 163 -243 10 -236 Q -140 -221 -175 -59"
        path(v, skin)
        path(v, hair, 3)
        for i in (-1, 1):
            C.save()
            C.scale(i, 1)
            ell(108, 57, 33, 9, "ffb9ab")
            for j in range(5):
                ln(94 + j * 9, 50, 90 + j * 9, 59, "ee8b88", 1)
            path("M 47 -57 Q 87 -73 122 -61", hair, 3)
            blink = max(0, cos(t * 3.11)) ** 109
            C.save()
            C.scale(1, 1 - 0.95 * blink)
            ell(84, 4, 38, 27, white)
            ell(80, 3, 21, 28, hair)
            ell(80, 7, 17, 22, "4370ae")
            ell(81, -5, 13, 21, navy)
            ell(87, -7, 8, 8, white)
            ell(72, 15, 3, 3, white)
            path("M 43 6 Q 72 -46 122 -17 L 134 -21 L 119 -4 Q 79 -36 43 6 Z", hair)
            C.restore()
            C.restore()
        path("M -8 47 L -2 55 L 5 53", "d97966", 2)
        path("M -21 92 Q 0 104 24 92", "93494b", 2.5)
        path(
            "M -196 50 Q -236 -123 -146 -207 Q -20 -318 126 -228 Q 236 -161 186 97 Q 140 9 139 -76 Q 125 -37 103 -34 Q 111 -84 83 -113 Q 69 -68 28 -61 Q 49 -84 44 -146 Q 32 -76 -45 -54 Q -29 -78 -34 -139 Q -64 -53 -107 -37 L -104 -97 Q -163 -63 -154 107 Q -186 65 -196 50 Z",
            hair,
        )
        path(
            "M -184 -59 Q -157 -252 31 -238 Q -19 -206 -51 -150 L -59 -185 L -93 -137 L -97 -167 Q -126 -131 -138 -94 L -142 -131 Z",
            "304581",
        )
        path("M 79 -235 Q 187 -151 169 -79 L 128 -161 L 132 -132 Q 105 -193 79 -235", "304581")
        for j in [-1, 1]:
            ln(132 * j, -115, 160 * j, -75, "ffd579", 6)
            ln(140 * j, -125, 166 * j, -84, "ffd579", 3)
        C.scale(0.775, 0.775)
        for i in (-1, 1):
            ell(i * 101, 0, 88, 84, "266fe1ff")
            ell(i * 101, 0, 88, 84, "793135", 8)
            arc(i * 101, 0, 88, 84, 220, 43, "ffdc99", 2)
            ln(i * 189, -19, i * 217, -27, "793135", 7)
        path("M -16 -16 Q 0 -26 16 -16", "793135", 7)
    fog = ease((u - 0.13) * 1.55)
    for i in (-1, 1):
        x = i * 101
        ell(x, 0, 84, 82, f"{round(fog * 228):02x}cef5fc")
        if fog:
            rng = Random(45 + i)
            for k in range(132):
                a = rng.random() * tau
                r = 76 * rng.random() ** 0.5
                rr = rng.uniform(0.7, 4) * fog
                xx = x + r * cos(a)
                yy = r * sin(a)
                ell(xx, yy, rr, rr, "8473cad9")
                ell(xx - rr * 0.18, yy - rr * 0.27, rr * 0.69, rr * 0.66, white)
        ln(x - 49, 18, x + 3, -54, "8affffff", 11)
        ln(x - 34, 24, x + 14, -43, "8affffff", 5)
    C.restore()
    if p:
        tag(270, 654, "冷镜片遇到暖湿空气", p, 23)


def blue_bg(t):
    rect(0, 0, 540, 960, grad(0, 0, 540, 960, "133587", "158bce", "14acc9", "1453a8"))
    for k in range(60):
        x = 296 + 221 * sin(52 * k + 0.2 * t)
        y = (k * 837 - 27 * t) % 1125 - 71
        ell(x, y, 10 + k % 22, 10 + k % 22, "0cd4feff")
        if k % 3 == 0:
            gleam(x, y, 8 * max(0, cos(t * 2 + k)), white, 17)
    for k in range(9):
        poly(
            [(289 + 75 * k, 0), (344 + 75 * k, 0), (107 * k - 520, 960), (-534 + k * 107, 960)],
            "0affffff",
        )


SIZE = (648, 1152)


@lru_cache(6)
def plate(p, m):
    global C
    page = s.Surface(*SIZE)
    C = page.getCanvas()
    C.scale(SIZE[0] / 540, SIZE[0] / 540)
    if p:
        paper_back(0, m)
        C.resetMatrix()
        C.drawImage(papergrain(), 0, 0)
    elif m:
        blue_bg(0)
    else:
        shore(0)
    return page.makeImageSnapshot().toarray(colorType=s.ColorType.kBGRA_8888_ColorType)


def draw(n, idx, u, t):
    global C
    p = n == 7
    micro_view = 3 <= idx <= 5
    a = plate(p, micro_view).copy()
    page = s.Surface(a)
    C = page.getCanvas()
    C.scale(SIZE[0] / 540, SIZE[0] / 540)
    if not p and not micro_view:
        for i in range(8):
            x = 25 + 65 * i
            y = 523 + 27 * sin(i + 2 * t)
            gleam(x, y, 9 * max(0, sin(4 * t + i)) ** 5, white, 30)
        for i in range(7):
            phase = t * (0.18 + 0.03 * i) + i
            x = (561 + phase * 104) % 652 - 76
            y = (phase * 235) % 882
            tr(x, y, 0.23 + 0.1 * sin(t * 4 + i), 360 * sin(0.7 * t + 0.3 * i))
            ell(0, 0, 29, 10, "d6fff6f3")
            C.restore()
    if idx in (0, 1, 2, 7):
        cans(idx, u, t, p)
    elif idx == 6:
        lenses(t, u, p)
    else:
        micro(idx, u, t, p)
    refine_first.scene(C, n, idx, u, t)
    title(idx, p)
    img = Image.frombytes("RGB", SIZE, a, "raw", "BGRX")
    return img.resize((1080, 1920), Image.Resampling.BICUBIC)
