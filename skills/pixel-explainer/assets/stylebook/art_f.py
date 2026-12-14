"""Three original craft animations. Local coordinates 540 x 960."""

import os, math
from functools import lru_cache
from random import Random
from math import cos, sin, tau, pi, hypot
import skia as sk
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
    "橙": "Zest",
    "冰 汽 水": "DO COLD CANS",
    "也会冒汗？": "SWEAT?",
    "水 珠 来 自": "THE WATER COMES FROM",
    "空 气": "THE AIR",
    "哪一罐会湿？": "Which gets wet?",
    "放大看罐壁": "A closer look",
    "看不见的水": "Invisible water",
    "低于露点": "Below the dew point",
    "水汽凝结": "Condensation",
    "眼镜起雾": "Foggy glasses",
    "冷  暖  对  照": "WARM  OR  COLD",
    "局  部  放  大": "CAN  SURFACE",
    "水  蒸  气": "WATER  VAPOR",
    "罐  壁  降  温": "THE  CAN  COOLS",
    "小  滴  汇  合": "DROPS  MERGE",
    "同  一  原  理": "SAME  PRINCIPLE",
    "罐外空气": "Outside air",
    "汽水": "Soda",
    "罐 壁 剖 面": "CROSS SECTION",
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "暖湿空气碰上冷镜片": "Warm, humid air meets cold lenses",
    "水分子": "Water molecule",
    "罐壁温度": "Can surface",
    "露点 18°C": "Dew point 18°C",
    "示例": "Example",
    "水蒸气": "Water vapor",
    "青柠": "Lime",
    "冷镜片遇见暖湿空气": "Cold lenses meet humid air",
    "冰汽水也会冒汗？": "Why do cans sweat?",
    "局部放大": "Zoom in",
    "水汽藏在哪？": "Where is the vapor?",
    "水滴越聚越大": "Drops grow",
    "眼镜起雾了": "Glasses fog up",
    "水珠来自空气": "Water from the air",
    "白鹤": "Crane",
    "波   汽   水": "Wave Soda",
    "冰汽水": "Cold soda",
    "哪一罐": "Which can",
    "会湿？": "gets wet?",
    "放大看": "Zoom in",
    "罐壁": "Wall",
    "空气里": "Air",
    "藏着水": "holds water",
    "凝成水滴": "Forms drops",
    "眼镜": "Lenses",
    "也会起雾": "Fog up too",
    "水珠": "Drops",
    "来自空气": "From the air",
    "浪花": "Surf",
    "汽  水": "Soda",
    "剖面": "Slice",
}


def _lang(value):
    return _EN.get(value, value) if EN else value


_EN_WIDTH = {
    "橙": 130,
    "青柠": 62,
    "冰 汽 水": 292,
    "也会冒汗？": 302,
    "水 珠 来 自": 314,
    "空 气": 310,
    "露点 18°C": 142,
    "罐壁温度": 134,
    "冷镜片遇见暖湿空气": 310,
    "暖湿空气碰上冷镜片": 315,
    "罐外空气": 144,
    "水分子": 180,
    "波   汽   水": 156,
    "常温": 91,
    "冰镇": 68,
}
from PIL import Image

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
    if EN:
        if n == "simkai.ttf":
            n = "georgiab.ttf"
        cap = _EN_WIDTH.get(s, 302)
        s = _lang(s)
        size *= min(1, cap / max(1, font(n, size).measureText(s)))
    f = font(n, size)
    C.drawString(s, x - f.measureText(s) / 2, y + size * 0.35, f, paint(c, w))


def kai(x, y, s, size, c=I, w=0.8):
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


def xy(cx, cy, a, r):
    return cx + cos(a) * r, cy + sin(a) * r


def windowpoly(verts, fill, thick=3):
    shape(verts, fill)
    shape(verts, K, thick)


def glass(x, y, r, c, thick=3):
    circ(x, y, r, c)
    circ(x, y, r, K, thick)


def light(x, y, r, t, delay=0):
    if r < 1:
        return
    q = r * (0.38 + 0.62 * max(0, cos(t * 3 + delay)) ** 8)
    star(x, y, q * 1.4, "55ffffeb")
    star(x, y, q, I)


def medallion(x, y, r, z=0):
    start(x, y, r / 100, z)
    circ(0, 0, 100, K)
    for i in range(8):
        start(0, 0, 1, i * 45)
        shape([(0, 0), (-24, -44, -33, -65, 0, -94), (33, -65, 24, -44, 0, 0)], ["cd3a5b", "ec7242"][i % 2])
        shape([(0, -9), (-26, -62, 0, -82), (10, -57, 0, -9)], ["ff9861", "ffbf61"][i % 2])
        end()
    glass(0, 0, 20, G, 5)
    circ(0, 0, 8, I)
    end()


def rose():
    rect(0, 0, 540, 960, "20123c")
    rng = Random(91)
    blues = ["122547", "274587", "095482", "4b4193", "2467b4", "194076", "1d244d", "512d71"]
    # Concentric irregular solder joints and a radial cathedral rose window
    for j in range(12):
        for k in range(24):
            a = k * tau / 24
            b = (k + 1) * tau / 24
            r = 48 * j
            p = [xy(270, 460, v, h) for v, h in [(a, r), (a, r + 48), (b, r + 48), (b, r)]]
            windowpoly(p, rng.choice(blues), 3)
            if j % 2 and k % 2:
                line(*p[0], *p[2], K, 2)
    for radius, c, b in [
        (393, K, 24),
        (393, "df9840", 9),
        (371, K, 9),
        (344, K, 18),
        (344, S, 10),
        (314, G, 6),
        (274, K, 10),
        (265, I, 4),
        (257, K, 6),
    ]:
        circ(270, 460, radius, c, b)
    for i in range(24):
        start(270, 460, 1, i * 15)
        windowpoly([(0, -282), (-51, -335, 0, -377), (51, -335, 0, -282)], "0a948a", 4)
        windowpoly([(0, -312), (-19, -346), (0, -369), (19, -346)], "80e8c9", 2)
        glass(0, -398, 10, "e8b565")
        end()
    for i in range(16):
        start(270, 460, 1, i * 22.5)
        windowpoly(
            [(0, 0), (-35, -203, -81, -232, 0, -303), (81, -232, 35, -203, 0, 0)],
            "c72954" if i % 2 else "ce375b",
            5,
        )
        windowpoly([(0, -54), (-48, -222, 0, -287), (48, -222, 0, -54)], "fe875d", 3)
        windowpoly([(0, -95), (-17, -199), (0, -274), (17, -199)], "ffd178")
        line(0, -274, 0, -122, K, 2)
        glass(0, -250, 9, "fff2aa", 2)
        end()
    for r, k, b in [(196, K, 11), (195, "ffb74c", 5), (179, K, 7), (168, G, 5)]:
        circ(270, 460, r, k, b)
    for j in range(30):
        x, y = xy(270, 460, j * tau / 30, 184)
        glass(x, y, 8, "59dbc9", 2)
    for side in [0, 1]:
        C.save()
        if side:
            C.translate(540, 0)
            C.scale(-1, 1)
        for i in range(19):
            x = 24
            y = 21 + i * 51
            windowpoly([(x - 23, y), (x, y - 26), (x + 23, y), (x, y + 26)], "149b9e")
            windowpoly([(x - 10, y), (x, y - 17), (x + 10, y), (x, y + 17)], G, 2)
        for x in [5, 43]:
            line(x, 0, x, 960, K, 8)
            line(x, 0, x, 960, G, 1.6)
        C.restore()
    for x, y in [(66, 239), (474, 239), (64, 685), (476, 685)]:
        medallion(x, y, 37)
        circ(x, y, 39, G, 2)
    for dy in [0, 1]:
        C.save()
        if dy:
            C.translate(540, 960)
            C.rotate(180)
        windowpoly(
            [
                (54, 54),
                (117, 54),
                (153, 23),
                (386, 23),
                (420, 54),
                (486, 54),
                (507, 117),
                (480, 163),
                (437, 163),
                (401, 200),
                (139, 200),
                (103, 163),
                (60, 163),
                (33, 117),
            ],
            "161536",
            6,
        )
        rect(102, 45, 336, 134, "663467", 2, 58)
        for j in [-1, 1]:
            p = [(270 + j * 182, 69), (270 + j * 201, 98), (270 + j * 179, 143)]
            curve(p, G, 2)
        for i in range(5):
            glass(230 + i * 20, 177, 3 + int(i == 2) * 3, G, 1)
        C.restore()
    for x in [80, 460]:
        medallion(x, 109, 19)
    medallion(270, 899, 19)


