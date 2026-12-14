"""Original motion vignettes: The wet alibi, Abyssal transit, and Sundown soda."""

import os
import skia as s
from PIL import Image
from random import Random
from math import sin, cos, pi, tau, sqrt
from functools import lru_cache as cache
import numpy as np

if __package__:
    from . import refine_first
    from .font_paths import font_path
    from .meniscus import joining
    from .can_optics import opening
    from .condensate import condensate
    from .vapor import closeup
else:
    import refine_first
    from font_paths import font_path
    from meniscus import joining
    from can_optics import opening
    from condensate import condensate
    from vapor import closeup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"
_EN = {
    "C A S E    N °   0 1      /      冰 汽 水": "C A S E   N °   0 1     /     I C E D   S O D A",
    "汽水疑案": "COLD CASE",
    "真相大白": "CASE CLOSED",
    "冰汽水也会冒汗？": "Why do cans sweat?",
    "水珠来自空气": "Water from the air",
    "一冷一热": "WARM VS. COLD",
    "寻找线索": "FOLLOW THE CLUE",
    "藏在空气里": "HIDDEN IN AIR",
    "临界点": "THE DEW POINT",
    "水汽凝结": "CONDENSATION",
    "眼镜起雾": "FOGGY LENSES",
    "A  常温": "A   Room temp.",
    "B  冰镇": "B   Chilled",
    "冷镜片遇到暖湿空气": "Cold lenses meet warm, humid air",
    "汽水": "Soda",
    "罐外空气": "Outside air",
    "水分子": "Water molecule",
    "罐壁": "Wall",
    "罐壁温度": "Can surface",
    "露点 18°C": "Dew point 18°C",
    "示例": "Example",
    "水蒸气": "WATER VAPOR",
    "小水滴": "Tiny drops",
    "汇成大水滴": "Drops merge",
    "空气里的水蒸气": "Water vapor in the air",
    "低于露点": "Below the dew point",
    "水珠在罐外形成": "Drops form outside",
    "冰汽水": "Why do cold",
    "也会冒汗？": "cans sweat?",
    "小水珠": "Drops form",
    "来自空气": "from the air",
    "舱内的小实验": "A cabin test",
    "锁定罐壁": "Scan the surface",
    "舱内空气有水": "Water in cabin air",
    "温度与露点": "The dew point",
    "水滴在长大": "Droplets grow",
    "镜片起雾": "Foggy lenses",
    "密封舱内   ·   空气环境": "Inside the sealed cabin",
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "舱内扫描": "Cabin scan",
    "冷镜片   ×   暖湿空气": "Cold lenses + humid air",
    "空气": "Air",
    "露点 18°C（示例）": "Dew point 18°C (example)",
    "汇合": "Merging",
    "舱内观察   ·   罐壁剖面": "Can cross section",
    "冰汽水也会": "Does cold soda",
    "沙漠酒馆": "At the saloon",
    "线索就在": "Check the",
    "放大观察": "A closer look at",
    "临界温度": "Watch the",
    "罐壁外侧": "Outside the can",
    "牛仔的眼镜": "The cowboy sees",
    "水珠来自": "Water from the",
    "冒汗？": "SWEAT?",
    "哪罐湿？": "WHICH IS WET?",
    "罐壁上": "SURFACE",
    "露 点": "DEW POINT",
    "凝 结": "DROPLETS",
    "起雾了": "FOG!",
    "空气！": "AIR!",
    "汇成大滴": "Drops merge",
    "空气中的水": "Water in the air",
    "水汽凝结成珠": "Vapor forms drops",
}


def _lang(value):
    return _EN.get(value, value) if EN else value


_EN_WIDTH = {
    "汽水疑案": 414,
    "真相大白": 414,
    "冰汽水也会冒汗？": 390,
    "水珠来自空气": 390,
    "A  常温": 133,
    "B  冰镇": 95,
    "常温": 97,
    "冰镇": 66,
    "冰汽水": 315,
    "也会冒汗？": 335,
    "小水珠": 315,
    "来自空气": 335,
    "汽水": 61,
    "水分子": 185,
    "罐壁温度": 146,
    "露点 18°C": 154,
    "露点 18°C（示例）": 226,
    "水蒸气": 161,
    "冷镜片遇到暖湿空气": 402,
    "密封舱内   ·   空气环境": 238,
    "冷镜片   ×   暖湿空气": 382,
    "罐外空气": 156,
    "冒汗？": 323,
    "哪罐湿？": 323,
    "罐壁上": 323,
    "露 点": 323,
    "凝 结": 323,
    "起雾了": 323,
    "空气！": 323,
    "小水滴": 115,
    "汇成大水滴": 138,
    "汇成大滴": 144,
}

K = "131318"
W = "f1efdf"
R = "ef4336"
M = "96958f"
T = "54f9da"
B = "04142e"
A = "ffbd61"
V = "32192a"
D = {11: K, 12: B, 13: V}
L = {11: W, 12: T, 13: "ffd57b"}


@cache(None)
def p(col, w=0):
    paint = s.Paint(Color=int(("ff" if len(col) == 6 else "") + col, 16), AntiAlias=True)
    if w:
        paint.setStyle(s.Paint.kStroke_Style)
        paint.setStrokeCap(s.Paint.kRound_Cap)
        paint.setStrokeJoin(s.Paint.kRound_Join)
        paint.setStrokeWidth(w)
    return paint


def C(x, y, r, h, w=0):
    if r > 0:
        g.drawCircle(x, y, r, p(h, w))


def E(x, y, a, b, h, w=0):
    g.drawOval(s.Rect.MakeXYWH(x - a, y - b, a * 2, b * 2), p(h, w))


def rect(x, y, a, b, h, w=0, r=0):
    g.drawRoundRect(s.Rect.MakeXYWH(x, y, a, b), r, r, p(h, w))


def seg(x, y, X, Y, h, w=1):
    g.drawLine(x, y, X, Y, p(h, w))


def shape(a, h, w=0):
    z = s.Path().moveTo(*a[0])
    for b in a[1:]:
        if len(b) == 2:
            z.lineTo(*b)
        elif len(b) == 4:
            z.quadTo(*b)
        else:
            z.cubicTo(*b)
    if not w:
        z.close()
    g.drawPath(z, p(h, w))
    return z


def star(x, y, r, h, points=4, ratio=0.21, theta=0, w=0):
    q = []
    for j in range(points * 2):
        a = j * pi / points + theta
        l = r * (ratio if j % 2 else 1)
        q.append((x + l * cos(a), y + l * sin(a)))
    shape(q, h, w)


def push(x, y, z=1, a=0):
    g.save()
    g.translate(x, y)
    g.rotate(a)
    g.scale(z, z)


def pop():
    g.restore()


def ease(t):
    u = max(0, min(1, t))
    return u * u * (3 - 2 * u)


@cache(None)
def typeface(f):
    return s.Typeface.MakeFromFile(font_path(f + (".ttc" if f in ("msyhbd", "msyh", "simsun") else ".ttf")))


@cache(128)
def font(f, z):
    q = s.Font(typeface(f), z)
    q.setSubpixel(True)
    q.setHinting(s.FontHinting.kNone)
    return q


def txt(x, y, t, z, h, fontname="msyhbd", rim=None, width=2, fit=0):
    if EN:
        if fontname == "simhei":
            fontname = "impact" if z > 40 else "arialbd"
        fit = 323 if z == 69 else _EN_WIDTH.get(t, fit or 446)
        t = _lang(t)
    f = font(fontname, z)
    w = f.measureText(t)
    if fit and w > fit:
        f = font(fontname, z * fit / w)
        w = f.measureText(t)
    a = f.getMetrics()
    y -= (a.fAscent + a.fDescent) / 2
    if rim:
        g.drawString(t, x - w / 2, y, f, p(rim, width))
    g.drawString(t, x - w / 2, y, f, p(h))


def tag(n, x, y, t, z):
    txt(x, y, t, z, L[n], "simhei" if n == 11 else "msyhbd", D[n], max(3, z * 0.18))


def gradient(x, y, x1, y1, seq):
    q = s.Paint()
    q.setShader(
        s.GradientShader.MakeLinear([(x, y), (x1, y1)], [0xFF000000 + int(c, 16) for c in seq.split()])
    )
    return q


def paper(sx, sy):
    global g
    a = np.empty((sy * 2, sx * 2, 4), dtype=np.uint8)
    page = s.Surface(a)
    g = page.getCanvas()
    g.clear(0)
    g.scale(2, 2)
    return page, a


def clip(x, y, w, h):
    g.save()
    g.clipRect(s.Rect.MakeXYWH(x, y, w, h))


