"""Original clay kitchen and surrealist theatre. Frame coordinates in 540 x 960 units."""

import os
from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageFilter as B, ImageColor, ImageOps
import numpy as np

if __package__:
    from .font_paths import font_path
    from .vapor import pickup
else:
    from font_paths import font_path
    from vapor import pickup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"
_EN = {
    "橙子汽水": "Orange soda",
    "冰汽水也会冒汗？": "Why do cans sweat?",
    "哪一罐湿了？": "Which one got wet?",
    "凑近看一眼": "Look closely",
    "空气里的水": "Water in the air",
    "露点是什么？": "What is the dew point?",
    "小水滴抱团": "Drops join forces",
    "眼镜也起雾啦": "Foggy glasses!",
    "水珠来自空气": "Water from the air",
    "罐 外 空 气": "Outside air",
    "罐 壁": "Can wall",
    "水分子": "Water molecule",
    "罐壁温度": "Can surface",
    "露点 18°C": "Dew point 18°C",
    "示例": "Example",
    "凝结成小水滴": "Tiny drops form",
    "汇成大水滴": "Drops merge",
    "常温": "Room temp.",
    "冰镇": "Chilled",
    "冷镜片遇到暖湿空气": "Cold lenses + humid air",
    "汽水": "Soda",
    "罐壁": "Wall",
    "空气": "Air",
    "露点 18°C（示例）": "Dew point 18°C (example)",
    "水滴越聚越大": "Droplets merge and grow",
    "哪一罐会湿？": "Which gets wet?",
    "放大一滴水": "Inside a drop",
    "空气里藏着水": "Invisible water",
    "关键是露点": "The dew point",
    "水蒸气凝结了": "Vapor turns liquid",
    "眼镜起雾也一样": "Foggy glasses",
}


def _lang(value):
    return _EN.get(value, value) if EN else value


_EN_WIDTH = {
    "冷镜片遇到暖湿空气": 312,
    "常温": 116,
    "冰镇": 93,
    "露点 18°C": 159,
    "露点 18°C（示例）": 245,
    "罐壁温度": 148,
    "水分子": 207,
    "橙子汽水": 148,
}
from functools import lru_cache
from math import pi, tau, sin, cos, exp
from random import Random

S = 2


def smooth(f):
    f = min(1, max(0, f))
    return f * f * (3 - 2 * f)


def box(x, y, w, h):
    return tuple(round(2 * i) for i in (x, y, x + w, y + h))


def paste(im, asset, x, y):
    im.paste(asset, (round(x * 2 - asset.width * 0.5), round(y * 2 - asset.height * 0.5)), asset)


def canvas(w=540, h=960):
    return I.new("RGBA", (round(w * 2), round(h * 2)))


def tint(c):
    return np.array(ImageColor.getrgb("#" + c), dtype=np.float32)


@lru_cache(125)
def face(name, s):
    return F.truetype(font_path(name), s)


@lru_cache(196)
def word(txt, size, color, font="msyhbd.ttc", edge="", stroke=0):
    if EN:
        cap = _EN_WIDTH.get(txt, 438) * 2
        txt = _lang(txt)
        width = face(font, size * 2).getlength(txt)
        if width > cap:
            size = max(1, int(size * cap / width))
    f = face(font, size * 2)
    a = f.getbbox(txt)
    pad = stroke * 2 + 9
    layer = I.new("RGBA", (a[2] - a[0] + 2 * pad, a[3] - a[1] + 2 * pad))
    D.Draw(layer).text(
        (pad - a[0], pad - a[1]),
        txt,
        font=f,
        fill="#" + color,
        stroke_width=stroke * 2,
        stroke_fill="#" + (edge or color),
    )
    return layer


def write(im, x, y, *args):
    paste(im, word(*args), x, y)


def move(im, x, y, asset, z=1, rot=0):
    if abs(z - 1) > 0.002:
        asset = asset.resize(
            (max(1, round(asset.width * z)), max(1, round(asset.height * z))), I.Resampling.BICUBIC
        )
    if abs(rot) > 0.1:
        asset = asset.rotate(rot, resample=I.Resampling.BICUBIC, expand=True)
    paste(im, asset, x, y)


def rule(im, coords, hue, size=1):
    D.Draw(im).line(
        [(round(2 * x), round(2 * y)) for x, y in coords],
        fill="#" + hue,
        width=round(size * 2),
        joint="curve",
    )


def ell(im, x, y, w, h, c):
    D.Draw(im).ellipse(box(x - w / 2, y - h / 2, w, h), "#" + c)


def arc(im, x, y, w, h, l, r, c, b):
    D.Draw(im).arc(box(x - w / 2, y - h / 2, w, h), l, r, "#" + c, width=round(b * 2))


def grad(w, h, a, b):
    return I.fromarray(np.linspace(tint(a), tint(b), h * 2).astype("uint8").reshape(h * 2, 1, 3)).resize(
        (2 * w, 2 * h)
    )


cocoa = "542a37"
cream = "ffefd0"
fur = "ff9f42"
toffee = "cc4d23"
mint = "5bd3ba"
blue = "45b5de"
coral = "f65b53"
black = "342137"


@lru_cache(340)
def clay(w, h, color, r=0):
    """Height field, elliptical or filleted; directional and rim light, small imperfections."""
    w, h = int(w * 2), int(h * 2)
    y, x = np.ogrid[:h, :w]
    x = x.astype("f") + 0.5 - w * 0.5
    y = y.astype("f") + 0.5 - h * 0.5
    if r:
        r = min(r * 2, w / 2, h / 2)
        nx = (x - np.clip(x, -w * 0.5 + r, w * 0.5 - r)) / r
        ny = (y - np.clip(y, -h * 0.5 + r, h * 0.5 - r)) / r
        unit = r
    else:
        nx = x / (w * 0.5)
        ny = y / (h * 0.5)
        unit = min(w, h) * 0.5
    q = nx * nx + ny * ny
    nz = np.sqrt(np.maximum(0, 1 - q))
    diffuse = -0.45 * nx - 0.62 * ny + 0.645 * nz
    spec = np.maximum(0, -0.26 * nx - 0.34 * ny + 0.902 * nz) ** 22
    shade = 0.68 + 0.36 * diffuse + 0.13 * ny * ny + 0.095 * nx * nx
    rng = np.random.default_rng(w * 19 + h)
    noise = rng.standard_normal((h, w), dtype=np.float32) * 3.45
    if max(w, h) > 102:
        noise += 1.6 * np.sin(1.5 * np.sqrt((x + 27) ** 2 + (y + 5) ** 2))
    a = np.empty((h, w, 4), "uint8")
    for j, value in enumerate(tint(color)):
        a[:, :, j] = np.clip(
            value * shade + noise + spec * (29 if value > 110 else 19) + [22, 4, 14][j] * (1 - diffuse),
            0,
            255,
        )
    a[:, :, 3] = (np.clip(0.52 + (1 - q) * unit * 0.5, 0, 1) * 255).astype("uint8")
    return I.fromarray(a)


