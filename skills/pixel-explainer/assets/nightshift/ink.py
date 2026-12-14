"""Vector paintbox for the moon race. All design coordinates use 540 by 960."""

from functools import lru_cache

import skia as s

DARK = 0xFF10101D
ICE = 0xFFF1F7FF
GOLD = 0xFFFFCC58
RED = 0xFFEB3D48
# Rim light, saturated paint, pale metal, deep shadow, reflected light.
PALETTE = [
    (0xFFFACC63, 0xFFE33740, 0xFFF6F8FF, 0xFF32384B, 0xFF9EB2D6),
    (0xFF50FAFF, 0xFFFF3486, 0xFFE6FAFE, 0xFF201644, 0xFF9282FF),
    (0xFFFFD676, 0xFFF23E29, 0xFFFFD691, 0xFF541634, 0xFFF68048),
    (0xFF78FFF3, 0xFFFF833B, 0xFFE9FFFC, 0xFF184369, 0xFF86CBEA),
    (0xFFFFDD8A, 0xFFDD7436, 0xFFFFE1AE, 0xFF412534, 0xFFCA945C),
    (0xFFFFD673, 0xFFCB2636, 0xFFFFEDBD, 0xFF59293B, 0xFFFFAA60),
    (0xFF76FFFA, 0xFFC257FF, 0xFFDEFEFF, 0xFF16195A, 0xFF478CFF),
    (0xFFE4FF82, 0xFFFF86AA, 0xFFFFEDD4, 0xFF15343E, 0xFF4CDC9A),
    (0xFFFFC66E, 0xFFBD4DFC, 0xFFE6DFFF, 0xFF211947, 0xFF8A82FF),
]


def colors(n):
    return PALETTE[n - 31]


def sat(x):
    return max(0, min(1, x))


def ease(x):
    u = sat(x)
    return u * u * (3 - 2 * u)


def smooth(a, b, t):
    return ease((t - a) / (b - a))


def mix(a, b, t):
    return a + (b - a) * t


def alpha(color, k):
    return (color & 0xFFFFFF) | (round(255 * sat(k)) << 24)


def fade(c, k):
    return ((c >> 24) << 24) | sum(round(min(255, ((c >> b) & 255) * k)) << b for b in [0, 8, 16])


@lru_cache(maxsize=4000)
def flat(col, w):
    p = s.Paint(AntiAlias=True, Color=col)
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(s.Paint.kRound_Join)
        p.setStrokeCap(s.Paint.kRound_Cap)
    return p


def paint(col, w=0):
    if isinstance(col, int):
        return flat(col, w)
    p = s.Paint(AntiAlias=True)
    p.setShader(col)
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(w)
    return p


def grad(x, y, b, d, *cs):
    return s.GradientShader.MakeLinear([(x, y), (b, d)], cs)


def radial(x, y, r, *cs):
    return s.GradientShader.MakeRadial((x, y), max(0.001, r), cs)


@lru_cache(150)
def light_tile(hue):
    sf = s.Surface(128, 128)
    sf.getCanvas().drawCircle(64, 64, 64, paint(radial(64, 64, 64, hue, alpha(hue, 0.24), alpha(hue, 0))))
    return sf.makeImageSnapshot()


def glow(c, x, y, r, hue, k=0.5):
    if r < 1 or k < 0.003:
        return
    c.drawImageRect(
        light_tile(hue),
        s.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r),
        s.SamplingOptions(s.FilterMode.kLinear),
        s.Paint(Alphaf=sat(k)),
    )


def circ(c, x, y, r, v, w=0):
    if r > 0:
        c.drawCircle(x, y, r, paint(v, w))


def oval(c, x, y, rx, ry, v, w=0):
    if min(rx, ry) > 0:
        c.drawOval(s.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry), paint(v, w))


def rect(c, x, y, a, b, v, r=0, w=0):
    if min(a, b) <= 0:
        return
    bounds = s.Rect.MakeXYWH(x, y, a, b)
    if r:
        c.drawRoundRect(bounds, r, r, paint(v, w))
    else:
        c.drawRect(bounds, paint(v, w))


def line(c, x, y, q, b, v, w=1):
    c.drawLine(x, y, q, b, paint(v, w))


def poly(c, pts, v, w=0):
    pa = s.Path()
    pa.addPoly(pts, True)
    c.drawPath(pa, paint(v, w))


def stroke(c, pts, v, w=1):
    pa = s.Path()
    pa.addPoly(pts, False)
    c.drawPath(pa, paint(v, w))


def curve(c, x, y, a, b, d, e, color, w):
    p = s.Path()
    p.moveTo(x, y)
    p.quadTo(a, b, d, e)
    c.drawPath(p, paint(color, w))


@lru_cache(600)
def shape(path):
    import re

    p = s.Path()
    for cmd, args in re.findall(r"([MLQCZ])([^MLQCZ]*)", path):
        coords = list(map(float, args.replace(",", " ").split()))
        {"M": p.moveTo, "L": p.lineTo, "Q": p.quadTo, "C": p.cubicTo, "Z": p.close}[cmd](*coords)
    return p


def path(c, msg, v, w=0):
    c.drawPath(shape(msg), paint(v, w))


def at(c, x, y, k=1, ang=0):
    c.save()
    c.translate(x, y)
    if ang:
        c.rotate(ang)
    c.scale(k, k)


def star(c, x, y, r, v, a=0):
    at(c, x, y, r, a)
    path(c, "M0 -1 Q0 0 1 0 Q0 0 0 1 Q0 0 -1 0 Q0 0 0 -1Z", v)
    c.restore()


def led(c, x, y, r, color, k=0.85):
    glow(c, x, y, r * 5, color, k)
    circ(c, x, y, r, color)
    circ(c, x - 0.2 * r, y - 0.2 * r, r * 0.42, ICE)


def cog(c, x, y, r, z, a=0):
    at(c, x, y, 1, a)
    circ(c, 0, 0, r * 0.83, z, r * 0.19)
    for _ in range(12):
        rect(c, -0.108 * r, -r * 1.06, r * 0.216, r * 0.28, z)
        c.rotate(30)
    for _ in range(6):
        line(c, 0, 0, r * 0.77, 0, z, r * 0.125)
        c.rotate(60)
    circ(c, 0, 0, 0.21 * r, z)
    c.restore()


def numeral(c, x, y, n, h, v):
    # Seven-segment stencil.
    for tag, (a, b, q, d) in enumerate(
        [
            (-3, -5, 3, -5),
            (3, -5, 3, 0),
            (3, 0, 3, 5),
            (-3, 5, 3, 5),
            (-3, 0, -3, 5),
            (-3, -5, -3, 0),
            (-3, 0, 3, 0),
        ]
    ):
        if (
            str(tag)
            in ["012345", "12", "01643", "01236", "5612", "05623", "056432", "012", "0123456", "056123"][
                n % 10
            ]
        ):
            line(c, x + h * a / 10, y + h * b / 10, x + h * q / 10, y + h * d / 10, v, h * 0.15)
