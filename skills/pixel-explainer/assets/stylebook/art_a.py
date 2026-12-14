"""Fizzy pop, ink scroll and chalkboard. Original vector art in 540 x 960 units."""

from functools import lru_cache
from math import sin, cos, pi, tau, sqrt
from random import Random
import os
import skia as sk
from PIL import Image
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
EN_LABELS = {
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "罐壁": "Wall",
    "汽水": "Soda",
    "罐外空气": "Air outside",
    "水分子": "Water molecule",
    "水蒸气": "Vapor",
    "凝结": "Liquid",
    "小水滴": "Droplets",
    "合成大水滴": "Bigger drop",
    "罐壁温度": "Surface",
    "露点  18°C": "Dew point 18°C",
    "露点 18°C": "Dew point 18°C",
    "举例": "Example",
    "示例": "Example",
    "冷镜片遇到暖湿空气": "Cold lenses + humid air",
}
EN_TITLES = [
    "Why do cans sweat?",
    "Which gets wet?",
    "Look closer",
    "Water in the air",
    "The dew point",
    "Drops form",
    "Foggy glasses",
    "Water from air",
]


K = "171324"
W = "fffdf1"
Y = "fff020"
R = "ff273e"
B = "14dbff"
U = "0083e7"
T = "133b42"
P = "f7f1df"
J = "b73523"
D = "143b38"
C = "e8f3e0"
G = "ffdc70"
H = "7ce5db"


@lru_cache(None)
def color(c):
    return int(("ff" if len(c) == 6 else "") + c, 16)


def alpha(c, a):
    return ("%02x" % max(0, min(255, round(255 * a)))) + c[-6:]


@lru_cache(512)
def brush(c, w=0):
    p = sk.Paint(Color=color(c), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def circle(x, y, r, c, w=0):
    if r > 0:
        A.drawCircle(x, y, r, brush(c, w))


def oval(x, y, w, h, c, s=0):
    A.drawOval(sk.Rect.MakeXYWH(x - w, y - h, 2 * w, 2 * h), brush(c, s))


def box(x, y, w, h, c, b=0, r=0):
    A.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, brush(c, b))


def line(x, y, x1, y1, c, w=1):
    A.drawLine(x, y, x1, y1, brush(c, w))


def shape(pts, c, w=0, closed=True):
    p = sk.Path().moveTo(*pts[0])
    for pt in pts[1:]:
        if len(pt) == 2:
            p.lineTo(*pt)
        elif len(pt) == 4:
            p.quadTo(*pt)
        else:
            p.cubicTo(*pt)
    if closed:
        p.close()
    A.drawPath(p, brush(c, w))
    return p


def stroke(pts, c, w=1):
    return shape(pts, c, w, False)


def star(x, y, r, c, n=4, k=0.25, s=0):
    pts = [
        (
            x + cos(i * pi / n) * r * (1 if i % 2 == 0 else k),
            y + sin(i * pi / n) * r * (1 if i % 2 == 0 else k),
        )
        for i in range(n * 2)
    ]
    shape(pts, c, s)


def sat(x):
    return max(0, min(1, x))


def ease(x):
    x = sat(x)
    return x * x * (3 - 2 * x)


def push(x, y, z=1, a=0):
    A.save()
    A.translate(x, y)
    A.rotate(a)
    A.scale(z, z)


def pop():
    A.restore()


@lru_cache(None)
def face(name):
    return sk.Typeface.MakeFromFile(font_path(name))


def txt(x, y, text, size, c, outline=None, w=0, font="msyhbd.ttc", maxw=0):
    if EN:
        text = EN_LABELS.get(text, text)
        if font == "simkai.ttf":
            font = "georgia.ttf"
        if text == "Dew point 18°C":
            maxw = 167 if font == "msyhbd.ttc" else 220
        if text == "Cold lenses + humid air":
            maxw = 418
    f = sk.Font(face(font), size)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    width = f.measureText(text)
    if maxw and width > maxw:
        size *= maxw / width
        f.setSize(size)
        width = f.measureText(text)
    met = f.getMetrics()
    y -= (met.fAscent + met.fDescent) * 0.5
    if outline:
        A.drawString(text, x - width / 2, y, f, brush(outline, w))
    A.drawString(text, x - width / 2, y, f, brush(c))


def kai(x, y, text, size, c=T, w=0):
    txt(x, y, text, size, c, c if w else None, w, "simkai.ttf")


def vert(x, y, text, size, c=T, w=0):
    for j, ch in enumerate(text):
        kai(x, y + j * size * 1.06, ch, size, c, w)


def canvas():
    global A
    s = sk.Surface(1080, 1920, sk.ColorType.kN32_ColorType)
    s.getCanvas().clear(0)
    A = s.getCanvas()
    A.scale(2, 2)
    return s


def picture(fun, *args):
    global A
    old = A
    s = canvas()
    fun(*args)
    result = s.makeImageSnapshot()
    A = old
    return result


def paste(img, x=0, y=0):
    A.drawImageRect(img, sk.Rect.MakeXYWH(x, y, 540, 960))


@lru_cache(3)
def texture(n):
    rng = np.random.default_rng(719)
    data = np.zeros((1920, 1080, 4), dtype="uint8")
    data[:, :, :3] = [([32, 18, 35], [119, 87, 55], [14, 41, 36])[n - 1]]
    a = rng.normal(0, 1, (1920, 1080))
    if n == 2:
        a += np.repeat(np.repeat(rng.standard_normal((480, 270)), 4, 0), 4, 1) * 0.32
    data[:, :, 3] = np.clip((a + 0.5) * [5, 12, 79][n - 1], 0, 244).astype("u1")
    return Image.fromarray(data[:, :, 3].copy())


