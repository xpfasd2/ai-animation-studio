"""Original hand-built landscapes for the 31–39 night flight studies.

Coordinates are in a 540 by 960 stage. The far shoreline sits at y=618.
The cached backgrounds are twice the logical resolution. All small motion
is evaluated at absolute time, for deterministic seeking and camera moves.
"""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

import skia as sk

BODIES = {
    31: (145, 157, 31),
    32: (394, 149, 46),
    33: (166, 174, 66),
    34: (393, 137, 41),
    35: (157, 160, 52),
    36: (383, 193, 70),
    37: (171, 163, 73),
    38: (361, 171, 53),
    39: (149, 141, 47),
}
# Zenith, middle, horizon, water, aureole, disk, terminator.
PALETTE = {
    31: "030615 0e1631 524562 0b1122 dae5ff fffae5 979eae",
    32: "11092f 44185e f94388 120e31 ff4da4 ffbeba f31975",
    33: "160f25 5c1d30 ee7140 261422 ff752e fff5b1 fb832d",
    34: "75c8e4 fff7d1 9cd9ef bcd2e0 fffcd9 fffae2 80cce0",
    35: "0e111a 443538 b2733f 201b21 ffc679 fff6d8 d39562",
    36: "016776 df3821 ff7c2d 092f43 ff9e38 fff0c6 ffbf54",
    37: "020424 161359 5538ae 091949 6f79ff 74efe8 321d81",
    38: "ffedc3 e1ae61 889f78 426655 fff3ad fffbd9 e2895f",
    39: "07051e 281569 b45991 140e34 d89cff fff7cf b673bd",
}


def moon(n):
    return BODIES[n]


def rgb(s, a=1):
    return int(s, 16) | (max(0, min(255, round(255 * a))) << 24)


def brush(s, w=0, a=1):
    p = sk.Paint(AntiAlias=True)
    if isinstance(s, str):
        p.setColor(rgb(s, a))
    else:
        p.setShader(s)
        p.setAlphaf(a)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


rect = sk.Rect.MakeXYWH


def box(c, x, y, w, h, s, a=1):
    c.drawRect(rect(x, y, w, h), brush(s, a=a))


def line(c, x, y, p, q, s, w=1, a=1):
    c.drawLine(x, y, p, q, brush(s, w, a))


def oval(c, x, y, rx, ry, s, w=0, a=1):
    c.drawOval(rect(x - rx, y - ry, 2 * rx, 2 * ry), brush(s, w, a))


def dot(c, x, y, r, s, a=1):
    c.drawCircle(x, y, r, brush(s, a=a))


def poly(c, xy, s, a=1):
    p = sk.Path()
    p.moveTo(*xy[0])
    for point in xy[1:]:
        p.lineTo(*point)
    c.drawPath(p.close(), brush(s, a=a))


def linear(x, y, p, q, *colors):
    return sk.GradientShader.MakeLinear(
        [(x, y), (p, q)], [rgb(s) if isinstance(s, str) else s for s in colors]
    )


def glow(c, x, y, r, s, a=0.5):
    shader = sk.GradientShader.MakeRadial(
        (x, y), r, [rgb(s, a), rgb(s, a * 0.3), rgb(s, a * 0.08), rgb(s, 0)], [0, 0.29, 0.66, 1]
    )
    dot(c, x, y, r, shader)


def mist(c, x, y, w, h, s, a):
    c.save()
    c.translate(x, y)
    c.scale(w, h)
    glow(c, 0, 0, 1, s, a)
    c.restore()


def spark(c, x, y, r, color, a):
    glow(c, x, y, r * 3, color, a * 0.72)
    dot(c, x, y, max(0.55, r * 0.17), "ffffff", a)
    line(c, x - r, y, x + r, y, color, 0.65, a * 0.8)
    line(c, x, y - 1.6 * r, x, y + 1.6 * r, color, 0.55, a * 0.8)