def border(x, y, w, h, r):
    g.save()
    g.clipRRect(s.RRect.MakeRectXY(s.Rect.MakeXYWH(x, y, w, h), r, r), True)


def sparkle(x, y, r, h):
    star(x, y, r, h)
    if r > 4:
        star(x, y, r * 0.57, h, 4, 0.14, pi / 4)


def droplet(n, x, y, r):
    if r < 0.25:
        return
    c = ["a2a59f", "00c7e1", "45c2d1"][n - 11]
    dark = D[n]
    C(x + 0.5, y + r * 0.1, r * 1.13, dark)
    C(x, y, r, c)
    C(x, y - r * 0.12, r * 0.83, ["55575a", "1178ae", "2e809d"][n - 11])
    C(x - r * 0.25, y - r * 0.36, r * 0.34, "ffffff")
    if r >= 5:
        shape([(x - r * 0.66, y + r * 0.49), (x, y + r, x + r * 0.68, y + r * 0.32)], W, r * 0.13)


# 11: noir, venetian-blind shadows and a hard key light.
def detective(x, y, z, t, glasses=False):
    push(x, y, z, -4 + 1.5 * sin(2.2 * t))
    shape(
        [
            (-135, 215),
            (-122, 121),
            (-72, 86),
            (-85, 30),
            (-44, 53),
            (37, 38),
            (85, 107),
            (126, 161),
            (147, 248),
        ],
        K,
    )
    shape([(-14, 113), (27, 142), (14, 211), (-10, 167)], W)
    shape([(-3, 134), (18, 128), (21, 142), (10, 154), (14, 208), (-12, 204), (5, 154)], "434245")
    shape(
        [(-111, 120), (-62, 101), (-79, 41), (-9, 130), (-43, 123), (-23, 151), (-41, 170), (-114, 145)],
        "515052",
    )
    shape([(-81, 42), (-76, 76), (-126, 123), (-73, 90), (-54, 93)], W)
    shape([(79, 99), (44, 72), (31, 110), (44, 147), (30, 178), (72, 131), (57, 107)], M)
    shape([(-48, 15), (-32, 84), (32, 118), (54, 106), (54, 78), (74, 72), (51, 38), (57, -26)], K)
    shape(
        [
            (33, 21),
            (49, 28),
            (50, 49),
            (70, 72),
            (53, 74),
            (48, 87),
            (20, 86),
            (47, 91),
            (44, 101),
            (28, 106),
            (2, 85),
            (7, 60),
        ],
        W,
    )
    shape([(-35, 38), (-14, 72), (-27, 75), (-16, 96), (-44, 72)], "646367")
    shape([(-52, 23), (-73, 25), (-66, 59, -43, 62)], K)
    shape([(-44, 37), (-63, 19, -54, 47)], W, 2)
    shape(
        [
            (-97, 13),
            (-60, -5),
            (-56, -64),
            (-29, -74),
            (34, -68),
            (66, -45),
            (73, -1),
            (125, 9),
            (110, 17),
            (35, 24),
            (-93, 23),
        ],
        K,
    )
    shape([(-53, -63), (-30, -71), (33, -65), (61, -44), (29, -54), (-6, -45)], M)
    shape([(23, -58), (61, -45), (71, 0), (46, -2)], "767478")
    shape([(-60, -18), (70, -17), (76, -2), (-60, -7)], "b6b5ae")
    shape([(-98, 12), (-5, 2), (124, 9), (80, 12), (28, 8)], W)
    shape([(-5, 43), (15, 39), (10, 46)], W)
    shape([(36, 39), (49, 37), (47, 42)], K)
    if glasses:
        for i in [-1, 1]:
            X = 9 + i * 32
            C(X, 48, 28, W)
            C(X, 48, 28, K, 5)
            C(X, 48, 25, "586063")
            C(X + 6, 49, 7, K)
            C(X + 10, 45, 3, W)
        seg(4, 46, 13, 46, K, 7)
        seg(-54, 39, -46, 43, W, 3)
    pop()


def office():
    rng = Random(215)
    rect(0, 0, 540, 960, "0e0e14")
    g.drawRect(s.Rect.MakeXYWH(0, 125, 540, 508), gradient(0, 125, 0, 620, "20202b 858686 ebebdd"))
    C(366, 300, 96, "f4f1db")
    for off, shade in [(395, "9b9b96"), (474, "6a6a6b"), (570, "35353b")]:
        for x in range(-10, 542, 46):
            y = off + rng.randint(-69, 46)
            rect(x, y, 46, 660 - y, shade)
            seg(x + 27, y - 4, x + 27, y - 29, shade, 2)
            for j in range(3):
                for k in range(5):
                    if rng.random() < 0.53:
                        rect(x + 6 + j * 12, y + 10 + 15 * k, 6, 10, "dfddce")
    for x in (40, 203, 477):
        rect(x, 110, 14, 539, K)
    rect(0, 493, 540, 8, K)
    for j in range(4):
        shape([(0, 534 - 35 * j), (540, 628 - 35 * j), (540, 641 - 35 * j), (0, 547 - 35 * j)], "4328282b")
    shape([(0, 0), (540, 0), (540, 176), (0, 302)], K)
    for j in range(3):
        shape([(0, 266 + j * 29), (540, 145 + j * 29), (540, 161 + j * 29), (0, 284 + j * 29)], K)
    rect(0, 610, 540, 350, "222329")
    shape([(0, 615), (254, 615), (540, 699), (540, 831), (0, 667)], "636268")
    for i in range(4):
        y = 687 + i * 45
        shape([(0, y - 30), (540, y + 90), (540, y + 124), (0, y + 4)], "1d1e21")
    push(79, 716, 1, 7)
    rect(-85, -82, 177, 114, M)
    rect(-82, -92, 161, 118, "dbd9ca")
    txt(-8, -61, "EVIDENCE", 18, K, "impact")
    for i in range(5):
        rect(-61, -39 + 10 * i, rng.randint(66, 121), 3, "37383c")
    pop()
    rect(0, 768, 540, 192, K)
    for k in range(9):
        rect(0, 760 + k * 3, 540, 2, "212228")
    txt(269, 903, "T H E   W E T   A L I B I", 17, M, "georgia")
    seg(60, 903, 130, 903, M)
    seg(410, 903, 480, 903, M)


def rain(t):
    clip(0, 245, 540, 365)
    for j in range(73):
        x = ((j * 97 - 32 * t) % 566) - 8
        y = 209 + ((j * 2323 + t * (312 + 19 * (j % 5))) % 418)
        seg(x, y, x - 3, y + 12 + (j % 4) * 7, "b1f2f1df", 0.76)
    pop()
    for i in range(3):
        x = 30 + 480 * ((sin(i * 534 + t * 0.55) + 1) * 0.5)
        seg(x, 0, x, 920, "1becebd8", 0.65)


def title11(idx):
    if idx in (0, 7):
        push(267, 132, 0.99, -8)
        txt(-3, -62, "C A S E    N °   0 1      /      冰 汽 水", 19, W, "msyhbd")
        txt(-3, 5, "汽水疑案" if idx == 0 else "真相大白", 88, W, "simhei", W, 2)
        rect(-207, 62, 414, 33, R)
        txt(0, 77, "冰汽水也会冒汗？" if idx == 0 else "水珠来自空气", 26, "ffffff")
        pop()
    else:
        push(272, 121, 1, -7)
        t = ["", "一冷一热", "寻找线索", "藏在空气里", "临界点", "水汽凝结", "眼镜起雾"][idx]
        txt(0, -38, "•   E V I D E N C E    " + str(idx).zfill(2) + "   •", 16, W, "georgiab")
        txt(0, 16, t, 55, W, "simhei", W, 1.5)
        seg(-166, 59, 164, 59, R, 5)
        pop()


