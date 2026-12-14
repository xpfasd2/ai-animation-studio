"""Studio cherry and engraved citrus atlas. Vector masters in half-size points."""

import skia as sk, numpy as np, random
from functools import lru_cache
from math import pi, tau, sin, cos, sqrt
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
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "汽水": "Soda",
    "罐外空气": "Air outside",
    "水分子": "Water molecule",
    "罐壁": "Wall",
    "罐壁温度": "Surface temp.",
    "露点 18°C": "Dew point 18°C",
    "示例": "Example",
    "小水滴": "Droplets",
    "水滴汇合": "Drops merge",
    "柠 檬 汽 水": "L E M O N   S O D A",
    "水珠": "Droplet",
    "甲    常温": "A    Room temp.",
    "乙    冰镇": "B    Chilled",
    "空气": "Air",
    "水蒸气": "Vapor",
    "汇成大滴": "Drops merge",
    "图 一    ·    密 封 的 冰 汽 水": "Fig. I    ·    A sealed, chilled can",
    "图 二    ·    罐 壁 剖 面": "Fig. II    ·    A cross section of the wall",
    "冷镜片   ×   暖湿空气": "Cold lenses + humid air",
    "冷镜片遇到暖湿空气": "Cold lenses + humid air",
}


W, H = 540, 960
R = sk.Rect.MakeXYWH
K = "221029"
Pink = "ff558c"
Ice = "abf9ff"
Vanilla = "ffe4cd"
snow = "fffaf8"
Ink = "1a433a"
paper = "faf0d6"
brass = "a66b2f"
dull = "6c7d51"
ruby = "a8402c"


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def col(s):
    if isinstance(s, int):
        return s
    return int(s, 16) + (0xFF000000 if len(s) == 6 else 0)


def brush(v, w=0):
    p = sk.Paint(AntiAlias=True)
    if isinstance(v, sk.Shader):
        p.setShader(v)
    else:
        p.setColor(col(v))
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def lin(x, y, a, b, colors, pos=None):
    return sk.GradientShader.MakeLinear([(x, y), (a, b)], list(map(col, colors.split())), pos)


def rad(x, y, r, colors, pos=None):
    return sk.GradientShader.MakeRadial((x, y), r, list(map(col, colors.split())), pos)


def rect(c, x, y, w, h, p, r=0, stroke=0):
    c.drawRoundRect(R(x, y, w, h), r, r, brush(p, stroke))


def oval(c, x, y, w, h, v, s=0):
    c.drawOval(R(x - w, y - h, w * 2, h * 2), brush(v, s))


def circ(c, x, y, r, v, s=0):
    c.drawCircle(x, y, r, brush(v, s))


def line(c, x, y, X, Y, v, s=1):
    c.drawLine(x, y, X, Y, brush(v, s))


def path(c, d, v, s=0):
    c.drawPath(svg(d), brush(v, s))