def sky(c, n, rng):
    top, mid, horizon, sea, halo, lit, shade = PALETTE[n].split()
    box(c, 0, 0, 540, 960, linear(0, 0, 0, 618, top, mid, horizon))
    for _ in range({35: 58, 39: 1250, 31: 230}.get(n, 400)):
        x, y = rng.uniform(0, 540), rng.uniform(0, 457)
        dot(c, x, y, 0.25 + 0.8 * rng.random() ** 4, lit, rng.uniform(0.14, 0.9) * (1 - y / 500))
    if n in (37, 39):
        # A dusty spiral band pitched away from the central subject.
        for i in range(110):
            p = i / 110
            x, y = (
                (500 - p * 610, 14 + 385 * p + 50 * sin(5 * p))
                if n == 39
                else (90 + 410 * p, 388 - 340 * p)
            )
            glow(
                c,
                x + rng.uniform(-42, 42),
                y + rng.uniform(-36, 36),
                rng.uniform(22, 113),
                rng.choice(["cb7aff", "569cff", "fe9eae", "3f41fd"]),
                rng.uniform(0.025, 0.135),
            )
        for _ in range(2100):
            p = rng.uniform(-0.1, 1.1)
            x, y = (
                (500 - p * 610, 14 + 385 * p + 50 * sin(5 * p))
                if n == 39
                else (90 + 410 * p, 388 - 340 * p)
            )
            dot(
                c,
                x,
                y + rng.gauss(0, 32) + rng.choice([-12, 8]),
                0.15 + rng.random() ** 3 * 0.86,
                rng.choice(["fcf3ff", "ffaed5", "a4ccff"]),
                rng.uniform(0.11, 0.86),
            )
    if n == 32:
        for j in range(32):
            y = 90 + j * 14
            line(c, 0, y, 540, y, "86a4ff", 0.4, 0.08)
        mist(c, 80, 402, 300, 178, "2974ff", 0.68)
    if n in (31, 33, 35):
        for j in range(9):
            x, y = rng.uniform(-100, 640), rng.uniform(70, 469)
            for k in range(11):
                mist(
                    c,
                    x + k * 11,
                    y + rng.uniform(-10, 10),
                    rng.uniform(20, 148),
                    rng.uniform(12, 31),
                    halo,
                    0.015 if n == 31 else 0.033,
                )
    x, y, r = moon(n)
    glow(c, x, y, r * (6 if n == 31 else 4.3), halo, 0.46)
    glow(c, x, y, r * 1.72, halo, 0.71)
    if n == 37:
        c.save()
        c.translate(x, y)
        c.rotate(-19)
        for j in range(12):
            oval(
                c,
                0,
                0,
                r * (1.40 + j * 0.061),
                r * (0.22 + j * 0.013),
                ["a7caff", "9a79ff", "fdc8fe"][j % 3],
                rng.uniform(0.7, 4),
                0.64,
            )
        c.restore()
    if n == 39:
        for i in range(3):
            oval(c, x, y, r + 6 + i * 9, r + 6 + i * 9, "fdeda6", 0.65, 0.45 - 0.1 * i)
        for i in range(7):
            th = i * 2.39
            dot(c, x + (r + 15) * cos(th), y + (r + 15) * sin(th), 1.4, "ffebc1")
    c.save()
    c.clipPath(sk.Path.Circle(x, y, r), True)
    dot(
        c,
        x,
        y,
        r,
        sk.GradientShader.MakeRadial(
            (x - 0.32 * r, y - 0.35 * r), 1.58 * r, [rgb(lit), rgb(lit), rgb(shade)], [0, 0.38, 1]
        ),
    )
    if n in (31, 33, 35, 39):
        for k in range(94):
            p, q = x + r * rng.uniform(-1, 1), y + r * rng.uniform(-1, 1)
            a = rng.uniform(0.015, 0.125)
            z = r * rng.uniform(0.015, 0.22)
            mist(c, p, q, z * 2, z * 1.7, top, a * 0.9)
            oval(c, p, q, z * 0.9, z, top, a=a * 0.77)
            oval(c, p - z * 0.17, q - z * 0.13, z * 0.82, z * 0.90, lit, a=a * 0.79)
        for k in range(720):
            p, q = x + r * rng.uniform(-1, 1), y + r * rng.uniform(-1, 1)
            dot(c, p, q, rng.uniform(0.1, 0.74), top, rng.uniform(0.023, 0.1))
    if n == 32:
        for j in range(6):
            box(c, x - r, y - r * 0.12 + j * r * 0.18, r * 2, 1 + 0.83 * j, mid)
    if n == 37:
        c.save()
        c.translate(x, y)
        c.rotate(-19)
        for i in range(66):
            yy = rng.uniform(-r, r)
            oval(c, 0, yy, r * 1.7, rng.uniform(1, 7), rng.choice(["ffffff", "6d27c8", "111c7a"]), a=0.07)
        c.restore()
    c.restore()
    oval(c, x, y, r, r, lit, 0.8, 0.78)
    if n == 37:
        c.save()
        c.translate(x, y)
        c.rotate(-19)
        c.clipRect(rect(-180, 0, 360, 80))
        for j in range(11):
            oval(
                c,
                0,
                0,
                r * (1.40 + j * 0.061),
                r * (0.22 + j * 0.013),
                ["73deff", "7466f3", "ffd9fe"][j % 3],
                rng.uniform(0.6, 4.2),
                0.79,
            )
        c.restore()
        for i in range(2):
            bx, by, rr = [(360, 227, 13), (389, 215, 4)][i]
            dot(c, bx, by, rr, linear(bx, by - rr, bx + 3, by + rr, "ecceff", "6430cb", "200d58"))
    for _ in range(6 if n in (33, 35) else 2):
        xx, yy = rng.uniform(-120, 520), y + r * rng.uniform(0.27, 2.2)
        w, h = rng.uniform(70, 236), rng.uniform(2, 11)
        poly(
            c,
            [
                (xx, yy),
                (xx + w * 0.28, yy - h * 0.5),
                (xx + w * 0.35, yy - h * 0.8),
                (xx + w * 0.48, yy - h),
                (xx + w * 0.7, yy - h * 0.3),
                (xx + w, yy - 3),
                (xx + w * 0.8, yy + 2),
                (xx + w * 0.25, yy + 3),
            ],
            mid,
            0.30 if n != 31 else 0.1,
        )
        line(c, xx + w * 0.19, yy + 2, xx + w * 0.68, yy + 2, halo, 0.83, 0.27)


def city(c, n, rng):
    neon = n == 32
    for layer in range(3):
        color = (["373366", "1e1752", "0e0b2b"] if neon else ["32354c", "20233a", "0c101d"])[layer]
        x = -22
        while x < 540:
            w = rng.uniform(9 + layer * 4, 25 + layer * 14)
            y = rng.uniform(350, 495) + layer * 42
            if neon:
                y -= 70
            if rng.random() < 0.19:
                y -= rng.uniform(30, 105)
            box(c, x, y, w, 622 - y, color)
            box(c, x, y, w * 0.24, 615 - y, "02072a", 0.36)
            roof = rng.randint(2, 12)
            box(c, x + 4, y - roof, w - 7, roof, color)
            if rng.random() < 0.4:
                line(c, x + w * 0.55, y - roof, x + w * 0.55, y - roof - 22, color, 1)
                glow(c, x + w * 0.55, y - roof - 22, 8, "ff2244", 0.8)
                dot(c, x + w * 0.55, y - roof - 22, 1, "ffd1a6")
            sep = 5 if neon else 3
            windows = ["6dcbff", "ff76cd", "af70ed"] if neon else ["bbbfea", "ffd697", "ffdfa5"]
            for j in range(int((610 - y) / sep)):
                yy = y + 4 + j * sep
                if rng.random() < 0.1:
                    continue
                tone = rng.choice(windows)
                if neon and rng.random() < 0.15:
                    line(c, x + 3, yy, x + w - 3, yy, tone, 0.88, 0.54)
                else:
                    for k in range(max(1, int((w - 5) / sep))):
                        if rng.random() < 0.34:
                            box(
                                c,
                                x + 3 + k * sep,
                                yy,
                                2 if neon else 1,
                                1 if neon else 1.5,
                                tone,
                                rng.uniform(0.17, 0.81 if neon else 0.55),
                            )
            if neon:
                bright = rng.choice(["4febff", "f22c91", "fe7d49", "c899ff"])
                line(c, x, y, x, y + 104, bright, 1.3)
                line(c, x + w * 0.22, y + 6, x + w * 0.9, y + 6, bright, 1.7)
                if w > 24 and rng.random() < 0.61:
                    xx = x + w - 10
                    box(c, xx - 3, y + 33, 15, 65, "130c30")
                    line(c, xx - 2, y + 33, xx - 2, y + 97, bright, 1.2)
                    for j in range(5):
                        yy = y + 38 + j * 12
                        for k in range(3):
                            line(c, xx + 1, yy + 3 * k, xx + rng.uniform(4, 9), yy + 3 * k, bright, 0.84)
                    mist(c, xx + 5, y + 64, 25, 67, bright, 0.4)
            x += w + rng.uniform(-2, 2)
        mist(c, 270, 551 + layer * 24, 550, 170, "e235b7" if neon else "c49697", 0.19 if neon else 0.11)
    if neon:
        for x, y, w in [(74, 189, 32), (488, 241, 39)]:
            poly(
                c,
                [
                    (x - w * 0.5, 605),
                    (x - w * 0.27, y + 51),
                    (x, y),
                    (x + w * 0.27, y + 51),
                    (x + w * 0.5, 605),
                ],
                "141435",
            )
            line(c, x, y, x, y - 39, "9dfaff", 0.76)
            glow(c, x, y - 39, 9, "f61e9d", 0.9)
            for k in range(31):
                oval(
                    c,
                    x,
                    y + 60 + k * 9,
                    w * (0.68 if k < 5 else 0.26),
                    4,
                    "96f0ff" if k % 5 else "f624bc",
                    1.1,
                    0.91,
                )
            line(c, x - 6, y + 30, x - 16, 500, "ff309e", 1.5)
            glow(c, x, y + 72, 38, "5afcff", 0.4)
        for y in (442, 591):
            box(c, 0, y, 540, 7, "050826")
            line(c, 0, y, 540, y, "54cdff", 1.1)
    for x in [23, 149, 390, 504]:
        glow(c, x, 537, 49, "00ceff" if neon else "ffeecc", 0.27)
        spark(c, x, 537, 4, "ffeee2", 0.8)


