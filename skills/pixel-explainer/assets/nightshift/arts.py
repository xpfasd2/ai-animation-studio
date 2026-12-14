"""Draw the instruments, surfaces and decorative borders specific to each film."""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
import skia as s
import world
from ink import (
    ICE,
    alpha,
    at,
    circ,
    curve,
    glow,
    line,
    numeral,
    oval,
    paint,
    path,
    poly,
    rect,
    smooth,
    star,
)
from PIL import Image, ImageChops


def wheel(c, x, y, r, spin, gold, sub, number=60):
    at(c, x, y, 1, spin)
    for dr in [0, 4, 15]:
        circ(c, 0, 0, r + dr, gold, 1.2 if dr == 4 else 0.65)
    tick = s.Path()
    for i in range(number):
        th = tau * i / number
        u, v = cos(th), sin(th)
        tick.moveTo(u * (r + 5), v * (r + 5))
        tick.lineTo(u * (r + (14 if i % 5 == 0 else 10)), v * (r + (14 if i % 5 == 0 else 10)))
        if i % (number // 4) == 0:
            at(c, u * (r + 9), v * (r + 9), 1, th * 180 / pi)
            poly(c, [(-15, 0), (1, -4), (14, 0), (1, 4)], sub)
            c.restore()
    c.drawPath(tick, paint(gold, 0.9))
    c.restore()


def sky(c, n, t):
    x, y, r = world.moon(n)
    if n == 32:
        # Rotating PPI, horizon ladder and the mechanical sweep hand.
        v = 0x99EEFFFF
        at(c, x, y, 1, 16 * t)
        for i in range(13):
            c.drawArc(
                s.Rect.MakeXYWH(-119, -119, 238, 238),
                i * 4.6,
                4.7,
                True,
                paint(alpha(ICE, 0.025 + i * 0.017)),
            )
        line(c, 0, 0, 60, 104, ICE, 1.3)
        c.restore()
        wheel(c, x, y, 120, 0, v, ICE)
        for dr in [58, 87]:
            circ(c, x, y, dr, v, 1)
        for i in range(-2, 3):
            line(c, x + 49 * i, y - 76, x + 49 * i, y + 76, 0x44FFFFFF, 0.8)
            line(c, x - 80, y + 36 * i, x + 80, y + 36 * i, 0x44FFFFFF, 0.8)
        for i in range(12):
            y1 = 32 + i * 16
            line(c, 44, y1, 57, y1, v, 1)
            line(c, 64, y1, 67 + (i * 9 % 29) * abs(sin(t * 3 + i)), y1, ICE, 3)
        for i in range(3):
            numeral(c, 126 + i * 19, 52, (int(t * 10) // (10 ** (2 - i))) % 10, 16, v)
    elif n == 33:
        # Lacquered folding fan with inlaid sun and clouds.
        gold = 0xFFFFCF70
        for i in range(37):
            a = i * pi / 36
            b = 73 + 4 * cos(i * tau / 3)
            line(
                c,
                x + b * cos(a),
                y - b * sin(a),
                x + 227 * cos(a),
                y - 227 * sin(a),
                alpha(gold, 0.21),
                0.7,
            )
        for dr in [7, 11, 27]:
            circ(c, x, y, r + dr, alpha(gold, 0.7), 1.2 if dr == 11 else 0.8)
        for i in range(20):
            a = i * pi / 10 + 0.03 * t
            at(c, x + 86 * cos(a), y + 86 * sin(a), 1, a * 180 / pi)
            oval(c, 0, 0, 5, 1.7, gold)
            c.restore()
        for j in range(6):
            xx = (j * 199 + 21 + t * (2 + j % 3)) % 751 - 118
            yy = 59 + j * 41
            at(c, xx, yy, 0.6 + j % 3 * 0.25)
            path(
                c,
                "M-65 3 L-26 3 Q-31 -9 -16 -10 C-20 -25 6 -26 6 -13 C26 -23 42 5 20 5 Q11 5 12 -3 Q13 -11 22 -7 L52 -7 M-36 9 L78 9 M-47 14 L22 14",
                alpha(gold, 0.82),
                1.6,
            )
            c.restore()
    elif n == 35:
        # Caliper marks and rays that would be cut into the copper plate.
        for j in range(72):
            a = j * pi / 36
            k = 64 + sin(j) * 3
            b = k + (j * 31 % 49) + 7
            line(c, x + k * cos(a), y + k * sin(a), x + b * cos(a), y + b * sin(a), 0x66FFE3C1, 1)
        wheel(c, x, y, 56, t * 2, 0xFFFFD8B7, 0xFFEBE3CB)
        for j in range(7):
            a = 300 + j * 4 + sin(j * 43) * 5
            xx = (t * 4 + j * 105) % 800 - 170
            curve(c, xx, a, xx + 99, a - 19 * sin(j + 3), xx + 194, a, 0x99FBDAA3, 0.8)
    elif n == 37:
        # Schools of transparent comb jellies, each with eight pulsing ribs.
        for j in range(7):
            xx = ((j * 229 + 304 - t * 7 + 21 * sin(t * 0.31 + j)) % 751) - 86
            yy = 428 - (j * 71 + t * 8) % 438
            # Let the upper school drift with the current before the landing.
            xx += 116 * smooth(30, 34, t) * (1 - smooth(150, 310, yy))
            at(c, xx, yy, 0.32 + (j * 21 % 12) * 0.068, 17 * sin(t * 0.74 + j))
            v = 0xFFBCFFFF
            a = 1 + 0.1 * sin(t * 5 + j)
            c.scale(a, 1 / a)
            glow(c, 0, 0, 64, 0xFF54FFE8, 0.52)
            path(c, "M-32 0 C-32 -44 32 -44 32 0 Q0 13 -32 0Z", 0x2B68FFF8)
            for i in range(9):
                x1 = i * 8 - 32
                curve(c, x1, 0, x1 * 0.95, -31, 0, -32, alpha(v, 0.72), 1)
                b = 21 + i * 4
                p = s.Path()
                p.moveTo(x1, 0)
                p.cubicTo(
                    x1,
                    22,
                    x1 + 12 * sin(t * 3 + i),
                    b - 7,
                    x1 + 8 * sin(t * 2.6 + i),
                    b + 5 * sin(29 * i),
                )
                c.drawPath(p, paint(alpha(v, 0.57), 0.85))
                circ(c, x1, 0, 1.7, v)
            oval(c, 0, 0, 32, 6, v, 1)
            c.restore()
        for j in range(6):
            x1 = 45 + j * 96 + 18 * sin(j + t * 0.4)
            poly(c, [(x1, 0), (x1 + 55, 0), (x1 - 102, 481), (x1 - 201, 481)], 0x084DF5FF)
    elif n == 39:
        # A rotating celestial sphere behind the tracks and compass around the moon.
        v = 0xFFFFD47C
        wheel(c, x, y, r + 9, -4 * t, v, v)
        wheel(c, 289, 300, 218, t * 2, alpha(v, 0.63), v, 120)
        at(c, 289, 300, 1, t * 1.7)
        for j in range(4):
            oval(c, 0, 0, 215, 34 + 38 * j, alpha(v, 0.37), 1)
            a = j + 3 + t * 0.12
            xx = 215 * cos(a)
            yy = (34 + 38 * j) * sin(a)
            circ(c, xx, yy, 6 + j * 2, 0xFF382E57)
            circ(c, xx, yy, 6 + j * 2, v, 1.2)
            star(c, xx, yy, 7 + j * 2, v)
            c.rotate(45)
        for a in range(12):
            star(c, 0, -202, 5 + 3 * (a % 3 == 0), v)
            c.rotate(30)
        c.restore()


@lru_cache(8)
def paper(n, w, h):
    y, x = np.ogrid[0:h, 0:w]
    grain = np.random.default_rng(35).integers(0, 11, (h, w), dtype="uint8")
    # A pair of uneven, crossed cuts. The lattice stays still as figures move.
    q = (2 * x + y + np.rint(6 * np.sin(y * 0.045)).astype(int)) % 11
    l = (x - y + np.rint(7 * np.sin(x * 0.018)).astype(int)) % 12
    return Image.fromarray((grain + (q < 3) * 39 + (l < 2) * 24).astype("uint8"))


@lru_cache(8)
def palette(n):
    ramps = {
        32: [(1, 9, 12), (3, 29, 29), (5, 121, 81), (54, 250, 143), (222, 255, 205)],
        35: [(25, 17, 24), (68, 40, 35), (158, 96, 57), (226, 187, 130), (255, 236, 189)],
    }
    stages = ramps[n]
    stop = [0, 25, 75, 145, 255] if n == 32 else [0, 40, 105, 168, 225]
    return (
        np.stack([np.interp(np.arange(256), stop, col) for col in zip(*stages)], axis=1)
        .astype(np.uint8)
        .tobytes()
    )


def surface(buf, n):
    h, w, _ = buf.shape
    gray = Image.frombytes("RGB", (w, h), buf, "raw", "BGRX").convert("L")
    if n == 35:
        # Dark ink for the lights, a pale positive sky.
        gray = ImageChops.subtract(
            gray.point([255 - min(255, int(i * 1.82)) for i in range(256)]), paper(n, w, h)
        )
    gray.putpalette(palette(n))
    buf.reshape(-1)[:] = np.frombuffer(gray.convert("RGB").tobytes("raw", "BGRX"), dtype=np.uint8)
    buf[:, :, 3] = 255


@lru_cache(8)
def edges(n):
    sf = s.Surface(1080, 1920)
    c = sf.getCanvas()
    c.clear(0)
    c.scale(2, 2)
    if n == 32:
        for i in range(0, 960, 3):
            rect(c, 0, i, 540, 0.86, 0x51000000)
        for x in (17, 523):
            line(c, x, 40, x, 918, 0x758AFFAC, 1)
            for i in range(84):
                line(
                    c,
                    x,
                    61 + i * 10,
                    x + (7 if i % 5 else 16) * (1 if x == 17 else -1),
                    61 + i * 10,
                    0x9BEAFFCF,
                    0.85,
                )
        for j in range(42):
            for y in [23, 937]:
                line(c, 93 + j * 9, y, 97 + j * 9, y, 0xB5BFFFB9, 3)
        for y in range(0, 20):
            line(c, 58 + y * 22, 918, 58 + y * 22, 931 if not y % 3 else 926, 0x9881FFE3, 1)
    if n in (33, 35, 36, 39):
        v = {33: 0xFFEEC567, 35: 0xFF593226, 36: 0xFFFFE5B7, 39: 0xFFE6B76F}[n]
        d = {33: 0xFF7C1316, 35: 0xFFEAC791, 36: 0xFF192F38, 39: 0xFF151438}[n]
        rect(c, 5, 5, 530, 950, v, 2, 11 if n in (35, 36) else 2)
        rect(c, 14, 14, 512, 932, v, 2, 1.6)
        if n == 36:
            for x in range(0, 540, 20):
                for j in [0, 1]:
                    rect(c, x, j * 20, 20, 20, d if (x // 20 + j) % 2 else v)
                    rect(c, x, 940 - j * 20, 20, 20, d if (x // 20 + j) % 2 else v)
            for y in (47, 909):
                for i in range(3):
                    rect(c, 13, y + i * 2, 146 - i * 36, 2, v)
                    rect(c, 381 + i * 36, y + i * 2, 146 - i * 36, 2, v)
        else:
            for x in [0, 540]:
                for y in [0, 960]:
                    c.save()
                    c.translate(x, y)
                    c.scale(1 if x == 0 else -1, 1 if y == 0 else -1)
                    if n == 33:
                        for i in range(2):
                            path(c, "M5 5 L159 5 L147 18 L73 18 L60 32 L30 32 L30 61 L5 61Z", d)
                            path(
                                c,
                                "M8 159 L8 12 L151 12 M41 26 L58 26 L58 18 L18 18 L18 59 L26 59 L26 26 L35 26 L35 45 L46 45 L46 36",
                                v,
                                2,
                            )
                            c.rotate(90)
                            c.scale(1, -1)
                        for i in range(5):
                            a = i * pi / 2.5
                            oval(c, 27 + 9 * sin(a), 27 + 9 * cos(a), 5, 5, v)
                        circ(c, 27, 27, 4, v)
                    elif n == 35:
                        for radius in range(34, 60, 5):
                            circ(c, 7, 7, radius, v, 1)
                        for j in range(18):
                            line(c, 18, 18, 22 + 2 * j, 56 - 2 * j, v, 0.7)
                        path(
                            c,
                            "M13 93 Q75 77 36 47 Q13 40 28 64 Q36 67 37 56 M93 13 Q77 75 47 36 Q40 13 64 28 Q67 36 56 37",
                            v,
                            1.4,
                        )
                    else:
                        poly(c, [(7, 7), (118, 7), (34, 33), (7, 118)], d)
                        path(c, "M8 132 Q18 17 132 8 M11 97 Q25 25 97 11", v, 1.2)
                        star(c, 30, 30, 16, v)
                        star(c, 44, 44, 7, v)
                    c.restore()
    return sf.makeImageSnapshot()


def finish(c, n, t, buf):
    if n in (32, 35):
        surface(buf, n)
    if n == 32:
        y = t * 178 % 960
        rect(c, 19, y, 502, 1.7, 0x855CFFDD)
        for i in range(10):
            rect(c, 19, y - i * 3, 502, 3, alpha(0xFF80FFBD, 0.09 - i * 0.009))
        for j in range(26):
            h = 53 * abs(sin(55 * j + 5 * t) * sin(t * 3 + j * 7)) + 7
            rect(c, 169 + j * 8, 859 - h, 5, h, 0x990AF58E)
    if n == 34:
        for j in range(16):
            yy = 874 + (j * 79 % 58) + sin(j + t) * 3
            circ(c, (j * 457 % 617) - 30, yy + 68, 80 + j % 3 * 19, 0xFFE3F5FF)
        for j in range(12):
            circ(c, j * 68 - 54, 976 + 24 * cos(j), 61, 0xFFFFFBFE)
    if n == 37:
        for i in range(43):
            x = (49 + 571 * i + 13 * sin(t * 1.31 + i)) % 561
            y = 990 - ((9.17 * i * i + t * 56) % 1044)
            rad = 2 + i % 9
            circ(c, x, y, rad, 0x7AB0FAFD, 0.85)
            circ(c, x - rad * 0.53, y - rad * 0.45, rad * 0.15, 0xD0FFFFFF)
        for j in range(19):
            x1 = (125 * j) % 591 - 55
            for i in [-1, 1]:
                curve(
                    c,
                    x1,
                    973,
                    x1 + 27 * i,
                    957,
                    x1 + 35 * i + 18 * sin(j + t),
                    937 - 50 * (j % 3),
                    0xFF0B132F,
                    6,
                )
    if n == 38:
        for i in range(2):
            c.save()
            if i:
                c.translate(540, 0)
                c.scale(-1, 1)
            for j in range(6):
                at(c, 46 + j * 36, 951 + cos(j) * 18, 0.68 + 0.27 * cos(j), -55 + j * 15 + sin(t + j) * 6)
                path(c, "M0 14 Q-77 -55 0 -99 Q77 -55 0 14Z", 0xFF305E52)
                path(c, "M0 14 Q-77 -55 0 -99 Q77 -55 0 14Z", 0xFFF6D29C, 2.7)
                for k in range(5):
                    for p in [-1, 1]:
                        curve(c, 0, -17 * k, 18 * p, -11 - 14 * k, 24 * p, -29 - 13 * k, 0xFFD3BD84, 1.5)
                c.restore()
            c.restore()
    if n == 39:
        wheel(c, 270, 1080, 212, 7 * t, 0x98F9CA70, 0xFFFED786, 120)
        wheel(c, 270, 1080, 191, -4 * t, 0xB8F9CA70, 0xFFFED786)
    if n in (32, 33, 35, 36, 39):
        c.drawImageRect(edges(n), s.Rect.MakeXYWH(0, 0, 540, 960), s.SamplingOptions(s.FilterMode.kLinear))
