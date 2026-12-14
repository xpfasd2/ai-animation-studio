"""Motifs for the launch, air currents, and the final landing."""

from math import cos, sin

from ink import (
    DARK,
    GOLD,
    ICE,
    alpha,
    at,
    circ,
    cog,
    colors,
    curve,
    glow,
    grad,
    line,
    oval,
    path,
    poly,
    sat,
    smooth,
    star,
    stroke,
)


def token(c, n, x, y, k, a, t):
    """A prop that can be seen at the launch and again in the victory wreath."""
    if k < 0.03:
        return
    at(c, x, y, k, a)
    v, z, w, d, r = colors(n)
    if n == 31:
        glow(c, 0, 0, 21, v, 0.44)
        star(c, 0, 0, 13, GOLD, 22)
        star(c, 0, 0, 8, ICE, -23)
        line(c, -13, 0, 13, 0, ICE, 0.8)
    elif n == 32:
        poly(c, [(-10, 0), (0, -10), (10, 0), (0, 10)], 0xFF06211B)
        poly(c, [(-10, 0), (0, -10), (10, 0), (0, 10)], ICE, 1.8)
        for i in (-1, 1):
            line(c, i * 8, -10, i * 13, -5, v, 1)
        circ(c, 0, 0, 3, ICE)
    elif n == 33:
        # Red paper lanterns with a swinging tassel.
        glow(c, 0, 0, 25, r, 0.45)
        oval(c, 0, 0, 11, 10, z)
        oval(c, 0, 0, 11, 10, GOLD, 1.3)
        oval(c, 0, 0, 6, 10, GOLD, 1)
        line(c, 0, -10, 0, 10, w, 1.6)
        for y0 in (-10, 10):
            line(c, -5, y0, 5, y0, GOLD, 2.5)
        line(c, 0, 11, 3 * sin(t * 7 + x), 18, GOLD, 1.4)
    elif n == 34:
        for i in range(6):
            c.rotate(60)
            line(c, 0, 0, 0, -13, 0xFF528EBB, 3.2)
            line(c, 0, 0, 0, -13, ICE, 1.7)
            stroke(c, [(-4, -10), (0, -6), (4, -10)], ICE, 2)
        circ(c, 0, 0, 3, w)
    elif n == 35:
        circ(c, 0, 0, 9, DARK)
        cog(c, 0, 0, 12, ICE, t * 41)
        circ(c, 0, 0, 4, ICE, 1)
    elif n == 36:
        poly(c, [(-12, -8), (13, -8), (9, 8), (-16, 8)], d)
        for i in range(3):
            for j in range(2):
                if (i + j) % 2:
                    continue
                l = -12 + 8 * i - 2 * j
                h = -8 + 8 * j
                poly(c, [(l, h), (l + 8, h), (l + 6, h + 8), (l - 2, h + 8)], w)
    elif n == 37:
        circ(c, 0, 0, 11, 0x70209AC8)
        circ(c, 0, 0, 11, v, 1.2)
        curve(c, -8, -2, -6, -8, -2, -8, ICE, 2)
        curve(c, 3, 8, 7, 7, 8, 3, r, 1.8)
        star(c, 4, -2, 4.5, w)
    elif n == 38:
        for side in (-1, 1):
            c.save()
            c.scale(side * (0.7 + 0.3 * cos(t * 11 + x * 0.036)), 1)
            path(c, "M0 1 Q-5 -16 -16 -13 Q-20 -4 -10 2 Q-15 11 -5 12Z", z)
            path(c, "M0 1 Q-5 -16 -16 -13 Q-20 -4 -10 2 Q-15 11 -5 12Z", d, 1.4)
            line(c, 0, 1, -14, -10, GOLD, 1)
            circ(c, -8, -6, 2.7, w)
            c.restore()
        line(c, 0, -4, 0, 7, d, 2.5)
    else:
        circ(c, 0, 0, 10, d)
        circ(c, 0, 0, 10, v, 1)
        star(c, 0, 0, 15, v)
        star(c, 0, 0, 9, ICE, 45)
        circ(c, 0, 0, 3, z)
    c.restore()


