"""Track one vapor molecule from the moving field into an illustrated close-up.

The moving subject is painted by the individual plates, in their original local
frame. The two curved strips beside it stay clear of the captions and the can.
"""

from contextlib import contextmanager
from math import cos, exp, pi, sin, tau
import skia as sk

if __package__:
    from .refine_first import _ink, _smooth, alpha, arc, oval, poly, star
else:
    from refine_first import _ink, _smooth, alpha, arc, oval, poly, star


def pickup(t):
    """Size, lateral offset, vertical offset and turn, in units of the focus radius."""
    # The outgoing shot starts to dissolve at 10 s. Let the old shot clear first.
    grab = _smooth((t - 10.21) / 0.74)
    back = _smooth((t - 13.38) / 0.69)
    settle = max(0, t - 10.95)
    impulse = sin(12 * settle) * exp(-5.4 * settle)
    z = 0.24 + 0.76 * grab + 0.071 * impulse - 0.59 * back
    dx = 0.44 * (1 - grab) - 0.42 * back
    dy = -0.42 * (1 - grab) - 0.16 * sin(grab * pi) - 0.08 * impulse + 0.13 * back
    turn = -29 * (1 - grab) + 21 * back + 5 * impulse
    return z, dx, dy, turn


def _gild(c, x, y, r, gold, shade):
    """A two-tone inlay on brass, ceramic, stone, or stained glass."""
    poly(c, [(x, y - r), (x + r * 0.6, y), (x, y + r), (x - r * 0.6, y)], shade)
    poly(c, [(x, y - r), (x + r * 0.6, y), (x - r * 0.6, y)], gold)


def _leaves(c, r, col, offset):
    # Paired strokes with a pointed root, separated by the vein.
    c.save()
    c.translate(r, 0)
    c.rotate(offset)
    for side in (-1, 1):
        p = sk.Path().moveTo(0, 1).quadTo(side * 13, -3, side * 11, -17)
        p.quadTo(side * 2, -10, 0, 1).close()
        c.drawPath(p, _ink(col))
    c.restore()


