"""29: backlit granular drawing. 30: bioluminescent miniature forest."""

import os
from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageFilter as B, ImageChops as Ch, ImageColor
from random import Random
from math import pi, tau, sin, cos, exp, sqrt
from functools import lru_cache
import numpy as np

if __package__:
    from .font_paths import font_path
    from .meniscus import joining
    from .can_optics import prop_water
    from .condensate import fog_layer
    from .vapor import pickup
else:
    from font_paths import font_path
    from meniscus import joining
    from can_optics import prop_water
    from condensate import fog_layer
    from vapor import pickup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"


def lang(zh, en):
    return en if EN else zh


def e(q):
    q = min(1, max(0, q))
    return q * q * (3 - 2 * q)


def xy(x, y):
    return round(2 * x), round(2 * y)


def box(x, y, r, h):
    return (*xy(x - r, y - h), *xy(x + r, y + h))


def pts(a):
    return [xy(x, y) for x, y in a]


def el(d, x, y, r, c, h=None, s=0):
    if h == None:
        h = r
    if s:
        d.ellipse(box(x, y, r, h), outline=c, width=max(1, round(s * 2)))
    else:
        d.ellipse(box(x, y, r, h), fill=c)


def ln(d, a, c, s=1):
    d.line(pts(a), c, max(1, round(s * 2)), joint="curve")


def poly(d, a, c):
    d.polygon(pts(a), c)


def rr(d, x, y, r, h, b, c):
    d.rounded_rectangle(box(x, y, r, h), b * 2, c)


def arc(d, x, y, r, h, l, a, c, s=1):
    d.arc(box(x, y, r, h), l, a, c, width=round(2 * s))


@lru_cache(90)
def font(name, z):
    return F.truetype(font_path(name), round(z * 2))


def txt(d, x, y, a, z, c, name="simkai.ttf", b=0, edge=0):
    if EN:
        if name == "simkai.ttf":
            name = "georgiab.ttf"
        elif name == "msyhbd.ttc":
            name = "arialbd.ttf"
        if y in (126, 143, 138):
            z = min(z, z * 886 / font(name, z).getlength(a))
    d.text(
        xy(x, y), a, font=font(name, z), anchor="mm", fill=c, stroke_width=round(b * 2), stroke_fill=edge
    )


def art(w=540, h=960):
    return I.new("RGBA", xy(w, h))


def place(im, a, x, y, z=1, rot=0):
    if z != 1:
        a = a.resize((max(2, round(a.width * z)), max(2, round(a.height * z))), I.Resampling.BICUBIC)
    if rot:
        a = a.rotate(rot, resample=I.Resampling.BICUBIC, expand=True)
    p = (round(2 * x - a.width / 2), round(2 * y - a.height / 2))
    if a.mode == "LA":
        im.paste(a.getchannel(0), p, a.getchannel(1))
    else:
        im.paste(a, p, a)


def star(d, x, y, r, c):
    poly(
        d,
        [
            (
                x + sin(tau * j / 8) * r * (0.24 if j % 2 else 0.76),
                y + cos(tau * j / 8) * r * (0.24 if j % 2 else 1),
            )
            for j in range(8)
        ],
        c,
    )


# SAND: white areas are the lit surface revealed through scattered grains.
def arch(d, x, y, w, h, tone):
    rr(d, x, y - h * 0.32, w, 0.32 * h, 1, tone)
    poly(
        d,
        [
            (x - w, y - h * 0.61),
            (x - w * 0.94, y - h * 0.76),
            (x - w * 0.72, y - h * 0.84),
            (x, y - h),
            (x + w * 0.72, y - h * 0.84),
            (x + w * 0.94, y - h * 0.76),
            (x + w, y - h * 0.61),
        ],
        tone,
    )


def palm(d, x, y, h, k, co):
    rng = Random(39)
    xx = x + k * h * 0.14
    yy = y - h
    for j in range(49):
        u = j / 48
        el(d, x + k * h * (1 - cos(u * pi * 0.5)) * 0.14, y - u * h, h * (0.027 - u * 0.015), co, h / 42)
    for j in range(15):
        direction = (-1) ** j
        width = rng.uniform(0.22, 0.51) * h
        rise = rng.uniform(0.04, 0.32) * h
        end = rng.uniform(-0.29, 0.22) * h
        tip = (xx, yy)
        for i in range(1, 36):
            u = i / 35
            px = xx + direction * u * width
            py = yy - 4 * rise * u * (1 - u) + end * u
            ln(d, [tip, (px, py)], co, 1.35)
            if i % 2:
                q = sin(pi * u) * rng.uniform(0.02, 0.068) * h
                poly(d, [tip, (px + q * direction * 0.7, py + q), (px + 3 * direction, py)], co)
            tip = px, py


def palace(d, x, y, z, c):
    arch(d, x, y, 46 * z, 98 * z, c)
    for j in [-1, 1]:
        arch(d, x + j * 43 * z, y, 24 * z, 66 * z, c)
        tx = x + j * 58 * z
        arch(d, tx, y, 6 * z, 132 * z, c)
        for ht in [80, 98, 112]:
            ln(d, [(tx - 8 * z, y - ht * z), (tx + 8 * z, y - ht * z)], c, 4 * z)
        ln(d, [(tx, y - 128 * z), (tx, y - 142 * z)], c, 1)
    for j in range(-3, 4):
        arch(d, x + 14 * j * z, y, 3.5 * z, 26 * z, 165)
    ln(d, [(x, y - 85 * z), (x, y - 110 * z)], c, 2 * z)
    el(d, x, y - 110 * z, 3 * z, c)


