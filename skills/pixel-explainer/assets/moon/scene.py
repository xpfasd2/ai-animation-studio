"""A pixel planetarium. Lengths are diagrammatic. Illumination is orthographic."""

import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw

W, H = 216, 384
GOLD = "#fff179"
ICE = "#87ecff"
INK = "#100e37"


def ease(x):
    q = min(1, max(0, x))
    return q * q * (3 - 2 * q)


def rim(d, x, y, r, c, outline=False):
    box = (x - r, y - r, x + r, y + r)
    if outline:
        d.ellipse(box, outline=c)
    else:
        d.ellipse(box, fill=c)


def spark(d, x, y, r, c):
    d.line((x - r, y, x + r, y), fill=c)
    d.line((x, y - r, x, y + r), fill=c)
    if r > 2:
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=c)
    if r >= 4:
        d.point((x, y), fill="#ffffff")


def triplet(s):
    return tuple(bytes.fromhex(s))


@lru_cache(None)
def backdrop(valley):
    stops = (
        [
            (0, "0a0e2d"),
            (88, "181749"),
            (162, "29307a"),
            (218, "60459a"),
            (245, "d76996"),
            (269, "feb78a"),
            (287, "313d74"),
            (384, "110f33"),
        ]
        if valley
        else [
            (0, "090b29"),
            (80, "121646"),
            (176, "212765"),
            (248, "263175"),
            (310, "201e54"),
            (384, "0a0d2d"),
        ]
    )
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for (ya, a), (yb, b) in zip(stops, stops[1:]):
        a, b = map(triplet, (a, b))
        for y in range(ya, yb):
            blend = (y - ya) // 4 * 4 / (yb - ya)
            rgb = tuple(round(i * (1 - blend) + j * blend) for i, j in zip(a, b))
            d.line((0, y, W - 1, y), fill=rgb)
    rng = random.Random(733)
    for j in range(540):
        x = rng.randrange(W)
        y = rng.randrange(252 if valley else H)
        color = rng.choice(["#909ad7", "#a68ace", "#515593", "#5958a4", "#494985", "#c7f3fc"])
        d.point((x, y), color)
    return im


def sky(valley, t):
    im = backdrop(valley).copy()
    d = ImageDraw.Draw(im)
    for n, (x, y) in enumerate(
        [
            (22, 87),
            (154, 95),
            (186, 134),
            (17, 205),
            (193, 222),
            (86, 73),
            (41, 201),
            (182, 18),
            (21, 44),
            (48, 14),
            (12, 152),
            (193, 266),
            (23, 272),
            (162, 343),
            (47, 359),
            (203, 372),
        ]
    ):
        r = round(1.6 + 1.5 * math.sin(n * 16 + t * 3.9))
        spark(d, x, y, r, [ICE, "#fff7a4", "#ff9fc2", "#f4f7ff"][n % 4])
    # A thin sweep of the Milky Way, using fixed stars with phased scintillation.
    rng = random.Random(118)
    for i in range(225):
        x = rng.randrange(216)
        y = round(201 - 0.61 * x + rng.gauss(0, 12))
        if not 78 < y < 240:
            continue
        if math.sin(t * 1.8 + i * 83) > 0.91:
            d.point((x, y), "#a99ddd")
        else:
            d.point((x, y), "#595795")
    if valley and 0.08 < t < 1.39:
        progress = ease((t - 0.08) / 1.31)
        x = round(219 - 92 * progress)
        y = round(67 + 49 * progress)
        for i, c in enumerate(["#596695", "#b4aaff", "#ffe198", "#ffffff"]):
            k = round((1 - i * 0.25) * min(28, progress * 90, 92 * (1 - progress)))
            d.line((x, y, x + k, y - round(0.51 * k)), c)
        spark(d, x, y, round(2 * math.sin(progress * math.pi)), GOLD)
    return im, d