def hills(c, rng, palette, start, spread):
    for layer, col in enumerate(palette):
        y = start + layer * 68
        x = -20
        pts = [(x, 630)]
        while x < 580:
            p = rng.uniform(0.35, 1.3) * spread
            w = rng.uniform(20, 90)
            pts.extend(
                [
                    (x + w * 0.11, y - p * 0.5),
                    (x + w * 0.27, y - p * 0.66),
                    (x + w * 0.41, y - p * 0.86),
                    (x + w * 0.68, y - p),
                    (x + w * 0.79, y - p * 0.88),
                    (x + w * 0.96, y - p * 0.39),
                ]
            )
            x += w
        poly(c, pts + [(600, 630)], col)


def china(c, rng):
    hills(c, rng, ["a9433d", "76303d", "472237"], 461, 100)
    mist(c, 225, 446, 430, 30, "ffb35e", 0.54)

    def pavilion(x, y, w, h, layers, ink):
        for j in range(layers):
            yy = y - h * j
            dw = w * (1 - 0.094 * j)
            box(c, x - dw * 0.74, yy - h, dw * 1.48, h, ink)
            for i in range(7):
                xx = x + dw * (-0.66 + i * 0.2)
                box(
                    c,
                    xx,
                    yy - h * 0.65,
                    dw * 0.124,
                    h * 0.51,
                    rng.choice(["e65627", "ffae57", "fac177"]),
                    rng.uniform(0.5, 0.96),
                )
                line(c, xx, yy - h * 0.4, xx + 0.12 * dw, yy - h * 0.4, ink, 0.62)
            a = yy - h
            line(c, x - dw * 0.96, a - 2, x + dw * 0.96, a - 2, "e78745", 0.94)
            for dx in (-1, 1):

                def u(k):
                    return x + dx * dw * k

                poly(
                    c,
                    [
                        (x, a - h * 0.8),
                        (u(0.34), a - h * 0.42),
                        (u(0.76), a - h * 0.07),
                        (u(0.96), a - h * 0.05),
                        (u(1.3), a - h * 0.32),
                        (u(1.07), a + h * 0.12),
                        (u(0.8), a + h * 0.27),
                        (x, a + h * 0.17),
                    ],
                    ink,
                )
                line(c, u(0.38), a - h * 0.43, u(0.93), a - h * 0.08, "f99243", 1.2)
                line(c, u(0.93), a - h * 0.08, u(1.29), a - h * 0.31, "ffb553", 1.4)
                if j % 2 == 0:
                    lx = u(0.99)
                    line(c, lx, a, lx, a + 16, ink, 0.7)
                    oval(c, lx, a + 12, 2.7, 4.4, "ff281c")
                    glow(c, lx, a + 12, 14, "ff8c1c", 0.79)
                    dot(c, lx, a + 12, 1.55, "ffdd71")
            if j == layers - 1:
                line(c, x, a - h * 0.6, x, a - h * 1.5, ink, 2)
                dot(c, x, a - h * 1.5, 1.9, "ffcc69")

    pavilion(403, 584, 55, 39, 6, "381527")
    pavilion(104, 565, 40, 31, 5, "3b1928")
    for x in range(-12, 625, 51):
        pavilion(x, 618, 37, 30, rng.choice([1, 1, 1, 2]), "291221")
    for x in [189, 252, 325]:
        line(c, x, 616, x, 534, "180f20", 9)
        line(c, x, 534, x, 511, "180f20", 2.4)
        dot(c, x, 511, 2.8, "170f21")
    for j in range(76):
        x = 172 + j * 2
        y = 556 + 25 * ((x - 248) / 75) ** 2
        line(c, x, y, x, 621, "2c141e", 2.5)
        dot(c, x, y - 1, 1, "f9b05e")
    for i in range(34):
        x, y = rng.uniform(0, 540), rng.uniform(267, 546)
        lx = rng.uniform(0.8, 2.2)
        box(c, x - lx, y - 1, 2 * lx, 2.8 * lx, "f14018")
        glow(c, x, y, 13, "ff7922", 0.57)
        dot(c, x, y + lx, lx * 0.73, "ffd04e")


def pine(c, x, y, h, col, r):
    line(c, x, y, x, y - h, col, 1.3)
    for j in range(7):
        u = 0.15 + 0.107 * j
        w = h * u * r.uniform(0.13, 0.27)
        poly(
            c,
            [
                (x, y - h * (1 - u + 0.19)),
                (x - w, y - h * (1 - u - 0.16)),
                (x, y - h * (1 - u - 0.08)),
                (x + w, y - h * (1 - u - 0.17)),
            ],
            col,
        )


def sugared_cloud(c, x, y, r, rng):
    """Scalloped cloud with peach bounce light and a white sunlit rim."""
    wash = linear(x, y - r, x, y + r * 0.1, "fffee9", "ffeac6", "ffcabf", "efaecc")
    for i in range(15):
        f = i / 14
        w = r * (0.16 + 0.39 * sin(pi * f) + rng.uniform(0.0, 0.19))
        xx = x + r * (4 * f - 2)
        yy = y - r * (0.16 + 0.39 * sin(pi * f) + 0.11 * sin(f * 11))
        oval(c, xx, yy, w, w * 0.87, "fff9db")
        oval(c, xx - 0.024 * r, yy + 0.05 * r, w, w * 0.89, wash)
    mist(c, x, y - r * 0.09, r * 2.76, r * 0.42, "fff6da", 0.68)


