"""A vapor tracer rebounds from warm metal, then settles on a cooling surface.

Local +x is the air-side normal. Anchor the cooling front and the final
approach at a real condensation site from each plate. Measurements use
the common 540-wide design grid, including the LCD's 2-unit pixels.
"""
from functools import wraps
from math import cos, sin, radians, pi, tau

from PIL import Image
import skia as sk

if __package__:
    from .refine_first import _ink, _smooth, alpha, arc, oval, poly, star
else:
    from refine_first import _ink, _smooth, alpha, arc, oval, poly, star


# Site x/y, surface angle, clearance, seed radius, first sub-18 reading,
# and the plate's outline, oxygen, highlight and cool-side colors.
SITES = (
    None,
    (144, 411, 0, 111, 12, 16.54, "21162f ff3d45 fff6b0 0098ff"),
    (191, 608, -90, 116, 12, 16.54, "244744 328e87 fffbe0 72d3c4"),
    (125, 411, 0, 72, 12, 16.54, "fcf8d3 f88054 fffde8 6ae6cd"),
    (187, 432, 0, 80, 13, 16.53, "c2f4ff 185597 fdc657 4beafd"),
    (164, 435, 0, 90, 13, 16.53, "051742 f75abc fff4bd 46edff"),
    (143, 443, 0, 88, 13, 16.53, "171717 2450c8 fff8de 2450c8"),
    (173, 387, 0, 75, 12, 16.08, "844127 42abac fff6cc 3b9da0"),
    (141.36, 377.4, 8, 88, 14, 16.08, "124775 239ef3 fff8d1 9af4ff"),
    (153, 442, 0, 109, 16, 16.55, "36152c 2379a2 ffdcb6 99ecff"),
    (176, 533, -90, 122, 20, 16.5, "385943 8fc1a5 fffbe7 58aa99"),
    (159, 398, 0, 59, 8, 16.51, "130f10 dc2e23 fff4d9 ccced4"),
    (128, 538, -90, 108, 22, 16.51, "00335a 3fefd6 fefbd9 24f1ce"),
    (187, 434.25, 0, 53, 7, 16.51, "552a17 bc3922 fff4c9 3b9eb4"),
    (178, 548, -90, 64, 21, 16.34, "150f2d dc4450 ffdf91 72e3ff"),
    (178, 580, -90, 113, 21, 16.34, "ffc793 db695b fff8d8 7ce0ff"),
    (178, 546, -90, 71, 21, 16.34, "393641 cc603a fff2d0 619ec5"),
    (167, 417, 0, 64, 11, 16.59, "311529 e35034 fff6cc 39c4cc"),
    (156, 419, 0, 60, 12, 16.45, "5c301a f5864e ffe69e 55f3ea"),
    (98, 549, -90, 164, 19, 16.58, "356785 fa6357 fff9dc 52bfe9"),
    (186, 549, -90, 49, 14, 16.5, "321647 f44a8e ffed87 4eeffd"),
    (91, 540, -90, 143, 21, 16.48, "58250c c64a27 ffe5a0 65afa4"),
    (199, 432, 0, 39, 9, 16.5, "103269 4c88b8 fffff1 4da5db"),
    (135, 543, -90, 127, 19, 16.46, "733128 ad5837 ffe7a5 6dc7b1"),
    (150, 335, 0, 90, 8, 16.42, "162f1d 538333 cffa56 346837"),
    (153, 371, 0, 81, 9, 16.68, "00264f f54262 ffe55f 23f4f9"),
    (135, 517, -90, 154, 18, 16.63, "084472 ff6830 fff6ce 05c1fd"),
    (159, 549, -90, 153, 24, 16.52, "24528f fb7a40 fff0c4 4fc4ff"),
    (140.4, 399.9, -3.5, 86, 11, 16.41, "211532 ff2196 ffff9a 37ecff"),
    (174, 550, -90, 120, 17, 16.48, "613411 ffc56c fff3a4 ffd069"),
    (167, 564.65, -105.91, 132, 17, 16.5, "193658 82ffce ffec6c 6dfff4"),
)


