"""Waterfront scenery, moving gantries and workshops."""

from math import cos, pi, sin

from ink import (
    DARK,
    RED,
    alpha,
    at,
    circ,
    cog,
    colors,
    curve,
    fade,
    glow,
    grad,
    led,
    line,
    oval,
    poly,
    rect,
)

Y = 672
X = 126
Z = 455
BASE = 648


def lamp(c, x, y, t, v, w=1):
    at(c, x, y, w)
    line(c, 0, -40, 0, 0, DARK, 4)
    line(c, -7, -39, 7, -39, 0xFF664429, 2)
    line(c, 0, -39, 0, -27, DARK, 1.4)
    at(c, 0, -27, 1, 7 * sin(2 * t + x))
    glow(c, 0, 13, 34, v, 0.63)
    oval(c, 0, 13, 10, 13, grad(-9, 0, 10, 0, RED, v, RED))
    for a in [0, 24]:
        rect(c, -6, a, 12, 3, DARK)
    for a in [9, 13, 17]:
        line(c, -10, a, 10, a, alpha(DARK, 0.34), 0.8)
    line(c, 0, 27, 0, 35, v, 2)
    c.restore()
    c.restore()


def tower(c, n, t):
    v, z, w, d, r = colors(n)
    x = 14
    steel = fade(r, 0.66)
    if n in (31, 32, 34, 35, 39):
        k = 248 if n == 31 else 292 if n in (32, 39) else 344
        a = 33
        for j in range(8):
            b = 660 - j * (660 - k) / 8
            q = b - (660 - k) / 8
            rect(c, x - 3, q, a + 6, 4, steel)
            line(c, x, q, x + a, b, steel, 1.15)
            line(c, x, b, x + a, q, steel, 1.15)
            if j % 2 == 0:
                rect(c, x - 6, b - 5, a + 12, 6, d)
                line(c, x + 2, q, x + 2, b, 0x58FFFFFF, 1)
                led(c, x + a, b - 6, 1.8, v)
        for xx in (x, x + a):
            line(c, xx, k, xx, 662, steel, 3)
        y = k + 8
        line(c, 29, k - 33, 29, k + 30, steel, 4)
        px = 128 + 27 * sin(0.9 * t)
        line(c, 29, k - 31, px, y, r, 1.2)
        line(c, 35, y, px, y, d, 7)
        line(c, 35, y - 3, px, y - 3, v, 2)
        led(c, 29, k - 32, 2.1, RED, 0.62 + 0.3 * cos(t * 4))
        hook = 375 + 26 * cos(t * 2.3)
        if 24 < t < 28:
            hook = 370 - 63 * sin(pi * (t - 24) / 4)
        line(c, px, y, px, hook, alpha(r, 0.7), 0.9)
        rect(c, px - 5, hook, 10, 9, v, 2)
        curve(c, px - 1, hook + 9, px - 6, hook + 21, px + 5, hook + 13, r, 2)
        rect(c, 10, k - 2, 25, 32, 0xFF2D2935, 1)
        rect(c, 13, k + 3, 19, 12, 0xFFDDAE65)
        if n == 35:
            for j in range(2):
                cog(c, 25 + 11 * j, 502 + 45 * j, 29 - 10 * j, r, t * 17 * (1 if j else -1))
        if n == 32:
            for j in range(14):
                rect(c, 21, 338 + j * 9, 19, 4, z if j % 2 else v)
        if n == 39:
            for j in [0, 1, 2]:
                rect(c, 20, 367 + j * 28, 23, 25, DARK, 4)
                led(
                    c,
                    31,
                    379 + j * 28,
                    6,
                    (0xFFFF7E45 if t < 28 else v)
                    if j == 0
                    else (0xFFFF7E45 if j == 1 and t >= 28 else (0xFF52FFC2 if t >= 30 else d)),
                )
        if n == 31:
            line(c, 526, 311, 526, 650, steel, 4)
            for j in range(6):
                b = 330 + 52 * j
                line(c, 526, b, 543, b + 46, steel, 2)
                rect(c, 520, b, 20, 4, steel)
            led(c, 526, 310, 2.5, RED, 0.6 + 0.4 * cos(t * 3))
    elif n == 33:
        for x1, y in [(17, 337), (521, 386)]:
            rect(c, x1 - 5, y, 10, 321, grad(x1 - 5, y, x1 + 5, y, d, z, d))
            rect(c, x1 - 9, y, 18, 13, v)
            rect(c, x1 - 9, y + 24, 18, 9, w)
        curve(c, 0, 324, 264, 473, 543, 360, 0xFF2D1226, 1.5)
        for i in range(11):
            f = i / 10
            xx = 539 * f
            yy = 324 * (1 - f) ** 2 + 946 * f * (1 - f) + 360 * f * f
            lamp(c, xx, yy + 27, t, v, 0.69)
    elif n == 36:
        line(c, 30, 415, 30, 648, d, 7)
        for b in (429, 462):
            line(c, -12, b, 71, b, d, 6)
            for q in (10, 49, 63):
                rect(c, q, b - 9, 4, 10, d)
            curve(c, 65, b - 9, 210, b + 81, 549, b + 32, alpha(d, 0.82), 1.1)
        for xx in [14, 25, 35]:
            rect(c, xx, 590 + xx, 21, 51, d, 3)
            for j in [5, 15, 25]:
                rect(c, xx, 592 + j + xx, 21, 2, r)
    elif n in (37, 38):
        for j in range(16):
            xx = 7 + (j * 147 % 59)
            if j % 2:
                xx = 540 - xx
            h = 57 + 123 * (0.5 + 0.5 * cos(65 * j))
            curve(
                c,
                xx,
                648,
                xx + 17 * sin(t + j),
                625 - h * 0.33,
                xx + 7 * sin(j + t),
                628 - h,
                d,
                6 + j % 8,
            )
            for k in range(5):
                y = 618 - h * (k + 1) * 0.16
                at(c, xx + 5 * sin(j + t), y, 1, (-28 if k % 2 else 28) + sin(j + t) * 12)
                oval(c, 0, 0, 15, 5, fade(r, 0.64))
                c.restore()
            led(c, xx + 7 * sin(j + t), 628 - h, 3 + j % 5, z if j % 3 else v)