def glacier(c, rng):
    """Warm airbrushed snow holiday, with a saturated band of winter sunlight."""
    x, y, r = moon(34)
    box(c, 0, 0, 540, 624, linear(0, 0, 0, 505, "75c8e4", "addfef", "ffedca", "ffbbaa", "ff97af"))
    mist(c, 200, 151, 490, 168, "fdf3cc", 0.73)
    for i in range(220):
        xx, yy = rng.uniform(0, 540), rng.uniform(0, 423)
        dot(c, xx, yy, rng.uniform(0.5, 2.4), "ffffff", rng.uniform(0.11, 0.5))
    # A large asymmetric rainbow sweeps up into the corner.
    for i, tone in enumerate(("ffa2ad", "ffba8b", "fff1a7", "adf4d0", "77dce6", "a8b9ff", "dfb6fc")):
        oval(c, 342, 402, 405 - 13 * i, 390 - 13 * i, tone, 13.8, 0.76)
    mist(c, 85, 129, 271, 162, "fffbe8", 0.38)
    for xx, yy, z in [(82, 120, 18), (209, 95, 11), (519, 176, 29), (314, 264, 22), (63, 287, 74)]:
        sugared_cloud(c, xx, yy, z, rng)
    glow(c, x, y, 178, "fff09c", 0.86)
    for j in range(25):
        a = 2 * pi * j / 25
        line(c, x + 48 * cos(a), y + 48 * sin(a), x + 60 * cos(a), y + 60 * sin(a), "fffad9", 2.9, 0.75)
    dot(c, x, y, r + 2, "fffcef")
    dot(c, x, y, r, linear(x, y - r, x, y + r, "ffffee", "fffad6", "ffe890"))
    glow(c, x, y, r * 1.85, "fffde9", 0.38)
    for xx, yy, z in [(487, 240, 47), (314, 334, 55), (113, 374, 45), (193, 275, 23), (6, 202, 19)]:
        sugared_cloud(c, xx, yy, z, rng)

    def peak(xx, yy, w, h, side, rim):
        c.save()
        c.translate(xx, yy)
        c.scale(w, h)
        shape = sk.Path().moveTo(-1.32, 1).cubicTo(-0.74, 0.86, -0.32, 0.34, -0.12, 0.107)
        shape.cubicTo(-0.043, 0.015, 0.003, -0.035, 0.088, 0.049)
        shape.cubicTo(0.44, 0.401, 0.84, 0.88, 1.46, 1).close()
        c.drawPath(shape, brush(linear(0, 0, 0, 1, "fffbe3", rim, side)))
        c.clipPath(shape, True)
        edge = sk.Path().moveTo(0.028, 0).lineTo(0.14, 0.19).lineTo(0.071, 0.152)
        edge.cubicTo(0.165, 0.35, 0.31, 0.45, 0.25, 0.42)
        edge.lineTo(0.19, 0.352).lineTo(0.25, 0.51).lineTo(0.007, 0.202)
        edge.lineTo(-0.102, 0.281).lineTo(-0.15, 0.258).lineTo(-0.4, 0.46).lineTo(-0.313, 0.422)
        edge.lineTo(-0.53, 0.66).lineTo(-0.406, 0.56).lineTo(-0.63, 0.81)
        edge.lineTo(-0.494, 0.745).lineTo(-0.77, 1).lineTo(-1.4, 1).lineTo(-1.4, 0).close()
        c.drawPath(edge, brush(linear(0, 0.05, 0.38, 0.83, "85bedb", side, "957ec5")))
        for m in range(9):
            px, py = rng.uniform(-0.11, 0.22), rng.uniform(0.19, 0.63)
            poly(c, [(px, py), (px + 0.163, py + 0.269), (px + 0.225, py + 0.328)], "fffae6", 0.48)
        c.restore()

    peak(85, 225, 205, 335, "9f93cf", "ffced2")
    peak(247, 302, 198, 292, "8297d3", "ffe2d4")
    peak(468, 234, 226, 311, "7a97cb", "ffd3d6")
    mist(c, 253, 418, 490, 103, "ffe6dc", 0.77)
    peak(-13, 342, 298, 302, "668fc6", "ffc1b7")
    peak(391, 396, 209, 269, "668fc6", "ffc8b7")
    peak(532, 355, 167, 293, "668fc6", "ffeece")
    for j in range(4):
        for i in range(-20, 572, 18):
            yy = 491 + 43 * j + 26 * sin(i * 0.009 + j * 1.68)
            oval(c, i, yy + 24, 31, 33, ["afbeda", "8099cb", "6684b4", "456398"][j])
            h = rng.uniform(21, 62 + j * 15)
            pine(c, i, yy + 4, h, ["a99cca", "8392ca", "647db3", "476497"][j], rng)
            for a in range(3):
                poly(
                    c,
                    [
                        (i, yy - h * (1 - 0.21 * a)),
                        (i - h * (0.08 + 0.022 * a), yy - h * (0.69 - 0.211 * a)),
                        (i + 0.5, yy - h * (0.72 - 0.213 * a)),
                        (i + h * (0.09 + 0.021 * a), yy - h * (0.69 - 0.213 * a)),
                    ],
                    "fff7ea",
                    0.77,
                )
        for xx in range(-10, 571, 16):
            y0 = 491 + 43 * j + 26 * sin(xx * 0.009 + j * 1.68)
            oval(c, xx, y0 + 28, 26, 31, linear(0, y0 - 1, 0, y0 + 29, "fff4e9", "c4caed", "9dadd3"))
    for j in range(58):
        xx = rng.uniform(-18, 561)
        yy = 620 + rng.uniform(-16, 11)
        oval(
            c,
            xx,
            yy,
            rng.uniform(23, 54),
            rng.uniform(10, 24),
            linear(xx, yy - 18, xx, yy + 9, "fffbea", "b7cff5", "a0a9d5"),
        )


