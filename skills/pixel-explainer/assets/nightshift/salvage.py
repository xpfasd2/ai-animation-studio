"""A single fitting survives trial two. Track it from the hull to the palm and back."""

from math import cos, pi, sin, tau

from ink import (
    DARK, GOLD, ICE, alpha, at, circ, cog, colors, curve, glow, grad,
    line, mix, oval, path, rect, sat, smooth, star,
)

BREAK, CATCH, THROW, SEAT = 5.52, 6.56, 7.18, 7.60

# Hull-space sockets, resting scale, and direction/number of free revolutions.
MOUNTS = (
    (0, -108, .72, 2),       # polished hatch
    (-57, -74, 1.29, -3),    # impeller
    (-10, -75, 1.13, 1),     # silk scale
    (0, -81, .90, -1),       # snowflake pin
    (10, -81, 1.09, 2),      # governor
    (75, -54, 1.22, -3),     # airscrew
    (-3, -60, 1.01, -1),     # luminous pearl
    (0, -106, 1.04, 1),      # blossom
    (-49, -19, .96, 2),      # driving wheel
)


def fitting(c, n):
    v, z, w, d, r = colors(n)
    if n == 31:
        circ(c, 0, 0, 21, DARK)
        circ(c, 0, 0, 19, grad(-9, -15, 8, 18, ICE, r, d, ICE))
        circ(c, 0, 0, 14, d)
        circ(c, 0, 0, 11, grad(-6, -8, 5, 8, ICE, 0xFF489BE3, 0xFF15367A))
        oval(c, -3, -5, 5, 2, ICE)
        for i in range(8):
            circ(c, 16, 0, 1.6, z if i == 0 else DARK)
            c.rotate(45)
    elif n == 32:
        circ(c, 0, 0, 20, DARK)
        circ(c, 0, 0, 20, v, 2)
        for _ in range(3):
            path(c, "M0 -2 Q-11 -17 4 -17 Q14 -15 9 -12 Q1 -9 2 1Z", w)
            c.rotate(120)
        circ(c, 0, 0, 4, v)
        circ(c, 0, 0, 2, d)
    elif n == 33:
        scale = "M-20 -8 Q0 -24 20 -8 Q18 13 0 21 Q-18 13 -20 -8Z"
        path(c, scale, grad(0, -14, 0, 19, v, z, d))
        path(c, scale, v, 2.5)
        for h in (0, 6, 12):
            curve(c, -16 + h / 2, -8 + h, 0, 9 + h, 16 - h / 2, -8 + h, v, 1.8)
        star(c, 0, -7, 6, ICE)
    elif n == 34:
        for _ in range(6):
            for col, width in ((d, 6), (w, 3)):
                line(c, 0, 0, 0, -20, col, width)
                for side in (-1, 1):
                    line(c, 0, -9, 5 * side, -14, col, width)
            circ(c, 0, -20, 2.6, v)
            c.rotate(60)
        circ(c, 0, 0, 6, w)
        circ(c, 0, 0, 4, z)
    elif n == 35:
        circ(c, 0, 0, 18, d)
        cog(c, 0, 0, 21, v)
        circ(c, 0, 0, 12, w, 1.5)
        circ(c, 0, 0, 6, d)
        line(c, -3, -2, 3, 2, w, 2.4)
    elif n == 36:
        for _ in range(2):
            blade = "M-2 0 Q-12 -18 -5 -23 Q2 -26 4 -20 L2 0Z"
            path(c, blade, w)
            path(c, blade, d, 1.8)
            line(c, -5, -18, 1, -18, z, 5)
            c.rotate(180)
        circ(c, 0, 0, 7, d)
        circ(c, 0, 0, 5, z)
        circ(c, -2, -2, 2, w)
    elif n == 37:
        circ(c, 0, 0, 16, grad(-8, -12, 9, 14, w, v, r, z, d))
        circ(c, 0, 0, 17, v, 2)
        oval(c, 0, 0, 24, 7, w, 1.8)
        circ(c, -21, -3, 3, v)
        circ(c, -5, -7, 4, w)
        curve(c, 3, 13, 13, 9, 13, 0, v, 2)
    elif n == 38:
        leaf = "M0 3 Q-14 -11 0 -22 Q14 -11 0 3Z"
        for _ in range(5):
            path(c, leaf, grad(0, 0, 0, -20, d, z, w))
            path(c, leaf, v, 1.3)
            line(c, 0, 0, 0, -13, w, 1.2)
            c.rotate(72)
        circ(c, 0, 0, 5, GOLD)
        circ(c, 0, 0, 2, d)
    else:
        circ(c, 0, 0, 21, d)
        circ(c, 0, 0, 20, v, 2)
        circ(c, 0, 0, 16, r, 1.7)
        for _ in range(8):
            line(c, 0, 0, 16, 0, v, 2.2)
            c.rotate(45)
        star(c, 0, 0, 14, w)
        circ(c, 10, 0, 4, z)
        circ(c, 10, 0, 2, w)


