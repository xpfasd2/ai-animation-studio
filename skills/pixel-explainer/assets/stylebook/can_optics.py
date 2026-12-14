"""Opening shot. Resolve an advancing drop on the actual painted can surface."""
from math import sin, cos, exp, pi, tau

import numpy as np
from PIL import Image
import skia as sk

if __package__:
    from .condensate import GLASS
    from .refine_first import _ink, _smooth, alpha, arc, oval, poly, star
else:
    from condensate import GLASS
    from refine_first import _ink, _smooth, alpha, arc, oval, poly, star


# Rail x, shoulder, rolled base, and optical radius in each can's local coordinates.
# The short factory tank has its origin on the belt. The four Pillow props use
# the middle of their unrotated component as the origin.
RAILS = (
    None,
    (-84, -135, 143, 17), (-65, -123, 129, 22), (-70, -124, 129, 21),
    (-73, -124, 133, 21), (-74, -131, 125, 20), (-81, -132, 127, 18),
    (-88, -128, 137, 23), (-93, -127, 149, 19), (-81, -143, 148, 21),
    (-73, -119, 130, 20), (-76, -133, 144, 22), (-73, -133, 138, 23),
    (-82, -137, 139, 20), (-77, -132, 139, 20), (-78, -131, 137, 21),
    (-78, -121, 155, 20), (-69, -81, 84, 16), (-57, -128, 126, 17),
    (-64, -127, 132, 26), (-72, -133, 129, 20), (-68, -107, 110, 19),
    (-64, -115, 120, 19), (-60, -104, 107, 18), (-30, -44, 42, 8),
    (-51, -88, 82, 17), (-51, -160, -22, 17), (-57, -94, 97, 18),
    (-76, -98, 114, 17), (-71, -133, 139, 22), (-72, -124, 130, 23),
)


def _travel(t, n):
    # Two stops. A slower departure followed by a short stick-slip at the seam.
    t -= (n % 5 - 2) * 0.067
    a = _smooth((t - 0.26) / 1.08)
    b = _smooth((t - 1.66) / 1.17)
    return 0.46 * a + 0.54 * b, t


def _refract(c):
    """Sample the printed label inside the bead before painting any highlights."""
    matrix = c.getTotalMatrix()
    px, py = matrix.mapXY(0, 0)
    radius = int(matrix.getMaxScale() * 23) + 2
    w = radius * 2
    pixels = np.empty((w, w, 4), dtype=np.uint8)
    info = sk.ImageInfo.MakeN32Premul(w, w)
    ox, oy = round(px) - radius, round(py) - radius
    if not c.readPixels(info, pixels, pixels.strides[0], ox, oy):
        return
    # The enlarged central field moves with the printed surface beneath it.
    image = sk.Image.fromarray(pixels, colorType=info.colorType(), alphaType=info.alphaType())
    c.save()
    c.resetMatrix()
    c.translate(px, py)
    c.scale(1.67, 1.67)
    c.drawImage(image, ox - px, oy - py, sk.SamplingOptions(sk.FilterMode.kLinear))
    c.restore()


def _lens(c, n, x, y, r, stretch, t, focus=False):
    if r < 0.45:
        return
    _, color, edge, light = GLASS[n]
    c.save()
    c.translate(x, y)
    c.scale(r / 20 / stretch, r / 20 * stretch)
    # Pin the contact shadow to the wetting perimeter, below the high-key edge.
    faceted = n in (7, 14, 23, 27)
    if faceted:
        sides = 6 if n in (7, 23) else 8
        pts = [(21 * cos(tau * j / sides), 21 * sin(tau * j / sides)) for j in range(sides)]
        shape = sk.Path().addPoly(pts, True)
    else:
        shape = sk.Path.Circle(0, 0, 20)
    c.save()
    c.clipPath(shape, sk.ClipOp.kDifference, True)
    for dy, opacity in [(4.7, 0.21), (2.4, 0.33)]:
        oval(c, 2.1, dy, 20.3, 20, alpha(edge, opacity))
    c.restore()
    c.save()
    c.clipPath(shape, True)
    if focus and n != 6:
        _refract(c)
    glaze = sk.Paint(AntiAlias=True)
    glaze.setShader(sk.GradientShader.MakeLinear(
        [(-4, -20), (3, 20)],
        [alpha(edge, 0.88), alpha(color, 0.35), alpha(color, 0.87), alpha(light, 0.98)],
        [0, 0.48, 0.78, 1],
    ))
    c.drawPath(shape, glaze if n != 6 else _ink(alpha(color, 1)))
    if faceted:
        for k, pt in enumerate(pts):
            poly(c, [pt, pts[k - 1], (-6, -3)], alpha((color, light, edge)[k % 3], 0.59))
    if n in (3, 10, 11, 16, 29):
        for k in range(5):
            c.drawLine(-22, -11 + k * 4, 11, -23 + k * 4, _ink(alpha(edge, 0.55), 1))
    if n == 15:
        for i in range(12):
            arc(c, 0, 0, 16, 16, i * 30, 16, alpha(light, 1), 1.5)
    elif n not in (6, 7, 14, 23, 27):
        arc(c, 0, 0, 16, 16, 16, 101, alpha(light, 1), 2.7)
        arc(c, 0, 0, 17, 17, 198, 89, 0xBEFFFFFF, 1.5)
    c.restore()
    width = 3.1 if n in (1, 7, 17, 20, 21, 26, 28) else 1.4
    c.drawPath(shape, _ink(alpha(edge, 0.94), width))
    if n in (3, 4, 5, 9, 11, 18, 25, 30):
        arc(c, 0, 0, 20.5, 20.5, 213, 195, alpha(light, 0.94), 1.7)
    dx = 2.3 * sin(t * 3.6 + n)
    oval(c, -7 + dx, -8, 5.8, 4.7, 0xFEFFFFFF)
    if n != 6:
        oval(c, 1 + dx, -13, 2.3, 1.7, 0xF0FFFFFF)
    c.restore()