@lru_cache(120)
def shadow(w, h, amount):
    z = canvas(w + 20, h + 20)
    D.Draw(z).ellipse(box(10, 10, w, h), (76, 28, 34, amount))
    return z.filter(B.GaussianBlur(max(2, min(h * 0.35, 10))))


def sh(im, x, y, w, h, amount=92):
    paste(im, shadow(w, h, amount), x, y)


def part(im, x, y, w, h, color, r=0, angle=0):
    a = clay(w, h, color, r)
    if angle:
        a = a.rotate(angle, expand=True, resample=I.Resampling.BICUBIC)
    paste(im, a, x, y)


def snack(im, x, y, d):
    if d < 1:
        return
    d = round(d)
    part(im, x, y, d, d, "70daee")
    ell(im, x - d * 0.15, y - d * 0.2, d * 0.2, d * 0.22, "fffde8")
    if d>14:
        arc(im,x,y,.79*d,.76*d,18,83,"b7fbfb",max(1,d*.068))
    if d >= 10:
        ell(im, x + d * 0.21, y - d * 0.14, d * 0.087, d * 0.096, "f1fefe")


@lru_cache(1)
def pantry():
    im = grad(540, 960, "ffd99b", "f48a59")
    for col in range(7):
        for row in range(7):
            part(im, col * 90, 50 + row * 90, 89, 89, "ffdfaa" if col % 2 else "ffdca3", 6)
    part(im, 270, 379, 510, 584, "ad5836", 29)
    part(im, 270, 372, 498, 579, "fff1cd", 24)
    part(im, 270, 375, 460, 535, "85dbe0", 16)
    for x, y in [(64, 355), (471, 411), (218, 228)]:
        for j in (-1, 0, 1):
            part(im, x + j * 36, y + (12 if j else 0), 81, 54, cream)
    for j, col in enumerate(["539977", "7bba6b", "a4ca71"]):
        for i in range(4):
            part(im, i * 187 + 64 * j, 596 + j * 30 + (i % 2) * 60, 249, 277, col)
    for x in [95, 445]:
        part(im, x, 384, 22, 545, cream, 6)
    part(im, 270, 299, 457, 20, cream, 5)
    part(im, 270, 598, 568, 53, "ca7641", 13)
    for x in range(-10, 621, 70):
        part(im, x, 58, 73, 213, coral if (x + 10) % 140 == 0 else cream, 36)
    for x in [16, 519]:
        part(im, x, 540, 124, 128, "c05f47", 31)
        part(im, x, 476, 144, 30, "f48256", 14)
        for j in range(-3, 4):
            part(im, x + j * 15, 428 + abs(j) * 9, 44, 133, "4d9964", 0, -j * 20)
    im = im.filter(B.GaussianBlur(4.6))
    # table linen
    linen = grad(540, 375, "ffcf9f", "f88b6c")
    a = D.Draw(linen, "RGBA")
    for j in range(13):
        y = 2 * (j * 25 + j * j * 1.28)
        a.rectangle([0, y, 1080, y + 22 + j * 3], (255, 252, 216, 125))
    for i in range(-7, 8):
        a.polygon(
            [(540 + i * 100, 0), (590 + i * 100, 0), (620 + i * 165, 750), (540 + i * 165, 750)],
            (255, 243, 195, 105),
        )
    im.paste(linen, (0, 1170))
    return im


@lru_cache(1)
def kitten():
    im = canvas(440, 328)
    for k in [-1, 1]:
        part(im, 220 + 119 * k, 84, 89, 145, fur, 37, k * 21)
        part(im, 220 + 119 * k, 82, 56, 105, "ff8472", 28, k * 21)
    part(im, 220, 179, 361, 266, fur, 121)
    part(im, 220, 235, 319, 162, cream, 78)
    for a in [-1, 0, 1]:
        part(im, 220 + 38 * a, 71, 17, 45 if a else 54, toffee, 8, -a * 12)
    for k in [-1, 1]:
        part(im, 220 + 118 * k, 222, 49, 24, "ff8d77")
        for j in [0, 1]:
            part(im, 220 + 155 * k, 143 + j * 28, 41, 12, toffee, 5, -k * 12)

    part(im, 220, 208, 29, 20, cocoa)
    for x in [206, 234]:
        arc(im, x, 221, 31, 22, 0, 180, cocoa, 3)
    return im