def aviation(c, rng):
    """Limited-ink art-deco aviation print. No translucent atmospheric wash."""
    petrol, deep, light, red, orange, gold = "016776", "092f43", "fff0c6", "df3821", "ff7c2d", "ffc246"
    x, y, r = moon(36)
    box(c, 0, 0, 540, 624, petrol)
    # Strong directional geometry keeps the centre quiet for the airborne subject.
    for yy in (-145, -38, 73):
        poly(c, [(-10, yy + 205), (540, yy - 92), (540, yy + 1), (-10, yy + 225)], "075062")
    for j in range(8):
        line(c, -20, 211 + j * 23, 553, -111 + j * 24, "b5dbc9", 0.91, 0.52)
    for j in range(4):
        poly(c, [(0, 197 + j * 16), (302, 7 + j * 8), (0, 200 + j * 17)], light)
    poly(c, [(-5, 379), (601, 43), (601, 94), (-5, 383)], light)
    poly(c, [(-3, 404), (586, 137), (586, 153), (-3, 406)], "ff8740")
    for h in (r + 6, r + 12):
        oval(c, x, y, h, h, light, 1.42)
    dot(c, x, y, r + 2, deep)
    dot(c, x, y, r, light)
    c.save()
    c.clipPath(sk.Path.Circle(x, y, r), True)
    for j in range(13):
        box(c, x - r, y + 4 + 5 * j, r * 2, 1 + j * 0.36, gold if j < 7 else orange)
    c.restore()
    for xx, yy, w in [(15, 251, 186), (47, 282, 102), (377, 297, 198), (369, 319, 139)]:
        poly(
            c,
            [
                (xx - 46, yy),
                (xx + w * 0.24, yy - 5),
                (xx + w * 0.54, yy - 5),
                (xx + w * 0.71, yy - 9),
                (xx + w, yy - 9),
                (xx + w, yy),
            ],
            light,
        )
    # A coastal alpine air route with opposing cliffs and a viaduct.
    poly(c, [(-15, 431), (242, 374), (332, 367), (540, 266), (550, 618), (-15, 618)], gold)
    poly(
        c,
        [
            (0, 435),
            (93, 417),
            (189, 373),
            (241, 382),
            (349, 329),
            (424, 341),
            (540, 303),
            (540, 626),
            (0, 626),
        ],
        orange,
    )
    poly(
        c,
        [
            (0, 232),
            (56, 264),
            (107, 318),
            (140, 367),
            (207, 410),
            (255, 488),
            (347, 435),
            (435, 399),
            (497, 341),
            (540, 332),
            (540, 626),
            (0, 626),
        ],
        red,
    )
    poly(
        c,
        [
            (0, 233),
            (68, 278),
            (35, 278),
            (142, 367),
            (76, 361),
            (157, 397),
            (74, 373),
            (97, 422),
            (0, 397),
        ],
        "fff0bb",
    )
    poly(c, [(540, 332), (497, 341), (424, 410), (467, 392), (406, 462), (463, 430), (504, 386)], gold)
    poly(c, [(0, 252), (60, 330), (30, 323), (102, 401), (74, 404), (177, 498), (0, 540)], "782a32")
    poly(c, [(540, 372), (429, 480), (490, 457), (346, 518), (540, 531)], "7e2732")
    poly(c, [(0, 428), (90, 469), (170, 525), (376, 532), (540, 466), (540, 621), (0, 621)], "ff8d34")
    poly(c, [(0, 366), (97, 465), (154, 486), (199, 543), (0, 611)], deep)
    poly(c, [(540, 417), (485, 476), (409, 516), (325, 570), (540, 611)], deep)
    for j in range(11):
        line(c, 0, 573 + j * 7, 540, 573 + j * 7, deep, 1.7)
    for xx in range(-10, 610, 69):
        box(c, xx, 484, 14, 135, deep)
        # Fill the spandrels down to the arched opening.
        arch = sk.Path().moveTo(xx + 10, 559).lineTo(xx + 10, 485).lineTo(xx + 75, 485)
        arch.lineTo(xx + 75, 559).cubicTo(xx + 75, 481, xx + 10, 481, xx + 10, 559).close()
        c.drawPath(arch, brush(deep))
        box(c, xx, 557, 14, 61, deep)
        line(c, xx + 15, 532, xx + 15, 589, light, 2)
    box(c, 0, 484, 540, 19, deep)
    box(c, 0, 481, 540, 4, light)
    box(c, 0, 474, 540, 7, deep)
    for j in range(10):
        xx = 54 * j
        poly(c, [(xx, 470), (xx, 461), (xx + 47, 461), (xx + 50, 470)], deep)
        for k in range(6):
            box(c, xx + 3 + 7 * k, 464, 5, 3, light)
    for xx in (0, 540):
        f = 1 if xx == 0 else -1
        poly(
            c,
            [
                (xx, 408),
                (xx + 51 * f, 423),
                (xx + 68 * f, 489),
                (xx + 97 * f, 507),
                (xx + 132 * f, 619),
                (xx, 619),
            ],
            deep,
        )
        for j in range(5):
            px = xx + (j * 9 + 5) * f
            line(c, px, 429 + j * 4, px, 486 + j * 12, red, 3)
    # Screen-print rosettes in each margin.
    for i in range(27):
        for j in range(16 - i // 2):
            xx = j * 5 + i % 2 * 2.5
            for px, py in [(xx, 4 + i * 5), (540 - xx, 422 - i * 5)]:
                dot(c, px, py, 1.28 * (1 - i / 31), deep, 0.64)


def london(c, rng):
    for layer, ink in enumerate(["4b3531", "352729", "211f23"]):
        for x in range(-10, 560, 22):
            roof = rng.uniform(400, 521) + layer * 44
            if rng.random() < 0.3:
                cx = x + 11
                a = roof - rng.uniform(71, 156)
                poly(c, [(cx - 8, roof + 6), (cx - 4, a), (cx + 5, a), (cx + 8, roof + 6)], ink)
                for k in range(3):
                    box(c, cx - 6, a + 6 * k, 12, 3, ink)
                for k in range(9):
                    mist(c, cx + 12 * k, a - 6 * k, 16 + k * 6, 9 + 2 * k, ink, 0.42)
            poly(c, [(x, 630), (x, roof), (x + 16, roof - 19), (x + 34, roof), (x + 34, 630)], ink)
            for h in range(int((605 - roof) / 12)):
                for j in range(3):
                    if rng.random() < 0.64:
                        xx = x + 6 + j * 7
                        yy = roof + 4 + h * 12
                        box(c, xx, yy, 3, 6, "ffb357", rng.uniform(0.15, 0.85))
                        line(c, xx, yy + 3, xx + 3, yy + 3, ink, 1)
        mist(c, 244, 512 + 34 * layer, 509, 145, "ec9a59", 0.29)
    # The gilded clock and its ribbed spire.
    x = 417
    box(c, x - 31, 336, 62, 284, "2a1d1b")
    for i in range(8):
        xx = x - 27 + 7 * i
        box(c, xx, 417, 3, 179, "b87436", 0.57)
        box(c, xx, 432, 3, 47, "ffd585", 0.62)
    for yy in [330, 338, 400, 409, 490, 556]:
        box(c, x - 36, yy, 72, 6, "1b1417")
        line(c, x - 35, yy, x + 35, yy, "ffbe64", 1.2, 0.75)
    poly(
        c,
        [
            (x - 37, 334),
            (x - 21, 293),
            (x - 16, 265),
            (x, 208),
            (x + 16, 265),
            (x + 21, 293),
            (x + 37, 334),
        ],
        "241b20",
    )
    for i in [-1, 1]:
        xx = x + i * 26
        poly(c, [(xx - 5, 330), (xx, 279), (xx + 5, 330)], "211a20")
        line(c, x + i * 7, 239, x + i * 16, 293, "b88551", 1.3)
        line(c, x + i * 8, 293, x + i * 13, 322, "f8b453", 1.7)
    line(c, x, 259, x, 178, "302127", 1.4)
    dot(c, x, 191, 2, "ffbe58")
    for yy in [263, 277, 292]:
        line(c, x - 20, yy, x + 20, yy, "956634", 2.8)
    glow(c, x, 373, 69, "ffab41", 0.73)
    dot(c, x, 373, 27, "523021")
    dot(c, x, 373, 24, "ffcb62")
    dot(c, x, 373, 18, "fff3be")
    for j in range(12):
        a = j * pi / 6
        line(c, x + 19 * cos(a), 373 + 19 * sin(a), x + 23 * cos(a), 373 + 23 * sin(a), "211921", 1.7)
    line(c, x, 373, x - 14, 362, "291b17", 2.3)
    line(c, x, 373, x + 4, 360, "291b17", 2.3)
    dot(c, x, 373, 3, "42201a")
    for x in [87, 147, 190, 286]:
        h = rng.uniform(54, 107)
        box(c, x - 6, 578 - h, 12, h, "161721")
        for q in range(8):
            line(c, x - 5, 578 - h + q * 6, x + 5, 578 - h + q * 6, "e19746", 1.2, 0.28)
    for x in range(-20, 560, 46):
        a = 566 + 9 * sin(x * 0.07)
        poly(c, [(x, 621), (x, a), (x + 24, a - 21), (x + 53, a), (x + 53, 621)], "181519")
        for j in range(5):
            box(c, x + 6 + j * 8, a + 6, 4, 7, "ffb951", 0.79)


@lru_cache(maxsize=9)
def background(n):
    # Opaque plate allows Skia to fast-path the common unscaled copy.
    canvas = sk.Surface(1080, 1920)
    c = canvas.getCanvas()
    c.scale(2, 2)
    rng = Random(8877 + n * 176)
    if n not in (34, 36, 38):
        sky(c, n, rng)
    _, mid, _, sea, halo, lit, _ = PALETTE[n].split()
    c.save()
    c.clipRect(rect(0, 0, 540, 619))
    if n in (31, 32):
        city(c, n, rng)
    if n == 33:
        china(c, rng)
    if n == 34:
        glacier(c, rng)
    if n == 35:
        london(c, rng)
    if n == 36:
        aviation(c, rng)
    if n == 37:
        reef(c, rng)
    if n == 38:
        garden(c, rng)
    if n == 39:
        orbit(c, rng)
    c.restore()
    box(
        c,
        0,
        618,
        540,
        342,
        linear(0, 618, 0, 931, sea, {34: "7fa6d3", 36: "092f43", 38: "123e3e"}.get(n, "000411")),
    )
    line(c, 0, 619, 540, 619, lit, 1, 0.22)
    for j in range(150):
        x, y = rng.uniform(0, 540), rng.uniform(620, 671)
        line(c, x, y, x + rng.uniform(2, 24), y, halo, 0.69, rng.uniform(0.03, 0.16))
    for j in range(8):
        x = rng.uniform(0, 540)
        mist(c, x, 618, 13, 29, halo, 0.18)
    return canvas.makeImageSnapshot()


SAMPLING = sk.SamplingOptions(sk.FilterMode.kLinear)


def draw(c, n, t):
    """Paint a complete landscape. Does not modify the caller's transform."""
    c.drawImageRect(background(n), rect(0, 0, 540, 960), SAMPLING)
    motion(c, n, t)


@lru_cache(maxsize=40)
def halo_tile(s):
    tile = sk.Surface(128, 128)
    glow(tile.getCanvas(), 64, 64, 64, s, 1)
    return tile.makeImageSnapshot()


@lru_cache(maxsize=1)
def beam():
    im = sk.Surface(168, 544)
    poly(
        im.getCanvas(),
        [(0, 544), (107, 0), (168, 0)],
        linear(84, 544, 84, 0, rgb("cff1ff", 0.105), rgb("cff1ff", 0)),
    )
    return im.makeImageSnapshot()


def air(c, x, y, w, h, s, a):
    p = sk.Paint()
    p.setAlphaf(max(0, min(1, a)))
    c.drawImageRect(halo_tile(s), rect(x - w, y - h, w * 2, h * 2), SAMPLING, p)


def flare(c, x, y, r, s, a):
    air(c, x, y, r, r, s, a)


def glint(c, x, y, r, color, a):
    flare(c, x, y, r * 3, color, a * 0.72)
    dot(c, x, y, max(0.55, r * 0.17), "ffffff", a)
    line(c, x - r, y, x + r, y, color, 0.65, a * 0.8)
    line(c, x, y - 1.6 * r, x, y + 1.6 * r, color, 0.55, a * 0.8)


def motion(c, n, t):
    for i in range(0 if n in (36, 38) else 14):
        x, y = ((i * 117 + 123) % 513) + 11, (i * i * 23 + 41) % 279 + 8
        a = max(0, sin(t * 1.5 + i * 7.27)) ** 6
        if a > 0.1:
            glint(c, x, y, 1.7 + i % 4 * 0.5, "faffef", a * 0.7)

    _, mid, _, sea, halo, lit, _ = PALETTE[n].split()
    if n == 31:
        for i in range(4):
            x = (83 + i * 186 + t * 9) % 970 - 186
            y = 161 + i * 77
            air(c, x, y, 151, 24, "67709f", 0.105)
        for i in range(6):
            x, y = 28 + i * 96, 421 + 27 * sin(i * 9)
            flare(c, x, y, 7, "ff181e", 0.36 + 0.36 * sin(4 * t + i))
        for x, y in ((17, 488), (523, 563)):
            p = -0.64 + 0.27 * sin(1.19 * t + x) if x > 280 else 0.62 + 0.36 * sin(0.94 * t)
            c.save()
            c.translate(x, y)
            if p < 0:
                c.scale(-1, 1)
            c.drawImageRect(beam(), rect(0, -258, 308 * abs(p), 258), SAMPLING)
            c.restore()
            glint(c, x, y, 4, "f6fff8", 0.75)
    if n == 32:
        for j in range(49):
            y = (j * 113 + t * (398 + 13 * (j % 4))) % 645 - 24
            x = (j * 343.45 - y * 0.24) % 556
            line(c, x, y, x - 4, y + 17, "7edaff", 0.74, 0.34)
        for i in range(7):
            xx = ((i * 292 + (26 * i + 60) * t * (-1 if i % 2 else 1)) % 632) - 36
            yy = [439, 287, 397, 587, 242, 406, 579][i]
            col = "ff91e6" if i % 2 else "60e7fe"
            line(c, xx, yy, xx + (16 if i % 2 else -16), yy, col, 1.4, 0.66)
            air(c, xx, yy, 17, 7, col, 0.74)
            dot(c, xx, yy, 1.3, "fff5f7")
    if n == 33:
        for i in range(13):
            x = 31 + (i * 127) % 490 + 9 * sin(t * 0.49 + i)
            y = 524 - (t * (7 + 2 * (i % 4)) + i * 389) % 475
            a = min(1, (524 - y) / 58, (y - 49) / 48)
            flare(c, x, y, 24, "ff6928", 0.7 * a)
            box(c, x - 3, y - 3, 6, 8, "ed3e12", a)
            box(c, x - 2, y, 4, 4, "ffdb67", a)
            line(c, x - 2, y + 4, x + 2, y + 4, "973127", 1, a)
    if n == 34:
        for i in range(4):
            air(
                c,
                (i * 162 + 64 * sin(t * 0.19 + i)) % 600 - 44,
                99 + i * 43,
                122,
                73,
                "ffe7cc",
                0.13 + 0.09 * sin(t * 0.7 + i),
            )
        for j in range(32):
            y = (j * 181 + t * (29 + 5 * (j % 3))) % 741 - 15
            x = (23 + j * 119 + t * 15 + 8 * cos(j + t)) % 558 - 12
            dot(c, x, y, 0.57 + j % 4 * 0.36, "e3feff", 0.74)
    if n == 35:
        for i in range(8):
            x = -149 + ((i * 311 + 13 * t) % 839)
            air(c, x, 290 + i * 36, 166, 20 + 3 * i, "f4b376", 0.12)
        for i in range(17):
            y = 586 - (t * 43 + i * 123) % 307
            dot(c, (58 * i + sin(t + i) * 11) % 540, y, 1, "ffbc68", 0.55)
    if n == 36:
        for i in range(10):
            x = 659 - ((t * 24 + i * 19) % 809)
            y = 241 + 15 * sin(i * 0.74) + 13 * cos(t * 0.8 - i * 0.29)
            for d in (-1, 1):
                line(c, x, y, x + 7 * d, y - 2 - 4 * sin(t * 4 + i), "092f43", 1.55)
    if n == 37:
        for i in range(29):
            y = 637 - (t * (11 + 2 * (i % 5)) + 183 * i) % 490
            a = min(1, (y - 147) / 80)
            x = (i * 177 + sin(t + i) * 5) % 541
            rr = 1 + i % 5 * 0.69
            oval(c, x, y, rr, rr, "7befff", 0.72, 0.32 * a)
            dot(c, x - 0.49 * rr, y - 0.52 * rr, 0.8, "e3f7ff", 0.6 * a)
        for i in range(3):
            x = (i * 231 + t * 8) % 681 - 70
            y = 326 + 61 * i + 19 * cos(t * 0.64 + i)
            col = ["66fffc", "d692ff", "58dcff"][i]
            flare(c, x, y, 38, col, 0.35)
            oval(c, x, y, 8, 5 + 1.12 * sin(t * 3.8 + i), col, a=0.6)
            for j in range(4):
                line(
                    c,
                    x - 5 + j * 3,
                    y + 2,
                    x - 8 + j * 3 + 2.8 * sin(t * 3 + j),
                    y + 11 + j,
                    col,
                    0.72,
                    0.53,
                )
    if n == 38:
        for i in range(28):
            x = 261 + 258 * sin(i * 8.24) + 11 * sin(t * 1.02 + i)
            y = 327 + 237 * cos(i * 8.67) + 23 * cos(t * 0.71 + i)
            a = 0.65 + 0.35 * cos(t * 2.9 + i)
            y = (y + 14 * t) % 627
            oval(c, x, y, 3.1, 1.33 + 0.71 * sin(t * 2 + i), "d46c65", a=0.69 * a)
            dot(c, x + 1, y - 0.5, 0.82, "fffbb5", a)
    if n == 39:
        for i in range(5):
            u = (t / 6.2 + 2.37 * i) % 1
            a = sin(pi * u) ** 4
            x = 69 + i * 96 + 112 - 212 * u
            y = 21 + i * 43 + 141 * u
            line(
                c,
                x,
                y,
                x + 81,
                y - 54,
                linear(x, y, x + 81, y - 54, rgb("fffbd6", a), rgb("feb4ff", 0)),
                1.1,
            )
            glint(c, x, y, 3.4, "fffed8", a)
    for i in range(12):
        x = (8 + i * 113) % 520 + 8 * sin(t * 1.37 + i * 2)
        y = 621 + i * 4
        line(c, x, y, x + 11 + 9 * cos(t * 1.9 + i), y, lit, 0.92, 0.17 + 0.13 * cos(t * 1.47 + i * 0.71))


def reef(c, rng):
    for j in range(12):
        x = rng.uniform(0, 540)
        poly(c, [(x, 95), (x - 184, 610), (x - 89, 610)], "aceefe", 0.025)
    hills(c, rng, ["47299d", "23216b"], 526, 99)

    def coral(x, y, h, a, b, col):
        p = x + h * sin(a)
        q = y - h * cos(a)
        line(c, x, y, p, q, col, max(0.8, h * 0.13))
        if b:
            coral(p, q, h * 0.78, a * 0.73 + rng.uniform(0.1, 0.71), b - 1, col)
            coral(p, q, h * 0.67, a * 0.76 - rng.uniform(0.15, 0.78), b - 1, col)
        else:
            dot(c, p, q, 1.7, "d1fffc", 0.75)
            glow(c, p, q, 7, col, 0.5)

    for i in range(21):
        x = 15 + i * 26
        y = 565 + 34 * cos(i * 2.77)
        r = 11 + 22 * abs(sin(i * 1.91))
        oval(c, x, y + 42, r * 1.43, 63, "11134f")
        coral(x, y, r * 1.31, 0.53 * cos(i * 1.88), 4, rng.choice(["6857fc", "ca74f0", "356ced"]))
    for x in (49, 481, 183, 292):
        mist(c, x, 465, 183, 125, "556dff", 0.38)
    for i in range(23):
        x = i * 26
        h = rng.uniform(8, 34)
        oval(c, x, 625, h * 2, h * 1.5, "07183a")
        coral(x, 601, h, 0.10 * sin(i * 3), 3, rng.choice(["136c9f", "3ba8db", "29d1c5"]))
    for i in range(185):
        x = rng.uniform(0, 540)
        y = rng.uniform(382, 618)
        dot(c, x, y, rng.uniform(0.4, 2.4), "60dbfe", rng.uniform(0.11, 0.89))


def garden(c, rng):
    """Botanical illustration inside a gilded, vine-covered lancet border."""
    ivory, ink, brass = "ffedc3", "194237", "bf8438"
    box(c, 0, 0, 540, 624, linear(0, 0, 0, 598, "fff7cf", "ffedc3", "fce1af", "afbb8b"))
    x, y, r = moon(38)
    for j in range(66):
        a = j * pi / 33
        u, v = cos(a), sin(a)
        line(c, x + 84 * u, y + 84 * v, x + 487 * u, y + 487 * v, "e1ae61", 0.68, 0.61)
        if j % 2:
            poly(
                c,
                [
                    (x + 74 * u - 1.6 * v, y + 74 * v + 1.6 * u),
                    (x + 115 * u, y + 115 * v),
                    (x + 74 * u + 1.6 * v, y + 74 * v - 1.6 * u),
                ],
                "dfae67",
            )
    for d, w in [(54, 2), (59, 1), (67, 1), (72, 3), (77, 0.7)]:
        oval(c, x, y, d, d, brass, w)
    dot(c, x, y, 52, linear(x, y - r, x, y + r, "f8cb73", "e2895f"))
    for i in range(72):
        a = i * pi / 36
        dot(c, x + 63 * cos(a), y + 63 * sin(a), 1.3, brass)
    for j, col in enumerate(("c4c394", "a7b489", "889f78", "6e8867")):
        for i in range(24):
            xx = i * 29 - 43
            yy = 349 + 62 * j - abs(xx - 270) * 0.24 + 21 * sin(i * 0.44 + 2 * j)
            box(c, xx - 13, yy, 41, 624 - yy, col)
            for k in range(9):
                dot(c, xx + rng.uniform(-16, 15), yy + rng.uniform(-14, 11), rng.uniform(8, 22), col)

    def leaf(x, y, a, size, col):
        c.save()
        c.translate(x, y)
        c.rotate(a)
        c.scale(size / 20, size / 20)
        p = sk.Path().moveTo(0, 0).cubicTo(-11, -8, -4, -13, 0, -21)
        p.cubicTo(3, -14, 10, -12, 0, 0).close()
        c.drawPath(p, brush(col))
        c.drawPath(p, brush(ink, 0.61))
        line(c, 0, 0, 0, -16, ivory, 0.69)
        c.restore()

    def bud(x, y, size):
        c.save()
        c.translate(x, y)
        c.scale(size / 24, size / 24)
        for k in range(8):
            c.rotate(45)
            oval(c, 0, -11, 8, 13, "ffe1c7")
            oval(c, 0, -11, 8, 13, "904c45", 0.83)
            oval(c, 0, -9, 5.5, 10, "ee9a88")
            line(c, 0, -4, 0, -15, "fff6d8", 1)
        dot(c, 0, 0, 8, ink)
        dot(c, 0, 0, 7, "eda451")
        for i in range(9):
            dot(c, 5 * cos(i * 0.7), 5 * sin(i * 0.7), 1.2, ivory)
        c.restore()

    for side in range(2):
        c.save()
        if side:
            c.translate(540, 0)
            c.scale(-1, 1)
        for k in range(6):
            xx = 68 + k * 21
            col = ["476a54", "5c805e", "688761", "8ba07a", "a2ae79", "b9b981"][k]
            p = sk.Path().moveTo(xx + 6, 621).cubicTo(xx, 395, xx - 80, 279, xx + 43, 191 + k * 26)
            for w, s in [(22 - 3 * k, col), (1, "f5dc99")]:
                c.drawPath(p, brush(s, w))
            for j in range(4):
                px = xx + 16 * j - 13
                py = 236 + k * 25 - 13 * j
                for i in range(9):
                    leaf(px, py, rng.uniform(-83, 110), rng.uniform(13, 32), col)
        p = sk.Path().moveTo(0, 0).lineTo(271, 0).lineTo(271, 62)
        p.cubicTo(136, 62, 54, 164, 54, 281).lineTo(54, 622).lineTo(0, 622).close()
        c.drawPath(p, brush(ink))
        for j, col, w in ((0, brass, 8), (0, ivory, 1), (-16, "efd08a", 2), (17, brass, 2), (20, ink, 1)):
            p = sk.Path().moveTo(270, 62 + j).cubicTo(136, 62 + j, 54 + j, 164, 54 + j, 281)
            p.lineTo(54 + j, 623)
            c.drawPath(p, brush(col, w))
        for i in range(38):
            a = pi / 2 * i / 37
            dot(c, 270 - 225 * sin(a), 281 - 228 * cos(a), 1.9, "ffd67c")
        for k in range(2):
            p = sk.Path().moveTo(3, 637)
            for j in range(6):
                yy = 637 - 100 * j
                p.cubicTo(117 - k * 33, yy - 51, -46 + k * 33, yy - 80, 3, yy - 100)
            c.drawPath(p, brush("d9bd7c", 2))
        for j in range(15):
            yy = 563 - 37 * j
            xx = 32 + 13 * sin(j * 1.5)
            for i in range(5):
                leaf(xx, yy, (i - 2) * 39, 28 + (i % 2) * 13, ("4a7a60", "98ac74", "6f8e6f")[i % 3])
            if j % 2 == 0:
                bud(xx, yy, 17 + 7 * sin(j * 2))
        for j in range(6):
            xx = 65 + 36 * j
            yy = 78 - 64 * sin(0.27 * j)
            for i in range(4):
                leaf(xx, yy, 63 + i * 43, 29, ("688d64", "acb474")[i % 2])
            if j % 2 == 0:
                bud(xx, yy, 19)
        c.restore()
    bud(270, 29, 28)


def orbit(c, rng):
    for i in range(143):
        u = rng.random()
        x = 551 - 611 * u
        y = 13 + u * 341 + 76 * sin(u * 4)
        light = rng.choice(["ffc3f8", "ffdca1", "fcfbff"])
        spark(c, x, y + rng.gauss(0, 30), rng.uniform(0.45, 2.82), light, 0.77)

    def island(x, y, r):
        p = [(x - r, y), (x + r, y)]
        for k in range(19):
            u = k / 9 - 1
            p.append((x - r * u, y + r * (1 - abs(u)) * rng.uniform(0.62, 1.33) + 6))
        poly(c, p, "211547")
        for k in range(13):
            u = rng.uniform(-0.83, 0.83)
            xx = x + r * u
            poly(
                c,
                [(xx - 5, y - 1), (xx + 4, y), (xx + 3, y + r * (1 - abs(u)) * rng.uniform(0.55, 0.92))],
                rng.choice(["45207e", "4a2a75", "241445"]),
            )
        oval(c, x, y, r, 6, "8d48be")
        for k in range(8):
            xx = x + r * rng.uniform(-0.86, 0.86)
            h = rng.uniform(9, 1.5 * r)
            box(c, xx - 4, y - h, 8, h, "28164a")
            poly(c, [(xx - 5, y - h), (xx + 5, y - h), (xx, y - h * 1.4)], "130e3b")
            dot(c, xx, y - h * 1.4, 1.2, "ffc678")
            for j in range(int(h // 6)):
                box(c, xx - 1.4, y - 5 - j * 6, 1.7, 2.5, "ffcb8d", rng.uniform(0.26, 0.94))
            if k % 3 == 0:
                line(
                    c,
                    xx,
                    y + r * 0.3,
                    xx,
                    y + r * 1.8,
                    linear(xx, y + 6, xx, y + r * 1.8, rgb("64c2ff", 0.72), rgb("41d7ff", 0)),
                    1.7,
                )

    for x, y, r in [
        (14, 326, 56),
        (468, 301, 49),
        (117, 405, 36),
        (333, 431, 32),
        (532, 468, 56),
        (13, 518, 46),
    ]:
        island(x, y, r)
    for j in range(5):
        x = 30 + j * 108
        y = 538 + 31 * sin(x * 0.017)
        mist(c, x, y, 122, 72, "ef8bde", 0.39)
    for i in range(52):
        x = i * 11
        y = 520 + 16 * sin(i * 0.151)
        box(c, x, y, 13, 4, "15113c")
        line(c, x, y - 2, x + 16, y - 2, "feb6ae", 0.92)
        if i % 5 == 0:
            box(c, x, y, 6, 121, "17133e")
        line(c, x + 1, y - 3, x + 1, y - 11, "251443", 0.94)
        dot(c, x + 1, y - 12, 1, "fff3b2")
        glow(c, x + 1, y - 12, 6, "febe89", 0.5)
    for j in range(2):
        for i in range(49):
            x = rng.uniform(-50, 601)
            y = 630 + j * 18
            r = rng.uniform(8, 68)
            oval(c, x, y, r * 1.74, r, "4f276f" if not j else "211d58")
