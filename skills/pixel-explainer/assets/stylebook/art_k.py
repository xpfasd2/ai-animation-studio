"""Frostfold Cabin and Drip Crew. All art drawn here, at 2x logical size."""

from PIL import Image
import numpy as np
import skia as sk
import os
from math import sin, cos, tau, pi, sqrt
from random import Random
from functools import lru_cache as cache

if __package__:
    from .font_paths import font_path
    from .meniscus import joining
    from .can_optics import opening
    from .condensate import condensate
    from .vapor import closeup
else:
    from font_paths import font_path
    from meniscus import joining
    from can_optics import opening
    from condensate import condensate
    from vapor import closeup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"


def lang(zh, en):
    return en if EN else zh


BG = "181745"
Q = "182942"
SN = "fffaf1"
YL = "ffdb66"
TN = "6bd8ef"
SK = "267fbe"
CO = "f94c42"


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


@cache(650)
def p(c, w=0):
    v = sk.Paint(AntiAlias=True, Color=int(("ff" if len(c) == 6 else "") + c, 16))
    if w:
        v.setStyle(sk.Paint.kStroke_Style)
        v.setStrokeJoin(sk.Paint.kRound_Join)
        v.setStrokeCap(sk.Paint.kRound_Cap)
        v.setStrokeWidth(w)
    return v


def line(x, y, u, v, c, w=0.86):
    g.drawLine(x, y, u, v, p(c, w))


def ellipse(x, y, a, b, c, w=0):
    g.drawOval(sk.Rect.MakeXYWH(x - a, y - b, a * 2, b * 2), p(c, w))


def dot(x, y, a, c, w=0):
    g.drawCircle(x, y, a, p(c, w))


def rect(x, y, w, h, c, r=0, s=0):
    g.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, p(c, s))


def trace(pts, c, w=0, close=True):
    path = sk.Path()
    path.moveTo(*pts[0])
    for pt in pts[1:]:
        if len(pt) == 2:
            path.lineTo(*pt)
        elif len(pt) == 4:
            path.quadTo(*pt)
        else:
            path.cubicTo(*pt)
    if close:
        path.close()
    g.drawPath(path, p(c, w))


def pie(pts, c, x, y):
    for n, pt in enumerate(pts):
        trace([(x, y), pt, pts[(n + 1) % len(pts)]], c[n % len(c)])


def tr(x, y, s=1, a=0):
    g.save()
    g.translate(x, y)
    g.rotate(a)
    g.scale(s, s)


def reg(x, y, w, h, n, a=0):
    return [(x + w * cos(a + i * tau / n), y + h * sin(a + i * tau / n)) for i in range(n)]


def star(x, y, a, c):
    trace(
        [
            (x, y - a),
            (x + a * 0.16, y - a * 0.14),
            (x + a * 0.74, y),
            (x + a * 0.11, y + a * 0.17),
            (x, y + a),
            (x - a * 0.22, y + a * 0.21),
            (x - a * 0.74, y),
            (x - a * 0.17, y - a * 0.14),
        ],
        c,
    )


@cache(25)
def fac(name):
    return sk.Typeface.MakeFromFile(font_path(name))


@cache(110)
def fnt(name, z):
    f = sk.Font(fac(name), z)
    f.setSubpixel(True)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def txt(x, y, t, z, c, font="msyhbd.ttc", w=0):
    if EN and font == "msyhbd.ttc":
        font = "arialbd.ttf"
        if y in (122, 125):
            z = min(z, z * 419 / fnt(font, z).measureText(t))
    f = fnt(font, z)
    g.drawString(t, x - f.measureText(t) / 2, y, f, p(c, w))


def card(x, y, t, z, c, edge, font="msyhbd.ttc", w=4):
    txt(x, y, t, z, edge, font, w)
    txt(x, y, t, z, c, font)


@cache(3)
def fiber(n):
    rng = np.random.default_rng(n)
    a = rng.normal(14, 12, (1920, 1080)).clip(0, 54).astype("uint8")
    return Image.fromarray(a)


@cache(2)
def background(n):
    global g
    sf = sk.Surface(1080, 1920)
    g = sf.getCanvas()
    g.scale(2, 2)
    if n == 27:
        cabin()
    else:
        graff()
    return sf.makeImageSnapshot().toarray(colorType=sk.kBGRA_8888_ColorType)


if __package__:
    from .cooling import cooling
else:
    from cooling import cooling


@cooling
def draw(n, idx, u, t):
    global g
    a = background(n).copy()
    sf = sk.Surface(a)
    g = sf.getCanvas()
    g.scale(2, 2)
    if n == 27:
        polar(idx, u, t)
    else:
        drip(idx, u, t)
    im = Image.frombytes("RGB", (1080, 1920), a, "raw", "BGRX")
    im.paste((51, 30, 65) if n == 27 else (15, 16, 21), (0, 0, 1080, 1920), fiber(n))
    return im