def fmark(n, x, y, q, t):
    phase = t * tau / 3
    push(x, y, q)
    if n == 11:
        for i in range(-7, 8):
            a = i * 10
            shape(
                [(a - 11, -27), (a + 78, -54), (a + 64, -14), (a - 38, 12), (a - 36, 4), (a + 60, -23)],
                "e4e0cd" if i == 0 else "56565a",
            )
        C(0, 0, 67, W)
        C(0, 0, 60, K)
        # The eight blades move around their individual pivots as the iris closes.
        stop = (0.5 + 0.5 * cos(phase - 2.65)) ** 8
        for j in range(8):
            push(0, 0, 1, j * 45 + 21 * stop)
            shape([(0, -56), (39, -40), (12, 3), (-18, -9)], W)
            seg(0, -55, 35, -39, "a19b8e", 1.6)
            seg(0, -55, 31 - 9 * stop, -12, K, 2.3)
            pop()
        for j in range(8):
            push(0, 0, 1, j * 45 + 21 * stop)
            seg(-3, -56, 28 - 13 * stop, -9, K, 1.75)
            pop()
        C(0, 0, 30 - 13 * stop, K)
        C(0, 0, 21 - 12 * stop, W)
        C(0, 0, 11 - 6 * stop, R)
        for j in range(12):
            a = j * pi / 6
            seg(62 * cos(a), 62 * sin(a), 67 * cos(a), 67 * sin(a), K, 1.5)
        star(-6, -4, 13 * stop, W)
    if n == 12:
        C(0, 0, 75, "ff8c65")
        for j in range(5):
            seg(-60, -18 + j * 16, 60, -18 + j * 16, "ffda8e", 2)
        shape(
            [
                (-97, 26),
                (-50, -57, 13, -31, 57, 3),
                (85, 7),
                (98, -24 + 13 * sin(phase * 2)),
                (101, 29 + 9 * sin(phase * 2 - 0.6)),
                (72, 47),
                (5, 68, -85, 58),
            ],
            "09223e",
        )
        shape([(-88, 31), (-49, 50, 15, 40, 53, 5), (55, 28), (0, 66, -61, 59, -88, 31)], "d3ffe8")
        E(-44, 11, 6, 6 - 5.5 * max(0, cos(phase - 4)) ** 35, T)
        # A breath fans out from the blowhole, then falls under gravity.
        for j in range(9):
            v = (t / 1.5 + 0.061 * j) % 1
            side = 1 if j % 2 else -1
            x1 = -23 + side * (19 + j * 2) * v
            y1 = -28 - (112 + 5 * j) * v * (1 - v)
            E(x1, y1, 3.5 * sin(pi * v), 5 * sin(pi * v), "e3fff9")
        for side in (-1, 1):
            shape([(-23, -27), (-22, -55 + 5 * sin(phase * 2), -23 + side * 15, -53)], W, 2.4)
        shape([(-48, 53), (-21, 80), (3, 53)], B)
    if n == 13:
        C(0, 0, 89, V)
        C(0, 0, 85, A, 2)
        C(0, 0, 76, "e48f42")
        # Interlaced lariat and chasing specular on the brass pins.
        for j in range(44):
            push(0, 0, 1, j * 360 / 44)
            seg(77, -4, 84, 2, "ba5e30", 5.4)
            seg(76, -4, 83, 2, "ffe195", 2.8)
            pop()
        star(0, 0, 72, V, 6, 0.44, pi / 6)
        C(0, 0, 32, V)
        C(0, 0, 33, W, 2)
        for i in range(6):
            a = pi / 6 + i * pi / 3
            x1, y1 = 68 * cos(a), 68 * sin(a)
            C(x1, y1, 7, V)
            C(x1, y1, 6, A)
            C(x1 - 1.8, y1 - 2.2, 2.7, W)
            star(x1 - 2, y1 - 2, 16 * max(0, cos(a - phase * 2)) ** 8, "fff6c4")
        txt(0, 0, "W", 33, A, "georgiab")
    pop()


@cache(3)
def canart(n):
    global g
    old = g
    sf, arr = paper(248, 462)
    push(124, 228)
    edge = D[n]
    light = L[n]
    outline = [
        (-96, -196),
        (-110, -177, -110, -158),
        (-110, 173),
        (-109, 181, -96, 199),
        (-83, 216, 78, 217, 96, 199),
        (108, 185, 110, 171),
        (110, -159),
        (110, -177, 96, -196),
        (96, -209),
        (-96, -209),
    ]
    path = shape(outline, edge)
    g.save()
    g.clipPath(path, True)
    pal = {
        11: "3c3e42 131319 36363b 1b1a1c 07070a 212328 909397",
        12: "005b73 00a79b 53edd9 1ad6b8 077b85 133e6a 59e6df",
        13: "6a1c21 b83c1a f4702a e74816 c42a18 952419 ffad56",
    }[n]
    g.drawRect(s.Rect.MakeXYWH(-113, -215, 226, 444), gradient(-112, 0, 112, 0, pal))
    for y in (-181, -175, 163, 171, 178):
        shape([(-112, y), (0, y + 35, 112, y)], light, 1.2)
    if n == 11:
        shape(
            [
                (-115, 144),
                (-60, 149),
                (-15, 89),
                (39, 76),
                (83, 36),
                (115, 2),
                (115, 26),
                (71, 83),
                (39, 80),
                (3, 123),
                (-23, 149),
            ],
            "525259",
        )
        txt(0, 91, "N O I R", 47, W, "impact")
        txt(0, 133, "D R Y    S O D A", 16, W, "georgia")
        txt(0, -108, "0 0 7 5    /    3 3 0", 14, W, "arialbd")
    elif n == 12:
        for j in range(7):
            y = 53 + 9 * j
            shape([(-110, y), (0, y - 32, 110, y)], "99f7ffde", 1.5)
        txt(0, -115, "ABYSS", 44, B, "impact")
        txt(0, 135, "D E E P   S O D A", 17, "c7fff2", "arialbd")
    else:
        txt(0, -114, "WEST", 43, "fff2b0", "georgiab", V, 2)
        txt(0, 124, "C A N Y O N", 23, "ffd679", "georgiab")
        txt(0, 148, "GINGER    •    SODA", 11, W, "georgiab")
    rect(-97, -177, 6, 318, "52fff5ce")
    rect(-82, -180, 3, 320, "40fcf7e8")
    g.restore()
    shape(outline + [outline[0]], edge, 3)
    E(0, 202, 95, 13, edge)
    E(0, 201, 93, 11, "b6b1a6")
    E(0, 196, 94, 10, edge)
    E(0, 198, 90, 8, M, 2)
    E(0, -198, 99, 20, edge)
    E(0, -202, 99, 20, "d6d9cf")
    E(0, -202, 99, 20, edge, 2)
    for j, shade in [(0, K), (-2, "aba99e"), (-4, "d9d7ca")]:
        E(0, -202 - j * 0.25, 90 + j, 16 + j / 3, shade)
    E(-8, -199, 25, 7, M)
    E(17, -206, 30, 6, edge)
    E(14, -205, 22, 4, W)
    E(22, -205, 11, 3, M)
    pop()
    g = old
    return sf.makeImageSnapshot()


def can(n, x, y, z, t, wet=1, a=0):
    push(x, y, z, a)
    g.drawImageRect(
        canart(n), s.Rect.MakeXYWH(-124, -228, 248, 462), s.SamplingOptions(s.FilterMode.kLinear)
    )
    clip(-108, -146, 216, 276)
    fmark(n, 0, (-21, -11, -4)[n - 11], (0.91, 0.90, 0.92)[n - 11], t)
    pop()
    refine_first.finish(g, n, t, wet)
    rng = Random(n)
    for j in range(73):
        xx = rng.uniform(-105, 105)
        yy = rng.uniform(-173, 173)
        r = 1 + rng.random() ** 3 * 7
        f = rng.random()
        if (abs(xx) < 78 and abs(yy) < 138) or (61 < xx < 87):
            continue
        droplet(n, xx, yy, r * ease((wet - 0.64 * f) * 3))
    for j in range(4):
        xx, yy = [(-68, 29), (-62, -94), (51, 72), (-41, 147)][j]
        droplet(n, xx, yy, wet * (6 + 2 * (j % 3)))
        sparkle(xx - 3, yy - 4, wet * 13 * (0.5 + 0.5 * cos(6 * t + j * 3)) ** 8, "ffffff")
    f = (t / 3 + 0.17) % 1
    yy = -116 + 281 * ease((f - 0.21) * 1.17)
    if wet > 0 and yy > -110:
        seg(75, max(-116, yy - 67), 75, yy, "65efefdd", wet * 4)
    for y0 in [-43, 44, 96]:
        if yy < y0 - 7:
            droplet(n, 75, y0, 6 * wet)
    droplet(n, 75, yy, (8 + f * 6) * wet * ease(f * 11) * ease((1 - f) * 19))
    opening(g, n, t)
    pop()


@cache(6)
def bg(n):
    global g
    old = g
    sf, arr = paper(540, 960)
    if n == 11:
        office()
    if n == 12:
        sea()
    if n == 13:
        mesa()
    g = old
    return arr