@lru_cache(1)
def dunes():
    y, x = np.ogrid[-960:960, -540:540]
    r = np.sqrt((x / 721) ** 2 + ((y + 10) / 1070) ** 2)
    a = I.fromarray(np.uint8(np.clip(297 - 236 * r**1.8, 8, 244)))
    d = D.Draw(a)
    rng = Random(813)
    el(d, 314, 407, 194, 255)
    for t in range(6):
        arc(d, 314, 407, 202 + t * 9, 202 + t * 9, 171, 349, 216 + t * 2, 1)
    for j in range(345):
        x, y = rng.randrange(540), rng.randrange(580)
        if ((x - 305) ** 2 + (y - 448) ** 2) ** 0.5 > 211:
            el(d, x, y, rng.uniform(0.28, 1.17), 216)
    for j in range(3):
        poly(
            d,
            [(0, 670)]
            + [
                (x, 470 + 49 * j + 30 * sin(x * 0.015 + j) + 12 * sin(x * 0.033 + j * 1.6))
                for x in range(0, 542)
            ]
            + [(542, 670)],
            170 - j * 29,
        )
    palace(d, 452, 553, 0.85, 72)
    palace(d, 115, 543, 0.48, 101)
    palm(d, 17, 605, 272, 1, 39)
    palm(d, 61, 587, 153, 1, 64)
    palm(d, 546, 622, 202, -1, 36)
    for j in range(6):
        slope = [
            (x, 593 + j * 44 + 29 * sin(x * 0.008 + j * 1.95) + 8 * cos(x * 0.016 + j * 1.68))
            for x in range(-4, 545, 2)
        ]
        poly(d, [(-4, 964)] + slope + [(545, 964)], [88, 167, 123, 86, 36, 21][j])
        ln(d, slope, [171, 242, 203, 170, 119, 65][j], 2)
        for k in range(23):
            ln(
                d,
                [(x, yy + (k + 1) ** 1.24 * 0.92 + 3 * sin(0.006 * x + k * 0.03)) for x, yy in slope],
                int([172, 242, 206, 178, 120, 73][j] * exp(-0.04 * k)),
                0.56,
            )
    for j in range(5):
        x = 90 + j * 15
        y = 251 + 16 * cos(j * 1.7)
        ln(d, [(x - 7, y - 5), (x, y), (x + 8, y - 7)], 37, 2)
    return a


@lru_cache(1)
def sand_can():
    a = I.new("LA", xy(274, 444))
    d = D.Draw(a)
    rr(d, 137, 223, 117, 201, 47, 20)
    rr(d, 137, 225, 109, 193, 44, 225)
    for j in range(-106, 107):
        v = round(83 + 75 * cos((j + 36) / 45) + 23 * sin(j / 19))
        ln(d, [(137 + j, 59), (137 + j, 395)], v, 1)
    for i in range(4):
        poly(
            d,
            [(30, 260 + i * 25)]
            + [(j, 210 + i * 20 + 25 * sin(j * 0.024 + i * 2.3)) for j in range(30, 246)]
            + [(245, 391), (30, 391)],
            (178, 132, 98, 45)[i],
        )
    el(d, 147, 180, 63, 242)
    palace(d, 138, 256, 0.97, 32)
    palm(d, 53, 265, 88, 1, 25)
    for i in [0, 1]:
        y = 65 + 302 * i
        arc(d, 137, y, 109, 15, 0, 180, 248, 3)
        arc(d, 137, y + 7, 109, 15, 0, 180, 26, 2)
    for j in range(19):
        x = 38 + j * 11
        y = 99 + 7 * sin(j * pi / 18)
        poly(d, [(x - 4, y), (x, y - 7), (x + 4, y), (x, y + 7)], 30)
    txt(d, 137, 310, "OASIS", 44, 255, "georgiab.ttf", 1, 12)
    txt(d, 137, 346, "S P A R K L I N G", 13, 244, "arialbd.ttf")
    for y, r, c in [(35, 108, 15), (31, 105, 237), (27, 101, 41), (25, 97, 167), (25, 91, 73)]:
        el(d, 137, y, r, c, 16)
    el(d, 142, 25, 32, 249, 7)
    el(d, 152, 24, 15, 29, 4)
    arc(d, 137, 409, 92, 16, 0, 180, 215, 3)
    a.putalpha(a.getchannel(0).point(lambda x: 255 if x else 0))
    return a


def jewel(d, x, y, r):
    if r < 0.75:
        return
    el(d, x, y + 1, r + 1, 13)
    el(d, x, y, r, 255)
    el(d, x, y - r * 0.14, r * 0.82, 62, r * 0.72)
    el(d, x - r * 0.21, y - r * 0.35, r * 0.26, 255)
    if r > 8:
        arc(d, x, y, r * 0.66, r * 0.64, 15, 159, 225, 2)


def sc(im, x, y, z, wet, t, rot):
    a = sand_can().copy()
    d = D.Draw(a)
    # A migrating flock and a double halo of grain around the sun.
    for j in range(39):
        a0=pi+.12+j*(pi-.24)/38
        el(d,147+68*cos(a0),180+68*sin(a0),1.65 if j%2 else 1.1,251)
    for j in range(5):
        xx=119+12*j+14*sin(.6*t)
        yy=141+7*sin(j*2+t*.7)
        flap=2.5+2*sin(6*t+j)
        ln(d,[(xx-5,yy-flap),(xx,yy),(xx+5,yy-flap)],32,1.5)
    # Thin tracks scraped through the dunes. Leave a ridge of sand behind each gust.
    for j in range(3):
        ridge=[(53+m*3,262+7*j+5*sin(m*.14+j*.7)) for m in range(55)]
        ln(d,ridge,185-20*j,1.6)
        for k in range(28):
            f=(k*.179+.33*t+j*.43)%1
            xx,yy=ridge[int(f*54)]
            el(d,xx+sin(t*2+k)*2,yy-sin(pi*f)*(4+k%8),.6+k%3*.36,238)
        arc(d,137,362+j*5,97,10,10,170,231,1.3)
    star(d,105+39*sin(2*t),42,6+4*cos(t*3),255)
    r = Random(772)
    for i in range(95):
        xx, yy = r.uniform(38, 235), r.uniform(63, 375)
        size = r.uniform(2, 11) * e((wet - r.random() * 0.7) * 3.1)
        if (
            (79 < xx < 199 and 109 < yy < 262)
            or (49 < xx < 220 and yy > 283)
            or (191 < xx < 229 and 150 < yy < 281)
        ):
            continue
        jewel(d, xx, yy, size)
    for xx, yy, v in [(64, 191, 14), (187, 129, 13), (83, 257, 9)]:
        jewel(d, xx, yy, v * wet)
    p = (t * 0.333 + 0.08) % 1
    yy = 148 + 207 * e((p - 0.26) / 0.67)
    if wet > 0.56:
        ln(d, [(212, max(149, yy - 47)), (212, yy)], 187, 4)
    jewel(d, 212, yy, wet * (11 + p * 6) * sin(p * pi) ** 0.35)
    prop_water(a, 29, t)
    a.putalpha(a.getchannel(0).point(lambda x: 255 if x else 0))
    place(im, a, x, y, z, rot)


def sweep(d, t, scale=1):
    for k in range(4):
        pts0 = [
            (x, 694 + 43 * sin(x * 0.011 - t * 1.4) + 16 * k + 8 * cos(x * 0.032 + t * 2))
            for x in range(-5, 545, 4)
        ]
        ln(d, pts0, 204 - k * 18, 1)
    rng = Random(949)
    for k in range(930):
        a = rng.random() * tau
        xx = (rng.random() * 540 + t * (50 + 40 * cos(a))) % 540
        y0 = rng.choice([720, 210, 701, 720])
        y = (
            y0
            + (43 if y0 != 210 else 19) * sin(xx * 0.011 - t * 1.4)
            + 24 * sin(xx * 0.028 - t * 0.78 + a) * rng.random() ** 2
        )
        el(d, xx, y, rng.uniform(0.36, 1.32), rng.choice([225, 55, 240, 12, 196]))