def gemcan():
    C.translate(132, 240)
    b = [
        (-96, -211),
        (-117, -174),
        (-117, 179),
        (-96, 211),
        (0, 231, 96, 211),
        (117, 179),
        (117, -174),
        (96, -211),
    ]
    windowpoly(b, "e7672f", 6)
    for side in [-1, 1]:
        for i in range(7):
            y = -170 + 50 * i
            windowpoly([(side * 116, y), (side * 84, y + 25), (side * 116, y + 50)], "13778d", 2.8)
            windowpoly([(side * 83, y - 25), (side * 116, y), (side * 83, y + 25)], "fdba4c", 3)
        line(side * 83, -188, side * 83, 191, K, 3)
    for i in range(5):
        for j in range(7):
            x = -83 + 33 * i
            y = -170 + 50 * j
            windowpoly(
                [(x, y), (x + 33, y), (x + 33, y + 50), (x, y + 50)],
                ["f17a35", "e34140", "c7344a"][(j + i) % 3],
                2.3,
            )
    for y in [-189, -169, 181, 196]:
        curve([(-108, y), (0, y + 23, 108, y)], K, 9)
        curve([(-108, y), (0, y + 23, 108, y)], G, 3.3)
    oval(0, -210, 100, 19, K)
    oval(0, -212, 99, 16, G)
    oval(0, -212, 91, 12, K)
    oval(0, -213, 83, 9, "ffe295")
    oval(-3, -213, 24, 7, K)
    oval(6, -213, 11, 3, I)
    for x in [-38, 38]:
        medallion(x, -116, 27)
        medallion(x, 123, 27)
    for r, c in [(105, K), (100, G), (95, K), (92, "057779"), (80, K), (76, "164069")]:
        circ(0, 0, r, c)
    for a in range(28):
        circ(*xy(0, 0, a * tau / 28, 86), 3, "a3fee4")
    text(0, 1, "橙", 87, I, "simkai.ttf", 3)
    text(0, 1, "橙", 87, I, "simkai.ttf")
    star(0, -55, 11, G)
    star(0, 57, 10, G)
    for y in [-144, 146]:
        star(0, y, 14, I, 4)


def gemdrop(x, y, r):
    if r < 1:
        return
    glass(x, y, r, "2195bc", max(1, r * 0.11))
    shape([(x - r * 0.78, y), (x, y - r * 0.88), (x + r * 0.79, y), (x, y + r * 0.72)], "9ff9ec")
    shape([(x - r * 0.75, y), (x, y + r * 0.42), (x + r * 0.71, y), (x, y + r * 0.91)], "0c6492")
    circ(x - 0.27 * r, y - 0.36 * r, 0.22 * r, I)


def gemhead(idx):
    if idx == 0:
        text(270, 85, "冰 汽 水", 35, G)
        text(270, 135, "也会冒汗？", 43, I)
    elif idx == 7:
        text(270, 86, "水 珠 来 自", 27, G)
        text(270, 133, "空 气", 47, I)
    else:
        text(
            270,
            93,
            ["", "哪一罐会湿？", "放大看罐壁", "看不见的水", "低于露点", "水汽凝结", "眼镜起雾"][idx],
            36,
            I,
        )
        text(
            270,
            140,
            [
                "",
                "冷  暖  对  照",
                "局  部  放  大",
                "水  蒸  气",
                "罐  壁  降  温",
                "小  滴  汇  合",
                "同  一  原  理",
            ][idx],
            18,
            G,
        )


def gemcut(idx):
    # Arched cutaway
    rect(66, 213, 408, 517, K, 0, 126)
    rect(71, 217, 398, 506, G, 2, 122)
    arch = shape([(89, 675), (89, 395), (90, 274, 270, 227), (450, 274, 451, 395), (451, 675)], "103764")
    C.save()
    C.clipPath(arch, True)
    for j in range(8):
        for i in range(8):
            x = 87 + 47 * i
            y = 212 + 63 * j
            windowpoly(
                [(x, y), (x + 47, y), (x + 47, y + 63), (x, y + 63)],
                ["204e82", "135d80", "164372"][(i + j) % 3],
                2.5,
            )
    for i in range(7):
        x = 89 + i * 52
        windowpoly([(x, 575), (x + 52, 575), (x + 52, 685), (x, 685)], ["de522d", "ef8339"][i % 2], 2)
    for i in range(12):
        x = 89 + i * 31
        windowpoly([(x, 549), (x + 30, 549), (x + 30, 574), (x, 574)], ["efca69", "c77a3d"][i % 2], 2)
    line(89, 548, 451, 548, K, 4)
    C.restore()
    text(270, 280, "罐外空气", 22, I)
    text(270, 630, "汽水", 26, I)
    text(270, 697, "罐 壁 剖 面", 16, G)


def gemstage(idx, u, t):
    if idx in [0, 7]:
        for j in range(12):
            x, y = xy(270, 460, j * pi / 6 + pi / 12, 251)
            light(x, y, 24, t, j * 1.7)
        z = u if idx == 0 else 1 - u
        tin(14, 270, 476, 1.04 + 0.04 * ease(z), -5 + 7 * ease(z), 1, t)
    elif idx == 1:
        for i, x in enumerate([157, 383]):
            tin(
                14,
                x,
                455 + 27 * (1 - ease(u * 5 - 0.26 * i)),
                0.831,
                [-3, 3][i],
                ease((u - 0.13) * 1.68) * i,
                t,
            )
            rect(x - 52, 662, 104, 48, K, 0, 24)
            rect(x - 52, 662, 104, 48, G, 2, 24)
            text(x, 684, ["常温", "冰镇"][i], 24, [G, T][i])
    elif idx == 2:
        circ(270, 468, 252, K)
        circ(270, 468, 248, G, 3)
        C.save()
        C.clipPath(sk.Path.Circle(270, 468, 242), True)
        z = 1.12 + 3.28 * ease(u)
        tin(14, 280 - 91 * (z - 1), 463 + 15 * z, z, 0, 1, t)
        C.restore()
        for j in range(6):
            x, y = xy(270, 468, j * pi / 3 + t * 0.51, 248)
            glass(x, y, 10, T, 2)
        light(381, 451, 37, t * 1.9)
    elif idx == 6:
        oval(270, 464, 239, 185, K)
        oval(270, 464, 234, 178, "145277")
        oval(270, 464, 238, 184, G, 3)
        for j in range(10):
            x, y = xy(270, 466, j * pi / 5, 136)
            light(x, y, 31, t, j * 0.9)
        glasses(14, 270, 456, u, t)
        text(270, 585, "暖湿空气碰上冷镜片", 23, I)
    else:
        micro(14, idx, u, t)