def noir(i, u, t):
    rain(t)
    if i in (0, 7):
        q = ease(u if i == 0 else 1 - u)
        detective(116, 379, 0.97, t)
        push(165, 517, 0.93, 10 * sin(t * 2.1))
        rect(-50, -16, 74, 32, "313138", 0, 8)
        shape([(17, -24), (11, -14), (11, 13), (17, 24), (45, 26), (45, -27)], K)
        shape([(42, -23), (447, -214), (441, 133), (42, 18)], "53fffbd8")
        E(43, 0, 8, 21, W)
        pop()
        E(327, 687, 160, 17, K)
        can(11, 337, 480, 1 + q * 0.07, t, 1, -5 + 5 * q)
        push(93, 682, 1, 6)
        star(0, 0, 31, R, 12, 0.88)
        txt(0, 0, "?" if i == 0 else "!", 36, W, "georgiab")
        pop()
    elif i == 1:
        for j, x in enumerate([148, 386]):
            E(x, 698, 113, 14, K)
            can(
                11,
                x,
                514 + 22 * (1 - ease(u * 6 - 0.33 * j)),
                0.86,
                t,
                ease((u - 0.21) * 1.69) if j else 0,
            )
            push(x, 729, 1, [4, -3][j])
            rect(-74, -21, 148, 42, W)
            txt(0, 0, ["A  常温", "B  冰镇"][j], 27, K)
            pop()
    elif i == 2:
        z = 1 + ease(u * 1.3)
        can(11, 215 - 74 * ease(u), 475, z, t)
        x = 283 + 18 * cos(t * 2)
        y = 457 + 62 * sin(u * pi)
        r = 116 + 21 * sin(u * pi) + 183 * ease((u - 0.62) * 2.6)
        push(x, y, 1, -41)
        rect(-16, 110, 32, 384, K, 0, 8)
        rect(-9, 120, 4, 370, W)
        pop()
        g.save()
        g.clipPath(s.Path.Circle(x, y, r), True)
        C(x, y, r, "999999")
        can(11, x - 74 * (2.33 + 2 * u), y, (2.33 + 2 * u), t)
        droplet(11, x, y, 29 + 8 * u)
        pop()
        for j, col in [(7, K), (3, W), (1, M)]:
            C(x, y, r, col, j * 2)
        seg(x - 64, y, x - 41, y, R, 3)
        seg(x, y - 64, x, y - 41, R, 3)
        seg(x + 41, y, x + 64, y, R, 3)
        seg(x, y + 41, x, y + 64, R, 3)
    elif i == 6:
        detective(244, 465, 2.59, t, True)
        push(244, 465, 2.59, -4 + 1.5 * sin(2.2 * t))
        for j in [1, -1]:
            fog(11, 9 + j * 32, 48, 25, u)
        pop()
        tag(11, 265, 692, "冷镜片遇到暖湿空气", 24)
    else:
        micro11(i, u, t)
    if i == 2:
        shape([(0, 0), (540, 0), (540, 185), (0, 222)], K)
    title11(i)


def fog(n, x, y, r, u):
    condensate(g, n, -1 if x < 0 else 1, x, y, r, 4 * u)
    seg(x - 0.51 * r, y + 0.1 * r, x + 0.04 * r, y - 0.54 * r, "bfffffff", r * 0.08)
    seg(x - 0.26 * r, y + 0.2 * r, x + 0.12 * r, y - 0.29 * r, "aaffffff", r * 0.04)


def atom(n, x, y, z, a):
    push(x, y, z, a)
    k = D[n]
    for j in [-1, 1]:
        xx = j * 32
        yy = 24
        seg(0, 0, xx, yy, L[n], 5)
        C(xx, yy, 13, k)
        C(xx, yy, 11, W)
        C(xx - 3, yy - 4, 4, "ffffff")
    C(0, 0, 24, k)
    C(0, 0, 22, [R, "42dfdd", "f9bd4b"][n - 11])
    C(-7, -8, 6, "fffcdc")
    pop()


def heat(u):
    return 26 - round(20 * ease((u - 0.19) * 1.48))


def film_drops(n, i, u, t, x, y, k=1):
    b = i == 5
    q = 1 if b else ease((u - 0.45) * 2.55)
    v = u if b else 0
    if not q:
        return
    push(x, y, k)
    for yy, r in [(-147, 12), (-183, 23), (142, 11), (178, 26), (-113, 6), (112, 5)]:
        droplet(n, r * q + 2, yy, r * q)
    if v > 0.685:
        y0 = 138 * ease((v - 0.685) / 0.305)
        seg(3, -20, 3, y0, "70dbf6f2", 6)

    def cap(pos, r):
        droplet(n, 1.01 * r, pos, r)
        if n == 11 and r > 10:
            for j in (-1, 1):
                y1 = pos + r * (j * 0.12 + 0.12 * sin(t * 2))
                seg(0.34 * r, y1, 1.72 * r, y1 - r * 0.24, "8afff7e7", 0.075 * r)
        elif n == 13 and r > 10:
            star(0.71 * r, pos - 0.38 * r, r * (0.22 + 0.18 * cos(t * 6)), W)

    with joining(g, n, v, 0.63, 0, 0, 37, 65):
        refine_first.fuse(g, cap, q, v, 0.63, 0, 65, 8, 37, 138)
    if b:
        for k in range(4):
            f = (t * 0.64 + k * 0.25) % 1
            atom(n, 195 - 78 * f, -16 + 114 * sin(k * 3.6 + t) * 0.30, 0.34 - 0.12 * f, t * 93)
    pop()


def micro11(i, u, t):
    clip(0, 198, 540, 558)
    rect(0, 198, 540, 558, "2b2a2e")
    for j in range(9):
        y = 167 + 72 * j
        shape([(0, y), (540, y + 51), (540, y + 72), (0, y + 21)], "3d3c40")
    for k in range(6):
        seg(13 + 43 * k, 254 - 9 * k, 451 + k * 3, 688, "b31e1c", 2.5)
    rect(48, 251, 463, 484, "131318")
    rect(38, 241, 464, 484, "e4e0d3")
    rect(50, 253, 440, 411, K)
    for k in range(11):
        for x in (55, 475):
            rect(x, 259 + 37 * k, 10, 21, W, 0, 1)
    clip(74, 253, 392, 411)
    rect(74, 253, 392, 411, "27272f")
    for j in range(9):
        seg(79, 274 + j * 47, 468, 274 + j * 47, "48484f", 0.67)
    rect(74, 253, 69, 411, M)
    for j in range(21):
        C(80 + (j * 19) % 49, 253 + (j * 143 - t * 19) % 411, 2 + j % 4, W, 1)
    rect(142, 253, 17, 411, W)
    for j in range(36):
        seg(144, 255 + j * 12, 155, 264 + j * 12, K, 0.64)
    for j in range(14):
        x = 178 + ((39 * j - 21 * t) % 278)
        y = 275 + ((111 * j + t * 7) % 360)
        if (
            (i == 4 and x > 231)
            or (i == 3 and 199 < x < 441 and 266 < y < 612)
            or (i == 5 and x > 238 and (abs(y - 380) < 30 or abs(y - 544) < 30))
        ):
            continue
        atom(11, x, y, 0.32, 114 * j + t * 31)
    tag(11, 107, 286, "汽水", 20)
    tag(11, 349, 292, "罐外空气", 23)
    if i == 3:
        a = 1.85 + 0.18 * sin(t * 3)
        with closeup(g, 11, t, 317, 442, 105):
            atom(11, 317, 421, a, 22 * sin(t * 2))
        C(317, 442, 96, W, 1)
        tag(11, 317, 580, "水分子", 28)
        seg(150, 565, 164, 613, R, 2)
        seg(164, 613, 190, 613, R, 2)
        C(149, 565, 4, R)
        tag(11, 217, 614, "罐壁", 20)
    if i == 4:
        temp = heat(u)
        rect(237, 345, 206, 251, W)
        rect(241, 349, 198, 243, K, 1)
        txt(340, 380, "罐壁温度", 23, K)
        txt(340, 445, f"{temp}°C", 64, K if temp >= 18 else "c62922", "impact")
        seg(254, 490, 424, 490, K, 1.5)
        seg(254, 490, 254 + 5.6 * temp, 490, R, 7)
        seg(355, 478, 355, 502, K, 2)
        txt(340, 536, "露点 18°C", 25, K)
        txt(340, 571, "示例", 17, K)
    if i in (4, 5):
        film_drops(11, i, u, t, 159, 457, 0.91)
    if i == 5:
        tag(11, 350, 380, "水蒸气", 22)
        tag(11, 339, 544, "小水滴" if u < 0.63 else "汇成大水滴", 23)
        seg(289, 477, 228, 477, R, 3)
        shape([(224, 477), (238, 467), (238, 487)], R)
    pop()
    txt(229, 693, ["", "", "", "空气里的水蒸气", "低于露点", "水珠在罐外形成"][i], 24, K, "simhei")
    push(432, 697, 1, -8)
    rect(-48, -17, 96, 34, "ba2c2a", 2)
    txt(0, 0, "FILE 0" + str(i), 18, "ba2c2a", "impact")
    pop()
    for xx in (71, 470):
        C(xx, 245, 9, K)
        C(xx - 2, 242, 7, R)
        C(xx - 3, 239, 2, W)
    pop()