@lru_cache(1)
def table():
    a = dunes().copy()
    d = D.Draw(a)
    arch(d, 270, 689, 220, 516, 32)
    arch(d, 270, 682, 213, 501, 211)
    arch(d, 270, 678, 207, 485, 46)
    arch(d, 270, 671, 198, 466, 188)
    arch(d, 270, 658, 190, 439, 35)
    for k in [1, -1]:
        for j in range(9):
            el(d, 270 + k * (147 + j * 5), 284 + 14 * j, 2, 221)
    poly(d, [(79, 563), (461, 563), (461, 656), (79, 656)], 128)
    for j, c in enumerate([217, 22, 233, 22]):
        ln(d, [(79, 552 + j * 4), (461, 552 + j * 4)], c, 4)
    txt(d, 270, 309, lang("空 气", "Air"), 26, 247, "simkai.ttf", 1, 18)
    txt(d, 270, 613, lang("汽 水", "Soda"), 26, 253, "simkai.ttf", 2, 25)
    txt(d, 124, 527, lang("罐壁", "Wall"), 23, 252, "simkai.ttf", 0.7, 250)
    return a


@lru_cache(1)
def sands():
    rng = np.random.default_rng(6218)
    particles = rng.normal(127, 16, (1920, 1080))
    grains = np.uint8(np.clip(particles, 0, 255))
    grain = I.fromarray(grains)
    rough = I.fromarray(np.uint8(np.clip(rng.normal(128, 19, (730, 411)), 0, 255))).resize(
        (1080, 1920), I.Resampling.BILINEAR
    )
    colors = np.array(
        [
            [19, 6, 5],
            [51, 19, 6],
            [102, 47, 14],
            [178, 94, 28],
            [225, 153, 60],
            [255, 200, 103],
            [255, 229, 153],
            [255, 249, 206],
        ]
    )
    pal = np.interp
    lut = np.stack(
        [pal(np.arange(256), [0, 35, 72, 118, 157, 193, 229, 255], colors[:, i]) for i in range(3)], 1
    ).astype("uint8")
    return grain, rough, lut


def owl(a, t, u):
    d = D.Draw(a)
    x = 270
    y = 455 + 6 * sin(t * 3)
    poly(
        d,
        [(83, 268), (195, 322), (354, 320), (452, 267), (434, 492), (333, 661), (201, 656), (89, 491)],
        32,
    )
    el(d, x, y + 118, 128, 47, 127)
    for i in range(8):
        for j in range(10):
            xx = x + (j - 4.5) * 21 + (i % 2) * 10
            yy = y + 56 + i * 21
            if (xx - x) ** 2 + ((yy - y - 68) / 1.4) ** 2 < 106**2:
                arc(d, xx, yy, 15, 16, 0, 180, 166 - i * 10, 2)
    rng = Random(23)
    for k in (-1, 1):
        xx = x + 87 * k
        el(d, xx, y - 13, 102, 42)
        for j in range(68):
            th = tau * j / 68
            ln(
                d,
                [(xx + cos(th) * 99, y - 13 + sin(th) * 99), (xx + cos(th) * 84, y - 13 + sin(th) * 84)],
                rng.randrange(122, 204),
                1.3,
            )
        el(d, xx, y - 13, 82, 236)
        el(d, xx, y - 13, 62, 155)
        el(d, xx + 8 * sin(t * 3), y - 13, 39, 17)
        el(d, xx - 9, y - 28, 11, 255)
        el(d, xx, y - 13, 82, 21, s=11)
        place(a, fog_layer(29, k, 76, 4 * u).convert("LA"), xx, y - 13)
        ln(d, [(xx - 44, y + 1), (xx - 15, y - 54)], 244, 6)
    poly(d, [(250, y + 7), (270, y - 6), (290, y + 7), (270, y + 41)], 241)
    ln(d, [(255, y - 15), (285, y - 15)], 16, 7)
    txt(
        d,
        x,
        651,
        lang("冷镜片 · 暖湿空气", "Cold lenses in warm, humid air"),
        25,
        245,
        "simkai.ttf",
        2,
        23,
    )


def molecule(d, x, y, r, t):
    for k in [-1, 1]:
        p = t + k * 0.912
        a = x + 1.44 * r * sin(p)
        b = y + 1.44 * r * cos(p)
        ln(d, [(a, b), (x, y)], 251, max(1, r * 0.15))
        el(d, a, b, r * 0.56, 231)
        if r>20:
            arc(d,a,b,r*.47,r*.47,13,143,83,2)
            el(d,a-4,b-6,r*.23,255)
    el(d, x, y, r, 253)
    el(d, x, y, r * 0.79, 111)
    el(d, x - 0.3 * r, y - 0.4 * r, r * 0.24, 248)