def cat(im, x, y, t, gaze=0, glasses=None):
    paste(im, kitten(), x, y)
    for k in (-1,1):
        for j in range(3):
            part(im,x+k*(113+j*9),y+42+4*(j%2),4,5,cocoa)
        for j in range(2):
            part(im,x+k*(121+j*12),y-95,7,7,"ffdc90")
        for j in range(2):
            tilt = (-1)**j * 11 + 7 * sin(4*t + .8*j + k)
            part(im,x+164*k,y+55+24*j-34*sin(tilt*pi/180),69,6,cocoa,3,round(k*tilt))
        # The brows lift in slightly different phases.
        brow = 5 * max(0, cos(t*3+k*.4))**4
        part(im,x+78*k,y-27-brow,34,8,"9c4524",4,round(-k*(6+brow)))
    closed = abs(sin(t * 1.61 + 0.23)) < 0.12
    if glasses is not None:
        part(im, x, y + 7, 80, 11, black, 5)
    for k in [-1, 1]:
        ex = x + 78 * k
        if closed:
            arc(im, ex, y + 20, 40, 30, 180, 360, cocoa, 6)
        else:
            part(im, ex, y + 12, 54, 62, "fffbea")
            part(im, ex + gaze, y + 16, 42, 47, black)
            ell(im, ex - 8 + gaze, y + 4, 13, 14, "fffff5")
            ell(im, ex + 9 + gaze, y + 24, 6, 6, "ffeed1")
        if glasses != None:
            a = canvas(160, 160)
            rng = Random(k + 220)
            D.Draw(a).ellipse(box(12, 12, 136, 136), (211, 254, 254, round(21 + 212 * glasses)))
            for i in range(117):
                phi = rng.random() * tau
                r = 60 * sqrt01(rng.random())
                if glasses > rng.random():
                    snack(a, 80 + cos(phi) * r, 80 + sin(phi) * r, 3 + i % 5)
            for l in range(2):
                rule(a, [(26 + l * 14, 83), (63 + l * 14, 34)], "ffffff", 5 - l * 3)
            D.Draw(a).ellipse(box(8, 8, 144, 144), outline="#39273c", width=21)
            arc(a, 80, 80, 138, 138, 207, 315, "74474e", 2)
            paste(im, a, ex, y + 13)


def sqrt01(a):
    return a**0.5


@lru_cache(1)
def soda():
    a = canvas(242, 366)
    part(a, 121, 339, 178, 37, "8c9e96")
    part(a, 121, 334, 178, 34, "e5efe5")
    part(a, 121, 186, 204, 328, mint, 47)
    part(a, 121, 37, 174, 49, "6ccfbb")
    part(a, 121, 28, 186, 44, "a1c5bf")
    part(a, 121, 24, 188, 39, "f9f7cd")
    part(a, 121, 22, 161, 28, "aac2b3")
    part(a, 105, 27, 57, 13, "658b82")
    part(a, 132, 19, 49, 18, "fffbea")
    part(a, 140, 18, 21, 7, "709083")
    for j in range(2):
        arc(a, 121, 282 + j * 10, 202, 64, 5, 175, "fef5b4", 4)
    part(a, 121, 189, 155, 155, "df6844")
    part(a, 121, 183, 151, 151, cream)
    part(a, 121, 183, 131, 131, "ffc450")
    for j in range(9):
        ang = tau * j / 9
        part(a, 121 + 30 * cos(ang), 183 + 30 * sin(ang), 59, 6, cream, 3, round(-j * 40))
    # Tiny thumbprints of pulp, individually modeled in colored clay.
    for j in range(9):
        angle=(j+.5)*tau/9
        for k in range(3):
            r=35+8*k
            xx=121+r*cos(angle+.05*k)
            yy=183+r*sin(angle+.05*k)
            part(a,xx,yy,8,10,"ed8935" if k==1 else "ffdf84")
    for j in range(33):
        angle=j*tau/33
        part(a,121+70*cos(angle),183+70*sin(angle),4,4,"eeaf68")
    part(a, 121, 183, 19, 19, cream)
    part(a, 145, 114, 58, 26, "439f61", 0, 21)
    part(a, 145, 114, 46, 3, "b8db75", 1, 21)
    for j in (-1,0,1):
        part(a,144+10*j,110-4*j,9,2,"a4d870",1,-31)
    for k in (-1,1):
        for j in range(6):
            part(a,121+k*(74+5*sin(j)),238+11*j,5,5,"80ddc4")
    write(a, 121, 83, "P O M", 31, "256960", "arialbd.ttf")
    write(a, 121, 81, "P O M", 31, "fffbe1", "arialbd.ttf")
    write(a, 121, 279, "橙子汽水", 19, cream)
    return a


def popcan(im, x, y, z, t, wet, rot=0):
    a = soda().copy()
    for k in range(2):
        xx=45+149*k
        for j in range(5):
            ell(a,xx,86+j*12,3,6,cream if (j+int(4*t))%4 else "479677")
    ell(a,102+44*sin(2*t),11,12,3,"fffcec")
    rng = Random(540)
    for j in range(62):
        rx, ry = rng.uniform(-92, 92), rng.uniform(-128, 136)
        r = rng.uniform(5, 18) * smooth(2.1 * (wet - rng.random() * 0.51))
        if abs(rx) < 65 and abs(ry) < 116:
            continue
        snack(a, 121 + rx, 184 + ry, r)
    if wet > 0:
        for xx, yy, q in [(58, 105, 18), (181, 149, 23), (91, 221, 15), (80, 254, 19), (53, 200, 13)]:
            snack(a, xx, yy, round(q * wet))
        k = (t * 0.33 + 0.16) % 1
        snack(
            a,
            193,
            162 + 141 * smooth((k - 0.24) / 0.61),
            round(wet * (17 + 8 * k) * smooth((1 - k) * 16)),
        )
    sh(im, x, y + z * 161, 222 * z, 56 * z, 105)
    move(im, x, y, a, z, rot)


def paw(im, x, y, angle=0):
    part(im, x, y, 83, 67, fur, 32, angle)
    for i in [-1, 0, 1]:
        part(im, x + 19 * i, y + 16, 25, 34, cream, 11)


@lru_cache(12)
def cathead(idx):
    txt = [
        "冰汽水也会冒汗？",
        "哪一罐湿了？",
        "凑近看一眼",
        "空气里的水",
        "露点是什么？",
        "小水滴抱团",
        "眼镜也起雾啦",
        "水珠来自空气",
    ][idx]
    a = canvas(535, 117)
    for j, sy in enumerate([6, 0]):
        write(a, 267, 56 + sy, txt, 50, "d06732" if j == 0 else "fff9d6", "msyhbd.ttc", cocoa, 4)
    return a