def halftone(x, y, w, h, step, r, c):
    p = sk.Path()
    for j in range(round(h / step)):
        for i in range(round(w / step)):
            p.addCircle(x + step * (i + 0.5 * (j % 2)), y + step * j, r)
    A.drawPath(p, brush(c))


def burst(x, y, w, h, n, c, edge=None, b=5):
    rr = Random(87)
    pts = []
    for j in range(n * 2):
        a = j * pi / n
        f = rr.uniform(0.63, 0.79) if j % 2 else rr.uniform(0.93, 1.17)
        pts.append((x + cos(a) * w * f, y + sin(a) * h * f))
    shape(pts, c)
    if edge:
        shape(pts, edge, b)


def popbg(idx):
    box(0, 0, 540, 960, "ffbc0c" if idx in (0, 7) else "ff3960")
    for i in range(29):
        a = i * tau / 29
        shape(
            [
                (270, 463),
                (270 + 1050 * cos(a), 463 + 1050 * sin(a)),
                (270 + 1050 * cos(a + 0.10), 463 + 1050 * sin(a + 0.10)),
            ],
            Y if idx in (0, 7) else "ff7850",
        )
    halftone(-5, 0, 564, 969, 8, 1.7, "42c23c25")
    if idx in (0, 7):
        burst(277, 484, 265, 305, 19, K, K, 11)
        burst(271, 470, 264, 305, 19, B, K, 6)
        burst(272, 473, 200, 237, 13, W)
    if idx == 1:
        cut = shape([(310, 0), (540, 0), (540, 960), (190, 960)], B)
        shape([(299, 0), (321, 0), (203, 960), (181, 960)], K)
        halftone(338, 0, 218, 964, 9, 2.2, "591059ad")
    if idx == 6:
        burst(268, 474, 302, 208, 18, Y, K)
    for x, y, r in [
        (7, 750, 77),
        (40, 822, 120),
        (112, 902, 169),
        (214, 932, 130),
        (359, 889, 176),
        (495, 820, 122),
        (563, 751, 87),
    ]:
        circle(x, y, r, K)
    for x, y, r in [
        (7, 750, 77),
        (40, 822, 120),
        (112, 902, 169),
        (214, 932, 130),
        (359, 889, 176),
        (495, 820, 122),
        (563, 751, 87),
    ]:
        circle(x, y, r - 6, W)
    halftone(0, 874, 552, 90, 8, 2, "448b5180")


def mountain(cx, y, w, h, c, seed):
    rng = Random(seed)
    pts = []
    for j in range(101):
        u = j / 100
        k = sin(u * pi) ** 0.8 * (1 + 0.09 * sin(u * 18) + 0.042 * sin(59 * u) + 0.016 * rng.random())
        pts.append((cx + w * (u - 0.5), y - k * h))
    pts += [(cx + w * 0.5, y + 9), (cx - w * 0.5, y + 9)]
    shape(pts, c)
    for _ in range(38):
        j = rng.randint(11, 89)
        x, v = pts[j]
        shape(
            [
                (x, v),
                (x + w * 0.03, v + h * 0.16),
                (x + w * 0.019, v + h * 0.33),
                (x + w * 0.01, v + h * 0.16),
            ],
            "0d153f45",
        )


def bamboo(x, y, z, a):
    push(x, y, z, a)
    stroke([(0, 0), (19, 43, 69, 90, 134, 100)], T, 3)
    for i, j in [(19, 37), (42, 58), (87, 85), (117, 96)]:
        for k in range(3):
            push(i, j, 1, -36 + k * 39 + i % 18)
            shape([(0, 0), (19, 22, 18, 47, 6, 77), (8, 47, -6, 28, 0, 0)], "bc204747")
            pop()
    pop()


def washbg(idx):
    box(0, 0, 540, 960, P)
    circle(371, 224, 96, "e85b3d")
    for i in range(10):
        line(271, 228 + i * 10, 465, 228 + i * 10, "59f7f1df", 1 + i * 0.3)
    for j, (x, y, w, h, c) in enumerate(
        [
            (498, 536, 525, 274, "1c366969"),
            (178, 507, 644, 167, "17366969"),
            (338, 521, 585, 200, "25306869"),
            (460, 562, 341, 208, "35306869"),
            (76, 531, 423, 112, "4024666a"),
            (2, 612, 313, 117, "80265354"),
            (537, 604, 253, 130, "8a215658"),
        ]
    ):
        mountain(x, y, w, h, c, j + 81)
    for i in range(23):
        y = 510 + i * 6
        box(0, y, 540, 6, alpha(P, 0.25 + 0.013 * i))
    rng = Random(124)
    for _ in range(180):
        x = rng.uniform(-40, 579)
        y = rng.uniform(569, 740)
        oval(x, y, rng.uniform(3, 68), rng.uniform(0.2, 1.5), "212d7979")
    for j in range(7):
        mountain(-12 + j * 8, 919 + j * 3, 393 - j * 16, 132 - j * 10, "2b294d4d", j + 12)
    bamboo(544, -64, 0.91, 69)
    bamboo(470, -69, 0.74, 38)
    bamboo(33, 980, 1.4, -122)