def trace(c, n, t, length, seed, threshold, swatch):
    rim, body, light, water = [int(x, 16) for x in swatch.split()]
    flat = n in (1, 6, 11, 17, 21, 24, 28)
    glass = n in (5, 8, 9, 12, 19, 20, 25, 30)
    facets = n in (7, 14, 23, 27)
    engraved = n in (2, 3, 4, 10, 15, 16, 18, 22, 29)

    # Keep the previous and next cuts intact, including the held transition frame.
    gain = _smooth((t - 14.15) / .38) * _smooth((18.92 - t) / .48)
    if gain == 0:
        return

    def tone(col, v=1):
        return alpha(col, gain * v)

    def line(x, y, z, w, col, size, v):
        c.drawLine(x, y, z, w, _ink(tone(col, v), size))

    def sphere(x, y, r, paint, v, shine=True):
        if r < .3:
            return
        edge = max(.8, r * (.16 if flat else .105))
        if facets:
            points = [(x + r*cos(i*tau/6), y + r*sin(i*tau/6)) for i in range(6)]
            poly(c, points, tone(paint, v))
            for j, a in enumerate(points):
                b = points[(j+1) % 6]
                poly(c, [a, b, (x+.22*r, y-.13*r)], tone(light if j > 2 else rim, v*(.18+.11*(j%3))))
                line(*a, *b, rim, edge, v)
        else:
            c.drawCircle(x, y, r, _ink(tone(paint, v)))
            c.drawCircle(x, y, r, _ink(tone(rim, v), edge))
            if not shine or n in (6, 24):
                return
            if engraved:
                for i in range(-2, 3):
                    h = i * r * .26
                    line(x-r*.59, y+h, x+r*.08, y+h-r*.16, rim, r*.075, v*.52)
            elif not flat:
                arc(c,x,y,r*.78,r*.76,18,119,tone(rim,.4*v),r*.27)
            oval(c, x-r*.28, y-r*.38, r*.28, r*.18, tone(light, .94*v))
            if glass:
                arc(c,x,y,r*.84,r*.84,1,64,tone(light,.91*v),r*.09)

    # Color travels in the metal before anything condenses on its outside.
    cool = _smooth((t - threshold + .94) / 1.18)
    limit = {12: 60, 19: 56, 21: 31, 26: 76}.get(n, 84)
    extent = 18 + (limit-18)*cool
    # An illuminated patch spreads from the contact point as the wall cools.
    for j in range(12):
        oval(c, 0, 0, (12-j)*2.4, extent*(1-.02*j), tone(water, .049*cool))
    pulse = sin(pi*_smooth((t-threshold+.33)/1.61))
    for side in (-1, 1):
        for j in range(3):
            blend = _smooth((t-threshold+.21-j*.09)/1.04)
            yy = side*(10+(limit-12)*blend)
            line(-4, yy, -4, yy-side*7, light, 3-j*.45, pulse*(1-j*.2))
    for j in range(9):
        half = extent * (1 - .021*j)
        line(-1-j, -half, -1-j, half, water if cool > .57 else body, 1.5, .59-.056*j)
    for side in (-1, 1):
        line(-1, 0, -1, side*extent, rim, 2.7, .81)
        line(0, 0, 0, side*extent, light, 1.25, .84)
        if n in (3, 4, 15, 18, 24, 25, 26):
            for j in range(1, 9):
                y = side * j * 9
                line(-8,y,-3,y,light,1.45,.84*_smooth((extent-abs(y))*.2))

    # The tracked molecule approaches twice and keeps both bonds intact.
    warm_hit = 15.12
    impact = threshold + .29
    age = t - impact
    size = min(14, length*.153)
    reach = length - size*2.16
    start = 29 if n in (19, 21, 26, 30) else -34

    def path(s):
        if s < warm_hit:
            p = min(1, (warm_hit - s)/.83)
            return size*1.13 + reach*p, start*(1+p*.69)
        if s < impact:
            p = (s - warm_hit) / (impact - warm_hit)
            return size*1.13 + reach*sin(pi*p), start*(1-p) + 14*sin(pi*p)
        return size*1.13 * (1 - .6*_smooth((s-impact)/.18)), 0

    x, y = path(t)
    show = 1 - _smooth(age/.24)
    if show > 0:
        for j in range(14):
            xx, yy = path(t - .032*(j+1))
            dot = size*(.54-.034*j)
            c.drawCircle(xx, yy, dot, _ink(tone(body, (.57-.039*j)*show)))
        if glass:
            for j in range(4):
                c.drawCircle(x, y, size*(1.2+.2*j), _ink(tone(water, show*.078)))
        # The warm rebound produces two expanding arcs on the air side.
        beat = _smooth((t-warm_hit)/.57)
        if 0 < beat < 1:
            for j in range(2):
                radial = size*(1+beat*(2.44-.56*j))
                arc(c, 0, start, radial, radial, -72, 144,
                    tone(rim if j else light, .89*sin(pi*beat)), 1.6+j)
        turn = .74*sin((t-warm_hit)*3.68)
        r = size*(1-.62*_smooth(age/.19))
        for b in (-1, 1):
            angle = turn + b*radians(52.25)
            xx, yy = x+1.58*r*cos(angle), y+1.58*r*sin(angle)
            line(x, y, xx, yy, rim, .4*r, show)
            sphere(xx, yy, .54*r, light, show, False)
        sphere(x, y, r, body, show)
    if age < 0:
        return

    # Two advancing contact lines bracket the patch. Beads follow the
    # front in order, with smaller satellites forming between them.
    wave = _smooth(age/1.31)
    for side in (-1, 1):
        tip = side*(9+wave*(limit-15))
        glow = _smooth(age/.2)*(1-_smooth((age-1.01)/.6))
        if glass:
            oval(c, 0, tip, 9, 13, tone(water,.3*glow))
        if facets or n in (1, 5, 9, 13, 17, 18, 20, 28, 30):
            star(c, 2, tip, 10*glow, tone(rim, glow))
            star(c, 2, tip, 8*glow, tone(light, glow))
        else:
            line(-6,tip-4,0,tip,light,1.8,glow)
            line(0,tip,-6,tip+4,light,1.8,glow)
        for j, pos in enumerate((21, 35, 46, 63)):
            if pos + 6 > limit:
                continue
            growth = _smooth((wave*73-pos+15)/19)
            r = (3.2, 5.7, 2.1, 4.7)[j]*growth
            if r > .2:
                sphere(.92*r, side*pos, r, water, .95)
    # Submit the tracer to the plate's native bead as it grows.
    blend = _smooth(age/.16)*(1-_smooth((age-.79)/.57))
    r = seed*(.33+.67*_smooth(age/1.22))
    if blend > 0:
        sphere(r*.93, 0, r, water, blend)
        if glass:
            star(c, r*1.46, -r*.53, 10*sin(pi*_smooth(age/1.23)), tone(light, blend))


def cooling(draw):
    @wraps(draw)
    def frame(n, idx, u, t):
        image = draw(n, idx, u, t)
        if idx != 4 or t <= 14.15 or t >= 18.92:
            return image
        x, y, degrees, length, radius, threshold, ink = SITES[n]
        if n == 13:
            degrees = -2 + 1.7*sin(t*.78)
            a = radians(degrees)
            x, y = 270-83*cos(a)+48.75*sin(a), 483-83*sin(a)-48.75*cos(a)
        # Draw an isolated local tile. Keep the four-color LCD grid discrete.
        scale = .5 if n == 24 else 2
        tile = int(400*scale)
        panel = sk.Surface(tile, tile)
        c = panel.getCanvas()
        c.clear(sk.ColorTRANSPARENT)
        c.translate(tile/2, tile/2)
        c.scale(scale, scale)
        c.rotate(degrees)
        trace(c, n, t, length, radius, threshold, ink)
        layer = Image.fromarray(panel.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType))
        if n == 24:
            layer = layer.resize((800, 800), Image.Resampling.NEAREST)
        image.paste(layer, (round(x*2)-400, round(y*2)-400), layer)
        return image
    return frame