@cache(2)
def grain(n):
    q = np.random.default_rng(n).normal(14, 13, (1920, 1080)).clip(0, 53).astype(np.uint8)
    return Image.fromarray(q)


if __package__:
    from .cooling import cooling
else:
    from cooling import cooling


@cooling
def draw(n, idx, u, t):
    global g
    g = None
    arr = bg(n).copy()
    surf = s.Surface(arr)
    g = surf.getCanvas()
    g.scale(2, 2)
    if n == 11:
        noir(idx, u, t)
    elif n == 12:
        abyss(idx, u, t)
    elif n == 13:
        canyon(idx, u, t)
    refine_first.scene(g, n, idx, u, t)
    im = Image.frombytes("RGB", (1080, 1920), arr, "raw", "BGRX")
    if n != 12:
        im.paste((40, 31, 31) if n == 11 else (129, 57, 22), (0, 0, 1080, 1920), grain(n))
    return im


# 12: an underwater observatory, looking out from the air-filled cabin.
def sea():
    rng = Random(88)
    rect(0, 0, 540, 960, "031227")
    for k in range(6):
        for x in [0, 472]:
            rect(x, 32 + k * 146, 68, 136, "122d44", 0, 12)
            for j in range(4):
                rect(x + 9, 97 + k * 146 + j * 10, 46, 6, "03172c", 0, 2)
    for j in range(5):
        shape([(88 + 13 * j, 10), (88 + 13 * j, 45), (196 + 13 * j, 161)], "234460", 9)
        shape([(444 - 10 * j, 9), (444 - 10 * j, 102), (328 - 10 * j, 212)], "17344c", 6)
    for r, clr in [
        (321, "4d8191"),
        (315, "142b48"),
        (303, "08213b"),
        (291, "164860"),
        (282, "357186"),
        (277, "09243d"),
    ]:
        C(270, 430, r, clr)
    for k in range(44):
        a = tau * k / 44
        push(270 + 299 * sin(a), 430 - 299 * cos(a), 1, k * 360 / 44)
        C(0, 0, 8, "5d95a9")
        C(0, 1, 7, B)
        seg(-3, 0, 3, 0, "345e73", 1.5)
        pop()
    g.save()
    g.clipPath(s.Path.Circle(270, 430, 270), True)
    g.drawRect(
        s.Rect.MakeXYWH(0, 155, 540, 555), gradient(0, 151, 0, 719, "39ddd1 0c73a4 0c376f 061933 153454")
    )
    for j in range(13):
        x = rng.uniform(40, 587)
        shape([(x, 137), (x + 27, 139), (x - 141, 591), (x - 231, 643)], "0c81fff5")
    for k in range(34):
        x = rng.uniform(0, 540)
        y = rng.uniform(198, 614)
        C(x, y, rng.uniform(1, 4), "576afef4")
    for k in range(11):
        x = rng.uniform(0, 540)
        y = rng.uniform(430, 651)
        push(x, y, rng.uniform(0.48, 1.1), rng.randint(-16, 16))
        E(0, 0, 23, 8, "116580")
        shape([(19, 0), (34, -9), (34, 9)], "116580")
        pop()
    for k in range(18):
        x = rng.uniform(0, 540)
        y = rng.uniform(558, 671)
        push(x, y, rng.uniform(0.4, 1.2), rng.randint(-22, 22))
        h = rng.choice(["002649", "064f77", "177788"])
        for j in range(6):
            shape([(0, 69), (8, 4), (j * 9 - 23, -45), (j * 14 - 38, -104)], h, 4 + rng.random() * 7)
        pop()
    for x in [-14, 489, 532, 40]:
        push(x, 598, rng.uniform(0.8, 1.1), rng.randint(-33, 33))
        for h, r in [("ff6580", 4), ("e05286", 7)]:
            for k in range(4):
                shape([(2, 96), (-6, 38), (-55 + 28 * k, 5), (-53 + 28 * k, -55)], h, r)
        pop()
    pop()
    C(270, 430, 270, "33aabb", 1.9)
    # Instrument panel with cathode lamps.
    rect(0, 680, 540, 280, "092236")
    rect(0, 681, 540, 23, "28556c")
    seg(0, 681, 540, 681, "64d6d8", 3)
    for x in (8, 422):
        rect(x, 725, 107, 43, "04152d", 0, 10)
        for i in range(6):
            rect(x + 10 + i * 15, 737, 9, 18, "15556b" if i > 2 else T, 0, 2)
    for y in [845, 850, 856]:
        seg(0, y, 540, y, "1d3953", 1)
    for k in range(56):
        h = 11 if k % 5 == 0 else 5
        seg(k * 10, 937, k * 10, 937 - h, "417688", 1)
    txt(270, 892, "SEALAB   •   PRESSURIZED CABIN", 15, "8cc7cf", "arialbd")
    for i in range(9):
        seg(92 + i * 46, 52, 92 + i * 46, 61, "345976", 2)


def jelly(x, y, z, t, h):
    push(x, y, z, sin(t * 2.3) * 13)
    for k in range(8):
        d = (k - 3.5) * 11
        dots = []
        for j in range(21):
            dx = d + sin(t * 3.1 + j * 0.52 + k * 1.47) * (0.52 * j)
            y1 = j * (6 + sin(t * 2 + k * 0.31)) + 4
            dots.append((dx, y1))
        shape(dots, ["66e3ff", "ff75c5", "a8a1ff"][k % 3], 1.2 + (k % 3) * 0.5)
    g.scale(1 + 0.12 * sin(t * 2.7), 1 - 0.07 * sin(t * 2.7))
    for i in range(3):
        E(0, -15, 59 - i * 4, 37 - i * 4, "18" + h)
    shape([(-54, 0), (-51, -70, 45, -78, 54, 0), (30, 25, -32, 25, -54, 0)], "b6" + h)
    shape([(-54, 0), (-51, -70, 45, -78, 54, 0)], "edf6ff", 2.2)
    E(0, 3, 54, 11, "624589")
    E(0, 3, 53, 11, "ffd0fe", 1.6)
    for k in range(6):
        x1 = -46 + k * 18
        shape([(x1, -3), (x1 * 0.93, -36, x1 * 0.18, -48)], "c4eaff", 1.5)
        C(x1, 3, 3, W)
    for i in range(9):
        C(35 * sin(i * 5), -22 + 8 * cos(i * 4), 2.4, snow12)
    pop()


snow12 = "e2fffb"


def subbot(x, y, z, t, gl=False, u=0):
    push(x, y, z, 3 * sin(t * 2.3))
    rect(-76, 31, 152, 87, "ff8d48", 0, 30)
    rect(-60, 40, 120, 31, "116789", 0, 14)
    C(0, 0, 99, "081831")
    C(0, 0, 95, "ffad4b")
    seg(-38, -75, -42, -117, "f2a04a", 9)
    C(-42, -116, 15, "9b410f")
    C(-42, -116, 10, "ffffff" if sin(t * 6) > 0 else "ff5963")
    for j in [-1, 1]:
        rect(j * 99 - 15, -30, 30, 61, B, 0, 9)
        rect(j * 102 - 9, -22, 17, 41, T, 0, 5)
        E(80 * j, 92 + sin(t * 4 + j) * 6, 24, 22, "0c2840")
        E(80 * j, 94 + sin(t * 4 + j) * 6, 20, 14, A)
    C(0, -5, 88, "ffce54")
    rect(-85, -63, 170, 118, "bd6541", 0, 59)
    rect(-84, -60, 168, 111, B, 0, 57)
    rect(-68, -47, 136, 88, "073857", 0, 44)
    for k in [-1, 1]:
        E(31 * k, -4, 9, 4 + 11 * ease((sin(t * 7.3) + 1) * 2.6), T)
        for j in range(3):
            seg(36 * k + j * 6 - 6, 21, 36 * k + j * 6 - 9, 26, "ff8fa3", 2)
    shape([(-8, 9), (0, 18, 8, 9)], T, 3)
    shape([(-52, -33), (-25, -46, 19, -39)], "618bcb", 4)
    if gl:
        seg(-12, 0, 12, 0, "fa8469", 5)
        for k in [-1, 1]:
            C(k * 36, 0, 35, "ff8d77", 5)
            fog(12, 36 * k, 0, 32, u)
    for k in range(4):
        rect(-17 + k * 9, 61, 6, 10, B, 0, 2)
    pop()