def blackbg(idx):
    box(0, 0, 540, 960, "163a38")
    rng = Random(4781)
    for j in range(125):
        x, y = rng.uniform(0, 540), rng.uniform(0, 960)
        line(
            x,
            y,
            x + rng.uniform(-285, 285),
            y + rng.uniform(-41, 41),
            rng.choice(["05ffffff", "09193028", "07000000"]),
            rng.uniform(9, 83),
        )
    for j in range(1200):
        x, y = rng.uniform(0, 540), rng.uniform(0, 960)
        line(x, y, x + rng.random() * 91, y + rng.random() * 9, "0b9cb9b1", rng.random() * 1.3)
    for j in range(94):
        line(0, 907 + j * 0.5, 540, 904 + j * 0.5, rng.choice(["39a46742", "39322219", "39cc9154"]), 4)
    line(0, 899, 540, 899, "82222114", 12)
    for j, (x, c) in enumerate([(28, C), (136, G), (403, H)]):
        push(x, 893, 1, -j)
        box(0, -15, 88, 15, c, 0, 3)
        box(0, -6, 88, 6, "7458524d", 0, 3)
        pop()
    box(256, 868, 116, 27, "a27857", 0, 5)
    box(258, 885, 114, 14, "414950")
    for i in range(8):
        line(260 + i * 4, 884, 305 + i * 4, 871, "2ca68454", 2)
    if idx in (0, 7, 2):
        push(110, 348, 1, -19)
        txt(0, 0, "H₂O", 33, "99cfead3", font="msyh.ttc")
        pop()
        push(436, 626, 1, 14)
        txt(0, 0, "T < Td", 23, "91efdea3", font="comic.ttf")
        pop()
        for j in range(17):
            x = rng.choice([rng.randint(18, 112), rng.randint(447, 518)])
            y = rng.randint(238, 714)
            circle(x, y, rng.uniform(3, 13), "8993ccbd", 1.4)


@lru_cache(8)
def bg(n, idx):
    return picture((popbg, washbg, blackbg)[n - 1], idx)


def canbody(n):
    edge = [K, T, C][n - 1]
    c = [R, "f1f4e8", D][n - 1]
    w = [6, 1.6, 3.1][n - 1]
    pts = [
        (-80, -183),
        (-83, -169, -102, -169, -104, -144),
        (-104, 153),
        (-103, 164, -86, 175, -86, 182),
        (-86, 211, 86, 211, 86, 182),
        (104, 163),
        (104, -145),
        (104, -164, 78, -174, 80, -183),
    ]
    if n == 1:
        push(11, 15)
        shape(pts, K, 7)
        pop()
    path = shape(pts, c)
    A.save()
    A.clipPath(path, doAntiAlias=True)
    if n == 1:
        box(64, -201, 41, 421, "c70948")
        halftone(-102, -183, 216, 384, 7.5, 2, "893c1362")
        box(-96, -182, 14, 393, "ccff8f69")
        box(-80, -150, 4, 186, "ffffcc")
        push(0, -8, 1, -13)
        box(-161, -52, 322, 103, K)
        box(-162, -47, 324, 93, W)
        for j in range(4):
            line(-161, -62 - j * 5, 161, -62 - j * 5, Y, 2)
        burst(3, 1, 95, 97, 14, Y, K, 4)
        txt(0, 7, "FIZZ", 95, K, K, 9, "impact.ttf")
        txt(-3, 0, "FIZZ", 95, W, K, 7, "impact.ttf")
        pop()
        txt(2, 116, "S O D A", 20, Y, K, 3, "impact.ttf")
        for j in range(3):
            star(-59 + j * 40, -122 - j * 8, 10 - j * 1.5, W)
        stroke([(-106, 150), (0, 182, 106, 150)], Y, 10)
        stroke([(-94, 170), (0, 199, 97, 170)], W, 3)
    if n == 2:
        for i in range(14):
            box(99 - i * 5, -201, 5, 410, alpha("366169", 0.4 * (1 - i / 14) ** 2))
            box(-104 + i * 4, -201, 4, 410, alpha("bfb797", 0.45 * (1 - i / 14) ** 2))
        circle(3, -91, 34, "e45a3c")
        for j in range(6):
            mountain((-1) ** j * 88, 113 + j * 14, 357 - j * 19, 104 - j * 7, "41235c68", 28 + j)
        for j in range(6):
            stroke(
                [(-104, -149 - j * 3), (-35, -132 - j * 3, 52, -130 - j * 3, 104, -149 - j * 3)],
                "91355359",
                1,
            )
            stroke([(-104, 151 + j * 3), (0, 184 + j * 3, 105, 151 + j * 3)], "c429515c", 1)
        if EN:
            txt(-2, -22, "Citrus", 48, T, font="georgiai.ttf", maxw=137)
            box(-38, 18, 76, 27, J, 0, 3)
            txt(0, 31, "S O D A", 14, P, font="georgia.ttf")
        else:
            vert(-9, -43, "橘泉", 63, T, 1)
            box(33, 41, 20, 40, J, 0, 3)
            vert(43, 51, "汽水", 16, P)
        line(-76, -120, -76, 104, "7effffff", 5)
        line(85, -119, 85, 125, "5a3d6162", 1)
        for j in range(6):
            line(-64, 85 + j * 7, 9, 85 + j * 7, "4afcfbde", 1)
    if n == 3:
        for i in range(25):
            line(65, -116 + i * 11, 104, -148 + i * 11, "91b5d0c6", 1.4)
        stroke([(-87, -130), (-90, -35, -85, 91, -85, 126)], C, 2)
        stroke([(-80, -126), (-81, -94, -79, -49, -81, -35)], "8bdef1db", 2)
        stroke([(-106, -153), (-17, -122, 89, -145, 110, -151)], H, 3)
        stroke([(-98, 149), (-35, 163, 67, 162, 99, 146)], H, 3)
        circle(0, -7, 76, G, 3)
        circle(2, -8, 81, G, 1)
        shape([(-7, -68), (24, -69), (2, -19), (36, -21), (-25, 58), (-12, 8), (-39, 10)], G)
        txt(0, 113, "SODA", 31, C, font="comicbd.ttf")
        for x, y, r in [(-47, -96, 8), (3, -117, 4), (59, -95, 6)]:
            circle(x, y, r, C, 2)
    A.restore()
    shape(pts, edge, w)
    if n == 3:
        push(1, -1, 1.018, 0.2)
        shape(pts, "d6d7e7cb", 1.4)
        pop()
    stroke([(-88, 178), (-82, 205, 86, 205, 87, 178)], edge, w * 0.7)
    oval(0, -180, 88, 21, edge, w)
    oval(0, -185, 89, 20, [W, "f5f3e1", D][n - 1])
    oval(0, -185, 89, 20, edge, w * 0.85)
    oval(0, -185, 76, 14, edge, w * 0.44)
    oval(-16, -181, 23, 7, edge, w * 0.45)
    oval(11, -187, 25, 7, edge, w * 0.59)
    oval(22, -187, 9, 3, edge)