@lru_cache(1)
def lab():
    a = pantry().filter(B.GaussianBlur(14))
    part(a, 270, 475, 503, 577, "587366", 75)
    part(a, 270, 466, 503, 578, "fff3cd", 75)
    part(a, 270, 462, 465, 539, "449fa4", 65)
    part(a, 270, 467, 457, 522, "91ddd8", 62)
    write(a, 269, 252, "罐 外 空 气", 24, "215257")
    part(a, 270, 640, 464, 161, "ffbb44", 58)
    part(a, 270, 573, 475, 56, "c2d8c9", 23)
    write(a, 270, 572, "罐 壁", 22, "355052")
    write(a, 270, 657, "橙子汽水", 21, "864323")
    return a


def claylab(im, idx, u, t):
    rng = Random(139)
    for k in range(30):
        x = rng.uniform(62, 479)
        y = 616 + (rng.random() * 77 - t * 25) % 77
        if abs(x - 270) > 63:
            part(im, x, y, 7 + k % 9, 7 + k % 9, "fff295")

    def molecule(x, y, z, a):
        for k in [-1, 1]:
            b = a + k * 0.916
            part(im, x + 41 * z * sin(b), y + 41 * z * cos(b), round(z * 44), round(z * 44), "fffdf4")
        part(im, x, y, round(z * 68), round(z * 68), coral)

    for i in range(11):
        x = 76 + (i * 156) % 365 + 17 * sin(i + t * 1.2)
        y = 289 + (i * 69 + t * 39) % 221
        if idx == 3 and 152 < x < 391:
            continue
        if idx == 4 and x > 198:
            continue
        if idx==5 and (297<y<359 or 194<x<346):
            continue
        molecule(x, y, 0.33, t * 2.3 + i)
    if idx == 3:
        z, dx, dy, turn = pickup(t)
        x, y = 270 + dx*101, 354 + dy*101 + 6*cos(3*t)
        sh(im, x, 445, (117-17*sin(t*4))*z, 18*z, round(52*z))
        for side in (-1, 1):
            for j in range(3):
                a = j * .37 - .58
                r = z * (101 + 6*cos(4*t-j))
                d = max(2, round(z*(12-2*j)))
                part(im, x+side*r*cos(a), y+r*sin(a), d, d, "fff5a2" if j==1 else "fff9eb")
        molecule(x, y, z*(1.33 + 0.12*sin(t*4)), 0.48*sin(t*2) - turn*pi/180)
        arc(im,x,y,68*z,65*z,198,251,"ffc5a4",4*z)
        for j in range(3):
            arc(im,x+10*z,y+8*z,(26+j*7)*z,(26+j*7)*z,13,70,"d84641",max(.7,1.6*z))
        write(im, 270, 487, "水分子", 28, "245257")
    if idx == 4:
        tmp = 26 - round(20 * smooth((u - 0.22) * 1.52))
        part(im, 333, 389, 237, 208, cream, 43)
        part(im, 250, 388, 29, 160, "9e7a5a", 14)
        h = 31 + tmp * 3.8
        part(im, 250, 461 - h / 2, 21, round(h), blue if tmp < 18 else coral, 10)
        part(im, 250, 456, 35, 35, blue if tmp < 18 else coral)
        write(im, 353, 321, "罐壁温度", 20, cocoa)
        write(im, 353, 371, f"{tmp}°C", 44, "127997" if tmp < 18 else toffee, "arialbd.ttf")
        write(im, 353, 431, "露点 18°C", 21, cocoa)
        write(im, 353, 462, "示例", 14, cocoa)
    if idx in (4, 5):
        p = smooth((u - 0.46) * 2.25) if idx == 4 else 1
        g = u if idx == 5 else 0
        for x, d in [(98, 38), (158, 19), (381, 38), (436, 19)]:
            snack(im, x, 549 - p * d * 0.5, d * p)
        if p > 0:
            sh(im,270,547,(147 - 64*smooth((g-.55)*8))*p,10,104)
        if g < 0.62:
            z = smooth(g * 1.8)
            d = (29 + 36 * z) * p
            for k in [-1, 1]:
                snack(im, 270 + (59 - 31 * z) * k, 548 - d / 2, d)
        else:
            r = 93 + round(7 * sin(32 * g) * exp(-5 * (g - 0.62)))
            # A few frames of squash and rebound, always planted against the wall.
            off = round(18 * exp(-10*(g-.62)) * cos(38*(g-.62)))
            drop=canvas(r+4,r+4)
            snack(drop,r/2+2,r/2+2,r)
            drop=drop.resize((2*(r+4+off),2*(r+4-off)),I.Resampling.BICUBIC)
            paste(im,drop,270,547-(r-off)/2)
        if idx == 5:
            write(
                im,
                270,
                329,
                "凝结成小水滴" if u < 0.62 else "汇成大水滴",
                31,
                cream,
                "msyhbd.ttc",
                cocoa,
                3,
            )
            for j in [0, 1]:
                molecule(241 + j * 58, 369 + 95 * ((t * 1.3 + j * 0.53) % 1), 0.33, t * 3 + j)