@lru_cache(3)
def canpic(n):
    f = gemcan if n == 14 else threadcan if n == 15 else woodcan
    return layer(f, width=264, height=480)


def tin(n, x, y, z, a, wet, t):
    start(x, y, z, a)
    put(canpic(n), -132, -240, 264, 480)
    phase = t * tau / 3
    if n == 14:
        # Light travels across cut faces inside the original leaded cells.
        for side in (-1, 1):
            for j in range(7):
                y1 = -145 + 50 * j
                power = (0.5 + 0.5 * cos(phase * 2 - j * 0.82 + side)) ** 3
                shape(
                    [(114 * side, y1 - 19), (89 * side, y1), (111 * side, y1 - 6)],
                    f"{round(36 + 174 * power):02x}fff5bd",
                )
                shape(
                    [(114 * side, y1 + 19), (89 * side, y1), (111 * side, y1 - 6)],
                    f"{round(65 + 114 * power):02x}4cfff5",
                )
                if power > 0.45:
                    light(110 * side, y1 - 5, 12 * (power - 0.45), t, side + j)
        for j in range(28):
            a1 = j * tau / 28
            power = max(0, cos(phase * 2 - a1)) ** 5
            if power > 0.03:
                circ(*xy(0, 0, a1, 86), 3.1 + power, f"{round(power * 255):02x}ffdf61")
    elif n == 15:
        # Satin stitches glint in sequence across each lime segment.
        for j in range(8):
            turn = phase - j * pi / 4
            start(0, 5, 1, j * 45)
            seed = 0.5 + 0.5 * cos(turn)
            start(-4, -39 + 4 * (j % 2), 1, -21)
            for k in range(-3, 4):
                h = 7 - 0.52 * k * k
                stitch(k, -h, k, h, Floss if k < 1 else "f8cb6e", 1.35)
            end()
            for k in range(4):
                start(0, 0, 1, 8 + 3 * k)
                stitch(0, -16, 0, -61, f"{round(34 + 184 * seed**4):02x}fffbe2", 1.9)
                end()
            end()
    else:
        flight(t)
    refine_first.finish(C, n, t, wet)
    if wet > 0:
        drop = gemdrop if n == 14 else threaddrop if n == 15 else wooddrop
        rng = Random(923)
        for i in range(34):
            x1, y1 = rng.randint(-107, 105), rng.randint(-179, 176)
            if abs(y1) < 79 and -70 < x1 < 78 or abs(x1) > 80 and x1 > 0:
                continue
            if n in (15, 16) and abs(x1) < 70 and 113 < y1 < 162:
                continue
            r = ease((wet - rng.random() * 0.58) * 2.6) * rng.uniform(3.2, 11)
            drop(x1, y1, r)
            if i % 3 == 0:
                light(x1 - 2, y1 - 2, 1.3 * r, t, i)
        a = ((t + 0.5) % 3) / 3
        yy = -111 + 278 * ease(a)
        for s in [-50, 36, 97]:
            if yy < s - 10:
                drop(88, s, wet * 7)
        drop(88, yy, (9 + 11 * a) * wet * ease(a * 15) * ease((1 - a) * 13))
        if n == 14:
            light(88, yy, 21 * wet, t * 1.4)
    opening(C, n, t)
    end()


def mol(n, x, y, z, a):
    start(x, y, z, a)
    pal = {14: (T, "ee4a5d", K), 15: ("f7e1b8", "ff886d", "122144"), 16: ("9bd0d1", "cc543e", "203145")}[n]
    for k in [-1, 1]:
        line(0, 0, k * 32, 25, pal[2], 9)
        line(0, 0, k * 32, 25, I, 4)
        circ(k * 32, 25, 15, pal[0])
        circ(k * 32, 25, 15, pal[2], 2)
        circ(k * 32 - 4, 20, 4, I)
    circ(0, 0, 26, pal[1])
    circ(0, 0, 26, pal[2], 2.5)
    if n == 14:
        shape([(0, -24), (-22, 0), (0, 21), (22, 0)], "ff9c69")
        shape([(-22, 0), (0, 8), (22, 0), (0, 21)], "cb3152")
    elif n == 15:
        sewncircle(0, 0, 22, I, 1)
        for k in [-1, 1]:
            sewncircle(k * 32, 25, 12, I, 1)
    else:
        curve([(-16, 10), (2, 25, 17, 7)], "982831", 2)
    circ(-9, -10, 5, I)
    end()


def glasses(n, x, y, u, t):
    start(x, y + 19 * (1 - ease(u * 4)), 1, -8 + 8 * ease(u * 3))
    col = {14: G, 15: "f6bf73", 16: "443a31"}[n]
    edge = K if n != 16 else "2e2a2a"
    for s in [-1, 1]:
        if n != 16:
            line(200 * s, -13, 83 * s, -94, edge, 12)
            line(200 * s, -13, 83 * s, -94, col, 6)
    for w, c in [(17, edge), (8, col)]:
        curve([(-31, -7), (0, -49, 31, -7)], c, w)
    for s in [-1, 1]:
        x = 105 * s
        circ(x, 0, 95, edge)
        circ(x, 0, 90, col)
        circ(x, 0, 84, edge)
        circ(x, 0, 80, "86a2c5" if n == 14 else "427595" if n == 15 else "ffebbb")
        condensate(C, n, s, x, 0, 80, 4 * u)
        for k in [0, 13]:
            line(x - 50 + k, 11, x - 6 + k, -48, "bdffffe7", 5 if not k else 2)
        if n == 15:
            sewncircle(x, 0, 91, I, 1.6)
        light(x - 49, -70, 21, t, s)
    end()