def cabin():
    # smoked oak interior
    rng = Random(3)
    for i in range(10):
        x = i * 55
        rect(x, 0, 55, 960, ["9b493a", "ae5338", "bc6340"][i % 3])
        for j in range(10):
            y = rng.randrange(900)
            line(x + rng.uniform(3, 50), y, x + rng.uniform(3, 50), y + 70, "56ffbf6c", 0.65)
        line(x, 0, x, 960, "653341", 3)
    ellipse(270, 354, 352, 398, "632b39")
    ellipse(270, 346, 342, 392, "ee8044")
    ellipse(270, 346, 333, 382, "381c39")
    ellipse(270, 346, 320, 371, "ffbf76")
    g.save()
    g.clipPath(sk.Path.Oval(sk.Rect.MakeXYWH(-44, -18, 628, 726)), True)
    g.drawPaint(
        sk.Paint(
            Shader=sk.GradientShader.MakeLinear(
                [(0, 80), (0, 550)], [0xFF181A55, 0xFF1B497E, 0xFF43ABC5, 0xFF7EEFEA, 0xFFF8E1EB]
            )
        )
    )
    for k in range(22):
        a = k * pi / 11 + 0.15
        x = 270 + 360 * sin(a)
        y = 395 + 225 * cos(a)
        trace([(248, 473), (x, y), (270 + 360 * sin(a + 0.20), 395 + 225 * cos(a + 0.20))], "1946ccf9")
    # Aurora veils
    for j in range(2):
        for i in range(80):
            x = i * 8 - 50
            y = 270 + 93 * sin(3 + x * 0.009 + j * 3) + 22 * cos(x * 0.035) + j * 72
            h = 81 + 34 * cos(0.1 * x) + 30 * sin(0.05 * x)
            z = sk.GradientShader.MakeLinear(
                [(x, y), (x, y - h)], [0xA01FFFF2 if not j else 0xAA8A88FC, 0x001E478F]
            )
            path = sk.Path()
            path.moveTo(x, y)
            path.lineTo(x + 12, y + 2)
            path.lineTo(x + 50, y - h)
            path.lineTo(x + 29, y - h)
            path.close()
            g.drawPath(path, sk.Paint(Shader=z, AntiAlias=True))
    for j in range(130):
        x = rng.random() * 550
        y = rng.random() * 411
        star(x, y, 1 + rng.random() ** 4 * 4, "baffffff")
    dot(445, 243, 47, "27fffef7")
    dot(445, 243, 35, "fff9db")
    for x, y, w in [(63, 305, 180), (479, 321, 170), (328, 272, 155), (236, 331, 159), (113, 379, 157)]:
        pts = [(x - w, 557), (x - w * 0.68, y + 80), (x, y), (x + w * 0.44, y + 61), (x + w, 540)]
        pie(pts, ["2d528a", "cdf9ff", "66aeda", "5e70a1", "b3edff"], x - 22, 462)
        trace([pts[2], (x - 13, y + 72), (x - 29, y + 52), (x - 55, y + 94), pts[1]], "e9fdff")
        trace([pts[2], (x + 44, y + 78), (x + 49, y + 56), pts[3]], "9effed")
    rect(0, 511, 540, 150, "5c8cc0")
    for j in range(34):
        y = rng.randrange(513, 616)
        x = rng.randrange(540)
        trace([(x - 62, y), (x + 89, y - 4), (x + 31, y + 7)], rng.choice(["b3dcfc", "a4e3fc", "46a6c6"]))
    for x, y, w in [(49, 533, 71), (303, 506, 100), (503, 496, 83)]:
        pie(
            [
                (x - w, y),
                (x - w * 0.75, y - 21),
                (x + w * 0.54, y - 15),
                (x + w, y),
                (x + w * 0.67, y + 16),
                (x - w * 0.84, y + 16),
            ],
            ["e8ffff", "fbffff", "c6f6ff", "2e749f", "42a5c4", "5485b5"],
            x + 13,
            y - 3,
        )
    g.restore()
    for x, s in [(13, -1), (527, 1)]:
        for j in range(2):
            y = 178 + j * 352
            tr(x, y, 0.87, s * 7)
            trace([(-100, -64), (16, -33), (25, 21), (41, 35), (-8, 40), (-64, 21)], "ffcc68")
            g.restore()
    for y in range(629, 966, 56):
        rect(0, y, 540, 56, "eda46b" if y % 3 else "ffc379")
        line(0, y, 540, y, "854340", 3)
        line(0, y + 3, 540, y + 3, "ffe299", 2)
        for k in range(15):
            x = rng.randrange(-36, 540)
            yy = y + rng.randrange(8, 50)
            line(x, yy, x + rng.randrange(13, 100), yy + 1, "65a74a34", 0.8)
    for y in (769, 879):
        rect(0, y, 540, 93, "c34a38" if y == 769 else "96453f")
    for x in range(-30, 560, 38):
        for y in (767, 869, 929):
            trace([(x, y), (x + 15, y + 9), (x + 30, y), (x + 15, y - 9)], "ffd997")
            trace([(x + 15, y + 9), (x + 30, y), (x + 15, y - 9)], "ff915b")
    for x in range(20, 550, 51):
        star(x, 898, 13, "e8854b")


def gem(x, y, r, t):
    if r < 0.9:
        return
    pts = reg(x, y, r, r * 1.15, 7, -pi / 2)
    trace(pts, "ebffff", 2)
    pie(
        pts,
        ["cfffff", "79d9f1", "418cce", "1856ac", "3ca9ef", "9ae9ff", "f1ffff"],
        x - 0.19 * r,
        y - 0.06 * r,
    )
    if r > 7:
        trace(reg(x,y,r*.66,r*.75,7,-pi/2),"9bffffff",.8)
        star(x - 0.34 * r, y - 0.49 * r, r * (0.24 + 0.17 * sin(x + t * 4)), SN)


def peng(x, y, s, t, fog=None, side=1):
    tr(x, y, s, 3 * sin(t * 1.6))
    g.scale(side, 1)
    for j in [-1, 1]:
        pie(
            [(j * 61, 92), (j * 38, 82), (j * 10, 115), (j * 70, 115), (j * 87, 107)],
            ["ffb83a", "ee7a1c", "e66625", "ce452d", "f99535"],
            j * 47,
            104,
        )
    pie(
        [(-69, 88), (-82, 43), (-51, -62), (43, -62), (84, 49), (54, 103), (-21, 109)],
        ["202851", "152048", "2b4270", "191d40", "283c73", "1d2e59", "10193b"],
        0,
        25,
    )
    pie(
        [(-47, 71), (-40, -17), (26, -30), (65, 53), (44, 88), (-11, 97)],
        [SN, "b3d5f1", "e8fbff", "a4cbed", "b6e3fc", "edfffc"],
        11,
        36,
    )
    for j in [-1, 1]:
        tr(58 * j, 16, 1, j * (12 + 13 * sin(t * 4)))
        pie(
            [(j * 2, -23), (j * 19, 7), (j * 33, 75), (j * 9, 54), (0, 11)],
            ["3a577f", "253963", "192e57", "1c2351", "51618b"],
            j * 12,
            18,
        )
        g.restore()
    # Fold the tail around the knot, a beat behind the flippers.
    tr(53,0,1,-11*sin(t*4-.83))
    g.translate(-53,0)
    pie(
        [(53, 0), (37, 17), (51, 58), (68, 79), (76, 42)],
        ["c13338", "8c2d30", "ff6035", "ef3f2b", "d82c28"],
        54,
        24,
    )
    for y0 in [53, 61]:
        line(60, y0, 71, y0 - 7, "ffd365", 4)
    g.restore()
    pie(
        [(-67, -15), (-70, 1), (-13, 22), (57, 8), (59, -13)],
        ["e83332", "de4830", "ff884c", "ff6037", "be3532"],
        -16,
        5,
    )
    tr(4, -67 + 3 * cos(t * 3), 1, 3 * sin(t * 2))
    h = [(-78, -24), (-36, -69), (24, -72), (76, -36), (88, 24), (45, 69), (-17, 70), (-78, 36)]
    pie(h, ["2e426a", "4f668a", "17264e", "233458", "202749", "171f39", "202c55", "35517f"], 0, 3)
    pie(
        [(-49, 9), (-28, -32), (12, -17), (48, -37), (74, 2), (64, 40), (20, 63), (-24, 58), (-52, 38)],
        ["d8f5ff", SN, "d9eef5", SN, "b3d4ea", "f5fffb", "c9ecfe", "cae6f8", "f8fffb"],
        10,
        22,
    )
    if fog != None:
        line(-10, 7, 36, 5, BG, 7)
    for j in [-1, 1]:
        xx = 11 + j * 32
        if sin(3 * t) > 0.972:
            line(xx - 7, 2, xx + 6, 2, BG, 4)
        else:
            dot(xx, 4, 9, BG)
            dot(xx + 2, 1, 3, SN)
        pie(reg(xx, 24, 11, 5, 6), ["ff9879", "ff8764"], xx, 24)
        if fog != None:
            pts = reg(xx, 3, 31, 30, 10)
            condensate(g, 27, j, xx, 3, 29, t - 23)
            trace(pts, BG, 4)
            line(xx - 20, -7, xx - 8, -18, SN, 2)
    pie([(1, 15), (17, 9), (31, 16), (14, 30)], ["ef8d29", "ffcc50", "f78e17", "dd5924"], 13, 19)
    g.restore()
    g.restore()