def amber(idx, u, t):
    a = (table() if 3 <= idx <= 5 else dunes()).copy()
    d = D.Draw(a)
    # a stream of grains is swept across the light table at every cut
    if idx in (0, 7):
        q = e(u if idx == 0 else 1 - u)
        el(d, 270, 690, 169, 47, 18)
        sc(a, 264 + 11 * sin(t * 1.35), 466, 1.03 + 0.038 * q, 1, t, -6 + 4 * q)
        for i in range(9):
            x = 270 + (-1) ** i * (147 + 41 * sin(t * 1.3 + i * 9))
            star(d, x, 269 + i * 48, 4 + 10 * max(0, sin(t * 4 + i)) ** 4, 251)
    elif idx == 1:
        for j, x in enumerate([145, 394]):
            el(d, x, 636, 114, 40, 11)
            sc(
                a,
                x,
                459 + 27 * (1 - e(6 * u - j * 0.32)),
                0.86,
                e((u - 0.22) * 1.83) if j else 0,
                t,
                2 - j * 4,
            )
            txt(
                d,
                x,
                669,
                lang(["常 温", "冰 镇"], ["Room temp.", "Cold"])[j],
                lang(28, 23),
                246,
                "simkai.ttf",
                2,
                28,
            )
    elif idx == 2:
        z = 0.97 + e(u) * 2.3
        layer = a.copy()
        sc(layer, 303 - z * 70, 498, z, 1, t, -2)
        mask = I.new("L", a.size)
        el(D.Draw(mask), 270, 457, 240, 255)
        a.paste(layer, (0, 0), mask)
        for i in range(4):
            el(d, 270, 457, 240 - i * 5, 31 if i % 2 else 245, s=4)
        f = 34 + 110 * e((u - 0.33) * 1.5)
        el(d, 293, 438, f, 249, s=2)
        jewel(d, 293, 438, f * 0.46)
    elif idx == 6:
        owl(a, t, u)
    else:
        rng = Random(423)
        for i in range(35):
            xx = 90 + 350 * rng.random()
            if abs(xx - 270) > 57:
                el(d, xx, 576 + (81 * rng.random() - t * 21) % 74, rng.uniform(1, 6), 226, s=1)
        for j in range(14):
            x = 98 + 335 * rng.random() + 9 * cos(j + t)
            y = 350 + (t * 21 + 167 * rng.random()) % 143
            if idx == 5 and abs(x - 270) < 126:
                continue
            if idx == 3 and 140 < x < 398 or idx == 4 and x > 204:
                continue
            molecule(d, x, y, 7 + 2 * sin(j + t), t + j)
        if idx == 3:
            for j in range(135):
                phi=t*.32+j*tau/135
                radius=100+4*sin(phi*6)
                el(d,270+radius*cos(phi),408+.74*radius*sin(phi),1.6 if j%5==0 else .95,209)
            z, dx, dy, turn = pickup(t)
            for sign in (-1, 1):
                for j in range(25):
                    phi = .42*sin(2*t) - .018*j
                    x, y = 270+sign*111*cos(phi), 403+sign*95*sin(phi)
                    el(d,x,y,4.5-.15*j,253-j*6)
                    el(d,x+3*sin(9*j),y-6*cos(7*j),1.5-j*.04,218)
            molecule(d, 270+dx*97, 404+dy*97, 43*z, cos(t*1.37)*.51-turn*pi/180)
            txt(d, 270, 514, lang("水分子", "Water molecule"), 25, 241)
        if idx == 4:
            temp = 26 - round(20 * e((u - 0.2) * 1.52))
            rr(d, 325, 420, 107, 93, 17, 212)
            rr(d, 325, 420, 103, 89, 14, 51)
            txt(d, 325, 358, lang("罐壁温度", "Can surface"), 21, 233)
            for j in range(15):
                xx=255+10*j
                poly(d,[(xx,450),(xx+4,454),(xx,458),(xx-4,454)],246 if 2*j<temp else 104)
            ln(d,[(345,448),(345,460)],236,1)
            txt(d, 325, 418, str(temp) + "°C", 52, 246, "georgia.ttf")
            txt(d, 325, 479, lang("露点 18°C（示例）", "Dew point 18°C"), lang(19, 18), 244)
            if EN:
                txt(d, 325, 496, "Example", 12, 244)
        if idx in (4, 5):
            f = e((u - 0.46) * 2.28) if idx == 4 else 1
            g = u if idx == 5 else 0
            for x, r in [(174, 17), (342, 14), (403, 21), (446, 7)]:
                jewel(d, x, 550 - f * r, r * f)
            with joining(a, 29, g, 0.62, 266, 550, 29, 45, True):
                if g < 0.62:
                    r = f * (10 + 19 * e(g * 1.7))
                    for k in [-1, 1]:
                        jewel(d, 266 + k * (45 - 22 * e(g * 1.8)), 550 - r, r)
                else:
                    r=41+4*exp(-11*(g-.62))*sin(42*(g-.62))
                    jewel(d,266,550-r,r)
            if idx == 5:
                txt(
                    d,
                    270,
                    372,
                    lang("细滴汇合", "Drops gather") if g < 0.62 else lang("聚成大滴", "One big drop"),
                    28,
                    249,
                    "simkai.ttf",
                    2,
                    16,
                )
                for j in range(920):
                    k = (-1) ** j
                    f = (j * 0.618 + t * (0.54 + 0.34 * sin(j))) % 1
                    if j % 4 == 0:
                        continue
                    merge=e((g-.51)*6)
                    x=266+k*(72-(46+16*merge)*f)+sin(t*2.8+j*4)*17*(1-.8*f)
                    y=404+(118-28*e(g*1.8)-20*merge)*f+6*sin(j*8)
                    el(d, x, y, 1.02, rng.choice([93, 155, 205, 215, 241]))
    sweep(d, t)
    title = lang(
        [
            "冰汽水也会冒汗？",
            "哪一罐会湿？",
            "放大这滴水",
            "空气里藏着水",
            "关键是露点",
            "凝结成水珠",
            "眼镜起雾也一样",
            "水珠来自空气",
        ],
        [
            "Why do cans sweat?",
            "Which gets wet?",
            "Into the drop",
            "Water in the air",
            "The dew point",
            "Drops take shape",
            "Foggy glasses",
            "Water from the air",
        ],
    )[idx]
    txt(d, 270, 126, title, 51, 31, "simkai.ttf", 2.2, 220)
    txt(d, 270, 126, title, 51, 30, "simkai.ttf", 0.65, 31)
    for k in [-1, 1]:
        ln(d, [(270 + k * 14, 175), (270 + k * 153, 175)], 44, 1.3)
    star(d, 270, 175, 10, 43)
    if u < 0.13 and idx:
        x0 = 760 * e(u / 0.13) - 100
        for j in range(2550):
            y = j * 0.81 % 960
            w = sin(j * 46) * cos(j * 0.51)
            el(d, x0 + 22 * cos(y * 0.019) + 72 * w, y, 0.4 + 3.1 * (1 - abs(w)), 37 + j % 181)
    grain, rough, lut = sands()
    a = Ch.add(a, grain, 1, -127)
    a = Ch.add(a, rough, 1, -128)
    a.putpalette(lut.tobytes())
    return a.convert("RGB")


if __package__:
    from .cooling import cooling
else:
    from cooling import cooling


@cooling
def draw(n, idx, u, t):
    return (amber if n == 29 else forest)(idx, u, t)


# NOCTILUCA. Independent parallax, luminous mushrooms and animated wing joints
ink = "#0c1634"
fog = "#bdfbea"
glow = "#75ffe2"
gold = "#ffeb81"
violet = "#8d67dc"


def rgb(c):
    return np.array(ImageColor.getrgb(c), dtype="f")


def blend(a, b, t):
    return tuple(np.clip(rgb(a) * (1 - t) + rgb(b) * t, 0, 255).astype("uint8"))


@lru_cache(160)
def halo(r, color, opacity):
    y, x = np.ogrid[-r:r, -r:r]
    m = (x * x + y * y).astype("f") / (r * r)
    a = (np.maximum(0, np.exp(-m * 4.2) - 0.015) * opacity).astype("uint8")
    f = I.new("RGBA", (r * 2, r * 2), color)
    f.putalpha(I.fromarray(a))
    return f


def light(im, x, y, r, color, op=146):
    if r >= .5:
        place(im, halo(round(r * 2), color, op), x, y)