def _track(c, n, t, radius):
    # Only the two side sectors are used, even on the narrowest crop.
    phase = _smooth((t - 10.54) / 0.72) * _smooth((13.71 - t) / 0.48)
    if phase <= 0:
        return
    c.save()
    c.scale(radius / 100, radius / 100)
    p = (t - 11) * 2.5
    for sign in (-1, 1):
        c.save()
        c.scale(sign, sign)
        c.rotate(6 * sin(p + 0.4 * sign))
        sweep = 39 * phase
        if n == 1:
            # Offset black and white comic ink with a red flash in the fold.
            x = 103 + 4 * cos(2 * p)
            a = [
                (x - 5, -21),
                (x + 13, -34),
                (x + 5, -5),
                (x + 18, -10),
                (x - 5, 29),
                (x + 2, 2),
                (x - 9, 7),
            ]
            c.translate(x * (1 - phase), 0)
            c.scale(phase, phase)
            c.drawPath(sk.Path().addPoly(a, True), _ink(0xFF271834, 6))
            poly(c, a, 0xFFFF463C)
            c.drawLine(x + 6, -18, x, -3, _ink(0xFFFFEB91, 2.5))
        elif n in (2, 10, 16):
            # Dry brush strokes, a botanical cutting, and the broken woodcut wave.
            pigment = {2: 0x226B66, 10: 0x506B50, 16: 0x245873}[n]
            ink = alpha(pigment, 0.77 * phase)
            accent = alpha(0xC44D31 if n != 10 else 0xAD7831, phase)
            arc(c, 0, 0, 101, 99, -sweep, 1.86 * sweep, ink, 1.4)
            if n == 2:
                for k in range(3):
                    arc(
                        c,
                        0,
                        0,
                        105 + k * 2,
                        102 + k * 2,
                        -sweep + 4 * k,
                        sweep,
                        alpha(pigment, (0.6 - 0.16 * k) * phase),
                        2 - k * 0.44,
                    )
                for j in range(3):
                    c.rotate(8)
                    oval(c, 103, j, (5 - j) * phase, (4 - j) * phase, accent)
            elif n == 10:
                for j in range(3):
                    c.rotate(14)
                    _leaves(c, 101, ink, -20 + j * 7)
                    oval(c, 101, j - 12, 3, 4, accent)
            else:
                for j in range(4):
                    c.rotate(9)
                    a = phase * (1 + 0.38 * cos(3 * p - j))
                    arc(c, 0, 0, 91 + 6 * j, 96 + 5 * j, -34, 24 * a, ink, 3.1)
                    oval(c, 101, 11, 2.7 * a, 4.4 * a, accent)
        elif n in (3, 4, 11, 12, 18, 25, 26):
            # A travelling mark on each scale. The chalk and camera inks break
            # up into short dashes. The sonar and projection rig illuminate a sector.
            hue, key = {
                3: (0xE7E9D8, 0xFFCF53),
                4: (0x9CF1FF, 0xFFCB52),
                11: (0xFDF9E5, 0xFA3535),
                12: (0x45EBD7, 0xDFFFF3),
                18: (0xF2C576, 0xFFF0B7),
                25: (0x27E7FF, 0xFFCE33),
                26: (0x084661, 0xE25928),
            }[n]
            a = 0.5 - 0.5 * cos(p)
            f = (2 * a - 1) * sweep
            if n in (4, 12, 18, 25, 26):
                arc(c, 0, 0, 96, 96, -sweep, 2 * sweep, alpha(hue, 0.76 * phase), 1.45)
                arc(c, 0, 0, 96, 96, f - 9, 18, alpha(key, phase), 4.2)
            c.rotate(-sweep)
            for j in range(13):
                v = max(0, 1 - abs(j - 12 * a) * 0.45)
                far = 103 + (8 if j % 3 == 0 else 3) + v * 6
                if n == 11:
                    if j % 2 == 0:
                        arc(c, 0, 0, 104, 104, -2.8, 5.6, alpha(hue, phase), 5)
                elif n == 3:
                    c.drawLine(98, 0, far, -5, _ink(alpha(hue, phase * (0.53 + 0.42 * cos(19 * j))), 2))
                else:
                    c.drawLine(100, 0, far, 0, _ink(alpha(key if v > 0.42 else hue, phase), 1.4 + v))
                c.rotate(sweep / 6)
            c.rotate(f - sweep - sweep / 6)
            if n in (11, 26):
                poly(c, [(94, 0), (112, -7), (112, 7)], alpha(key, phase))
            elif n == 18:
                _gild(c, 96, 0, 10, alpha(key, phase), alpha(0xA24D20, phase))
            else:
                oval(c, 91, 0, 4.5, 4.5, alpha(key, phase))
        elif n in (5, 8, 9):
            # Curved luminous trails with a bright, narrow core.
            tint = {5: 0xFF65CE, 8: 0xA6FFFF, 9: 0xFFAC95}[n]
            v = 0.5 + 0.5 * cos(p)
            for width, opacity in ((17, 0.10), (8, 0.20), (3, 0.90)):
                arc(c, 0, 0, 98, 98, -sweep, sweep * (0.95 + v), alpha(tint, opacity * phase), width)
            c.rotate(sweep * (v - 0.05))
            star(c, 98, 0, (11 + 6 * sin(p * 2)) * phase, 0xFFFFFEF0)
            oval(c, 98, 0, 2.6 * phase, 2.6 * phase, 0xFFFFFFFF)
        elif n == 6:
            # Sliding bars of Swiss spot colour, on a strict baseline.
            for j in range(4):
                width = (7 + 11 * (0.5 + 0.5 * sin(3 * p - 0.8 * j))) * phase
                c.drawRect(
                    sk.Rect.MakeXYWH(103, -26 + 15 * j, width, 7),
                    _ink(0xFFEA4625 if j == 1 else 0xFF101317),
                )
        elif n in (7, 13, 14, 21, 22, 23, 27):
            first, second = {
                7: (0xB7381F, 0xEF9925),
                13: (0x753110, 0xC97725),
                14: (0xFEC860, 0xE24257),
                21: (0xAF3728, 0x254F45),
                22: (0x194E8B, 0x5E9DD7),
                23: (0xFFDC8A, 0xC76842),
                27: (0x174D9C, 0x78BEE5),
            }[n]
            a, b = alpha(first, phase), alpha(second, phase)
            if n not in (13, 27):
                arc(c, 0, 0, 103, 103, -sweep, 2 * sweep, a, 1.6)
            if n == 7:
                for j in range(4):
                    arc(
                        c,
                        0,
                        0,
                        106 + 5 * j,
                        106 + 5 * j,
                        -sweep + j * 6 * phase,
                        sweep * 1.45 - j * 6 * phase,
                        b,
                        2.2,
                    )
            c.rotate(-26)
            for j in range(3):
                size = (11 + 4 * cos(p * 2 - j * 1.4)) * phase
                if n in (14, 23, 27):
                    _gild(c, 103, 0, size * 1.34, a, b)
                    if n != 27:
                        oval(c, 103, 0, 2.8 * phase, 2.8 * phase, 0xFFFFF7D7)
                elif n in (21, 22):
                    for k in range(5):
                        theta = tau * k / 5 + 0.43 * sin(p + j)
                        oval(
                            c,
                            103 + size * 0.53 * cos(theta),
                            size * 0.53 * sin(theta),
                            size * 0.38,
                            size * 0.38,
                            a,
                        )
                    oval(c, 103, 0, size * 0.32, size * 0.32, b)
                else:
                    star(c, 103, 0, size, a, 0.45)
                    oval(c, 103, 0, size * 0.22, size * 0.22, b)
                c.rotate(26)
        elif n == 15:
            # Whipped thread crossing each running stitch at a slight bias.
            c.rotate(-sweep)
            for j in range(12):
                hot = 0.5 + 0.5 * cos(4 * p - 0.81 * j)
                c.drawLine(97, -4, 109, 0, _ink(alpha(0xFFD88E, phase), 1.45 + hot * 2.1))
                c.drawLine(98, -4, 108, -1, _ink(alpha(0xFFFFED, phase * hot), 0.9))
                c.rotate(sweep / 6)
        elif n == 17:
            for j in range(3):
                c.rotate(12)
                c.drawLine(89, 0, 93 + 12 * abs(sin(3 * p + j)), 0, _ink(alpha(0x462937, phase), 4))
        elif n == 28:
            c.rotate(-28)
            for j in range(5):
                v = 0.5 + 0.5 * sin(5 * p + j)
                poly(c, [(94, -4), (108 + v * 11, -8), (98, 5)], alpha(0x1B1428, phase))
                oval(c, 121, 5, 5 * v, 5 * v, alpha(0xFB1A79, phase))
                c.rotate(13)
        c.restore()
    c.restore()


@contextmanager
def closeup(c, n, t, x, y, radius):
    """Use the painter's own coordinate system, including tilted plates."""
    size, dx, dy, turn = pickup(t)
    c.save()
    try:
        c.translate(x, y)
        _track(c, n, t, radius)
        c.translate(dx * radius, dy * radius)
        c.rotate(turn)
        c.scale(size, size)
        c.translate(-x, -y)
        yield
    finally:
        c.restore()