def opening(c, n, seconds):
    if not 0 <= seconds < 3.5:
        return
    x, top, bottom, size = RAILS[n]
    p, t = _travel(seconds, n)
    _, color, edge, light = GLASS[n]

    def track(q):
        # Small lateral detours around the raised print and down to the rolled seam.
        bend = 0.11 if n in (1, 8, 13, 28) else 0.28
        roll = 0.12 if n in (8, 9, 11, 12, 13, 16, 26) else 0.57
        curve = bend * sin(tau * q + n) + roll * _smooth((q - 0.69) / 0.28)
        return x + size * curve, top + q * (bottom - top)

    px, py = track(p)
    radii = [0.70, 0.52, 0.54]
    area = radii[0] ** 2
    wake = sk.Path().moveTo(*track(0))
    for j in range(1, 20):
        wake.lineTo(*track(p * j / 19))
    # The light strip grows only behind the contact point.
    if p:
        c.drawPath(wake, _ink(alpha(color, 0.21), size * 0.97))
        c.drawPath(wake, _ink(0x58FFFFFF, size * 0.26))
        for j in range(7):
            q = 0.112 * j
            sx, sy = track(q)
            r = size * (0.12 + 0.045 * cos(4 * j)) * _smooth((p - q - 0.08) * 19)
            if r > 0.25:
                sx += (1 if j % 2 else -1) * size * 0.42
                oval(c, sx, sy + 1, r + 0.3, r + 0.3, alpha(edge, 0.52))
                oval(c, sx, sy, r, r, alpha(light, 1))
                oval(c, sx - 0.22 * r, sy - 0.36 * r, r * 0.52, r * 0.43, 0xFFFFFFFF)

    for i, q in enumerate((0.46, 0.835)):
        sx, sy = track(q)
        radius = size * radii[i + 1]
        transfer = _smooth((py - sy + size * 1.12) / (size * 1.11))
        area += transfer * radii[i + 1] ** 2
        _lens(c, n, sx + (px - sx) * transfer, sy + (py - sy) * transfer,
              radius * (1 - transfer) ** 0.5, 1, t)

    # Pinning interrupts the fall and releases a damped wobble at the lower rim.
    squash = 0
    for snap in (1.34, 2.83):
        age = max(0, t - snap)
        squash += sin(age * 26) * exp(-6 * age)
    speed = abs(p - _travel(seconds - 0.04, n)[0])
    stretch = 1 + 3.4 * speed - 0.25 * squash
    _lens(c, n, px, py, size * area ** 0.5, stretch, t, True)
    if n != 6:
        flash = max(0, 1 - min(abs(t - 1.42), abs(t - 2.92)) * 4.3)
        star(c, px - 0.61 * size, py - 0.57 * size, size * 0.81 * flash, 0xFFFFFFFF)
    if n == 4:
        for i in range(4):
            arc(c, px, py, 26, 26, 90 * i + 60 * t, 36, 0xFFFFDF82, 1.7)


def prop_water(im, n, t):
    if not 0 <= t < 3.5:
        return
    original = np.array(im.convert("RGBA"))
    surface = sk.Surface(original, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType)
    c = surface.getCanvas()
    c.translate(im.width / 2, im.height / 2)
    c.scale(2, 2)
    opening(c, n, t)
    im.paste(Image.fromarray(original).convert(im.mode))