def leaf(d, x, y, angle, size, c1, c2):
    a = cos(angle)
    b = sin(angle)
    r = size

    def p(t, h):
        return x + r * (t * a - h * b), y + r * (t * b + h * a)

    l = [p(i / 14, 0.175 * sin(i * pi / 14) - 0.08 * sin(i * pi / 14)) for i in range(15)]
    h = [p(i / 14, -0.245 * sin(i * pi / 14)) for i in range(15)]
    poly(d, l + h[::-1], c1)
    poly(d, h + [p(0, 0)], c2)
    ln(d, [p(0, 0), p(1, 0)], c2, 1)


def fern(d, x, y, length, angle, c):
    p = x, y
    for j in range(17):
        f = j / 17
        a = angle + 0.71 * f
        q = p[0] + cos(a) * length / 17, p[1] + sin(a) * length / 17
        ln(d, [p, q], c, 2)
        for k in [-1, 1]:
            leaf(
                d,
                *p,
                a + k * (0.97 - 0.54 * f),
                length * (0.125 + 0.148 * sin(pi * f)) * (1 - 0.47 * f),
                c,
                c,
            )
        p = q


@lru_cache(8)
def mushroom(flavor):
    # local origin cap 100,77 and base 100,197
    a = art(202, 212)
    d = D.Draw(a)
    bright, shade, tip = [
        ("#73f6fd", "#1e3789", "#caffff"),
        ("#ff77d6", "#7034aa", "#ffdca8"),
        ("#ffa04c", "#b02862", "#fff19f"),
    ][flavor]
    for j in range(55):
        x = 100 + 11 * sin(pi * j / 54)
        y = 83 + j * 2.05
        w = 10 + 12 * (j / 55) ** 3
        el(d, x, y, w, blend("#467fad", "#101035", j / 55), 6)
        el(d, x - 5, y, w * 0.4, blend(tip, "#302754", j / 55), 4)
    el(d, 100, 90, 94, tip, 35)
    for j in range(37):
        p = pi * j / 36
        ln(d, [(100, 82), (100 + 90 * cos(p), 89 + 34 * sin(p))], bright, 2)
    for j in range(91):
        v = j / 90
        w = 90 * sqrt(max(0, 1 - (1 - v) ** 2))
        el(d, 100, 9 + v * 77, w, blend(bright, shade, 0.09 + 0.67 * v), v * 15 + 1)
    arc(d, 100, 80, 93, 25, 0, 180, tip, 5)
    rng = Random(35)
    for j in range(56):
        x, y = rng.randrange(19, 181), rng.randrange(18, 95)
        if ((x - 100) / 92) ** 2 + ((y - 90) / 83) ** 2 > 0.86:
            continue
        z = rng.uniform(0.8, 5)
        el(d, x, y, z, bright, z * 0.81)
        el(d, x, y - 1, z * 0.75, tip, z * 0.49)
    arc(d, 92, 81, 68, 65, 216, 278, tip, 2)
    light(a, 78, 38, 54, bright, 100)
    return a


def mush(im, x, y, z, i=0, rot=0):
    light(im, x, y - 35 * z, 126 * z, [glow, "#ff5dc4", "#ffd773"][i], 88)
    movea = mushroom(i)
    place(im, movea, x, y, z, rot)


@lru_cache(1)
def forest_bg():
    rng = Random(68)
    im = I.fromarray(
        np.linspace(rgb("#061126"), rgb("#244d66"), 1920).astype("uint8").reshape(1920, 1, 3)
    ).resize((1080, 1920))
    d = D.Draw(im)
    light(im, 300, 406, 418, "#19d7ce", 207)
    light(im, 273, 268, 212, "#9dfff1", 216)
    el(d, 276, 270, 112, "#baffe1")
    for i in range(3):
        for j in range(13):
            x = (i * 62 + j * 55) % 651 - 54
            w = rng.randint(6, 21) + i * 5
            if 167 < x < 366 and i == 2:
                continue
            co = ["#418996", "#19647a", "#113859"][i]
            off = rng.randint(-46, 46)
            poly(
                d,
                [
                    (x - w * 0.29, -10),
                    (x + w * 0.23, -10),
                    (x + off + w, 553),
                    (x + off + 2 * w, 670),
                    (x + off - w * 2, 669),
                ],
                co,
            )
            for k in range(7):
                y = rng.randrange(103, 395)
                s = rng.choice([-1, 1])
                q = x + off * y / 553
                poly(d, [(q, y), (q + w * s, y - 37), (q + s * 72, y - 102), (q, y + 18)], co)
        light(im, 302, 413, 239, "#4cd8ce", 66)
    for j in range(161):
        x = rng.uniform(0, 541)
        y = rng.uniform(256, 700)
        light(im, x, y, rng.randint(3, 15), rng.choice([gold, glow, "#ad72ed"]), rng.randint(36, 165))
    im = im.filter(B.GaussianBlur(5))
    d = D.Draw(im)
    for k in [-1, 1]:
        x = 270 + 267 * k
        path = [(x - 17 * k + 32 * sin(j * 0.061), 7 * j) for j in range(100)]
        ln(d, path, "#0b1b37", 62)
        for i in range(9):
            ln(
                d,
                [(xx + k * i * 3 - 15, yy) for xx, yy in path],
                ["#043948", "#062543", "#0a414f"][i % 3],
                1.8,
            )
        for j in range(7):
            root = x - k * (j * 23 + 5)
            h = 135 + 94 * sin(j * 92 + k)
            q = [(root + 6 * cos(i * 0.25), i * h / 25) for i in range(26)]
            ln(d, q, "#15384a", 2)
            for i in range(4, 24, 3):
                a, b = q[i]
                leaf(d, a, b, 1.5 + 0.85 * (-1) ** i, 22, "#106673", "#178976")
            xx, yy = q[-1]
            light(im, xx, yy, 26, gold, 104)
            el(d, xx, yy, 3, gold, 6)
        for j in range(6):
            fern(
                d,
                270 + k * 249,
                654 + j * 20,
                172 - j * 8,
                (-2.8 if k > 0 else -1.28) + j * 0.12,
                "#072942",
            )
    for j in range(13):
        x = rng.uniform(0, 540)
        mush(im, x, 586 + 12 * sin(j), rng.uniform(0.18, 0.38), j % 3, round(rng.uniform(-18, 18)))
    # moss rim of the clearing
    el(d, 251, 846, 528, "#06152d", 229)
    el(d, 255, 697, 374, "#163753", 82)
    el(d, 261, 682, 334, "#0e5360", 70)
    for j in range(1700):
        x = rng.randrange(540)
        y = rng.randint(621, 773)
        if ((x - 278) / 315) ** 2 + ((y - 685) / 70) ** 2 < 1:
            el(
                d,
                x,
                y,
                rng.uniform(0.55, 3),
                rng.choice(["#0e334e", "#3a9f76", "#18776b", "#4cc997"]),
                rng.uniform(0.6, 2.6),
            )
    for x, y, z, k, rot in [
        (30, 521, 0.86, 1, 14),
        (497, 532, 0.72, 0, -12),
        (68, 687, 0.70, 0, 14),
        (492, 677, 0.77, 1, -17),
        (423, 715, 0.36, 2, 13),
        (12, 746, 0.51, 2, 4),
    ]:
        mush(im, x, y, z, k, rot)
    for k in [-1, 1]:
        for j in range(50):
            x = 270 + k * rng.uniform(122, 306)
            y = rng.uniform(744, 1006)
            leaf(d, x, y, rng.uniform(-3, -0.28), rng.uniform(44, 122), "#0b3248", "#0b4857")
        for j in range(7):
            fern(d, 270 + 277 * k, 950, 155 + j * 14, -1.2 if k < 0 else -2.7, "#081932")
    light(im, 270, 476, 251, "#8affdf", 139)
    return im