def clayfilm(idx, u, t):
    # Animate on twos for a tactile, stop-frame cadence.
    t = round(t * 12) / 12
    if idx in (3, 4, 5):
        im = lab().copy()
        claylab(im, idx, u, t)
    else:
        im = pantry().copy()
        if idx in (0, 7):
            p = smooth(u if idx == 0 else 1 - u)
            y = 346 - 11 * p + 5 * sin(5 * t)
            x = 291 + 14 * sin(t * 2)
            part(im, 255, 522, 264, 187, fur, 78)
            cat(im, x, y, t, -5 + 7 * sin(t * 2))
            popcan(im, 215, 587, 0.84, t, 1, -4 + 5 * sin(2 * t))
            paw(im, 139, 599 + 5 * cos(t * 4), 12)
            paw(im, 300, 590 + 7 * sin(t * 5), -15)
            sh(im, 412, 697, 139, 28)
            part(im, 416, 652, 113, 102, "ffa128")
            part(im, 434, 598, 56, 22, "54af57", 0, 28)
            for i in range(3):
                xx = 90 + i*47 + (28-8*i)*smooth(2*u-.25*i)
                sh(im,xx,722+4*i,26-3*i,7,108)
                snack(im,xx,712+i*6,22-i*4)
        elif idx == 1:
            cat(im, 264, 337, t, round(8 * sin(t * 1.8)))
            for j in [0, 1]:
                x = 145 + 247 * j
                popcan(
                    im,
                    x,
                    566 + 24 * (1 - smooth((u - 0.04 * j) * 6)),
                    0.92,
                    t,
                    smooth((u - 0.16) * 1.9) if j else 0,
                )
                part(im, x, 751, 136, 50, cream, 23)
                write(im, x, 750, ["常温", "冰镇"][j], 23, cocoa if j == 0 else "157997")
        elif idx == 2:
            cat(im, 153, 348, t, 7)
            z = 1.14 + smooth(u) * 1.6
            popcan(im, 302 - 66 * z, 510, z, t, 1, 0)
            x = 315 + 18 * cos(5 * t)
            y = 456 + 32 * sin(6 * t)
            part(im, x + 137, y + 150, 47, 194, toffee, 21, 43)
            crop = im.crop(box(x - 113, y - 113, 226, 226)).resize((640, 640), I.Resampling.BICUBIC)
            mask = I.new("L", (640, 640))
            D.Draw(mask).ellipse((0, 0, 639, 639), 255)
            im.paste(crop, (round(x * 2 - 320), round(y * 2 - 320)), mask)
            lens = canvas(358, 358)
            D.Draw(lens).ellipse(box(9, 9, 340, 340), (156, 252, 254, 39), outline="#613038", width=37)
            arc(lens, 179, 179, 326, 326, 178, 281, "ffaf55", 6)
            arc(lens, 179, 179, 266, 266, 196, 259, "fffaf4", 10)
            paste(im, lens, x, y)
            paw(im, x + 156, y + 162, 14)
        else:
            part(im, 270, 565, 264, 221, fur, 94)
            y = 389 + 7 * sin(t * 4)
            cat(im, 269, y, t, 3, smooth((u - 0.12) * 1.57))
            paw(im, 159, 607, 7)
            paw(im, 382, 607, -7)
            part(im, 270, 715, 352, 68, cream, 30)
            write(im, 270, 712, "冷镜片遇到暖湿空气", 26, cocoa)
    paste(im, cathead(idx), 270, 147)
    return im


def draw(n, idx, u, t):
    return (clayfilm if n == 19 else dream)(idx, u, t).convert("RGB")


# Surrealist set: checkerboard portals, floating eyes, ribbon geography.
plum = "210d44"
mag = "f94998"
lemon = "fcf785"
ivory = "fffde5"
aqua = "6cfce7"


def poly(im, pts, c):
    D.Draw(im).polygon([(round(x * 2), round(y * 2)) for x, y in pts], fill="#" + c)


def twinkle(im, x, y, r, c):
    poly(
        im,
        [
            (x, y - r),
            (x + r * 0.19, y - r * 0.23),
            (x + r * 0.75, y),
            (x + r * 0.18, y + r * 0.23),
            (x, y + r),
            (x - r * 0.18, y + r * 0.23),
            (x - r * 0.75, y),
            (x - r * 0.19, y - r * 0.23),
        ],
        c,
    )


@lru_cache(4)
def dreamset(micro):
    im = grad(540, 960, "230852", "fb59a6")
    rng = Random(731)
    for j in range(500):
        x = rng.randrange(540)
        y = rng.randrange(940)
        twinkle(im, x, y, rng.uniform(0.5, 3.4), ivory)
    for j in range(9):
        arc(im, 277, 449, 620 + j * 19, 690 + j * 19, 1, 359, "eb8be4", 0.75)
    for j in range(8):
        cols = [lemon, "fd9662", "f65876", "ee298a", "902ed4", "4b1c8c", "273487", aqua]
        D.Draw(im).rounded_rectangle(
            box(56 + 8 * j, 192 + 8 * j, 428 - 16 * j, 753), radius=428 - j * 16, fill="#" + cols[j]
        )
    gap = grad(328, 454, "f789c8", "ffdb7b")
    mask = I.new("L", gap.size)
    D.Draw(mask).rounded_rectangle((0, 0, 655, 1250), radius=328, fill=255)
    im.paste(gap, (212, 488), mask)
    # perspective checkerboard
    d = D.Draw(im)
    d.rectangle((0, 1318, 1080, 1920), "#fad6e7")
    for row in range(19):
        y1 = 659 + row**2 * 1.1
        y2 = 659 + (row + 1) ** 2 * 1.1
        for j in range(-20, 20):
            if (j + row) % 2:
                continue

            def x(a, y):
                return 270 + a * (18 + 0.52 * (y - 659))

            poly(im, [(x(j, y1), y1), (x(j + 1, y1), y1), (x(j + 1, y2), y2), (x(j, y2), y2)], plum)
    for k in [-1, 1]:
        for j in range(8):
            x = 270 + k * (271 - j * 15)
            y = 686 - 19 * j
            poly(im, [(x, y), (x + k * 83, y + 9), (x + k * 83, 752), (x, 741)], "58329c")
            poly(im, [(x, y), (x + k * 83, y + 9), (x + k * 65, y - 5), (x - k * 15, y - 16)], "ffa2df")
            rule(im, [(x, y), (x, 740)], plum, 1.5)
    for j in range(11):
        ovalw = 329 - 18 * j
        arc(im, 270, 699, ovalw, ovalw * 0.25, 0, 359, mag if j % 2 else aqua, 7)
    # engraved sunrise
    ell(im, 271, 400, 196, 196, "ff3947")
    for j in range(14):
        y = 387 + 6 * j
        s = (98**2 - (y - 400) ** 2) ** 0.5
        rule(im, [(271 - s, y), (271 + s, y)], lemon, 0.75 + j * 0.16)
    return im


@lru_cache(2)
def dreamcloud(k):
    im = canvas(244, 142)
    for x, y, r in [
        (78, 83, 40),
        (41, 93, 24),
        (147, 68, 54),
        (189, 93, 29),
        (219, 101, 17),
        (112, 97, 26),
    ]:
        ell(im, x, y + 6, r * 2, r * 2, plum)
        ell(im, x, y, r * 2, r * 2, ivory)
        for j in range(14):
            yy = y + r * (j / 14 * 0.8 - 0.08)
            w = r * sqrt01(1 - ((yy - y) / r) ** 2)
            rule(im, [(x - w, yy), (x + w, yy)], "b47aad", 0.5 + j * 0.09)
    if k < 0:
        im = ImageOps.mirror(im)
    return im


