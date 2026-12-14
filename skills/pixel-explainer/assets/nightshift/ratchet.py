"""Three hammer strokes turn a different launch-pad ratchet in each world."""

from math import cos, pi, radians, sin

import skia as sk

from ink import (
    DARK, ICE, alpha, at, circ, cog, colors, curve, glow, grad, led,
    line, oval, path, poly, rect, smooth, star,
)

START, END = 24.84, 28.40
HITS = (25.20, 26.20, 27.20)


def strike(t):
    """Lift on the back swing, drive down, compress the spring, then rebound."""
    phase = (t - HITS[0] + .36) % 1
    down = smooth(.14, .36, phase) * (1 - smooth(.43, .69, phase))
    travel = 4 * smooth(.36, .41, phase) * (1 - smooth(.41, .54, phase))
    return down, travel


def _wheel(c, n, turns):
    light, enamel, metal, shade, trim = colors(n)
    # Profile cut-outs leave a visible gap between the driven spokes.
    count = (6, 3, 5, 6, 8, 3, 7, 8, 6)[n - 31]
    at(c, 0, 0, 1, 70 * turns)
    for i in range(count):
        if n == 31:
            path(c, "M-3 0 L-7 -20 Q0 -28 7 -20 L3 0Z", grad(0, -22, 6, -5, ICE, trim, shade))
            rect(c, -4, -20, 8, 4, enamel, 1)
            circ(c, 0, -11, 2, ICE)
        elif n == 32:
            path(c, "M-2 1 Q-21 -17 2 -23 Q13 -22 12 -15 Q2 -16 2 0Z", alpha(light, .36))
            path(c, "M-2 1 Q-21 -17 2 -23 Q13 -22 12 -15 Q2 -16 2 0Z", light, 1.3)
            line(c, -3, -6, -6, -13, metal, 1.3)
        elif n == 33:
            path(c, "M-3 1 Q-14 -9 -5 -23 Q13 -19 6 -8 L3 0Z", grad(3, 0, 0, -23, shade, enamel, trim))
            path(c, "M-3 1 Q-14 -9 -5 -23 Q13 -19 6 -8 L3 0Z", light, 1.35)
            curve(c, -7, -16, -2, -8, 7, -14, light, 1.25)
            circ(c, -1, -17, 1.6, ICE)
        elif n == 34:
            for width, color in ((5, trim), (2.6, metal)):
                line(c, 0, 0, 0, -21, color, width)
                for j in (-1, 1):
                    line(c, 0, -11, j * 5, -16, color, width)
            circ(c, 0, -21, 2.6, ICE)
        elif n == 35:
            path(c, "M-2 0 L-3 -21 L3 -21 L2 0Z", grad(-3, 0, 3, 0, trim, metal, enamel))
            rect(c, -3, -24, 6, 4, light, 1)
            circ(c, 0, -18, 1.6, shade)
        elif n == 36:
            path(c, "M-2 1 Q-10 -25 2 -23 Q9 -22 3 -5 L2 2Z", metal)
            path(c, "M-5 -18 L6 -19 L5 -14 L-5 -13Z", enamel)
            line(c, -1, -3, 1, -11, light, 2)
        elif n == 37:
            curve(c, 0, 0, -8, -14, 0, -21, light, 2)
            curve(c, 0, 0, 8, -14, 0, -21, trim, 2)
            led(c, 0, -20, 2.5, enamel)
        elif n == 38:
            path(c, "M0 0 Q-13 -16 0 -24 Q12 -16 0 0Z", grad(0, -3, 0, -24, trim, enamel, metal))
            line(c, 0, -5, 0, -14, shade, 1)
            circ(c, 0, -18, 2, light)
        else:
            poly(c, [(0, -24), (4, -14), (0, 0), (-4, -14)], light)
            poly(c, [(0, -24), (4, -14), (0, -6)], trim)
            circ(c, 0, -14, 1.5, ICE)
        c.rotate(360 / count)
    if n in (35, 39):
        circ(c, 0, 0, 20, light, 1.8)
    if n == 32:
        line(c, 0, 0, 0, -23, ICE, 1.6)
    circ(c, 0, 0, 7, DARK)
    circ(c, 0, 0, 5, light)
    circ(c, 0, -1, 3, enamel)
    circ(c, 0, -2, 1, ICE)
    c.restore()


