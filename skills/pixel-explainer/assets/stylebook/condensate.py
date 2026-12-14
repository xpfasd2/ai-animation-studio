"""Condensation in lens coordinates. Time starts at the cut to the glasses.

Each nucleus has a fixed address. Clear only the mist swept by the moving
drop, leaving the original moving eyes, printed paper or scenery underneath.
"""
from functools import lru_cache
from math import cos, exp, sin, sqrt, tau
from random import Random

import skia as sk
from PIL import Image

if __package__:
    from .refine_first import _ink, _smooth, alpha, arc, oval, poly, star
else:
    from refine_first import _ink, _smooth, alpha, arc, oval, poly, star


# Condensate, body, edge and caustic, in plate order. The LCD plate is drawn
# in its original four colors at display resolution in art_j.
GLASS = (
    None,
    (0xDAFFF5, 0x1CCBF9, 0x18142E, 0xFFEE50),
    (0xDFEEDB, 0x8FC8BC, 0x164B51, 0xF6FFE1),
    (0xB8D9D2, 0x5CA197, 0x14443C, 0xFCE89C),
    (0xAFE4FC, 0x277FE0, 0x132969, 0xFFF886),
    (0xB2DCFD, 0x7356FB, 0x381469, 0x72FFF9),
    (0xFAF8F0, 0x124CD5, 0x124CD5, 0xFF532D),
    (0xCCEEDF, 0x59BABB, 0x582737, 0xFFD073),
    (0xC4E9FF, 0x4BB8F5, 0x274586, 0xFFEEE5),
    (0xCCDFF1, 0x507CAE, 0x461D46, 0xFFD399),
    (0xC8E3CD, 0x86B99E, 0x263F33, 0xFFEEAD),
    (0xDFDEDC, 0x838480, 0x171A1B, 0xFDEDE1),
    (0xC4F8F7, 0x1EACC7, 0x033769, 0x43FFE2),
    (0xFCE4BD, 0x46C0CA, 0x572739, 0xFFD256),
    (0xD8EADD, 0x18A6BD, 0x171431, 0xFFCC7C),
    (0xBAD9E5, 0x4C92C6, 0x0F3064, 0xFBCE8A),
    (0xF1EBCF, 0x74A4B6, 0x203C50, 0xFFFCDF),
    (0xDFEFD1, 0x4CCAD1, 0x311D2C, 0xFBD251),
    (0xB8DFC6, 0x00A9AC, 0x243345, 0xFFC357),
    (0xCCF8FC, 0x64B6E1, 0x3C538A, 0xFAFFF1),
    (0xA2F6D5, 0xF458A3, 0x3E1762, 0xFFEA4D),
    (0xF3E9BF, 0x6EAB95, 0x672725, 0xFFCC5C),
    (0xDBF7FB, 0x498FE0, 0x142C6B, 0xECFFFF),
    (0xF0EABF, 0x009283, 0x463637, 0xFFCB81),
    None,
    (0xD1F0F7, 0x348BEB, 0x181B59, 0x27F6FF),
    (0xC2E7E3, 0x36B6BD, 0x163651, 0xFBE384),
    (0xCCEAFF, 0x6995E3, 0x24356A, 0xAAFFFF),
    (0xAEF4F6, 0xD94689, 0x211533, 0xFCFF5C),
    (0xB6B6B6, 0x787878, 0x161616, 0xE6E6E6),
    (0xC3FAEB, 0x34C7CB, 0x302F68, 0xB9FF70),
)


@lru_cache(60)
def _sites(n, side):
    rng = Random(n * 101 + side)
    sites = []
    # An irregular, partly packed field with a little breathing room between beads.
    count = 92 if n in (6, 21, 23, 27) else 196
    for i in range(count):
        a, d = i * 2.399963, 94 * sqrt((i + 0.5) / count)
        x, y = d * cos(a) + rng.uniform(-3, 3), d * sin(a) + rng.uniform(-3, 3)
        r = (1.2 + 3.3 * rng.random() ** 2) * (1.28 if count < 100 else 1)
        # Humid air reaches the inside lower edge before the upper outside edge.
        start = 0.77 - y * 0.004 + side * x * 0.0018 + rng.uniform(-0.21, 0.52)
        sites.append((x, y, r, start))
    return sites


