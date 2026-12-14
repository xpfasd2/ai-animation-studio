"""Fourth flight. The fabric, risers and hands all share the rider's local coordinates."""

from math import cos, pi, sin

import skia as s

from ink import (
    GOLD,
    ICE,
    alpha,
    at,
    circ,
    cog,
    curve,
    fade,
    glow,
    grad,
    line,
    mix,
    oval,
    paint,
    path,
    smooth,
    star,
    stroke,
)

# Outline, seam, two fabric dyes, half-span, rise, scallop.
CLOTH = (
    (0xFF19283D, ICE, 0xFFE93B48, ICE, 93, 49, 8),
    (0xFF001D1C, 0xFF86FFAE, 0xFF0B7654, 0xFF074437, 109, 45, 2),
    (0xFF5A112B, 0xFFFFD876, 0xFFD01D26, 0xFFF65929, 99, 45, 8),
    (0xFF245776, ICE, 0xFFFF91A4, 0xFF8AE8FE, 93, 56, 17),
    (0xFF362025, 0xFFFFDA9D, 0xFF985121, 0xFFE0984E, 102, 42, -7),
    (0xFF082F48, 0xFFFFEABC, 0xFFF23822, 0xFFFFE6A5, 109, 40, 3),
    (0xFF0F2762, 0xFFB7FFF4, 0xFF567BFE, 0xFF38D7EF, 98, 50, 11),
    (0xFF102F38, 0xFFFFDB82, 0xFF158775, 0xFF82C388, 105, 48, 15),
    (0xFF180F3C, 0xFFFFCD68, 0xFF4930A6, 0xFF151554, 106, 55, 5),
)


def profile(n, x):
    u = abs(x)
    if n in (32, 36):
        return 0.65 * u, 1 - 0.23 * u
    if n == 38:
        return 0.44 + 0.15 * u - 0.65 * sin(2.5 * u), 1 - 0.64 * u**2
    if n == 39:
        return 0.57 * u**2, 1.18 - 0.61 * u**2
    return 1 - max(0, 1 - u * u) ** 0.5, 1 - 0.16 * (1 - u * u)


def silk(c, n, u, span, rise, rings):
    ink, light, a, b, _, _, scallop = CLOTH[n - 31]
    if n in (32, 37):
        glow(c, 0, -17, 98, light, 0.28)
    # Each rib ends at a physical line attachment.
    for i, ((x, y), (xx, yy)) in enumerate(zip(rings, rings[1:])):
        mid = (x + xx) / 2
        col = a if i % 2 else b
        if n == 34:
            col = (0xFF91E8F2, 0xFFF7BBFF, 0xFFFFA99B, 0xFFFFDB7F)[i if i < 4 else 6 - i]
        p = s.Path()
        p.moveTo(x, y)
        for j in range(11):
            px = mix(x, xx, j / 10)
            px *= 0.57 if n == 33 else 1
            top = profile(n, px / span)[0]
            p.lineTo(px, rise * (top - 1))
        p.lineTo(xx, yy)
        p.quadTo(mid, (y + yy) / 2 + scallop, x, y)
        p.close()
        fold = (0.98, 0.84) if n == 34 else (0.82, 0.55)
        fill = grad(mid, -rise, mid, 4, col, fade(col, fold[0]), fade(col, fold[1]))
        c.drawPath(p, paint(fill))
        if n not in (32, 35, 36):
            # Light travels across the bowed fabric as the sail rocks.
            c.save()
            c.clipPath(p)
            length = xx - x
            highlight = mid + length * 0.23 * sin(7 * u + 2 * mid / span)
            band = grad(highlight - 0.29 * length, 0, highlight + 0.32 * length, 0,
                        alpha(light, 0), alpha(light, 0.33), alpha(light, 0))
            c.drawPath(p, paint(band))
            c.restore()
        c.drawPath(p, paint(ink, 3.4))
        c.drawPath(p, paint(light, 1.2))
        if n in (32, 35):
            c.save()
            c.clipPath(p)
            for j in range(-6, 9):
                dx = mid + 4 * j
                line(c, dx, -rise, dx + 24, 2, alpha(light, 0.52), 0.84)
            c.restore()
        if n == 39:
            star(c, mid, (y + yy) / 2 - 11, 3 + cos(i + 13 * u), light, 45)
    for side in (-1, 1):
        c.save()
        c.scale(side, 1)
        if n == 32:
            stroke(c, [(32, -21), (44, -26), (58, -18)], light, 2.1)
            circ(c, 59, -18, 2.2, light)
        if n == 33:
            for j in range(3):
                curve(c, 23 + j * 11, -19, 30 + j * 11, -6, 37 + j * 11, -18, light, 1.7)
            dx = span - 4 * sin(13 * u)
            line(c, span, 0, dx, 14, light, 1.5)
            oval(c, dx, 17, 5, 7, a)
            oval(c, dx, 17, 5, 7, light, 1.4)
            line(c, dx, 24, dx - 4 * sin(13 * u), 31, light, 1.6)
        if n == 34:
            for j in range(3):
                star(c, 24 + j * 16, -24 + j * 5, 5, light, 15 + 18 * u)
        if n == 35:
            cog(c, 32, -19, 11, ink, 40 * u)
            cog(c, 32, -19, 9, light, 40 * u)
        if n == 36:
            for d in (0, 16):
                stroke(c, [(31 + d, -25 + d * 0.2), (43 + d, -17), (32 + d, -11)], ink, 4)
        if n == 37:
            for j in range(3):
                x = span - j * 13
                sway = 11 * sin(12 * u - j)
                curve(c, x, -3, x + sway, 21, x - sway, 29 + j * 5, light, 1.5)
                circ(c, x - sway, 29 + j * 5, 2, light)
        if n == 38:
            at(c, 64, -27, 1, -25)
            oval(c, 0, 0, 15, 9, ink)
            oval(c, 0, 0, 15, 9, light, 1.6)
            oval(c, 1, 0, 8, 6, 0xFFFF8863)
            circ(c, 3, -2, 2.3, ICE)
            c.restore()
        c.restore()
    y = -rise * (0.43 if n == 38 else 0.54)
    circ(c, 0, y, 13, ink)
    circ(c, 0, y, 12, light, 1.2)
    if n == 31:
        path(c, "M0 -36 L3 -29 L11 -29 L5 -24 L7 -16 L0 -21 "
                "L-7 -16 L-5 -24 L-11 -29 L-3 -29 Z", GOLD)
    elif n == 32:
        for r in (4, 8):
            circ(c, 0, y, r, light, 1)
        line(c, 0, y, 9 * sin(11 * u), y + 9 * cos(11 * u), light, 2)
    elif n == 36:
        circ(c, 0, y, 9, light)
        circ(c, 0, y, 5, a)
    elif n == 39:
        at(c, 0, y, 1, -30 + 34 * u)
        oval(c, 0, 0, 19, 5, light, 1.25)
        circ(c, 0, 0, 6, light)
        c.restore()
    else:
        star(c, 0, y, 10, light, 18 * sin(6 * u))


