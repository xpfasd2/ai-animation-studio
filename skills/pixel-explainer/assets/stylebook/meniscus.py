"""A single moving meniscus for the interval around drop contact.

The tangent to the wall is local x. The two caps share one outline once their
edges touch. Normalize the profile's projected area before applying the recoil.
"""
from contextlib import contextmanager
from math import cos, exp, pi, sin, sqrt, tau

from PIL import Image
import skia as sk

if __package__:
    from .refine_first import _ink, _smooth, alpha, arc, oval, poly
else:
    from refine_first import _ink, _smooth, alpha, arc, oval, poly


# Water, shadow, reflected light. Preserve the plate's spot colors.
INKS = (
    None,
    (0x05C2FF, 0x21162F, 0xFFF356), (0xA1CECB, 0x376D71, 0xFFF5DA),
    (0x244537, 0x8ED0BB, 0xFDF1B2), (0x2F8EB4, 0xA9FCFF, 0xFFDE7D),
    (0x4452D9, 0x6FFAFF, 0xF499FF), (0x254DD1, 0x254DD1, 0xFFFAE7),
    (0x63BCCA, 0x315C79, 0xFFF5D8), (0x49B7E6, 0x163977, 0xD7F9FF),
    (0x199AC1, 0x321733, 0xFFDFA6), (0x95BEB3, 0x264F40, 0xFFF1BB),
    (0x85817D, 0x151516, 0xFFF5D2), (0x008CC1, 0x052863, 0x63FFE0),
    (0x247998, 0x602C29, 0xFFE2A1), (0x48A4C0, 0x131633, 0xFFE39A),
    (0x55B6C9, 0x17386A, 0xFFD089), (0x6D9AB0, 0x203B50, 0xFFF0CE),
    (0x8BD4C6, 0x292032, 0xFFF6D3), (0x1F9892, 0x103331, 0xFFE09B),
    (0x72D4E9, 0x407F9F, 0xF3FFF7), (0x9B77E7, 0x422071, 0x70FFDC),
    (0x589C8A, 0x672624, 0xFBE6AD), (0x8DC4E7, 0x112E80, 0xFFFFFF),
    (0x59AF9D, 0x1A524C, 0xFFC06A), (0x93C437, 0x122B23, 0xCFFA56),
    (0x386DDB, 0x171C53, 0x3FF3FF), (0x288CF7, 0x133759, 0x70FFC8),
    (0x638FDD, 0x37599F, 0xDEFFFF), (0x28D6EB, 0x191539, 0xFE6CA0),
    (0x5A5A5A, 0xF2F2F2, 0xE2E2E2), (0x4265C9, 0x1A385C, 0x4FFEE8),
)


def _profile(d):
    """Symmetric cross section. Smooth the cusp as the liquid bridge widens."""
    soften = 0.33 * sin(d * pi)
    right = []
    for i in range(49):
        x = (1 + d) * sin(i * pi / 96)
        y = sqrt(max(0, 1 - (x - d) ** 2))
        if 0 < x < d and soften > 0:
            # Horizontal slope at the waist, returning to the spherical lobe.
            delta = sqrt(x * x + soften * soften) - soften
            y = sqrt(max(0, 1 - (d - delta) ** 2)) * (1 - x/d) + y * (x/d)
        right.append((x, y))
    top = [(-x, y) for x, y in right[:0:-1]] + right
    area = sum((b-x) * (a+y) for (x,y),(b,a) in zip(top, top[1:]))
    return top + [(x, -y) for x, y in reversed(top)], sqrt(2 * pi / area)