@lru_cache(2)
def planet(k):
    a = canvas(178, 116)
    x, y = 89, 58
    arc(a, x, y, 162, 34, 180, 360, lemon, 8)
    ell(a, x, y, 91, 91, plum)
    ell(a, x, y, 85, 85, mag if k else aqua)
    for j in range(-9, 10):
        yy = j * 4.2
        r = sqrt01(42**2 - yy * yy)
        rule(a, [(x - r, y + yy), (x + r, y + yy)], lemon if k else "5369ad", 1.2 + j * 0.11)
    arc(a, x, y, 162, 34, 0, 180, lemon, 8)
    arc(a, x, y, 161, 35, 0, 180, plum, 1)
    return a.rotate(21 if k else -25, resample=I.Resampling.BICUBIC, expand=True)


def eye(im, x, y, w, h, t, iris):
    for j in range(-3, 4):
        r = j * 0.35
        rule(
            im,
            [
                (x + sin(r) * w * 0.42, y - cos(r) * h * 0.52),
                (x + sin(r) * w * 0.54, y - cos(r) * h * 0.88),
            ],
            plum,
            3,
        )
    z = max(0.12, min(1, abs(sin(t * 2.06)) * 6))
    a = x + cos(t * 3) * w * 0.072
    for i, c in enumerate([plum, ivory]):
        poly(
            im,
            [
                (x + w * j / 48, y - k * (0.5 * h * z - i * 4) * sin((j + 24) * pi / 48) ** 0.83)
                for k in (-1, 1)
                for j in (range(-24, 25) if k == 1 else range(24, -25, -1))
            ],
            c,
        )
    for s, c in [(0.9, plum), (0.81, iris), (0.55, plum), (0.32, "482384")]:
        ell(im, a, y, h * s, h * s * z, c)
    for j in range(24):
        ang=j*tau/24+t*.41
        reach=.39 if j%3 else .405
        rule(im,[(a+h*r*cos(ang),y+h*r*sin(ang)*z) for r in (.29,reach)],
             "3174bc" if j%3 else ivory,1.4)
    ell(im, a - h * 0.14, y - h * 0.15 * z, h * 0.15, h * 0.15 * z, ivory)
    twinkle(im, a + 11, y + 5, 5 * z, ivory)


def waves(im, x, y, r, t):
    for i in range(6):
        z = r * (1 - 0.115 * i)
        b = 0.6 * sin(t * 2 + i * 0.54)
        pts = [
            (x + (z + z * 0.065 * sin(6 * k + b)) * sin(k), y + (z + z * 0.065 * sin(6 * k + b)) * cos(k))
            for k in np.linspace(0, tau, 87)
        ]
        poly(im, pts, [plum, lemon, mag, plum, aqua, ivory][i])


@lru_cache(1)
def delirium():
    im = canvas(240, 394)
    for y in [362, 365, 366]:
        ell(im, 120, y, 182, 36, plum)
    ell(im, 120, 361, 178, 34, ivory)
    d = D.Draw(im)
    d.rounded_rectangle(box(14, 14, 212, 364), radius=78, fill="#" + plum)
    body = canvas(204, 355)
    body.paste(grad(204, 355, "f956b1", "ff8944"))
    for j in range(-4, 20):
        for k in range(-2, 14):

            def xy(j, k):
                return k * 22 + 5 * sin(j * 0.5), j * 21 + 8 * sin(k * 0.8 + j * 0.29) + 5 * cos(
                    j * 0.44
                ) + 5 * (k - 5) ** 2 / 17

            poly(
                body,
                [xy(j, k), xy(j + 1, k), xy(j + 1, k + 1), xy(j, k + 1)],
                (plum if (j + k) % 2 else "ffddb0")
                if j < 4 or j >= 13
                else ("f55599" if (j + k) % 2 else "ff89a6"),
            )
    mask = I.new("L", body.size)
    D.Draw(mask).rounded_rectangle((0, 0, 407, 709), radius=72, fill=255)
    im.paste(body, (36, 37), mask)
    for j in range(6):
        arc(im, 120, 190, 177 - 7 * j, 177 - 7 * j, 0, 359, [plum, aqua, plum, ivory, plum, lemon][j], 4)
    ell(im, 120, 190, 141, 141, lemon)
    for j in range(12):
        ang = tau * j / 12
        twinkle(im, 120 + 63 * cos(ang), 190 + 63 * sin(ang), 4, plum)
    write(im, 120, 301, "L U C I D", 25, lemon, "georgiab.ttf", plum, 3)
    for i, c in enumerate([plum, lemon, plum, ivory, "f6a3c4"]):
        ell(im, 120, 27 - i * 1.5, 191 - i * 8, 49 - i * 4, c)
    ell(im, 105, 22, 63, 20, plum)
    ell(im, 126, 17, 57, 17, ivory)
    ell(im, 137, 16, 22, 8, plum)
    return im


def water(im, x, y, d):
    if d < 0.8:
        return
    ell(im, x, y, d, d, plum)
    ell(im, x, y - d * 0.028, d * 0.85, d * 0.85, aqua)
    ell(im, x, y - d * 0.155, d * 0.70, d * 0.55, "8785ff")
    ell(im, x - d * 0.17, y - d * 0.22, d * 0.23, d * 0.24, ivory)
    if d >= 18:
        twinkle(im, x + d * 0.12, y + d * 0.2, d * 0.14, ivory)