@lru_cache(None)
def lunar_surface(r):
    # In the disk, z is depth toward the observer. The near-side texture
    # stays locked to Earth as the Sun direction turns.
    y, x = np.mgrid[-r : r + 1, -r : r + 1] / r
    z = np.sqrt(np.maximum(0.0, 1 - x * x - y * y))
    tex = np.zeros_like(x, dtype=np.int8)
    for cx, cy, a in [
        (-0.64, -0.34, 0.168),
        (-0.56, 0.34, 0.21),
        (-0.28, 0.6, 0.09),
        (0.1, 0.55, 0.18),
        (0.53, -0.4, 0.19),
        (0.32, -0.61, 0.085),
        (-0.1, -0.19, 0.15),
        (0.61, 0.12, 0.09),
        (0.60, 0.52, 0.12),
        (-0.17, -0.74, 0.086),
        (-0.74, 0.08, 0.05),
        (0.24, 0.23, 0.06),
    ]:
        k = ((x - cx) ** 2 + (y - cy) ** 2) / a**2
        tex[k < 1.11] = 1
        tex[k < 0.8] = -1
        tex[(k < 0.52) & (y < cy)] = -2
    # Small crater rims share the same disk coordinates across shots and zooms.
    craters = random.Random(11)
    for i in range(47):
        a = craters.random() * math.tau
        rad = math.sqrt(craters.random()) * 0.92
        cx, cy = rad * math.cos(a), rad * math.sin(a)
        size = craters.uniform(0.018, 0.062)
        limit = ((x - cx) / size) ** 2 + ((y - cy) / size) ** 2
        tex[(limit < 1.37) & (limit > 0.78)] = 1
        tex[limit <= 0.78] = -1
    # Keep the maria and an impact basin registered to the same face in
    # every shot, including the zoom from 53 to 61 pixels.
    if r >= 30:
        coast = np.sin(18*x + 9*y) + .6*np.cos(25*y - 7*x) + .3*np.sin(41*(x+y))
        seas = np.minimum.reduce([
            ((x + .27)/.51)**2 + ((y + .33)/.29)**2,
            ((x - .31)/.27)**2 + ((y + .13)/.22)**2,
            ((x + .61)/.17)**2 + ((y - .07)/.41)**2,
        ]) + .135*coast
        tex -= (seas < 1.0).astype(np.int8)
        tex -= (seas < .64).astype(np.int8)
        # A small central peak and broken ejecta rays surround the southern rim.
        dx, dy = x + .28, y - .6
        dist, az = np.hypot(dx, dy), np.arctan2(dy, dx)
        ray = np.cos(13*az + .9*np.sin(5*az) + 3*dist)
        tex[(ray > .86) & (dist > .09) & (dist < .34 + .09*coast)] += 1
        tex[(dist > .079) & (dist < .109)] = 2
        tex[dist < .065] = -2
        tex[dist < .027] = 1
    rng = np.random.default_rng(318)
    if r < 30:
        tex[rng.random(x.shape) < 0.023] = -1
    else:
        # Sample a fixed terrain field instead of changing noise as the disk grows.
        tex[(np.cos(119*x) * np.sin(146*y) > .948) & (tex == 0)] = -1
    return x, y, z, tex


MOON_COLORS = np.array(
    [
        triplet(s)
        for s in (
            "262455",
            "302f66",
            "39387a",
            "444382",
            "575392",
            "68639d",
            "dea051",
            "eeac56",
            "ffc75d",
            "ffe680",
            "fff49c",
            "fffcd2",
        )
    ],
    dtype="uint8",
)