def can27(x, y, z, t, wet, rot=0):
    tr(x, y, z, rot)
    pie(reg(0, 148, 78, 17, 10), ["afb4db", "eef9ff", "658bba", "7b8abc", "7895c2"], 0, 142)
    sections = [-92, -78, -46, 1, 48, 78, 92]
    for j, (a, b) in enumerate(zip(sections, sections[1:])):
        f = lambda x: 10 * abs(x / 92) ** 2
        top = -139 - f(a)
        r = -139 - f(b)
        trace(
            [(a, top), (b, r), (b, 152 - f(b)), (a, 152 - f(a))],
            ["b8273c", "f04833", "ff6538", "f1482f", "d33336", "9d2636"][j],
        )
        line(a, top, a, 151 - f(a), "70ffb25d", 0.8)
    pie(
        [(-92, -138), (-79, -153), (75, -153), (92, -138), (48, -128), (-40, -128)],
        ["fd7b4a", "c5363d", "b92e39", "ce3135", "ff6742", "ffa667"],
        17,
        -141,
    )
    for i, (w, h, c) in enumerate(
        [(83, 18, "7999c0"), (84, 16, "daebff"), (77, 14, "879ec3"), (71, 12, "c9ddf3")]
    ):
        trace(reg(0, -153 - i * 2, w, h, 14), c)
    trace(reg(-11, -156, 25, 7, 9), BG, 1)
    trace(reg(6, -161, 24, 6, 10), SN)
    trace(reg(14, -161, 11, 3, 10), Q)
    txt(0, -75, "FOLD", 38, SN, "georgiab.ttf")
    txt(0, -53, "P O L A R    F I Z Z", 11, "fff5ac", "arialbd.ttf")
    dot(0, 20, 52, YL)
    # Folded rays emerge behind the alpine cutout.
    for j in range(13):
        a=-.20-tau*j/27
        trace([(52*cos(a-.075),20+52*sin(a-.075)),(61*cos(a),20+61*sin(a)),(52*cos(a+.075),20+52*sin(a+.075))],"ffeab3")
    for j in range(12):
        px=-77+j*14
        pie(reg(px,-112,5,7,4),["ffad70",SN,"ffb562",YL],px,-112)
    for j in range(11):
        px=-81+j*16
        star(px,108,2.7+1.7*sin(t*4+j),SN)
    for a, b, h in [(-44, 40, 39), (34, 39, 65), (0, 73, 75)]:
        tr(a,b)
        g.scale(1,1+.07*sin(2.4*t+a*.025))
        g.translate(-a,-b)
        trace([(a-38,b+17),(a+6,b-h+4),(a+51,b+20)],"78302656")
        pie([(a - 44, b + 18), (a, b - h), (a + 47, b + 20)], ["e7f8ff", "61c4d9", "2869a8"], a - 4, b)
        trace(
            [
                (a - 17, b - h + 26),
                (a, b - h),
                (a + 16, b - h + 24),
                (a + 3, b - h + 16),
                (a - 5, b - h + 24),
            ],
            SN,
        )
        line(a,b-h,a-4,b,"90ffffff",1.1)
        g.restore()
    for j in range(3):
        pts = [(-92+23*i,69+j*9+(-1)**i*5+3*sin(t*3+i-j*.5)) for i in range(9)]
        trace(pts + [(92, 101), (-92, 101)], ["2581b4", "5bc1cf", "caf5ec"][j])
    for j in range(8):
        px=-81+23*j
        dy=3*sin(t*3+j+.5)
        trace([(px-8,71+dy),(px,66+dy),(px+7,71+dy)],"f0fffb",1.4,False)
    for j in range(6):
        px=-70+8*j+3*sin(t+j)
        py=-12+23*sin(t*1.6+j)
        star(px,py,2.2+sin(j+t),SN)
    txt(0, 130, lang("雪 橙 汽 水", "ICE ORANGE"), 18, SN)
    rng = Random(56)
    for i in range(43):
        xx = rng.uniform(-84, 84)
        yy = rng.uniform(-121, 122)
        r = rng.uniform(3, 10)
        if abs(xx) < 62 and (-105 < yy < -44 or yy > 104):
            continue
        gem(xx, yy, r * smooth((wet - rng.random() * 0.56) * 2.5), t)
    k = (t * 0.34) % 1
    gem(69, -64 + 184 * smooth(k), wet * (10 + 5 * k) * smooth(k * 13) * smooth((1 - k) * 21), t)
    opening(g, 27, t)
    g.restore()


def head27(idx, t):
    title = lang(
        [
            "冰汽水也会冒汗？",
            "哪一罐会湿？",
            "放大罐壁",
            "看不见的水",
            "关键是露点",
            "水滴汇合",
            "眼镜也起雾",
            "水珠来自空气",
        ],
        [
            "Why do cans sweat?",
            "Which gets wet?",
            "Up close",
            "Invisible water",
            "The dew point",
            "Drops merge",
            "Foggy glasses",
            "Water from the air",
        ],
    )[idx]
    for j in [-1, 1]:
        trace(
            [
                (270 + j * 230, 90),
                (270 + j * 270, 79),
                (270 + j * 248, 140),
                (270 + j * 272, 182),
                (270 + j * 194, 173),
                (270 + j * 196, 132),
            ],
            "b92a37",
        )
        trace([(270 + j * 193, 139), (270 + j * 226, 158), (270 + j * 194, 173)], "731e39")
    trace([(44, 67), (494, 67), (496, 157), (45, 157)], "a02d35")
    pie(
        [(44, 63), (275, 53), (496, 64), (496, 148), (275, 141), (45, 148)],
        ["f64a36", "ef3e2f", "dc3129", "e33227", "ef3f33", "fa643b"],
        265,
        96,
    )
    txt(273, 125, title, 47, "852531")
    txt(271, 122, title, 47, SN)
    txt(270, 40, "P O L A R    •    C A B I N", 13, YL, "arialbd.ttf")


