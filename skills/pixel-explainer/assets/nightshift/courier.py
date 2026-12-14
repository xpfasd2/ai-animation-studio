"""A moon's companion makes a tilted orbit timed to the six test flights."""

from math import cos, pi, sin

from ink import (
    GOLD,
    ICE,
    alpha,
    at,
    circ,
    cog,
    colors,
    curve,
    glow,
    line,
    oval,
    path,
    poly,
    rect,
    s,
    smooth,
    star,
    stroke,
)


def miniature(c, n, t):
    v, z, w, d, r = colors(n)
    if n == 31:
        # Solar arrays hinge toward the light independently of the bus.
        for side in (-1, 1):
            line(c, 0, 0, 22 * side, 0, w, 2)
            x = 8 if side == 1 else -24
            h = 4 + 1.6 * sin(2.6 * t)
            rect(c, x, -h, 16, 2 * h, 0xFF375596)
            rect(c, x, -h, 16, 2 * h, r, 0, 1.2)
            for m in range(1, 4):
                line(c, x + m * 4, -h, x + m * 4, h, r, 0.7)
            line(c, x, 0, x + 16, 0, ICE, 0.7)
        rect(c, -5, -7, 10, 14, GOLD, 2)
        rect(c, -5, -7, 10, 5, ICE, 1)
        path(c, "M-7 12 Q0 2 7 12Z", w)
        line(c, 0, 12, 0, 16, w, 1)
        circ(c, 0, 16, 1.8, z)
        star(c, -4, -6, 3 + 7 * max(0, sin(t * 4)) ** 8, ICE)
    elif n == 32:
        # A small range echo, boxed in by four live targeting arms.
        p = (t * 1.52) % 1
        for side in (-1, 1):
            for sign in (-1, 1):
                x, y = side * 13, sign * 13
                stroke(c, [(x * 0.45, y), (x, y), (x, y * 0.45)], v, 1.7)
        circ(c, 0, 0, 3 + p * 15, alpha(w, 1 - p), 1.5)
        poly(c, [(10, 0), (-6, -6), (-3, 0), (-6, 6)], w)
    elif n == 33:
        # Gilt swallow. Wing tips lag as the wrists fold on the upstroke.
        for side in (-1, 1):
            c.save()
            c.scale(1, side)
            path(c, "M-3 0 L-22 8 Q-17 1 -15 0Z", GOLD)
            a = 0.55 + 0.45 * cos(9 * t)
            c.scale(1, 0.22 + a)
            path(c, "M6 1 Q1 16 -14 20 Q-6 11 -8 1Z", z)
            path(c, "M6 1 Q1 16 -14 20 Q-6 11 -8 1Z", GOLD, 1.3)
            curve(c, 1, 3, -1, 10, -8, 15, GOLD, 1)
            c.restore()
        oval(c, -1, 0, 12, 3, w)
        circ(c, 9, 0, 3.5, d)
        circ(c, 10, -1, 1, ICE)
        poly(c, [(12, -1), (17, 0), (12, 1)], GOLD)
    elif n == 34:
        # A cut-paper kite with two bows on a rippling string.
        pts = [(-11 - j * 3, 4 * sin(t * 5 - j * 0.54)) for j in range(10)]
        stroke(c, pts, 0xFF5887AB, 1.1)
        for i in (3, 8):
            x, y = pts[i]
            poly(
                c,
                [(x - 3, y - 5), (x + 3, y - 4), (x, y), (x + 3, y + 4), (x - 3, y + 5), (x, y)],
                0xFFFF6F91,
            )
        ring = [(12, 0), (4, 12), (-15, 0), (4, -12)]
        for j, col in enumerate((0xFFF7B05A, 0xFFFF85A6, 0xFF66C7E7, 0xFFBFA7EE)):
            poly(c, [(4, 0), ring[j], ring[(j + 1) % 4]], col)
        poly(c, ring, d, 1.2)
        line(c, 4, -11, 4, 11, ICE, 1.4)
        line(c, -13, 0, 11, 0, ICE, 1.4)
    elif n == 35:
        # Twelve-tooth escapements mesh at the pitch circles.
        for x, turn in ((-9, 0), (9, 15)):
            circ(c, x, 0, 9, w)
            cog(c, x, 0, 10.4, d, t * (76 if x < 0 else -76) + turn)
            circ(c, x, 0, 3, w)
            circ(c, x, 0, 1.6, d)
    elif n == 36:
        for j, col in enumerate((w, z, d)):
            line(c, -19, (j - 1) * 3, -32 + 4 * sin(t * 7 + j), (j - 1) * 3, col, 1.8)
        shape = "M18 0 L-17 -13 L-11 -2 L-17 8Z"
        path(c, shape, w)
        path(c, shape, 0xFF093445, 1.4)
        poly(c, [(-11, -2), (18, 0), (-8, 2), (-9, 9)], z)
        line(c, -11, -2, 18, 0, d, 1.1)
    elif n == 37:
        # A school of silver fry follows the current.
        for j in range(3):
            at(c, 9 - j * 13, (0, 8, -7)[j] + 2 * sin(t * 5 + j), 1 - 0.15 * j)
            a = 3 * sin(13 * t + j)
            poly(c, [(-5, 0), (-13, -5 + a), (-13, 5 + a)], v)
            oval(c, 0, 0, 9, 4, 0xD24283DD)
            oval(c, 0, 0, 9, 4, v, 1)
            line(c, -6, 0, 2, 0, w, 1)
            circ(c, 5, -0.5, 1.2, w)
            c.restore()
    elif n == 38:
        for side in (-1, 1):
            c.save()
            c.scale(1, side * (0.74 + 0.25 * sin(19 * t)))
            for _ in range(2):
                path(c, "M0 0 Q14 -23 -3 -20 Q-13 -18 0 0Z", 0xFF5AC792)
                path(c, "M0 0 Q14 -23 -3 -20 Q-13 -18 0 0Z", d, 1.2)
                line(c, 0, 0, -2, -17, GOLD, 1)
                c.translate(-8, 0)
            c.restore()
        line(c, -21, 0, 7, 0, d, 3.8)
        line(c, -20, 0, 5, 0, GOLD, 1)
        circ(c, 7, 0, 4, d)
        circ(c, 8, -1, 2, z)
    else:
        at(c, 0, 0, 1, -25 + sin(t) * 10)
        oval(c, 0, 0, 20, 5, GOLD, 1.2)
        circ(c, 0, 0, 11.4, d)
        circ(c, 0, 0, 10, r)
        circ(c, 0, 0, 10, w, 1.3)
        path(c, "M-20 0 C-20 7 20 7 20 0", GOLD, 2)
        star(c, -4, -5, 6, ICE)
        c.restore()