@lru_cache(3)
def recorded(n):
    global A
    old = A
    rec = sk.PictureRecorder()
    A = rec.beginRecording(sk.Rect.MakeLTRB(-200, -300, 200, 300))
    canbody(n)
    out = rec.finishRecordingAsPicture()
    A = old
    return out


def bead(n, x, y, r):
    if r < 0.45:
        return
    push(x, y, r / 12)
    if n == 1:
        circle(2, 3, 12, K)
        circle(0, 0, 12, B)
        circle(0, 0, 12, K, 2.3)
        stroke([(-6, 5), (2, 11, 8, 0)], U, 3)
        circle(-4, -4, 4, W)
    if n == 2:
        circle(1, 3, 12, "74204953")
        circle(0, 0, 12, "dbbcdfda")
        circle(0, 0, 12, "9122434c", 1)
        stroke([(-8, -2), (-7, -7, -1, -8)], W, 3)
        circle(4, 6, 2, W)
    if n == 3:
        circle(0, 0, 12, H, 2.2)
        circle(-3, -4, 3, C)
        stroke([(3, 7), (5, 6, 7, 2)], H, 1)
    pop()


@lru_cache(3)
def stamp(n):
    global A
    old = A
    surf = sk.Surface(780, 1380, sk.ColorType.kN32_ColorType)
    A = surf.getCanvas()
    A.translate(390, 690)
    A.scale(3, 3)
    canbody(n)
    A = old
    return surf.makeImageSnapshot()


def can(n, x, y, z, a, t, wet):
    push(x, y, z, a)
    A.drawImageRect(
        stamp(n), sk.Rect.MakeXYWH(-130, -230, 260, 460), sk.SamplingOptions(sk.FilterMode.kLinear)
    )
    refine_first.finish(A, n, t, wet)
    rng = Random(291)
    for i in range(39):
        xx, yy = rng.uniform(-96, 96), rng.uniform(-146, 158)
        r = rng.uniform(3.5, 11)
        p = ease((wet - rng.random() * 0.72) * 4)
        if abs(xx) < 73 and abs(yy) < 82:
            continue
        if 64 < xx < 94 and yy > 0:
            continue
        bead(n, xx, yy, r * p)
    q = (t + 0.56) % 3 / 3
    p = ease((q - 0.23) * 1.4)
    yy = -72 + 244 * p
    for cy in (-16, 64, 111):
        if cy > yy + 6:
            bead(n, 83, cy, 7 * wet)
    if wet:
        bead(n, 83, yy, (12 + 5 * p) * wet * min(1, q * 15, (1 - q) * 19))
        for j, (xx, yy) in enumerate([(-82, -84), (83, -109), (-67, 90), (45, 134)]):
            bead(n, xx, yy, (9 + j % 2 * 4) * wet)
            star(xx - 6, yy - 6, (0.5 + sin(t * 4 + j * 12) * 0.47) ** 6 * 22 * wet, W)
    opening(A, n, t)
    pop()