def paperbed(x, y, w):
    trace(
        [
            (x - w * 0.55, y - 17),
            (x - w * 0.22, y - 28),
            (x + w * 0.65, y - 4),
            (x + w * 0.36, y + 25),
            (x - w * 0.4, y + 23),
        ],
        "60ae5340",
    )


def iceatom(x, y, r, t):
    for j in (-1, 1):
        a = 0.72 * t + j * 0.91
        xx = x + r * 1.26 * cos(a)
        yy = y + r * 1.26 * sin(a)
        line(x, y, xx, yy, "7cced4", r * 0.54)
        pie(reg(xx, yy, 0.56 * r, 0.56 * r, 6, t * 0.15), [SN, "c3edf7", "69c3e8", "cfecff"], xx, yy)
    pie(
        reg(x, y, r, r, 7, t * 0.5),
        ["de3441", "ff7340", "ffbc6c", "ffdc83", "ff9949", "ff6732", "ce3240"],
        x - r * 0.28,
        y - r * 0.3,
    )


def micro27(idx, u, t):
    # Accordion bellows open a three-panel teaching card.
    opening = 0.05 + 0.95 * smooth(4 * u) if idx == 3 else 1
    tr(270, 476)
    g.scale(opening, 1)
    g.translate(-270, -476)
    for j in range(5):
        x = 40 + 92 * j
        y = 223 + (-1) ** j * 7
        h = 453
        z = 223 - (-1) ** j * 7
        trace([(x, y), (x + 92, z), (x + 92, z + h), (x, y + h)], ["ebf8ff", "accfdf"][j % 2])
        trace([(x, 566), (x + 92, 566), (x + 92, z + h), (x, y + h)], ["ed6739", "d74838"][j % 2])
        trace([(x, 548), (x + 92, 548), (x + 92, 578), (x, 578)], ["8aacc3", "6284a7"][j % 2])
        if j > 0:
            line(x, y, x, y + h, "affbffff", 1.3)
        for k in range(4):
            ellipse(x + 16 + 20 * k, 591 + (k * 7 + 24 * j - t * 18) % 68, 4, 4, YL, 1)
    txt(265, 272, lang("罐 外 空 气", "Air outside"), 24, Q)
    card(270, 640, lang("汽 水", "Soda"), 29, SN, "b73d34")
    txt(82, 571, lang("罐壁", "Wall"), 18, SN)
    rng = Random(7)
    for j in range(14):
        x = 69 + 391 * rng.random()
        y = 293 + (rng.random() * 223 + t * 19) % 219
        if idx == 3 and abs(x - 270) < 117:
            continue
        if idx == 4 and x > 224:
            continue
        if idx==5 and (abs(x-278)<141 and abs(y-335)<48 or 166<x<375 and y>370):
            continue
        if y<304 and abs(x-269)<95:
            continue
        iceatom(x, y, 8 + rng.uniform(1, 5), t + j)
    if idx == 3:
        with closeup(g, 27, t, 270, 388, 106):
            iceatom(270, 388, 53 + 3 * sin(t * 4), t)
        txt(277, 519, lang("水分子", "Water molecule"), 25, Q)
    if idx == 4:
        temp = 26 - round(20 * smooth((u - 0.22) * 1.6))
        trace([(260, 300), (474, 284), (479, 504), (263, 496)], "f7f8ed")
        line(287, 332, 287, 466, "315578", 12)
        dot(287, 466, 14, "315578")
        tint = CO if temp > 18 else SK
        line(287, 464, 287, 464 - temp * 4.7, tint, 7)
        dot(287, 466, 11, tint)
        for k in range(7):
            line(296, 464 - 23 * k, 304, 464 - 23 * k, BG)
        txt(384, 342, lang("罐壁温度", "Can surface"), 21, Q)
        for j in range(7):
            px=337+j*15
            trace(reg(px,430,4,3,4),tint if j*4<temp else "aed1df")
        txt(383, 400, f"{temp}°C", 47, tint, "arialbd.ttf")
        txt(384, 443, lang("露点 18°C", "Dew point 18°C"), lang(22, 18), Q)
        txt(384, 475, lang("示例", "Example"), 15, Q)
    if idx != 3:
        v = smooth((u - 0.48) * 2.7) if idx == 4 else 1
        q = 0 if idx == 4 else u
        for y, d in [(84, 14), (159, 24), (381, 17), (443, 20)]:
            gem(y, 549 - v * d, d * v, t)
        with joining(g, 27, q, 0.64, 267, 547, 30, 53, True):
            if q < 0.64:
                d = (9 + 21 * smooth(q * 2)) * v
                for k in [-1, 1]:
                    gem(267 + k * (53 - 30 * smooth(q * 1.6)), 546 - d, d, t)
            else:
                fold=(1-smooth((q-.64)*4))*cos((q-.64)*42)
                tr(267,548)
                g.scale(1+.21*fold,1/(1+.21*fold))
                gem(0,-44,43,t)
                g.restore()
        if idx == 5:
            card(
                278,
                344,
                lang("小水滴", "Tiny drops") if u < 0.64 else lang("合成大水滴", "One big drop"),
                29,
                Q,
                SN,
            )
            for j in range(3):
                v=(t*.84+j/3)%1
                iceatom(267+(j-1)*(64-51*v),389+(107-41*smooth(2*q))*v,12*(1-.85*v*v),t+j)
    g.restore()
    txt(270, 726, lang("折 叠 图    /    罐 壁 剖 面", "PAPER MODEL    /    CROSS SECTION"), 18, Q)