def deploy(c, n, u, shoulder, right, left, release=0):
    if u < 0.055:
        return
    ink, light, _, _, span, rise, _ = CLOTH[n - 31]
    inflation = smooth(0.07, 0.39, u)
    lift = smooth(0.055, 0.32, u)
    billow = sin(14 * (u - 0.31)) * (1 - smooth(0.38, 0.78, u)) * inflation
    fall = release**2
    sx = (0.06 + 0.94 * inflation + 0.13 * billow) * (1 - 0.82 * fall)
    sy = (0.16 + 0.84 * lift - 0.1 * billow) * (1 - 0.64 * release)
    dx = shoulder[0] + (19 * sin(6 * u - 2) - 12 * (1 - inflation)) - 365 * fall
    dy = shoulder[1] - 112 * lift - 8 * billow + 105 * fall
    angle = (11 * sin(7 * u - 1) - 57 * release) * pi / 180
    rings = []
    for i in range(8):
        x = sin(pi * (i / 7 - 0.5))
        y = rise * (profile(n, x)[1] - 1)
        rings.append((span * x, y))
    for j in (0, 2, 5, 7):
        handle = left if j < 4 else right
        x, y = rings[j]
        px = dx + x * sx * cos(angle) - y * sy * sin(angle)
        py = dy + x * sx * sin(angle) + y * sy * cos(angle)
        gx = handle[0] - 287 * fall
        gy = handle[1] + 54 * fall
        slack = 24 * (1 - inflation) + 42 * release
        for col, width in ((ink, 3.3), (light, 1.45)):
            curve(c, gx, gy, (gx + px) / 2 + slack, (gy + py) / 2 + slack, px, py, col, width)
    for x, y in (left, right):
        gx, gy = x - 287 * fall, y + 54 * fall - 2.5
        circ(c, gx, gy, 6.1, ink)
        circ(c, gx, gy, 5.8, light, 1.8)
    at(c, dx, dy, 1, angle * 180 / pi)
    c.scale(sx, sy)
    silk(c, n, u, span, rise, rings)
    c.restore()


def release(c, n, t, x, y):
    # The loose canopy spills left, keeping the knees and boots visible.
    if t >= 15.72:
        return
    at(c, x, y)
    deploy(c, n, 1, (-2.4, -99.4), (30.6, -121.4), (-35.4, -121.4), (t - 15.18) / 0.54)
    c.restore()