@lru_cache(1)
def cylinder():
    a = art(236, 400)
    d = D.Draw(a)
    el(d, 118, 373, 91, "#68baa5", 16)
    for j in range(210):
        f = j / 210
        h = round(14 * abs(f * 2 - 1) ** 10)
        col = blend(
            "#112449",
            "#24eed3",
            0.2
            + 0.5 * exp(-(((f - 0.18) / 0.21) ** 2))
            - 0.17 * exp(-(((f - 0.8) / 0.11) ** 2))
            + 0.23 * exp(-(((f - 0.99) / 0.05) ** 2)),
        )
        ln(d, [(13 + j, 37 + h), (13 + j, 371 - h)], col, 1.25)
    el(d, 118, 368, 92, "#176379", 15)
    for w, y in [(206, 63), (205, 345)]:
        arc(d, 118, y, w / 2, 16, 0, 180, glow, 3)
    rng = Random(91)
    for j in range(35):
        x = rng.uniform(26, 207)
        y = rng.uniform(103, 327)
        leaf(d, x, y, rng.uniform(-2.9, -0.2), rng.uniform(15, 43), "#167483", "#184362")
    for j in range(3):
        el(d, 118, 197, 86 - 7 * j, [ink, gold, ink][j], 110 - j * 7)
    for j in range(22):
        q = tau * j / 22
        el(d, 118 + 75 * cos(q), 197 + 97 * sin(q), 1.8, gold)
    for k in (-1, 1):
        leaf(d, 118, 207, -1.6 + 0.68 * k, 70, "#39c897", "#c2ffb8")
    el(d, 118, 142, 9, glow)
    txt(d, 118, 237, "LUMA", 34, gold, "georgiab.ttf")
    txt(d, 118, 271, lang("萤  光  汽  水", "GLOW SODA"), 13, fog, "msyhbd.ttc")
    txt(d, 118, 326, "N I G H T   B L O O M", 10, fog, "arialbd.ttf")
    for w, y, z, col in [
        (94, 38, 24, "#68b69e"),
        (95, 32, 22, "#f3ffca"),
        (89, 33, 18, "#548d88"),
        (84, 32, 16, "#abd6a8"),
    ]:
        el(d, 118, y, w, col, z)
    el(d, 100, 35, 35, "#285065", 10)
    el(d, 123, 30, 26, "#fff5c2", 7)
    el(d, 132, 29, 11, "#25606a", 4)
    ln(d, [(18, 73), (18, 338)], glow, 1)
    return a


def bead(d, x, y, r):
    if r < 1:
        return
    el(d, x + 0.4, y + 1.5, r + 1, "#14264b")
    el(d, x, y, r, "#9fffee")
    el(d, x, y - r * 0.13, r * 0.86, "#194b8a", r * 0.79)
    el(d, x, y + r * 0.2, r * 0.71, "#1da8da", r * 0.53)
    el(d, x, y + r * 0.42, r * 0.42, "#5cfde1", r * 0.24)
    el(d, x - r * 0.27, y - r * 0.36, r * 0.24, "#fbfff3")
    el(d, x + r * 0.21, y - r * 0.46, r * 0.09, "#ffffff")


def luma(im, x, y, z, t, wet, rot=0):
    a = cylinder().copy()
    d = D.Draw(a)
    # Bioluminescent veins carry a pulse up from the center to each leaf tip.
    for k in (-1,1):
        phi=-1.6+.68*k
        for j in range(1,8):
            xx=118+8*j*cos(phi)
            yy=207+8*j*sin(phi)
            reach=8*sin(j*pi/9)
            ln(d,[(xx,yy),(xx+reach*sin(phi)+3*cos(phi),yy-reach*cos(phi)+3*sin(phi))],"#198c7b",1.45)
        q=(.68*t+.23*k)%1
        light(a,118+68*q*cos(phi),207+68*q*sin(phi),17,gold,138)
    # A luminous seed opens above the two leaves.
    for j in range(11):
        phi=tau*j/11+.5*t
        r=17+2*sin(t*3+j*.3)
        el(d,118+r*cos(phi),142+r*sin(phi),2.3,gold)
        ln(d,[(118+10*cos(phi),142+10*sin(phi)),(118+r*cos(phi),142+r*sin(phi))],glow,1.1)
    for sign in (-1,1):
        for j in range(8):
            xx=118+sign*(94+5*cos(.9*j))
            yy=113+25*j
            leaf(d,xx,yy,-pi/2+sign*.48,14,"#23c1ac","#dbffab")
            star(d,xx,yy,3+2.1*sin(j+4*t),gold)
    for j in range(3):
        phi=tau*j/3+t*.65
        star(d,118+77*cos(phi),197+99*sin(phi),5+3*cos(j+3*t),glow)
    rng = Random(208)
    for j in range(122):
        xx, yy = rng.uniform(20, 212), rng.uniform(55, 362)
        r = rng.uniform(1.6, 7.7) * e((wet - rng.random() * 0.68) * 3.2)
        if ((xx - 118) / 79) ** 2 + ((yy - 207) / 94) ** 2 < 1 or (xx > 189 and 89 < yy < 300):
            continue
        bead(d, xx, yy, r)
    p = ((t + 0.27) / 3.5) % 1
    y0=110+195*e((p-.26)*1.51)
    for j in range(5):
        wake=e((y0-110)/44)*wet*(1-e((p-.87)*8))
        bead(d,199+sin(j*2),y0-6*j,(5-.85*j)*wake)
    bead(d,199,y0,wet*(9+5*p)*sin(pi*p)**.25)
    for j, (xx, yy) in enumerate([(42, 143), (59, 286), (159, 99), (175, 293), (86, 85)]):
        bead(d, xx, yy, 11 * wet)
        star(d, xx - 3, yy - 4, wet * max(0, cos(t * 5 + j * 1.23)) ** 9 * 15, "#ffffff")
    el(D.Draw(im), x, y + z * 183, z * 120, ink, z * 17)
    prop_water(a, 30, t)
    place(im, a, x, y, z, rot)