def polar(idx, u, t):
    for j in range(27):
        x = 56 + j * 17.1 + 11 * sin(t * 0.95 + j)
        y = 183 + (j * 69.3 - t * 8) % 261
        r = 3.5 + 2.8 * sin(t * 3 + j * 7)
        star(x, y, r, "dffffffa")
    if idx in (0, 7):
        label = lang("暖 屋 里 的 小 实 验", "A warm cabin experiment")
        card(278, 196, label, 18, SN, Q)
        paperbed(192, 687, 276)
        paperbed(399, 702, 211)
        peng(398, 595 + 3 * sin(t * 4), 0.98, t, side=-1)
        can27(191, 463, 1.36, t, 1)
        for j in range(5):
            x = 79 + 58 * j
            y = 707 + 9 * cos(j * 32)
            gem(x, y, 7 + j * 1.1, t)
    elif idx == 1:
        peng(271, 375, 1.05, t)
        for j in range(2):
            x = 146 + 244 * j
            paperbed(x, 664, 200)
            can27(x, 490 + 25 * (1 - smooth(u * 5)), 1.075, t, 0 if j == 0 else smooth((u - 0.29) * 1.82))
            trace([(x - 60, 687), (x + 54, 687), (x + 67, 732), (x - 56, 731)], "fff2c3")
            txt(x, 719, lang(["常温", "冰镇"], ["Room temp.", "Cold"])[j], lang(25, 17), Q)
    elif idx == 2:
        fold = smooth(u)
        can27(274 - 196 * fold, 457, 1.16 + fold * 1.48, t, 1)
        x = 300 + 8 * cos(3 * t)
        y = 429 - 14 * sin(3 * t)
        line(x + 66, y + 70, x + 202, y + 199, Q, 27)
        line(x + 66, y + 70, x + 202, y + 199, "ef5533", 14)
        pts = reg(x, y, 115, 115, 10, 0.2 * u)
        trace(pts, "34aafffa")
        trace(pts, Q, 14)
        trace(pts, YL, 6)
        gem(x, y, 29 + 42 * smooth(u * 1.5), t)
    elif idx == 6:
        paperbed(270, 701, 342)
        peng(270, 548, 1.52, t, smooth((u - 0.09) * 1.84))
        card(270, 743, lang("冷镜片遇到暖湿空气", "Cold lenses meet warm, humid air"), 23, Q, SN)
    else:
        micro27(idx, u, t)
    if idx == 2:
        rect(0, 769, 540, 94, "c34a38")
    head27(idx, t)


BL = "1b1426"
WT = "fcf6e9"
PI = "ff378e"
LM = "d2ff2f"
PR = "8246eb"
CY = "32f8f5"
MG = "ff921d"


def tagshape(pts, c, w=4, out=BL):
    trace(pts, c)
    trace(pts, out, w)


def tagellipse(x, y, w, h, c, l=4, out=BL):
    ellipse(x, y, w, h, c)
    ellipse(x, y, w, h, out, l)


def tagtxt(x, y, st, z, c, font="msyhbd.ttc", w=6):
    card(x + 4, y + 6, st, z, BL, BL, font, w)
    card(x, y, st, z, c, BL, font, w)


def splash(x, y, r, c, seed, count=100):
    rng = Random(seed)
    for j in range(count):
        phi = rng.random() * tau
        d = r * (rng.random() ** 1.45)
        xx = x + d * cos(phi)
        yy = y + d * sin(phi)
        dot(xx, yy, r * 0.036 * (0.14 + rng.random() ** 4), c)


def drips(x, y, c, seed, r=1):
    rng = Random(seed)
    for i in range(6):
        xx = x + r * rng.uniform(-50, 50)
        h = r * rng.uniform(28, 150)
        w = r * rng.uniform(1.7, 7)
        line(xx, y, xx, y + h, c, w)
        ellipse(xx, y + h, w * 0.98, w * 1.24, c)


def arrow(x, y, a, z, c):
    tr(x, y, z, a)
    trace([(-42, -3), (-6, -12, 18, -10), (14, -24), (48, -2), (9, 22), (15, 6), (-15, 12, -42, -3)], c)
    g.restore()


def flash(x, y, z, c):
    tr(x, y, z)
    for k in range(6):
        line(0, -4, 0, -23, c, 5)
        g.rotate(60)
    g.restore()


def marker(x, y, z, a, c):
    tr(x, y, z, a)
    ellipse(0, 0, 42, 42, c, 5)
    for k in [-1, 1]:
        line(k * 14 - 6, -18, k * 14 + 5, -7, c, 5)
        line(k * 14 + 7, -19, k * 14 - 6, -6, c, 5)
    trace([(-29, 2), (-14, 39, 21, 31, 29, 2)], c, 5, False)
    g.restore()


def graff():
    rect(0, 0, 540, 960, "9283aa")
    rng = Random(177)
    for j in range(18):
        for i in range(-1, 6):
            x = 112 * i + 56 * (j % 2)
            y = 58 * j
            rect(x, y, 108, 54, rng.choice(["cebadb", "dacbe4", "ded3ec", "cdb6d5", "dacdde"]), 3)
            line(x + 1, y + 53, x + 104, y + 53, "aa92b8", 2)
            for k in range(37):
                dot(x + rng.uniform(2, 106), y + rng.uniform(2, 53), rng.uniform(0.3, 1.2), "51977592")
    for j in range(5):
        x = rng.uniform(37, 490)
        y = rng.uniform(300, 627)
        splash(x, y, 242, PR, j, 400)
    for k in range(2):
        tr(290, 361, 1, -13 + k * 6)
        trace(
            [
                (-371, -61),
                (-250, -137),
                (263, -156),
                (370, -92),
                (169, 31),
                (414, -59),
                (262, 131),
                (-129, 223),
                (-312, 204),
                (-190, 117),
                (-414, 163),
            ],
            (BL, PR)[k],
        )
        g.restore()
    for i in range(9):
        x = rng.randrange(-30, 591)
        y = rng.randrange(320, 689)
        c = rng.choice([PR, WT, LM, BL, PI])
        drips(x, y, c, i, 0.93)
        trace(
            [
                (x - 62, y - 70),
                (x + 26, y - 131),
                (x + 89, y - 3),
                (x + 14, y + 41),
                (x - 7, y + 8),
                (x - 97, y + 42),
            ],
            c,
        )
        splash(x, y, 139, c, i, 370)
    for j in range(2):
        x = [28, 492][j]
        drips(x, 234, BL, 48 + j)
        splash(x, 251, 132, BL, j, 405)
        for i in range(40):
            for k in range(6):
                px = j * 472 + 16 * k - 46
                dot(px + (i % 2) * 8, i * 13 + 201, 1.5 + 1.7 * sin(k + 0.7 * i), "8275fff8")
    marker(459, 287, 1.10, 24, LM)
    marker(65, 258, 0.96, -30, CY)
    for x, y, a, c in [
        (18, 465, 43, WT),
        (470, 613, -29, LM),
        (92, 696, 7, BL),
        (169, 280, -36, WT),
        (450, 168, 21, PI),
    ]:
        arrow(x, y, a, 1, c)
    # Painted skate ramp
    trace([(0, 702), (155, 728), (505, 661), (540, 686), (540, 960), (0, 960)], BL)
    line(-15, 721, 572, 688, LM, 5)
    line(-1, 748, 541, 694, PR, 3)
    for i in range(19):
        x = i * 48 - 90
        for j in range(2):
            xx = x - 23 * j
            if (i + j) % 2 == 0:
                trace(
                    [
                        (xx, 875 + 42 * j),
                        (xx + 48, 875 + 42 * j),
                        (xx + 25, 917 + 42 * j),
                        (xx - 23, 917 + 42 * j),
                    ],
                    WT,
                )
    splash(11, 894, 163, PI, 93, 415)
    drips(41, 871, PI, 993, 0.8)
    splash(498, 955, 122, CY, 58, 500)
    tr(281, 88, 1, -6)
    trace(
        [
            (-292, -33),
            (59, -60),
            (48, -43),
            (220, -52),
            (168, -36),
            (279, -47),
            (216, -6),
            (310, -18),
            (253, 28),
            (316, 53),
            (-260, 86),
            (-199, 71),
            (-322, 66),
            (-243, 28),
            (-302, 20),
        ],
        BL,
    )
    g.restore()
    splash(42, 57, 157, BL, 111, 330)
    splash(524, 83, 150, BL, 25, 313)