def heading(n, idx, t):
    names = (
        EN_TITLES
        if EN
        else [
            "冰汽水也会冒汗？",
            "哪一罐会湿？",
            "放大看罐壁",
            "空气里藏着水",
            "关键是露点",
            "水蒸气凝结了",
            "眼镜起雾也一样",
            "水珠来自空气",
        ]
    )
    if n == 1:
        push(269, 124 if EN and idx == 0 else 136, 1, -5 + sin(t * 2) * 1.6)
        if idx == 0:
            for k, word in enumerate(["WHY DO CANS", "SWEAT?"] if EN else ["冰汽水", "也会冒汗？"]):
                y = -43 + k * 88
                face = "impact.ttf" if EN else "msyhbd.ttc"
                size = 88 if EN and k else 84
                txt(4, y + 8, word, size, K, K, 17, face, 453)
                txt(0, y, word, size, W if not k else Y, K, 11, face, 453)
        else:
            title = names[idx].upper() if EN else names[idx]
            face = "impact.ttf" if EN else "msyhbd.ttc"
            txt(4, 9, title, 73, K, K, 15, face, 462)
            txt(0, 0, title, 73, W, K, 10, face, 462)
        pop()
    if n == 2:
        if EN:
            if idx in (0, 7):
                lines = ["Why do", "cans", "sweat?"] if not idx else ["Water", "from", "the air"]
                for j, line_text in enumerate(lines):
                    txt(114, 100 + 52 * j, line_text, 48, T, font="georgiai.ttf", maxw=162)
                box(91, 250, 46, 32, J, 0, 4)
                txt(114, 266, "H2O", 16, P, font="georgia.ttf")
            else:
                txt(239, 146, names[idx], 52, T, font="georgiai.ttf", maxw=393)
                box(451, 128, 50, 36, J, 0, 4)
                txt(476, 146, "H2O", 16, P, font="georgia.ttf")
        elif idx in [0, 7]:
            vert(138, 104, "冰汽水" if idx == 0 else "水珠", 63, T, 1.7)
            vert(71, 163, "也会冒汗？" if idx == 0 else "来自空气", 45, T, 0.75)
            box(119, 293, 32, 57, J, 0, 4)
            vert(135, 309, "夏日", 21, P)
        else:
            kai(237, 146, names[idx], 52, T, 1)
            box(454, 119, 27, 54, J, 0, 4)
            vert(467, 133, "夏日", 20, P)
    if n == 3:
        push(267, 139, 1, 1.5 * sin(1.65 * t) - 2)
        title = names[idx]
        size = 56 if idx == 0 else 60
        if EN:
            txt(0, 0, title, size, C, font="comicbd.ttf", maxw=440)
        else:
            kai(0, 0, title, size, C, 1.4)
        stroke([(-213, 44), (-78, 35, 51, 41, 212, 34)], G, 3.4)
        stroke([(-82, 54), (63, 42, 187, 45)], G, 1.6)
        pop()


def label(n, x, y, word, size=24):
    if n == 1:
        txt(x, y, word, size, W, K, 5, maxw=194)
    if n == 2:
        txt(x, y, word, size, T, P, 3, "simkai.ttf", 184)
    if n == 3:
        txt(x, y, word, size, G, D, 4, "comicbd.ttf" if EN else "simkai.ttf", 184)


def waterdrop(n, x, y, r, rotation=0):
    c = [B, "aed0cb", D][n - 1]
    edge = [K, T, H][n - 1]
    push(x, y, r / 50, rotation)
    pts = [(0, -66), (12, -35, 47, -6, 46, 15), (47, 73, -48, 73, -46, 15), (-47, -6, -12, -35, 0, -66)]
    shape(pts, c)
    shape(pts, edge, [6, 1.5, 3][n - 1])
    stroke([(-26, 12), (-24, 0, -14, -12)], W, 8)
    if n == 1:
        stroke([(30, 12), (37, 24, 14, 43, 4, 40)], U, 9)
    pop()


def arrow(n, x, y, x2, y2, k=0):
    col = [K, T, G][n - 1]
    w = [5, 1.7, 3][n - 1]
    dx = x2 - (x2 + x) / 2 - k
    dy = y2 - (y2 + y) / 2
    norm = max(0.01, sqrt(dx * dx + dy * dy))
    dx /= norm
    dy /= norm
    stroke([(x, y), ((x + x2) / 2 + k, (y + y2) / 2, x2, y2)], col, w)
    stroke(
        [
            (x2 - 18 * dx + 10 * dy, y2 - 18 * dy - 10 * dx),
            (x2, y2),
            (x2 - 18 * dx - 10 * dy, y2 - 18 * dy + 10 * dx),
        ],
        col,
        w,
    )


def hero(n, t, u, end):
    if n == 1:
        z = 1.12 + 0.059 * sin(t * tau / 3)
        can(n, 269, 478, z, 12 + 5 * cos(t * tau / 3), t, 1)
        for i, (x, y) in enumerate([(59, 356), (455, 537), (91, 633), (460, 279)]):
            push(x, y, 1 + 0.1 * sin(i + t * 6), (-1) ** i * 23)
            star(0, 0, 39, K)
            star(0, 0, 29, W)
            pop()
        for j in range(2):
            push(44 + j * 425, 478 - j * 87, 1, 35 * j - 10)
            pts = [(-12, -43), (18, -48), (5, -7), (27, -15), (-14, 57), (-4, 10), (-29, 19)]
            shape(pts, Y)
            shape(pts, K, 4)
            pop()
    if n == 2:
        for i in range(4):
            z = (i + t * 0.93) % 4 / 4
            oval(307, 709, 100 + 160 * z, 15 + 37 * z, alpha("275759", 0.46 * (1 - z)), 1.2)
        oval(315, 695, 138, 18, "412f5450")
        can(n, 311, 474, 1.1, 0, t, 1)
        for x, y, r in [(162, 656, 41), (207, 679, 34)]:
            circle(x, y, r, "b2ee9734")
            shape(
                [(x, y - r), (x - 23, y - r - 26, x - 56, y - r - 18), (x - 21, y - r - 2, x, y - r)],
                "b5215250",
            )
            stroke([(x, y - r + 2), (x - 2, y - r - 10, x - 16, y - r - 19)], T, 3)
    if n == 3:
        oval(267, 710, 181, 14, "5c8cccb0", 2)
        can(n, 271, 473, 1.05, -8 + 0.9 * sin(t * tau / 3), t, 1)
        for j in range(2):
            push(415 - j * 300, 277 + 355 * j, 1, 182 * j + sin(t * 4) * 5)
            for i in range(4):
                line(12 * i, 0, 12 * i + 9 + i * 5, -21 + i * 9, H, 3)
            pop()
        waterdrop(n, 429, 406 + sin(t * 3) * 15, 39, 24)
        waterdrop(n, 92, 538 + sin(t * 3 + 1) * 20, 27, -16)
        arrow(n, 474, 541, 427, 460, 6 * sin(t * 2))