def site(c, n, t):
    v, z, w, d, r = colors(n)
    tower(c, n, t)
    if n in (31, 32, 34, 35, 36, 39):
        for xx in (4, 179, 393, 508):
            rect(c, xx, 603, 2, 61, d)
            led(c, xx + 1, 603, 2.8, v)
        line(c, 0, 628, 540, 628, fade(r, 0.65), 1.2)
        line(c, 0, 616, 540, 616, fade(r, 0.8), 1.5)
    else:
        for j in range(9):
            rect(c, j * 71, 600, 6, 58, d, 3)
            if n != 33:
                led(c, j * 71 + 3, 600, 2, v)
        line(c, 0, 608, 540, 608, d, 5)
    rect(c, 0, 648, 540, 36, grad(0, 649, 0, 682, fade(r, 0.68), d, DARK))
    line(c, 0, 649, 540, 649, alpha(w, 0.54), 1.6)
    line(c, 0, 676, 540, 676, 0xFF090F19, 6)
    for x in range(-10, 541, 42):
        line(c, x, 649, 270 + (x - 270) * 1.1, 677, alpha(DARK, 0.72), 1.2)
        rect(c, x - 10, 678, 27, 2, alpha(r, 0.65), 1)
    if n in (31, 32, 34, 35, 36, 39):
        for xx in (4, 39, 515):
            h = 23 + 23 * abs(sin(xx))
            rect(c, xx - 18, 655 - h, 35, h, fade(d, 1.35), 2)
            rect(c, xx - 15, 659 - h, 29, h - 9, d, 2)
            line(c, xx - 14, 658 - h, xx + 14, 650, fade(r, 0.57), 2)
            line(c, xx + 14, 658 - h, xx - 14, 650, fade(r, 0.57), 2)
            line(c, xx - 16, 656 - h, xx + 15, 656 - h, r, 1.2)
    if n == 33:
        for xx in (4, 63, 523):
            lamp(c, xx, 626, t, v, 1.5)
    if n == 38:
        for j in range(24):
            for xx in (14, 510, 409):
                x1 = xx + 15 * sin(j * 63)
                line(c, x1, 656, x1 + sin(t + j) * 7, 649 - randomish(j) * 17, r, 2)
    for xx in (X, Z):
        rr = 69 if n == 31 else 76
        oval(c, xx, 655, rr, 13, DARK)
        rect(c, xx - rr, 638, 2 * rr, 21, grad(xx - rr, 0, xx + rr, 0, DARK, d, fade(d, 1.7), d, DARK), 5)
        oval(c, xx, 639, rr, 11, fade(d, 1.43))
        oval(c, xx, 639, rr, 11, fade(r, 0.92), 1.4)
        if n in (31, 36):
            for j in range(10):
                x0 = xx - rr + 3 + j * (rr * 2 - 10) / 10
                poly(c, [(x0, 657), (x0 + 6, 657), (x0 + 12, 647), (x0 + 6, 647)], v)
        else:
            line(c, xx - rr + 7, 652, xx + rr - 7, 652, alpha(v, 0.82), 2)
            for j in [-1, 1]:
                led(c, xx + (rr - 6) * j, 651, 2, v)
    # The push switch stays in front of the small launch pad.
    xx = 186
    rect(c, xx - 11, Y - 33, 22, 32, d, 3)
    rect(c, xx - 13, Y - 35, 26, 9, r, 2)
    rect(c, xx - 10, Y - 39, 20, 6, RED, 3)
    led(c, xx, Y - 16, 3, v)
    curve(c, xx, Y - 6, 173, 679, 146, 655, DARK, 2)
    for j in range(4):
        cyl = 280 + j * 5
        at(c, cyl, 665, 1, 8 * sin(j + t))
        rect(c, -10, -6, 20, 11, 0xFFE8DCB8, 1)
        line(c, -6, -3, 7, -3, 0xFF8C7967, 0.7)
        c.restore()


def randomish(x):
    return 0.5 + 0.5 * sin(83 * x)


def weather(c, n, t):
    v, z, w, d, r = colors(n)
    if n in (32, 34, 37, 38, 39, 33, 36):
        for j in range(94 if n != 34 else 143):
            u = randomish(j)
            x = (j * 123.37 + u * 45 + sin(j + t) * 8 + t * (80 if n == 32 else -13)) % 551 - 5
            y = (
                j * 71.3
                + u * 415
                + t * ((612 + 257 * u) if n == 32 else (43 + 21 * u if n == 34 else -16 - 43 * u))
            ) % 716 - 41
            if n == 32:
                line(c, x, y, x + 1.5, y + 16 * u, alpha(v, 0.16 + u * 0.22), 0.85)
            elif n == 34:
                circ(c, x, y, 0.66 + 1.3 * u, alpha(w, 0.27 + 0.55 * u))
            elif n == 37:
                circ(c, x, y, 1.6 + 2.1 * u, alpha(v, 0.18), 1)
            elif n == 36:
                line(c, x, y, x + u * 4, y, alpha(w, 0.44), 1)
            else:
                k = (0.5 + 0.5 * sin(t * 2 + j * 39)) * 0.76
                circ(c, x, y, 1.1 + u, alpha(v, k))
                if j % 3 == 0:
                    glow(c, x, y, 10, v, k * 0.63)