def monster(x, y, z, a, t, fog=None):
    tr(x, y, z, a)
    # Pointed ears and bright split tips
    for side in [-1, 1]:
        g.save()
        g.scale(side, 1)
        tagshape([(84, -84), (150, -102), (164, -88, 141, -38, 102, -32)], LM, 5)
        trace([(95, -71), (138, -89), (119, -50)], "459353")
        g.restore()
    spike = [
        (-81, -76),
        (-109, -140),
        (-45, -113),
        (-64, -181),
        (-8, -144),
        (21, -192),
        (27, -140),
        (80, -161),
        (68, -116),
        (112, -130),
        (84, -60),
    ]
    tagshape(spike, PI, 6)
    trace(
        [(-38, -159), (-8, -132), (17, -166), (23, -120), (65, -140), (48, -104), (-32, -115)], "ffb63c"
    )
    tagshape(
        [
            (-116, -4),
            (-130, -8),
            (-108, -22),
            (-116, -28),
            (-106, -77, -49, -124, -7, -112),
            (47, -134, 129, -89, 117, -19),
            (136, -18),
            (117, -4),
            (129, 7),
            (109, 4),
            (122, 56, 65, 104, 32, 93),
            (1, 116, -28, 99, -46, 85),
            (-87, 97, -117, 49, -116, -4),
        ],
        LM,
        6,
    )
    trace(
        [
            (-112, 11),
            (-102, 58, -77, 83, -46, 79),
            (-3, 102, 23, 88, 40, 83),
            (104, 88, 118, 25, 108, -18),
            (66, 58, 4, 70, -35, 60),
            (-81, 50, -112, 11),
        ],
        "70cd42",
    )
    for side in (-1, 1):
        xx = side * 45
        tagellipse(xx, -44 + 6 * side, 44, 48, WT, 5)
        if sin(3 * t) > 0.988:
            line(xx - 20, -44, xx + 18, -41, BL, 8)
        else:
            dd = xx + 8 * cos(3 * t)
            ellipse(dd, -42 + 6 * side, 14, 23, BL)
            dot(dd + 4, -48 + 6 * side, 6, WT)
        for j in range(3):
            line(xx * 1.82 + j * 7, -2, xx * 1.82 + j * 7 - 6, 10, PI, 3.4)
        dot(xx * 1.8, -84, 4, "659934")
        dot(xx * 1.22, -99, 2.6, "659934")
    if fog != None:
        line(-47, -41, 47, -47, BL, 13)
        for side in (-1, 1):
            x0 = 55 * side
            y0 = -42 + side * 4
            condensate(g, 28, side, x0, y0, 50, t - 23)
            ellipse(x0, y0, 55, 56, BL, 10)
            ellipse(x0, y0, 55, 56, PR, 4)
            line(x0 - 37, y0 - 8, x0 - 13, y0 - 36, WT, 4)
            line(x0 - 21, y0 - 12, x0 - 8, y0 - 27, WT, 2)
    # maw, teeth, tongue
    trace([(-71, 2), (-28, 20, 31, 17, 75, -2), (49, 91, -32, 99, -71, 2)], BL)
    for x0, y0 in [(-47, 12), (-27, 14), (37, 12), (54, 8)]:
        trace([(x0 - 7, y0), (x0, y0 + 15), (x0 + 6, y0 + 3)], WT)
    tr(0, 0, 1, 3 * sin(t * 4))
    tagshape([(-24, 59), (-8, 36, 33, 27, 36, 58), (56, 120, -33, 126, -24, 59)], PI, 4)
    trace([(6, 62), (3, 73, 7, 93)], BL, 3, False)
    ellipse(25, 72, 6, 14, "ff9eb3")
    g.restore()
    for k in (-1, 1):
        dot(5 * k, -7, 3, BL)
    g.restore()


def wetink(x, y, r, t):
    if r < 0.9:
        return
    tr(x, y, r)
    trace(
        [
            (-0.72, -0.5),
            (-0.32, -1.63, 0.94, -0.73, 0.96, 0.1),
            (1.15, 0.87, -0.47, 1.58, -0.92, 0.49),
            (-1.18, -0.23, -0.87, -0.44, -0.72, -0.5),
        ],
        BL,
    )
    dot(0, 0, 0.82, CY)
    trace(
        [(-0.78, -0.24), (-0.1, 0.45, 0.46, 0.31, 0.8, 0.01), (0.55, 0.97, -0.6, 1.21, -0.78, -0.24)],
        "3184ed",
    )
    if r>13:
        drift=.11*sin(t*5)
        trace([(-.54,.39),(-.32,.74,.34,.75,.52,.39)],CY,.065,False)
        dot(.18+drift,.49,.063,WT)
    ellipse(-0.22, -0.42, 0.34, 0.19, WT)
    dot(0.43, 0.02, 0.13, WT)
    g.restore()