def ignition(c, n, x, y, t, dt, j):
    """Actuate six runway beacons, then displace the air on both sides."""
    if dt < -0.68 or dt > 1.4:
        return
    v, _z, w, _d, r = colors(n)
    power = smooth(-0.63, -0.04, dt) * (1 - smooth(0.12, 1.37, dt))
    for side in (-1, 1):
        for i in range(3):
            u = smooth(-0.62, -0.36, dt + i * 0.11)
            if not u:
                continue
            xx = x + side * (42 + 12 * i)
            line(c, xx - 3 * u, y + 9, xx + 3 * u, y + 9, alpha(w, power), 2.8)
            glow(c, xx, y + 9, 15, v, power * u * 0.68)
    if dt < 0:
        for i in (-1, 1):
            curve(
                c,
                x + i * 70,
                y - 5,
                x + i * 46,
                y - 19 * power,
                x + i * 12,
                y - 12,
                alpha(v, power * 0.86),
                1.6,
            )
        return
    u = sat(dt / 1.4)
    lift = 1 - (1 - u) ** 3
    for s in (-1, 1):
        for i in range(4):
            f = sat((dt - 0.032 * i) / 1.23)
            if not 0 < f < 1:
                continue
            dx = s * (21 + (61 + 11 * i) * (1 - (1 - f) ** 3))
            dy = -8 - (35 + 10 * (3 - i)) * 4 * f * (1 - f)
            if n in (33, 34, 37, 38):
                dy -= f * 85
            bend = sin(9 * f + i)
            k = sin(f * 3.14159) ** 0.5 * (0.37 + 0.11 * i)
            token(c, n, x + dx + 5 * bend, y + dy, k, 19 * bend if n in (33, 38) else 240 * s * f, t)
    rx = 23 + 112 * lift
    for i in range(2):
        oval(
            c,
            x,
            y + 6,
            rx * (1 - 0.15 * i),
            5 + lift * 12,
            alpha(w if i else v, power * 0.65),
            2 - i * 0.6,
        )
    if n == 31:
        for s in (-1, 1):
            for i in range(6):
                puff = dt - 0.044 * i
                if puff <= 0:
                    continue
                a = sat(puff / 1.1)
                b = x + s * (17 + 90 * a + 8 * sin(i))
                h = y - 53 * a * (0.6 + 0.45 * cos(i))
                glow(c, b, h, 16 + 27 * a, r, 0.8 * (1 - a))
                oval(c, b, h, 9 + 14 * a, 7 + 13 * a, alpha(w, 0.34 * (1 - a)))