def pair(n, t, u):
    for i in range(2):
        x = 139 + i * 262
        y = 477 + ([20, -32][i] if n == 1 else 18)
        a = sat((u - i * 0.041) * 7)
        z = 0.85 * (0.74 + 0.26 * ease(a) + 0.081 * sin(pi * a))
        if n == 2:
            oval(x, y + 164, 114, 13, "7525595b", 0.8)
        can(n, x, y, z, ([-6, 9][i] if n == 1 else [0, 0][i]), t, ease((u - 0.24) * 1.66) if i else 0)
        label(n, x, y - 221, "常温" if not i else "冰镇", 36)
        if i and u > 0.4:
            for j in range(3):
                waterdrop(
                    n,
                    x - 77 + 66 * j,
                    y + 206 + 7 * sin(t * 4 + j),
                    16 * ease((u - 0.4) * 6),
                    j * 15 - 13,
                )
    if n == 3:
        for j in range(18):
            line(270, 214 + 30 * j, 270, 230 + 30 * j, H, 1)
    if n == 1:
        push(274, 467, 1, -8)
        txt(0, 0, "VS", 57, Y, K, 8, "impact.ttf")
        pop()


def zoom(n, t, u):
    a = ease(u)
    can(n, 270 - 466 * a, 475, 0.87 + 4.86 * a, (-6 + 4 * a if n != 2 else 0), t, 1)
    x = 343 - 52 * a
    y = 443 + 14 * sin(t * 4)
    r = 81 + 38 * a + 283 * ease((u - 0.78) / 0.22)
    edge = [K, T, G][n - 1]
    line(x - r * 0.72, y + r * 0.72, x - r * 1.65, y + r * 1.65, edge, 32 if n != 2 else 15)
    circle(x, y, r, edge, [17, 6, 8][n - 1])
    circle(x, y, r - 7, W, 2)
    A.save()
    A.clipPath(sk.Path().addCircle(x, y, max(r - 9, 1)), doAntiAlias=True)
    circle(x, y, r, ["fff065", "dbebe1", D][n - 1])
    start = x - 0.31 * r
    box(start - 1000, y - r, 1000, 2 * r, [R, "759296", D][n - 1])
    line(start, y - r, start, y + r, edge, 8)
    for j in range(3):
        rr = r * (0.29 if j == 1 else 0.13)
        bead(n, start + rr * 0.62, y + (j - 1) * r * 0.58, rr)
    pop()


def molecule(n, x, y, r, t):
    c = [U, "278086", D][n - 1]
    edge = [K, T, H][n - 1]
    push(x, y, r / 25, t * 24)
    for dx in [-1, 1]:
        line(dx * 23, 19, 0, 0, edge, [10, 4, 4][n - 1])
    circle(0, 0, 23, c)
    circle(0, 0, 23, edge, [4, 1, 3][n - 1])
    circle(-7, -6, 6, W)
    for dx in [-1, 1]:
        circle(dx * 27, 21, 13, [W, P, D][n - 1])
        circle(dx * 27, 21, 13, edge, [4, 1, 3][n - 1])
    pop()


def fog(n, t, u):
    f = ease((u - 0.06) * 1.66)
    edge = [K, T, C][n - 1]
    y = 460 + 12 * sin(t * 2)
    push(270, y, 1 + 0.05 * sin(t * 4), [-8, 1, 5][n - 1] * cos(t * 2))
    w = [16, 6, 6][n - 1]
    for side in [-1, 1]:
        x = 116 * side
        stroke(
            [
                (side * 206, -44),
                (side * 177, -112),
                (side * 142, -151, side * 103, -125),
                (side * 78, -105),
            ],
            edge,
            w * 0.8,
        )
    stroke([(-43, -17), (0, -45, 43, -17)], edge, w)
    for side in (-1, 1):
        x = 116 * side
        circle(x, 0, 98, "482ab6aa")
        condensate(A, n, side, x, 0, 99 - 0.5 * w, 4 * u)
        circle(x, 0, 99, edge, w)
        if n == 3:
            circle(x - 1, 3, 106, H, 1.4)
        line(x - 61, 10, x - 6, -59, "98ffffff", 8)
        line(x - 42, 18, x + 10, -48, "a6ffffff", 4)
        line(204 * side, -30, 224 * side, -31, edge, w)
        star(x + 47, -75, (1 - f) * 25, W)
    pop()
    label(n, 270, 673, "冷镜片遇到暖湿空气", 28)