def group(c, x, y, scale=1, a=0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(scale, scale)


@lru_cache(80)
def font(name, z):
    face = sk.FontMgr.RefDefault().matchFamilyStyle(
        name.split("+")[0], sk.FontStyle.Bold() if "+" in name else sk.FontStyle.Normal()
    )
    if face is None:
        files = {
            "Arial": "arial.ttf",
            "Arial+": "arialbd.ttf",
            "Georgia": "georgia.ttf",
            "Georgia+": "georgiab.ttf",
            "KaiTi": "simkai.ttf",
            "Microsoft YaHei": "msyh.ttc",
            "Microsoft YaHei+": "msyhbd.ttc",
        }
        face = sk.Typeface.MakeFromFile(font_path(files[name]))
    f = sk.Font(face, z)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def text(c, x, y, txt, z, p, name="Microsoft YaHei", align=0.5, stroke=0):
    if EN:
        txt = EN_LABELS.get(txt, txt)
        if name == "KaiTi":
            name = "Georgia"
        if name == "Microsoft YaHei+":
            name = "Arial+"
        limit = 431 if name == "Georgia" else 462
        if txt == "Dew point 18°C":
            limit = 177 if name == "Georgia" else 201
        elif txt == "A    Room temp.":
            limit = 177
        elif txt == "Water molecule":
            limit = 258
        elif txt == "L E M O N   S O D A":
            limit = 148
        elif txt == "Drops merge" and name == "Georgia" and z < 25:
            limit = 171
        width = font(name, z).measureText(txt)
        if width > limit:
            z = round(z * limit / width, 1)
    f = font(name, z)
    c.drawString(txt, x - f.measureText(txt) * align, y, f, brush(p, stroke))


def image(c, im, x=0, y=0, w=540, h=960):
    c.drawImageRect(im, R(x, y, w, h), sk.SamplingOptions(sk.FilterMode.kLinear))


def plate(w=540, h=960, res=2):
    surf = sk.Surface(w * res, h * res)
    c = surf.getCanvas()
    c.clear(0)
    c.scale(res, res)
    return surf, c


def star(c, x, y, r, color=snow):
    group(c, x, y, r)
    path(c, "M0 -1 Q.04 -.05 .84 0 Q.04 .05 0 1 Q-.04 .05 -.84 0 Q-.04 -.05 0 -1Z", color)
    c.restore()


@lru_cache(1)
def stage():
    sf, c = plate()
    bg = rad(412, 450, 604, "ff98a8 b72b56 520d37 230823 0d0413")
    rect(c, 0, 0, 540, 960, bg)
    for y, r, co in [(468, 281, "26ff72ba"), (468, 270, "18fff8bc")]:
        circ(c, 276, y, r, co, 1)
    r = random.Random(181)
    for i in range(28):
        x, y = r.uniform(0, 540), r.uniform(260, 660)
        sz = r.uniform(11, 66)
        circ(c, x, y, sz, rad(x, y, sz, "26ffceac 00ff8963"))
    rect(c, 0, 674, 540, 286, lin(0, 674, 0, 960, "b7466b 5a193b 240c26 100515 090511"))
    oval(c, 276, 676, 327, 71, rad(270, 662, 320, "ffedd4ff b6ff779c 14ff1488 00b5245a"))
    # Lacquered plinth
    for i in range(6):
        oval(c, 276, 731, 237 - i * 12, 38 - i * 4, "22190214")
    chrome = lin(30, 0, 510, 0, "160419 c3556f 3d102b 1e0d29 080416 620d34 ff798b 38132c")
    rect(c, 35, 685, 470, 38, chrome)
    oval(c, 270, 723, 235, 26, chrome)
    oval(c, 270, 686, 235, 30, lin(28, 671, 490, 704, "942b56 ffe1bc ff648b 631433 320921 eb4a67"), 1.8)
    oval(c, 270, 685, 235, 28, lin(0, 656, 0, 712, "fdabc2 b44065 681236 391029"))
    oval(c, 270, 688, 194, 21, rad(253, 688, 200, "cd0a0013 1817001b"))
    return sf.makeImageSnapshot()


def metal(x1, x2):
    return lin(
        x1,
        0,
        x2,
        0,
        "171325 665566 ffe7db fffbfb aa989f 3d3147 746878 e1cbd0 fffffe 706275 231932 e8b2b1",
        [0, 0.035, 0.118, 0.155, 0.21, 0.38, 0.46, 0.62, 0.72, 0.8, 0.94, 1],
    )


@lru_cache(1)
def cherry_tin():
    sf, c = plate(264, 492, 4)
    c.translate(132, 246)
    m = metal(-105, 105)
    oval(c, 0, 217, 102, 15, m)
    oval(c, 0, 222, 101, 11, m)
    oval(c, 0, 218, 101, 10, "50080019", 3)
    rect(c, -102, -216, 204, 23, m)
    body = svg(
        "M-100 -213 Q-100 -205 -111 -188 Q-117 -178 -117 -165 L-117 178 Q-117 196 -106 205 L-98 219 C-76 233 81 233 98 219 L106 205 Q117 196 117 178 L117 -165 Q117 -179 110 -189 Q101 -202 100 -213Z"
    )
    red = lin(
        -117,
        0,
        117,
        0,
        "801035 d52b4d ff5d78 ff8090 d4153a 9e0d2b 6f011b 430019 260520 54052a ef2950 d24360",
        [0, 0.035, 0.086, 0.121, 0.236, 0.37, 0.55, 0.71, 0.84, 0.92, 0.982, 1],
    )
    c.drawPath(body, brush(red))
    c.save()
    c.clipPath(body, True)
    for y in [-201, 177]:
        oval(c, 0, y, 153, 25, "38ffbdaf", 1.4)
    rect(c, -120, -227, 240, 62, lin(0, -220, 0, -165, "f3170115 91fd9070 20ff3d33 009e0a39"))
    rect(c, -120, 156, 240, 82, lin(0, 156, 0, 233, "00ff1b43 b00c001b 81de4d54"))
    for y in range(12):
        group(c, 0, 0, 1, -19)
        oval(c, 12, 10, (y + 1) * 10, 180 + y * 5, "47ffa087", 0.8)
        c.restore()
    text(c, 0, -142, "N °   0 7       /       S O D A", 10, "ffccb2", "Arial+")
    # flowing diagonal word mark
    group(c, -2, -22, 1, -14)
    c.scale(0.8, 1.08)
    text(c, 0, 0, "R U B Y", 59, "470221", "Georgia+", 0.5, 1)
    text(c, 0, -2, "R U B Y", 59, lin(-110, 0, 110, 0, "fd9d75 fff8cd fff8f2 ffbc70 ffffd9"), "Georgia+")
    line(c, -93, 13, 93, 13, Vanilla, 0.75)
    text(c, 0, 32, "S P A R K L I N G", 13, Vanilla, "Arial+")
    c.restore()
    for x, y in [(-24, 89), (23, 103)]:
        circ(c, x, y, 26, rad(x - 10, y - 10, 35, "ff717e ff1633 980122 38021a"))
        circ(c, x, y, 26, "fcbc7f", 0.9)
        oval(c, x - 9, y - 10, 6, 3, "e9ffdcc4")
        line(c, x, y - 23, 4, 40, "ffdd8f", 2)
    path(c, "M4 42 Q19 23 47 33 Q33 50 4 42", "ffc272")
    text(c, 0, 158, "B L A C K   C H E R R Y", 11, "ffe2ad", "Arial+")
    text(c, 0, 191, "330 ml", 10, "eed5bf", "Arial")
    c.restore()
    for y, h, fill in [
        (-216, 13, m),
        (-220, 13, m),
        (-222, 11, "ffdfd2"),
        (-221, 10, "675663"),
        (-220, 9, metal(-90, 90)),
    ]:
        oval(c, 0, y, 103 if h >= 11 else 96, h, fill)
    oval(c, -14, -218, 27, 5, "594855", 1.5)
    oval(c, 11, -222, 23, 5, "594855")
    oval(c, 9, -224, 22, 4, "ffe7d4")
    oval(c, 15, -224, 10, 2, "714c51")
    return sf.makeImageSnapshot()


@lru_cache(16)
def crystal(hue="red"):
    sf, c = plate(80, 80)
    c.translate(40, 40)
    oval(c, 3, 6, 30, 30, "42150022")
    a, b = ("952e001c", "ebff5255") if hue == "red" else ("eb070e26", "d610cbea")
    circ(c, 0, 0, 30, rad(0, 16, 45, "f6fff3da " + b + " 33291631 " + a))
    circ(c, 0, 0, 29.9, lin(0, -30, 0, 30, "a1300619 42ffffee e6ffebcb"), 1.5)
    oval(c, -7, -13, 16, 9, rad(-8, -14, 14, "f4ffffff 00ffffff"))
    oval(c, -11, -15, 6, 3, snow)
    circ(c, 10, -15, 2.6, snow)
    path(c, "M-19 14Q0 34 21 12 Q4 39 -19 14", "d5ffffff")
    return sf.makeImageSnapshot()


def drop(c, x, y, r, h="red"):
    if r < 0.4:
        return
    image(c, crystal(h), x - 1.33 * r, y - 1.33 * r, 2.66 * r, 2.66 * r)


@lru_cache(1)
def dew():
    r = random.Random(13824)
    spots = []
    for i in range(235):
        x, y = r.uniform(-112, 112), r.uniform(-168, 194)
        radius = 1 + r.random() ** 4 * 7
        if (
            (-85 < y + x * 0.25 < 12 and abs(x) < 98)
            or (abs(x) < 61 and 58 < y < 164)
            or (65 < x < 105 and -54 < y < 179)
        ):
            continue
        if all((dx - x) ** 2 + (dy - y) ** 2 > (radius + dr + 1.5) ** 2 for dx, dy, dr, _ in spots):
            spots.append((x, y, radius, r.random()))
    return spots


def tin(c, x, y, z, t, wet=1, angle=0):
    group(c, x, y, z, angle)
    image(c, cherry_tin(), -132, -246, 264, 492)
    k = 76 * sin(1.75 * t)
    rect(c, -115, -172, 230, 356, lin(k - 45, 0, k + 45, 0, "00ff6268 15ffccaf 2dfdd199 00ff9c87"))
    # A pair of strip lights tracks the rolled lip and the embossed cherry foil.
    az = pi * 0.5 + 0.92 * sin(t * tau / 3)
    for j in (0, 1):
        a = az + j * 0.12
        x0, y0 = 100 * cos(a), -216 + 13 * sin(a)
        line(c, x0 - 8, y0 + cos(a), x0 + 8, y0 - cos(a), "fff9d9", 2.6 - j)
        if not j:
            star(c, x0, y0, 13 * abs(cos(t * tau / 3)))
        x0, y0 = (-24, 89) if j == 0 else (23, 103)
        for d in (0, 3):
            refine_first.arc(c, x0, y0, 24 - d, 24 - d, 206 + 42 * sin(az + j), 58, 0xFFFFDFAD, 1.2)
        oval(c, x0 + 14 * cos(a + pi), y0 - 13, 4, 2.2, snow)
    for j in range(7):
        a = j * 6 + 1
        line(c, a + 4, 41 - a * 0.17, a + 9, 36 - a * 0.14, "a6913a21", 0.85)
    refine_first.finish(c, 9, t, wet)
    for xx, yy, r, f in dew():
        if wet > f * 0.7:
            drop(c, xx, yy, r * ease((wet - f * 0.7) * 3.34))
    p = (t * 0.33 + 0.115) % 1
    yy = -38 + 221 * ease((p - 0.33) * 1.57)
    for off in [9, 70, 137]:
        if yy < off - 9:
            drop(c, 85, off, 6 * wet)
    if yy > -32:
        line(c, 85, max(-32, yy - 50), 85, yy, "25ffc9c5", wet * 4)
    drop(c, 85, yy, (9 + p * 6) * wet * ease((1 - p) * 19) * ease(p * 18))
    for xx, yy, j in [(-75, -109, 0), (-85, 97, 1), (54, -123, 2)]:
        drop(c, xx, yy, 9 * wet)
        star(c, xx - 3, yy - 4, wet * 12 * (0.55 + 0.45 * cos(t * 4.8 + j * 2.11)) ** 6)
    c.restore()


def cherries(c, t):
    for x, y, r in [(395, 693, 51), (454, 686, 42)]:
        circ(c, x, y, r, rad(x - r * 0.47, y - r * 0.61, r * 1.56, "ffabc1 ed1c40 770020 210218 790a25"))
        oval(c, x - r * 0.44, y - r * 0.57, r * 0.23, r * 0.101, "cbffebcb")
        oval(c, x + 2, y - r * 0.78, r * 0.14, 4, "400422")
        path(c, f"M{x + 2} {y - r * 0.78} Q{x - 5} {y - r - 37} 441 560", "45102a", 5)
        path(c, f"M{x + 2} {y - r * 0.78} Q{x - 3} {y - r - 37} 443 560", "c68c4b", 1.4)
        drop(c, x + 14, y + 10, 6)
    group(c, 443, 560, 0.91, -3 + 3 * sin(t * 2))
    path(c, "M0 0Q47 -54 86 -16 Q29 20 0 0", lin(0, -32, 0, 0, "d3de60 429343 093229"))
    path(c, "M0 0Q36 -22 80 -16", "a9c962", 1.3)
    c.restore()


def studio_header(c, idx):
    small = [
        "C O L D    /    S I P",
        "S I D E    B Y    S I D E",
        "M A C R O",
        "W A T E R    V A P O R",
        "D E W   P O I N T",
        "C O N D E N S A T I O N",
        "L E N S    F O G",
        "F R O M    T H E    A I R",
    ][idx]
    text(c, 270, 77, small, 14, "ffbc9a", "Arial+")
    title = (
        [
            "Why do cans sweat?",
            "Which gets wet?",
            "Look closer",
            "Invisible water",
            "A cooler surface",
            "Vapor to liquid",
            "Foggy glasses",
            "Water from the air",
        ]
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
    )[idx]
    text(c, 270, 149, title, 50, lin(0, 98, 0, 162, "fffff1 ffe3cf ff977e"), "Microsoft YaHei+")


def ball(c, x, y, r, clr="ice"):
    a = "ffffff a5faff 4ea7e2 273661 99dff8" if clr == "ice" else "fff1c7 ffb1af ff627d 760334 ff88b9"
    circ(c, x, y, r, rad(x - r * 0.43, y - 0.54 * r, 1.58 * r, a))
    oval(c, x - 0.41 * r, y - 0.54 * r, 0.22 * r, 0.115 * r, snow)


def h2o(c, x, y, z, a):
    group(c, x, y, z, a)
    for s in [-1, 1]:
        line(c, 0, 0, 36 * s, 28, "e3e4f8", 8)
        ball(c, 36 * s, 28, 16)
    ball(c, 0, 0, 30, "rose")
    c.restore()


@lru_cache(4)
def lightmap(layer):
    # Keep expensive gradient fields in a fixed coordinate space.
    sf, c = plate()
    if layer == "air":
        rect(c, 0, 0, 540, 960, rad(347, 489, 505, "4f244c 2f1031 110b1e 080614"))
    elif layer == "shade":
        rect(c, 0, 0, 540, 270, lin(0, 0, 0, 270, "ff110312 ec170517 00170812"))
    elif layer == "mist":
        circ(c, 64, 64, 64, rad(64, 64, 64, "6affc7aa 00ffd7aa"))
    elif layer == "wall":
        rect(c, 0, 200, 127, 536, lin(0, 0, 126, 0, "460b2c b80039 f23548 580324"))
    return sf.makeImageSnapshot()


def studio9(c, idx, u, t):
    if idx in [0, 1, 2, 7]:
        image(c, stage())
        if idx in (0, 7):
            q = ease(u if not idx else 1 - u)
            tin(c, 259, 443, 1.052 + 0.052 * q, t, 1, -5 + 5 * q)
            cherries(c, t)
            for i in range(13):
                phase = (i * 0.367 + t * 0.13) % 1
                xx = 48 + 36 * sin(i * 8 + t) if i % 2 else 467 + 51 * sin(t * 0.8 + i)
                drop(c, xx, 658 - phase * 466, (2 + 7 * (i % 4)) * sin(phase * pi))
        elif idx == 1:
            for j, x in enumerate([151, 389]):
                oval(c, x, 682, 110, 14, "79080018")
                tin(
                    c,
                    x,
                    465 + 34 * (1 - ease(u * 7 - 0.33 * j)),
                    0.925,
                    t,
                    ease((u - 0.16) * 1.72) if j else 0,
                )
                text(c, x, 219, ["常温", "冰镇"][j], 26, [Vanilla, Ice][j], "Microsoft YaHei+")
        else:
            q = ease(u * 1.22)
            z = 0.925 + 2.72 * q + 3 * ease((u - 0.76) * 4.2)
            tin(c, 151 - 780 * q, 465 + q * 110, z, t, 0)
            tin(c, 389 - 119 * q - 91 * q * z, 465 + q * 110, z, t, 1)
            image(c, lightmap("shade"))
            r = 163 - 57 * q + 160 * ease((u - 0.71) * 3.5)
            circ(c, 270, 490, r, Vanilla, 1)
            for j in range(4):
                group(c, 270, 490, 1, j * 90 + t * 22)
                line(c, r - 8, 0, r + 13, 0, snow, 2)
                c.restore()
    else:
        image(c, lightmap("air"))
        rng = random.Random(399)
        for j in range(54):
            x, y = rng.uniform(0, 544), (rng.uniform(0, 960) - t * rng.uniform(6, 25)) % 960
            rr = rng.uniform(1, 13)
            c.drawImageRect(
                lightmap("mist"),
                R(0, 0, 256, 256),
                R(x - rr, y - rr, rr * 2, rr * 2),
                sk.SamplingOptions(sk.FilterMode.kLinear),
            )
        if idx == 6:
            for s in [-1, 1]:
                x = 270 + s * 120
                line(c, x + s * 106, 412, x - s * 69, 313, metal(120, 406), 14)
                line(c, x - s * 69, 313, x - s * 78, 342, "ba897c", 9)
            path(c, "M231 440Q270 415 309 440", metal(227, 314), 10)
            for s in [-1, 1]:
                x = 270 + s * 120
                circ(c, x, 469, 106, rad(x - 53, 428, 171, "c3feb396 5c6e98bf 3a4c195c aeffc3ab"))
                circ(
                    c,
                    x,
                    469,
                    110,
                    lin(x - 100, 341, x + 100, 582, "511326 ffd788 fff5af 6e1b35 fffaca b05748"),
                    10,
                )
                f = ease((u - 0.13) * 1.84)
                circ(
                    c,
                    x,
                    469,
                    104,
                    rad(x, 464, 112, f"{round(f * 224):02x}d4fcff {round(f * 153):02x}b7ecf3"),
                )
                for j in range(430):
                    a = rng.random() * tau
                    rr = sqrt(rng.random()) * 99
                    r = rng.random() ** 3
                    if r < f:
                        drop(c, x + cos(a) * rr, 469 + sin(a) * rr, (1 + r * 4) * f, "blue")
                star(c, x - 67, 382, 12 + 8 * sin(t * 5 + s))
            text(c, 270, 683, "冷镜片   ×   暖湿空气", 28, Vanilla)
        else:
            image(c, lightmap("wall"))
            for j in range(26):
                x, y = rng.random() * 105, 201 + (rng.random() * 536 - t * rng.uniform(30, 65)) % 530
                drop(c, x, y, rng.uniform(2, 11))
            rect(c, 108, 200, 42, 536, metal(108, 150))
            line(c, 151, 200, 151, 736, "ff4761", 4)
            for j in range(13):
                x = 197 + ((rng.random() * 360 - t * rng.uniform(20, 48)) % 365)
                y = 263 + rng.random() * 407 + 26 * sin(t + j)
                size = rng.uniform(0.16, 0.43)
                if idx == 3:
                    size *= ease(max(abs(x - 334) - 135, abs(y - 653) - 49) / 23)
                    size *= ease(max(abs(x - 338) - 99, abs(y - 238) - 24) / 20)
                    size *= ease((((x - 334) ** 2 + (y - 446) ** 2) ** 0.5 - 152) / 18)
                if idx == 5:
                    size *= ease(max(abs(x - 387) - 105, abs(y - 598) - 25) / 20)
                if size > 0.01 and (idx != 4 or x < 261):
                    h2o(c, x, y, size, t * 73 + j * 61)
            text(c, 56, 238, "汽水", 20, snow)
            text(c, 338, 238, "罐外空气", 23, Ice)
            if idx == 3:
                with closeup(c, 9, t, 334, 446, 151):
                    h2o(c, 334, 446, 2.3 + sin(t * 2) * 0.18, -14 + 17 * sin(t * 2.1))
                text(c, 334, 638, "水分子", 33, snow, "Microsoft YaHei+")
                text(c, 334, 676, "H 2 O", 18, Vanilla, "Arial+")
                line(c, 132, 614, 132, 690, Vanilla, 2)
                line(c, 132, 690, 188, 708, Vanilla, 2)
                text(c, 218, 718, "罐壁", 22, snow)
            if idx == 4:
                temp = round(26 - ease((u - 0.21) * 1.55) * 20)
                rect(c, 280, 289, 224, 410, "ec1a112d", 34)
                rect(c, 280, 289, 224, 410, "915970", 34, 1)
                text(c, 392, 344, "罐壁温度", 21, Vanilla)
                text(c, 392, 427, f"{temp}°C", 64, Ice if temp < 18 else Pink, "Arial+")
                line(c, 305, 488, 477, 488, "844363", 8)
                line(c, 305, 488, 305 + temp * 5.73, 488, Ice if temp < 18 else Pink, 8)
                line(c, 408, 467, 408, 508, Vanilla, 2)
                text(c, 392, 565, "露点 18°C", 27, snow)
                text(c, 392, 619, "示例", 19, Vanilla)
            if idx in (4, 5):
                q = ease((u - 0.46) * 2.8) if idx == 4 else 1
                for y, r in [(301, 26), (610, 22), (678, 35), (368, 9)]:
                    drop(c, 153 + r * q, y, r * q, "blue")
                v = u if idx == 5 else 0
                c.save()
                c.translate(153, 0)

                def cap(pos, r):
                    drop(c, r, pos, r, "blue")
                    if r > 8:
                        refine_first.arc(
                            c, r, pos, r * 0.82, r * 0.82, 128 + 38 * sin(3 * t), 44, 0xFFF9E2BC, 1.4
                        )

                refine_first.fuse(c, cap, q, v, 0.62, 504, 62, 16, 44, 168)
                c.restore()
                if idx == 5:
                    for i in range(4):
                        h2o(
                            c,
                            505 - 201 * ((t * 0.64 + i * 0.25) % 1),
                            447 + 35 * sin(t * 3 + i),
                            0.36,
                            t * 33 + i,
                        )
                    text(c, 387, 598, "小水滴" if u < 0.62 else "水滴汇合", 27, Ice)
            for i in [200, 696]:
                rect(
                    c,
                    0,
                    i,
                    157,
                    47,
                    lin(0, i, 0, i + 47, "ff120a1f 00120a1f" if i == 200 else "00120a1f ff120a1f"),
                )
    studio_header(c, idx)


@lru_cache(200)
def svg(s):
    import re

    p = sk.Path()
    for op, coords in re.findall(r"([MLQCZ])([^MLQCZ]*)", s):
        pts = list(map(float, coords.split()))
        {"M": p.moveTo, "L": p.lineTo, "Q": p.quadTo, "C": p.cubicTo, "Z": p.close}[op](*pts)
    return p


def draw(n, idx, u, t):
    pixels = np.empty((1920, 1080, 4), np.uint8)
    sf = sk.Surface(
        pixels, colorType=sk.ColorType.kBGRA_8888_ColorType, alphaType=sk.AlphaType.kPremul_AlphaType
    )
    c = sf.getCanvas()
    c.scale(2, 2)
    (studio9 if n == 9 else atlas)(c, idx, u, t)
    refine_first.scene(c, n, idx, u, t)
    result = Image.frombytes("RGB", (1080, 1920), pixels, "raw", "BGRX")
    if n == 10:
        result.paste((116, 83, 35), (0, 0, 1080, 1920), stock())
    return result


# Botanical plate. Fine hatching and a second pass of paper tooth.
def leaf(c, x, y, ang, size, light=False):
    group(c, x, y, size, ang)
    leafpath = "M0 0 Q15 -36 91 -23 C102 -19 114 -14 135 -19 Q56 41 0 0Z"
    path(c, leafpath, "b8be78" if light else "558566")
    path(c, leafpath, Ink, 1.45)
    path(c, "M-8 1 Q41 -7 123 -17", paper, 1)
    for j in range(18):
        px = 8 + j * 5.4
        y0 = round(-0.127 * px)
        dist = 18 * (sin((j + 1) / 20 * pi) ** 0.8)
        for a in [-1, 1]:
            y1 = y0 + dist * a * (0.88 if a == -1 else 1.14)
            path(c, f"M{px} {y0} Q{px + 6} {y0 + 3 * a} {px + 18} {y1}", Ink, 0.62)
    c.restore()


def lemon(c, x, y, z, angle):
    group(c, x, y, z, angle)
    body = "M-40 -2 Q-42 -17 -32 -25 C-18 -42 16 -54 44 -12 Q47 -6 52 -5 Q57 2 50 6 L44 7 C23 46 -15 48 -37 19 Q-46 9 -40 -2Z"
    path(c, body, "f3c547")
    path(c, body, Ink, 1.05)
    rng = random.Random(888)
    for i in range(8):
        path(c, f"M{-36 + i} 15 Q0 {60 - i * 2} 42 {7 - i}", "986027", 0.56)
    for i in range(280):
        xx, yy = rng.uniform(-35, 41), rng.uniform(-36, 36)
        if (xx / 41) ** 2 + (yy / 36) ** 2 < 0.95:
            circ(c, xx, yy, rng.uniform(0.21, 0.74), "fff2ac" if yy < 0 and xx < 4 else "a8781f")
    path(c, "M-40 -3Q-32 -12 -29 -13L-35 -2L-31 7L-41 0L-50 3L-40 -3", Ink)
    path(c, "M-31 -12Q-14 -33 2 -29", paper, 1)
    c.restore()


@lru_cache(1)
def fruitcan():
    sf, c = plate(264, 482, 3)
    c.translate(132, 241)
    oval(c, 0, 215, 96, 13, Ink)
    oval(c, 0, 213, 95, 13, paper)
    contour = "M-96 -217L-110 -188Q-116 -179 -116 -167L-116 180Q-115 200 -98 211Q0 233 98 211Q115 200 116 180L116 -167Q116 -179 110 -188L96 -217Z"
    path(c, contour, "e8e2b7")
    path(c, contour, Ink, 2.5)
    c.save()
    c.clipPath(svg(contour), True)
    for x1 in range(-116, 116, 2):
        a = abs(x1 - 13) / 132
        line(c, x1, -219, x1, 223, Ink, 0.075 + a**4 * 1.25)
    for x1 in range(-110, -41, 5):
        line(c, x1, -207, x1 + 4, 209, brass, 0.37)
    for y in [-179, 134]:
        path(c, f"M-120 {y} Q0 {y + 33} 120 {y} L120 {y + 36} Q0 {y + 70} -120 {y + 36}Z", Ink)
        for i in [-6, -2, 4, 32, 38, 42]:
            path(c, f"M-120 {y + i} Q0 {y + i + 33} 120 {y + i}", paper if i in [4, 32] else Ink, 1)
    text(c, 0, -139, "C I T R U S    •    N o.  3", 13, paper, "Georgia+")
    text(c, 0, 174, "S P A R K L I N G", 13, paper, "Georgia+")
    text(c, 0, 200, "330 ml", 13, Ink, "Georgia")
    oval(c, 0, 9, 104, 129, "fbf1cf")
    for k in range(4):
        oval(c, 0, 9, 104 - k * 2, 129 - k * 2, Ink if k % 2 == 0 else brass, 1 if k < 3 else 2)
    text(c, 0, -53, "LIMON", 35, Ink, "Georgia+")
    text(c, 0, -32, "B O T A N I C A", 11, brass, "Georgia+")
    leaf(c, 12, 14, -19, 0.58)
    leaf(c, -6, 4, 190, 0.55, True)
    lemon(c, 0, 36, 1.12, 32)
    text(c, 0, 101, "柠 檬 汽 水", 16, Ink, "KaiTi")
    c.restore()
    for y in (-220, -215, -210):
        oval(c, 0, y, 100, 13, paper, 0)
        oval(c, 0, y, 100, 13, Ink, 1.7)
    oval(c, 0, -211, 92, 10, "c0cbb1")
    oval(c, 0, -211, 92, 10, Ink, 1)
    oval(c, 8, -211, 28, 6, paper)
    oval(c, 8, -211, 28, 6, Ink, 1)
    oval(c, 20, -212, 9, 3, Ink)
    return sf.makeImageSnapshot()


def dewprint(c, x, y, r):
    if r < 0.9:
        return
    circ(c, x + 1, y + 1, r, Ink)
    circ(c, x, y, r, "8dc4b6")
    circ(c, x, y, r, Ink, 0.77)
    circ(c, x - r * 0.26, y - r * 0.38, r * 0.3, "fffbdc")
    line(c, x - r * 0.39, y + r * 0.5, x + r * 0.41, y + r * 0.43, paper, max(0.51, r * 0.1))


def green_can(c, x, y, z, wet, t, angle=0):
    group(c, x, y, z, angle)
    image(c, fruitcan(), -132, -241, 264, 482)
    # Etched citrus blossom. The leaves use the same copperplate veins as the specimen.
    for side in (-1, 1):
        group(c, side * 5, -90, 0.34, 0 if side == 1 else 180)
        leaf(c, 0, 0, -5 + 6 * sin(t * tau / 3 + side), 1, side < 0)
        c.restore()
    group(c, 0, -90, 1, 10 * sin(t * tau / 3))
    for j in range(5):
        c.rotate(72)
        oval(c, 0, -8, 5.4, 8, paper)
        oval(c, 0, -8, 5.4, 8, Ink, 0.9)
        line(c, 0, -4, 0, -12, brass, 0.8)
    circ(c, 0, 0, 4.5, "e3ad3b")
    circ(c, 0, 0, 4.5, Ink, 1)
    c.restore()
    refine_first.finish(c, 10, t, wet)
    for i, (a, b, r, phase) in enumerate(dew()):
        if abs(a) < 81 and -110 < b < 119 or i % 3 or b > 154:
            continue
        dewprint(c, a, b, (r + 1.5) * ease((wet - phase * 0.63) * 2.75))
    f = ((t + 0.09) / 3) % 1
    y = -65 + 195 * ease((f - 0.26) * 1.4)
    if y > 6:
        line(c, 86, -31, 86, y, "4660aab1", wet * 5)
    dewprint(c, 86, y, (9 + f * 5) * wet * ease(f * 14) * ease((1 - f) * 15))
    for a, b, r in [(-72, -101, 7), (-92, -35, 10), (-80, 84, 9), (41, -119, 6), (101, 95, 5)]:
        dewprint(c, a, b, r * wet)
    c.restore()


def botanical(c, x, y, a, z):
    group(c, x, y, z, a)
    path(c, "M0 0Q22 -115 140 -188", Ink, 4)
    path(c, "M1 0Q22 -115 140 -188", dull, 2)
    for x1, y1, b, q in [
        (9, -34, 5, 0.7),
        (30, -78, -111, 0.57),
        (45, -98, -3, 0.85),
        (80, -140, -66, 0.64),
        (124, -175, -11, 0.65),
    ]:
        leaf(c, x1, y1, b, q, x1 == 45 or x1 == 30)
    lemon(c, 86, -93, 0.89, 60)
    c.restore()


def letter(c, x, y, txt, z=24, v=Ink):
    text(c, x, y, txt, z, v, "KaiTi", 0.5, 0.56)
    text(c, x, y, txt, z, v, "KaiTi")


def ornaments(c):
    rect(c, 0, 0, 540, 960, paper)
    for j in [16, 20, 26]:
        rect(c, j, j, 540 - 2 * j, 960 - 2 * j, Ink, 1, 1.7 if j == 20 else 0.7)
    for a in [0, 180]:
        group(c, 270, 480, 1, a)
        for k in [-1, 1]:
            group(c, k * 237, -447)
            c.scale(-k, 1)
            leaf(c, 0, 0, 9, 0.42)
            leaf(c, 0, 0, 91, 0.35, True)
            circ(c, 4, 4, 5, ruby)
            c.restore()
        c.restore()
    for y in [86, 854]:
        for s in [-1, 1]:
            line(c, 270 + 15 * s, y, 270 + 162 * s, y, brass, 1)
        path(c, f"M260 {y}L270 {y - 4}L280 {y}L270 {y + 4}Z", brass)
    text(c, 270, 69, "N A T U R A L    H I S T O R Y", 15, Ink, "Georgia")
    text(c, 270, 897, "C o n d e n s a t i o n", 17, brass, "Georgia")


@lru_cache(8)
def book(idx):
    sf, c = plate()
    ornaments(c)
    title = (
        [
            "Why do cans sweat?",
            "Which gets wet?",
            "The can wall",
            "Invisible water",
            "Cooling the air",
            "Drops merge",
            "Why do lenses fog?",
            "Water from the air",
        ]
        if EN
        else [
            "冰汽水也会冒汗？",
            "哪一罐会湿？",
            "放大看罐壁",
            "空气中藏着水",
            "冷却至露点",
            "水汽凝结成珠",
            "镜片为何起雾？",
            "水珠来自空气",
        ]
    )[idx]
    letter(c, 270, 148, title, 48)
    text(
        c,
        270,
        184,
        [
            "Citrus limon",
            "A comparison",
            "An enlarged view",
            "Water vapor" if EN else "Water vapour",
            "The dew point",
            "Coalescence",
            "Misted lenses",
            "Condensation" if EN else "Water from air",
        ][idx],
        18,
        ruby,
        "Georgia",
    )
    if idx in [0, 7]:
        for j in range(23):
            a = 212 * sqrt(1 - ((j - 11) / 12) ** 2)
            line(c, 270 - a, 660 + j * 2.5, 270 + a, 660 + j * 2.5, dull, 0.76)
        botanical(c, 312, 665, -3, 0.93)
        botanical(c, 94, 517, -12, 0.97)
        leaf(c, 161, 650, 188, 0.95)
        leaf(c, 90, 573, -99, 1.08)
        for j in range(3):
            oval(c, 270, 460, 174 + j * 5, 224 + j * 5, brass, 0.64)
        letter(c, 268, 743, "图 一    ·    密 封 的 冰 汽 水", 19, brass)
    elif idx == 1:
        for x in [155, 385]:
            for j in range(12):
                a = 94 * sqrt(1 - ((j - 6) / 7) ** 2)
                line(c, x - a, 624 + j * 2, x + a, 624 + j * 2, dull, 0.77)
        line(c, 270, 296, 270, 616, brass, 0.67)
        for x, txt in [(155, "甲    常温"), (385, "乙    冰镇")]:
            letter(c, x, 699, txt, 28, Ink)
            line(c, x - 68, 719, x + 68, 719, brass, 1)
        leaf(c, 274, 249, 190, 0.68)
        leaf(c, 266, 249, 7, 0.69, True)
    elif idx == 6:
        botanical(c, 165, 641, -8, 1.54)
        for k in range(2):
            oval(c, 270, 463, 215 + k * 4, 221 + k * 4, brass, 0.82)
        letter(c, 270, 736, "冷镜片遇到暖湿空气", 24, Ink)
    elif idx in (3, 4, 5):
        rect(c, 43, 211, 454, 470, "f6eccc", 2)
        for j in range(46):
            line(c, 43 + j * 10, 211, 43 + j * 10, 681, "37898946", 0.36)
        for j in range(47):
            line(c, 43, 211 + j * 10, 497, 211 + j * 10, "37898946", 0.36)
        rect(c, 43, 559, 454, 121, "e9b64f")
        for j in range(16):
            path(
                c,
                f"M43 {567 + j * 7} q".replace(" q", "")
                + f" Q151 {577 + j * 7} 272 {567 + j * 7} Q383 {557 + j * 7} 497 {567 + j * 7}",
                brass,
                0.5,
            )
        rect(c, 43, 534, 454, 26, Ink)
        for j in range(45):
            line(c, 44 + j * 10, 558, 53 + j * 10, 536, paper, 0.6)
        rect(c, 43, 211, 454, 470, Ink, 1, 1.6)
        rect(c, 39, 207, 462, 478, brass, 1, 0.63)
        letter(c, 100, 254, "空气", 24)
        line(c, 87, 545, 87, 510, Ink, 1.1)
        letter(c, 89, 501, "罐壁", 21)
        letter(c, 270, 733, "图 二    ·    罐 壁 剖 面", 20, brass)
    return sf.makeImageSnapshot()


@lru_cache(1)
def stock():
    a = np.random.default_rng(8200).normal(12, 10, (1920, 1080)).clip(0, 64).astype(np.uint8)
    return Image.fromarray(a)


def atom(c, x, y, z, a):
    group(c, x, y, z, a)
    for k in [-1, 1]:
        line(c, 0, 0, k * 30, 23, Ink, 4)
        circ(c, k * 30, 23, 13, paper)
        circ(c, k * 30, 23, 13, Ink, 1.8)
        line(c, k * 30 - 6, 30, k * 30 + 6, 30, brass, 0.85)
    circ(c, 0, 0, 23, "9dc8ae")
    circ(c, 0, 0, 23, Ink, 1.9)
    for j in range(6):
        line(c, -17 + j * 2, 6 + j * 2.8, 17 - j * 2, 6 + j * 2.8, Ink, 0.74)
    circ(c, -7, -7, 6, paper)
    c.restore()


def atlas(c, idx, u, t):
    image(c, book(idx))
    if idx in [0, 7]:
        q = ease(u if idx == 0 else 1 - u)
        green_can(c, 261, 460, 0.944 + 0.035 * q, 1, t, -7 + 6 * q)
        group(c, 167, 627, 1.09, -3 + sin(t * 2) * 4)
        leaf(c, 0, 0, 222, 0.88)
        leaf(c, 10, 12, 195, 0.84, True)
        lemon(c, 5, 24, 1.16, 26)
        c.restore()
        a = (-7 + 6 * q) * pi / 180
        z = 0.944 + 0.035 * q
        fx = 261 + z * (41 * cos(a) + 119 * sin(a))
        fy = 460 + z * (41 * sin(a) - 119 * cos(a))
        line(c, fx, fy, 413, 292, Ink, 1)
        line(c, 413, 292, 465, 292, Ink, 1)
        circ(c, fx, fy, 2, ruby)
        letter(c, 434, 281, "水珠", 19)
    elif idx == 1:
        for i, x in enumerate([155, 385]):
            green_can(
                c, x, 447 + 22 * (1 - ease(6 * u - 0.3 * i)), 0.81, ease((u - 0.16) * 1.65) if i else 0, t
            )
    elif idx == 2:
        c.save()
        c.clipRect(R(34, 206, 472, 540))
        green_can(c, 185, 484, 1.06, 1, t)
        x = 273 + 48 * ease(u * 1.9)
        y = 436 + 56 * sin(u * pi)
        r = 114 + 128 * ease((u - 0.48) * 1.93)
        line(c, x, y, x + 155, y + 192, Ink, 30)
        line(c, x, y, x + 155, y + 192, brass, 18)
        c.save()
        c.clipPath(sk.Path.Circle(x, y, r), True)
        circ(c, x, y, r, paper)
        z = 1.78 + 1.6 * ease(u)
        green_can(c, x - 88 * z, y + 20, z, 1, t)
        c.restore()
        for j, co, k in [(0, Ink, 12), (1, brass, 6), (3, paper, 1)]:
            circ(c, x, y, r + j, co, k)
        c.restore()
    elif idx in [3, 4, 5]:
        rng = random.Random(910)
        for i in range(32):
            x = 58 + rng.random() * 424
            y = 573 + (rng.random() * 109 - t * 16) % 96
            if not (224 < x < 316 and 597 < y < 646):
                circ(c, x, y, rng.uniform(1, 6), brass, 0.94)
        letter(c, 270, 631, "汽水", 27, Ink)
        for i in range(19):
            x = 71 + 405 * rng.random() + 7 * sin(t + i)
            y = 247 + (rng.random() * 246 + t * 17) % 259
            if (
                x < 152
                and (y < 285 or y > 460)
                or idx == 3
                and 146 < x < 398
                and 250 < y < 518
                or idx == 4
                and x > 256
                or idx == 5
                and (abs(y - 403) < 27 and x > 277 or abs(y - 254) < 27 and abs(x - 306) < 70)
            ):
                continue
            atom(c, x, y, 0.33 + 0.12 * sin(i), t * 52 + i * 16)
        if idx == 3:
            with closeup(c, 10, t, 270, 360, 115):
                atom(c, 270, 342, 2.04, 13 * sin(t * 2))
            letter(c, 270, 488, "水分子", 26)
            oval(c, 270, 369, 112, 90, brass, 0.6)
        elif idx == 4:
            temp = 26 - round(ease((u - 0.21) * 1.6) * 20)
            rect(c, 274, 242, 202, 211, paper, 5)
            rect(c, 274, 242, 202, 211, brass, 5, 1)
            letter(c, 375, 283, "罐壁温度", 23)
            text(c, 375, 346, f"{temp}°C", 48, ruby if temp >= 18 else Ink, "Georgia")
            line(c, 286, 364, 464, 364, brass, 0.72)
            letter(c, 375, 402, "露点 18°C", 26, ruby)
            letter(c, 375, 434, "示例", 18)
        if idx != 3:
            q = ease((u - 0.45) * 2.68) if idx == 4 else 1
            v = u if idx == 5 else 0
            for x, r in [(137, 12), (176, 21), (388, 23), (427, 11), (461, 8)]:
                dewprint(c, x, 533 - r * q, r * q)
            c.save()
            c.translate(0, 533)

            def cap(x, r):
                dewprint(c, x, -r, r)
                if r > 8:
                    for j in range(5):
                        radius = r * (0.69 + 0.052 * j)
                        refine_first.arc(
                            c, x, -r, radius, radius, 14 + j * 3, 100 - j * 2, 0xA034654A, 0.76
                        )

            refine_first.fuse(c, cap, q, v, 0.66, 274, 65, 10, 35, horizontal=True)
            c.restore()
            if idx == 5:
                for j in range(3):
                    a = (t * 0.8 + j / 3) % 1
                    atom(c, 196 + 44 * j + 10 * cos(a * 9), 290 + 133 * a, 0.52 - a * 0.18, 50 * t + j)
                letter(c, 306, 254, "水蒸气", 24)
                letter(c, 363, 403, "小水滴" if v < 0.66 else "汇成大滴", 22, ruby)
                path(c, "M356 415L323 442L325 431M323 442L335 440", Ink, 1)
    else:
        group(c, 270, 452 + 16 * (1 - ease(u * 3)), 1, -10 + 10 * ease(u * 2.5))
        path(c, "M-36 -5Q0 -55 36 -5", Ink, 9)
        for k in [-1, 1]:
            x = k * 109
            line(c, x + k * 91, -20, x - k * 9, -163, Ink, 9)
            line(c, x + k * 91, -20, x - k * 9, -163, brass, 4)
            circ(c, x, 0, 93, "ccf3e8bb")
            circ(c, x, 0, 93, Ink, 8)
            circ(c, x, 0, 93, brass, 3)
            f = ease((u - 0.1) * 1.6)
            circ(c, x, 0, 89, f"{round(238 * f):02x}c3dbcb")
            rng = random.Random(78 + k)
            for j in range(198):
                a = rng.random() * tau
                r = 85 * sqrt(rng.random())
                if rng.random() < f:
                    dewprint(c, x + cos(a) * r, sin(a) * r, (1.5 + 2 * sin(j) ** 4) * f)
            line(c, x - 53, 8, x + 1, -55, "ddfff6df", 6)
            line(c, x - 48, 23, x + 7, -41, "ddfff6df", 2)
        c.restore()
