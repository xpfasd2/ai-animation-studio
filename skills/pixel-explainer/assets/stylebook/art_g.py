"""Original hand-animated vector theatre: Bop & the Fizz and the Brass Observatory."""

import os, math
from math import sin, cos, pi, tau, sqrt
from random import Random
from functools import lru_cache as cache
import numpy as np

if __package__:
    from .font_paths import font_path
    from .vapor import closeup
else:
    from font_paths import font_path
    from vapor import closeup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"
_EN = {
    "冰汽水也会冒汗？": "Why do cans sweat?",
    "两罐大对决": "Can vs. Can",
    "拉近一点！": "Zoom in!",
    "看不见的水": "Hidden water",
    "露点到了！": "Dew point!",
    "水珠合奏曲": "Drop duet",
    "眼镜起雾啦": "Foggy lenses",
    "水珠来自空气": "Water from the air",
    "汽水": "Soda",
    "罐外空气": "Outside air",
    "水分子": "Water molecule",
    "罐壁": "Wall",
    "罐壁温度": "Can surface",
    "露点 18°C": "Dew point 18°C",
    "示例": "Example",
    "水蒸气": "Water vapor",
    "小水滴": "Tiny drops",
    "汇成大滴": "Drops merge",
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "冷镜片遇到暖湿空气": "Cold lenses meet warm, humid air",
    "水珠长大": "Drops grow",
    "水珠汇合": "Drops merge",
    "冷镜片 + 暖湿空气": "Cold lenses + warm, humid air",
    "两罐，两种温度": "Two temperatures",
    "放大罐壁": "Surface detail",
    "空气中的水蒸气": "Water vapor in air",
    "低于露点": "Below the dew point",
    "凝结成水珠": "Drops form",
    "镜片起雾": "Foggy lenses",
}


def _lang(value):
    return _EN.get(value, value) if EN else value


_EN_WIDTH = {
    "冷镜片遇到暖湿空气": 417,
    "冷镜片 + 暖湿空气": 380,
    "罐壁温度": 151,
    "露点 18°C": 170,
    "水分子": 191,
    "汇成大滴": 147,
    "水珠汇合": 144,
    "水珠长大": 144,
    "常温": 118,
    "冰镇": 87,
}


def _fit(st, z):
    if EN and st in _EN:
        cap = _EN_WIDTH.get(st, 391)
        st = _lang(st)
        z *= min(1, cap / max(1, font("msyhbd.ttc", z).measureText(st)))
    return st, z


from PIL import Image
import skia as s

# Stage coordinates 540 x 960
K = "20181d"
W = "fff1ce"
R = "e3452a"
Y = "ffbd36"
B = "8ed9d1"
D = "8d2c26"
H = "fffaf0"
U = "283849"
G = "141c24"
V = "26383c"
A = "cf853f"
L = "fee4a2"
M = "744329"
C = "5deada"
T = "146266"


def ease(x):
    a = min(1, max(x, 0))
    return a * a * (3 - 2 * a)


@cache(300)
def color(v):
    return int(("ff" + v if len(v) == 6 else v), 16)


@cache(500)
def ink(v, w=0):
    p = s.Paint(Color=color(v), AntiAlias=True)
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(s.Paint.kRound_Cap)
        p.setStrokeJoin(s.Paint.kRound_Join)
    return p


def fill(c, x, y, w, h, v, r=0, sw=0):
    c.drawRoundRect(s.Rect.MakeXYWH(x, y, w, h), r, r, ink(v, sw))


def oval(c, x, y, a, b, v, w=0):
    c.drawOval(s.Rect.MakeXYWH(x - a, y - b, a * 2, b * 2), ink(v, w))


def dot(c, x, y, a, v, w=0):
    c.drawCircle(x, y, a, ink(v, w))


def line(c, x, y, p, q, v, w=1):
    c.drawLine(x, y, p, q, ink(v, w))


def stroke(c, points, v, w=0, close=False):
    p = s.Path()
    p.moveTo(*points[0])
    for z in points[1:]:
        if len(z) == 2:
            p.lineTo(*z)
        elif len(z) == 4:
            p.quadTo(*z)
        else:
            p.cubicTo(*z)
    if close:
        p.close()
    c.drawPath(p, ink(v, w))


def shape(c, pts, v, w=3, edge=K):
    stroke(c, pts, v, close=True)
    if w:
        stroke(c, pts, edge, w, True)