def can28(x, y, z, a, t, wet):
    tr(x, y, z, a)
    tagellipse(0, 145, 81, 19, WT, 5)
    tagshape(
        [
            (-82, -143),
            (-99, -123),
            (-101, 115),
            (-98, 143, -83, 148, -18, 155),
            (89, 162, 98, 136, 99, 122),
            (99, -113),
            (94, -130, 86, -133, 83, -141),
        ],
        "ff6a22",
        6,
    )
    trace([(-94, -119), (-69, -124), (-65, 144), (-92, 130)], "ffb141")
    trace([(77, -136), (95, -113), (96, 128), (74, 145)], "cc233e")
    trace([(-98, 12), (96, -82), (96, 33), (-98, 106)], PI)
    trace(
        [
            (-99, -24),
            (-37, -30),
            (-49, -47),
            (26, -20),
            (58, -74),
            (74, -39),
            (99, -58),
            (98, -2),
            (76, 86),
            (51, 54),
            (23, 84),
            (10, 50),
            (-53, 78),
            (-49, 47),
            (-98, 82),
        ],
        BL,
    )
    for j in range(3):
        for i in range(14):
            dot(-85 + i * 13, 100 + j * 11 + 5 * sin(i * 0.2), 2.3 - j * 0.2, BL)
    tagellipse(0, -145, 88, 21, WT, 4)
    ellipse(0, -147, 77, 13, "a0d4e2", 3)
    tagellipse(-14, -145, 26, 8, BL, 3)
    tagellipse(9, -153, 27, 8, WT, 3)
    ellipse(18, -153, 12, 4, BL)
    for j in range(5):
        for k in range(2):
            dot(-79+j*9,-102+k*9,3-j*.34,BL)
    for j in range(7):
        line(49+j*6,-102,53+j*6,-111,WT,2)
    for j in range(3):
        line(-84+j*5,-70,-70+j*5,-87,CY,3)
    line(46,64,70,42,WT,2)
    star(72,39,9+4*sin(5*t),LM)
    tr(-1, -71, 1, -8)
    marker(0,-21,.71,-2+13*sin(t*4),BL)
    g.restore()
    tr(-5, 0, 1, -18)
    g.skew(-0.2, 0)
    tagtxt(0, 25, "DRIP", 85, LM, "impact.ttf", 8)
    line(-81, 34, 93, 28, WT, 4)
    g.restore()
    for x0, y0 in [(-61, 42), (-31, 33), (31, 14), (69, 4)]:
        length = 23 + 6*sin(3*t+x0)
        line(x0,y0,x0,y0+length,LM,4)
        ellipse(x0,y0+length,4,7,LM)
        dot(x0-1,y0+length-2,1.4,WT)
    card(0, 90, lang("橘 汽 水", "ORANGE"), 18, WT, BL, w=5)
    rng = Random(152)
    for i in range(42):
        xx = rng.uniform(-84, 84)
        yy = rng.uniform(-122, 134)
        if abs(yy + xx * 0.31) < 58 or abs(xx) < 45 and 65 < yy < 94:
            continue
        wetink(xx, yy, rng.uniform(3, 12) * smooth((wet - rng.random() * 0.58) * 2.5), t)
    phase = (t / 3) % 1
    wetink(84, -73 + 199 * smooth(phase), 15 * wet * smooth(phase * 8) * smooth((1 - phase) * 11), t)
    opening(g, 28, t)
    g.restore()


def spraymol(x, y, z, t):
    for j in [-1, 1]:
        a = t * 1.02 + 0.91 * j
        xx = x + cos(a) * z * 1.3
        yy = y + sin(a) * z * 1.3
        line(x, y, xx, yy, BL, z * 0.25)
        tagellipse(xx, yy, z * 0.64, z * 0.64, WT, z * 0.118)
    tagellipse(x, y, z, z, PI, z * 0.12)
    dot(x - 0.28 * z, y - 0.4 * z, 0.21 * z, WT)
    if z > 38:
        marker(x, y, z / 55, -12, BL)


def spraylab(idx, u, t):
    tr(271, 455, 1, -3.5)
    # yellow ripped adhesive patch on the wall
    poly = [
        (-220, -213),
        (-191, -231),
        (-157, -218),
        (-139, -230),
        (-88, -225),
        (201, -235),
        (230, -211),
        (225, -37),
        (236, -7),
        (221, 20),
        (221, 142),
        (195, 228),
        (-212, 231),
        (-228, 212),
        (-219, 138),
        (-237, 114),
        (-218, 107),
    ]
    trace(poly, BL, 24)
    trace(poly, WT, 15)
    trace(poly, LM)
    trace(
        [
            (-220, -213),
            (-191, -231),
            (-157, -218),
            (-144, -228),
            (-145, 128),
            (-166, 135),
            (-145, 154),
            (-144, 229),
            (-212, 231),
            (-228, 212),
            (-219, 138),
            (-237, 114),
            (-218, 107),
        ],
        "ff7332",
    )
    for j in range(28):
        xx = -181 + 19 * sin(72 * j)
        yy = 217 - ((56 * j + t * 29) % 420)
        if abs(yy + 160) > 34:
            dot(xx, yy, 3 + j % 5, WT, 1.8)
    rect(-150, -228, 23, 456, BL)
    for j in range(22):
        line(-146, -205 + 20 * j, -131, -219 + 20 * j, WT, 2)
    card(-184, -151, lang("汽水", "Soda"), 22, WT, BL)
    txt(37, -163, lang("罐外空气", "Air outside"), 28, BL)
    tr(-137, 146, 1, 90)
    txt(0, 7, lang("罐 壁", "Wall"), 19, WT)
    g.restore()
    rng = Random(156)
    for j in range(19):
        xx = -93 + (rng.random() * 270 - 31 * t) % 284
        yy = -119 + rng.random() * 296
        if (idx==3 and (yy>117 or -74<xx<189)) or (idx==5 and (abs(yy-90)<43 or xx<-34 or abs(yy)<31)):
            continue
        if (
            idx == 4
            and xx > -47
            or idx == 3
            and -53 < xx < 158
            and -85 < yy < 138
            or idx == 5
            and 4 < xx < 168
            and 48 < yy < 104
        ):
            continue
        spraymol(xx, yy, 9 + 3 * cos(t + j), t + j)
    if idx == 3:
        with closeup(g, 28, t, 55, 2, 136):
            spraymol(55, 2, 66, t * 1.68)
        tagtxt(52, 174, lang("水分子", "Water molecule"), 31, WT)
    if idx == 4:
        temp = 26 - round(20 * smooth((u - 0.2) * 1.62))
        tr(81, 9, 1, 6)
        rect(-107, -119, 217, 254, BL, 13)
        txt(0, -75, lang("罐壁温度", "Can surface"), 27, WT)
        for j in range(16):
            line(-80+j*10,40,-80+j*10,43+3*(j%3==0),WT,1.3)
        txt(0, 0, f"{temp}°C", 62, CY if temp < 18 else PI, "impact.ttf")
        line(-80, 31, 82, 31, PR, 8)
        line(-80, 31, temp * 5.4 - 80, 31, CY if temp < 18 else PI, 8)
        line(17, 22, 17, 42, WT, 3)
        txt(0, 83, lang("露点 18°C", "Dew point 18°C"), 25, LM)
        txt(0, 112, lang("示例", "Example"), 16, WT)
        g.restore()
    if idx != 3:
        q = smooth((u - 0.45) * 2.7) if idx == 4 else 1
        h = u if idx == 5 else 0
        for y, r in [(-185, 10), (-121, 18), (119, 16), (181, 26)]:
            wetink(-128 + q * r, y, q * r, t)
        with joining(g, 28, h, 0.59, -127, -8, 35, 57):
            if h < 0.59:
                d = q * (11 + 24 * smooth(h * 2))
                gap = 57 - 32 * smooth(h * 1.75)
                for s in [-1, 1]:
                    wetink(-127 + d, -6 + gap * s, d, t)
            else:
                y = -8 + 147 * smooth((h - 0.64) * 2.9)
                line(-123, -9, -123, y, "2bb2ca", 6)
                beat=smooth((h-.59)*7)
                if beat<1:
                    for j in range(-2,3):
                        a=j*.56
                        xx=-79+(62+25*beat)*cos(a)
                        yy=y+(62+25*beat)*sin(a)
                        line(xx,yy,xx+17*cos(a),yy+17*sin(a),BL,5*(1-beat)+.4)
                tr(-127,y)
                q=.22*(1-smooth((h-.59)*4))*cos((h-.59)*48)
                g.scale(1-q,1+q)
                wetink(48,0,48,t)
                g.restore()
        if idx == 5:
            arrow(32, 1, 173, 0.89 + 0.15 * sin(t * 7), BL)
            tagtxt(
                78,
                95,
                lang("水滴汇合", "Drops merge") if h > 0.59 else lang("凝结", "Drops form"),
                26,
                WT,
            )
    trace([(221, 142), (195, 228), (152, 229), (168, 161)], "f7f5d7")
    trace([(152, 229), (120, 179), (169, 161)], "84305b46")
    g.restore()
    tagtxt(267, 749, "S P R A Y    L A B", 24, WT, "arialbd.ttf", 4)