def _flake(c, n, x, y, r, edge, light):
    if r < 0.28:
        return
    if n == 6:
        c.drawCircle(x, y, r, _ink(alpha(edge, 0.94)))
    elif n in (14, 27):
        poly(c, [(x - r, y), (x, y - r), (x + r, y), (x, y + r)], alpha(edge, 0.56))
        poly(c, [(x - r, y), (x, y - r), (x, y + r)], light)
    elif n in (3, 15):
        c.drawLine(x - 0.6 * r, y + r, x + 0.6 * r, y - r, _ink(alpha(edge, 0.5), 1.45))
        c.drawLine(x, y + r, x + r, y - r, _ink(light, 1.35))
    else:
        c.drawCircle(x, y, r, _ink(alpha(edge, 0.42)))
        c.drawCircle(x, y - r * 0.21, r * 0.78, _ink(light))
        if r > 3.1:
            c.drawCircle(x - 0.28 * r, y - 0.53 * r, 0.24 * r, _ink(0xFFFFFFFF))


def _drop(c, n, x, y, r, stretch, t):
    if r < 0.8:
        return
    _, color, edge, caustic = GLASS[n]
    color, edge, caustic = (alpha(k, 1) for k in (color, edge, caustic))
    c.save()
    c.translate(x, y)
    c.scale(r / 22 / stretch, r / 22 * stretch)
    width = 4.4 if n in (1, 7, 17, 20, 21, 26, 28) else 2
    if n == 6:
        c.drawCircle(0, 0, 22, _ink(color))
        c.drawCircle(-6, -7, 6, _ink(0xFFFDF9ED))
    elif n in (14, 27):
        points = [(22 * cos(i * tau / 8), 22 * sin(i * tau / 8)) for i in range(8)]
        for i in range(8):
            tint = (color, caustic, color, edge, color, 0xFFFFFFFF, caustic, color)[i]
            poly(c, [points[i], points[i - 1], (-4, -7)], tint)
        c.drawPath(sk.Path().addPoly(points, True), _ink(edge, width))
    else:
        oval(c, 0, 3, 22, 22, alpha(edge, 0.24))
        c.drawCircle(0, 0, 22, _ink(color))
        c.drawCircle(0, 0, 22, _ink(edge, width))
        arc(c, 0, 0, 16, 16, 28, 85, caustic, 4)
        if n in (2, 3, 10, 11, 13, 16, 29):
            for i in range(4):
                arc(c, 0, 0, 12 + 2 * i, 12 + 2 * i, 100 + i * 9, 42 - 4 * i, edge, 0.88)
        elif n == 15:
            for i in range(12):
                arc(c, 0, 0, 18, 18, i * 30, 17, caustic, 1.4)
        elif n in (9, 19):
            oval(c, 3, 9, 10, 6, alpha(caustic, 0.57))
            oval(c, -2, -8, 16, 11, 0x4DFFFFFF)
        elif n in (5, 12, 25, 30):
            arc(c, 0, 0, 21, 21, 304, 88, caustic, 2.3)
            arc(c, 0, 0, 23, 23, 312, 72, alpha(caustic, 0.41), 4)
        elif n in (4, 7, 18, 21, 22, 23):
            arc(c, 0, 0, 17, 17, 188, 126, caustic, 1.5)
            for j in (-1, 0, 1):
                oval(c, 10, j * 4, 1.3, 1.3, edge)
        a = 1.55 * sin(t * 4.5)
        oval(c, -7 + a, -9, 5.3, 4.8, 0xFFFFFFFF)
        oval(c, -13 + a, 0, 2, 2.4, 0xFFFFFFFF)
    c.restore()