def trans(c, x, y, z=1, a=0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(z, z)


@cache(50)
def face(name):
    return s.Typeface.MakeFromFile(font_path(name))


@cache(128)
def font(name, z):
    f = s.Font(face(name), z)
    f.setSubpixel(True)
    return f


def text(c, x, y, st, z, p, name="msyhbd.ttc", w=0):
    st, z = _fit(st, z)
    f = font(name, z)
    width = f.measureText(st)
    c.drawString(st, x - width / 2, y, f, ink(p, w))


def star(c, x, y, z, col=Y):
    trans(c, x, y, z)
    pts = [
        (0, -1),
        (0.09, -0.14, 0.84, 0),
        (0.09, 0.13, 0, 1),
        (-0.09, 0.13, -0.84, 0),
        (-0.09, -0.14, 0, -1),
    ]
    stroke(c, pts, col, close=True)
    c.restore()


def note(c, x, y, a, z, p):
    trans(c, x, y, z, a)
    oval(c, 0, 0, 9, 6, p)
    line(c, 8, -1, 8, -32, p, 4)
    stroke(c, [(8, -32), (9, -24, 28, -21, 13, -12)], p, 4)
    c.restore()


@cache(4)
def tooth(n):
    a = np.random.default_rng(n).normal(10, 9, (1920, 1080)).clip(0, 36).astype(np.uint8)
    return Image.fromarray(a)


def glove(c, x, y, a, z=1):
    trans(c, x, y, z, a)
    shape(
        c,
        [
            (-12, 15),
            (-32, 10, -30, -3, -20, -4),
            (-10, -4),
            (-12, -22, -6, -34, 2, -27),
            (6, -22, 6, -13),
            (15, -30, 28, -17, 22, -7),
            (37, -9, 37, 6, 21, 17),
            (11, 24, -10, 23),
        ],
        W,
        3.5,
    )
    fill(c, -14, 14, 30, 10, W, 5)
    fill(c, -14, 14, 30, 10, K, 5, 3.2)
    for k in [0, 1, 2]:
        line(c, -7 + k * 6, 2, -5 + k * 6, 8, K, 2)
    c.restore()


def shoe(c, x, y, z, a):
    trans(c, x, y, z, a)
    shape(
        c,
        [
            (-16, -17),
            (2, -18),
            (9, -11),
            (33, -23, 44, -9, 43, 4),
            (41, 12, 4, 17, -21, 11),
            (-24, -1, -16, -17),
        ],
        Y,
        4,
    )
    stroke(c, [(-22, 4), (5, 13, 41, 1)], K, 3)
    fill(c, -20, -23, 30, 10, W, 4)
    fill(c, -20, -23, 30, 10, K, 4, 3)
    line(c, 13, -9, 9, -4, K, 3)
    line(c, 20, -10, 17, -5, K, 3)
    oval(c, 31, -6, 5, 2, W)
    c.restore()


def water(c, x, y, r, teal=False):
    if r < 0.65:
        return
    trans(c, x, y, r)
    if not teal:
        pts = [
            (0, -1.4),
            (0.4, -0.77, 0.92, -0.28, 0.92, 0.25),
            (0.92, 1.4, -0.92, 1.4, -0.92, 0.25),
            (-0.92, -0.28, -0.4, -0.77, 0, -1.4),
        ]
        shape(c, pts, B, 0.15)
        stroke(c, [(-0.62, 0.36), (-0.18, 1, 0.52, 0.53)], "318da3", 0.16)
        oval(c, -0.26, -0.18, 0.2, 0.33, H)
    else:
        dot(c, 0, 0, 1.02, G)
        dot(c, 0, 0, 0.89, C)
        dot(c, 0, -0.12, 0.72, "218f99")
        oval(c, -0.25, -0.38, 0.3, 0.17, H)
        dot(c, 0.42, 0.22, 0.12, L)
    if r > 9:
        dot(c, 0.31, -0.18, 0.088, H)
        stroke(c, [(0.09, 0.77), (0.42, 0.77, 0.61, 0.48)], H, 0.07)
    c.restore()


def eyes(c, x, y, t, z=1):
    trans(c, x, y, z)
    q = 1 - 0.95 * ease((sin(t * 5.3) - 0.92) / 0.079)
    if q < 0.16:
        for k in (-1, 1):
            stroke(c, [(k * 4, 2), (k * 17, -8, k * 29, 2)], K, 3.8)
        c.restore()
        return
    c.scale(1, q)
    for k in [-1, 1]:
        dx = k * 17
        oval(c, dx, 0, 18, 31, W)
        oval(c, dx, 0, 18, 31, K, 3)
        xx = dx + 3 * sin(2.2 * t)
        oval(c, xx, 2, 10, 20, K)
        dot(c, xx - 3, -8, 3, H)
    c.restore()


def fizz(c, x, y, z, t, wet, dance=1, rev=1, glasses=False):
    ph = t * tau * 1.6
    beat = sin(ph)
    trans(c, x, y, z, rev * 1.2 * beat)
    for k in [-1, 1]:
        swing = beat * k
        tx = k * (59 + 29 * dance * swing)
        ty = 174 - 43 * dance * max(0, swing)
        stroke(c, [(k * 35, 93), (k * (56 + 18 * swing), 146 - 22 * swing, tx, ty - 11)], K, 16)
        # A planted shoe compresses on the downbeat. The ink ticks follow its impact.
        land = (ph / tau + (0.5 if k > 0 else 0)) % 1
        if dance > 0.35:
            oval(c, k * 68 + 29 * dance * beat, 192, 47 - 21 * max(0, swing), 4, "6e402026")
            if land < 0.23:
                q = land / 0.23
                for j in (-1, 0, 1):
                    xx, yy = tx + k * (61 + 18 * q), 180 + j * (12 + q * 9)
                    line(c, xx, yy, xx + k * 15 * (1 - q), yy + j * 5 * (1 - q), K, 3 * (1 - q) + 0.4)
        trans(c, tx, ty)
        squash = 0.12 * dance * sin(pi * min(1, land * 8))
        c.scale(1 + squash, 1 - squash)
        c.scale(k, 1)
        shoe(c, 0, 0, 1.22, -22 * dance * max(0, swing))
        c.restore()
    c.translate(0, 7 * cos(2 * ph) * dance)
    c.rotate(-7 * sin(ph * 0.5) * dance)
    c.scale(1 + 0.017 * beat, 1 - 0.025 * beat)
    for k in [-1, 1]:
        gx = k * (144 + 10 * cos(ph + k))
        gy = -17 + 48 * sin(ph + k * pi / 2)
        if glasses:
            gx = k * 114
            gy = -26
        stroke(c, [(k * 78, 15), (k * 115, 61, k * (179 + 10 * beat), 49, gx, gy)], K, 14)
        if not glasses:
            glove(c, gx, gy - 10, k * (17 + 14 * beat), 1)
    body = [
        (-74, -112),
        (-91, -94, -92, -79),
        (-100, 85, -91, 100),
        (-75, 116),
        (-30, 132, 47, 128, 74, 115),
        (91, 99),
        (98, 71, 92, -84),
        (91, -93, 73, -113),
    ]
    shape(c, body, R, 5)
    # Curved two-tone cel shadow, with a warm bounce from the boards.
    shape(
        c,
        [
            (74, -107),
            (89, -92, 89, -76),
            (95, 64, 87, 94),
            (73, 109),
            (55, 104),
            (78, 65, 76, -72),
            (76, -89, 63, -104),
        ],
        "ac352c",
        0,
    )
    shape(
        c,
        [(-87, -70), (-79, -79, -68, -66), (-78, -30, -74, 62), (-88, 64), (-93, 32, -87, -70)],
        "f57549",
        0,
    )
    stroke(c, [(-83, -55), (-85, -38, -84, -14)], "ffca82", 3.3)
    for j in range(11):
        for m in range(2):
            dot(c, 84 + 4 * m, -51 + 10 * j + m * 4, 1.25, D)
    shape(c, [(-86, -74), (-47, -63, 40, -60, 90, -76), (90, -87), (42, -74, -52, -76, -83, -87)], Y, 2)
    shape(c, [(-91, 70), (-21, 84, 90, 70), (88, 96), (-87, 98)], D, 0)
    for k in [-1, 1]:
        line(c, k * 81, -34, k * 82, 25, D if k > 0 else "ff9973", 4)
    # Show lights and two-tone dots wrap around the tap dancer.
    for j in range(13):
        x0 = 13 * j - 78
        y0 = 86 - x0 * x0 * 0.001
        dot(c, x0, y0, 3.8, K)
        dot(c, x0, y0, 2.9, H if (j + int(4 * t)) % 3 == 0 else Y)
    for k in (-1, 1):
        for j in range(6):
            line(c, k * (58 - 10 * j), -80 + j * 0.92, k * (54 - 10 * j), -73 + j * 0.85, R, 2)
        star(c, k * 59, 44, 6 + 2 * sin(ph + k), H)
    oval(c, 0, 108, 81, 13, K)
    oval(c, 0, 105, 82, 10, W)
    oval(c, 0, 105, 82, 10, K, 4)
    oval(c, 0, -112, 83, 17, W)
    oval(c, 0, -112, 83, 17, K, 4)
    oval(c, 0, -113, 74, 11, K, 2.5)
    oval(c, 4, -114, 27, 5, K)
    oval(c, 13, -115, 12, 2, W)
    # A cream scalloped label doubles as the performer's face
    shape(
        c,
        [
            (-66, -15),
            (-65, -83, -10, -74, 0, -54),
            (12, -78, 63, -78, 66, -16),
            (69, 36, 18, 50, 0, 49),
            (-22, 50, -70, 32, -66, -15),
        ],
        W,
        3,
    )
    eyes(c, 0, -29, t, 1)
    oval(c, 0, -1, 12, 8, K)
    oval(c, -3, -3, 5, 2, H)
    if wet > 0.55 and beat < 0.14:
        oval(c, 0, 22, 9, 13, K)
        oval(c, -1, 29, 5, 3, R)
    else:
        shape(c, [(-29, 9), (0, 18, 29, 9), (20, 45, -18, 45, -29, 9)], K, 2)
        stroke(c, [(-15, 27), (-5, 21, 9, 23, 14, 28)], R, 5)
    for k in [-1, 1]:
        oval(c, k * 43, 7, 11, 6, "ff9e72")
    # The knot stays pinned while the tails lag behind the dancer.
    trans(c, 0, 67, 1, 7 * dance * sin(ph - 0.91))
    c.translate(0, -67)
    shape(c, [(0, 65), (-32, 47, -45, 46, -40, 81), (0, 72), (33, 82, 45, 91, 41, 47)], Y, 3)
    for k in (-1, 1):
        stroke(c, [(11 * k, 65), (28 * k, 61)], D, 2)
        for j in range(3):
            dot(c, (22 + j * 6) * k, 70, 2.2, H)
            dot(c, (38 + j * 4) * k, 6, 1.15, D)
    c.restore()
    star(c, 56 * sin(t * 3), -107, 6 + 3 * beat, H)
    dot(c, 0, 67, 10, K)
    dot(c, 0, 67, 7, Y)
    for i, (xx, yy, r) in enumerate(
        [
            (-62, -90, 9),
            (46, -87, 7),
            (-67, -46, 9),
            (69, -56, 11),
            (-73, 42, 8),
            (52, 57, 9),
            (-53, 78, 6),
            (73, 24, 6),
        ]
    ):
        f = (i * 0.181 + t * 0.25) % 1
        water(c, xx, yy + 18 * f, r * ease(1.6 * wet - i / 12))
    p = (t * 0.5) % 1
    water(c, 74, -29 + 122 * ease(p), 12 * wet * sin(pi * p) ** 0.3)
    c.restore()


def band(c, x, y, sig, t):
    trans(c, x, y, 1)
    c.scale(sig, 1)
    fill(c, -64, 22, 131, 96, K, 23)
    # Short marching drum
    oval(c, 10, 79, 54, 23, Y)
    fill(c, -44, 36, 108, 43, R)
    for i in range(4):
        stroke(c, [(-43 + i * 27, 38), (-30 + i * 27, 77), (-17 + i * 27, 38)], Y, 2.5)
    oval(c, 10, 38, 54, 15, W)
    oval(c, 10, 38, 54, 15, K, 4)
    c.translate(0, 3 * sin(t * 10 * sig))
    oval(c, 0, -19, 39, 40, K)
    oval(c, 2, -8, 32, 28, W)
    eyes(c, 0, -11, t, 0.49)
    dot(c, 1, 2, 6, K)
    fill(c, -39, -86, 78, 48, R, 15)
    fill(c, -39, -86, 78, 48, K, 15, 3)
    fill(c, -41, -53, 82, 10, Y, 4)
    oval(c, 5, -43, 47, 6, K)
    star(c, 0, -67, 10, W)
    for i in [-1, 1]:
        y1 = 16 - 17 * i * sin(t * 14)
        line(c, i * 45, 12, i * 13, y1, K, 5)
        dot(c, i * 14, y1, 6, Y)
        dot(c, i * 14, y1, 6, K, 2)
        glove(c, i * 45, 12, -i * 33, 0.48)
    c.restore()


def vaudeville(c, mode):
    fill(c, 0, 0, 540, 960, W)
    oval(c, 270, 459, 312, 362, Y)
    for j in range(24):
        a = j * tau / 24
        b = a + 0.095
        shape(
            c,
            [
                (270, 470),
                (270 + 350 * cos(a), 470 + 350 * sin(a)),
                (270 + 350 * cos(b), 470 + 350 * sin(b)),
            ],
            "ffd86c",
            0,
        )
    for y in range(217, 696, 23):
        for x in range(14, 535, 23):
            dot(c, x, y, 1.3, "bb793e")
    fill(c, 0, 649, 540, 144, "c96c44")
    for y in [653, 686, 732, 780]:
        line(c, 0, y, 540, y, K, 2)
    for x in range(-190, 770, 77):
        line(c, 270 + (x - 270) * 0.68, 648, x, 790, D, 2)
    for k in [-1, 1]:
        trans(c, 270, 0)
        c.scale(k, 1)
        shape(
            c,
            [
                (270, 0),
                (89, 0),
                (183, 311, 202, 350, 243, 426),
                (225, 460, 182, 613, 215, 687),
                (290, 693),
            ],
            R,
            4,
        )
        for i in range(4):
            stroke(
                c,
                [
                    (120 + i * 41, 65),
                    (199 + i * 26, 283, 222 + i * 7, 396, 252, 422),
                    (216 + i * 26, 557, 202 + i * 16, 603, 232 + i * 22, 688),
                ],
                D,
                13,
            )
        fill(c, 211, 397, 74, 28, Y, 11)
        fill(c, 211, 397, 74, 28, K, 11, 4)
        c.restore()
    for y, v in [(38, D), (13, R)]:
        for i in range(5):
            oval(c, i * 154 - 32, y, 105, 127, v)
            oval(c, i * 154 - 32, y, 105, 127, K, 3)
    # Curved theatre marquee
    shape(c, [(25, 63), (270, 7, 515, 63), (503, 191), (270, 236, 37, 191)], K, 5)
    stroke(c, [(36, 69), (270, 17, 504, 69), (494, 184), (270, 223, 46, 184), (36, 69)], Y, 2.5)
    fill(c, 0, 751, 540, 131, K)
    line(c, 0, 755, 540, 755, Y, 4)
    line(c, 0, 868, 540, 868, Y, 4)
    for i in range(18):
        fill(c, i * 30 + 1, 878, 28, 84, W, 2)
        if i % 7 not in [2, 6]:
            fill(c, i * 30 + 22, 876, 16, 52, K, 3)


def banner(c, idx, t):
    st = [
        "冰汽水也会冒汗？",
        "两罐大对决",
        "拉近一点！",
        "看不见的水",
        "露点到了！",
        "水珠合奏曲",
        "眼镜起雾啦",
        "水珠来自空气",
    ][idx]
    text(c, 270, 88, "B O P   &   T H E   F I Z Z", 16, Y, "georgiab.ttf")
    size = 46 if idx == 0 else 51
    if EN:
        st = [
            "Cans sweat?",
            "Can vs. Can",
            "Zoom in!",
            "Hidden water",
            "Dew point!",
            "Drop duet",
            "Foggy lenses",
            "From the air!",
        ][idx].upper()
        face_name = "impact.ttf"
        letters = font(face_name, 50)
        scale = min(1.15, 390 / sum(letters.measureText(ch) + 2 for ch in st))
        widths = [(letters.measureText(ch) + 2) * scale for ch in st]
        x = -sum(widths) * 0.5
        for j, (ch, advance) in enumerate(zip(st, widths)):
            dx = x + advance * 0.5
            trans(c, 270 + dx, 151 + dx * dx * 0.00038 + 3 * sin(t * 5 + 0.74 * j), scale, dx * 0.042)
            text(c, 2, 3, ch, 50, D, face_name, 2)
            text(c, 0, 0, ch, 50, Y if j > st.rfind(" ") else W, face_name)
            c.restore()
            x += advance
        st = ""
    for j, ch in enumerate(st):
        x = (j - (len(st) - 1) * 0.5) * size
        trans(c, 270 + x, 158 + x * x * 0.00038 + 3 * sin(t * 5 + 0.74 * j), 1, x * 0.042)
        text(c, 2, 3, ch, size, D, "msyhbd.ttc", 2)
        text(c, 0, 0, ch, size, Y if ch in "冒汗？水珠露点" else W, "msyhbd.ttc")
        c.restore()
    for i in range(-10, 11):
        dot(c, 270 + i * 21.7, 46 + i * i * 0.26, 3.2, Y if (int(t * 7) + i) % 3 else H)


def toon_mol(c, x, y, z, a, t):
    trans(c, x, y, z, a)
    for k in [-1, 1]:
        line(c, 0, 0, k * 27, 21, K, 10)
        dot(c, k * 27, 21, 14, W)
        dot(c, k * 27, 21, 14, K, 2.4)
    dot(c, 0, 0, 24, B)
    dot(c, 0, 0, 24, K, 2.7)
    if z > 1:
        for k in (-1, 1):
            stroke(c, [(k * 16, 26), (k * 26, 38, k * 38, 26)], "e29b58", 2)
            oval(c, k * 30, 15, 4, 2.3, H)
            oval(c, k * 14, 7, 3.7, 1.8, "f29366")
        stroke(c, [(-16, 13), (0, 29, 16, 13)], "399798", 2)
        stroke(c, [(-17, -10), (-13, -17, -7, -18)], H, 2.4)
        eyes(c, 0, -4, t, 0.32)
        stroke(c, [(-7, 8), (0, 15, 7, 8)], K, 2)
    else:
        dot(c, -7, -7, 6, H)
    c.restore()


def tag(c, x, y, st, z=22, bg=K, fg=W):
    if EN:
        st, z = _fit(st, z)
        w = font("msyhbd.ttc", z).measureText(st) + 25
    else:
        w = len(st) * z + 25
    fill(c, x - w / 2, y - z * 0.85, w, z * 1.65, bg, 8)
    text(c, x, y + z * 0.32, st, z, fg)


def section(c, idx, u, t):
    fill(c, 34, 242, 472, 459, K, 20)
    fill(c, 40, 248, 460, 447, W, 14)
    fill(c, 41, 252, 99, 438, R, 8)
    for j in range(16):
        x = 57 + (j * 57) % 70
        y = 266 + (103 * j - t * (41 + j)) % 404
        dot(c, x, y, 4 + j % 5, Y, 2)
    fill(c, 138, 249, 27, 446, K)
    for j in range(22):
        line(c, 144, 260 + 19 * j, 159, 274 + 19 * j, Y, 2)
    tag(c, 88, 292, "汽水", 18)
    tag(c, 321, 286, "罐外空气", 21)
    for j in range(15):
        x = 201 + (115 * j - 24 * t) % 270
        y = 341 + (187 * j + 33 * sin(t + j)) % 302
        if (idx == 3 and 226 < x < 437 and 345 < y < 595) or (idx == 4 and x > 244):
            continue
        if idx == 3 and y > 578:
            continue
        if idx == 5 and (x < 287 or 344 < y < 407 or 541 < y < 604 or 415 < y < 491):
            continue
        toon_mol(c, x, y, 0.37 + 0.07 * sin(t * 3 + j), 30 * sin(t * 2 + j), t)
    if idx == 3:
        for k in [-1, 1]:
            note(c, 336 + 111 * k, 422 + 18 * sin(t * 6 + k), 18 * k, 0.8, R)
        with closeup(c, 17, t, 336, 444, 114):
            toon_mol(c, 336, 444 + 11 * cos(t * 6), 2.55, 13 * sin(t * 6), t)
        tag(c, 335, 611, "水分子", 23)
        line(c, 150, 587, 184, 636, K, 3)
        text(c, 212, 656, "罐壁", 18, K)
    else:
        progress = ease((u - 0.24) * 1.65) if idx == 4 else 1
        temp = 26 - round(progress * 20)
        if idx == 4:
            fill(c, 251, 344, 226, 299, Y, 19)
            fill(c, 251, 344, 226, 299, K, 19, 4)
            tag(c, 366, 384, "罐壁温度", 23)
            text(c, 364, 478, str(temp) + "°C", 64, K if temp >= 18 else "176884", "arialbd.ttf")
            line(c, 287, 511, 441, 511, W, 14)
            line(c, 287, 511, 287 + temp * 5.1, 511, R if temp >= 18 else "176884", 14)
            line(c, 379, 492, 379, 530, K, 4)
            text(c, 364, 574, "露点 18°C", 23, K)
            text(c, 364, 614, "示例", 18, K)
        f = ease((progress - 0.4) * 2)
        for yy, r in [(351, 16), (610, 19), (658, 9)]:
            water(c, 168 + r * f, yy, r * f)
        q = u if idx == 5 else 0
        if q < 0.63:
            r = (11 + 27 * ease(q * 1.85)) * f
            for k in [-1, 1]:
                water(c, 167 + r, 478 + k * (61 - 31 * ease(q * 1.52)), r)
        else:
            y = 478 + 155 * ease((q - 0.69) * 3.2)
            recoil = 0.18 * math.exp(-14 * (q - 0.63)) * cos(46 * (q - 0.63))
            trans(c, 165, y)
            c.scale(1 - recoil, 1 + recoil)
            water(c, 58, 0, 53)
            c.restore()
            for k in range(4):
                a = (k - 1.5) * 0.62
                line(c, 225 + 58 * cos(a), y + 64 * sin(a), 225 + 78 * cos(a), y + 86 * sin(a), R, 4)
        if idx == 5:
            for i in range(3):
                v = (t * 0.74 + i / 3) % 1
                toon_mol(c, 452 - 210 * v, 452 + 22 * sin(v * tau), 0.52 - 0.15 * v, 5 + v * 42, t)
            tag(c, 367, 382, "水蒸气", 23)
            tag(c, 389, 572, "小水滴" if u < 0.63 else "汇成大滴", 22)


def toon(c, idx, u, t):
    if idx in (0, 7):
        for j in range(11):
            k = (j * 0.34 + t * 0.26) % 1
            xx = 270 + (159 + 24 * sin(j * 5 + t * 3)) * (-1 if j % 2 else 1)
            note(c, xx, 620 - 369 * k, -10 + 23 * sin(t * 4 + j), 0.68 + 0.4 * sin(j), K)
        band(c, 30, 632, 1, t)
        band(c, 510, 632, -1, t)
        oval(c, 270, 710, 148, 14, K)
        fizz(c, 270, 479, 1.19, t, 1)
        for j in range(4):
            star(c, 124 + j * 95, 260 + 17 * sin(j), 6 + 5 * sin(t * 7 + j), W)
    elif idx in (1, 2):
        k = ease(u * 1.31) if idx == 2 else 0
        c.save()
        c.clipRect(s.Rect.MakeXYWH(0, 214, 540, 535))
        if k:
            c.translate(-223 * k, -19 * k)
            c.translate(412, 471)
            c.scale(1 + 2 * k, 1 + 2 * k)
            c.translate(-412, -471)
        for j in [0, 1]:
            x = 152 + j * 236
            oval(c, x, 650, 92, 9, K)
            fizz(
                c,
                x,
                517,
                0.70,
                t,
                ease((u - 0.14) * 1.79) if j and idx == 1 else j,
                0.46 - 0.4 * k,
                1 - j * 2,
            )
            if idx == 1:
                tag(c, x, 334, ["常温", "冰镇"][j], 26)
        c.restore()
        if idx == 1:
            tag(c, 270, 420, "VS", 20, R)
        elif u > 0.14:
            rr = 142 - 31 * ease(u * 2) + 66 * ease((u - 0.6) * 2.5)
            line(c, 356, 542, 474, 686, K, 38)
            line(c, 356, 542, 474, 686, Y, 19)
            dot(c, 264, 455, rr, K, 15)
            dot(c, 264, 455, rr, Y, 7)
            star(c, 264 + rr * 0.707, 455 - rr * 0.707, 17, H)
    elif idx in (3, 4, 5):
        section(c, idx, u, t)
    else:
        fizz(c, 270, 544, 1.5, t, 0, 0.2, 1, True)
        c.save()
        c.translate(270, 500 + 111 * (1 - ease(5 * u)))
        line(c, -150, -19, 150, -19, K, 10)
        f = ease((u - 0.15) * 1.76)
        for k in [-1, 1]:
            x = k * 79
            dot(c, x, 0, 71, "6b9be6d5")
            dot(c, x, 0, 71, ("%02x" % int(f * 237)) + "cde9d9")
            dot(c, x, 0, 74, K, 10)
            dot(c, x, 0, 74, Y, 4)
            rnd = Random(k * 71)
            for _ in range(105):
                r = 64 * sqrt(rnd.random())
                a = tau * rnd.random()
                if rnd.random() < f:
                    dot(c, x + r * cos(a), r * sin(a), rnd.random() * 3, H)
            line(c, x - 30, -4, x + 9, -45, H, 6)
            line(c, x - 22, 5, x + 11, -30, H, 2)
            glove(c, k * 169, -9, k * 29, 1.36)
        c.restore()
        tag(c, 270, 678, "冷镜片遇到暖湿空气", 24)
    if idx == 6:
        fill(c, 0, 751, 540, 120, K)
        line(c, 0, 755, 540, 755, Y, 4)
    banner(c, idx, t)


@cache(4)
def backdrop(n, mode):
    arr = np.zeros((1920, 1080, 4), np.uint8)
    sf = s.Surface(arr, s.ColorType.kRGBA_8888_ColorType, s.AlphaType.kPremul_AlphaType)
    c = sf.getCanvas()
    c.scale(2, 2)
    (vaudeville if n == 17 else theatre)(c, mode)
    return arr


def draw(n, idx, u, t):
    a = backdrop(n, 0 if n == 17 else int(idx in (3, 4, 5))).copy()
    sf = s.Surface(a, s.ColorType.kRGBA_8888_ColorType, s.AlphaType.kPremul_AlphaType)
    c = sf.getCanvas()
    c.scale(2, 2)
    (toon if n == 17 else machine)(c, idx, u, t)
    im = Image.fromarray(a).convert("RGB")
    im.paste((96, 50, 29) if n == 17 else (163, 102, 50), (0, 0, 1080, 1920), tooth(n))
    return im


# Hand-built brass clockwork: fixed architecture, linked eccentric cams and dial.
def pin(c, x, y, r):
    dot(c, x + 1, y + 1, r + 1, "0d1015")
    dot(c, x, y, r, A)
    dot(c, x - r * 0.25, y - r * 0.22, 0.67 * r, L)
    line(c, x - 0.44 * r, y + 0.52 * r, x + 0.44 * r, y - 0.45 * r, M, max(0.5, r * 0.32))


def rail(c, x, y, w, h, stem=False):
    for f, v in [
        (1, G),
        (0.89, M),
        (0.72, A),
        (0.55, "a95728"),
        (0.4, "e4a759"),
        (0.2, L),
        (0.083, "fff2b8"),
    ]:
        if stem:
            fill(c, x + 0.85 * w * (1 - f), y, w * f, h, v, w * 0.08)
        else:
            fill(c, x, y + 0.25 * h * (1 - f), w, h * f, v, h * 0.08)


def brass(c, x, y, r):
    for a, p in [
        (1, G),
        (0.973, "8d4823"),
        (0.953, "ffcd7c"),
        (0.944, M),
        (0.905, A),
        (0.858, L),
        (0.847, M),
        (0.824, "0f2124"),
    ]:
        dot(c, x, y, r * a, p)
    for j in range(8):
        a = (j + 0.5) * tau / 8
        pin(c, x + 0.9 * r * cos(a), y + 0.9 * r * sin(a), max(1, r * 0.026))


@cache(9)
def cogpath(n):
    p = s.Path()
    for j in range(n):
        for offset, r in [(-0.5, 88), (-0.30, 88), (-0.24, 100), (0.24, 100), (0.3, 88)]:
            a = (j + offset) * tau / n
            x, y = r * cos(a), r * sin(a)
            if j == 0 and offset == -0.5:
                p.moveTo(x, y)
            else:
                p.lineTo(x, y)
    p.close()
    return p


def gear(c, x, y, r, n, ang, bright=True):
    trans(c, x, y, r / 100, ang)
    q = cogpath(n)
    c.save()
    c.translate(2, 4)
    c.drawPath(q, ink("0a1016", 6))
    c.restore()
    c.drawPath(q, ink(A if bright else "764c30"))
    c.drawPath(q, ink(L if bright else "ad7041", 1.7))
    for k, p in [(83, M), (79, L if bright else A), (77, "2c2723"), (74, G)]:
        dot(c, 0, 0, k, p)
    for j in range(6):
        c.rotate(60)
        line(c, 18, 0, 76, 0, M, 18)
        line(c, 18, -2, 76, -2, A if bright else "995734", 14)
        line(c, 18, -7, 76, -7, L if bright else A, 1.8)
        dot(c, 58, -2, 4, M)
    dot(c, 0, 0, 31, M)
    dot(c, 0, 0, 27, A)
    dot(c, 0, 0, 24, L, 1)
    dot(c, 0, 0, 18, G)
    pin(c, 0, 0, 14)
    c.restore()


def rod(c, x, y, q, b, w=22):
    r = math.hypot(q - x, b - y)
    trans(c, x, y, 1, math.degrees(math.atan2(b - y, q - x)))
    rail(c, 0, -w / 2, r, w)
    line(c, 10, -2, r - 10, -2, G, 4)
    for dx in [0, r]:
        pin(c, dx, 0, w * 0.52)
    c.restore()


def filigree(c, x, y, k):
    trans(c, x, y)
    c.scale(k, 1)
    for j in range(3):
        stroke(
            c,
            [
                (0, 0),
                (73, -34, 155, -65, 168, -23),
                (176, -1, 150, -2, 149, -17),
                (149, -28, 161, -25, 161, -19),
            ],
            A if j != 1 else L,
            1 + j * 0.15,
        )
        c.translate(15, 9)
        c.scale(0.78, 0.78)
    c.restore()


def theatre(c, mode):
    fill(c, 0, 0, 540, 960, "102229")
    # Scratched varnished dark wood
    rng = Random(456)
    for i in range(12):
        x = i * 48
        fill(c, x, 0, 47, 960, ["2c1b18", "351d16", "321c16"][i % 3])
        for j in range(40):
            xx, yy = x + rng.random() * 48, rng.uniform(-120, 898)
            stroke(
                c,
                [(xx, yy), (xx + rng.uniform(-5, 5), yy + 71, xx, yy + 121)],
                rng.choice(["4c2e1b", "241718", "61301d"]),
                0.5,
            )
    for x in [28, 512]:
        rail(c, x - 18, 20, 36, 913, True)
        for i in range(11):
            y = i * 77 + 57
            rail(c, x - 24, y, 48, 13)
            rail(c, x - 24, y + 15, 48, 7)
            pin(c, x, y + 7, 4)
    for side in [-1, 1]:
        for j in range(3):
            x = 270 + side * (76 + 36 * j)
            rail(c, x - 11, 21 + j * 5, 22, 346, True)
            rail(c, x - 17, 88, 34, 11)
            rail(c, x - 17, 220, 34, 20)
    # Circular glazed cavity
    brass(c, 270, 470, 282)
    for j in range(151):
        a = j * tau / 150
        for r in [202, 229]:
            e = 5 if j % 5 else 12
            line(
                c,
                270 + r * cos(a),
                470 + r * sin(a),
                270 + (r - e) * cos(a),
                470 + (r - e) * sin(a),
                A if j % 5 else L,
                0.8,
            )
    for r in [204, 213, 222, 229]:
        dot(c, 270, 470, r, A, 0.9)
    for j in range(7):
        dot(c, 270, 470, 202 - j * 3, T, 0.68)
    if mode:
        fill(c, 34, 229, 472, 457, G, 38)
        for k, v in enumerate([M, L, M, A]):
            fill(c, 40 + 3 * k, 235 + 3 * k, 460 - 6 * k, 445 - 6 * k, v, 28, 1.4)
        for i in range(17):
            x = 65 + 25 * i
            line(c, x, 258, x, 660, "1d3e3e", 0.6)
            y = 258 + 25 * i
            line(c, 62, y, 478, y, "1d3e3e", 0.6)
    for j in [-1, 1]:
        x = 270 + 214 * j
        fill(c, x - 42, 214, 84, 93, G, 24)
        rail(c, x - 33, 241, 66, 23)
        pin(c, x, 247, 11)
        rail(c, x - 38, 694, 76, 68)
    # enamel title plaque
    for off, col in [(10, G), (6, A), (4, L), (2, M), (0, "102930")]:
        shape(
            c,
            [
                (28 - off, 89),
                (59, 54 - off),
                (191, 54 - off),
                (210, 36 - off, 245, 29 - off, 270, 29 - off),
                (296, 29 - off, 326, 36 - off, 349, 54 - off),
                (481, 54 - off),
                (512 + off, 89),
                (512 + off, 170),
                (482, 198 + off),
                (58, 198 + off),
                (28 - off, 170),
            ],
            col,
            1,
            M,
        )
    for y in [89, 169]:
        for x in [51, 489]:
            pin(c, x, y, 7)
    for s1 in (-1, 1):
        filigree(c, 270, 85, s1)
        line(c, 270 + s1 * 20, 182, 270 + s1 * 172, 182, A, 1.2)
    star(c, 270, 182, 8, L)
    gear(c, 270, 47, 31, 16, 0)
    rail(c, 19, 733, 502, 27)
    fill(c, 18, 765, 504, 102, "102428", 17)
    fill(c, 18, 765, 504, 102, A, 17, 2)
    fill(c, 23, 770, 494, 92, M, 14, 1)
    for y in [784, 850]:
        for x in [38, 502]:
            pin(c, x, y, 5)
    rail(c, 19, 874, 502, 22)
    for j in range(14):
        x = 20 + j * 38
        fill(c, x, 903, 32, 39, G, 11)
        fill(c, x, 903, 32, 39, A, 11, 1)
        line(c, x + 15, 912, x + 15, 933, M, 7)
    text(c, 270, 102, "T H E    B R A S S    O B S E R V A T O R Y", 11.5, L, "georgiab.ttf")


def brass_gearworks(c, t, mode=False):
    # Interlocking trains, opposite directions, matching pitch at contact
    for k in [-1, 1]:
        x = 270 + 229 * k
        if mode:
            gear(c, x, 702, 46, 16, 50 * t)
            gear(c, x - 69 * k, 704, 27, 10, -80 * t + 18)
        else:
            for q in [-1, 1]:
                x = 270 + 205 * k
                gear(c, x, 472 + q * 155, 80, 24, t * 34, False)
                gear(c, x - k * 105, 472 + q * 206, 44, 14, -t * 34 * 24 / 14 + 14)
            gear(c, 270 + 226 * k, 470, 76, 22, t * -34 * 24 / 22 + 9)
    for j in range(14):
        x = 36 + 38 * j
        if sin(j * 0.93 + t * 4) > 0.12:
            line(c, x - 1, 911, x - 1, 931, C, 4)


def canister_body(c):
    m = [
        "142728",
        "215551",
        "377266",
        "389286",
        "28655d",
        "1b4c4b",
        "163637",
        "102428",
        "153a3f",
        "205153",
        "74957d",
        "102428",
    ]
    fill(c, -100, -176, 200, 348, G, 29)
    for i in range(12):
        fill(c, -96 + i * 16, -155, 16, 301, m[i])
    for j in range(22):
        line(c, -90 + 8 * j, -133, -90 + 8 * j, 142, "167f877a", 0.8)
    for y in (-144, 112):
        rail(c, -100, y, 200, 26)
        for i in range(7):
            pin(c, -86 + i * 28, y + 9, 3)
    for i in range(6):
        y = -113 + i * 14
        line(c, -91, y, 91, y, A, 0.8)
        line(c, -91, y + 112, 91, y + 112, A, 0.8)
    for y in [145, -170]:
        rail(c, -95, y, 190, 22)
        line(c, -78, y + 9, 81, y + 9, G, 3)
    oval(c, 0, -172, 94, 15, G)
    oval(c, 0, -174, 91, 13, L)
    oval(c, 0, -174, 82, 10, M)
    oval(c, 0, -174, 78, 9, A)
    oval(c, 5, -174, 29, 5, G)
    oval(c, 1, -175, 25, 4, L)
    oval(c, 14, -176, 9, 2, M)
    oval(c, 0, 154, 97, 12, G)
    oval(c, 0, 152, 94, 10, A)
    oval(c, 0, 149, 91, 8, L)
    brass(c, 0, -12, 86)
    for i, n in enumerate(["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]):
        a = tau * i / 12
        text(c, 55 * sin(a), -8 - 55 * cos(a), n, 10, L, "georgiab.ttf")
    for j in range(60):
        a = tau * j / 60
        line(c, 66 * sin(a), -12 - 66 * cos(a), 62 * sin(a), -12 - 62 * cos(a), A, 0.8)
    fill(c, -85, 76, 170, 30, G, 10)
    fill(c, -85, 76, 170, 30, L, 10, 1)
    text(c, 0, 97, "S  O  D  A", 17, L, "georgiab.ttf")


@cache(1)
def still_can():
    sf = s.Surface(452, 790)
    c = sf.getCanvas()
    c.clear(0)
    c.scale(2, 2)
    c.translate(113, 203)
    canister_body(c)
    return sf.makeImageSnapshot()


def canister(c, x, y, z, t, wet, tilt=0, gears=True):
    trans(c, x, y, z, tilt)
    c.drawImageRect(still_can(), s.Rect.MakeXYWH(-113, -203, 226, 395))
    for sign in (-1, 1):
        trans(c, sign * 68, -111, 0.78)
        gear(c, 0, 0, 13, 9, sign * 71 * t)
        c.restore()
    for j in range(48):
        a = j * tau / 48
        dot(c, 81 * cos(a), -12 + 81 * sin(a), 1.6, H if j == int(t * 8) % 48 else L)
    dot(c, 0, -12, 38, "9f9e733a", 1)
    if gears:
        gear(c, -21, -14, 24, 14, 45 * t)
        gear(c, 18, -3, 19, 10, 4 - 63 * t)
    for i, (a, r) in enumerate([(t * 0.35, 35), (t * 1.8, 56)]):
        line(c, 0, -12, r * sin(a), -12 - r * cos(a), G, 7)
        line(c, 0, -12, r * sin(a), -12 - r * cos(a), L if not i else C, 3)
    # Blued steel sweep hand with a counterweight, four detents per second.
    tick = 4 * t
    angle = 9 * (int(tick) + ease((tick % 1) * 3))
    trans(c, 0, -12, 1, angle)
    line(c, 0, 18, 0, -67, G, 3.7)
    line(c, 0, 18, 0, -67, "ff8a49", 1.65)
    dot(c, 0, 18, 4.2, A, 2)
    shape(c, [(0, -74), (-3, -63), (3, -63)], L, 1, G)
    c.restore()
    pin(c, 0, -12, 6)
    stroke(c, [(-70, -35), (-48, -91, 18, -87)], "55fff9e5", 4)
    stroke(c, [(-66, -27), (-42, -83, 16, -81)], "76fff9e5", 1.4)
    star(c, 77 * cos(t), -12 + 77 * sin(t), 6, H)
    rng = Random(74)
    for j in range(25):
        f = (j * 0.318 + t * 0.24) % 1
        xx = rng.choice([-1, 1]) * rng.uniform(56, 91)
        yy = rng.uniform(-147, 105)
        if abs(yy) < 73:
            xx = math.copysign(abs(xx) * 0.45 + 49, xx)
        water(c, xx, yy + 6 * f, rng.uniform(2.4, 7.6) * ease(1.75 * wet - j / 29), True)
    for i in [-1, 1]:
        q = (t * 0.47 + i * 0.18) % 1
        water(c, i * 77, -113 + 237 * ease(q), 12 * wet * sin(q * pi) ** 0.3, True)
    star(c, -68, -152, 4 + 7 * (0.5 + 0.5 * sin(4 * t)) ** 6, H)
    c.restore()


def mech_arm(c, k, t, holdx, holdy):
    x = 270 + k * 219
    y = 470
    a = math.radians(-t * 34 * 24 / 22 + 9)
    xx = x + 39 * cos(a)
    yy = y + 39 * sin(a)
    ex = 270 + k * (186 + 9 * sin(3 * t))
    ey = 371 + 17 * cos(t * 2 + k)
    rod(c, xx, yy, ex, ey, 30)
    rod(c, ex, ey, holdx, holdy, 21)
    brass(c, ex, ey, 24)
    pin(c, ex, ey, 10)
    pin(c, holdx, holdy, 15)
    for q in [-1, 1]:
        line(c, holdx, holdy, holdx - 14 * k, holdy + q * 25, M, 12)
        line(c, holdx - 14 * k, holdy + q * 25, holdx - 37 * k, holdy + q * 25, A, 8)
        pin(c, holdx - 14 * k, holdy + q * 25, 6)


def stagebase(c, x, y, w):
    rail(c, x - w / 2, y, w, 51)
    fill(c, x - w * 0.39, y + 9, w * 0.78, 21, G, 7)
    for j in range(9):
        line(c, x - w * 0.30 + j * w * 0.075, y + 14, x - w * 0.30 + j * w * 0.075, y + 24, A, 2)
    for k in [-1, 1]:
        pin(c, x + k * (w * 0.5 - 13), y + 20, 5)


def atom(c, x, y, z, a):
    trans(c, x, y, z, a)
    for k in [-1, 1]:
        line(c, 0, 0, k * 27, 21, A, 10)
        line(c, 0, -1, k * 27, 20, L, 5)
        dot(c, k * 27, 21, 14, G)
        dot(c, k * 27, 21, 12, A)
        dot(c, k * 27 - 2, 19, 8, L)
        dot(c, k * 27 - 4, 18, 3, H)
    water(c, 0, 0, 22, True)
    c.restore()


def dial(c, x, y, r, val):
    trans(c, x, y, r / 110)
    brass(c, 0, 0, 110)
    dot(c, 0, 0, 90, "f6dca3")
    for j in range(8):
        pin(c, 98 * sin(j * tau / 8), 98 * cos(j * tau / 8), 3)
    dot(c, 0, 0, 38, "af945d", 1.6)
    dot(c, 0, 0, 34, "af945d", 0.7)
    for j in range(31):
        a = (j - 15) * pi / 24
        col = T if j < 18 else R
        line(c, 83 * sin(a), -83 * cos(a), 69 * sin(a), -69 * cos(a), col, 3.7)
        if j % 5 == 0:
            text(c, 57 * sin(a), 5 - 57 * cos(a), str(j), 12, G, "georgiab.ttf")
    a = (18 - 15) * pi / 24
    line(c, 90 * sin(a), -90 * cos(a), 49 * sin(a), -49 * cos(a), G, 2.8)
    text(c, 0, 53, str(val) + "°C", 26, G, "georgiab.ttf")
    a = (val - 15) * pi / 24
    line(c, -18 * sin(a), 18 * cos(a), 77 * sin(a), -77 * cos(a), G, 4)
    pin(c, 0, 0, 9)
    c.restore()


def mech_micro(c, idx, u, t):
    fill(c, 55, 255, 79, 406, "6b3323", 12)
    for j in range(15):
        x = 63 + 57 * (j * 0.37 % 1)
        y = 273 + (j * 67 - 40 * t) % 374
        dot(c, x, y, 4.1 + 2 * sin(j), A, 1)
    rail(c, 125, 249, 31, 418, True)
    for j in range(8):
        pin(c, 140, 270 + 54 * j, 5)
    tag(c, 91, 297, "汽水", 16, G, L)
    tag(c, 315, 284, "罐外空气", 21, G, C)
    for j in range(16):
        xx = 181 + (j * 131 - t * 31) % 269
        yy = 325 + (j * 51 + 10 * sin(j + t)) % 294
        if idx == 3 and (xx - 321) ** 2 + (yy - 458) ** 2 < 155**2:
            continue
        if idx == 3 and yy > 585:
            continue
        if idx == 4 and xx > 214:
            continue
        if idx == 5 and (xx < 273 or 344 < yy < 398 or 540 < yy < 596 or 429 < yy < 484):
            continue
        atom(c, xx, yy, 0.33, t * 24 + j * 81)
    if idx == 3:
        for k in [-1, 1]:
            gear(c, 322 + k * 98, 466, 32, 14, -51 * t + 9)
            rod(c, 322 + k * 98, 466, 322 + k * 53, 466 + 28 * sin(t * 2), 9)
        dot(c, 322, 464, 131, A, 1)
        dot(c, 322, 464, 123, L, 0.6)
        for j in range(60):
            angle = j * tau / 60 + t * 0.14
            reach = 113 if j % 5 == 0 else 119
            line(
                c,
                123 * cos(angle) + 322,
                123 * sin(angle) + 464,
                reach * cos(angle) + 322,
                reach * sin(angle) + 464,
                L if j % 5 == 0 else A,
                1.6 if j % 5 == 0 else 0.85,
            )
        with closeup(c, 18, t, 322, 464, 113):
            atom(c, 322, 448, 2.25, 18 * sin(t * 2))
        text(c, 348 if EN else 322, 641 if EN else 632, "水分子", 24, L)
        line(c, 141, 543, 197, 602, L, 1.1)
        text(c, 194, 626, "罐壁", 17, L)
    else:
        f = ease((u - 0.21) * 1.62) if idx == 4 else 1
        if idx == 4:
            temp = 26 - round(20 * f)
            text(c, 337, 340, "罐壁温度", 20, L)
            dial(c, 337, 464, 113, temp)
            text(c, 338, 613, "露点 18°C", 23, C)
            text(c, 338, 641, "示例", 16, L)
        q = ease((f - 0.42) * 3)
        for yy, r in [(306, 11), (368, 20), (583, 16), (622, 10)]:
            water(c, 156 + r * q, yy, r * q, True)
        v = u if idx == 5 else 0
        if v < 0.63:
            r = (12 + 26 * ease(v * 1.7)) * q
            for k in [-1, 1]:
                water(c, 156 + r, 477 + k * (58 - 32 * ease(v * 1.62)), r, True)
        else:
            y = 477 + 116 * ease((v - 0.68) * 3)
            line(c, 158, 479, 158, y, C, 4)
            trans(c, 156, y)
            flex = 0.19 * math.exp(-12 * (v - 0.63)) * cos(52 * (v - 0.63))
            c.scale(1 - flex, 1 + flex)
            water(c, 52, 0, 52, True)
            stroke(c, [(12, -12), (22, -41, 57, -39)], "bdfff5cd", 2.4)
            c.restore()
        if idx == 5:
            for j in range(3):
                p = (t * 0.83 + j * 0.333) % 1
                atom(c, 447 - 205 * p, 456 + 17 * cos(t * 4 + j), 0.62 - 0.32 * p, t * 65)
            tag(c, 344, 371, "水蒸气", 22, G, L)
            tag(c, 352, 570, "水珠长大" if v < 0.63 else "水珠汇合", 22, G, C)
            for j in range(3):
                x = 313 + 26 * j + 10 * cos(t * 4)
                stroke(c, [(x + 10, 498), (x, 505), (x + 10, 512)], C, 2)


def machine(c, idx, u, t):
    mode = idx in (3, 4, 5)
    brass_gearworks(c, t, mode)
    if idx in (0, 7):
        y = 462 + 12 * sin(t * 3)
        rail(c, 232, 600, 76, 125, True)
        for j in range(4):
            rail(c, 216, 663 + j * 12 + 5 * sin(t * 3), 108, 10)
        stagebase(c, 270, y + 190, 263)
        for k in [-1, 1]:
            mech_arm(c, k, t, 270 + k * 148, 456 + 15 * sin(t * 3))
        canister(c, 270, y, 1.19, t, 1, 1.5 * sin(t * 3))
    elif idx in (1, 2):
        f = ease(u * 1.3) if idx == 2 else 0
        c.save()
        c.clipRect(s.Rect.MakeXYWH(0, 212, 540, 520))
        c.translate(-318 * f, 5 * f)
        c.translate(390, 464)
        c.scale(1 + 2.56 * f, 1 + 2.56 * f)
        c.translate(-390, -464)
        for j, x in enumerate([156, 384]):
            y = 470 + 40 * (1 - ease(6 * u - j * 0.4)) if idx == 1 else 470
            rail(c, x - 26, 570, 52, 135, True)
            gear(c, x, 668, 54, 16, t * 46)
            stagebase(c, x, y + 148, 194)
            canister(c, x, y, 0.926, t, ease((u - 0.19) * 1.57) if idx == 1 and j else j)
            if idx == 1:
                tag(c, x, 259, ["常温", "冰镇"][j], 22, G, [L, C][j])
        c.restore()
        if idx == 2:
            r = 119 + 18 * ease(u * 2.1)
            x = 460 - 138 * ease(3.4 * u)
            rod(c, 510, 703, x + 72, 548, 35)
            dot(c, x, 457, r, G, 20)
            dot(c, x, 457, r, A, 15)
            dot(c, x, 457, r, L, 6)
            dot(c, x, 457, r, "223df7eb")
            for j in range(8):
                a = tau * j / 8
                pin(c, x + r * cos(a), 457 + r * sin(a), 6)
            for j in range(4):
                a = tau * j / 4 + t
                line(
                    c,
                    x + (r - 31) * cos(a),
                    457 + (r - 31) * sin(a),
                    x + (r - 12) * cos(a),
                    457 + (r - 12) * sin(a),
                    L,
                    2,
                )
            line(c, x - 50, 381, x - 77, 422, "a2ffffed", 7)
    elif mode:
        mech_micro(c, idx, u, t)
    else:
        y = 454 + 12 * sin(2.2 * t)
        # A pair of brass-framed lenses lifted by a cam and counterweights
        for k in [-1, 1]:
            rod(c, 270 + k * 204, 476, 270 + k * 143, y + 91, 25)
            rod(c, 270 + k * 146, y + 92, 270 + k * 108, y - 78, 12)
            line(c, 270 + k * 195, y - 39, 270 + k * 73, y - 143, G, 20)
            line(c, 270 + k * 195, y - 39, 270 + k * 73, y - 143, A, 13)
        rod(c, 222, y - 28, 318, y - 28, 20)
        f = ease((u - 0.11) * 1.7)
        for k in [-1, 1]:
            x = 270 + k * 109
            brass(c, x, y, 107)
            gear(c, x, y, 82, 24, t * 23 * k, False)
            dot(c, x, y, 88, "4961e8e6")
            dot(c, x, y, 87, ("%02x" % int(f * 233)) + "aaddca")
            rng = Random(17 * k)
            for j in range(152):
                a = tau * rng.random()
                r = 82 * sqrt(rng.random())
                if rng.random() < f:
                    water(c, x + r * cos(a), y + r * sin(a), 1 + rng.random() * 2.4, True)
            line(c, x - 50, y + 3, x + 7, y - 57, "bce8ffff", 9)
            line(c, x - 36, y + 7, x + 18, y - 49, "bce8ffff", 3)
            star(c, x + 50, y - 77, 10 + 8 * sin(t * 4 + k), H)
        tag(c, 270, 630, "冷镜片 + 暖湿空气", 23, G, L)
    title = [
        "冰汽水也会冒汗？",
        "两罐，两种温度",
        "放大罐壁",
        "空气中的水蒸气",
        "低于露点",
        "凝结成水珠",
        "镜片起雾",
        "水珠来自空气",
    ][idx]
    size = 40 if EN else min(40, 395 / len(title))
    text(c, 270, 159, title, size, M, "msyhbd.ttc", 3)
    text(c, 270, 157, title, size, L)