def dial(n, temp):
    if n == 1:
        push(391, 454, 1, -4)
        box(-96, -112, 192, 246, K, 0, 9)
        box(-102, -119, 192, 246, W, 0, 9)
        box(-102, -119, 192, 246, K, 5, 9)
        txt(-6, -76, "罐壁温度", 27, K)
        txt(-7, -15, f"{temp}°C", 76, U if temp < 18 else R, K, 3, "impact.ttf")
        line(-87, 36, 74, 36, K, 3)
        txt(-6, 66, "露点  18°C", 24, K)
        txt(-5, 101, "举例", 18, K)
        pop()
    if n == 2:
        y = 395
        x = 195 + temp * 8
        stroke([(177, y), (307, y - 2, 449, y + 2)], T, 2)
        for j in range(7):
            line(195 + j * 40, y - 6, 195 + j * 40, y + 7, T, 1)
        line(339, y + 13, 339, y - 60, J, 2)
        kai(339, 310, "露点 18°C", 26, J)
        kai(340, 270, "示例", 20, T)
        circle(x, y, 9, T)
        line(x, y + 8, x, y + 22, T, 2)
        kai(x, 447, f"Wall {temp}°C" if EN else f"罐壁 {temp}°C", 28, T)
    if n == 3:
        x = 223
        y = 595 - 10 * temp
        box(x - 15, 285, 30, 317, D, 0, 14)
        box(x - 15, 285, 30, 317, C, 3, 14)
        c = H if temp < 18 else "ff8854"
        line(x, 592, x, y, c, 14)
        circle(x, 607, 29, D)
        circle(x, 607, 29, C, 3)
        circle(x, 607, 19, c)
        for j in range(30):
            line(x + 16, 595 - j * 10, x + (27 if j % 5 == 0 else 21), 595 - j * 10, C, 1.2)
        for j in range(15):
            line(190 + j * 20, 415, 199 + j * 20, 415, G, 2)
        kai(384, 319, "罐壁温度", 27, C)
        txt(384, 368, f"{temp}°C", 41, c, font="comicbd.ttf")
        kai(384, 468, "露点 18°C", 30, G, 1)
        kai(384, 505, "举例", 19, C)