def condensate(c, n, side, x, y, radius, seconds):
    """A pair grows, contacts, recoils, then drains along a slightly bent track."""
    haze, color, edge, _ = GLASS[n]
    t = seconds - (0.31 if side < 0 else 0)
    f = _smooth((t - 0.19) / 1.78)
    if not f:
        return
    c.save()
    c.translate(x, y)
    c.scale(radius / 100, radius / 100)
    bounds = sk.Rect.MakeXYWH(-100, -100, 200, 200)
    if n == 26:
        c.clipRRect(sk.RRect.MakeRectXY(bounds, 52, 59), True)
    elif n == 27:
        rim = [(100 * cos(j * tau / 10), 100 * sin(j * tau / 10)) for j in range(10)]
        c.clipPath(sk.Path().addPoly(rim, True), True)
    else:
        c.clipPath(sk.Path.Circle(0, 0, 100), True)
    # The joining drops first touch at about 25 s. The lens on the viewer's
    # left retains a smaller, pinned bead for a simultaneous fog comparison.
    large = side > 0
    scale = 1.0 if large else 0.72
    growth = _smooth((t - 0.85) / 1.18)
    join = _smooth((t - 2.01) / 0.24)
    fall = _smooth((t - 2.35) / 0.96) if large else _smooth((t - 2.61) / 0.42) * 0.19
    x0 = 4 if large else -19
    y0 = -33 if large else -22
    def track(u):
        return x0 + (8 + 2 * cos(n)) * sin(u * 3.8) - 9 * u, y0 + 101 * u

    cx, cy = track(fall)
    c.save()
    if fall > 0:
        # Excise a path from the fog only. No eye artwork is copied into it.
        left, right = [], []
        for j in range(17):
            u = fall * j / 16
            a, b = track(u)
            w = scale * (12 + 6 * u + 1.2 * sin(11 * u))
            left.append((a - w, b))
            right.append((a + w, b))
        cut = sk.Path().addPoly(left + right[::-1], False)
        cut.cubicTo(x0 + 12 * scale, y0 - 17 * scale, x0 - 12 * scale, y0 - 17 * scale,
                    x0 - 12 * scale, y0).close()
        c.clipPath(cut, sk.ClipOp.kDifference, True)
    # Soft, rising front. The source lens and its transparent tint remain visible.
    p = sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeLinear(
        [(0, 118 - 278 * f), (0, 252 - 278 * f)],
        [alpha(haze, f * 0.55), alpha(haze, f * 0.91)],
    ))
    c.drawRect(bounds, p)
    light = 0xD8FFFFFF if n not in (15, 21, 23) else 0xE5FFF4CE
    for a, b, r, when in _sites(n, side):
        size = r * _smooth((t - when) / 0.57)
        _flake(c, n, a, b, size, edge, light)
    c.restore()
    if fall > 0:
        c.drawPath(cut, _ink(alpha(color, 0.12)))
        c.drawPath(sk.Path().addPoly(left, False), _ink(0x8AFFFFFF, 2.2 * scale))
        c.drawPath(sk.Path().addPoly(right, False), _ink(alpha(edge, 0.42), 1.5 * scale))
        # Minute drops left at pinned points on the edge of the cleared path.
        for j in range(6):
            u = 0.12 * j
            a, b = track(u)
            sign = 1 if j % 2 else -1
            a += sign * scale * (13 + 6 * u + 1.2 * sin(11 * u))
            r = (3.4 - 0.3 * j) * _smooth((fall - u - 0.12) * 14)
            _flake(c, n, a, b, r, edge, light)
    if join < 1:
        sep = scale * (1 - join)
        for i in (-1, 1):
            size = 17 if i < 0 else 14
            _drop(c, n, cx + i * 15 * sep, cy + i * 5 * sep,
                  scale * (size * growth + (22 - size) * join), 1, t)
    else:
        elapsed = max(0, t - 2.25)
        stretch = 1 + 0.12 * sin(fall * 3.14) + 0.11 * sin(elapsed * 22) * exp(-6 * elapsed)
        _drop(c, n, cx, cy, scale * (22 + 2 * fall), stretch, t)
        flare = max(0, 1 - abs(t - (3.37 if large else 2.34)) * 4)
        star(c, cx + 15 * scale, cy - 15 * scale, 16 * scale * flare, 0xFFFFFFFF)
    c.restore()


def fog_layer(n, side, radius, seconds):
    """Pillow plates use the same local motion at their working resolution."""
    width = 4 * radius
    surface = sk.Surface(width, width)
    c = surface.getCanvas()
    c.clear(sk.ColorTRANSPARENT)
    condensate(c, n, side, width / 2, width / 2, width / 2, seconds)
    return Image.fromarray(surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType))