def orbit(c, n, t, moon, takes):
    x, y, r = moon
    # Match apparent velocity across each pulse, decaying before the rider arrives.
    advance = sum(smooth(a - 0.24, a + 1.14, t) for a in takes)
    fade = 1 - smooth(32.48, 33.56, t)
    if not fade:
        return
    phase = (0.54 + 0.047 * (n % 3)) * t + n * 2.4 + 0.55 * advance
    tilt = (-21, 23, -10, 18, -26, -23, -21, 17, -19)[n - 31] * pi / 180
    rx, ry = r + 49, r * 0.74
    dx, dy = rx * cos(phase), ry * sin(phase)
    x0 = x + dx * cos(tilt) - dy * sin(tilt)
    y0 = y + dy * cos(tilt) + dx * sin(tilt)
    c.save()
    if sin(phase) < 0:
        # Occlude the far pass against the real disc, including partial wing tips.
        mask = s.Path()
        mask.addCircle(x, y, r + 0.7)
        c.clipPath(mask, s.ClipOp.kDifference, True)
    size = (0.84 + 0.24 * sin(phase)) * fade
    at(c, x0, y0, size, tilt * 180 / pi + 10 * cos(phase))
    if n in (32, 33, 34, 36, 37, 38):
        c.scale(-sin(phase) / (0.12 + 0.88 * sin(phase) ** 2) ** 0.5, 1)
    if n in (31, 32, 33, 37, 39):
        glow(c, 0, 0, 35, colors(n)[0], 0.29)
    miniature(c, n, t)
    c.restore()
    c.restore()