def title12(i):
    if i in [0, 7]:
        txt(270, 48, "•   D E E P    D I V E   •", 14, "5bc4ce", "arialbd")
        words = ["冰汽水", "也会冒汗？"] if i == 0 else ["小水珠", "来自空气"]
        for k, word in enumerate(words):
            x = 270
            y = 98 + 64 * k
            txt(x, y + 5, word, 55 + 8 * k, "087799", "msyhbd", B, 10)
            txt(x, y, word, 55 + 8 * k, ("ebfffe", "8dffe0")[k], "msyhbd", B, 3)
        for x, y in (
            ((82, 107), (460, 86), (75, 170), (477, 139))
            if EN
            else ((142, 107), (389, 86), (75, 170), (477, 139))
        ):
            sparkle(x, y, 10, T)
    else:
        txt(270, 65, "C A B I N    /    0 " + str(i), 16, "83eff3", "arialbd")
        txt(
            270,
            126,
            ["", "舱内的小实验", "锁定罐壁", "舱内空气有水", "温度与露点", "水滴在长大", "镜片起雾"][i],
            46,
            "f6ffec",
            "msyhbd",
            B,
            6,
        )


def abyss(i, u, t):
    # External fauna seen through the pressure hull only.
    g.save()
    g.clipPath(s.Path.Circle(270, 430, 268), True)
    for k in range(23):
        y = (k * 138 - t * 36) % 587 + 146
        x = 14 + (k * 173) % 519 + 8 * sin(t * 1.7 + k)
        r = 2 + k % 8
        C(x, y, r, "8377fafa", 0.8)
        C(x - 0.3 * r, y - 0.42 * r, 0.22 * r, W)
    jelly(92 + 9 * sin(t * 1.5), 326 + 22 * sin(1.85 * t), 1.19, t, "ff79c9")
    jelly(441 + 12 * sin(t * 0.8), 372 + 14 * cos(t * 1.9), 0.84, t + 2, "69fded")
    jelly(179 + 9 * sin(t * 0.9), 250 + 18 * sin(t), 0.51, t + 1.3, "e8b8ff")
    pop()
    if i in (0, 7):
        a = ease(u if i == 0 else 1 - u)
        E(291, 674, 160, 18, "051830")
        can(12, 295, 473 - 6 * a, 0.957 + 0.041 * a, t, 1, 4 - 4 * a)
        subbot(99, 579 + 6 * sin(t * 3), 0.82, t)
        rect(137, 720, 266, 51, "031428", 0, 24)
        txt(271, 744, "密封舱内   ·   空气环境", 21, "b6fff1")
    elif i == 1:
        for j, x in enumerate((151, 386)):
            E(x, 678, 105, 14, B)
            can(
                12,
                x,
                494 + 22 * (1 - ease(u * 6 - 0.37 * j)),
                0.84,
                t,
                ease((u - 0.2) * 1.71) if j else 0,
            )
            rect(x - 54, 711, 108, 52, B, 0, 22)
            txt(x, 736, ["常温", "冰镇"][j], 25, ["ffc365", T][j])
    elif i == 2:
        clip(0, 176, 540, 541)
        z = 0.91 + 1.63 * ease(u * 1.4) + 1.86 * ease((u - 0.66) * 3.2)
        x = 386 - 116 * ease(u * 2) - z * 72 * ease(u * 1.93)
        can(12, x, 482, z, t, 1)
        xx = x + z * 72
        droplet(12, xx, 456, 13 * z)
        C(xx, 456, 68, T, 2)
        C(xx, 456, 82, "9bf5f0", 1)
        for j in range(4):
            push(xx, 456, 1, j * 90 + t * 44)
            seg(63, 0, 94, 0, T, 3)
            pop()
        seg(27, 204 + u * 465, 514, 204 + u * 465, T, 2.1)
        pop()
        txt(270, 744, "舱内扫描", 23, T)
    elif i == 6:
        subbot(270, 475 + 8 * sin(t * 2.5), 1.99, t, True, u)
        rect(130, 711, 280, 55, B, 0, 24)
        tag(12, 270, 737, "冷镜片   ×   暖湿空气", 22)
    else:
        scan(i, u, t)
    title12(i)


def scan(i, u, t):
    rect(21, 205, 498, 491, "062642", 0, 40)
    rect(21, 205, 498, 491, T, 2.2, 40)
    border(23, 207, 494, 487, 39)
    for j in range(26):
        seg(26, 210 + j * 21, 520, 210 + j * 21, "11405b")
        seg(26 + j * 21, 207, 26 + j * 21, 686, "10435e")
    rect(23, 560, 494, 136, "a14f38")
    for k in range(29):
        C((124 * k) % 544, 561 + ((141 * k - t * 19) % 136), 3 + k % 5, "ffb962", 1.2)
    rect(22, 538, 496, 24, "3bb9b7")
    for j in range(31):
        seg(j * 18, 560, 12 + j * 18, 540, "10576e", 1)
    seg(22, 538, 518, 538, "d1faff", 2)
    for j in range(16):
        x = 64 + ((j * 117 + t * 14) % 422)
        y = 251 + (j * 83) % 242 + 19 * sin(t + j * 41)
        if (
            (x < 134 and y < 287)
            or (i == 5 and (y < 290 or (316 < x < 429 and 340 < y < 422)))
            or (i == 4 and x > 225)
            or (i == 3 and 137 < x < 406 and 271 < y < 474)
        ):
            continue
        atom(12, x, y, 0.45 + j % 3 * 0.11, 42 * t + 17 * j)
    tag(12, 270, 628, "汽水", 27)
    tag(12, 88, 251, "空气", 21)
    pop()
    if i == 3:
        for k in range(40):
            push(268, 365, 1, t * 14 + 9 * k)
            seg(106, 0, 122 if k % 5 == 0 else 113, 0, T, 2 if k % 5 == 0 else 0.8)
            pop()
        with closeup(g, 12, t, 267, 365, 99):
            atom(12, 267, 351, 1.85 + 0.11 * sin(t * 3), -11 + 21 * sin(t))
        tag(12, 270, 492, "水分子", 25)
    if i == 4:
        temp = heat(u)
        rect(215, 234, 253, 246, B, 0, 26)
        rect(215, 234, 253, 246, "169998", 1.3, 26)
        txt(341, 274, "罐壁温度", 21, T)
        txt(341, 343, f"{temp}°C", 64, snow12 if temp < 18 else "ff9656", "arialbd")
        for j in range(23):
            rect(246 + 8.6 * j, 394, 6, 17, T if j < temp * 23 / 27 else "0e446a", 0, 2)
        seg(374, 390, 374, 416, A, 2)
        txt(341, 442, "露点 18°C（示例）", 20, A)
    if i in (4, 5):
        q = ease((u - 0.45) * 2.86) if i == 4 else 1
        for x, r in [(85, 11), (128, 22), (177, 10), (383, 26), (458, 14)]:
            droplet(12, x, 538 - r * q, r * q)
        push(0, 538)

        def cap(pos, r):
            droplet(12, pos, -r, r)
            for j in (0, 1):
                refine_first.arc(
                    g,
                    pos,
                    -r,
                    r * (0.64 + 0.1 * j),
                    r * (0.64 + 0.1 * j),
                    -59 + 14 * sin(4 * t),
                    54,
                    0xBFF6FFEC,
                    1.5,
                )

        with joining(g, 12, u if i == 5 else 0, 0.66, 270, 0, 36, 56, True):
            refine_first.fuse(g, cap, q, u if i == 5 else 0, 0.66, 270, 56, 11, 36, horizontal=True)
        pop()
        if i == 5:
            for j in range(3):
                f = (t * 0.81 + j / 3) % 1
                y = 293 + 142 * f
                atom(12, 241 + 28 * j, y, 0.55 - 0.21 * f, t * 26)
            tag(12, 279, 248, "水蒸气", 27)
            tag(12, 362, 383, "小水滴" if u < 0.66 else "汇合", 23)
    tag(12, 270, 742, "舱内观察   ·   罐壁剖面", 20)


# 13: painted high-desert sunset and the town's inquisitive fox.
def cactus(x, y, z, k, a=0):
    push(x, y, z, a)
    seg(0, 5, 0, -155, k, 23)
    shape([(-8, -65), (-47, -60, -47, -90), (-47, -116)], k, 18)
    shape([(0, -94), (35, -88, 35, -117), (35, -142)], k, 16)
    seg(8, -148, 8, -15, "a24834", 3)
    for j in range(4):
        seg(-50, -108 + 6 * j, -57, -112 + j * 6, k, 1.5)
    pop()