@lru_cache(1)
def pixie():
    a = art(246, 218)
    d = D.Draw(a)
    for k in [-1, 1]:
        el(d, 123 + k * 42, 193, 18, "#5aceb4", 12)
    for j in range(66):
        el(d, 123, 149 - j * 0.24, 64 - j * 0.9, blend("#116b73", "#c9ffb9", sqrt(j / 65)), 53 - j * 0.7)
    for j in range(74):
        el(
            d,
            123 - 12 * j / 74,
            101 - j * 0.31,
            94 - j * 1.25,
            blend("#119a9e", "#fcffb4", sqrt(j / 73)),
            73 - j * 0.97,
        )
    for k in [-1, 1]:
        el(d, 123 + 60 * k, 121, 11, "#ffad91", 5)
        leaf(d, 123, 36, -1.6 + k * 0.87, 54, "#99ef76", "#31bf83")
    arc(d, 123, 110, 13, 12, 12, 168, ink, 3)
    return a


def fairy(im, x, y, z, t, glasses=None):
    a = art(350, 246)
    d = D.Draw(a)
    for k in [-1, 1]:
        for j in [0, 1]:
            dx = 175 + 107 * k
            dy = 134 + 28 * j + 14 * sin(t * 16 + j)
            el(d, dx, dy, 55, "#8ce7ee", 21 + 6 * sin(t * 18))
            el(d, dx, dy, 50, "#ddf9e1", 17 + 6 * sin(t * 18))
            for k0 in range(5):
                el(d,dx-27+13*k0,dy+3*sin(k0+t*12),1.8,"#50caac")
            arc(d, dx, dy + 5, 44, 12, 182, 355, "#61d9db", 2)
            # Spars diverge from the wing root and flex with each stroke.
            for ray in range(-2,3):
                ln(d,[(dx-46*k,dy),(dx-7*k,dy+ray*2),
                      (dx+(39-4*abs(ray))*k,dy+ray*(5+1.6*sin(t*18)))],"#78cdb8",.85)
    place(a, pixie(), 175, 126)
    for k in [-1, 1]:
        xx = 175 + k * 39
        yy = 115
        f = 0.16 + 0.84 * e(abs(sin(t * 1.88)) / 0.22)
        el(d, xx, yy, 12, ink, 18 * f)
        if f > 0.7:
            el(d, xx - 4, yy - 7, 4, "#fffde1")
    if glasses != None:
        ln(d, [(159, 110), (191, 110)], ink, 6)
        for k in [-1, 1]:
            xx = 175 + 40 * k
            el(d, xx, 113, 39, ink, s=5)
            el(d, xx, 113, 37, gold, s=1.6)
            layer = fog_layer(30, k, 35, t - 23)
            place(a, layer, xx, 113)
            ln(d, [(xx - 23, 111), (xx - 5, 90)], "#ffffff", 3)
    light(im, x, y, z * 145, "#b1ff8c", 120)
    place(im, a, x, y, z, 4 * sin(t * 3.6))


def fairy_atom(im, x, y, z, t):
    d = D.Draw(im)
    light(im, x, y, z * 2, "#67fedd", 81)
    for k in [-1, 1]:
        a = t + 0.912 * k
        xx = x + sin(a) * z * 1.5
        yy = y + cos(a) * z * 1.5
        ln(d, [(xx, yy), (x, y)], "#80dccc", max(0.55, z * 0.23))
        el(d, xx, yy, z * 0.55, fog)
        el(d, xx - 2, yy - 2, 0.23 * z, "#ffffff")
    el(d, x, y, z, "#1db7a7")
    el(d, x - 0.1 * z, y - 0.17 * z, 0.79 * z, "#65eecb")
    el(d, x - 0.27 * z, y - 0.3 * z, z * 0.36, "#fffeb1")
    star(d, x + 0.38 * z, y + 0.27 * z, 0.4 * z, "#ffffff")


@lru_cache(1)
def night_lab():
    im = forest_bg().filter(B.GaussianBlur(6))
    d = D.Draw(im)
    rr(d, 270, 473, 228, 274, 90, "#0c343e")
    rr(d, 270, 473, 225, 271, 88, "#8cf4b9")
    rr(d, 270, 473, 222, 268, 85, ink)
    light(im, 286, 490, 226, "#096495", 117)
    for i in range(1):
        poly(
            d,
            [(50, 620), (495, 490), (495, 630), (469, 702), (437, 735), (122, 734), (77, 707), (50, 666)],
            "#167c7a",
        )
    for j, col in enumerate([ink, "#17898f", glow, "#125c66"]):
        ln(d, [(50, 601 + 7 * j), (488, 476 + 7 * j)], col, 7)
    txt(d, 275, 264, lang("罐 外 空 气", "Air outside"), 23, fog, "msyhbd.ttc")
    txt(d, 272, 647, lang("汽 水", "Soda"), 24, fog, "msyhbd.ttc", 1, ink)
    return im