def arc(c, start, end, u, bow, height, color):
    def point(f):
        bend = 4 * f * (1 - f)
        return mix(start[0], end[0], f) + bow * bend, mix(start[1], end[1], f) - height * bend

    x, y = point(u)
    for i in range(7):
        a = max(0, u - .021 * i)
        b = max(0, a - .021)
        line(c, *point(a), *point(b), alpha(color, .65 - .09 * i), 4.5 - i * .5)
        if i % 2:
            px, py = point(a)
            star(c, px + 9 * sin(i * 2), py - 8, 5 - i * .55, color, 90 * u)
    return x, y


def lock(c, n, x, y, u):
    """Follow the fastener as the transfer of force reaches the new craft."""
    if u >= 1:
        return
    v, z, w, d, r = colors(n)
    p = 1 - (1 - u) ** 2
    at(c, x, y)
    for i in range(8):
        at(c, 0, 0, 1, 45 * i)
        a = 14 + (48 if i % 2 else 35) * p
        if n == 31:  # individual welds
            line(c, a, 0, a + 13 * (1 - p), 0, alpha(v, 1 - u), 2.8)
            star(c, a, 0, 8 * (1 - u), w)
        elif n == 32:  # rotating radar sectors
            c.rotate(80 * p)
            line(c, a, -5, a, 5, alpha(v, 1 - u), 4)
        elif n == 33:
            at(c, a, 0, 1 - u, 125 * p)
            oval(c, 0, 0, 4, 8, z)
            oval(c, 0, 0, 4, 8, v, 1.6)
            c.restore()
        elif n == 34:
            star(c, a, 0, 10 * (1 - u), d, 90 * p)
            star(c, a, 0, 8 * (1 - u), w, 90 * p)
        elif n == 35:
            line(c, a - 9, 0, a + 9, 0, alpha(d, 1 - u), 3)
            line(c, a - 1, 4, a + 12, 4, alpha(d, 1 - u), 1.5)
        elif n == 36:  # rally checks
            c.rotate(-60 * p)
            rect(c, a, -4, 8, 8, alpha(z if i % 2 else w, 1 - u))
        elif n == 37:
            circ(c, a, 0, 3 + 4 * p, alpha(v, 1 - u), 1.8)
            circ(c, a - 1, -2, 1.5, alpha(w, 1 - u))
        elif n == 38:
            at(c, a, 0, 1 - u, 60 * p)
            oval(c, 0, 0, 10, 4, z if i % 2 else r)
            line(c, -8, 0, 6, 0, w, 1)
            c.restore()
        else:
            c.rotate(35 * p)
            star(c, a, 0, 11 * (1 - u), w if i % 2 else v)
        c.restore()
    c.restore()


def draw(c, n, t, x, y, rot, k, palm):
    v, z, w, _d, _r = colors(n)
    sx, sy, size, turns = MOUNTS[n - 31]
    a = rot * pi / 180
    sx, sy = x + k * (sx * cos(a) - sy * sin(a)), y + k * (sx * sin(a) + sy * cos(a))
    scale = k * size
    hue = z if n in (37, 38) else v
    flare = 0
    if t < BREAK:
        loose = smooth(5.15, BREAK, t)
        scale *= smooth(4.4, 4.68, t) * (1 + .42 * loose)
        rot += 16 * sin(t * 57) * loose
        flare = .6 * loose
    elif t < CATCH:
        u = (t - BREAK) / (CATCH - BREAK)
        # Intercept the approaching hand only at the very end of the arc.
        tx, ty = 251, 606
        if palm:
            follow = smooth(6.48, CATCH, t)
            tx = mix(tx, palm[0][0] - 14, follow)
            ty = mix(ty, palm[0][1] - 13, follow)
        sx, sy = arc(c, (sx, sy), (tx, ty), u, -99, 184, v)
        rot = mix(rot, 0, u) + 360 * turns * u
        scale = mix(scale * 1.42, 1.10, smooth(0, .23, u)) - .2 * smooth(.81, 1, u)
        flare = 1 - smooth(0, .24, u)
    elif t < THROW:
        sx, sy = palm[0][0] - 14, palm[0][1] - 13
        u = (t - CATCH) / (THROW - CATCH)
        rot = 22 * sin(tau * u)
        scale = .90 - .08 * sin(pi * sat(u * 4))
        flare = 1 - smooth(0, .30, u)
    elif t < SEAT:
        u = (t - THROW) / (SEAT - THROW)
        # Keep the launch point fixed after the fingers have let go.
        sx, sy = arc(c, (177, 581), (sx, sy), u, -17, 80, v)
        scale = mix(.90, scale, smooth(.46, 1, u))
        rot = -360 * (1 if turns > 0 else -1) * u
    else:
        u = sat((t - SEAT) / .36)
        rot += 18 * sin(tau * u) * (1 - u)
        scale *= (1 + .45 * sin(pi * u)) * (1 - smooth(8.10, 8.40, t))
        flare = 1 - u
        lock(c, n, sx, sy, u)
    if n in (32, 35, 36, 39):
        # Read the rotation again once the coupling takes the load.
        rpm = {32: -650, 35: 170, 36: -730, 39: 360}[n]
        rot += rpm * (min(t - BREAK, 0) + max(t - SEAT, 0))
    glow(c, sx, sy, 48 * scale + 24 * flare, hue, .36 + .58 * flare)
    if flare:
        circ(c, sx, sy, 21 * scale + 22 * (1 - flare), alpha(w, flare), 2)
    at(c, sx, sy, scale, rot)
    fitting(c, n)
    c.restore()