def crag(x, y, z, k, h):
    push(x, y, z)
    shape(
        [
            (-142, 4),
            (-104, -22),
            (-66, -83),
            (-61, -102),
            (-57, -171),
            (-45, -176),
            (-41, -196),
            (27, -193),
            (39, -162),
            (54, -157),
            (56, -91),
            (79, -51),
            (84, -39),
            (129, -14),
            (151, 5),
        ],
        k,
    )
    shape(
        [
            (-103, -24),
            (-56, -96),
            (-46, -169),
            (-36, -190),
            (14, -189),
            (10, -123),
            (4, -175),
            (-13, -173),
            (-31, -91),
            (-42, -76),
            (-48, -59),
        ],
        h,
    )
    shape([(-68, -33), (-20, -91), (2, -94), (-36, -64)], h)
    shape([(23, -178), (29, -96), (40, -67), (22, -83)], h)
    for j in range(4):
        seg(-36 + j * 6, -159, -41 + j * 5, -92, k, 1.1)
    pop()


def plank(x, y, w, h):
    rect(x, y, w, h, "682831")
    rect(x, y, w, h - 4, "af4c27", 0, 3)
    seg(x + 3, y + 2, w + x - 3, y + 2, "ee8442", 1.3)
    for j in range(5):
        d = (j * 43) % int(w * 0.75)
        y1 = y + 5 + j * (h - 10) / 5
        shape([(x + d, y1), (x + d + 18, y1 + 3, x + d + 0.24 * w, y1)], "853427", 0.75)


def mesa():
    rng = Random(831)
    g.drawRect(
        s.Rect.MakeXYWH(0, 0, 540, 960),
        gradient(0, 0, 0, 650, "6b2637 d24b2b fa6f26 ffb938 ff9b27 f24e25"),
    )
    C(354, 401, 166, "ffaa2d")
    C(354, 401, 156, "ffe997")
    for j in range(16):
        y = rng.uniform(198, 440)
        x = rng.uniform(-40, 435)
        shape(
            [
                (x, y),
                (x + 60, y - 13),
                (x + 107, y - 13),
                (x + 120, y - 6),
                (x + 163, y - 7),
                (x + 224, y),
            ],
            "f7aa44",
        )
    for j in range(4):
        rect(24, 392 + j * 24, 497, j + 1, "fcab33")
    shape(
        [
            (0, 440),
            (48, 406),
            (105, 424),
            (177, 398),
            (244, 400),
            (259, 383),
            (298, 408),
            (360, 406),
            (432, 384),
            (505, 370),
            (540, 351),
            (540, 720),
            (0, 720),
        ],
        "e47435",
    )
    crag(184, 480, 0.64, "c95931", "ff9a3b")
    crag(373, 486, 0.44, "c95931", "ff9a3b")
    crag(415, 479, 0.36, "b9462b", "fd9135")
    crag(58, 487, 1.03, "a73727", "e85c27")
    crag(531, 485, 0.67, "a73727", "e85c27")
    shape([(0, 428), (126, 477), (231, 470), (540, 498), (540, 741), (0, 741)], "ae3521")
    shape([(0, 500), (540, 437), (540, 725), (0, 725)], "f19143")
    shape(
        [(119, 490), (266, 522), (144, 580), (310, 622), (305, 642), (36, 603), (49, 573), (183, 532)],
        "c44328",
    )
    for i in range(65):
        x = rng.uniform(-12, 539)
        y = rng.uniform(499, 626)
        seg(x, y, x + rng.uniform(4, 50), y - 1, "bf4930", rng.uniform(0.4, 2.2))
    shape(
        [
            (0, 604),
            (54, 602),
            (99, 568),
            (166, 597),
            (286, 614),
            (396, 560),
            (540, 531),
            (540, 688),
            (0, 690),
        ],
        "652432",
    )
    for i in range(10):
        cactus(34 + 56 * i, 554 + i % 4 * 7, 0.09 + i % 3 * 0.11, "6c2425", 18 * sin(i))
    cactus(52, 601, 1.22, V, -8)
    cactus(492, 575, 1.37, V, 8)
    rect(0, 619, 540, 341, V)
    for i in range(4):
        plank(-18, 620 + i * 38, 568, 37)
    for i in range(115):
        y = rng.randrange(625, 768)
        x = rng.uniform(0, 480)
        seg(x, y, x + rng.uniform(4, 40), y, "cc6229", 1.35)
    # Rough timber frame at both sides and a patterned saddle blanket.
    for x in [0, 522]:
        rect(x, 0, 18, 621, V)
        seg(x + 9, 0, x + 9, 620, "954329", 3)
    for y in (766, 870):
        for j in range(28):
            x = j * 21
            shape([(x, y), (x + 10, y - 6), (x + 20, y), (x + 10, y + 6)], "ba462a")
            C(x + 10, y, 2, A)
        seg(0, y + 11, 540, y + 11, "bc7036", 1.5)
    for x in (92, 450):
        star(x, 913, 12, A, 5, 0.47, -pi / 2)
    txt(270, 913, "S U N D O W N     S O D A", 16, A, "georgiab")
    for j in range(24):
        xx = j * 23
        shape([(xx, 0), (xx + 11, 29), (xx + 22, 0)], "762931")
        shape([(xx, 0), (xx + 11, 15), (xx + 22, 0)], A)


def fox(x, y, z, t, gl=False, u=0):
    push(x, y, z, 3.5 * sin(t * 1.8))
    # Jacket and knotted kerchief.
    shape([(-103, 171), (-96, 110), (-50, 69), (51, 69), (96, 114), (103, 171)], V)
    shape([(-86, 144), (-42, 104), (50, 91), (84, 147), (89, 165), (-89, 162)], "95412a")
    shape([(-82, 104), (-56, 86), (54, 76), (81, 103), (9, 157)], "ca2e22")
    shape([(-27, 127), (-71, 110), (-106, 142), (-77, 139), (-110, 169), (-51, 162)], "da3928")
    shape([(-67, 110), (5, 141), (58, 112)], A, 2.3)
    for j in [-1, 1]:
        star(j * 35, 118, 6, "ffe9aa", 5, 0.49, -pi / 2)
    # Broad hat, ears and cheek tufts.
    E(0, -44, 151, 42, V)
    shape(
        [
            (-114, 53),
            (-91, 17),
            (-91, -101),
            (-21, -52),
            (26, -52),
            (96, -109),
            (90, 19),
            (113, 51),
            (92, 50),
            (100, 72),
            (22, 101),
            (0, 101),
            (-96, 72),
            (-89, 56),
        ],
        V,
    )
    shape(
        [
            (-101, 47),
            (-79, 7),
            (-80, -86),
            (-14, -32),
            (16, -30),
            (86, -92),
            (83, 15),
            (104, 46),
            (78, 45),
            (94, 65),
            (0, 98),
            (-89, 65),
            (-73, 47),
        ],
        "e36a2a",
    )
    for k in [-1, 1]:
        push(0, 0)
        g.scale(k, 1)
        shape([(55, -31), (80, -79), (73, -20)], "8a2521")
        shape(
            [(6, 63), (44, 26), (83, 22), (72, 44), (101, 42), (82, 55), (91, 64), (3, 96), (-21, 71)],
            "ffe4ad",
        )
        shape([(18, 1), (34, -10, 53, -6)], V, 5)
        E(37, 15, 10, 15 - 11 * ease((sin(t * 6.7) - 0.89) * 9), V)
        C(34, 10, 3, W)
        pop()
    E(0, 64, 34, 19, "fff6d9")
    shape([(-13, 49), (0, 42, 14, 49), (8, 63, -1, 65), (-11, 61)], V)
    shape([(-13, 70), (-6, 76, 0, 66), (6, 74, 13, 68)], V, 2)
    if gl:
        seg(-12, 14, 12, 14, V, 5)
        for k in [-1, 1]:
            C(39 * k, 15, 34, V, 5)
            C(39 * k, 15, 31, A, 1)
            fog(13, 39 * k, 15, 30, u)
    push(-6, -41, 1, -4)
    shape([(-79, 0), (-59, -99), (-31, -117), (6, -101), (38, -117), (61, -98), (76, -1)], V)
    shape([(-72, 0), (-51, -95), (-29, -107), (6, -92), (37, -107), (54, -92), (70, -1)], "ae532b")
    shape(
        [(-47, -94), (-31, -108), (6, -92), (38, -107), (32, -94), (3, -82), (-35, -98), (-49, -58)],
        "f7a342",
    )
    shape([(-68, -35), (64, -35), (78, -3), (-76, -3)], V)
    for k in range(7):
        C(-51 + 17 * k, -23, 3, A)
    shape(
        [
            (-158, -32),
            (-131, -12, -79, -19),
            (106, -17),
            (149, -32),
            (142, -1, 67, 17),
            (1, 23),
            (-120, 19, -158, -32),
        ],
        V,
    )
    shape(
        [(-145, -24), (-107, -7, -73, -12), (83, -10), (135, -25), (88, 0, 16, 3), (-106, 11, -145, -24)],
        "f4a947",
    )
    star(3, -20, 21, A, 6, 0.52)
    C(3, -20, 7, V)
    pop()
    pop()