def macro(n, idx, u, t):
    wall = [144, 608, 125][n - 1]
    shimmer = ease((u - 0.14) * 1.25) if idx == 4 else int(idx == 5)
    temp = round(26 - 20 * shimmer)
    cond = ease((shimmer - 0.41) * 1.56)
    rng = Random(1789)
    if n == 1:
        box(0, 210, 552, 520, K)
        box(0, 220, 552, 500, "59e6fa")
        halftone(0, 222, 555, 503, 13, 2.6, "41893e95")
        box(0, 220, wall, 500, "ff9d21")
        box(wall - 28, 220, 28, 500, "ededdf")
        for i in range(21):
            line(wall - 28, 226 + i * 24, wall, 210 + i * 24, K, 1.3)
        line(wall, 220, wall, 720, K, 5)
        line(wall - 28, 220, wall - 28, 720, K, 4)
    if n == 2:
        box(0, 205, 540, 520, "72f7f2df")
        box(0, wall, 540, 124, "cbeca453")
        box(0, wall, 540, 26, "bcbfb493")
        line(0, wall, 540, wall, T, 2)
        line(0, wall + 24, 540, wall + 24, T, 1.5)
        for i in range(30):
            line(i * 20, wall, i * 20 - 17, wall + 24, T, 0.8)
    if n == 3:
        line(49, 238, 49, 686, C, 2)
        line(49, 686, wall, 686, C, 2)
        line(49, 238, wall, 238, C, 2)
        for j in range(20):
            line(wall - 17, 260 + j * 21, wall, 239 + j * 21, G, 1.4)
        line(wall, 233, wall, 699, C, 3)
        line(wall - 18, 239, wall - 18, 681, C, 2)
    for j in range(24):
        x = rng.uniform(0, 533)
        y = (j * 44 - t * 29) % 435
        if n == 2:
            circle(x, 649 + y * 0.16, rng.uniform(3, 11), "bcfffedd", 1.4)
        else:
            circle(
                (62 + x % 36 if n == 3 else 10 + x % 95),
                252 + y,
                rng.uniform(2, 9),
                [W, W, G][n - 1],
                1.7,
            )
    for j in range(16):
        y = 262 + j * 28 + sin(t * 2 + j) * 9
        x = 177 + (rng.uniform(0, 354) - t * rng.uniform(14, 55)) % 348
        if n == 2:
            y = 220 + (rng.uniform(0, 384) + t * rng.uniform(4, 25)) % 357
            x = j * 31 + 23 + 12 * cos(t + j * 3)
            if idx == 4 and x > 154 and y < 479:
                continue
            if idx == 3 and 146 < x < 396 and 250 < y < 480:
                continue
        elif idx == 4 and (n == 3 or x > 258):
            continue
        elif idx == 3 and 231 < x < 461 and 300 < y < 586:
            continue
        r = rng.uniform(8, 17)
        if idx == 3:
            if n == 2:
                r *= ease(max(abs(x - 270) - 130, abs(y - 507) - 26) / 22)
                r *= ease(max(abs(x - 104) - 76, abs(y - 301) - 22) / 16)
            else:
                r *= ease(max(abs(x - 334) - 129, abs(y - 573) - 25) / 22)
                r *= ease(max(abs(x - 331) - 100, abs(y - 657) - 23) / 19)
        if idx == 5:
            labels = ((275, 277, 68), (356, 394, 68)) if n == 2 else ((397, 311, 85), (382, 583, 108))
            for tx, ty, width in labels:
                r *= ease(max(abs(x - tx) - width, abs(y - ty) - 23) / 22)
            if n != 2:
                r *= ease((x - wall - 72) / 26)
        if r > 0.5:
            molecule(n, x, y, r, j + t)
    if idx == 3:
        x, y = [(334, 423), (270, 355), (336, 425)][n - 1]
        if n == 1:
            burst(x, y, 130, 120, 16, Y, K, 4)
        if n == 2:
            circle(x, y, 93, "a6f6efdc")
            circle(x, y, 106, T, 1)
        if n == 3:
            circle(x, y, 111, H, 1.5)
            circle(x + 4, y - 4, 115, H, 1)
        with closeup(A, n, t, x, y, (127, 107, 115)[n - 1]):
            molecule(n, x, y, 63 + 4 * sin(t * 4), t * 1.23)
        label(n, x, y + 151, "水分子", 37)
        if n == 2:
            label(n, 104, 301, "罐外空气")
            label(n, 268, 688, "汽水")
            label(n, 68, 573, "罐壁")
        else:
            label(n, 69, 287, "汽水")
            label(n, 79, 624, "罐壁")
            label(n, 331, 657, "罐外空气")
    if idx == 4:
        dial(n, temp)
    if idx == 4 or idx == 5:
        f = u if idx == 5 else 0
        for j, offset in enumerate([24, 82, 122, 372, 432, 463]):
            r = (6 + 6 * (1 + sin(5 * j))) * cond
            if n == 2:
                bead(n, offset, wall - r * 0.95, r)
            else:
                bead(n, wall + r * 0.95, 221 + offset, r)
        for j in range(4):
            r = (t * 0.8 + j * 0.28) % 1
            if n == 2:
                molecule(n, 201 + j * 29, 468 + r * 62, 13 - 7 * r, t + j)
            elif n != 3 or idx != 4:
                molecule(n, wall + 117 - (45 if idx == 5 else 86) * r, 396 + j * 39, 12 - 7 * r, t + j)
        A.save()
        if n == 2:
            A.translate(0, wall)
            A.clipRect(sk.Rect.MakeLTRB(0, -180, 540, 0))
        else:
            A.translate(wall, 220)
            A.clipRect(sk.Rect.MakeLTRB(0, 0, 180, 500))

        def cap(pos, r):
            if n == 2:
                bead(n, pos, -r * 0.81, r)
            else:
                bead(n, r * 0.81, pos, r)

        with joining(A, n, f, 0.64, 249 if n == 2 else 0, 0 if n == 2 else 249, 34, 58, n == 2):
            refine_first.fuse(A, cap, cond, f, 0.64, 249, 58, 12, 34, 0 if n == 2 else 163, n == 2)
        A.restore()
        if idx == 5:
            if n == 2:
                label(n, 275, 277, "水蒸气", 35)
                arrow(n, 239, 321, 223, 477, -43)
                label(n, 356, 394, "凝结", 33)
            else:
                label(n, 397, 311, "水蒸气", 36)
                label(n, 382, 583, "小水滴" if u < 0.64 else "合成大水滴", 28)
                arrow(n, 405, 378, 266 + 11 * cos(t * 5), 473, 27)
                if n == 3:
                    stroke([(307, 612), (343, 603, 457, 606)], H, 2.2)


@lru_cache(8)
def top(n, idx):
    return picture(heading, n, idx, 0)


if __package__:
    from .cooling import cooling
else:
    from cooling import cooling


@cooling
def draw(n, idx, u, t):
    global A
    arr = np.empty((1920, 1080, 4), dtype=np.uint8)
    surf = sk.Surface(arr, sk.ColorType.kN32_ColorType, sk.AlphaType.kPremul_AlphaType)
    A = surf.getCanvas()
    A.scale(2, 2)
    if idx == 7:
        base = 0
    elif idx in (3, 4, 5):
        base = 3
    elif idx == 2:
        base = 0
    else:
        base = idx
    paste(bg(n, base))
    if n == 2:
        for i in range(3):
            x = 218 + 17 * i + 19 * sin(t * tau / 30)
            y = 213 - 16 * i + 4 * cos(t * tau / 3 + i)
            stroke(
                [
                    (x - 9, y - 6 * sin(t * 4)),
                    (x - 4, y - 4, x, y),
                    (x + 4, y - 6, x + 11, y - 5 * cos(t * 4)),
                ],
                T,
                1.6,
            )
    if idx in (0, 7):
        hero(n, t, u, idx == 7)
    elif idx == 1:
        pair(n, t, u)
    elif idx == 2:
        zoom(n, t, u)
    elif idx in (3, 4, 5):
        macro(n, idx, u, t)
    elif idx == 6:
        fog(n, t, u)
    if idx == 2 and n != 1:
        box(0, 0, 540, 218, ["", P, D][n - 1])
    refine_first.scene(A, n, idx, u, t)
    paste(top(n, idx))

    frame = Image.frombytes("RGB", (1080, 1920), arr, "raw", "BGRX")
    if n != 1:
        frame.paste([(32, 18, 35), (119, 87, 55), (14, 41, 36)][n - 1], (0, 0, 1080, 1920), texture(n))
    return frame