def _paint(c, n, age, r, gap):
    fill, rim, sun = INKS[n]
    half = n in (4, 5, 6)
    depth = 0 if half else 0.815 if n in (1, 2, 3, 7, 8) else 1
    height = 0.81 if half else 1
    # Time is in fractions of a four-second shot. Contact precedes the
    # caption change, which coincides with the first unified lens.
    grow = _smooth((age + 0.35) / 0.20)
    join = _smooth((age + 0.15) / 0.15)
    d = 1 - join
    outline, width = _profile(d)
    rr = r * width * (0.76 + 0.24 * grow)
    recoil = max(0, age)
    spring = 1 + 0.16 * cos(49 * recoil) * exp(-12 * recoil) * join
    if n <= 16:
        spring = 1 + 0.16 * join * (1 - _smooth(recoil / 0.034))
        spring -= 0.15 * sin(48 * recoil) * exp(-13 * recoil)
    c.save()
    c.clipRect(sk.Rect.MakeLTRB(-4 * r, -4 * r, 4 * r, 0), True)
    c.scale(spring, 1 / spring)
    radius = rr * height
    cy = -radius * depth
    if age < -0.15:
        # Tiny gap closes exactly when the two rims meet.
        dx = r + (gap - r) * 0.33 * (1 - grow)
        shapes = [sk.Path().addOval(sk.Rect.MakeXYWH(k * dx - rr, cy - radius,
                                                     2 * rr, 2 * radius)) for k in (-1, 1)]
        centers = [-dx, dx]
    else:
        shapes = [sk.Path().addPoly([(rr * x, cy - radius * y) for x, y in outline], True)]
        centers = [-rr * d, rr * d]

    # A short contact shadow shrinks with the footprint.
    for x in centers:
        oval(c, x, -0.25, rr * (0.88 if half else 0.57), r * 0.085, alpha(rim, 0.46))

    bold = n in (1, 7, 14, 17, 20, 21, 24, 26, 28)
    stroke = (0.13 if bold else 0.048) * r
    for shape in shapes:
        paint = _ink(alpha(fill, 1))
        if n not in (3, 4, 6, 7, 10, 17, 21, 24, 27, 29):
            paint = sk.Paint(AntiAlias=True)
            paint.setShader(sk.GradientShader.MakeLinear(
                [(-rr * 0.38, cy - radius), (rr * 0.16, cy + radius * (0.9 if depth else 0))],
                [alpha(sun, 1), alpha(fill, 1), alpha(rim, 1), alpha(fill, 1)],
                [0, 0.29, 0.83, 1],
            ))
        c.drawPath(shape, paint)
        c.drawPath(shape, _ink(alpha(rim, 1), stroke))

    # Shading clipped to the union prevents the internal seam and the extra
    # dark circle normally left when two sprites overlap.
    mask = sk.Path()
    for path in shapes:
        mask.addPath(path)
    c.clipPath(mask, True)
    for j, x in enumerate(centers):
        gain = 1 if not j else 1 - join
        if gain <= 0.005:
            continue
        c.save()
        c.translate(x, cy)
        c.scale(rr / 32, radius / 32)
        bright = alpha(sun, gain)
        if n in (7, 14, 23, 27):
            for i in range(8):
                a = i * pi / 4
                tri = [(-3, -7), (42*cos(a), 42*sin(a)),
                       (42*cos(a+pi/4), 42*sin(a+pi/4))]
                poly(c, tri, alpha((rim, sun, fill)[i % 3], gain * 0.52))
        elif n in (2, 3, 10, 11, 16, 29):
            for i in range(5):
                h = i * 3.6 + 4
                c.drawLine(-31, h+7, 25, h-4, _ink(alpha(rim, gain * 0.6), 1.3))
            if n == 11:
                for i in (-1, 1):
                    c.drawLine(-33, 6*i, 29, 6*i-10, _ink(alpha(sun, gain * 0.7), 3.3))
        elif n in (4, 5, 12, 18, 20, 25, 30):
            for off in (0, 7):
                arc(c, 0, 0, 25-off, 25-off, -158 + 96 * age, 142 - off * 6, bright, 1.6)
            if n == 4:
                arc(c, 0, 0, 7, 31, 183, 174, bright, 1)
        elif n == 15:
            for i in range(14):
                arc(c, 0, 0, 27, 27, i * 360 / 14, 16, bright, 2)
        elif n in (1, 13, 17, 21, 22, 26, 28):
            for i in range(3):
                oval(c, 18 + 3*sin(i), 6*i-9, 1.7, 1.7, bright)
        if not half:
            arc(c, 0, 0, 23, 22, 29, 106, bright, 3.6)
        sx = (-10 if not j else 10) + 2.4 * sin(17 * age)
        sy = -16 if half else -12
        white = alpha(sun if n in (3, 6, 21, 24, 29) else 0xFFFFFF, gain)
        oval(c, sx, sy, 8.5, 6.7, white)
        if n not in (6, 24):
            oval(c, sx + 10, sy - 7, 3.2, 3, white)
        c.restore()
    # Narrow band of transmitted light spreads across the joining surface.
    if 0 < join < 1 and n not in (6, 24):
        flash = sin(pi * join)
        arc(c, 0, cy - 0.06 * radius, rr * (0.1 + join), radius * 0.41,
            201, 138, alpha(sun, 0.9 * flash), 0.095 * rr)
    c.restore()


@contextmanager
def joining(c, n, phase, at, x, y, size, gap, horizontal=False):
    """Hand off from each plate's native growing beads, then back to its runout."""
    age = phase - at
    mix = _smooth((age + 0.305) / 0.085) * _smooth((0.104 - age) / 0.068)
    if mix == 0:
        yield
        return
    raster = isinstance(c, Image.Image)
    if raster:
        scale = 1 if n == 24 else 2
        w = int(size * 4 * scale)
        box = (round(x * scale) - w, round(y * scale) - w,
               round(x * scale) + w, round(y * scale) + w)
        under = c.crop(box)
    else:
        if mix < 1:
            # Composite on a transparent layer so the two contributions add to
            # full coverage at the hand-off, even against very dark ink.
            c.saveLayer(None, None)
        c.saveLayerAlpha(None, round(255 * (1 - mix)))
    try:
        yield
    finally:
        if not raster:
            c.restore()

    if raster:
        surface = sk.Surface(2 * w, 2 * w)
        canvas = surface.getCanvas()
        canvas.clear(sk.ColorTRANSPARENT)
        canvas.translate(w, w)
        canvas.scale(scale, scale)
    else:
        canvas = c
        canvas.save()
        canvas.translate(x, y)
        if mix < 1:
            canvas.saveLayer(None, sk.Paint(Alphaf=mix, BlendMode=sk.BlendMode.kPlus))
    canvas.rotate(-15.91 if n == 30 else 0 if horizontal else 90)
    _paint(canvas, n, age, size, gap)
    if raster:
        layer = Image.fromarray(surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType))
        under.paste(layer.convert(under.mode), (0, 0), layer)
        out = Image.blend(c.crop(box), under, mix)
        if n == 24:
            lcd = Image.new("P", (1, 1))
            lcd.putpalette([207,250,86, 147,196,55, 71,134,49, 18,43,35] * 64)
            out = out.quantize(palette=lcd, dither=Image.Dither.NONE).convert("RGB")
        c.paste(out, box)
    else:
        canvas.restore()
        if mix < 1:
            canvas.restore()
            canvas.restore()