def title13(i):
    for j in range(2):
        seg(116 + 280 * j, 0, 116 + 280 * j, 85, V, 5)
    push(270, 131, 1, -1.5 * cos(i + 2))
    rect(-218, -76, 436, 152, V, 0, 9)
    for j in range(3):
        plank(-210, -68 + j * 46, 420, 46)
    for x in [-192, 192]:
        C(x, -51, 6, V)
        C(x - 1, -53, 2, A)
        C(x, 49, 6, V)
        C(x - 1, 47, 2, A)
        star(x, 1, 19, A, 6, 0.47)
    top = [
        "冰汽水也会",
        "沙漠酒馆",
        "线索就在",
        "放大观察",
        "临界温度",
        "罐壁外侧",
        "牛仔的眼镜",
        "水珠来自",
    ][i]
    h = ["冒汗？", "哪罐湿？", "罐壁上", "水蒸气", "露 点", "凝 结", "起雾了", "空气！"][i]
    txt(0, -45, top, 30, "fff0cf", "msyhbd", V, 3)
    txt(0, 23, h, 69, "72212b", "msyhbd", V, 8)
    txt(0, 18, h, 69, "ffe084", "msyhbd", V, 4)
    pop()


def cowboy_wind(t):
    for j in range(5):
        x = 86 + j * 63 + 38 * sin(t * 0.54 + j)
        y = 252 + j % 2 * 34 + 8 * cos(t * 1.9 + j)
        b = 5 * cos(t * 3.55 + j)
        shape([(x - 13, y - b), (x - 5, y - 5, x, y + 2), (x + 4, y - 5, x + 12, y - b)], V, 2)
    for j in range(13):
        x = (j * 117 + t * 90) % 580 - 32
        y = 494 + 62 * cos(j * 8)
        seg(x, y, x + 20 + j * 2, y - 2, "ffe080", 1.29)


def canyon(i, u, t):
    cowboy_wind(t)
    if i in (0, 7):
        r = ease(u if i == 0 else 1 - u)
        fox(141, 484, 0.964, t)
        E(340, 684, 162, 19, "70222a")
        E(352, 681, 112, 14, V)
        can(13, 349, 472, 1.007 + r * 0.047, t, 1, -4 + 3 * r)
        # Saloon counter badge
        push(110, 687, 0.96, 7)
        star(0, 0, 53, V, 6, 0.55)
        star(0, 0, 48, A, 6, 0.55)
        for j in range(6):
            C(cos(j * pi / 3) * 44, sin(j * pi / 3) * 44, 5, A)
        C(0, 0, 24, V)
        C(0, 0, 21, A, 1)
        txt(0, 0, "S", 25, A, "georgiab")
        pop()
    elif i == 1:
        for j, x in enumerate([146, 395]):
            E(x, 657, 113, 16, V)
            can(
                13,
                x,
                478 + 43 * (1 - ease(u * 7 - 0.7 * j)),
                0.828,
                t,
                ease((u - 0.17) * 1.51) if j else 0,
            )
            push(x, 709, 1, [5, -4][j])
            rect(-78, -29, 156, 58, V)
            rect(-72, -23, 144, 46, "ffe1a2")
            txt(0, 0, ["常温", "冰镇"][j], 30, V)
            pop()
    elif i == 2:
        clip(0, 207, 540, 542)
        q = ease(u * 0.98)
        z = 1 + 3.22 * q
        can(13, 321 - 51 * q - 73 * q * z, 485, z, t, 1)
        x = 321 - 51 * q + 73 * z * (1 - q)
        droplet(13, x, 482, 19 * z)
        for j in range(24):
            push(x, 482, 1, t * 33 + 15 * j)
            seg(113, 0, 129 if j % 2 else 141, 0, "fff0b3", 4 if not j % 2 else 2)
            pop()
        pop()
    elif i == 6:
        fox(265, 495 + 8 * sin(t * 2), 1.78, t, True, u)
        rect(39, 690, 462, 49, V, 0, 14)
        tag(13, 270, 714, "冷镜片遇到暖湿空气", 26)
    else:
        wanted(i, u, t)
    title13(i)


def wanted(i, u, t):
    # A torn-edge letterpress illustration pinned to saloon timber.
    r = Random(451)
    push(270, 483, 1, -2 + 1.7 * sin(t * 0.78))
    outline = [(j * 14 - 210, -254 + r.uniform(-7, 7)) for j in range(31)]
    outline.extend([(211 + r.uniform(-5, 5), j * 20 - 250) for j in range(26)])
    outline.extend([(210 - j * 14, 255 + r.uniform(-7, 7)) for j in range(31)])
    outline.extend([(-206 + r.uniform(-6, 6), 250 - j * 20) for j in range(26)])
    shape([(x + 8, y + 7) for x, y in outline], "7b2e29")
    shape(outline, "f6ce85")
    for j in range(132):
        C(r.uniform(-206, 206), r.uniform(-251, 252), r.random() * 2, "c88851")
    for j in range(2):
        rect(-192 + j * 4, -236 + j * 4, 384 - j * 8, 472 - j * 8, V, 1.2)
    for x in (-178, 178):
        C(x, -224, 7, V)
        C(x - 2, -226, 2, W)
        star(x, 222, 8, V, 5, 0.49, -pi / 2)
    txt(0, -205, "W A N T E D", 27, V, "georgiab")
    for x in (-149, 149):
        star(x, -204, 13, V, 5, 0.48, -pi / 2)
    rect(-176, -179, 352, 353, "e7ac5c")
    rect(-176, -179, 73, 353, "af3e21")
    for k in range(26):
        C(-169 + ((51 * k) % 59), -168 + ((151 * k - 32 * t) % 326), 3 + k % 5, "ed9545", 1)
    rect(-103, -179, 19, 353, V)
    for k in range(22):
        seg(-101, -163 + 15 * k, -87, -172 + 15 * k, "f4c065", 0.9)
    rect(-176, -179, 352, 353, V, 2)
    txt(-137, -146, "汽水", 21, W, "msyhbd", V, 3)
    txt(71, -145, "罐外空气", 21, V)
    for j in range(12):
        xx = -56 + (79 * j - 17 * t) % 204
        yy = -95 + ((j * 57 + 17 * t) % 226)
        if (
            (i == 4 and xx > -18)
            or (i == 3 and (-5 < xx < 121 or yy > 70))
            or (i == 5 and 0 < xx < 139 and abs(yy) > 41)
        ):
            continue
        atom(13, xx, yy, 0.32, t * 53 + j * 37)
    if i == 3:
        with closeup(g, 13, t, 47, -11, 91):
            atom(13, 47, -22, 1.58 + 0.16 * sin(t * 3), 15 * sin(2 * t))
        C(47, -11, 95, V, 1)
        txt(47, 120, "水分子", 26, V)
        seg(-93, 62, -66, 90, V, 2)
        txt(-45, 101, "罐壁", 16, V)
    if i == 4:
        temp = heat(u)
        rect(-15, -103, 173, 220, "fff2be")
        rect(-15, -103, 173, 220, V, 2)
        txt(72, -72, "罐壁温度", 22, V)
        txt(72, -16, f"{temp}°C", 47, "ba3523" if temp >= 18 else "115f66", "georgiab")
        seg(1, 24, 142, 24, V, 2)
        seg(1, 24, 1 + 5 * temp, 24, "ba3523", 6)
        seg(91, 17, 91, 32, V, 1.8)
        txt(72, 59, "露点 18°C", 22, V)
        txt(72, 91, "示例", 17, V)
    if i in (4, 5):
        film_drops(13, i, u, t, -83, 0, 0.75)
    if i == 5:
        txt(72, -70, "水蒸气", 23, V)
        txt(72, 71, "小水滴" if u < 0.63 else "汇成大滴", 23, V)
    txt(0, 205, ["", "", "", "空气中的水", "低于露点", "水汽凝结成珠"][i], 23, V)
    pop()
