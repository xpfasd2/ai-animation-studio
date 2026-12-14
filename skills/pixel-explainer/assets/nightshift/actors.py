"""Two time-addressable actors in nine costume designs. All distances are logical stage units.

Coordinates follow the floor, not the hip. Positive local x faces the prop.
Each limb is drawn under its own silhouette, so overlaps read in profile.
"""

import itertools
from functools import lru_cache
from math import cos, hypot, pi, radians, sin, sqrt

import skia as sk

import canopy
import ratchet

INK = 0xFF121522
PAPER = 0xFFFFFEFA
NEAR = 0xFFF1F7FF
FAR = 0xFFC5D3E2
SHADE = 0xFF97ACC4
COLORS = (
    (0xFFEF5545, 0xFF68C1EF),
    (0xFF92FFA3, 0xFF37C66F),
    (0xFFE93E29, 0xFFFFC85D),
    (0xFFE76927, 0xFF28C1BA),
    (0xFFDE8236, 0xFFB6C282),
    (0xFFC43E20, 0xFF5FD9DB),
    (0xFFFE8F65, 0xFF70FAFA),
    (0xFFFFB43E, 0xFF93DB92),
    (0xFFFF506F, 0xFF73D2FF),
)


def _plus(p, q):
    return (p[0] + q[0], p[1] + q[1])


def _polar(a, r):
    """Degrees clockwise from upward."""
    a = radians(a)
    return (r * sin(a), -r * cos(a))


def _clamp(x):
    return min(1.0, max(0.0, x))


def _ease(x):
    x = _clamp(x)
    return x * x * (3 - 2 * x)


def _mix(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b))


def _keys(u, *keys):
    for (a, p), (b, q) in itertools.pairwise(keys):
        if u < b:
            return _mix(p, q, _ease((u - a) / (b - a)))
    return keys[-1][1]