def micro(n, idx, u, t):
    rng = Random(463)
    v = n == 15
    w = n == 16
    p = "fff3c7" if not w else "182c45"
    h = "e4a934" if w else G
    base = 548 if n == 14 else 580 if v else 546
    for i in range(15):
        x = rng.uniform(106, 435)
        y = base + 43 + (rng.random() * 62 - 31 * t) % 61
        if abs(x - 270) > 55 and (not v or hypot(x - 270, y - 465) < 201):
            circ(x, y, 2 + 5 * rng.random(), I, 1.6)
    for i in range(13):
        x = rng.uniform(115, 420) + 12 * cos(i + t)
        y = base - 26 - (rng.random() * 215 + t * 20) % 212
        if idx == 3 and abs(x - 270) < 132 or idx == 4 and x > 177 or idx == 5 and y < base - 155:
            continue
        mol(n, x, y, 0.27 + 0.07 * sin(i + t), t * 52 + i * 17)
    if idx == 3:
        z = 1.72 + 0.1 * sin(t * 2)
        with closeup(C, n, t, 270, base - 158, 106):
            mol(n, 270, base - 158, z, 14 * sin(t * 2))
        text(270, base - 44, "水分子", 24, p)
        for i in range(4):
            x, y = xy(270, base - 159, t * 0.44 + i * pi / 2, 109)
            light(x, y, 15 * ease((82 - abs(y - base + 159)) / 26), t, i)
    if idx == 4:
        temp = 26 - round(20 * ease((u - 0.16) * 1.47))
        y = base - 240
        rect(198, y, 206, 185, "171d37" if n == 14 else "153258" if v else "fff2d7", 0, 15)
        if v:
            sewncircle(301, y + 87, 90, "f8bd60", 1.6)
        else:
            rect(198, y, 206, 185, h if n == 14 else p, 2, 15)
        x = 301
        text(x, y + 34, "罐壁温度", 21, p)
        text(
            x,
            y + 80,
            str(temp) + "°C",
            45,
            "d35439" if w else T if temp < 18 else "ff9966",
            "georgiab.ttf",
        )
        text(x, y + 121, "露点 18°C", 23, p)
        text(x, y + 154, "示例", 17, p)
        if n != 15:
            line(155, y + 35, 155, y + 149, K, 20)
            line(155, y + 35, 155, y + 149, I, 14)
            line(155, y + 149, 155, y + 149 - temp * 4, "197798" if temp < 18 else "d04849", 10)
            line(132, y + 77, 180, y + 77, h, 3)
        else:
            needle(139, base - 177, 63)
    if idx in [4, 5]:
        q = 1 if idx == 5 else ease((u - 0.47) * 2.74)
        a = u if idx == 5 else 0
        drop = gemdrop if n == 14 else threaddrop if n == 15 else wooddrop
        for x, r in [(135, 13), (178, 21), (362, 18), (402, 9)]:
            drop(x, base - r * q, r * q)
        start(0, base)

        def cap(pos, r):
            drop(pos, -r, r)
            if r < 7:
                return
            start(pos, -r, r / 45)
            if n == 14:
                x1 = 11 * sin(t * 3)
                shape([(0, -39), (x1, 11), (33, 0)], "a641ddf1")
                shape([(0, -39), (x1, 11), (-32, 0)], "86fffac5")
                light(x1, 11, 11, t)
            elif n == 15:
                for k in range(6):
                    start(0, 0, 1, 5 + 8 * k)
                    curve([(5, -28), (18, -13, 16, 0)], "aefff8d4", 1.7)
                    end()
            else:
                for j in range(3):
                    y1 = j * 6 + 4
                    curve([(-24, y1), (0, y1 + 7, 24, y1 - 4)], Pale, 1.5)
            end()

        with joining(C, n, a, 0.68, 270, 0, 34, 63, True):
            refine_first.fuse(C, cap, q, a, 0.68, 270, 63, 10, 34, horizontal=True)
        end()
        if idx == 5:
            text(270, base - 213, "水蒸气", 26, p)
            for k in range(3):
                f = (t * 0.83 + k / 3) % 1
                mol(
                    n,
                    216 + k * 55 + 9 * sin(f * 6),
                    base - 176 + 66 * f,
                    0.55 - f * 0.23,
                    t * 66 + k * 46,
                )
            if v:
                needle(363 + 42 * cos(t * 3), base - 141 + 18 * sin(t * 3), 42)
            else:
                curve([(384, base - 190), (408, base - 96, 356, base - 70)], p, 2)
                curve([(369, base - 69), (354, base - 69), (360, base - 82)], p, 2)


@lru_cache(24)
def bg(n, idx):
    if n == 14:

        def paint():
            rose()
            gemhead(idx)
            if 3 <= idx <= 5:
                gemcut(idx)
    elif n == 15:

        def paint():
            embroidery(idx)
    else:

        def paint():
            woodblock(idx)

    return layer(paint).toarray(colorType=sk.ColorType.kBGRA_8888_ColorType)


@lru_cache(3)
def grain(n):
    rng = np.random.default_rng(58)

    def noise(a, b):
        base = Image.fromarray(np.uint8(rng.random((a, b)) * 200))
        return np.array(base.resize((1080, 1920), Image.Resampling.BICUBIC), np.float32) / 200

    if n == 14:
        a = (noise(40, 27) * 0.46 + noise(207, 132) * 0.31 + noise(800, 310) * 0.23) * 111 - 16
    elif n == 15:
        y, x = np.mgrid[:1920, :1080]
        a = (np.sin((x + y) * 1.75) + np.cos((x - y) * 1.29)) * 14 + noise(1920, 1080) * 41 + 11
    else:
        a = noise(470, 14) * 42 + noise(1680, 690) * 58 - 13
    return Image.fromarray(np.uint8(np.clip(a, 0, 104)))


if __package__:
    from .cooling import cooling
else:
    from cooling import cooling


@cooling
def draw(n, idx, u, t):
    global C
    C = None
    arr = bg(n, idx).copy()
    surf = sk.Surface(arr)
    C = surf.getCanvas()
    C.scale(2, 2)
    (gemstage if n == 14 else sewstage if n == 15 else wavestage)(idx, u, t)
    refine_first.scene(C, n, idx, u, t)
    im = Image.frombytes("RGB", (1080, 1920), arr, "raw", "BGRX")
    im.paste({14: (30, 18, 55), 15: (11, 25, 62), 16: (124, 75, 33)}[n], (0, 0, 1080, 1920), grain(n))
    return im


# Indigo sashiko: satin stitch, back-stitch, wood and a moving needle.
N = "0c203e"
Jean = "214474"
Floss = "fff6d1"
Peach = "f27376"
Lime = "a7ce71"


def stitch(x, y, a, b, c=Floss, w=1.7):
    line(x + 0.9, y + 1, a + 0.9, b + 1, "71111128", w + 1.0)
    line(x, y, a, b, c, w)
    if w >= 2:
        line(x - 0.2, y - 0.35, a - 0.2, b - 0.35, "60ffffff", 0.54)


def sewnline(x, y, a, b, c=Floss, w=1.6, sz=8):
    n = max(1, round(hypot(x - a, y - b) / sz))
    u = (a - x) / n
    v = (b - y) / n
    for i in range(n):
        stitch(x + i * u, y + i * v, x + (i + 0.67) * u, y + (i + 0.67) * v, c, w)


def sewncircle(x, y, r, c, w=2, sz=8, progress=1):
    n = max(6, round(tau * r / sz))
    for i in range(round(n * progress)):
        stitch(*xy(x, y, i * tau / n, r), *xy(x, y, (i + 0.67) * tau / n, r), c, w)


def stitchleaf(x, y, z, a, clr, tip):
    start(x, y, z, a)
    shape([(0, 0), (-26, -26, -25, -44, 0, -71), (26, -44, 26, -26, 0, 0)], N)
    for j in range(26):
        y = -3 - j * 2.32
        w = 17 * sin((j + 1) * pi / 28) ** 0.85
        stitch(0, y, -w, y - 7, clr, 2.3)
        stitch(1, y, w, y - 8, tip, 2.3)
    line(0, 1, 0, -68, N, 1)
    end()


def daisy(x, y, z, a, clr, lt):
    start(x, y, z, a)
    for j in range(7):
        start(0, 0, 1, j * 360 / 7)
        for k in range(10):
            h = 28 + 8 * sin((k + 1) / 11 * pi)
            stitch((k - 5) * 0.9, -7, (k - 5) * 1.9, -h, clr if k < 5 else lt, 2.7)
        end()
    circ(0, 0, 12, "964e37")
    for i in range(19):
        circ(*xy(0, 0, i * 2.4, 2.38 * math.sqrt(i)), 2.4, G if i % 3 else Floss)
    end()