def tin2(im, x, y, z, rot, wet, t):
    a = delirium().copy()
    # Reflections bow around the checkerboard before the eye and the beads.
    film=canvas(240,394)
    for base,width,ink in [(38,19,(255,238,196,88)),(61,6,(255,254,232,124)),(182,31,(44,8,60,75))]:
        strip=[(base+9*sin(2*t)+.00045*(yy-170)**2,yy) for yy in range(53,341,7)]
        D.Draw(film).polygon([(int(2*(xx+dx)),2*yy) for dx in (0,width)
                             for xx,yy in (strip if dx==0 else strip[::-1])],fill=ink)
    a.alpha_composite(film)
    eye(a, 120, 190, 121, 65, t, aqua)
    for j in range(22):
        angle=t*.74+j*tau/22
        twinkle(a,120+80*cos(angle),190+80*sin(angle),4.6 if j%2 else 2,ivory)
    for k in range(2):
        for j in range(3):
            xx=120+(-1)**k*(68-j*23)
            yy=69+178*k+10*sin(t*2+j)
            twinkle(a,xx,yy,7+2*sin(j+t*3),lemon)
    rng = Random(128)
    for j in range(89):
        dx = rng.uniform(-96, 96)
        dy = rng.uniform(-133, 151)
        r = rng.uniform(4, 21) * smooth(2.3 * (wet - rng.random() * 0.51))
        if abs(dy + 3) < 90 and abs(dx) < 83 or 74 < dy < 118:
            continue
        water(a, 120 + dx, 193 + dy, r)
    for i in [0, 1]:
        p = (t * 0.33 + 0.31 * i) % 1
        water(a, 31 + 177 * i, 111 + 190 * smooth(p), 26 * wet * sin(p * pi) ** 0.48)
    move(im, x, y, a, z, rot)


def cosmic_atom(im, x, y, r, t):
    for k in [-1, 1]:
        phi = t * 0.58 + 0.911 * k
        xx = x + sin(phi) * r * 1.37
        yy = y + cos(phi) * r * 1.37
        rule(im, [(x, y), (xx, yy)], plum, max(1, r * 0.23))
        ell(im, xx, yy, 1.24 * r, 1.24 * r, plum)
        ell(im, xx, yy, 1.03 * r, 1.03 * r, ivory)
    ell(im, x, y, r * 2, r * 2, plum)
    ell(im, x, y, r * 1.78, r * 1.78, mag)
    if r>14:
        for j in range(11):
            a=j*tau/11+t
            ell(im,x+.74*r*cos(a),y+.74*r*sin(a),3,3,ivory)
    twinkle(im, x, y, r * 0.72, lemon)


@lru_cache(1)
def graintype():
    return I.fromarray(
        np.clip(np.random.default_rng(1626).standard_normal((1920, 1080)) * 10 + 9, 0, 35).astype("uint8")
    )