def _joint(a, b, r, s, bend):
    """Bend a two-link chain toward its selected side of the target."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(0.01, hypot(dx, dy))
    mid = (r * r - s * s + d * d) / (2 * d)
    h = sqrt(max(0.0, r * r - mid * mid)) * bend
    return a[0] + (dx * mid - dy * h) / d, a[1] + (dy * mid + dx * h) / d


@lru_cache(194)
def _paint(color, width=0):
    p = sk.Paint(Color=color, AntiAlias=True)
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def _line(c, a, b, color=INK, w=1.7):
    c.drawLine(*a, *b, _paint(color, w))


def _disc(c, p, r, color, edge=0):
    if edge:
        c.drawCircle(*p, r + edge, _paint(INK))
    c.drawCircle(*p, r, _paint(color))


def _poly(c, pts, color, edge=0):
    p = sk.Path()
    p.moveTo(*pts[0])
    for a in pts[1:]:
        p.lineTo(*a)
    p.close()
    if edge:
        c.drawPath(p, _paint(INK, edge * 2))
    c.drawPath(p, _paint(color))


def _segment(c, a, b, r, color):
    _line(c, a, b, INK, r + 3.25)
    _line(c, a, b, color, r)
    # A tiny joint collar breaks up the silhouette without turning it into a robot.
    p = _mix(a, b, 0.91)
    _line(c, p, b, INK, r + 0.18)


def _leg(c, hip, ankle, toe, near, n, col):
    knee = _joint(hip, ankle, 32.0, 32.0, -1.0)
    color = (NEAR if near else FAR) if n == 31 else TRIMS[n - 31]
    _suit(c, hip, knee, 7.55, n, near, col)
    _suit(c, knee, ankle, 6.55, n, near, col)
    _disc(c, knee, 2.8, color, 1.1)
    c.save()
    c.translate(*ankle)
    c.rotate(toe)
    if n != 31:
        length = 18 if n == 37 else 13
        _poly(
            c,
            [(-5, -8), (4, -8), (6, -3), (length, 0), (length - 1, 3), (-5, 3)],
            TRIMS[n - 31],
            1.4,
        )
        _line(c, (-4, -3), (6, -2), col, 3.5)
        c.restore()
        return
    _poly(c, [(-3, 0), (-2, -2), (2, -2), (9, 1), (8, 2.6), (-3, 2.6)], color, 1.4)
    c.restore()


def _arm(c, shoulder, hand, near, bend, glove, n):
    elbow = _joint(shoulder, hand, 22.5, 21.0, bend)
    color = (PAPER if near else FAR) if n == 31 else TRIMS[n - 31]
    _suit(c, shoulder, elbow, 6.7, n, near, glove)
    _suit(c, elbow, hand, 6, n, near, glove)
    _disc(c, elbow, 2.55, color, 1.1)
    if glove:
        _line(c, _mix(elbow, hand, 0.72), _mix(elbow, hand, 0.82), glove, 5.0)
    _disc(c, hand, 3.7 if n == 31 else 5.4, color, 1.55)


GOLD = 0xFFFFCF70
FROST = 0xFFBEFBFF
MINT = 0xFF8BFFA3
DUSK = 0xFF1A2546
SHELL = 0xFFEEC799
BRASS = 0xFFBF7540
JACKETS = (
    NEAR,
    0xFF103725,
    0xFFAC1825,
    0xFF96C6F7,
    0xFF683425,
    0xFFF6AA26,
    0x7710577E,
    0xFF157465,
    DUSK,
)
TRIMS = (FAR, MINT, GOLD, PAPER, SHELL, 0xFFFFE9BA, FROST, 0xFFFFE187, 0xFFFFDF86)


def _ring(c, p, r, col, w=1):
    c.drawCircle(*p, r, _paint(col, w))


def _star(c, p, r, col):
    _poly(c, [_plus(p, _polar(i * 45, r if i % 2 == 0 else r * 0.34)) for i in range(8)], col)


def _suit(c, a, b, r, n, near, accent):
    if n == 31:
        _segment(c, a, b, r, (PAPER if r in (6.7, 6) else NEAR) if near else FAR)
        return
    base = JACKETS[n - 31]
    trim = TRIMS[n - 31]
    edge = INK
    w = r + {32: 2, 33: 3, 34: 6, 35: 3, 36: 5, 37: 4, 38: 0, 39: 2}[n]
    if n in (32, 37):
        _line(c, a, b, trim, w + 1.7)
        _line(c, a, b, base if n == 32 else 0xFF134064, w)
        if n == 37:
            _line(c, a, b, 0xFF72DBF7, 3)
            for p in (_mix(a, b, 0.17), _mix(a, b, 0.83)):
                _disc(c, p, 2.4, FROST)
        else:
            _line(c, a, b, trim, 0.7)
            for f in (0.35, 0.7):
                p = _mix(a, b, f)
                _ring(c, p, w * 0.37, trim, 0.75)
    elif n == 38:
        _line(c, a, b, INK, w + 2)
        _line(c, a, b, 0xFFFFCB8A if near else 0xFFBC8478, w)
        _line(c, _mix(a, b, 0.6), b, accent, w + 1)
    else:
        _line(c, a, b, edge, w + 2.6)
        _line(c, a, b, base if near else (0xFF657796 if n == 34 else 0xFF583534), w)
        _line(c, _mix(a, b, 0.68), _mix(a, b, 0.72), trim, w + 0.5)
        _line(c, _mix(a, b, 0.85), b, INK, w + 1)
        if n == 34:
            for f in (0.2, 0.45, 0.7):
                _disc(c, _mix(a, b, f), w * 0.53, 0xFFDAF1FF if near else 0xFF9BBCDC)
            _line(c, _mix(a, b, 0.14), _mix(a, b, 0.48), PAPER, 3.7)
        elif n == 35:
            for f in (0.15, 0.27, 0.39, 0.51):
                x, y = _mix(a, b, f)
                _line(c, (x - 2, y + 2), (x + 2, y - 2), SHELL, 0.7)
        elif n == 36:
            _line(c, _mix(a, b, 0.6), b, 0xFF29455A, w)
        elif n == 33:
            _line(c, _mix(a, b, 0.35), _mix(a, b, 0.64), accent, w - 1)
    _disc(c, a, 3.2, trim, 1)


def _coat(c, n, who, col, shoulder, lean, t):
    c.save()
    c.translate(*shoulder)
    c.rotate(lean)
    base = JACKETS[n - 31]
    gold = TRIMS[n - 31]

    def patch(ps, color=base, edge=1):
        _poly(c, ps, color, edge)

    if n == 32:
        ps = [(-12, -3), (10, -3), (14, 7), (5, 22), (8, 34), (-8, 34), (-5, 23), (-14, 10)]
        patch(ps)
        for p, q in zip(ps, ps[1:] + ps[:1]):
            _line(c, p, q, MINT, 1)
            _line(c, p, (1, 12), MINT, 0.65)
        _star(c, (1, 12), 7, MINT)
        _line(c, (-8, 30), (7, 30), MINT, 1)
    elif n == 33:
        _disc(c, (-12, 32), 6, PAPER, 1)
        patch(
            [(-9, -4), (9, -3), (10, 13), (7, 21), (17, 41), (2, 44), (-19, 39), (-9, 20), (-13, 7)]
        )
        patch([(-8, -4), (10, 7), (-4, 20), (-4, 16), (5, 7)], gold, 0.45)
        _line(c, (-8, 21), (8, 21), gold, 5)
        _line(c, (2, 23), (9, 39), col, 3)
        for x in (-11, -2, 7):
            _star(c, (x, 35), 4, GOLD)
    elif n == 34:
        _line(c, (-13, 8), (-13, 24), 0xFF405584, 14)
        _line(c, (-13, 8), (-13, 24), col, 11)
        _line(c, (0, 6), (0, 31), 0xFF435775, 33)
        for y in (30, 22, 14, 6):
            _line(c, (-8, y), (7, y), 0xFF87AADC, 15.5)
            _line(c, (-7, y - 1), (7, y - 1), 0xFFD5EDFF, 13)
            _line(c, (-4, y - 3), (5, y - 3), PAPER, 4)
        _line(c, (6, 2), (6, 33), col, 2)
        _line(c, (-12, 34), (11, 34), PAPER, 5)
    elif n == 35:
        patch(
            [
                (-11, -2),
                (12, -2),
                (10, 18),
                (6, 28),
                (12, 37),
                (-2, 31),
                (-20, 54),
                (-9, 24),
                (-16, 7),
            ]
        )
        patch([(-9, -3), (3, 24), (11, -3)], SHELL)
        patch([(-3, 0), (4, 16), (5, 1)], col, 0.5)
        for y in range(6, 33, 4):
            _line(c, (-8, y), (-3, y - 4), SHELL, 0.85)
            if y > 14:
                _disc(c, (4, y), 1.25, GOLD)
        _ring(c, (1, 25), 6, BRASS, 1.5)
    elif n == 36:
        patch([(-13, -4), (14, -2), (14, 21), (10, 34), (-14, 34), (-17, 9)], base, 2)
        patch([(-14, 1), (-3, 20), (4, 7), (11, -1), (14, 21), (8, 29), (-14, 25)], 0xFF254664)
        _line(c, (-11, 0), (11, 27), 0xFFFEDE9B, 4)
        _line(c, (12, 3), (-9, 25), 0xFFFEDE9B, 4)
        _line(c, (-12, 30), (11, 30), INK, 7)
        _line(c, (1, 30), (7, 30), GOLD, 4)
    elif n == 37:
        _line(c, (-12, 7), (-12, 29), FROST, 10)
        _line(c, (-12, 7), (-12, 29), 0xFF214472, 8)
        _line(c, (1, 6), (1, 30), 0xFF103857, 24)
        _line(c, (0, 0), (0, 32), FROST, 3)
        for y in range(4, 25, 5):
            w = 10 - y * 0.13
            for k in (-1, 1):
                _line(c, (0, y), (k * w, y + 3), FROST, 1.6)
                _line(c, (k * w, y + 3), (k * w * 0.7, y + 6), FROST, 1.6)
        _line(c, (-8, 31), (8, 31), col, 6)
    elif n == 38:
        for k in (-1, 1):
            c.save()
            c.translate(-7, 12)
            c.rotate(7 * sin(8 * t) + k * 7)
            c.scale(0.8 + 0.17 * cos(t * 9), 1)
            for p in [
                [(0, 0), (-16, -25), (-38, -34), (-43, -20), (-35, -4), (-20, 2)],
                [(-3, 0), (-28, 0), (-34, 10), (-30, 21), (-15, 29), (-16, 19)],
            ]:
                patch(p, gold)
                patch([(x * 0.91, y * 0.86) for x, y in p], col if k > 0 else base, 0.6)
                for v in p[1:]:
                    _line(c, (0, 0), v, base, 1.2)
            _disc(c, (-30, -16), 5, base, 1)
            _star(c, (-30, -16), 4, gold)
            c.restore()
        patch(
            [
                (-12, 0),
                (9, -3),
                (13, 9),
                (5, 20),
                (19, 36),
                (5, 34),
                (-3, 46),
                (-10, 34),
                (-21, 40),
                (-6, 21),
            ]
        )
        for x in (-14, 0, 14):
            patch([(0, 19), (x + 3, 28), (x, 37), (x - 4, 28)], gold, 0.6)
        _star(c, (3, 10), 9, col)
    elif n == 39:
        patch([(-14, -3), (13, -3), (9, 20), (17, 43), (-2, 37), (-18, 47), (-9, 20)])
        _line(c, (-11, 1), (11, 1), gold, 4)
        _line(c, (-9, 24), (10, 24), col, 4)
        _ring(c, (2, 12), 8, gold, 1.4)
        _line(c, (2, 12), (7, 8), PAPER, 1.6)
        _line(c, (2, 12), (0, 6), PAPER, 1.6)
        for i in (-9, 4):
            _star(c, (i, 32), 5, gold)
    c.restore()


def _head(c, n, who, col, t):
    """Face, hair and headgear in head-local coordinates."""

    def patch(ps, color, edge=1):
        _poly(c, ps, color, edge)

    def eye(x, y, r=2.5):
        if (t + who * 0.47 + n * 0.35) % 3.17 < 0.128:
            _line(c, (x - r, y), (x + r, y + 0.5), INK, 1.5)
            return
        _disc(c, (x, y), r, INK)
        _disc(c, (x + 0.6, y - 0.8), r * 0.36, PAPER)

    if n == 31:
        _disc(c, (0, 0), 12.8, INK, 1.5)
        _disc(c, (0, 0), 12.5, FAR)
        _disc(c, (1, -1), 11.45, PAPER)
        return
    if n == 32:
        black = 0xFF032719
        ps = [(-14, -10), (-6, -16), (9, -15), (17, -5), (14, 11), (7, 15), (-9, 11), (-15, 5)]
        patch(ps, black, 2)
        for p, q in zip(ps, ps[1:] + ps[:1]):
            _line(c, p, q, MINT, 1.5)
            _line(c, p, (-3, -3), MINT, 0.63)
        _line(c, (-7, -16), (-13, -25), MINT, 1.6)
        _disc(c, (-13, -25), 2, MINT)
        patch([(-6, -8), (16, -8), (14, 4), (-3, 4)], INK, 0.5)
        if who:
            for x in (2, 11):
                _ring(c, (x, -2), 4, MINT, 1.7)
                _line(c, (x, -2), (x + 2, -2), MINT, 1.5)
        else:
            _line(c, (-2, -2), (14, -3), MINT, 4)
            _line(c, (4, -2), (10, -3), PAPER, 1.5)
        _line(c, (4, 9), (12, 8), MINT, 1.1)
        _disc(c, (-11, 1), 5, MINT, 1)
        _ring(c, (-11, 1), 2.8, black, 2)
        return
    elif n == 33:
        # Nested rounded strokes form two moving enamel rabbit ears.
        for x, k in ((-7, -12), (1, 4)):
            a = (x, -7)
            tip = (x + k + 2 * sin(t * 4 + x), -30 + (4 if x < 0 else 0))
            _line(c, a, tip, INK, 11.2)
            _line(c, a, tip, GOLD, 9)
            _line(c, a, tip, 0xFFFFF0D8, 7.1)
            _line(c, a, tip, 0xFFCF3927, 3.1)
        _disc(c, (0, 0), 15, GOLD, 1.8)
        _disc(c, (0, 0), 13.7, 0xFFFFF6DB)
        _disc(c, (9, 4), 7, 0xFFFFF6DB)
        eye(6, -1, 3)
        _disc(c, (15, 3), 2, 0xFFA82119)
        _disc(c, (0, 4), 2.6, 0xFFEC6F54)
        for a in range(5):
            _disc(c, _plus((-10, -8), _polar(a * 72, 4)), 3.3, 0xFFD62423, 0.5)
        _disc(c, (-10, -8), 2.6, GOLD)
        _line(c, (-10, -5), (-12, 11), GOLD, 1.6)
        _disc(c, (-12, 11), 2, col, 1)
        _star(c, (7, -9), 3, 0xFFB23321)
    elif n == 34:
        _disc(c, (0, 0), 21, 0xFF688BBC, 1)
        for i in range(13):
            p = _polar(i * 360 / 13, 16)
            _disc(c, p, 6.7, 0xFFBBD5F4)
            _disc(c, _plus(p, (-1, -1)), 5.6, PAPER)
        _disc(c, (2, 0), 15.4, 0xFF7896C5)
        _disc(c, (3, 1), 12.9, 0xFFF1A77F)
        _disc(c, (4, 3), 11.6, 0xFFFFCCA4)
        _disc(c, (1, 6), 3, 0xFFFF937E)
        _line(c, (-11, -8), (10, -8), col, 11)
        _line(c, (-10, -6), (13, -6), PAPER, 4)
        eye(5, 1)
        eye(13, 1, 2)
        _line(c, (8, 7), (11, 6), 0xFF985446, 1.8)
        _disc(c, (-3, -21), 6.8, col, 1)
        _disc(c, (-5, -23), 3.2, PAPER)
    elif n == 35:
        _disc(c, (0, 0), 14, 0xFF643932, 1.5)
        patch([(-6, -9), (11, -10), (12, -1), (18, 3), (12, 4), (10, 14), (-4, 11), (-7, 3)], SHELL)
        for y in range(-6, 10, 3):
            _line(c, (-10, y), (-5, y - 3), GOLD, 0.8)
        patch([(-12, -8), (-17, -27), (5, -29), (8, -10)], 0xFF412B28, 1.6)
        for x in (-10, -7, -4, -1, 2):
            _line(c, (x, -17), (x - 2, -25), BRASS, 0.9)
        _line(c, (-11, -14), (6, -16), col, 4)
        _line(c, (-16, -8), (14, -11), INK, 4.4)
        _line(c, (-16, -9), (14, -12), SHELL, 1.3)
        _disc(c, (6, -1), 6, GOLD, 1.25)
        _disc(c, (6, -1), 4.9, 0xFF89B6AE, 0.65)
        eye(7, -1, 2)
        _line(c, (3, 1), (6, -4), PAPER, 1)
        _line(c, (2, 3), (-2, 12), GOLD, 1)
        patch(
            [(10, 5), (16, 7), (21, 5), (18, 10), (11, 8), (5, 11), (-1, 10), (-4, 6), (3, 8)],
            0xFF452C23,
        )
        return
    elif n == 36:
        _disc(c, (0, 0), 17, 0xFF182F49, 1.7)
        patch(
            [(-5, -9), (11, -9), (14, -2), (19, 2), (14, 4), (12, 12), (4, 15), (-7, 9)], 0xFFF8AD68
        )
        patch(
            [
                (-17, -5),
                (-13, -15),
                (-5, -19),
                (9, -17),
                (15, -9),
                (7, -8),
                (-4, -6),
                (-9, 5),
                (-16, 9),
            ],
            col,
            1.6,
        )
        _line(c, (-14, -8), (13, -12), PAPER, 3)
        patch([(-6, -6), (16, -7), (15, 2), (9, 3), (5, -1), (3, 4), (-4, 3)], 0xFF123350, 1.4)
        _line(c, (-2, 1), (3, -5), FROST, 2)
        _line(c, (9, -1), (12, -5), FROST, 1.7)
        _disc(c, (-11, 1), 7, 0xFFE78C29, 1.5)
        _disc(c, (-11, 1), 4, 0xFFFAE3A2, 1)
        _line(c, (7, 8), (12, 7), PAPER, 2)
        if who:
            _line(c, (-9, 6), (7, 11), INK, 2)
        return
    elif n == 37:
        _disc(c, (0, 0), 20.5, 0xDF093450, 1.7)
        _ring(c, (0, 0), 20, FROST, 1.25)
        _ring(c, (0, 0), 17, 0xFFA5D1EE, 0.7)
        _disc(c, (2, -2), 11.5, 0xFF82EAFF)
        _disc(c, (3, -3), 10.7, 0xFFD9F9FF)
        _line(c, (1, 8), (10, 8), FROST, 8)
        for x in (3, 7, 11):
            _line(c, (x, 9), (x, 12), DUSK, 1)
        for x in (2, 11):
            _disc(c, (x, -1), 3.7, 0xFF124160)
        _disc(c, (7, 4), 1.9, DUSK)
        _disc(c, (-16, 2), 5, col, 1)
        _line(c, (-11, -11), (-6, -15), PAPER, 2.4)
        _line(c, (-9, 17), (9, 17), INK, 5)
        _line(c, (-8, 17), (8, 17), col, 3)
        if who:
            _line(c, (-5, -8), (12, -9), col, 2.6)
        return
    elif n == 38:
        _disc(c, (-8, 0), 16, 0xFF224A4D, 1.8)
        _disc(c, (0, 0), 13.8, 0xFFFFD383, 1.5)
        patch([(-5, 0), (-21, -6), (-15, 4), (-4, 9)], 0xFFFFCE82)
        patch([(-7, 1), (-13, -9), (-3, -17), (10, -14), (15, -5), (2, -8)], 0xFF247757)
        for dx in (-9, 3):
            end = (dx * 2, -23 + 2 * sin(t * 5))
            _line(c, (dx, -8), end, GOLD, 1.4)
            _star(c, end, 4, GOLD)
        for i in range(7):
            p = _plus((-10, -9), _polar(360 * i / 7, 6))
            _disc(c, p, 3.8, GOLD, 0.65)
        _disc(c, (-10, -9), 4.5, col, 1)
        eye(7, -1, 3)
        _line(c, (3, -4), (7, -3), INK, 1.4)
        _disc(c, (3, 4), 2.3, 0xFFEB8861)
        _line(c, (8, 6), (10, 5), BRASS, 1.5)
    elif n == 39:
        for i in range(12):
            a = 30 * i + t * 22
            _line(c, _polar(a, 12), _polar(a, 16), GOLD, 3.2)
        _disc(c, (0, 0), 15, DUSK, 1.4)
        _ring(c, (0, 0), 14, GOLD, 1.7)
        _ring(c, (0, 0), 11, col, 1)
        for k in range(8):
            _disc(c, _polar(k * 45, 10), 1.2, PAPER)
        _line(c, (0, 0), _polar(t * 90, 9), PAPER, 1.6)
        _line(c, (0, 0), _polar(t * 14 + 80, 6), GOLD, 1.6)
        _star(c, (0, 0), 5, GOLD)
        patch([(-13, -9), (-20, -19), (-3, -25), (18, -22), (14, -12)], DUSK, 1.6)
        _line(c, (-12, -10), (14, -14), col, 4)
        _line(c, (-4, -8), (20, -10), INK, 4.1)
        _line(c, (-4, -7), (20, -9), GOLD, 1.6)
        _star(c, (6, -18), 5, GOLD)
        if who:
            _ring(c, (7, 3), 6, GOLD, 1.6)
        return
    if who:
        _line(c, (-6, -2), (14, -1), INK, 2)
        for x in (5.7, 14):
            _disc(c, (x, 0), 3.8, 0xBFBDE5F7, 1.1)
            _line(c, (x - 1.2, -1.3), (x, -2.0), PAPER, 1.45)


def _scarf(c, shoulder, col, t, wind):
    c.save()
    c.translate(*shoulder)
    s1, s2 = sin(t * 8), sin(t * 8 + 2)
    length = 20 + 15 * wind
    _poly(
        c,
        [
            (-1, -3),
            (-12, -2),
            (-length * 0.8, -6 + s1 * 3),
            (-length, -6 + s2 * 4),
            (-length + 5, -2 + s2 * 4),
            (-length - 2, 1 + s2 * 4),
            (-length * 0.8, 0 + s1 * 3),
            (-10, 2),
            (0, 1),
        ],
        col,
        1.1,
    )
    c.restore()


def _plan(c, x, y, a, col, t):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    _poly(c, [(-16, -14), (17, -14), (17, 15), (-16, 15)], 0xFF3776AB, 1.6)
    for j in (-10, -4, 2, 8):
        _line(c, (-15, j), (15, j), 0x8892CDE7, 0.55)
    for j in range(-12, 16, 6):
        _line(c, (j, -13), (j, 14), 0x8892CDE7, 0.55)
    _line(c, (-12, 10), (2, -9), PAPER, 1.1)
    _line(c, (2, -9), (12, 10), PAPER, 1.1)
    _line(c, (-12, 10), (12, 10), PAPER, 1.1)
    c.drawCircle(1, 2, 5, _paint(PAPER, 0.9))
    _line(c, (1, 2), _plus((1, 2), _polar(t * 113, 4.5)), col, 1.3)
    bend = 5 + 2.25 * sin(t * 5.8)
    _poly(c, [(17, -14), (17, -14 + bend), (17 - bend, -14)], PAPER, 0.4)
    _line(c, (-17, -14), (-17, 15), INK, 6)
    _line(c, (-17, -14), (-17, 15), 0xFFC3E5F3, 3.6)
    c.restore()


def _hammer(c, p, a, col):
    c.save()
    c.translate(*p)
    c.rotate(a)
    _line(c, (0, 4), (0, -17), INK, 5.6)
    _line(c, (0, 4), (0, -17), 0xFFC49B5B, 3.1)
    _poly(c, [(-8, -20), (8, -20), (8, -14), (-8, -14)], FAR, 1.25)
    _line(c, (6, -19), (6, -15), col, 2.4)
    c.restore()


def pose(c, n, who, action, t, u, x, y, face=1, scale=1, phase=0, wrist=None):
    """Render a character and return the head center in caller coordinates.

    who=0 takes the first leap. who=1 prefers a plan.
    u runs from 0 to 1 within the action. t is absolute seconds. For a walk
    or run, phase is a radian offset for the foot cycle. y is the floor except
    for 'sit', where it marks the seat. Fall and jump include their own arcs.
    """
    u = _clamp(u)
    col = COLORS[(n - 31) % len(COLORS)][int(bool(who))]
    breath = sin(t * 3.5 + who * 2.5)
    lower = (0.0, -65 + 0.75 * breath)
    lean = 2 + breath * 1.7
    nod = -1 + 3 * sin(1.55 * t + who)
    foot0 = (-10.0, -4.0)
    foot1 = (12.0, -4.0)
    toe0 = toe1 = 0.0
    arms = None
    bend0 = bend1 = 1.0
    plan = None
    hammer = None
    cloth = None
    wind = 0.1
    if action in ("walk", "run"):
        running = action == "run"
        w = (13.5 if running else 8.8) * t + phase
        stride = sin(w)
        bob = abs(cos(w))
        lift = 24 if running else 10
        length = 36 if running else 27
        lean = (21 if running else 10) + 3.5 * sin(w * 2)
        nod = -lean * 0.7 + 1.8 * sin(w * 2)
        lower = (-4.0, (-57 if running else -59) - bob * (8 if running else 5))

        def step(a):
            swing = max(0, cos(a))
            reach = length * sin(a) - swing * (14 if running else 4)
            return (
                reach,
                -4 - lift * swing - (max(0, abs(sin(a)) - 0.82) * 34 if running else 0),
            ), swing * 43 - max(sin(a), 0) * 13

        foot0, toe0 = step(w)
        foot1, toe1 = step(w + pi)
        wind = 1.0 if running else 0.68

        def pump(a):
            reach = (27 if running else 30) * a + (8 if running else 3)
            return (reach, (20 if running else 34) - a * (13 if running else 6) - 9 * abs(a))

        arms = (pump(-stride), pump(stride))
    elif action == "press":
        push = _keys(u, (0, (0.0,)), (0.16, (0.16,)), (0.48, (1.0,)), (0.73, (1.0,)), (1, (0.14,)))[
            0
        ]
        lower = _mix(lower, (-5.0, -44.0), push)
        lean = 7 + 33 * push
        nod = 21 - 6 * push
        foot0 = (-17.0 - 8 * push, -4.0)
        foot1 = (13 + 9 * push, -4.0)
        arms = (_mix((10, 36), (27, 27), push), _mix((-3, 37), (29, 33), push))
    elif action == "rivet":
        # In the mirrored 230,672 work pose, the flat hammer face is
        # directly over the piston at 175,638. Both follow its travel.
        stroke, travel = ratchet.strike(t)
        crouch = _ease((t - ratchet.START) / .24) * (1 - _ease((t - 27.5) / .34))
        lower = _mix(lower, (-13, -42 + 4 * stroke + travel * 0.5), crouch)
        lean = (30 + 15 * stroke) * crouch
        nod = (17 - 11 * stroke) * crouch
        foot0, foot1 = _mix(foot0, (-26, -4), crouch), _mix(foot1, (18, -4), crouch)
        hammer = 16 + 74 * stroke
        arms = (_mix((1, 34), (22, 31), crouch), (2, 40))
        wind = 0.5 + 0.5 * stroke
    elif action == "build":
        hit = sin(2 * pi * u * 3 - 0.7)
        stroke = 0.5 + 0.5 * hit
        lower = (-13, -39 + 3 * stroke)
        foot0 = (-26, -4)
        foot1 = (18, -4)
        lean = 40 + 8 * stroke
        nod = 9 - 7 * stroke
        hammer = 24 + 95 * stroke
        arms = ((23, 32), (30 - 3 * stroke, 4 + 19 * stroke))
    elif action == "plan":
        lean = 8 + 1.3 * breath
        nod = 21 + 5 * sin(t * 4)
        w = sin(t * 4 + who)
        arms = ((39, 11 + 2 * w), (14, 22 + 1.6 * w))
        plan = (26.0, 10.0 + 2 * w, -10 + 3 * w)
    elif action == "polish":
        w = 2 * pi * u * 3.5
        lean = 10 + 4 * cos(w)
        lower = (-2.0, -63.0 + 2 * sin(w))
        foot0 = (-16, -4)
        foot1 = (16, -4)
        nod = 9.0
        arms = ((14, 32), (37 + 2 * cos(w), 11 + 12 * sin(w)))
        cloth = 7 * sin(w * 2)
    elif action == "duck":
        q = _keys(u, (0, (0.0,)), (0.14, (1.0,)), (0.68, (0.99,)), (1, (0.25,)))[0]
        lower = _mix(lower, (-22.0, -31.0 + sin(30 * t) * 1.5), q)
        lean = 4 + q * (60 + sin(t * 22) * 3)
        nod = 22 * q
        foot0 = (-22.0, -4.0)
        foot1 = (12.0, -4.0)
        arms = (_mix((8, 38), (13, -23), q), _mix((-2, 38), (4, -14), q))
        bend1 = 1.0
        wind = 0.88
        if who and 30 < t < 30.75:
            # A gust reaches the watcher after the launch lights fire.
            brace = sin(pi * _ease((t - 30.02) / .64))
            lower = _plus(lower, (-8 * brace, 3 * brace))
            arms = (_mix(arms[0], (31, -18), brace), _mix(arms[1], (24, -23), brace))
            nod += 13 * brace
        if who == 0 and 15.18 <= t < 15.4:
            # The rider pivots toward the falling craft, keeping the planted
            # boots in the same world positions while the arms fold inward.
            fold = _ease((t - 15.18) / 0.17)
            bend1 = 2 * fold - 1
            arms = (_mix((33, -22), arms[0], fold), _mix((-33, -22), arms[1], fold))
    elif action in ("fall", "rise"):
        flat = (-3, -12, -84, -9, 44, -4, 0, 60, -4, 0)
        upright = (0, -65, 3, 0, -10, -4, 0, 12, -4, 0)
        if action == "fall":
            vals = _keys(
                u,
                (0, upright),
                (0.14, (-5, -69, -22, -11, 5, -4, 0, 19, -20, -30)),
                (0.34, (-10, -86, -53, -17, 34, -45, -23, 47, -72, -69)),
                (0.56, (-13, -45, -84, -27, 43, -62, -80, 19, -95, -91)),
                (0.71, (-6, -12, -84, -12, 50, -27, -36, 34, -39, -48)),
                (0.80, (-5, -20, -82, -14, 50, -18, -28, 51, -19, -33)),
                (0.94, flat),
                (1, flat),
            )
            a = _keys(
                u,
                (0, (5, 38, -5, 36)),
                (0.16, (31, 7, 19, -32)),
                (0.4, (-20, -33, 16, -38)),
                (0.7, (-32, 5, 30, -4)),
                (1, (-32, 6, 40, 8)),
            )
            wind = 1.0
        else:
            vals = _keys(
                u,
                (0, flat),
                (0.16, (-2, -10, -71, 26, 45, -4, 0, 56, -4, 0)),
                (0.39, (-3, -11, -24, 26, 36, -4, 0, 45, -4, 0)),
                (0.65, (-9, -33, 37, 8, -9, -4, 0, 23, -4, 0)),
                (0.82, (-5, -56, 24, -4, -10, -4, 0, 13, -4, 0)),
                (1, upright),
            )
            a = _keys(
                u,
                (0, (-32, 6, 40, 8)),
                (0.29, (-11, 26, 35, 9)),
                (0.57, (33, 19, 13, 39)),
                (0.8, (33, 21, 8, 37)),
                (1, (8, 39, -3, 39)),
            )
        bend1 = (
            -1 + 2 * _ease((u - 0.28) / 0.44)
            if action == "rise"
            else 1 - 2 * _ease((u - 0.04) / 0.18)
        )
        lower = vals[:2]
        lean, nod = vals[2:4]
        foot0 = vals[4:6]
        toe0 = vals[6]
        foot1 = vals[7:9]
        toe1 = vals[9]
        arms = (a[:2], a[2:])
        if wrist is not None:
            # Cushion the falling fitting in the palm, scoop, then flick it
            # toward the new hull. Keep the other hand free to push off.
            reach = _keys(
                t,
                (6.34, (22, -34)),
                (6.56, (27, -31)),
                (6.69, (33, -15)),
                (6.83, (29, -25)),
                (7.02, (33, 6)),
                (7.19, (36, -17)),
                (7.29, (39, -7)),
            )
            catch = _ease((t - 6.34) / 0.17) * (1 - _ease((t - 7.28) / 0.16))
            arms = (arms[0], _mix(arms[1], reach, catch))
            bend1 = bend1 * (1 - catch) + catch
            nod += (13 - 30 * _ease((t - 6.98) / 0.18)) * catch
    elif action == "point":
        reach = _ease(u * 5)
        lean = -7 * reach
        nod = -30 * reach
        arms = ((1, 34), _mix((2, 40), (30 + 2 * breath, -30), reach))
        bend1 = 1.0
    elif action in ("cheer", "jump"):
        if action == "jump":
            h = max(0.0, 1.0 - ((u - 0.49) / 0.316) ** 2)
            squat = max(0.0, 1.0 - abs(u - 0.115) * 12.0) + max(0.0, 1.0 - abs(u - 0.87) * 12.0)
            lower = (-3.0, -65.0 - h * 44 + squat * 18)
            lean = 3 + 25 * squat - 8 * h
            foot0 = (-13 - 18 * h, -4 - 61 * h)
            foot1 = (12 + 11 * h, -4 - 55 * h)
            toe0, toe1 = 41 * h, 15 * h
            cheer = h**0.46
            wind = h
        else:
            cheer = _ease(u * 4.0)
            lower = (0, -65 + 4 * abs(sin(t * 9)))
            lean = 4 * sin(t * 8.0)
        nod = -18 * cheer
        arms = (
            _mix((11, 36), (26 + 6 * breath, -31), cheer),
            _mix((-10, 36), (-25 + 4 * breath, -33), cheer),
        )
        bend1 = -1.0
    elif action in ("sit", "board", "bail", "glide"):
        # Raising the knees is timed to the jump, independent of the seat pitch.
        lower = (-1.0, -4.8 + 1.1 * breath)
        foot0 = (30 + 6 * breath, 25 - 4 * breath)
        foot1 = (19 - 7 * breath, 32 + 2 * breath)
        toe0 = 28.0
        toe1 = 37.0
        lean = 9 + 6 * breath
        nod = -21 - 4 * breath
        lean += 4 * sin(8 * t + n)
        foot0 = (29 + 8 * sin(t * 6.5), 23 + 7 * sin(6 * t + 0.6))
        foot1 = (18 + 8 * cos(6.8 * t), 34 + 6 * cos(6 * t + 2))
        toe0 += 12 * sin(6 * t)
        toe1 += 18 * sin(6 * t + 2)
        arms = ((28, 24), (-8, 34))
        if action == "sit":
            point = _ease((u - 0.14) * 4) * (1 - _ease((u - 0.75) * 5))
            arms = (_mix(arms[0], (27 + 4 * breath, -29), point), arms[1])
            lean -= 8 * point
            nod -= 6 * point
            if 29.62 < t < 30.89:
                # Brace on the seat, then straighten against acceleration.
                load = _ease((t - 29.62) / .34) - _ease((t - 30.15) / .74)
                kick = sin(pi * _ease((t - 30) / .46))
                lean += 19 * load - 27 * kick
                nod -= 11 * kick
                foot1 = _mix(foot1, (9, 19), load)
                arms = (_mix(arms[0], (21, 31), load), _mix(arms[1], (-24, 27), load))
            if 13.7 < t < 14.24:
                # Look down, pull in the free leg, then spring clear of the seat.
                check = sin(pi * _clamp((t - 13.7) / 0.54)) ** 2
                nod += 49 * check
                lean += 15 * check
                foot1 = _mix(foot1, (7, 19), check)
                arms = (arms[0], _mix(arms[1], (-24, 17), check))
        elif action == "glide":
            grab = _ease(u / 0.23)
            brake = _ease((u - 0.32) / 0.32)
            plant = _ease((u - 0.72) / 0.28)
            pull = sin(pi * brake)
            swing = sin(8 * u - 2) * (1 - plant)
            lower = _mix(lower, (0, -65 + 8 * pull), _ease(u / 0.82))
            foot0 = _mix(_mix(foot0, (-24 + 12 * swing, -14 - 17 * pull), grab), (-12, -4), plant)
            foot1 = _mix(_mix(foot1, (21 + 11 * swing, -21 + 13 * pull), grab), (22, -4), plant)
            toe0 = (toe0 + 22 * pull) * (1 - plant)
            toe1 = (toe1 - 43 * brake) * (1 - plant)
            lean = (lean - 8) * (1 - grab) - 10 * swing * grab - 4 * plant
            nod = (-27 - 4 * breath + 44 * brake) * (1 - plant)
            arms = (
                _mix((27 + 4 * breath, -29), (33, -22 - 6 * pull), grab),
                _mix((-8, 34), (-33, -22 + 6 * swing), grab),
            )
            bend1 = 1 - 2 * grab
        elif action == "board":
            f = _ease((u - 0.10) / 0.9)
            wave = sin(f * pi)
            swing = sin(u * pi)
            foot0 = _mix((-11, 56), foot0, f)
            foot1 = _mix((12, 56), foot1, f)
            foot0 = (foot0[0] - 24 * wave, foot0[1] - 33 * wave)
            foot1 = (foot1[0] + 18 * wave, foot1[1] - 41 * wave)
            toe0 = toe0 * f + 31 * wave
            toe1 = toe1 * f - 20 * wave
            lean += 17 * sin(2 * pi * u) * (1 - f)
            nod += 20 * (1 - f)
            arms = (_mix(arms[0], (21, -34), swing), _mix(arms[1], (-32, -23), swing))
            bend1 = 1 - 2 * swing
        else:
            f = _ease(u)
            wave = sin(pi * f)
            lower = _mix(lower, (0, -64), f)
            foot0 = _mix(foot0, (-12, -4), f)
            foot1 = _mix(foot1, (12, -4), f)
            toe0 *= 1 - f
            toe1 *= 1 - f
            lean += 17 * wave
            nod += 31 * f
            arms = (_mix(arms[0], (36, -21), wave), _mix(arms[1], (-34, -22), wave))
            bend1 = 1 - 2 * wave
        wind = 1.0
    elif action == "shock":
        shock = _keys(
            u, (0, (0.0,)), (0.14, (1.0,)), (0.35, (0.72,)), (0.8, (0.82,)), (1, (0.42,))
        )[0]
        lower = (-5 * shock, -65 + 5 * shock)
        lean = -22 * shock
        nod = -16 * shock
        foot0 = (-17, -4)
        foot1 = (17, -4)
        arms = (_mix((8, 38), (30, -17), shock), _mix((-2, 37), (13, -10), shock))
        if who and 30.75 < t < 32.57:
            reach = sin(pi * _ease((t - 30.81) / 1.54))
            arms = (arms[0], _mix(arms[1], (23, -32), reach))
            nod -= 20 * reach
        bend1 = 1.0
    # Apply the body rotation last. Forearms remain free to brace or grab.
    shoulder = _plus(lower, _polar(lean, 34.5))
    head = _plus(shoulder, _polar(lean + nod * 0.73, 19.25))
    if arms is None:
        arms = ((8 + 3 * breath, 39), (-6 - 2 * breath, 38))
    h0, h1 = (_plus(shoulder, a) for a in arms)
    if action == "rivet":
        h1 = _mix(h1, (33 + 5 * stroke, -65 + 23 * stroke + travel), crouch)
    if wrist is not None:
        wrist.append((x + face * scale * h1[0], y + scale * h1[1]))
    c.save()
    c.translate(x, y)
    c.scale(scale * face, scale)
    if action == "glide":
        canopy.deploy(c, n, u, shoulder, h0, h1)
    glove = col if n != 31 else 0
    _leg(c, _plus(lower, (-2, 0)), foot0, toe0, False, n, col)
    _arm(c, _plus(shoulder, (2, 0)), h0, False, bend0, glove, n)
    if not who and n != 31:
        _scarf(c, shoulder, col, t, wind)
    _leg(c, _plus(lower, (1.5, 0)), foot1, toe1, True, n, col)
    if n == 31:
        _segment(c, lower, shoulder, 11.2, NEAR)
        _disc(c, lower, 4.1, FAR, 1.0)
    else:
        _coat(c, n, who, col, shoulder, lean, t)
    _line(c, shoulder, head, INK, 9)
    _line(c, shoulder, head, FAR, 5.9)
    if not who and n != 31:
        _line(c, _mix(shoulder, head, 0.2), _mix(shoulder, head, 0.24), INK, 14)
        _line(c, _mix(shoulder, head, 0.2), _mix(shoulder, head, 0.24), col, 11)
    c.save()
    c.translate(*head)
    c.rotate(lean + nod)
    _head(c, n, who, col, t)
    c.restore()
    if plan is not None:
        _plan(c, shoulder[0] + plan[0], shoulder[1] + plan[1], plan[2], col, t)
    if hammer is not None:
        if action == "rivet":
            c.save()
            c.translate(*h1)
            c.scale(crouch, crouch)
            _hammer(c, (0, 0), hammer, col)
            c.restore()
        else:
            _hammer(c, h1, hammer, col)
        # Small chips leave the hammer head on each strike.
        age = ((u * 3 - 0.7 / (2 * pi)) - 0.25) % 1
        if action != "rivet" and age < 0.56:
            f = age / 0.56
            origin = _plus(h1, _polar(hammer, 18))
            for k in range(5):
                angle = 68 - 29 * k
                length = 9 + f * (21 + 4 * sin(k * 6.1))
                p = _plus(origin, _polar(angle, length))
                p = _plus(p, (0, 12 * f * f))
                _line(
                    c,
                    p,
                    _plus(p, _polar(angle, 6 * (1 - f))),
                    GOLD if k % 2 else PAPER,
                    2.3 * (1 - f),
                )
    if cloth is not None:
        _poly(
            c,
            [
                (h1[0] - 5, h1[1] - 9),
                (h1[0] + 8, h1[1] - 10),
                (h1[0] + 9, h1[1] + 14 + cloth * 0.4),
                (h1[0] + 1, h1[1] + 8),
                (h1[0] - 4, h1[1] + 12),
            ],
            col,
            1.5,
        )
    _arm(c, _plus(shoulder, (-2, 0)), h1, True, bend1, glove, n)
    _disc(c, _plus(shoulder, (-2, 0)), 3.4 if n == 31 else 5.0, PAPER if n == 31 else col, 1.0)
    c.restore()
    return (x + face * scale * head[0], y + scale * head[1])