def needle(x, y, a, t=0, z=1):
    start(x, y, z, a)
    curve([(89, 0), (108, -42, 129, 39, 160, 17), (196, -12, 178, -94, 219, -82)], N, 5)
    curve([(89, 0), (108, -42, 129, 39, 160, 17), (196, -12, 178, -94, 219, -82)], Peach, 2.7)
    shape([(0, 0), (33, -2.4), (91, -3.8), (98, 0, 91, 3.8), (33, 2.4)], "9fb8cf")
    curve([(1, 0), (91, -2)], "fafaff", 1.7)
    oval(87, 0, 6, 1.9, N)
    line(90, 0, 93, -5, Peach, 2)
    end()


def threadcan():
    C.translate(132, 240)
    pts = [
        (-95, -211),
        (-116, -178),
        (-116, 179),
        (-90, 211),
        (0, 231, 90, 211),
        (116, 179),
        (116, -178),
        (95, -211),
    ]
    path = shape(pts, "efd478")
    C.save()
    C.clipPath(path, True)
    for j in range(-112, 117, 3):
        c = "da7557" if abs(j) > 93 else "f6a94e" if abs(j) > 71 else "ffd16a"
        stitch(j, -226, j, 227, c, 2.7)
    for j in range(-8, 8):
        for k in range(-7, 8):
            x = j * 19
            y = k * 24
            line(x, y, x + 9.5, y + 12, "d38c45", 1)
            line(x + 9.5, y + 12, x + 19, y, "d38c45", 1)
    C.restore()
    shape(pts, N, 6)
    for x in [-109, 109]:
        sewnline(x, -173, x, 176, Floss, 2.3)
    oval(0, -208, 100, 18, N)
    oval(0, -208, 94, 13, "a5cfd7")
    oval(0, -210, 84, 9, Floss, 2)
    oval(0, -210, 21, 6, N)
    oval(10, -210, 8, 3, Floss)
    for y in [-180, 176]:
        curve([(-110, y), (0, y + 21, 110, y)], N, 14)
        curve([(-108, y), (0, y + 21, 108, y)], "a9c0cd", 7)
        for j in range(-12, 12):
            stitch(j * 8.5, y + 10 - (j / 4) ** 2, j * 8.5 + 5, y + 10 - (j / 4) ** 2, I, 1.8)
    circ(0, 5, 105, N)
    sewncircle(0, 5, 98, Floss, 2.5)
    circ(0, 5, 86, Floss)
    circ(0, 5, 81, "67af71")
    sewncircle(0, 5, 75, Lime, 3.1)
    for k in range(8):
        start(0, 5, 1, k * 45)
        for j in range(15):
            a = -pi / 2 + (j - 7) * 0.042
            stitch(*xy(0, 0, a, 10), *xy(0, 0, a, 66), ["f3e579", "bfda71", "c8ec87"][(j // 3 + k) % 3], 3)
        end()
    circ(0, 5, 11, Floss)
    stitchleaf(-2, -84, 0.97, 59, "589871", "326858")
    stitchleaf(0, -83, 0.87, -60, "438062", "6ab36e")
    daisy(0, -107, 0.93, 5, Peach, "ef4c61")
    for x, s in [(-45, 1), (45, -1)]:
        stitchleaf(x, 143, 0.91, -48 * s, "438062", "6ab36e")
    text(0, 136, "青柠", 31, N)


def threaddrop(x, y, r):
    if r < 0.7:
        return
    circ(x, y, r + 1, N)
    circ(x, y, r, "4698bd")
    circ(x, y, r * 0.9, "73dfe6")
    line(x - 0.39 * r, y - 0.2 * r, x - 0.15 * r, y - 0.48 * r, I, r * 0.28)
    line(x - 0.42 * r, y + 0.37 * r, x + 0.4 * r, y + 0.41 * r, "1885a1", r * 0.18)
    if r >= 10:
        sewncircle(x, y, r * 0.87, Floss, 0.94, 4.8)


def hoop():
    rect(0, 0, 540, 960, N)
    for i in range(-10, 12):
        sewnline(i * 70, -1, i * 70 + 525, 968, Jean, 1.5, 12)
        sewnline(i * 70, -1, i * 70 - 525, 968, Jean, 1.5, 12)
    # Wooden embroidery frame with brass tensioning clasp
    circ(270, 480, 269, "07142c")
    circ(270, 471, 268, "875236")
    circ(270, 465, 266, "e9ac62")
    for j in range(9):
        circ(270, 465, 249 + j * 1.8, "895d39" if j % 2 else "fedf97", 0.7)
    circ(270, 465, 248, "6e3d23")
    circ(270, 465, 244, Jean)
    sewncircle(270, 465, 233, "9eb4c7", 2.3, 11)
    for x in [245, 280]:
        rect(x, 174, 15, 44, "af7340", 0, 4)
        rect(x + 4, 174, 4, 42, "ffe38c")
    line(229, 184, 305, 184, "d5994e", 9)
    line(229, 182, 305, 182, G, 3)
    rect(225, 173, 15, 24, "ffcf78", 0, 5)
    for x in range(257, 279, 4):
        line(x, 178, x - 3, 189, "a86035", 1.5)
    for s in [-1, 1]:
        for role in [0, 1]:
            x0 = 270 + 198 * s
            y0 = 69 + 804 * role
            start(x0, y0, 1, s * 11 + 180 * role)
            for k in range(2):
                stitchleaf(0, 0, 0.94, -148 + 58 * k, "65945e", "96bc71")
            daisy(0, 0, 0.88, -20, Peach, "ffc895")
            end()
    sewnline(31, 756, 509, 756, "a3cbd4", 2.2, 11)
    sewnline(31, 867, 509, 867, "a3cbd4", 2.2, 11)


def embroidery(idx):
    hoop()
    if idx in [0, 7]:
        for s in [-1, 1]:
            for i in range(4):
                start(270 + s * 159, 475 + (i - 1.5) * 86, 1, -12 + 12 * s)
                stitchleaf(0, 0, 1.05, 30 * s, "82b878", "4a9069")
                daisy(
                    0,
                    2,
                    0.75 + (0.25 if i % 2 else 0),
                    20 * s,
                    Peach if i % 2 else "c7d8e1",
                    "ffb09e" if i % 2 else "f4e6c5",
                )
                end()
    elif idx == 1:
        for j in range(-1, 2):
            daisy(270 + j * 71, 311 - 40 * (1 - abs(j)), 0.74, 12 * j, Peach, "ffb49c")
    elif idx in [3, 4, 5]:
        for x, s in [(208, 1), (332, -1)]:
            stitchleaf(x, 284, 0.94, -73 * s, "82b878", "4a9069")
        text(270, 276, "罐外空气", 22, I)
        for j in range(52):
            x = 93 + j * 6.95
            h = math.sqrt(max(0, 208 * 208 - (x - 270) ** 2)) - 110
            stitch(x, 578, x, 578 + h, "e89654", 7)
        line(92, 582, 448, 582, "f8d586", 22)
        line(90, 572, 450, 572, N, 2)
        sewnline(93, 581, 447, 581, "975535", 2.4)
        text(270, 641, "汽水", 25, N)
    elif idx == 6:
        for j in range(-1, 2):
            daisy(270 + j * 66, 332 - 30 * (1 - abs(j)), 0.86, 8, Peach, "ffb498")
        text(270, 619, "冷镜片遇见暖湿空气", 21, I)
    h = [
        "冰汽水也会冒汗？",
        "哪一罐会湿？",
        "局部放大",
        "水汽藏在哪？",
        "低于露点",
        "水滴越聚越大",
        "眼镜起雾了",
        "水珠来自空气",
    ][idx]
    z = 38 if len(h) > 7 else 43
    text(270, 80, h, z, "4b2b35", "msyhbd.ttc", 4)
    text(270, 77, h, z, "f6e6b9")
    for s in [-1, 1]:
        sewnline(270 + s * 26, 131, 270 + s * 136, 131, "ec988d", 2.6)
    daisy(270, 130, 0.41, -5, "ffbe73", Peach)


def sewstage(idx, u, t):
    if idx in [0, 7]:
        q = u if idx == 0 else 1 - u
        tin(15, 270, 468, 0.915 + ease(q) * 0.035, -7 + 9 * ease(q), 1, t)
        f = 0.24 + 0.19 * ease(q)
        sewncircle(270, 465, 222, Peach, 3.8, 12, f)
        x, y = xy(270, 465, f * tau, 222)
        needle(x, y, 325 + 8 * sin(5 * t), t, 0.9)
    elif idx == 1:
        for i, x in enumerate([164, 376]):
            tin(
                15,
                x,
                472 + 13 * (1 - ease(u * 5 - 0.33 * i)),
                0.674,
                [-5, 5][i],
                ease((u - 0.16) * 1.73) * i,
                t,
            )
            text(x + (-1 if i else 1) * 18, 652, ["常温", "冰镇"][i], 23, [G, T][i])
    elif idx == 2:
        C.save()
        C.clipPath(sk.Path.Circle(270, 465, 229), True)
        z = 1.08 + 3.5 * ease(u)
        tin(15, 281 - 92 * (z - 1), 474 + 26 * sin(5 * u), z, 0, 1, t)
        C.restore()
        circ(319, 451, 96, N, 8)
        sewncircle(319, 451, 96, Floss, 4, 11, ease(u * 1.4))
        needle(*xy(319, 451, ease(u * 1.4) * tau, 96), -60 + 7 * cos(4 * t), t, 0.85)
    elif idx == 6:
        glasses(15, 270, 461, u, t)
    else:
        micro(15, idx, u, t)


# Printed fibres. Cobalt, warm vermilion, persimmon and unprinted washi.
Aiz = "20364a"
Pale = "fff1d0"
Ocean = "16547a"
Teal = "378fa0"
Wood = "dd643f"


def inkshape(verts, c, w=1.75):
    shape(verts, c)
    shape(verts, Aiz, w)


def seal(x, y, words):
    rect(x - 16, y - 23, 32, 46, "c54432", 0, 1.8)
    rect(x - 14, y - 21, 28, 42, Pale, 1, 1.4)
    if EN:
        start(x, y, 1, -90)
        kai(0, 0, _lang(words), 10, Pale, 0.45)
        end()
        return
    for i, k in enumerate(words[:2]):
        kai(x, y - 9 + i * 18, k, 17, Pale, 0.48)


def wave(x, y, z, a, mirror=1):
    start(x, y, z, a)
    C.scale(mirror, 1)
    body = [
        (-320, 118),
        (-257, 98, -224, 59, -160, -66),
        (-117, -140, -22, -177, 44, -129),
        (78, -112, 99, -80, 92, -42),
        (29, -128, -57, -55, -9, 12),
        (23, 62, 125, 99, 198, 28),
        (212, 294),
        (-320, 294),
    ]
    inkshape(body, Ocean, 2.8)
    for j in range(12):
        a1 = 4 * j
        curve(
            [
                (-291 + a1, 127 + 4 * j),
                (-178, 67, -214 + a1, -44, -113 + a1, -97),
                (-64, -130, 36, -158, 78, -66),
            ],
            Teal if j % 3 else Pale,
            2.5 if j % 2 else 1.2,
        )
        curve(
            [
                (-179 + 7 * j, 161 + j * 5),
                (-75, 106 + j * 8, -130 + 4 * j, -23, -62 + 3 * j, -65),
                (-115 + 4 * j, 54, 35, 200 - j * 7, 199, 64 - j * 2),
            ],
            "5fabb2" if j % 3 else "aed4c2",
            3 if j % 2 else 1.35,
        )
    foam = [
        (-318, 123),
        (-237, 66, -217, -10, -182, -47),
        (-177, -75, -166, -75, -168, -47),
        (-118, -123, -57, -170, 14, -143),
        (35, -148, 39, -127, 53, -121),
        (87, -104, 119, -65, 94, -31),
        (92, -57, 81, -43, 72, -87),
        (69, -38, 59, -52, 52, -84),
        (20, -122, 17, -79, 31, -76),
        (64, -50, 34, -35, 26, -65),
        (-14, -127, -35, -68, -18, -70),
        (-2, -83, -4, -43, -31, -51),
        (-49, -91, -76, -94, -96, -31),
        (-102, -48, -85, -109, -127, -52),
        (-114, -10, -155, -2, -146, -43),
        (-200, 28, -196, 62, -226, 43),
        (-234, 72, -254, 85, -318, 123),
    ]
    inkshape(foam, Pale, 1.4)
    rng = Random(443)
    for j in range(47):
        x1 = rng.uniform(-200, 120)
        y1 = -156 + x1 * x1 * 0.002 + rng.uniform(-24, 10)
        r = rng.uniform(1.2, 6)
        circ(x1, y1, r, Pale)
        circ(x1, y1, r, Aiz, 0.8)
    end()


def pine(x, y, z, a):
    start(x, y, z, a)
    curve([(0, 0), (-66, -2, -19, -71, -90, -95), (-112, -123, -111, -133, -127, -156)], Aiz, 6)
    for k in range(4):
        x1 = -36 - k * 29
        y1 = -34 - 40 * k
        for j in range(10):
            x2 = x1 + 18 * cos(j * 3.8)
            y2 = y1 + 12 * sin(j * 3)
            oval(x2, y2, 26, 12, "427164")
            oval(x2, y2, 26, 12, Aiz, 1)
            curve([(x2 - 19, y2 + 2), (x2, y2 - 9, x2 + 17, y2)], Aiz, 0.75)
    end()


def sea():
    rect(0, 0, 540, 960, Pale)
    for y in range(48):
        rgb = [round(v + (b - v) * y / 47) for v, b in zip((42, 102, 143), (250, 220, 171))]
        rect(0, y * 8, 540, 9, ("%02x%02x%02x" % tuple(rgb)))
    circ(378, 261, 99, "bf533b")
    circ(374, 258, 98, "e96a4b")
    for x, y in [(239, 76), (171, 240), (485, 152), (179, 315), (449, 344)]:
        start(x, y)
        a = [
            (-145, 13),
            (12, 9),
            (-35, 7),
            (-58, -4, -24, -5),
            (31, -5),
            (21, -20, 51, -21),
            (118, -22),
            (111, -14, 73, -14),
            (82, -3, 58, 2),
            (148, 3),
            (93, 11, 33, 10),
            (159, 12),
        ]
        shape(a, "d3fff1cf")
        curve([(-32, -1), (23, -1)], "e0bd86", 1)
        end()
    # Fuji with snow gullies
    summit = [
        (17, 441),
        (69, 403, 139, 366, 198, 297),
        (211, 289),
        (227, 295),
        (239, 291),
        (254, 301),
        (280, 335, 331, 379, 475, 444),
    ]
    inkshape(summit, Ocean, 1.4)
    inkshape(
        [
            (125, 366),
            (198, 297),
            (210, 290),
            (228, 295),
            (240, 291),
            (254, 301),
            (280, 329, 315, 367, 354, 385),
            (296, 347),
            (305, 367),
            (268, 340),
            (264, 349),
            (248, 322),
            (227, 315),
            (235, 347),
            (221, 340),
            (222, 367),
            (207, 330),
            (171, 368),
            (185, 338),
        ],
        Pale,
        1,
    )
    for j in range(12):
        curve([(206 + 2 * j, 319 + j * 2), (187, 373, 134 - j * 7, 407 + j * 2)], "6299a2", 1.2)
    rect(0, 426, 540, 534, "3f8795")
    rng = Random(202)
    for j in range(80):
        x = rng.uniform(-5, 550)
        y = rng.uniform(427, 700)
        curve([(x, y), (x + 37, y - 4, x + 57, y + 1)], Pale if j % 2 else Ocean, rng.uniform(0.45, 2.4))
    wave(466, 578, 0.88, 4, -1)
    wave(19, 684, 1.05, -15)
    wave(555, 756, 0.91, -9, -1)
    for j in range(11):
        curve([(-5, 788 + j * 6), (102, 851 + j * 9, 332, 734 + j * 7, 562, 788 + j * 7)], Teal, 3)
    rect(0, 756, 540, 120, Pale)
    line(0, 756, 540, 756, Aiz, 2)
    line(0, 871, 540, 871, Aiz, 2)
    for x in [26, 514]:
        for j in range(3):
            star(x, 790 + 23 * j, 7, "bf533b", 5, 0.47)
    rect(0, 874, 540, 86, Ocean)
    for i in range(4):
        for j in range(-2, 9):
            x = j * 84 + 42 * (i % 2)
            y = 919 + i * 24
            circ(x, y, 45, Ocean)
            for k in (13, 20, 27, 34, 42):
                circ(x, y, k, "bad4be", 1.8)


def woodcan():
    C.translate(132, 240)
    inkshape(
        [
            (-96, -212),
            (-116, -173),
            (-116, 178),
            (-96, 211),
            (0, 228, 96, 211),
            (116, 178),
            (116, -173),
            (96, -212),
        ],
        "d95736",
        4,
    )
    for j in range(10):
        line(-111 + j * 3, -174, -111 + j * 3, 174, "ae3925", 1.55)
        line(79 + j * 3, -174, 79 + j * 3, 174, "ef8860", 1.4)
    for y in [-180, 165]:
        curve([(-113, y), (0, y + 29, 113, y)], Aiz, 12)
        curve([(-113, y), (0, y + 29, 113, y)], Pale, 7)
    oval(0, -212, 97, 18, Aiz)
    oval(0, -213, 94, 14, Pale)
    oval(0, -213, 81, 9, Aiz, 2)
    oval(5, -212, 25, 6, Aiz)
    oval(14, -212, 10, 3, Pale)
    # stylised flying crane with vermilion crown
    circ(0, -24, 92, Pale)
    circ(0, -24, 92, Aiz, 2.4)
    for i in range(8):
        curve([(-82, -48 + 11 * i), (-30, -66 + 11 * i, 20, -21 + 11 * i, 82, -39 + 11 * i)], "f4b589", 1.5)
    inkshape([(-42, 2), (-80, -28, -70, -116, -57, -136), (-47, -99, -3, -79, 24, -18), (-4, 3)], Pale)
    for i in range(6):
        a = -54 + i * 8
        curve([(a, -106 + i * 10), (-47, -53, -23, -22)], Aiz, 3)
    inkshape(
        [
            (-60, 16),
            (-32, -12, 10, -12, 37, -34),
            (54, -48, 17, -75, 65, -85),
            (69, -79),
            (39, -63, 71, -42, 43, -21),
            (8, 11, -16, 39, -60, 16),
        ],
        Pale,
    )
    inkshape([(-48, 14), (-59, -10, -85, 4, -106, -6), (-87, 6, -62, 16, -45, 22)], Aiz)
    inkshape([(62, -85), (96, -92), (65, -80)], "d6a053")
    circ(60, -87, 4, Wood)
    circ(60, -82, 2, Aiz)
    for j in range(9):
        y = 115 + 5 * j
        curve([(-113, y), (-53, y - 32, 16, y + 29, 112, y - 11)], Pale if j % 3 else Aiz, 1.7)
    kai(0, 139, "波   汽   水", 27, Aiz, 4)
    kai(0, 139, "波   汽   水", 27, Pale, 0.63)


def flight(t):
    # The trailing wing pivots at the shoulder and opens at the tips.
    a = t * tau / 3
    start(0, 11, 1, -7 + 8 * cos(a))
    C.scale(1, 0.91 + 0.085 * cos(a - 0.35))
    C.translate(0, -11)
    inkshape([(-18, 14), (-42, 31, -25, 90, 79, 119), (39, 83, 48, 28, 17, -8)], Pale)
    for i in range(7):
        curve([(-19 + 4 * i, 30), (1 + 4 * i, 83 - i * 5, 71 - i * 4, 111 - i * 9)], Aiz, 2.4)
    end()
    seal(83, 57, "白鹤")


def wooddrop(x, y, r):
    if r < 0.8:
        return
    start(x, y, r / 12)
    shape([(0, -14), (-20, 3, -6, 12, 0, 12), (14, 12, 12, -5, 0, -14)], "9fd3d6")
    shape([(0, -14), (-20, 3, -6, 12, 0, 12), (14, 12, 12, -5, 0, -14)], Aiz, 1.65)
    curve([(-6, 4), (-4, 12, 5, 6)], Ocean, 2)
    oval(-3, -2, 2.8, 4, Pale)
    end()


def woodhead(idx):
    # vertical cartouches
    labels = [
        ("冰汽水", "也会冒汗？"),
        ("哪一罐", "会湿？"),
        ("放大看", "罐壁"),
        ("空气里", "藏着水"),
        ("罐壁", "低于露点"),
        ("水蒸气", "凝成水滴"),
        ("眼镜", "也会起雾"),
        ("水珠", "来自空气"),
    ][idx]
    if EN:
        # The Latin title turns with the woodblock. Keep the red and cream panels.
        title = [
            ("Cold soda", "Can it sweat?"),
            ("Two cans", "Which is wet?"),
            ("Zoom in", "On the can"),
            ("Hidden water", "In the air"),
            ("Cooling", "Below dew point"),
            ("Water vapor", "Forms drops"),
            ("Lenses", "Fog up too"),
            ("Water drops", "From the air"),
        ][idx]
        for j, (label, width) in enumerate(zip(title, (220, 245))):
            x = 38 + j * 65
            rect(x + 4, 20, 54, width, Aiz)
            rect(x, 16, 54, width, "b94733" if not j else Pale)
            rect(x + 3, 19, 48, width - 6, Pale if not j else Aiz, 1.3)
            start(x + 27, 16 + width / 2, 1, -90)
            z = min(32, 32 * (width - 22) / font("georgiab.ttf", 32).measureText(label))
            kai(0, -1, label, z, Pale if not j else Aiz, 0.4)
            end()
        seal(455, 64, "浪花")
        return
    for j, x in enumerate([137, 71]):
        h = 60 + 46 * len(labels[j])
        rect(x - 26, 20, 54, h, Aiz)
        rect(x - 30, 16, 54, h, "b94733" if not j else Pale)
        rect(x - 27, 19, 48, h - 6, Pale if not j else Aiz, 1.3)
        for i, m in enumerate(labels[j]):
            kai(x - 3, 66 + i * 46, m, 42, Pale if not j else Aiz, 1.2)
    seal(455, 64, "浪花")


def portrait():
    # ink portrait in navy robe
    inkshape(
        [(49, 752), (61, 658, 183, 636), (227, 560), (331, 559), (359, 631), (465, 661, 489, 752)],
        Ocean,
        4,
    )
    for j in range(4):
        for x in [110, 388]:
            star(x + j * 16, 727 - j * 15, 13, "dc9959", 6, 0.46)
    inkshape([(164, 640), (198, 601), (266, 664), (338, 599), (370, 636), (280, 753), (245, 753)], Pale, 4)
    inkshape([(190, 596), (199, 565), (321, 566), (344, 600), (268, 682)], "edba88", 3)
    inkshape(
        [
            (130, 440),
            (110, 239, 251, 247),
            (408, 234, 403, 428),
            (384, 586, 275, 617),
            (160, 598, 130, 440),
        ],
        "ffe0af",
        3.5,
    )
    for k in [-1, 1]:
        oval(270 + 145 * k, 464, 22, 36, "f2c192")
        oval(270 + 145 * k, 464, 22, 36, Aiz, 3)
        oval(270 + 83 * k, 519, 29, 12, "efb68a")
    oval(271, 218, 70, 54, Aiz)
    inkshape(
        [
            (135, 468),
            (115, 403, 67, 360, 128, 279),
            (153, 143, 410, 160, 446, 321),
            (429, 437, 396, 466),
            (391, 350, 333, 330, 318, 273),
            (299, 328, 180, 322, 160, 373),
            (153, 443, 135, 468),
        ],
        Aiz,
    )
    for j in range(9):
        curve([(131 + j * 3, 331), (172 + j * 4, 192 + j * 3, 342, 181 + j * 6, 414, 298)], "506676", 1.3)
    line(238, 198, 407, 143, "a26534", 7)
    circ(413, 140, 16, Wood)
    for k in range(5):
        circ(*xy(162, 297, k * tau / 5, 25), 18, "c95333")
    circ(162, 297, 15, G)
    for x in [194, 343]:
        curve([(x - 34, 393), (x, 377, x + 34, 396)], Aiz, 6)
        curve([(x - 21, 441), (x, 433, x + 21, 444)], Aiz, 4)
        oval(x, 442, 6, 7, Aiz)
    curve([(270, 448), (258, 492), (273, 496)], "aa7356", 2.4)
    curve([(248, 546), (269, 559, 292, 541)], "b93f37", 4.7)


def woodblock(idx):
    sea()
    if idx in (3, 4, 5):
        rect(61, 250, 418, 437, "b78a52", 0)
        rect(56, 243, 418, 437, Pale)
        rect(63, 250, 404, 423, Aiz, 2)
        rect(68, 255, 394, 413, "bc9164", 0.8)
        for y in [234, 682]:
            rect(36, y, 458, 19, Aiz, 0, 5)
            rect(52, y + 3, 424, 12, "b87537", 0, 2)
            line(54, y + 5, 475, y + 5, Pale, 1.6)
        rect(69, 550, 393, 118, "ebac70")
        for j in range(12):
            curve(
                [(69, 574 + 7 * j), (189, 546 + 7 * j, 320, 602 + 7 * j, 461, 570 + 7 * j)], "d27952", 1.3
            )
        rect(69, 544, 393, 21, Aiz)
        line(71, 551, 459, 551, I, 1.7)
        kai(270, 615, "汽  水", 27, Aiz)
        kai(270, 283, "罐外空气", 26, Aiz)
        seal(424, 292, "剖面")
    if idx == 6:
        portrait()
    woodhead(idx)


def crest():
    wave(52, 684, 0.93, -12)
    wave(501, 744, 0.85, -15, -1)


def wavestage(idx, u, t):
    if idx not in (3, 4, 5, 6):
        for i in range(6):
            x = 202 + i * 43 + 14 * sin(t * 0.54 + i)
            y = 127 + 39 * sin(i * 5 + 0.23 * t)
            a = 4 * sin(t * 2.3 + i)
            curve([(x - 12, y - 5 + a), (x, y - 4, x, y + 4), (x + 2, y - 3, x + 12, y - 5 + a)], Aiz, 1.85)
    if idx in (0, 7):
        v = u if idx == 0 else 1 - u
        tin(16, 288, 457 + 9 * sin(t * 2.09), 0.946 + 0.038 * ease(v), 8 - 14 * ease(v), 1, t)
        C.save()
        C.clipRect(R(0, 0, 540, 756))
        wave(54 + 4 * sin(t * 2.09), 689 + 7 * cos(t * 2.09), 0.91, -12)
        wave(532, 741 + 6 * sin(t * 2.09), 0.84, -15, -1)
        C.restore()
    elif idx == 1:
        for i, x in enumerate([156, 382]):
            tin(16, x, 453 + 10 * sin(t * 2.1 + i), 0.812, [-4, 4][i], i * ease((u - 0.17) * 1.6), t)
            rect(x - 56, 661, 112, 50, Pale, 0, 2)
            rect(x - 54, 664, 107, 44, Aiz, 1.8, 2)
            kai(x, 683, ["常温", "冰镇"][i], 28, Aiz)
    elif idx == 2:
        tin(16, 227, 480, 0.98, -5, 1, t)
        f = ease(u * 1.18)
        x = 396 - 105 * f
        y = 474 - 20 * cos(t * 3)
        r = 113 + 75 * f
        line(x - 65, y + 55, x - 147, y + 205, Aiz, 28)
        line(x - 65, y + 55, x - 147, y + 205, "cf853d", 17)
        C.save()
        C.clipPath(sk.Path.Circle(x, y, r), True)
        circ(x, y, r, Pale)
        tin(16, x - (1.75 + 2 * f) * 85, y + 20, 1.75 + 2 * f, 0, 1, t)
        C.restore()
        circ(x, y, r, Aiz, 13)
        circ(x, y, r, "b77840", 6)
    elif idx == 6:
        glasses(16, 269, 442, u, t)
    else:
        micro(16, idx, u, t)
    if idx in (0, 7):
        for j in range(19):
            f = (j * 0.33 + t * 0.44) % 1
            x = 38 + j * 29 + 23 * sin(j + t)
            y = 629 - 61 * sin(f * pi) + j % 4 * 16
            circ(x, y, 2.2 + 2 * cos(t * 4 + j), Pale)
        rect(0, 756, 540, 117, Pale)
        line(0, 756, 540, 756, Aiz, 2)
        line(0, 872, 540, 872, Aiz, 2)
        for x in [26, 514]:
            for j in range(3):
                star(x, 790 + 23 * j, 7, "bf533b", 5, 0.47)
