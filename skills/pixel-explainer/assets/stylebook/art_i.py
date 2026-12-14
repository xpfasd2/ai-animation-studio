"""Puppet theatre, cobalt and celadon, mineral mural. Original animation plates."""

import os
from functools import lru_cache
from random import Random
from math import cos, sin, tau, pi
import skia as sk
import numpy as np
from PIL import Image

if __package__:
    from .font_paths import font_path
    from .vapor import closeup
else:
    from font_paths import font_path
    from vapor import closeup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"


def lang(zh, en):
    return en if EN else zh


R = sk.Rect.MakeXYWH
K = "110f25"
G = "fac961"
I = "fff6d4"
T = "64ede1"
S = "39add8"


@lru_cache(1024)
def paint(c, w=0):
    p = sk.Paint(Color=int(c, 16) + (0xFF000000 if len(c) == 6 else 0), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def circ(x, y, r, c, w=0):
    if r > 0.005:
        C.drawCircle(x, y, r, paint(c, w))


def oval(x, y, r, h, c, w=0):
    C.drawOval(R(x - r, y - h, 2 * r, 2 * h), paint(c, w))


def rect(x, y, a, b, c, w=0, r=0):
    C.drawRoundRect(R(x, y, a, b), r, r, paint(c, w))


def line(x, y, a, b, c, w=1):
    C.drawLine(x, y, a, b, paint(c, w))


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
    C.drawPath(p, paint(c, w))
    return p


def curve(pts, c, w=1):
    return shape(pts, c, w, False)


def star(x, y, r, c, n=4, k=0.28, w=0):
    shape(
        [
            (
                x + r * cos(i * pi / n) * (1 if i % 2 == 0 else k),
                y + r * sin(i * pi / n) * (1 if i % 2 == 0 else k),
            )
            for i in range(n * 2)
        ],
        c,
        w,
    )


def start(x, y, z=1, a=0):
    C.save()
    C.translate(x, y)
    C.rotate(a)
    C.scale(z, z)


def end():
    C.restore()


def clamp(t):
    return max(0, min(1, t))


def ease(t):
    a = clamp(t)
    return a * a * (3 - 2 * a)


@lru_cache(30)
def tf(n):
    return sk.Typeface.MakeFromFile(font_path(n))


@lru_cache(350)
def font(n, size):
    f = sk.Font(tf(n), size)
    f.setSubpixel(True)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def text(x, y, s, size, c=I, n="msyhbd.ttc", w=0):
    f = font(n, size)
    C.drawString(s, x - f.measureText(s) / 2, y + size * 0.35, f, paint(c, w))


def kai(x, y, s, size, c=I, w=0.8):
    if EN:
        face = "georgiab.ttf"
        limit = {130: 312, 193: 312, 97: 306, 139: 290, 128: 410}.get(y)
        if limit:
            size = min(size, size * limit / font(face, size).measureText(s))
        text(x, y, s, size, c, face)
        return
    if w:
        text(x, y, s, size, c, "simkai.ttf", w)
    text(x, y, s, size, c, "simkai.ttf")


def layer(fn, *args, width=540, height=960, scale=2):
    global C
    was = C
    surf = sk.Surface(width * scale, height * scale)
    C = surf.getCanvas()
    C.clear(0)
    C.scale(scale, scale)
    fn(*args)
    data = surf.makeImageSnapshot()
    C = was
    return data


def put(im, x, y, w, h):
    C.drawImageRect(im, R(x, y, w, h), sk.SamplingOptions(sk.FilterMode.kLinear))


def xy(x, y, a, r):
    return x + cos(a) * r, y + sin(a) * r


def polygon(pts, fill, outline, w=2):
    shape(pts, fill)
    shape(pts, outline, w)


def stud(x, y, r, c, b, w=2):
    circ(x, y, r, c)
    circ(x, y, r, b, w)


def hexast(x, y, r, a, b, c, s=0):
    start(x, y, r / 30, s)
    for j in range(6):
        C.rotate(60)
        polygon([(0, 0), (-12, -8, -12, -22, 0, -31), (12, -22, 12, -8, 0, 0)], a, c, 1.25)
        oval(0, -19, 2.2, 6, b)
    stud(0, 0, 8, b, c)
    end()


@lru_cache(24)
def scenery(n, b):
    global C
    C = None
    pic = layer([stage, porcelain if n == 22 else None, desert if n == 23 else None][n - 21], b)
    return np.frombuffer(pic.tobytes(), np.uint8).reshape(1920, 1080, 4).copy()


@lru_cache(3)
def speckle(n):
    noise = np.random.default_rng(n)
    q = noise.normal(0, 1, (1920, 1080))
    if n == 21:
        q = q * 7 + noise.normal(7, 2, (1, 1080)) + noise.normal(3, 1.4, (1920, 1))
    elif n == 22:
        q = q * 3 + 3
    else:
        a = Image.fromarray(noise.uniform(0, 45, (160, 90)).astype("uint8"))
        q = q * 11 + np.asarray(a.resize((1080, 1920), Image.Resampling.BICUBIC)) - 5
    return Image.fromarray(np.uint8(np.clip(q, 0, 69)))


def draw(n, idx, u, t):
    global C
    arr = scenery(n, idx).copy()
    surf = sk.Surface(arr)
    C = surf.getCanvas()
    C.scale(2, 2)
    if n == 21:
        puppet(idx, u, t)
    elif n == 22:
        ceramic(idx, u, t)
    else:
        scroll(idx, u, t)
    pic = Image.frombytes("RGB", (1080, 1920), arr, "raw", "BGRX")
    pic.paste([(97, 44, 19), (26, 56, 98), (76, 35, 24)][n - 21], (0, 0, 1080, 1920), speckle(n))
    return pic


# 21 illuminated oxhide theatre
D = "321416"
V = "af2917"
P = "ffdb8a"
L = "fff2bc"
M = "115449"
A = "e97c27"


def lattice(x, y):
    rect(x, y, 25, 25, D)
    curve(
        [
            (x + 4, y + 21),
            (x + 4, y + 4),
            (x + 20, y + 4),
            (x + 20, y + 19),
            (x + 11, y + 19),
            (x + 11, y + 11),
            (x + 15, y + 11),
        ],
        P,
        2,
    )


def stage(idx):
    rect(0, 0, 540, 960, D)
    rect(22, 40, 496, 849, "cf571d")
    for j in range(23):
        p = (j / 22) ** 0.6
        c = "%02x%02x%02x" % (238 + int(17 * p), 129 + int(113 * p), 43 + int(143 * p))
        oval(269, 476, 449 - j * 13, 533 - j * 14, c)
    circ(270, 465, 226, "fff1b0")
    for i in range(3):
        circ(270, 465, 225 + 4 * i, "ba5920", 0.5)
    for s in (-1, 1):
        start(270, 0)
        C.scale(s, 1)
        for i in range(3):
            curve(
                [
                    (260, 598 + i * 27),
                    (201, 497 + i * 27, 160, 590 + i * 27, 202, 603 + i * 27),
                    (218, 606 + i * 27, 228, 586 + i * 27, 210, 577 + i * 27),
                ],
                "d38139",
                2,
            )
        for y in [210, 264, 679]:
            for j in range(5):
                oval(206 + 21 * cos(j * 1.25), y + 13 * sin(j * 1.25), 19, 7, "efae53")
        polygon([(270, 120), (209, 182), (268, 233), (198, 289), (258, 351), (270, 359)], V, D, 5)
        polygon([(270, 132), (236, 183), (266, 214), (260, 182)], P, D)
        polygon([(270, 736), (215, 724), (148, 647), (229, 680), (270, 641)], V, D)
        for j in range(14):
            start(240, 618, 1, -95 + j * 15)
            oval(0, -62, 6, 37, D)
            end()
        end()
    for x in [0, 515]:
        for j in range(38):
            lattice(x, 25 * j)
    for base in [0, 899]:
        rect(0, base, 540, 61, D)
        for i in range(17):
            hexast(14 + i * 32, base + 29, 16, V, P, A)
    for y in [51, 893]:
        for j in range(25):
            lattice(4 + 22 * j, y - 7)
    for x in [68, 472]:
        line(x, 30, x, 168, D, 2)
        oval(x, 147, 38, 56, D)
        oval(x, 147, 34, 52, V)
        for j in range(-2, 3):
            oval(x, 147, abs(14 * j) + 3, 51, P, 0.75)
        for y in [94, 194]:
            rect(x - 19, y, 38, 7, D)
        hexast(x, 147, 22, P, V, D)
        for j in range(-4, 5):
            line(x + j, 202, x + 2 * j, 241 - abs(j) * 3, V, 1.7)
    # proscenium plaque, footlights
    rect(0, 754, 540, 141, D)
    for j in range(3):
        rect(22 + 4 * j, 763 + j * 4, 496 - j * 8, 101 - j * 8, [A, V, G][j], 1, 6)
    for x in [48, 492]:
        hexast(x, 814, 18, V, P, A)
    for j in range(23):
        lattice(20 + 22 * j, 868)
    name = lang(
        [
            "灯影奇谈",
            "哪一罐湿？",
            "放大罐壁",
            "水藏何处？",
            "临界露点",
            "水滴相聚",
            "镜片起雾",
            "谜底揭晓",
        ],
        [
            "Shadow Play",
            "Which can?",
            "A closer look",
            "Hidden water",
            "The dew point",
            "Drops unite",
            "Foggy lenses",
            "Mystery solved",
        ],
    )[idx]
    kai(270, 130, name, 53, D, 1.5)
    line(138, 167, 402, 167, V, 1.8)
    kai(
        270,
        193,
        lang(
            [
                "冰汽水也会冒汗？",
                "常温与冰镇",
                "看看这滴水",
                "空气里的水蒸气",
                "温度下降",
                "水蒸气凝结",
                "冷镜片遇暖湿空气",
                "水珠来自空气",
            ],
            [
                "Why do cold cans sweat?",
                "Room temp. vs. cold",
                "Follow the drop",
                "Water vapor in the air",
                "Cooling down",
                "Vapor turns to liquid",
                "Cold lenses in humid air",
                "The water came from the air",
            ],
        )[idx],
        23,
        V,
    )


def hinge(x, y, r=7):
    stud(x, y, r, G, D, 2)
    circ(x, y, r * 0.36, D)


def sleeve(x, y, a, c):
    start(x, y, 1, a)
    polygon([(-23, 0), (-22, -31, 14, -35, 24, -7), (33, 70), (45, 96), (-45, 96), (-36, 75)], c, D, 4)
    for k in range(-3, 4):
        line(k * 8, 83, k * 6, 32 + 3 * cos(k), P, 2)
    hexast(0, 33, 19, V, P, D)
    rect(-45, 85, 90, 12, D)
    for k in range(-4, 5):
        circ(9 * k, 91, 3, P)
    hinge(0, 0, 10)
    end()


def rabbit(x, y, z, t, fog=None):
    start(x, y, z, 2 * sin(t * 4))
    a = sin(3 * t)
    # pierced bell robe
    polygon(
        [
            (-56, 90),
            (-29, 62),
            (37, 63),
            (81, 101),
            (92, 196),
            (144, 246),
            (63, 264),
            (-13, 249),
            (-115, 270),
            (-83, 194),
        ],
        M,
        D,
        5,
    )
    for i in range(6):
        start(-64 + i * 29, 226 + 9 * sin(i), 1, (i - 3) * -6)
        arc = [(-10, 0), (0, -107), (11, 0), (0, 15)]
        polygon(arc, V, D, 1.5)
        line(0, -12, 0, -74, P, 1.8)
        end()
    hexast(4, 144, 36, G, V, D, t * 14)
    for j in range(6):
        start(-64+j*29,226+9*sin(j),1,(j-3)*-6)
        for q in (0,1,2):
            shape([(-6,-8-16*q),(0,-15-16*q),(6,-8-16*q),(0,-2-16*q)],G)
        end()
    for j in (-1,1):
        start(77*j,68,1,6*sin(t*2+j))
        for y0 in range(0,35,6):
            circ(0,y0,3.3,D)
            circ(0,y0,2,G)
        hexast(0,42,11,P,V,D,t*29)
        end()
    sleeve(-52, 98, 35 + 7 * a, V)
    sleeve(63, 99, -116 + 13 * a, V)
    line(-108, 154, -184, 412, D, 3)
    line(154, 48, 185, 401, D, 3)
    hinge(154, 48)
    for s in [-1, 1]:
        start(s * 49, -63, 1, s * (14 + 6 * a))
        oval(0, -65, 27, 94, D)
        oval(0, -65, 21, 88, P)
        oval(0, -69, 14, 66, V)
        for j in range(7):
            oval(0, -116 + j * 13, 7, 3, P)
        end()
    # backlit paper face
    outline = [
        (-91, -4),
        (-95, -132, 64, -118, 93, -40),
        (96, -6),
        (120, 26, 67, 61, 17, 67),
        (-71, 74, -111, 26, -91, -4),
    ]
    polygon(outline, D, D, 2)
    polygon(
        [
            (-79, -34),
            (-17, -86, 72, -49, 81, -42),
            (114, 27, 70, 51, 18, 58),
            (-73, 69, -98, 10, -79, -34),
        ],
        P,
        D,
    )
    for j in [-1, 1]:
        start(j * 79, -42, 0.68, j * 12)
        hexast(0, 0, 33, V, P, D)
        end()
    polygon(
        [
            (-84, -52),
            (-82, -92),
            (-35, -111),
            (0, -141),
            (31, -111),
            (80, -96),
            (87, -47),
            (17, -64),
            (-28, -60),
        ],
        V,
        D,
        4,
    )
    for k in [-1, 1]:
        polygon([(k * 20, -90), (k * 102, -146), (k * 91, -107), (k * 51, -77)], M, D, 3)
        line(k * 52, -93, k * 86, -123, P, 3)
    for k in range(-5, 6):
        circ(k * 13, -79 + 0.004 * (k * 13) ** 2, 4, P)
    hexast(0, -100, 26, G, V, D)
    for i in [-1, 1]:
        line(17 + i * 19, -24, 17 + i * 48, -28, D, 4)
        if abs(sin(t * 2.6)) < 0.15:
            line(19 + i * 34, -8, 19 + i * 56, -5, D, 4)
        else:
            oval(20 + i * 32, -5, 9, 13, D)
            circ(24 + i * 32, -10, 2.5, L)
        oval(18 + i * 54, 17, 11, 6, V)
        for q in range(3):
            line(19 + i * 50, 21 + q * 4, 19 + i * 117, 9 + q * 15, D, 1.5)
    polygon([(10, 7), (25, 7), (18, 15)], V, D)
    curve([(-1, 24), (14, 36, 18, 20), (37, 40, 45, 20)], D, 2.5)
    if fog != None:
        line(11, -9, 26, -9, D, 7)
        for k in [-1, 1]:
            xx = 18 + k * 37
            circ(xx, -4, 34, D, 5)
            circ(xx, -4, 31, "88578365", 1)
            if fog:
                circ(xx, -4, 31, f"{int(217 * fog):02x}fff6d7")
                rng = Random(77 + k)
                for j in range(52):
                    pt = xy(xx, -4, rng.random() * tau, 28 * rng.random() ** 0.5)
                    if j / 52 < fog:
                        circ(*pt, 1 + j % 3, "91bcb4" if j % 2 else "fffef2")
    end()


def tin21(x, y, z, t, wet=1):
    start(x, y, z, 1.1 * sin(t * 3))
    line(0, 89, 42, 272, D, 3)
    # A movable lantern throws a second cut edge on the silk screen.
    dx=7+4*sin(1.3*t)
    rect(-102+dx,-151,205,323,"56371622",0,24)
    oval(dx,-145,94,20,"56371622")
    for j in range(2):
        rect(-103 + j * 7, -161 + j * 6, 206 - 14 * j, 325 - 12 * j, [D, V][j], 0, 25)
        oval(0, -152 + j * 2, 92 - j * 5, 20 - j * 3, [D, P][j])
        oval(0, 150, 92 - j * 8, 16 - j * 4, [D, V][j])
    oval(7, -152, 26, 9, D)
    oval(11, -154, 14, 4, P)
    for side in (-1,1):
        for j in range(7):
            xx=side*(12+j*11)
            yy=145-.00095*xx**2
            oval(xx,yy,3.5,5.6,G if sin(t*3-.05*xx)>.46 else D)
            circ(xx,yy,1.5,P)
    for y0 in [-127, 103]:
        for k in range(-4, 5):
            hexast(k * 21, y0 + 9, 10, P, V, D, 15)
        line(-95, y0 - 6, 95, y0 - 6, D, 3)
        line(-95, y0 + 24, 95, y0 + 24, D, 3)
    # Layered leather cutouts and a backlit, pivoting sunburst.
    for sign in (-1,1):
        for up in (-1,1):
            start(0,0)
            C.scale(sign,up)
            polygon([(39,96),(61,90,72,64,78,50),(78,96)], M,D,1.6)
            curve([(53,92),(72,82,72,69)],P,1.25)
            star(71,88,5,G,6,.55)
            for j in range(5):
                circ(81-j*5,36+j*9,1.7,L)
            end()
    start(0,0,1,4*sin(1.9*t))
    for j in range(16):
        start(0, 0, 1, 22.5 * j)
        polygon([(0, -61), (-13, -74, 0, -95), (13, -74, 0, -61)], G, D, 2)
        oval(0, -80, 3, 6, V)
        end()
    end()
    for j in range(16):
        a=(j+.5)*tau/16+.07*sin(1.9*t)
        circ(70*cos(a),70*sin(a),2.3,L)
    stud(0, 0, 62, M, D, 4)
    circ(0, 0, 56, G, 1.5)
    kai(0, 0, lang("泉", "Fizz"), lang(73, 43), P, 2)
    for j in range(2):
        for i in range(6):
            oval((-1 if j else 1) * 89, -80 + i * 32, 4, 11, P)
    for k in range(25):
        xx = (-1 if k % 2 else 1) * (70 + 15 * sin(1.6 * k))
        yy = 125 * sin(k * 2.13)
        if abs(xx) < 52 and abs(yy) < 60:
            continue
        if xx > 63 and yy > 2:
            continue
        bead21(xx, yy, wet * (4 + k % 6))
    phase=((t+.67)%2.7)/2.7
    for j in range(1,7):
        bead21(74+sin(j*2),-19+146*ease(phase-j*.021),wet*(4-.55*j)*min(1,phase*7))
    bead21(74, -19 + 146 * ease(((t + 0.67) % 2.7) / 2.7), wet * 14)
    end()


def bead21(x, y, r):
    if r < 0.7:
        return
    stud(x, y, r, "55988a", D, min(r * 0.25, 2))
    circ(x - r * 0.26, y - r * 0.36, r * 0.3, L)
    circ(x + r * 0.27, y + r * 0.24, 0.23 * r, T)
    if r>10:
        start(x,y,r)
        curve([(-.78,.15),(-.57,.92,.47,.87,.75,.22)],L,.047)
        circ(.08,-.61,.077,L)
        star(-.58,-.58,.21,L)
        end()


def doll_atom(x, y, z, a):
    start(x, y, z, a)
    for i in [-1, 1]:
        line(0, 0, 31 * i, 24, D, 7)
        stud(31 * i, 24, 15, L, D, 2)
        if z>1:
            hexast(31*i,24,11,M,G,D,-2*a)
            hinge(31*i,24,3.5)
    stud(0, 0, 23, V, D, 2)
    hexast(0, 0, 18, P, V, D)
    end()


def puppet(idx, u, t):
    for j in range(31):
        xx=44+(j*53+t*14)%448
        yy=247+(73*j-t*22)%447
        oval(xx,yy,1.9,2.8+sin(j+t),"85ffefa5")
    if idx in (0, 7):
        rabbit(121, 485 + 6 * sin(t * 2), 0.864, t)
        tin21(347, 483, 1.23, t)
        rect(0, 708, 540, 46, D)
        for x in range(0, 545, 30):
            hexast(x, 732, 15, P, V, A, t * 11 + x)
    elif idx == 1:
        for j in range(2):
            x = 155 + j * 230
            tin21(
                x, 445 + 24 * (1 - ease(6 * u - j * 0.6)), 1, t + j, ease((u - 0.13) * 1.51) if j else 0
            )
            rect(x - 73, 646, 146, 53, D, 0, 15)
            kai(x, 673, lang(["常温", "冰镇"], ["Room temp.", "Cold"])[j], lang(28, 20), P)
    elif idx == 2:
        C.save()
        C.clipRect(R(28, 220, 484, 530))
        z = 1.12 + 2.9 * ease(u)
        tin21(295 - 71 * z, 481, z, t)
        line(291, 461, 498, 698, D, 27)
        circ(291, 456, 113, D, 9)
        stud(291, 456, 104, P, D)
        bead21(298, 451, 77 * ease(u * 2) + 19)
        C.restore()
    elif idx == 6:
        C.save()
        C.clipRect(R(29, 209, 484, 545))
        rabbit(237, 520 + 8 * sin(t * 2.5), 1.32, t, ease((u - 0.16) * 1.68))
        C.restore()
    else:
        # horizontal projection screen
        rect(48, 255, 444, 440, D, 0, 16)
        rect(56, 263, 428, 366, L)
        rect(56, 566, 428, 121, V)
        rect(56, 541, 428, 29, M)
        for i in range(25):
            oval(67 + i * 17, 554, 4, 10, P)
        for i in range(12):
            x = 75 + 391 * ((i * 13) % 31) / 31
            y = 304 + 200 * ((t * 0.13 + i * 0.245) % 1)
            if idx == 4 and x > 203:
                continue
            if idx == 3 and abs(x - 270) < lang(107, 130):
                continue
            if y<320 and x<161:
                continue
            if idx == 5 and ((abs(y - 342) < 30 and abs(x - 270) < 117) or 173<x<319):
                continue
            doll_atom(x, y, 0.33, t * 49 + i)
        for j in range(19):
            x = 78 + 375 * abs(sin(j * 6))
            if abs(x - 270) > 60:
                circ(x, 579 + (j * 45.0 - t * 15) % 95, 4 + j % 4, G, 1.4)
        kai(270, 630, lang("汽水", "Soda"), 26, L)
        kai(108, 292, lang("空气", "Air"), 23, M)
        if idx == 3:
            with closeup(C, 21, t, 270, 395, 105):
                doll_atom(270, 395, 1.83, 14 * sin(2 * t))
            kai(270, 503, lang("水分子", "Water molecule"), 27, D)
        if idx == 4:
            temp = 26 - round(20 * ease((u - 0.2) * 1.55))
            rect(218, 305, 218, 203, D, 0, 20)
            kai(327, 342, lang("罐壁温度", "Can surface"), 22, P)
            for j in range(15):
                circ(257+j*10,436,2.8, (T if temp<18 else G) if j*2<temp else '67543b')
            star(347,436,6,L,4,.37)
            text(327, 398, f"{temp}°C", 46, T if temp < 18 else G)
            kai(327, 465, lang("露点18°C（例）", "Dew point 18°C"), lang(21, 20), L)
            if EN:
                kai(327, 492, "Example", 14, L)
        if idx in (4, 5):
            p = 1 if idx == 5 else ease((u - 0.49) * 2.6)
            v = u if idx == 5 else 0
            for x, r in [(91, 21), (379, 10), (440, 14)]:
                bead21(x, 540 - r * p, r * p)
            if v < 0.61:
                r = (11 + 23 * ease(v * 2)) * p
                for k in [-1, 1]:
                    bead21(245 + k * (54 - 30 * ease(v * 1.75)), 540 - r, r)
            else:
                start(245,540)
                flex=.24*(1-ease((v-.61)*4))*cos(48*(v-.61))
                C.scale(1+flex,1/(1+flex))
                bead21(0,-47,47)
                end()
            if idx == 5:
                kai(270, 342, lang("水汽凝成水珠", "Drops form"), 28, D)
                for j in range(3):
                    f=(j*.335+t*.92)%1
                    doll_atom(245+(j-1)*(56-41*f),380+f*(87-32*ease(v*2)),.37*(1-ease((f-.72)*3.6)),t*64+j)


# 22 wheel-thrown cobalt and porcelain
N = "103775"
B = "285eac"
F = "98c8de"
Q = "e3f7f7"
W = "fffef6"
J = "267484"
U = "d6a55c"


def bluebud(x, y, z, a=0):
    start(x, y, z, a)
    for i in range(5):
        C.rotate(72)
        oval(0, -9, 6, 8, B)
        oval(0, -7, 3, 5, F)
    circ(0, 0, 5, W)
    for i in range(7):
        circ(*xy(0, 0, i * tau / 7, 3), 0.95, U)
    circ(0, 0, 1, N)
    end()


def willow(x, y, z, a):
    start(x, y, z, a)
    curve([(0, 0), (31, -65, 18, -102, 73, -165)], N, 3)
    curve([(20, -58), (52, -67, 28, -105, 102, -102)], B, 2)
    for k in range(9):
        start(5 + k * 6, -14 - 16 * k, 1, -32 if k % 2 else 73)
        shape([(0, 0), (-13, -4, -9, -31, 8, -42), (6, -24, 14, -10, 0, 0)], B)
        curve([(0, 0), (-3, -12, 5, -29)], F, 0.9)
        end()
    for j, (xx, yy) in enumerate([(19, -41), (79, -108), (34, -126), (72, -164)]):
        bluebud(xx, yy, 1.1, j * 31)
    end()


def dinnerware(rad, full):
    C.translate(rad, rad)
    circ(0, 0, rad - 2, N)
    for k, clr in [(4, F), (7, W), (11, B), (16, W), (20, N), (23, Q)]:
        circ(0, 0, rad - k, clr)
    rr = rad - 43
    for k in range(42):
        start(0, 0, 1, k * 360 / 42)
        y0 = -rr
        polygon(
            [(0, y0 - 19), (-13, y0, -7, y0 + 12, 0, y0 + 15), (9, y0 + 8, 10, y0 - 2, 0, y0 - 19)],
            B,
            N,
            1,
        )
        oval(0, y0, 3, 8, W)
        circ(10, y0, 2.5, U)
        end()
    for j, cl in enumerate([N, Q, F, W]):
        circ(0, 0, rr - 16 - j * 4, cl)
    if full:
        for j in range(6):
            start(0, 0, 1, j * 60)
            willow(-35, -14, 0.72, -38)
            end()
        bluebud(0, 0, 2.6, 0)


@lru_cache(2)
def plat(full):
    return layer(dinnerware, 260, full, width=520, height=520)


def dish(x, y, z, a, full):
    start(x, y, z, a)
    C.translate(-260, -260)
    dinnerware(260, full)
    end()


def porcelain(idx):
    rect(0, 0, 540, 960, "b4dcd9")
    for y in range(0, 960, 68):
        for x in range(-15, 640, 68):
            for j in range(8):
                circ(x, y, 4 + j * 4, "86b8c8", 0.6)
    for x, y, z, a in [
        (-33, 171, 0.74, 30),
        (540, 262, 0.65, 55),
        (559, 845, 0.81, 32),
        (45, 762, 0.86, -18),
    ]:
        dish(x, y, z, a, True)
    rect(0, 753, 540, 207, W)
    for yy in [756, 764, 866, 869]:
        line(0, yy, 540, yy, N, 2)
    for x in range(9, 545, 43):
        bluebud(x, 921, 1.25, x * 3)
        curve([(x - 28, 887), (x, 863, x + 17, 900, x + 23, 889)], B, 1.75)
    for i in [0, 1]:
        bluebud(28 + i * 484, 815, 1.2)
    # curved hanging plaque
    rect(59, 42, 422, 132, N, 0, 66)
    rect(65, 48, 410, 120, W, 0, 60)
    rect(72, 55, 396, 106, U, 1, 53)
    for x in [92, 448]:
        bluebud(x, 107, 0.81)
    txt = lang(
        [
            "冰汽水也会冒汗？",
            "两罐之间",
            "釉色下的秘密",
            "无形的水",
            "温度与露点",
            "水滴汇流",
            "眼镜上的雾",
            "水珠来自空气",
        ],
        [
            "Why do cans sweat?",
            "A pair of cans",
            "Under the glaze",
            "Invisible water",
            "The dew point",
            "Drops gather",
            "Foggy glasses",
            "It came from air",
        ],
    )[idx]
    kai(270, 97, txt, lang(min(46, 330 / len(txt)), 46), N, 1.4)
    kai(
        270,
        139,
        lang(
            [
                "青 花 瓷 境",
                "冷 暖 对 照",
                "放 大 罐 壁",
                "空 气 放 大",
                "示 例 推 演",
                "凝 结 过 程",
                "冷 镜 片",
                "青 花 瓷 境",
            ],
            [
                "BLUE PORCELAIN",
                "WARM AND COLD",
                "CLOSE-UP",
                "INSIDE THE AIR",
                "EXAMPLE",
                "CONDENSATION",
                "COLD LENSES",
                "BLUE PORCELAIN",
            ],
        )[idx],
        17,
        J,
    )


def potterybody():
    C.translate(116, 190)
    oval(0, 158, 91, 20, B)
    oval(0, 155, 91, 20, W)
    rect(-104, -168, 208, 336, W, 0, 42)
    rect(-104, -168, 208, 336, N, 3.5, 42)
    for i in range(8):
        w = 6 + 3 * i
        curve(
            [(78 + i * 3, -141 + i * 1.6), (82 + i * 3, -80, 79 + i * 3, 74, 79 + i * 3, 127)],
            ["e5f3f1", "e1f1f4", "d2eaf4", "c3e8ee", "add3e5", "9ecadd", "8abbd2", "699bc2"][i],
            3,
        )
    for k in [-1, 1]:
        start(0, 0)
        C.scale(k, 1)
        for i in range(2):
            curve([(24, 46), (38, 1, 74, 15, 103, -61 + i * 19)], N, 1.9)
        willow(29, 61, 0.62, 10)
        bluebud(69, 74, 1.1, 8)
        end()
    for k in range(2):
        y = -137 + 256 * k
        shape([(-100, y), (-11, y + 16, 100, y), (100, y + 17), (0, y + 37, -100, y + 17)], N)
        for i in range(-7, 8):
            start(i * 13, y + 18 - 0.00085 * (13 * i) ** 2, 1, 44)
            rect(-4, -4, 8, 8, Q)
            circ(0, 0, 2, B)
            end()
        for j in [-5, 24]:
            curve([(-99, y + j), (0, y + j + 18, 99, y + j)], B, 1.3)
    oval(0, -157, 92, 22, N)
    oval(0, -159, 89, 18, F)
    oval(0, -160, 83, 15, W)
    oval(0, -161, 71, 12, "c2e4ec")
    oval(-5, -161, 29, 7, N)
    oval(3, -164, 20, 6, W)
    oval(6, -164, 12, 3, U)
    oval(0, -6, 51, 96, W)
    oval(0, -6, 51, 96, B, 2.5)
    oval(0, -6, 46, 91, U, 1)
    kai(0, lang(-40, -32), lang("青", "Blue"), lang(50, 30), N, 1.45)
    kai(0, 14, lang("霜", "Frost"), lang(52, 29), N, 1.45)
    kai(0, 59, lang("汽 水", "S O D A"), 16, B)


@lru_cache(1)
def pot():
    return layer(potterybody, width=232, height=380, scale=3)


def bluebead(x, y, r):
    if r <= 0.75:
        return
    stud(x, y, r, B, N, 1)
    circ(x - 1, y - r * 0.12, r * 0.81, F)
    circ(x - r * 0.35, y - r * 0.38, 0.29 * r, W)
    circ(x + 0.24 * r, y + r * 0.18, r * 0.29, "ccfbfa")
    if r>10:
        start(x,y,r)
        curve([(-.78,.15),(-.57,.92,.47,.87,.75,.22)],W,.047)
        circ(.08,-.61,.077,W)
        star(-.58,-.58,.21,W)
        end()


def vase(x, y, z, a, wet, t):
    start(x, y, z, a)
    C.save()
    C.translate(-116, -190)
    potterybody()
    C.restore()
    # Cobalt prunus sprays and moving kiln glaze.
    for sign in (-1,1):
        start(0,0)
        C.scale(sign,1)
        curve([(98,24),(69,-26,80,-60,43,-90)],B,2.1)
        curve([(73,-43),(80,-66,93,-81)],B,1.2)
        for xx,yy,sz in ((50,-83,.64),(68,-56,.72),(88,-76,.54),(86,-32,.3)):
            bluebud(xx,yy,sz,43+yy)
            circ(xx,yy,sz*4,"d29b53")
        curve([(4,-103),(21,-104,45,-89,48,-59)],"ce9856",1)
        curve([(4,93),(28,92,45,78,48,57)],"ce9856",1)
        end()
    xx=-74+19*sin(t*1.5)
    oval(xx,-16,7,118,"67ffffff")
    oval(xx+12,-54,2,71,"89ffffff")
    for j in range(2):
        star(61*j-22,-146+299*j,3+5*(.5+.5*sin(3*t+j*3)),W)
    for k in range(29):
        px = (-1) ** k * (88 - 10 * (k % 5))
        py = 131 * sin(947 * k)
        if px >= 74 and py > -51:
            continue
        bluebead(px, py, wet * (3.5 + 1.1 * (k % 5)))
    for k in range(2):
        flow=(t*.28+k*.5)%1
        y0=-91+222*ease(flow)
        r=wet*12*min(1,flow*8,(1-flow)*10)
        for j in range(1,5):
            bluebead(82+2*sin(j),y0-5*j,r*(.36-.06*j))
        bluebead(82,y0,r)
    end()


def glazeatom(x, y, z, a):
    start(x, y, z, a)
    for k in [-1, 1]:
        line(0, 0, 33 * k, 25, J, 4)
        stud(33 * k, 25, 14, Q, B)
        if z>1:
            bluebud(33*k,25,.58,-a)
        circ(33 * k - 4, 21, 4, W)
    stud(0, 0, 24, B, N)
    circ(-4, -5, 15, "4d8ec9")
    circ(-8, -8, 6, W)
    end()


def ceramic(idx, u, t):
    C.save()
    C.clipRect(R(0, 179, 540, 574))
    dish(270, 470, 1.07, 7 * t, idx in [0, 1, 2, 7])
    if idx in (0, 7):
        vase(269, 469, 1.24 + 0.052 * sin(2 * t), -13 + 5 * sin(t * 2), 1, t)
        for j in range(12):
            a = j * 2.399 + t * 0.39
            start(*xy(270, 470, a, 204 + 16 * sin(t * 2 + j)), 1, a * 57.3)
            C.scale(.25+.75*abs(cos(t*2+j)),1)
            shape([(0,-14),(-13,-5,-4,10,0,14),(9,3,9,-10,0,-14)], B if j%2 else "df8986")
            curve([(0,-12),(3,0,0,10)],Q,1.35)
            end()
    elif idx == 1:
        for j in range(2):
            x = 166 + j * 208
            vase(
                x,
                449 + 21 * (1 - ease(u * 4)),
                0.849,
                (-1) ** j * (9 - 9 * ease(u * 3)),
                j * ease((u - 0.22) * 1.7),
                t,
            )
            rect(x - 54, 611, 108, 49, N, 0, 24)
            kai(x, 635, lang(["常温", "冰镇"], ["Room temp.", "Cold"])[j], lang(25, 16), W)
    elif idx == 2:
        z = 1.2 + 3.1 * ease(u)
        vase(322 - 68 * z, 453, z, 3 * sin(t * 2), 1, t)
        k = 41 + 202 * ease((u - 0.26) * 1.44)
        circ(293, 471, k, U, 9)
        circ(293, 471, k - 6, N, 3)
        bluebead(293, 471, k * 0.74)
    elif idx == 6:
        # glasses in the plate's reflection
        willow(186, 603, 1.32, 24)
        start(270, 468, 1, 15 - 17 * ease(1.9 * u))
        curve([(-169, -15), (-93, -115, -24, -79)], B, 8)
        curve([(169, -15), (93, -115, 24, -79)], B, 8)
        curve([(-35, 0), (0, -17, 35, 0)], N, 9)
        for k in [-1, 1]:
            x = k * 91
            f = ease((u - 0.12) * 1.78)
            circ(x, 0, 81, f"{int(50 + 195 * f):02x}defaff")
            rng = Random(k + 8)
            for j in range(115):
                if j / 115 < f:
                    bluebead(
                        *xy(x, 0, rng.random() * tau, 76 * rng.random() ** 0.5), 1.1 + rng.random() * 2.8
                    )
            circ(x, 0, 82, N, 8)
            circ(x, 0, 85, U, 2)
            bluebud(k * 174, -7, 0.83)
        end()
        rect(155, 579, 230, 32, W, 0, 11)
        kai(270, 595, lang("冷镜片碰上暖湿空气", "Cold lenses, humid air"), lang(20, 18), N)
    else:
        C.save()
        C.clipPath(sk.Path.Circle(270, 470, 176), True)
        rect(76, 277, 106, 400, B)
        for k in range(31):
            x = 87 + 76 * abs(cos(k * 85))
            y = 321 + ((k * 71 - 30 * t) % 326)
            if abs(y - 461) > 44:
                circ(x, y, 3 + k % 5, Q, 0.95)
        if EN:
            kai(139, 456, "Soda", 22, W)
        else:
            kai(139, 444, "汽", 22, W)
            kai(139, 473, "水", 22, W)
        rect(179, 288, 20, 430, F)
        line(199, 290, 199, 650, N, 3)
        for j in range(10):
            bluebud(189, 314 + j * 34, 0.49, j * 32)
        kai(286, 337, lang("空气", "Air"), 22, N)
        for j in range(12):
            x = 218 + (j * 612 + t * 26) % 192
            y = 377 + (t * 23 + j * 791) % 211
            if idx==5 and (x<277 or 414<y<501):
                continue
            if idx == 3 and abs(x - 318) < 101 and abs(y - 553) < 24:
                continue
            if idx == 3 and abs(x - 312) < 94 and abs(y - 461) < 91:
                continue
            if idx == 4 and x > 238 and y < 551:
                continue
            glazeatom(x, y, 0.3, t * 30 + j * 90)
        if idx == 3:
            with closeup(C, 22, t, 319, 450, 87):
                glazeatom(319, 450, 1.35, 13 * cos(t * 2))
            kai(318, 553, lang("水分子", "Water molecule"), lang(23, 20), N)
        if idx == 4:
            temp = 26 - round(20 * ease((u - 0.19) * 1.49))
            rect(248, 373, 159, 168, W, 0, 27)
            rect(248, 373, 159, 168, B, 1.4, 27)
            kai(327, 410, lang("罐壁温度", "Can surface"), 21, N)
            for k in range(2):
                bluebud(269+116*k,395,.42,20*t+k)
            line(270,484,384,484,F,3)
            line(270,484,270+temp*3.8,484,B if temp<18 else V,3)
            circ(338,484,3.4,"cb9052")
            text(327, 458, f"{temp}°C", 40, B if temp < 18 else V)
            kai(327, 503, lang("露点18°C（例）", "Dew point 18°C"), lang(17, 16), N)
            if EN:
                kai(327, 524, "Example", 12, N)
        if idx in (4, 5):
            p = 1 if idx == 5 else ease((u - 0.49) * 2.92)
            v = u if idx == 5 else 0
            for y, r in [(361, 11), (416, 7), (551, 13), (598, 19)]:
                bluebead(199 + r * p, y, r * p)
            if v < 0.61:
                r = (9 + 19 * ease(v * 2)) * p
                for k in [-1, 1]:
                    bluebead(199 + r, 472 + k * (40 - 18 * ease(v * 2)), r)
            else:
                yy=472+86*ease((u-.72)*3.54)
                start(199,yy)
                q=.16*(1-ease((u-.61)*4))*cos((u-.61)*42)
                C.scale(1-q,1+q)
                bluebead(40,0,40)
                bluebud(48,7,.59,2*(yy-472))
                end()
            if idx == 5:
                rect(282, 428, 129, 58, N, 0, 29)
                kai(346, 457, lang("汇成水滴", "Drops form"), lang(23, 18), W)
        end()
        circ(270, 470, 176, B, 1.5)
    end()


# 23 Turquoise, malachite and ochre on an earthen mural
H = "214f52"
Y = "eab35e"
O = "af492c"
X = "7f392b"
Z = "fbd7a7"
RUS = "673226"
TEAL = "56968a"
JADE = "35736c"
GOLD = "f4c981"
ON = "302b33"


def lotus(x, y, z):
    start(x, y, z)
    for j in range(6):
        for k in [1, -1]:
            start(0, 0, 1, (5 - j) * k * 16)
            polygon(
                [(0, 5), (-34, -15, -17, -54, 0, -78), (19, -55, 31, -17, 0, 5)],
                [O, "e5915f", "edb888", X, "edb888", Z][j],
                RUS,
                1.3,
            )
            curve([(0, -65), (4, -39, -6, -15, 0, 0)], Y, 1.5)
            end()
    oval(0, 2, 44, 10, X)
    oval(0, 0, 42, 9, Y)
    for i in [-2, -1, 0, 1, 2]:
        oval(i * 14, 0, 2, 4, X)
    end()


def cloud(x, y, z, a, c):
    start(x, y, z, a)
    path = [
        (-112, 18),
        (-64, 8, -79, -21, -27, -13),
        (-11, -62, 22, -43, 21, -32),
        (62, -48, 47, -1, 85, -9),
        (116, -18, 108, 14, 129, 9),
        (82, 28, 35, 11, 2, 21),
        (-32, 33, -62, 8, -112, 18),
    ]
    polygon(path, c, X, 1.25)
    curve(
        [(-61, 7), (-36, -9, -4, 11, 17, -11), (39, -41, -16, -45, -8, -11), (-5, -2, 12, -4, 8, -17)],
        GOLD,
        2,
    )
    curve([(0, 8), (25, -9, 39, -19, 52, -5), (67, 10, 91, 0, 107, 7)], GOLD, 2)
    end()


def wheel(x, y, r, a, outer=True):
    start(x, y, r / 200, a)
    for i, c in enumerate([RUS, O, Y, H, TEAL, GOLD, H]):
        circ(0, 0, 200 - i * 5, c)
    for j in range(28):
        C.rotate(360 / 28)
        start(0, -182, 0.53)
        polygon([(0, -18), (-18, 0), (0, 18), (18, 0)], O, Y, 2)
        circ(0, 0, 6, GOLD)
        end()
    for j in range(16):
        C.rotate(22.5)
        polygon(
            [(0, -101), (-25, -117, -23, -136, 0, -166), (27, -142, 24, -119, 0, -101)],
            "eda362",
            RUS,
            1.8,
        )
        polygon([(0, -107), (-16, -121, -18, -125, 0, -150), (18, -125, 16, -121, 0, -107)], O, GOLD, 1)
        oval(0, -123, 4, 10, Y)
    for j in range(12):
        C.rotate(30)
        polygon([(0, -27), (-40, -56, 0, -115), (40, -56, 0, -27)], JADE, GOLD, 2)
        oval(0, -95, 4, 7, Y)
    hexast(0, 0, 52, O, Y, X)
    end()


def desert(idx):
    rect(0, 0, 540, 960, H)
    rng = Random(312)
    for k in range(130):
        x = rng.uniform(0, 540)
        y = rng.uniform(25, 910)
        star(x, y, rng.uniform(1, 4), Y, 4, 0.21)
    wheel(268, 442, 286, 0)
    cloud(65, 259, 0.85, -9, JADE)
    cloud(451, 255, 0.71, 4, JADE)
    cloud(89, 693, 1, 2, JADE)
    cloud(421, 712, 0.95, -4, JADE)
    for s in [-1, 1]:
        start(270, 0)
        C.scale(s, 1)
        for j in range(10):
            start(250, 44 + j * 87, 1, 23 if j % 2 else -23)
            oval(0, 0, 5, 22, Y)
            end()
        for j in range(30):
            circ(258, j * 31, 2, Y)
        end()
    for y0 in [0, 879]:
        rect(0, y0, 540, 78, X)
        rect(0, y0 + 6, 540, 68, O)
        for j in range(11):
            x = j * 54
            polygon([(x - 32, y0 + 42), (x, y0 + 11), (x + 31, y0 + 42), (x, y0 + 72)], TEAL, Y, 1)
            hexast(x, y0 + 42, 22, Y, O, H)
        for h in [2, 8, 72, 77]:
            line(0, y0 + h, 540, y0 + h, Y, 1.6)
    for y0 in [755, 868]:
        line(63, y0, 477, y0, Y)
        for x in [55, 485]:
            hexast(x, y0, 9, Y, H, X)
    for xx in [46, 494]:
        lotus(xx, 831, 0.39)
    name = lang(
        [
            "冰汽水也会冒汗？",
            "看哪一罐湿了",
            "飞入一滴水",
            "空气也含水",
            "临界露点",
            "水珠汇合",
            "眼镜起雾",
            "水来自空气",
        ],
        [
            "Why do cans sweat?",
            "Which can gets wet?",
            "Into the drop",
            "Water in the air",
            "The dew point",
            "Drops merge",
            "Foggy glasses",
            "Water from the air",
        ],
    )[idx]
    kai(270, 128, name, lang(min(50, 410 / len(name)), 50), GOLD, 1.65)
    for i in range(3):
        oval(270 + (i - 1) * 23, 174, 6, 3, Y)


def scarf(x, y, angle, bend, t, z):
    start(x, y, z, angle)
    for j, co in enumerate([X, O, GOLD]):
        points = []
        for k in range(42):
            f = k / 41
            xx = 92 * sin(2 * pi * f + t * 1.8) * f + 119 * sin(2.8 * pi * f) + bend * f
            yy = 344 * f + 48 * cos(f * tau * 1.5 + t)
            points.append((xx, yy))
        curve(points, co, [21, 17, 2][j])
    end()


def apsara(x, y, z, a, t, fog=None):
    start(x, y, z, a)
    # gliding skirt, tilted hips, scalloped belt
    polygon(
        [(-37, 42), (11, 32), (33, 129), (-12, 190), (-96, 184), (-145, 224), (-127, 167), (-32, 134)],
        O,
        RUS,
        3,
    )
    for j in range(5):
        curve(
            [
                (11 - j * 8, 70),
                (-7 - j * 4, 139, -12 - j * 11, 140, -57 - j * 9, 158),
                (-96 - j * 5, 163, -118 - j * 5, 181),
            ],
            Y,
            3,
        )
    polygon([(-49, 23), (-20, 4), (11, 5), (38, 16), (43, 66), (16, 85), (-30, 67)], Z, X, 2)
    for k in [1, -1]:
        start(1, 12)
        C.scale(k, 1)
        if k == 1:
            polygon(
                [(22, 4), (52, 11), (92, -40), (144, -55), (145, -46), (104, -29), (53, 27), (19, 21)],
                Z,
                X,
            )
            start(139, -53, 1, 9 * sin(t * 3))
        else:
            polygon(
                [
                    (29, 7),
                    (45, 13),
                    (88, 42),
                    (125, 9),
                    (142, 1),
                    (136, 21),
                    (96, 64),
                    (81, 64),
                    (35, 34),
                ],
                Z,
                X,
            )
            start(127, 5, 1, 21 * sin(t * 3) - 56)
        for j in range(4):
            line(0, 3 - j, 18 + cos(j) * 7, -3 - j * 5, Z, 5)
        line(0, -7, 1, 11, Y, 4)
        end()
        end()
    polygon([(-41, 30), (-12, 12, 19, 49, 37, 12), (47, 34), (29, 69), (-28, 65)], TEAL, X, 2.5)
    curve([(-32, 21), (-11, 68, 16, 74, 29, 24)], Y, 5)
    for j in range(7):
        circ(-31 + j * 10, 60 + 7 * sin(j * 0.57), 4, GOLD)
    # Halo, top knot and earrings
    start(-1, -38, 1, -a * 0.39 + 6 * sin(t * 2))
    stud(0, -4, 73, H, Y, 3)
    circ(0, -4, 67, GOLD, 1.4)
    oval(-16, -56, 27, 38, ON)
    oval(1, -10, 51, 50, ON)
    for j in range(4):
        curve([(-21, -89 + j * 3), (-46, -75, -28, -48, -6, -42)], "81523b", 0.8)
    for k in [-1, 1]:
        oval(k * 39, -4, 9, 12, Z)
        line(k * 42, 4, k * 47, 33, GOLD, 2)
        stud(k * 47, 36, 5, Y, RUS, 1)
    polygon(
        [
            (-37, -19),
            (-34, 10, -20, 34, 2, 39),
            (25, 38, 42, 10, 38, -19),
            (26, -23, 5, -32, -4, -46),
            (-8, -34, -23, -24, -37, -19),
        ],
        Z,
        X,
        1.45,
    )
    for k in [-1, 1]:
        curve([(k * 7, -12), (k * 17, -21, k * 29, -15)], ON, 2.6)
        curve([(k * 8, -5), (k * 22, 1, k * 30, -7)], RUS, 2)
        oval(k * 21, 5, 5, 2, "d7805c")
    curve([(-5, 16), (2, 20, 9, 14)], O, 3.5)
    line(0, -4, -1, 6, X, 0.8)
    star(0, -21, 4, O)
    curve([(-42, -25), (-36, -71, 31, -74, 47, -21)], Y, 6)
    hexast(-8, -57, 16, Y, GOLD, X)
    for j in [-1, 1]:
        hexast(j * 29, -41, 11, O, GOLD, X)
    if fog != None:
        line(-5, -3, 5, -3, X, 3)
        for k in [-1, 1]:
            xx = k * 20
            circ(xx, -2, 16, f"{int(243 * fog):02x}ecf8d6")
            circ(xx, -2, 17, ON, 2.25)
            rng = Random(k + 3)
            for j in range(55):
                if j / 55 < fog:
                    circ(
                        *xy(xx, -2, rng.random() * tau, 15 * sqrt01(rng.random())),
                        0.67 + 0.21 * (j % 3),
                        TEAL,
                    )
    end()
    end()


def sqrt01(a):
    return a**0.5


def gem(x, y, r):
    if r < 1:
        return
    stud(x, y, r, "4fa5a0", H, 2)
    circ(x, y, r * 0.77, "7fd8cb")
    circ(x - r * 0.33, y - r * 0.39, r * 0.25, Q)
    circ(x + r * 0.29, y + r * 0.24, r * 0.17, W)
    if r>10:
        start(x,y,r)
        curve([(-.78,.15),(-.57,.92,.47,.87,.75,.22)],GOLD,.047)
        circ(.08,-.61,.077,GOLD)
        star(-.58,-.58,.21,GOLD)
        end()


def urn(x, y, z, a, t, wet=1):
    start(x, y, z, a)
    oval(0, 144, 75, 14, X)
    rect(-88, -154, 176, 302, O, 0, 35)
    rect(-88, -154, 176, 302, X, 3, 35)
    oval(0, -142, 77, 17, Y)
    oval(0, -142, 77, 17, RUS, 2)
    oval(0, -143, 67, 12, Z)
    oval(4, -144, 23, 6, X)
    oval(9, -145, 13, 4, GOLD)
    for j in range(2):
        yy = -103 + 211 * j
        rect(-87, yy - 17, 174, 36, H)
        for i in range(-4, 5):
            polygon(
                [(i * 19 - 10, yy), (i * 19, yy - 13), (i * 19 + 10, yy), (i * 19, yy + 13)], TEAL, Y, 1.3
            )
            circ(i * 19, yy, 3, Y)
        for off in [-18, 18]:
            line(-86, yy + off, 86, yy + off, Y, 2)
    for side in (-1,1):
        for up in (-1,1):
            start(0,0)
            C.scale(side,up)
            shape([(38,82),(71,69,83,36),(83,82)],H)
            curve([(44,80),(68,76,84,50,77,71),(72,84,61,74,71,70)],GOLD,1.6)
            star(57,80,3,Y)
            end()
    wheel(0, 0, 83, t * 4)
    stud(0, 0, 47, RUS, Y, 2)
    kai(0, -1, lang("露", "Dew"), lang(58, 30), GOLD, 1.5)
    for j in range(24):
        a=tau*j/24+t*.07
        circ(48*cos(a),48*sin(a),1.6,GOLD)
    for j in range(2):
        star(51*cos(1.3*t+j*pi),51*sin(1.3*t+j*pi),7+4*sin(j+3*t),"fff9b7")
    for side in (-1,1):
        start(side*77,119,1,side*8*sin(t*3))
        # Individual strands follow the beaded cord with a short lag.
        for n in range(7):
            circ(0,n*6,2.8,GOLD if n%2 else TEAL)
        for q in range(-3,4):
            curve([(0,38),(q+side*3*sin(t*3-.35),49,
                   q*2+side*7*sin(t*3-.8),62-abs(q))],Y if q%2 else O,2)
        stud(0,38,6,TEAL,Y)
        end()
    for j in range(26):
        xx = (-1) ** j * (52 + 22 * sin(j * 461))
        yy = 119 * sin(j * 26)
        if (abs(xx) < 48 and abs(yy) < 59) or xx > 55:
            continue
        gem(xx, yy, wet * (3.5 + j % 5))
    for j in range(2):
        p = (t * 0.36 + j * 0.5) % 1
        gem(62, -103 + 218 * ease(p), 13 * wet * sin(p * pi) ** 0.34)
    end()


def mural_atom(x, y, z, a):
    start(x, y, z, a)
    for k in [-1, 1]:
        line(0, 0, 29 * k, 22, Y, 5)
        stud(29 * k, 22, 14, Z, X)
        if z>1:
            circ(29*k,22,10,O,.85)
            hexast(29*k,22,9,O,GOLD,X,30)
    stud(0, 0, 20, O, Y)
    star(0, 0, 14, GOLD, 6, 0.6)
    end()


def scroll(idx, u, t):
    C.save()
    C.clipRect(R(8, 184, 524, 565))
    for k in [-1, 1]:
        cloud(270 + k * 215, 373 + 106 * k + 19 * sin(t * 2 + k), 1.02, 5 * k, Z)
    if idx in (0, 7):
        scarf(118, 369, 4, 91, t, 1.06)
        scarf(265, 277, 31, 223, t + 2.3, 1.18)
        apsara(148 + 9 * cos(t * 1.6), 388 + 11 * sin(t * 2), 1.31, 17, t)
        lotus(352, 731, 2.29)
        urn(342, 456 - 15 * cos(t * 2), 1.24, -7 + 4 * sin(t), t)
        for j in range(19):
            start(33 + (t * 63 + j * 132) % 478, 564 + 153 * sin(t + j), 1, t * 111 + j * 44)
            oval(0, 0, 3, 8, "ffae78")
            end()
    elif idx == 1:
        for j in range(2):
            x = 159 + j * 224
            lotus(x, 658, 1.41)
            urn(x, 436 + 16 * cos(t * 2 + j), 1.02, 0, t, ease((u - 0.25) * 1.56) * j)
            rect(x - 58, 683, 116, 43, H, 0, 20)
            kai(x, 704, lang(["常温", "冰镇"], ["Room temp.", "Cold"])[j], lang(26, 15), GOLD)
    elif idx == 2:
        z = 1.06 + 2.69 * ease(u)
        urn(270 - 56 * z, 481, z, 3.6, t)
        wheel(302, 461, 65 + 222 * ease((u - 0.39) * 1.83), 80 * t)
        gem(302, 461, 40 + 114 * ease(u))
    elif idx == 6:
        scarf(116, 318, 10, 67, t + 1, 1.12)
        scarf(430, 293, -6, -43, t, 1.34)
        apsara(262 + 8 * sin(t * 1.3), 548 + 11 * sin(t * 3), 2.21, 2, t, ease((u - 0.12) * 1.68))
        lotus(270, 782, 1.22)
    else:
        stud(270, 456, 232, H, Y, 4)
        circ(270, 456, 224, GOLD, 1)
        C.save()
        C.clipPath(sk.Path.Circle(270, 456, 218), True)
        rect(41, 574, 469, 120, O)
        for j in range(24):
            x = 106 + 14 * j
            y = 588 + (49 * j - t * 22) % 91
            if abs(x - 270) > 50:
                circ(x, y, 3 + j % 4, GOLD, 1)
        for i in range(13):
            x = 82 + i * 31
            polygon([(x - 16, 558), (x, 544), (x + 16, 558), (x, 574)], TEAL, Y, 1)
            circ(x, 558, 4, Y)
        for j in range(22):
            x = 97 + 346 * ((j * 0.178 + t * 0.042) % 1)
            y = 317 + 178 * abs(cos(t + j * 1.4))
            if idx == 3 and abs(x - 270) < lang(114, 130):
                continue
            if idx == 4 and x > 158 and x < 382:
                continue
            if idx == 5 and abs(x - 270) < lang(67, 84):
                continue
            mural_atom(x, y, 0.35, t * 52 + j)
        kai(271, 282, lang("罐外空气", "Air outside"), 25, Z)
        kai(270, 616, lang("汽水", "Soda"), 23, Z)
        if idx == 3:
            # Gilded dotted nimbus, laid out like the medallion on the vessel.
            for j in range(48):
                angle=t*.17+j*tau/48
                circ(270+103*cos(angle),392+86*sin(angle),2.8 if j%4==0 else 1.1,Y)
            with closeup(C, 23, t, 270, 392, 105):
                mural_atom(270, 386, 1.88, 20 * sin(t))
            kai(270, 506, lang("水分子", "Water molecule"), 27, GOLD)
        if idx == 4:
            tmp = 26 - round(20 * ease((u - 0.19) * 1.52))
            rect(170, 312, 200, 190, RUS, 0, 55)
            rect(170, 312, 200, 190, Y, 2.2, 55)
            kai(270, 354, lang("罐壁温度", "Can surface"), 25, Z)
            for j in range(15):
                x0=200+10*j
                shape([(x0-4,442),(x0,438),(x0+4,442),(x0,446)],(T if tmp<18 else GOLD) if j*2<tmp else "8f5144")
            line(290,436,290,449,Z,1)
            text(270, 411, f"{tmp}°C", 44, T if tmp < 18 else GOLD)
            kai(270, 466, lang("露点18°C（例）", "Dew point 18°C"), lang(21, 19), Z)
            if EN:
                kai(270, 486, "Example", 13, Z)
        if idx in (4, 5):
            q = 1 if idx == 5 else ease((u - 0.46) * 2.87)
            p = u if idx == 5 else 0
            if idx == 5:
                kai(269, 356, lang("凝结", "Drops form"), lang(31, 23), Z)
                for j in range(3):
                    f=(t+j*.33)%1
                    mural_atom(270+(j-1)*(47-30*f),396+(92-26*ease(p*2))*f,.54*(1-ease((f-.8)*5)),t*41+j)
            for x, r in [(135, 19), (176, 9), (351, 15), (393, 6)]:
                gem(x, 543 - r * q, r * q)
            if p < 0.605:
                r = (10 + 18 * ease(p * 1.8)) * q
                for k in [-1, 1]:
                    gem(270 + k * (44 - 24 * ease(p * 2)), 544 - r, r)
            else:
                start(270,544)
                wave=.23*cos((p-.605)*50)*(1-ease((p-.605)*3.7))
                C.scale(1+wave,1/(1+wave))
                gem(0,-39,39)
                for j in range(8):
                    ang=t*.72+j*tau/8
                    circ(21*cos(ang),-39+21*sin(ang),1.9,GOLD)
                end()
        end()
        lotus(270, 745, 1.2)
    end()