def drip(idx, u, t):
    for j in range(16):
        x = (j * 13) % 62 + 458 * (j % 2)
        y = 224 + (j * 53 + t * 52) % 452
        if j % 3:
            dot(x, y, 2 + j % 4, LM if j % 2 else CY)
        else:
            flash(x, y, 0.26 + 0.18 * cos(j + t * 3), WT)
    if idx in [0, 7]:
        tr(265, 685, 1, -5 + 3 * sin(t * 3))
        for x in [-163, 163]:
            tagellipse(x, 35, 24, 24, PI, 7)
            dot(x,35,10,BL)
            for j in range(4):
                a=j*tau/4+7*t
                dot(x+15*cos(a),35+15*sin(a),3,WT)
        tagshape(
            [
                (-236, -41),
                (-206, -6, -188, -5, -143, -6),
                (146, -6),
                (195, -5, 213, -17, 234, -39),
                (239, -26),
                (225, -3, 205, 21, 170, 20),
                (-141, 20),
                (-214, 23, -229, 2, -240, -25),
            ],
            CY,
            6,
        )
        for x0 in (-161,161):
            for j in range(3):
                line(x0+j*11-19,14,x0+j*11-9,2,BL,4)
        g.restore()
        monster(150 + 4 * sin(t * 4), 475 + 11 * cos(t * 5), 1.21, -12 + 4 * sin(t * 3), t)
        can28(351, 446 + 11 * sin(t * 4), 1.31, 12 + 3 * cos(t * 2), t, 1)
        flash(469, 243, 1.15 + 0.19 * sin(t * 6), LM)
        flash(112, 650, 0.77, CY)
    elif idx == 1:
        for j, x in enumerate([145, 393]):
            can28(
                x,
                449 + 12 * sin(t * 3 + j * 2),
                1.08,
                (j * 2 - 1) * (5 + 3 * sin(t * 5)),
                t,
                smooth((u - 0.24) * 1.72) if j else 0,
            )
            tr(x, 673, 1, -6 + 11 * j)
            rect(-61, -28, 122, 56, BL, 6)
            txt(0, 14, lang(["常温", "冰镇"], ["Room temp.", "Cold"])[j], lang(31, 18), [LM, CY][j])
            g.restore()
        tagtxt(272, 502, "VS", 63, WT, "impact.ttf", 8)
    elif idx == 2:
        can28(251 - 128 * smooth(u), 431, 1.36 + 1.52 * smooth(u), 13 - 13 * smooth(u), t, 1)
        trace([(0, 0), (540, 0), (540, 130), (0, 196)], BL)
        a = 315 + 17 * sin(t * 3)
        b = 433 + 9 * cos(t * 4)
        tagellipse(a, b, 116, 114, "1623f8ff", 12)
        ellipse(a, b, 112, 116, WT, 4)
        wetink(a, b, 37 + 29 * smooth(u * 1.4), t)
        arrow(a + 49, b + 135, -124, 1.6, LM)
        rect(0, 770, 540, 101, BL)
    elif idx == 6:
        monster(273, 533 + 9 * sin(t * 3), 1.7, -5 + 4 * sin(t * 2), t, smooth((u - 0.12) * 1.7))
        tagtxt(265, 745, lang("冷镜片遇到暖湿空气", "Cold lenses meet warm, humid air"), 27, WT)
    else:
        spraylab(idx, u, t)
    title = lang(
        [
            "冰汽水冒汗了？",
            "哪一罐会湿？",
            "盯紧这滴水",
            "空气里的水",
            "关键是露点",
            "水滴合体！",
            "眼镜起雾啦",
            "水珠来自空气",
        ],
        [
            "CANS SWEAT?",
            "WHICH ONE?",
            "ZOOM IN!",
            "HIDDEN H2O",
            "DEW POINT",
            "DROPS UNITE!",
            "FOGGED UP!",
            "FROM THE AIR!",
        ],
    )[idx]
    tr(270, 104, 1, -5)
    g.skew(-0.17, 0)
    if EN:
        face = "impact.ttf"
        size = min(68, 440 * 50 / (fnt(face, 50).measureText(title) + len(title) * 2.5))
        advances = [fnt(face, size).measureText(ch) + size * 0.05 for ch in title]
        x = -sum(advances) / 2
        for j, (ch, advance) in enumerate(zip(title, advances)):
            tr(x + advance / 2, 4 * sin(t * 4 + j * 1.3), 1, (-1) ** j * 3)
            txt(3, 27, ch, size, PI, face, 7)
            card(0, 20, ch, size, WT if j <= title.rfind(" ") else LM, BL, face, 6)
            g.restore()
            x += advance
    else:
        w = 54 if len(title) > 6 else 61
        for j, ch in enumerate(title):
            x = (j - (len(title) - 1) / 2) * w
            tr(x, 7 * sin(t * 4 + j * 1.3), 1.13 if j == len(title) - 2 else 1, (-1) ** j * 4)
            txt(4, 27, ch, w, PI, "msyhbd.ttc", 7)
            card(0, 20, ch, w, WT if j < len(title) - 3 else LM, BL, w=6)
            g.restore()
    trace([(-195, 56), (-45, 34, 165, 45, 217, 41), (-35, 55), (104, 55), (-198, 64)], CY)
    g.restore()