def moon(im, cx, cy, r, angle, tilt=0):
    x, y, z, tex = lunar_surface(r)
    # The sun vector is (-sin(angle),0,cos(angle)). Positive dot products
    # are sunlit, so the projected fraction equals (1+cos(angle))/2.
    light = (-x * math.cos(tilt) + y * math.sin(tilt)) * math.sin(angle) + z * math.cos(angle)
    # Crater relief is most distinct at grazing angles. Keep the silhouette
    # and exact light/shadow boundary on the geometric sphere.
    if r >= 30:
        gy, gx = np.gradient(tex.astype(float))
        slope = gx * math.cos(tilt) - gy * math.sin(tilt)
        relief = np.rint(slope * 1.5 * np.clip(1 - np.abs(light) * 1.9, 0, 1))
        tex = np.clip(tex - relief.astype(np.int8), -3, 2)
    shade = np.where(z < 0.32, 1, np.where(z < 0.71, 2, 3))
    bright = np.where(light < 0.1, 1, np.where(light < 0.29, 2, np.where(light < 0.55, 3, 4)))
    indices = np.where(light > 1e-6, 6 + np.clip(bright + tex, 0, 5), np.clip(shade + tex, 0, 5))
    indices = np.where(z < 0.22, np.where(light > 1e-6, 11, 4), indices)
    layer = Image.fromarray(MOON_COLORS[indices])
    mask = Image.fromarray(((x * x + y * y) <= 1).astype("uint8") * 255)
    d = ImageDraw.Draw(im)
    if r > 20:
        # Pixelated outer aureole is behind the face. Protect the light rays and guides.
        for j in range(1, 7):
            for q in range(110):
                a = q * math.tau / 110
                if math.cos(a) > 0.15 or (j * q) % 7 < j - 1:
                    continue
                px = cx + round((r + j + 1) * math.cos(a))
                py = cy + round((r + j + 1) * math.sin(a))
                if tilt and (j < 3 or q % 2):
                    d.point((px, py), "#ac87be" if j < 3 else "#7773c3")
    rim(d, cx, cy, r + 1, "#14143e")
    im.paste(layer, (cx - r, cy - r), mask)