def dream(idx, u, t):
    im = dreamset(0).copy()
    for k in [-1, 1]:
        paste(
            im, dreamcloud(k), 270 + k * (224 + sin(t * 0.6 + k) * 24), 409 + k * 68 + 16 * sin(t * 0.96)
        )
        paste(im, planet(k > 0), 270 + k * (182 + 8 * cos(t)), 268 + k * 36 + 17 * sin(t * 2))
    if idx in (0, 7):
        z = 1.08 + 0.046 * cos(t * 2)
        x = 269 + 18 * sin(t * 1.5)
        y = 467 + 22 * cos(t * 2.26)
        for j in range(3):
            arc(im, x, y, 475 - j * 8, 143 + j * 7, 180, 360, [plum, lemon, plum][j], 5)
        # Three moons pass behind the can, then return in front with depth scaling.
        def moons(front):
            for j in range(3):
                phi=t*2.21-.22*j
                depth=sin(phi)
                if (depth>=0) == front:
                    water(im,x+231*cos(phi),y+73*depth,(36-10*j)*(1+.23*depth))
        moons(False)
        tin2(im, x, y, z, -11 + 10 * cos(t * 2), 1, t)
        for j in range(3):
            arc(im, x, y, 475 - j * 8, 143 + j * 7, 0, 180, [plum, lemon, plum][j], 5)
        moons(True)
        for i in range(6):
            xx = 270 + 198 * (-1) ** i + 32 * cos(t * 2.8 + i * 4)
            water(im, xx, 599 + 74 * cos(t * 2 + i), 22 + i * 3)
    elif idx == 1:
        for i in [0, 1]:
            x = 145 + 247 * i
            tin2(
                im,
                x,
                480 + 16 * sin(t * 2 + i),
                0.92,
                (-1) ** i * (4 + 5 * cos(t * 3)),
                smooth((u - 0.18) * 1.8) if i else 0,
                t + i * 0.24,
            )
            write(im, x, 703, ["常温", "冰镇"][i], 28, [lemon, aqua][i], "msyhbd.ttc", plum, 4)
    elif idx == 2:
        z = 1.1 + 1.58 * smooth(u)
        tin2(im, 275 - 62 * smooth(u), 472, z, 9 - 18 * u, 1, t)
        r = 70 + 429 * smooth((u - 0.39) * 1.56)
        waves(im, 271, 459, r, t)
        water(im, 271, 459, r * 0.7)
    elif idx == 6:
        waves(im, 270, 459, 243, t)
        for k in [-1, 1]:
            x = 270 + k * 113
            ell(im, x, 478, 207, 207, lemon)
            eye(im, x, 478, 191, 93, t, aqua)
        rule(im, [(241, 467), (298, 467)], plum, 14)
        for k in [-1, 1]:
            x = 270 + k * 113
            fog = smooth((u - 0.11) * 1.73)
            overlay = canvas(215, 215)
            rng = Random(751 + k)
            D.Draw(overlay).ellipse(box(8, 8, 198, 198), (172, 244, 222, round(fog * 225)))
            for j in range(99):
                a = rng.random() * tau
                d = rng.random() ** 0.5 * 91
                if rng.random() < fog:
                    water(overlay, 108 + cos(a) * d, 108 + sin(a) * d, rng.uniform(4, 11))
            paste(im, overlay, x, 478)
            arc(im, x, 478, 209, 209, 0, 360, plum, 10)
            arc(im, x, 478, 219, 219, 0, 360, mag, 4)
        write(im, 270, 711, "冷镜片遇到暖湿空气", 23, ivory, "msyhbd.ttc", plum, 4)
    else:
        waves(im, 270, 462, 238, t)
        ell(im, 270, 462, 389, 389, plum)
        rng = Random(669)
        # Southern hemisphere of the planet represents the soda.
        d = D.Draw(im)
        d.chord(box(78, 270, 384, 384), 28, 152, "#f75099")
        for j in range(29):
            x = 183 + 172 * rng.random()
            y = 565 + (rng.random() * 92 - 27 * t) % 57
            if abs(x - 270) < 43 and y > 577:
                continue
            ell(im, x, y, 6, 6, lemon)
        rule(im, [(101, 554), (439, 554)], ivory, 14)
        rule(im, [(102, 555), (439, 555)], "9881ed", 6)
        write(im, 267, 605, "汽水", 23, lemon)
        write(im, 146, 529, "罐壁", 20, ivory)
        write(im, 270, 309, "空气", 23, aqua)
        for i in range(29):
            phi = tau * rng.random() + t * 0.24
            x = 270 + cos(phi) * 157
            y = 454 + sin(phi) * 150
            if 347 < y < 487:
                cosmic_atom(im, x, y, 8.5, t + i)
        if idx == 3:
            for j in range(36):
                phi=j*tau/36+t*.42
                d=5 if j%3 else 9
                ell(im,270+103*cos(phi),427+83*sin(phi),d,d,mag if j%3 else lemon)
            z, dx, dy, turn = pickup(t)
            for j in range(2):
                theta = t*.42 + pi*j
                x, y = 270+103*cos(theta), 427+83*sin(theta)
                ell(im, x, y, 28, 28, lemon)
                ell(im, x, y, 20, 20, mag)
                ell(im, x+4*cos(t*4), y+4*sin(t*4), 10, 10, plum)
            cosmic_atom(im, 270+110*dx, 421+110*dy, 47*z, t*1.4-turn*.03)
            write(im, 270, 706, "水分子", 30, ivory, "msyhbd.ttc", plum, 3)
        elif idx == 4:
            temp = 26 - round(20 * smooth((u - 0.21) * 1.6))
            write(im, 270, 359, "罐壁温度", 23, ivory)
            for j in range(15):
                twinkle(im,179+13*j,457,5 if 2*j<temp else 2,aqua if temp<18 else mag)
            write(im, 270, 419, f"{temp}°C", 66, aqua if temp < 18 else mag, "arialbd.ttf")
            write(im, 270, 479, "露点 18°C（示例）", 21, lemon)
        elif idx == 5:
            for j in range(3):
                cosmic_atom(
                    im,
                    203 + j * 68 + 20 * sin(t * 3 + j),
                    365 + 79 * ((t * 0.73 + j * 0.32) % 1),
                    13,
                    t + j,
                )
            write(im, 270, 704, "水滴越聚越大", 28, ivory, "msyhbd.ttc", plum, 3)
        if idx > 3:
            q = smooth((u - 0.51) * 2.81) if idx == 4 else 1
            f = u if idx == 5 else 0
            for x, r in [(186, 29), (371, 24), (404, 15)]:
                water(im, x, 549 - q * r / 2, r * q)
            if f < 0.63:
                d = (24 + 35 * smooth(f * 1.63)) * q
                for j in [-1, 1]:
                    water(im, 270 + (50 - 26 * smooth(f * 1.66)) * j, 551 - d / 2, d)
            else:
                # A local portal opens in the merged drop and settles back to the rim.
                stretch=18*exp(-10*(f-.63))*cos(46*(f-.63))
                gem=canvas(100,100)
                water(gem,50,50,83)
                for j in range(2):
                    ang=(t*148+j*180)%360
                    arc(gem,50,45,52,46,ang,ang+107,lemon if j else mag,2.5)
                twinkle(gem,50,45,11+4*sin(t*8),ivory)
                gem=gem.resize((round(200+2*stretch),round(200-2*stretch)),I.Resampling.BICUBIC)
                paste(im,gem,270,550-(100-stretch)*.415)
    for j in range(16):
        x = 270 + (-1) ** j * (157 + 48 * sin(8 * j) + 46 * cos(t * 0.59 + 5 * j))
        sy=226+((88*j-t*51)%485)
        if idx in (3,4,5) and (x-270)**2+(sy-462)**2 < 196**2:
            continue
        if sy < 662 or idx in (0,2,7):
            twinkle(im,x,sy,3+10*(.5+.5*sin(t*6+j))**4,ivory)
    s = [
        "冰汽水也会冒汗？",
        "哪一罐会湿？",
        "放大一滴水",
        "空气里藏着水",
        "关键是露点",
        "水蒸气凝结了",
        "眼镜起雾也一样",
        "水珠来自空气",
    ][idx]
    if EN:
        s = _lang(s)
        name = "georgiab.ttf"
        advance = [face(name, 100).getlength(ch) / 2 + 2 for ch in s]
        scale = min(1.06, 452 / sum(advance))
        offset = -sum(advance) * 0.5
        for j, (ch, w) in enumerate(zip(s, advance)):
            xx = 270 + (offset + w / 2) * scale
            offset += w
            if ch.isspace():
                continue
            yy = 104 + 0.00074 * (xx - 270) ** 2 + 3 * cos(3 * t + 0.42 * j)
            move(im, xx, yy + 6, word(ch, 50, mag, name, plum, 5), scale, -0.08 * (xx - 270))
            move(
                im,
                xx,
                yy,
                word(ch, 50, lemon if j % 2 else ivory, name, plum, 3),
                scale,
                -0.08 * (xx - 270),
            )
        s = ""
    for j, ch in enumerate(s):
        xx = 270 + (j - (len(s) - 1) / 2) * 55
        yy = 104 + 0.00074 * (xx - 270) ** 2 + 4 * cos(3 * t + j)
        move(im, xx, yy + 6, word(ch, 52, mag, "msyhbd.ttc", plum, 5), 1, -0.08 * (xx - 270))
        move(
            im,
            xx,
            yy,
            word(ch, 52, lemon if j % 2 else ivory, "msyhbd.ttc", plum, 3),
            1,
            -0.08 * (xx - 270),
        )
    im.paste((45, 0, 53), (0, 0, 1080, 1920), graintype())
    return im