def draw(c, n, t):
    light, enamel, metal, shade, trim = colors(n)
    open_ = smooth(START, 25.12, t) * (1 - smooth(27.52, END, t))
    if open_ <= 0:
        return
    _, travel = strike(t) if t < 27.84 else (0, 0)
    # Each strike indexes the wheel. A small overshoot takes up gear lash.
    count = 0
    for hit in HITS:
        step = smooth(hit + .02, hit + .42, t)
        count += step + .20 * sin(pi * step)
    oval(c, 123, 670, 71 * open_, 6, alpha(DARK, .72 * open_))
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(30, 550, 202, 119))
    c.translate(0, (1 - open_) * 65)
    rect(c, 76, 657, 111, 11, DARK, 3)
    rect(c, 78, 658, 107, 7, grad(77, 657, 77, 665, trim, shade), 3)
    for x in (80, 183):
        circ(c, x, 661, 1.8, light)
    # Matching pitch at 24:12 teeth. The housing also supports the lamps.
    rect(c, 118, 619, 43, 42, DARK, 5)
    rect(c, 121, 621, 38, 11, shade, 3)
    circ(c, 143, 649, 14, shade)
    cog(c, 143, 649, 14, trim, -140 * count)
    circ(c, 143, 649, 3, metal)
    at(c, 102, 638)
    circ(c, 0, 0, 27, DARK)
    at(c, 0, 0, 1, 70 * count)
    for _ in range(24):
        rect(c, -1.8, -30, 3.6, 5, trim, .65)
        c.rotate(15)
    c.restore()
    circ(c, 0, 0, 25, shade)
    circ(c, 0, 0, 25, light, 1.7)
    _wheel(c, n, count)
    c.restore()
    for i in range(3):
        x = 134 + i * 10
        circ(c, x, 626, 5, DARK)
        circ(c, x, 626, 4, trim, 1.2)
        if t > HITS[i]:
            led(c, x, 626, 3, light, smooth(HITS[i], HITS[i] + .14, t))
    # Low-profile plunger clears the hammer on its upstroke.
    rect(c, 164, 650, 22, 11, DARK, 3)
    rect(c, 166, 652, 18, 7, trim, 2)
    rect(c, 171, 639 + travel, 8, 15, metal, 2)
    for i in range(4):
        line(c, 168, 644 + travel + i * (2 - .22 * travel), 182,
             646 + travel + i * (2 - .22 * travel), shade, 1.8)
    rect(c, 163, 638 + travel, 24, 6, DARK, 2)
    rect(c, 164, 638 + travel, 22, 4, grad(164, 639, 186, 640, trim, ICE, light), 2)
    # Eccentric drives a slotted linkage so its throw can outlast the stroke.
    a = radians(90 - 140 * count)
    px, py = 143 + 8 * cos(a), 649 + 8 * sin(a)
    for color, width in ((DARK, 6), (metal, 3)):
        line(c, px, py, 167, 652 + travel, color, width)
    for x, y in ((px, py), (167, 652 + travel)):
        circ(c, x, y, 3.5, DARK)
        circ(c, x, y, 2.1, light)
    c.restore()
    for hit in HITS:
        p = (t - hit) / .52
        if not 0 <= p < 1:
            continue
        glow(c, 175, 638, 51, light, .9 * (1 - p) ** 4)
        star(c, 175, 638, 17 * (1 - p) ** 5, ICE)
        for i in range(8):
            x = 175 - (21 + i * 8) * p
            y = 638 - (70 + i % 3 * 49) * p + 142 * p * p
            if y < 650:
                line(c, x, y, x + (1.8 + .4 * i) * (1 - p),
                     y + (8 + i % 3 * 4 - 19 * p) * (1 - p), alpha(ICE if i % 3 else light, 1 - p), 2)
        glow(c, 102, 638, 56, light, .42 * sin(pi * p))