def forest(idx, u, t):
    im = (night_lab() if idx in [3, 4, 5] else forest_bg()).copy()
    d = D.Draw(im)
    rng = Random(990)
    for i in range(61):
        x = (rng.random() * 540 + sin(i * 1.55 + t) * 19) % 540
        y = 205 + (rng.random() * 597 - t * rng.uniform(7, 31)) % 560
        r = 1.85 + 1.3 * sin(i * 5 + t * 2)
        if idx in (3,4,5) and 153<x<402 and 224<y<692:
            continue
        if i % 3 == 0:
            light(im, x, y, 18, gold, 119)
        el(d, x, y, r, gold if i % 3 else "#f8ffd8")
    if idx in (0, 7):
        q = e(u if idx == 0 else 1 - u)
        luma(im, 228, 470 - 11 * q, 1.09 + 0.058 * q, t, 1, 4.5 - 5 * q)
        fairy(im, 402 + 23 * cos(t * 2), 391 + 31 * sin(t * 2.6), 0.73, t)
        for i in range(4):
            x = 134 + i * 78
            y = 690 + 11 * sin(i * 4)
            bead(d, x, y, 12 + 4 * sin(i))
        mush(im, 71, 681, 0.48, 2, 19)
    if idx == 1:
        for j, x in enumerate([147, 395]):
            luma(im, x, 499 + 28 * (1 - e(u * 6 - 0.45 * j)), 0.96, t, e((u - 0.17) * 1.65) if j else 0)
            txt(
                d,
                x,
                715,
                lang(["常 温", "冰 镇"], ["Room temp.", "Cold"])[j],
                26,
                gold if not j else glow,
                "msyhbd.ttc",
                3,
                ink,
            )
        fairy(im, 260 + 99 * sin(t * 2), 244 + 15 * cos(t * 4), 0.53, t)
    if idx == 2:
        z = 1 + e(u) * 1.96
        luma(im, 297 - 77 * z, 493, z, t, 1)
        q = 52 + 153 * e(u)
        el(d, 292, 459, q + 7, ink, s=6)
        el(d, 292, 459, q, glow, s=4)
        light(im, 292, 459, q * 1.24, "#75ffe1", 156)
        bead(d, 292, 459, q * 0.64)
        fairy(im, 125 + 24 * sin(t * 2), 604, 0.63, t)
    if idx == 6:
        fairy(im, 270, 456 + 10 * sin(t * 3), 1.61, t, e((u - 0.16) * 1.73))
        txt(
            d,
            270,
            720,
            lang("冷镜片遇到暖湿空气", "Cold lenses meet warm, humid air"),
            24,
            gold,
            "msyhbd.ttc",
            3,
            ink,
        )
    if idx in [3, 4, 5]:
        for j in range(31):
            x = 107 + rng.random() * 316
            y = 555 + (t * -18 + 91 * rng.random()) % 126
            if y > 652 - 0.29 * x and abs(x - 270) > 55:
                el(d, x, y, 2 + rng.random() * 4, "#6fdec5", s=1)
        for j in range(14):
            x = 90 + rng.random() * 346
            y = 301 + ((j * 74 + t * 17) % 153)
            if idx==5 and (abs(x-270)<84 or abs(x-270)<143 and abs(y-341)<42):
                continue
            if idx == 3 and 148 < x < 402 or idx == 4 and x > 159:
                continue
            fairy_atom(im, x, y, 9, t + j)
        txt(d, 137, 626, lang("罐壁", "Wall"), 19, "#faf895", "msyhbd.ttc", 1, ink)
        ln(d, [(117, 616), (104, 594)], gold, 1.5)
        if idx == 3:
            for j in range(33):
                phi=.44*t+j*tau/33
                el(d,271+112*cos(phi),382+91*sin(phi),2.1+1.35*sin(t*3-.52*j),glow)
            z, dx, dy, turn = pickup(t)
            for sign in (-1,1):
                angle = .54*sin(2*t)
                x,y = 271+sign*123*cos(angle),382+sign*109*sin(angle)
                light(im,x,y,28,"#ffcc41",114)
                star(d,x,y,10+5*cos(6*t),gold)
                el(d,x,y,3,"#ffffff")
            fairy_atom(im,271+dx*108,382+dy*108,51*z,.69*sin(t*1.86)-turn*pi/180)
            txt(d, 258, 503, lang("水分子", "Water molecule"), 25, gold, "msyhbd.ttc", 2, ink)
        if idx == 4:
            temp = 26 - round(20 * e((u - 0.21) * 1.6))
            rr(d, 313, 379, 133, 90, 28, "#193959")
            txt(d, 313, 318, lang("罐壁温度", "Can surface"), 19, fog, "msyhbd.ttc")
            for j in range(15):
                xx=236+j*11
                el(d,xx,411,2.8,(gold if temp>=18 else glow) if j*2<temp else "#346182")
            star(d,335,411,5,"#ffedaf")
            txt(d, 313, 377, str(temp) + "°C", 54, gold if temp >= 18 else glow, "arialbd.ttf")
            txt(
                d,
                313,
                435,
                lang("露点 18°C（示例）", "Dew point 18°C (example)"),
                lang(20, 18),
                ivory2,
                "msyhbd.ttc",
            )
        if idx in (4, 5):
            g = u if idx == 5 else 0
            f = e((u - 0.43) * 2.95) if idx == 4 else 1

            def wet(x, r):
                # The outer edge, not the center of the luminous stripe, supports the bead.
                y=598-(x-50)*.285-r*1.04
                light(im, x, y, r * 1.7, glow, 83)
                bead(d, x, y, r)

            for x, r in [(108, 12), (167, 17), (398, 15), (448, 12)]:
                if f > 0:
                    wet(x, r * f)
            if f > 0:
                with joining(im, 30, g, 0.62, 286, 531, 31, 48, True):
                    if g < 0.62:
                        for k in [-1, 1]:
                            wet(286 + (48 - 24 * e(g * 1.78)) * k, (10 + 21 * e(g * 2)) * f)
                    else:
                        center=286-77*e((g-.66)*2.93)
                        wet(center,45+3*exp(-11*(g-.62))*sin((g-.62)*47))
                        if g>.7:
                            for j in range(4):
                                xx=284-12*j
                                if xx>center+24:
                                    wet(xx,3+j*.65)
            if idx == 5:
                txt(
                    d,
                    270,
                    341,
                    lang("凝结成小水滴", "Tiny drops form")
                    if g < 0.62
                    else lang("汇成一大滴", "One big drop"),
                    31,
                    gold,
                    "msyhbd.ttc",
                    2,
                    ink,
                )
                for i in range(4):
                    q = (i * 0.25 + t * 0.8) % 1
                    center=286-77*e((g-.66)*2.93)
                    xx=center+(43-26*q)*sin(i*11+t*3)
                    yy=387+q*(109-28*e(g*2)-24*e((g-.54)*10)+.28*(286-center))
                    fairy_atom(im,xx,yy,13-10*q*q,t*2+i)
    title = lang(
        [
            "冰汽水也会冒汗？",
            "谁先挂上水珠？",
            "跟着水滴去看看",
            "空气里藏着水",
            "关键是露点",
            "水蒸气凝结了",
            "眼镜起雾也一样",
            "水珠来自空气",
        ],
        [
            "Why do cans sweat?",
            "Which gets wet?",
            "Follow the drop",
            "Water in the air",
            "The dew point",
            "Condensation",
            "Foggy glasses",
            "Water from the air",
        ],
    )[idx]
    txt(d, 270, 76, "N I G H T    •    B L O O M", 13, gold, "georgiab.ttf", 1, ink)
    txt(d, 270, 143, title, 47, "#096f7c", "msyhbd.ttc", 5, ink)
    txt(d, 270, 138, title, 47, "#ecffcd", "msyhbd.ttc", 1, ink)
    for k in (-1, 1):
        star(d, 270 + k * 133, 74, 9 + 3 * sin(t * 4 + k), gold)
    return im


ivory2 = "#fff6cc"