def slipstream(c, n, x, y, k, rot, t, q):
    """Local moving parts in the flight frame, in vehicle units."""
    if k < 0.1:
        return
    v, z, w, _d, _r = colors(n)
    at(c, x, y, k, rot)
    if n == 31:
        for side in (-1, 1):
            h = 36 + 7 * sin(t * 39 + side)
            if k > 1.08:
                a = 29 * side
                poly(c, [(a - 7, -3), (a + 7, -3), (a, h)], grad(a, -3, a, h, w, v, 0x00FF6735))
                glow(c, a, 6, 19, v, 0.5)
            for j in range(3):
                f = (t * 2.8 + j / 3) % 1
                line(
                    c,
                    side * (6 + 12 * f),
                    11 + 74 * f,
                    side * (9 + 12 * f),
                    19 + 74 * f,
                    alpha(v, 1 - f),
                    1.8,
                )
    elif n == 32:
        for side in (-1, 1):
            for i in range(3):
                f = (t * 2.4 + i / 3) % 1
                oval(
                    c,
                    side * 57,
                    -66 + 64 * f,
                    22 + 9 * f,
                    4 + f * 2,
                    alpha(ICE, 0.7 * (1 - f)),
                    1.7,
                )
        for x0 in (-1, 1):
            for y0 in (-1, 1):
                xx, yy = 89 * x0, -48 + y0 * 58
                stroke(c, [(xx - 12 * x0, yy), (xx, yy), (xx, yy - 12 * y0)], ICE, 1.8)
    elif n == 33:
        for i in (-1, 1):
            y0 = -72 + 22 * i
            for j in (0, 1):
                p = [
                    (-53 - m * 7, y0 + 11 * sin(m * 0.56 - 8 * t + i) + m * 0.9 * i + j * 2)
                    for m in range(13)
                ]
                stroke(c, p, z if not j else GOLD, 4 if not j else 1.3)
            star(c, *p[-1], 6, w, t * 35)
    elif n == 34:
        for side in (-1, 1):
            for i in range(3):
                f = (t * 0.84 + i / 3) % 1
                token(
                    c,
                    n,
                    side * (55 + 8 * sin(t * 5 + i)),
                    -130 + 135 * f,
                    0.78 * sin(3.14159 * f),
                    t * 46 + 60 * i,
                    t,
                )
        glow(c, 0, -41, 39, v, 0.42 + 0.25 * sin(22 * t))
    elif n == 35:
        for i in range(6):
            f = (t * 1.2 + i / 6) % 1
            oval(
                c,
                -50 - f * 58,
                -16 - f * 30 + sin(t * 7 + i) * 5,
                4 + f * 11,
                4 + f * 9,
                alpha(ICE, 1 - f),
                1.3,
            )
        cog(c, -21, -23, 8, w, t * 138)
    elif n == 36:
        for j, col in enumerate((z, w, v)):
            yy = -54 - 7 * j
            p = [(-70 - u * 8, yy + 4 * sin(6 * t - u * 0.38) + u * (1 - j) * 0.36) for u in range(17)]
            stroke(c, p, alpha(col, 0.92), 3.8)
    elif n == 37:
        for i in (-1, 1):
            for j in range(5):
                f = (t * 1.35 + j * 0.2) % 1
                a = -48 - f * 63
                b = -64 + i * (34 + 13 * sin(5 * t - f * 6)) - 35 * f
                circ(c, a, b, 3 + f * 5, alpha(v, 1 - f), 1.2)
                circ(c, a - 2, b - 2, 1.4, alpha(w, 1 - f))
    elif n == 38:
        for i in (-1, 1):
            token(
                c,
                n,
                65 * i + 13 * sin(t * 5 + i),
                -121 + 33 * cos(t * 4 + i),
                0.94,
                27 * sin(t * 4 + i),
                t,
            )
    else:
        poly(
            c,
            [(61, -66), (149, -92), (149, -25), (61, -50)],
            grad(61, 0, 149, 0, alpha(w, 0.66), alpha(v, 0)),
        )
        for i in range(6):
            f = (t * 1.2 + i / 6) % 1
            star(c, 26 - 62 * f, -115 - 33 * f - 8 * sin(8 * t + i), 8 * (1 - f), w, 100 * t)
    c.restore()


def wreath(c, n, x, y, r, t):
    """The last flight opens a mirrored pair of arcs in the upper sky."""
    _v, _z, w, d, _rim = colors(n)
    dt = t - 34.5
    u = smooth(0.02, 0.75, dt)
    for s in (-1, 1):
        trail = []
        for i in range(26):
            angle = (0.61 + 2.41 * i * u / 25) * s
            radius = r + 19 + 14 * u
            trail.append((x + radius * sin(angle), y - radius * cos(angle)))
        stroke(c, trail, alpha(d, 0.54 * u), 3.9)
        stroke(c, trail, alpha(GOLD if n != 32 else ICE, u), 1.4)
        for i in range(6):
            u1 = smooth(0.05 + 0.068 * i, 0.49 + 0.068 * i, dt)
            angle = (0.75 + i * 0.42 + 0.12 * (1 - u1)) * s
            distance = r + 16 + 17 * u1 + 2 * sin(t * 6 + i)
            xx = x + distance * sin(angle)
            yy = y - distance * cos(angle)
            token(c, n, xx, yy, (0.66 + 0.20 * (i % 2)) * u1, 13 * sin(i + t * 3), t)
    star(c, x, y + r + 33, u * 12, w, t * 32)