def valley(d):
    rng = random.Random(7)
    for y0, amp, c in [(252, 18, "#87539a"), (259, 14, "#543f89"), (265, 10, "#423577")]:
        for x in range(W):
            y = round(
                y0 + amp * (0.45 * math.sin(x * 0.079 + y0) + 0.55 * math.sin(x * 0.122)) + rng.random() * 2
            )
            d.line((x, y, x, 280), fill=c)
    d.rectangle((0, 270, 215, 383), fill="#373f82")
    for i in range(80):
        x = rng.randrange(W)
        y = rng.randrange(271, 319)
        d.line((x, y, x + rng.randrange(4, 28), y), fill=rng.choice(["#605fac", "#414f98", "#5c599e"]))
    for i in range(37):
        y = rng.randrange(270, 313)
        x = 65 + rng.randrange(-14, 15)
        d.line((x, y, x + rng.randrange(1, 16), y), fill=rng.choice(["#d881b4", "#ffc39a", "#9f69ab"]))
    d.polygon(
        [
            (0, 260),
            (33, 280),
            (90, 300),
            (113, 302),
            (155, 265),
            (184, 263),
            (215, 254),
            (215, 383),
            (0, 383),
        ],
        fill="#13163b",
    )
    for x in [0, 7, 12, 19, 23, 34, 43, 48, 57, 67, 78, 124, 134, 143, 192, 198, 207, 215]:
        y = round(301 - 0.53 * abs(x - 92))
        h = rng.randrange(12, 34)
        for i in range(3):
            w = (i + 2) * 2
            yy = y - h + i * h // 5
            d.polygon([(x, yy), (x - w, yy + h // 2), (x + w, yy + h // 2)], fill="#14163d")
        d.line((x, y - h, x, y + 6), fill="#14163d", width=2)
    # A tiny hillside observatory.
    d.rectangle((152, 246, 183, 267), fill="#14143b")
    d.rectangle((155, 247, 181, 262), fill="#655796")
    d.rectangle((155, 247, 165, 262), fill="#bb77a4")
    for i in (158, 167, 176):
        d.rectangle((i, 251, i + 3, 256), fill="#151b48")
        d.rectangle((i, 252, i + 2, 255), fill="#ffd77c")
    d.pieslice((152, 229, 182, 257), 180, 360, fill="#191b49")
    d.pieslice((154, 231, 180, 255), 180, 360, fill="#8374ba")
    d.pieslice((154, 231, 171, 255), 180, 360, fill="#eca1b9")
    d.rectangle((150, 243, 184, 246), fill=INK)


def telescope(d, u):
    # Rotate around the bearing, then run the drawtube forward to focus.
    q = ease((u - 0.04) / 0.44)
    a = 0.16 + (math.atan2(90, 80) - 0.16) * q + 0.085 * math.sin(math.pi * q)
    length = 23 + round(11 * ease((u - 0.36) / 0.24))

    def pos(along, across):
        return (
            162 + round(-along * math.cos(a) + across * math.sin(a)),
            240 - round(along * math.sin(a) + across * math.cos(a)),
        )

    def band(start, end, h, color):
        d.polygon([pos(start, h), pos(end, h), pos(end, -h), pos(start, -h)], fill=color)

    band(-4, length, 5, INK)
    band(6, length - 2, 3, "#648bba")
    band(7, length - 2, 1, "#d4f5ff")
    band(3, 20, 6, INK)
    band(4, 19, 4, "#915a95")
    band(4, 19, 2, "#f6a571")
    d.line((*pos(6, 3), *pos(17, 3)), "#fff4d3", 2)
    for start in (5, 16):
        band(start, start + 2, 5, "#60426f")
        band(start, start + 1, 4, GOLD)
    band(length - 3, length + 2, 7, INK)
    band(length, length + 1, 5, ICE)
    d.line((*pos(length + 1, 3), *pos(length + 1, 0)), "#ffffff")
    rim(d, 162, 240, 6, INK)
    rim(d, 162, 240, 4, "#928bc6")
    rim(d, 162, 240, 2, GOLD)
    flare = 1 - abs((u - 0.63) / 0.13)
    if flare > 0:
        spark(d, *pos(length + 1, 3), round(6 * flare), "#ffffff")


def banana(d, cx, cy, q):
    def poly(points, c):
        d.polygon([(round(cx + a * q), round(cy + b * q)) for a, b in points], fill=c)

    poly(
        [
            (-13, -31),
            (-6, -32),
            (-4, -25),
            (-7, -21),
            (-6, -10),
            (-1, -3),
            (9, 3),
            (22, 5),
            (28, 3),
            (32, 7),
            (26, 14),
            (16, 19),
            (4, 20),
            (-7, 18),
            (-17, 11),
            (-23, 0),
            (-23, -11),
            (-19, -19),
            (-13, -24),
        ],
        INK,
    )
    poly(
        [
            (-12, -29),
            (-7, -30),
            (-7, -26),
            (-10, -22),
            (-9, -10),
            (-3, 0),
            (8, 5),
            (23, 7),
            (29, 6),
            (25, 12),
            (15, 17),
            (4, 18),
            (-6, 15),
            (-15, 9),
            (-20, -1),
            (-20, -10),
            (-17, -17),
            (-11, -23),
        ],
        "#f59133",
    )
    poly(
        [
            (-12, -25),
            (-9, -24),
            (-9, -10),
            (-3, 0),
            (8, 5),
            (25, 7),
            (18, 11),
            (9, 13),
            (-5, 10),
            (-14, 3),
            (-17, -6),
            (-15, -16),
        ],
        "#ffdf4e",
    )
    poly(
        [(-10, -18), (-10, -11), (-5, -1), (3, 4), (14, 6), (7, 7), (-1, 4), (-8, -2), (-13, -12)],
        "#fff9b0",
    )
    poly([(-13, -29), (-8, -31), (-7, -26), (-11, -25)], "#994343")
    poly([(24, 6), (28, 5), (30, 7), (27, 10), (24, 9)], "#8c453b")


def sun_detail(d, y, t):
    # Trace two plasma arches from the visible solar limb. Only the
    # middle shot has room for this close view, to the left of the rays.
    for j in range(18):
        a = -.95 + j * .111
        end = a + .076
        r = 40 + 1.7 * math.sin(t*4 + j*1.7)
        points = [(-24+round(r*math.cos(k)), y+round(r*math.sin(k))) for k in (a, end)]
        d.line(points, "#ffb638" if j % 3 else "#fffbbb", 2)
    for k, a in enumerate((-.64, .60)):
        v = .5 + .5*math.cos(5*t + k*2.7)
        points = []
        for i in range(39):
            u = i/38
            b = a + .34*(u - .5)
            r = 56 + (14 + 11*v)*math.sin(math.pi*u)**.72
            points.append((-24+round(r*math.cos(b)), y+round(r*math.sin(b))))
        d.line(points, "#e35e4c", 4)
        d.line(points, "#ffc147", 2)
        i = int((t*.82 + k*.53) % 1 * 38)
        d.line(points[i:i+5], "#ffffca", 2)


def sunlight(d, start, end, y, t, small=False):
    base = "#ed984f" if not small else "#c07854"
    d.line((start, y, end - 2, y), fill=base, width=2 if not small else 1)
    r = 4 if not small else 3
    d.polygon([(end - r - 1, y - r), (end, y), (end - r - 1, y + r)], fill=GOLD)
    for x in range(start + int(t * 40) % 24, end - r - 1, 24):
        d.line((x, y, min(x + 6, end - r - 1), y), fill="#fff8c3", width=2 if not small else 1)


def earth(im, x, y, r, t):
    d = ImageDraw.Draw(im)
    rim(d, x, y, r + 2, "#111845")
    rim(d, x, y, r + 1, "#8bfaff")
    rim(d, x, y, r, "#3473e5")
    rim(d, x - 3, y - 2, r - 4, "#43c6fb")
    # Project the surface and a faster cloud deck on a polar globe. The
    # diagram looks down on the orbit. Daylight remains fixed on the left.
    v, h = np.mgrid[-r:r+1, -r:r+1] / r
    depth = np.sqrt(np.maximum(0, 1 - h*h - v*v))
    phi = np.arctan2(v, h) - .72 * t
    coast = np.cos(5*phi + 7*depth) + .8*np.sin(3*phi - 15*depth) + .43*np.sin(11*phi + 18*depth)
    clouds = np.cos(7*(phi - .19*t) - 27*depth) + .6*np.sin(4*phi + 32*depth - t)
    tone = np.where(coast > .42, 3, np.where(coast > .14, 2, np.where(depth > .54, 0, 1)))
    tone = np.where(clouds > 1.02, 4, tone)
    tone = np.where((depth < .24) | (depth > .98), 5, tone)
    colors = np.array([(37,108,221), (39,180,233), (68,215,186),
                       (169,236,123), (229,255,254), (123,239,255)], np.uint8)
    im.paste(Image.fromarray(colors[tone]), (x-r, y-r), Image.fromarray((depth > 0).astype('uint8')*255))
    # The sunlight in the orbital diagram comes from the left. Keep the same
    # terminator on the planet as on the little Moon, even when the view turns.
    night = im.crop((x, y - r, x + r + 1, y + r + 1))
    half = np.array(night)
    v, h = np.mgrid[-r : r + 1, 0 : r + 1]
    lit = v * v + h * h <= r * r
    dark = half.astype(float) * (0.23, 0.24, 0.43) + (16, 8, 35)
    edge = np.clip((h + 0.5) / 2.6, 0, 1)[:, :, None]
    half[lit] = (half * (1 - edge) + dark * edge)[lit]
    im.paste(Image.fromarray(half), (x, y - r))
    for j, i in zip(*np.where((coast > .34) & (coast < .62) & (depth > .25))):
        if i > r + 3:
            d.point((x + int(i) - r, y + int(j) - r), "#ffcf7a")
    d.arc((x - r - 2, y - r - 2, x + r + 2, y + r + 2), 134, 244, "#9edfff", 1)


def illumination(d, theta):
    """Read the lit fraction of the projected disk, including at quadrature."""
    fraction = (1 + math.cos(theta)) / 2
    x, y = 181, 226
    rim(d, x, y, 20, "#24204d")
    rim(d, x, y, 19, "#0e133a")
    for i in range(41):
        a = math.radians(135 + i * 6.75)
        def point(radius):
            return (round(x + radius*math.cos(a)), round(y + radius*math.sin(a)))
        d.line((point(15 if i % 5 == 0 else 17), point(18)),
               "#fff4aa" if i/40 <= fraction else "#535c98")
    d.arc((x-13,y-13,x+13,y+13),135,135+270*fraction,"#f8b255",2)
    a = math.radians(135 + 270*fraction)
    rim(d, round(x+16*math.cos(a)), round(y+16*math.sin(a)), 2, GOLD)
    # Five rows of hand-drawn pixel digits stay sharp at the native scale.
    glyphs = ("75557", "26227", "71747", "71717", "55711", "74717",
              "74757", "71122", "75757", "75717", "51245")
    for k, n in enumerate(str(round(100*fraction)) + "%"):
        for row, mask in enumerate(glyphs[10 if n == "%" else int(n)]):
            for j in range(3):
                if int(mask) & (4 >> j):
                    xx, yy = x-10 + k*8 + 2*j, y-4 + row*2
                    d.rectangle((xx, yy, xx+1, yy+1), "#ffe495" if k == 2 else "#f7f9ff")


def viewfinder(im, ex, ey, mx, my, theta):
    # The two tangents bound what the observer on Earth can see. They rotate
    # with the sightline, independently of the horizontal sunlight arrows.
    cx, cy = math.cos(theta), -math.sin(theta)
    ox, oy = ex + 18 * cx, ey + 18 * cy
    a = 13 * 13 / 49
    b = math.sqrt(13 * 13 - a * a)
    tips = [(round(mx - a * cx - side * b * cy), round(my - a * cy + side * b * cx)) for side in (-1, 1)]
    layer = ImageDraw.Draw(im, "RGBA")
    origin = (round(ox), round(oy))
    layer.polygon([origin, *tips], fill=(107, 224, 255, 47))
    for end in tips:
        layer.line([origin, end], fill=(165, 232, 255, 136))


def phase_dial(d, ex, ey, theta, mx, my):
    """Trace the Sun–Earth–Moon angle and the terminator's equator crossing."""
    # The two arms share Earth's centre. Only the Moon arm moves.
    def at(a, r):
        return round(ex + r * math.cos(a)), round(ey - r * math.sin(a))

    d.line((ex - 43, ey, ex - 20, ey), "#f9b960")
    d.line([at(theta, 21), at(theta, 36)], "#b1f6ff")
    d.arc((ex-30, ey-30, ex+30, ey+30), 180, 360 - math.degrees(theta), "#9369af", 3)
    d.arc((ex-30, ey-30, ex+30, ey+30), 180, 360 - math.degrees(theta), GOLD)
    for j in range(13):
        a = j * math.pi / 12
        if a >= theta:
            d.line([at(a, 27), at(a, 33 if j % 3 == 0 else 30)], "#fff0a3")
    rim(d, *at(theta, 30), 3, INK)
    rim(d, *at(theta, 30), 2, ICE)
    rim(d, *at(theta, 30), 1, "#ffffff")
    # Brackets move with the orbit, clear of the horizontal sunlight arrows.
    for angle in (-74, 58):
        d.arc((mx-16, my-16, mx+16, my+16), angle, angle+24, ICE, 2)
    # Track the lit width along the equator of the larger Earth-view disk.
    # At quadrature both sliders align with its vertical centreline.
    edge = 108 + round(43 * math.cos(theta))
    for side in (-1, 1):
        y = 254 + side * 48
        d.line((65, y, 151, y), "#676093", 2)
        if edge > 65:
            d.line((65, y, edge, y), "#ffbe62", 2)
        for j in range(9):
            x = round(65 + 86 * j / 8)
            d.line((x, y, x, y + side * (3 if j % 4 == 0 else 1)), "#e0defa")
        d.polygon([(edge-3, y+side), (edge+3, y+side), (edge, y-side*4)], GOLD)


def draw(shot, u, t):
    scene = shot["id"]
    labels = []
    im, d = sky(scene == "fruit", t)
    if scene == "fruit":
        # Two layers of fine clouds clear the observatory as the fruit swings in.
        for band, base in enumerate((214, 231)):
            for j in range(13):
                x0 = round((j * 63 + 7 * t * (band + 1)) % 271) - 42
                y0 = base + round(5 * math.sin(j * 59.8))
                length = 9 + (j * 37) % 31
                d.line((x0, y0, x0 + length, y0), "#9761ad" if band == 0 else "#df83ad")
                d.line((x0 + 5, y0 - 1, x0 + length - 3, y0 - 1), "#754ea3" if band == 0 else "#c879a8")
        valley(d)
        # A shooting star travels behind the moon on the opening beat.
        v = (t - 0.12) / 1.12
        if 0 < v < 1:
            for j in range(30):
                k = v - j * 0.0038
                if 0 < k < 0.965:
                    cx = round(207 - 130 * k)
                    cy = round(70 + 57 * k + 4 * k * k)
                    d.point((cx, cy), ("#fffee4", "#f8b4af", "#a898ec", "#7965b4")[j // 8])
            spark(
                d,
                round(207 - 130 * v),
                round(70 + 57 * v + 4 * v * v),
                round(2 * math.sin(v * math.pi)),
                ICE,
            )
        # Tiny suspended reflections, a luminous lens cap and the ridge path.
        for i in range(22):
            x0 = round(68 + 17 * math.sin(53 * i + t * 0.74))
            y0 = 273 + (i * 37) % 22
            w = round(1 + 3 * (1 + math.sin(t * 5 + 7 * i)))
            d.line((x0 - w, y0, x0 + w, y0), "#ffdf96" if i % 5 == 0 else "#a67ab6")
        telescope(d, u)
        # A broken reflection of the lit arc runs across the lake.
        for j in range(17):
            y0 = 270 + j
            width = 10 - j // 2
            xx = 70 + round(4 * math.sin(t * 3.1 + j * 2.27))
            d.line((xx - width, y0, xx + width, y0), ("#ffa26c", "#ffe09b", "#b7799e")[j % 3])
        for j in range(5):
            a = round(141 + 3 * math.cos(t + j * 0.54))
            b = round(253 + j * 4)
            rim(d, a, b, 1, "#ffcd71")
            d.point((a + 1, b), "#f79a76")
        x, y = 82, 150 - round(2 * math.sin(3 * u))
        moon(im, x, y, 54, math.radians(129), 0.31)
        if u > 0.12:
            v = ease((u - 0.12) / 0.35)
            q = 0.9 * v + 0.12 * math.sin(math.pi * v)
            if q > 0.1:
                banana(
                    d,
                    round(222 - 72 * v),
                    round(178 - 19 * math.sin(v * math.pi) + 2 * math.sin(t * 3)),
                    q,
                )
        if u > 0.44:
            spark(d, 177, 170, round(2 + math.sin(8 * t)), GOLD)
            spark(d, 146, 132, round(2 + math.cos(9 * t)), "#ffffff")
    elif scene == "light":
        x, y = 128, 181
        r = round(53 + 8 * ease(u / 0.36))
        for k, c in [
            (66, "#78416a"),
            (60, "#bd565a"),
            (56, "#eb703f"),
            (52, "#fc943f"),
            (47, "#ffcd53"),
            (43, "#fff281"),
        ]:
            rim(d, -24, y, k + round(math.sin(6 * t)), c)
        for j in range(14):
            a = j * math.tau / 14 + 0.15 * math.sin(t)
            if math.cos(a) < 0.398:
                continue
            length = 68 + 3 * math.sin(t * 4 + j)
            d.line(
                (
                    -24 + round(61 * math.cos(a)),
                    y + round(61 * math.sin(a)),
                    -24 + round(length * math.cos(a)),
                    y + round(length * math.sin(a)),
                ),
                "#ffaf4a",
                2,
            )
        sun_detail(d, y, t)
        for dy in [-49, -25, 0, 25, 49]:
            start = round(-24 + math.sqrt(66**2 - dy**2)) + 2
            end = round(x - math.sqrt(r * r - dy**2)) - 4
            sunlight(d, start, end, y + dy, t)
        moon(im, x, y, r, math.pi / 2)
        for xx, txt, c in [(95, "向阳面", GOLD), (161, "背光面", ICE)]:
            d.line((xx, 226, xx, 257), fill=c, width=1)
            rim(d, xx, 226, 2, INK)
            rim(d, xx, 226, 1, c)
            labels.append((xx, 267, txt, 10, c))
        labels.append((34, 111, "阳光", 10, GOLD))
    else:
        q = ease((u + 0.02) / 0.84)
        theta = math.radians(23 + 106 * q)
        ex, ey = 111, 164
        mx, my = round(ex + 67 * math.cos(theta)), round(ey - 67 * math.sin(theta))
        viewfinder(im, ex, ey, mx, my, theta)
        for k in range(7, 176, 6):
            d.arc((ex - 67, ey - 67, ex + 67, ey + 67), -k - 3, -k, "#8392d7", 1)
        for k in range(23, round(math.degrees(theta)) - 6, 2):
            a = math.radians(k)
            d.point((round(ex + 67 * math.cos(a)), round(ey - 67 * math.sin(a))), "#ffc978")
        for dy in [-10, 0, 10]:
            sunlight(d, 4, mx - 17, my + dy, t, True)
        # Line of sight links the planet to the same moon shown below.
        for k in range(20, 53, 6):
            rim(d, round(ex + k * math.cos(theta)), round(ey - k * math.sin(theta)), 1, ICE)
        # A moving pulse follows the sightline from the orbiting Moon to Earth.
        distance = 53 - 33 * ((t * 1.33) % 1)
        vx, vy = math.cos(theta), -math.sin(theta)
        for j, color in enumerate(("#fff9b2", "#a9dfff", "#6a94df")):
            a = distance + j * 1.9
            rim(d, round(ex + a * vx), round(ey + a * vy), 1, color)
        earth(im, ex, ey, 17, t)
        d.arc(
            (ex - 19, ey - 19, ex + 19, ey + 19),
            -math.degrees(theta) - 14,
            -math.degrees(theta) + 14,
            "#fff3a1",
            2,
        )
        moon(im, mx, my, 13, math.pi / 2)
        labels.extend([(27, 168, "阳光", 8, GOLD), (ex, 191, "地球", 8, ICE)])
        d.line((24, 202, 192, 202), fill="#757bc5")
        for k in [25, 191]:
            spark(d, k, 202, 2, "#a7c8ff")
        moon(im, 108, 254, 43, theta)
        phase_dial(d, ex, ey, theta, mx, my)
        illumination(d, theta)
        labels.extend(
            [
                (34, 254, "地面视角", 8, ICE, "small"),
                (181, 254, "凸月" if theta < 1.47 else ("弦月" if theta < 1.66 else "弯月"), 9, GOLD),
            ]
        )
        if u > 0.79:
            spark(d, 72, 220, round(1 + 3 * math.sin(math.pi * (u - 0.79) / 0.21)), GOLD)
    return im, labels
