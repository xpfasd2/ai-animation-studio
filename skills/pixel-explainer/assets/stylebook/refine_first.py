"""Local, scale-independent material and scene details for the first sixteen plates.

All effects use shot time in seconds. Material coordinates follow the container's
own transform, so macro and comparison shots preserve the same surface marks.
"""

from functools import lru_cache
from math import sin, cos, pi, tau, exp, sqrt, acos
from random import Random
import skia as sk


@lru_cache(maxsize=384)
def _ink(col, width=0):
    p = sk.Paint(Color=col, AntiAlias=True)
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def alpha(col, a):
    return (int(255 * min(1, max(0, a))) << 24) | (col & 0xFFFFFF)


def arc(c, x, y, rx, ry, deg, span, color, w):
    c.drawArc(sk.Rect.MakeXYWH(x - rx, y - ry, rx * 2, ry * 2), deg, span, False, _ink(color, w))


def oval(c, x, y, rx, ry, color):
    c.drawOval(sk.Rect.MakeXYWH(x - rx, y - ry, rx * 2, ry * 2), _ink(color))


def poly(c, points, col):
    c.drawPath(sk.Path().addPoly(points, True), _ink(col))


def star(c, x, y, z, col, ratio=0.26):
    if z < 0.5:
        return
    k = ratio * z
    poly(
        c,
        [
            (x, y - z),
            (x + k, y - k),
            (x + z, y),
            (x + k, y + k),
            (x, y + z),
            (x - k, y + k),
            (x - z, y),
            (x - k, y - k),
        ],
        col,
    )


def shine(c, x, y, w, h, col, a, slope=0.0):
    p = sk.Paint(AntiAlias=True)
    p.setShader(
        sk.GradientShader.MakeLinear(
            [(x - w, y), (x + w, y + 2 * w * slope)], [alpha(col, 0), alpha(col, a), alpha(col, 0)]
        )
    )
    c.drawRect(sk.Rect.MakeXYWH(x - w - abs(slope * h), y - h, w * 2 + 2 * abs(slope * h), 2 * h), p)


@lru_cache(maxsize=16)
def microbeads(n):
    rng = Random(89531 + n)
    return [
        (
            rng.choice((-1, 1)) * rng.uniform(76, 98),
            rng.uniform(-142, 143),
            rng.uniform(0.65, 2.7),
            rng.random(),
        )
        for i in range(28)
    ]


# Each finish has its own weight, pigment and reflection pattern.
TINT = (
    0,
    0xFF38DBFF,
    0xFF81A9A5,
    0xFFD0F3E6,
    0xFF80F5FF,
    0xFF83F7FF,
    0xFF0E37AB,
    0xFF95E8CD,
    0xFFA4ECFF,
    0xFFFFCBAF,
    0xFF7FBFB3,
    0xFFF2F1E6,
    0xFF5FFBFD,
    0xFF9BDCED,
    0xFF82FAEC,
    0xFFADE2DF,
    0xFF9FD9CD,
)


def _smooth(x):
    x = min(1, max(0, x))
    return x*x*(3 - 2*x)


def fuse(c, paint, amount, phase, contact, center, gap, seed, size, run=0, horizontal=False):
    """Local cross section. Paint each native bead at the wall, then relax the merged cap."""
    if amount <= 0:
        return
    touch = contact - 0.10
    if phase < contact:
        grow = _smooth(phase / touch)
        r = amount * (seed + (size - seed) * grow)
        separation = gap + (size - gap) * grow
        # From first contact to one silhouette, preserve the area of the union of two discs.
        if phase > touch:
            blend = _smooth((phase - touch) / (contact - touch))
            separation = size * (1 - blend)
            d = separation / size
            overlap = acos(d) - d * sqrt(max(0, 1 - d*d))
            r = size * sqrt(pi / (pi - overlap))
            separation *= r / size
        for k in (-1, 1):
            paint(center + k * separation, r)
        return
    s = phase - contact
    progress = _smooth((s - 0.055) / (0.99 - contact - 0.055))
    drift = run * progress
    # Deformation is anchored on the wall, including during the short capillary recoil.
    stretch = 1 - 0.15 * sin(48*s) * exp(-13*s) + (0.12 * sin(pi*progress) if run else 0)
    pos = center + drift
    c.save()
    if horizontal:
        c.translate(pos, 0)
        c.scale(stretch, 1 / stretch)
        c.translate(-pos, 0)
    else:
        c.translate(0, pos)
        c.scale(1 / stretch, stretch)
        c.translate(0, -pos)
    paint(pos, size * sqrt(2))
    c.restore()


def finish(c, n, t, wet):
    """Surface inks under the large drops. Never add water to the warm can."""
    color = TINT[n]
    a = t * tau / 3
    q = sin(a)
    if n == 1:
        # Two-colour registration on the lightning cuts below the brand.
        for side in (-1, 1):
            c.save()
            c.translate(51*side, 117)
            c.scale(side, 1)
            c.rotate(-14 + 7*sin(2*a))
            bolt = [(-7,-15),(6,-19),(1,-4),(12,-5),(-6,19),(-2,3),(-12,5)]
            c.drawPath(sk.Path().addPoly(bolt,True),_ink(0xFF271531,4))
            poly(c,bolt,0xFFFFEA31)
            c.restore()
        for j in range(3):
            x = 67*sin(a - 0.14*j)
            star(c, x, 166 - 16*(x/106)**2, (12-3*j)*abs(cos(a)),0xFFFDFBEE)
        # Halftone edge and staggered white ink streaks.
        for k in (-1, 1):
            for j in range(10):
                x, y = k * (93 + 4 * sin(j * 0.9)), -138 + j * 30
                c.drawCircle(x, y, 1.4 + 1.2 * sin(j + a), _ink(0xFF231534))
                c.drawCircle(x - k * 5, y + 5, 1.4, _ink(0xB0FFF5C0))
        for off in (0, 17):
            y = -129 + 42 * q + off
            poly(c, [(-91, y + 8), (-37, y - 10), (-49, y + 1), (-91, y + 18)], 0xEEFFF6B7)
    elif n == 2:
        # The landscape continues down to a sail and its broken reflection in the wash.
        x = -16 + 24*sin(a)
        y = 116 + 1.3*cos(2*a)
        for k in range(6):
            dx = (k*3)%5 + 3*cos(k+a*2)
            c.drawLine(x-19+k+dx, y+6+k*3.5, x+17-1.8*k+dx, y+5.5+k*3.5, _ink(0x91234D50,1.2))
        poly(c,[(x-27,y-4),(x+22,y-2),(x+28,y-5),(x+18,y+2),(x-15,y+2)],0xFF183F44)
        c.drawLine(x,y,x-2,y-35,_ink(0xFF23494C,1.2))
        sail = sk.Path().moveTo(x-3,y-34).quadTo(x-12,y-14,x-24,y-7).lineTo(x-3,y-6).close()
        c.drawPath(sail,_ink(0xFFFFF2D1))
        c.drawPath(sail,_ink(0xFF315054,0.9))
        poly(c,[(x+1,y-25),(x+2,y-6),(x+15,y-6)],0xD9C55234)
        for j in range(3):
            xx = 7 + (j-1)*12 + 10*q
            c.drawLine(xx-24, -110+j*6, xx+25, -110+j*6, _ink(0x8DFAF1D8,1.1))
        # Ink-wash ripples spreading into the lower landscape.
        for j in range(4):
            v = (t / 3 + j * 0.25) % 1
            arc(c, -13, 128, 9 + v * 72, 2 + v * 13, 9, 316, alpha(0x164740, 0.66 * (1 - v)), 1.12)
            arc(c, -13, 129, 8 + v * 72, 2 + v * 13, 34, 104, alpha(0xFFFBEA, 0.87 * (1 - v)), 1.4)
    elif n == 3:
        # Dry chalk striations, then trace the cut edge with a hand-drawn stroke.
        bolt = [(-7,-68),(24,-69),(2,-19),(36,-21),(-25,58),(-12,8),(-39,10)]
        c.save()
        c.clipPath(sk.Path().addPoly(bolt, True),doAntiAlias=True)
        for j in range(27):
            y = -59 + j*5
            c.drawLine(-40,y+17,40,y-19,_ink(0x793E6957,0.7+j%3*0.4))
        c.restore()
        for j in range(3):
            s = _smooth(((t/3)%1)*4.4 - j)
            x,y = bolt[1+j]
            xx,yy = bolt[2+j]
            color = alpha(0xFFF8E1, min(1, (1-t/3%1)*6))
            c.drawLine(x,y,x+s*(xx-x),y+s*(yy-y),_ink(color,2.5))
            if 0<s<1:
                star(c,x+s*(xx-x),y+s*(yy-y),9*sin(pi*s),color)
        for j in range(21):
            y = -137 + j * 13
            c.drawLine(-99, y, -87 + 0.3 * cos(j * 11), y - 6, _ink(0x79E9E2A3, 1.4))
        for j in range(3):
            arc(c, 0, 0, 74 + j * 4, 74 + j * 4, 60 + 17 * j + q * 30, 17 + j * 6, 0xDFFFD578, 1.8)
    elif n == 4:
        # A dial on the emblem, with the same moving vernier as the section guide.
        for j in range(36):
            b = j*pi/18
            r = 78 if j%3==0 else 72
            c.drawLine(66*cos(b),7+66*sin(b),r*cos(b),7+r*sin(b),_ink(0xFFD8FDFF,1.4 if j%3==0 else 0.8))
        for side in (-1,1):
            c.save()
            c.translate(0,7)
            c.rotate(180*(side>0)+a*180/pi)
            arc(c,0,0,81,81,-62,62,0xFFFFDB72,2.1)
            poly(c,[(65,0),(81,4),(81,-4)],0xFFFFDB72)
            c.restore()
        y = 127 * q
        for j in range(4):
            arc(c, 0, y - 5 * j, 106, 22, 0, 180, alpha(0xA0FFFF, 0.91 - j * 0.23), 1.5)
        for k in (-1, 1):
            c.drawLine(90 * k, y - 9, 90 * k, y + 9, _ink(0xFFFFD666, 2))
            c.drawCircle(k * 90, y, 3.5, _ink(0xFFFFDE66))
    elif n == 6:
        # Reversed spot-colour bars in the diagonal band.
        c.save()
        c.rotate(-24.8)
        c.translate(0,-22)
        for i in range(5):
            x = -32+i*16 + 43*q
            h = 4 + 10*(0.5+0.5*cos(a*2-i*0.65))
            c.drawRect(sk.Rect.MakeXYWH(x-4,-h,8,2*h),_ink(0xFFF5F0E5 if i<4 else 0xFFFF4020))
        c.restore()
        for j in range(15):
            x, y = -88 + j * 12, -103
            c.drawLine(x, y, x, y - 3 - (j % 4 == 0) * 7, _ink(0xFF231B22, 1.75))
        c.drawCircle(77 * q, -120, 4.6, _ink(0xFFF8EFD9))
    elif n == 7:
        for k in (-1, 1):
            for j in range(6):
                y = -121 + 43 * j
                star(c, k * 112, y, 4 + 1.5 * sin(j + a), 0xFFFFDA70, 0.45)
        for k in (1, -1):
            arc(c, 0, -25, 97, 97, 91 + 90 * k + q * 37, 53, 0xFFF3AE31, 2.5)
    elif n == 10:
        # Engraved flourishes, following the shape of the label.
        for k in (-1, 1):
            for i in range(16):
                y = i * 15 - 118
                c.drawLine(k * 101, y, k * 93, y + 6, _ink(0x9145341F, 0.85))
        arc(c, 0, -4, 84, 99, 34 + q * 6, 57, 0xFFC49142, 1.8)
    else:
        # Restrict traveling light to the printed metal, below the shoulder.
        shine(c, -78 + q * 11, 0, 11, 150, 0xFFFCEF, 0.24)
        shine(c, 88 + 10 * cos(a), 0, 7, 143, color, 0.35)
        if n in (5, 8, 9):
            c.save()
            c.clipRect(sk.Rect.MakeXYWH(-103, -153, 206, 306))
            shine(c, 149 * q, 0, 37, 154, 0xFFFABA, 0.23, 0.31)
            shine(c, 149 * q - 33, 0, 4, 154, 0xFFFAFF, 0.25, 0.31)
            c.restore()
    if n == 5:
        # Reflected skyline between the wordmark and the lower neon rim.
        for i in range(20):
            x = i*9 - 86
            y = 139 - 10*(x/86)**2
            h = 8 + (i*13)%23
            col = 0xFF59FEFF if i < 9 else 0xFFFA75DB
            c.drawRect(sk.Rect.MakeXYWH(x-3,y-h,7,h),_ink(0xD8140C3A))
            c.drawLine(x-3,y-h,x+3,y-h,_ink(col,1.4))
            for j in range(1,int(h/5)):
                c.drawLine(x-2,y-5*j,x+1,y-5*j,_ink(alpha(col,0.55+0.45*sin(2*a+i+j)),1.4))
        x = 83*q
        star(c,x,139-10*(x/86)**2,11*abs(cos(a)),0xFFFFF8E8)
    if n == 11:
        for k in range(4):
            y = -174 + 88 * k + 23 * q
            poly(c, [(-100, y + 39), (100, y - 2), (100, y + 15), (-100, y + 56)], 0x26FFF1D9)
    elif n == 12:
        for k in range(5):
            y = 111 + k * 8
            arc(c, 0, y, 85, 11 + 5 * sin(t * 2 + k), 12, 152, 0x72AFFFFD, 1.3)
    elif n == 13:
        for j in range(20):
            deg = j * pi / 10
            scale = 1.9 + 1.4 * sin(a * 2 + 2 * deg)
            star(c, 81 * cos(deg), -1 + 81 * sin(deg), scale, 0xFFFFE29B)
    elif n == 14:
        for j in range(10):
            deg = j * pi / 5
            x, y = 80 * cos(deg), 80 * sin(deg)
            v = max(0, sin(deg * 3 + a * 2))
            star(c, x, y, 10 * v**4, 0xFFFFED93)
            star(c, x, y, 5 * v**4, 0xFFFFF6E5)
    elif n == 15:
        for k in (-1, 1):
            for j in range(17):
                x, y = 97 * k, 16 * j - 127
                c.drawLine(x, y, x, y + 8, _ink(0xC9422921, 2.3))
                c.drawLine(
                    x + 1, y - 1, x + 1, y + 7, _ink(alpha(0xFFEDB9, 0.72 + 0.26 * sin(a + j * 0.41)), 1.45)
                )
    elif n == 16:
        for j in range(4):
            arc(c, 3 + q * 11, -132 + 6 * j, 83, 12, 5, 169, 0xC4FFDEB1, 1.4)
    if wet < 0.015:
        return
    for j, (x, y, r, b) in enumerate(microbeads(n)):
        r *= min(1, max(0, wet * 1.88 - b)) * (1 + 0.1 * sin(a + j * 0.7))
        if r < 0.52:
            continue
        c.drawCircle(x, y + 0.55, r + 0.45, _ink(0x78132437))
        c.drawCircle(x, y, r, _ink(color))
        c.drawCircle(x - r * 0.31, y - r * 0.37, r * 0.47, _ink(0xFFFFF7E2))
    # A pinned bead builds mass, accelerates, then loses it into a thin film.
    v = (t / 3 + n * 0.066) % 1
    d = max(0, (v - 0.24) / 0.76)
    x, y = -82 + 1.7 * sin(11 * d), -88 + 211 * d * d
    z = wet * min(1, v * 5, (1 - v) * 12) * (4.4 + 3.1 * d)
    if z > 0.3:
        if d > 0.05:
            c.drawLine(x, y, x - 1, y - min(d * 45, y + 88), _ink(alpha(color, 0.46 * wet), 2.6))
        oval(c, x, y + 1, z + 1, z * (1 + d * 0.42) + 1, 0x8820273C)
        oval(c, x, y, z, z * (1 + d * 0.42), color)
        oval(c, x - 0.29 * z, y - 0.38 * z, z * 0.28, z * 0.36, 0xFFFEFDEB)
        arc(c, x, y, z * 0.74, z * (0.75 + d * 0.42), 26, 87, 0xE7FFFADE, 1)
        star(c, x - 2, y - 2, 10 * wet * max(0, cos(a * 2)) ** 6, 0xFFFFFEE8)


# Focal point of the magnified diagram, followed by its wall in scene coordinates.
FOCUS = {
    1: (334, 423, 135, 144, False),
    2: (270, 355, 111, 608, True),
    3: (336, 425, 120, 125, False),
    4: (346, 442, 118, 187, False),
    5: (270, 437, 170, 164, False),
    6: (270, 446, 168, 143, False),
    7: (317, 438, 98, 173, False),
    8: (301, 461, 115, 132, False),
    9: (334, 446, 133, 153, False),
    10: (270, 342, 99, 526, True),
    11: (317, 421, 106, 159, False),
    12: (267, 351, 108, 538, True),
    13: (317, 461, 102, 187, False),
    14: (270, 390, 109, 548, True),
    15: (270, 422, 109, 580, True),
    16: (270, 388, 111, 546, True),
}
PIGMENT = (
    0,
    0xFF28132F,
    0xFF23554F,
    0xFFFFDA76,
    0xFFFFDB72,
    0xFF6DEFFE,
    0xFF171820,
    0xFF9D3D34,
    0xFFFFFBEE,
    0xFFFFBD92,
    0xFF795132,
    0xFFEB4438,
    0xFF49FFFF,
    0xFF753B2D,
    0xFFFFC549,
    0xFFFFD9A9,
    0xFF193350,
)


def assay(c, n, i, u, t):
    x, y, r, wall, horizontal = FOCUS[n]
    pigment = PIGMENT[n]
    if i == 3:
        # Clockwise callouts rotate outside the molecule, never through it.
        for k in range(4):
            deg = t * 34 + k * 90
            angle = deg * pi / 180
            if n in (14, 15, 16) and 33 < deg % 360 < 128:
                continue
            if n in (1, 6):
                for off in (0, 0.065, 0.13):
                    a = angle + off
                    c.drawCircle(x + r * cos(a), y + r * sin(a), 2.8 if off else 4, _ink(pigment))
            elif n == 15:
                for j in range(6):
                    arc(c, x, y, r, r, deg + j * 7, 4, pigment, 1.7)
            else:
                arc(c, x, y, r, r, deg, 22, alpha(pigment, 0.7), 1.4)
                arc(c, x, y, r + 5, r + 5, deg + 4, 12, alpha(pigment, 0.58), 0.9)
                star(c, x + r * cos(angle), y + r * sin(angle), 4.9 + 1.9 * cos(3 * t + k), pigment)
    elif i in (4, 5):
        # A fine nucleation band, only on the air side and after cooling.
        f = min(1, max(0, (u - 0.61) * 3.6)) if i == 4 else 1
        if f == 0:
            return
        c.save()
        if n == 8:
            c.translate(132, 444)
            c.rotate(8)
            c.translate(-132, -444)
        elif n == 13:
            c.translate(270, 483)
            c.rotate(-2 + 1.7 * sin(t * 0.78))
            c.translate(-270, -483)
        for j in range(19):
            size = f * (1.55 + 1.24 * sin(1.67 * t + 2.3 * j))
            if horizontal:
                xx, yy = 270 + (j - 9) * (15 if n == 15 else 19), wall - size - 1.6
            else:
                xx, yy = wall + size + 1.6, 459 + (j - 9) * 19
                if n == 13 and not 316 < yy < 648:
                    continue
            c.drawCircle(xx, yy, size + 0.6, _ink(alpha(pigment, 0.67)))
            c.drawCircle(xx, yy, size, _ink(TINT[n]))
            if j % 4 == 2:
                star(c, xx, yy, 9 * f * max(0, sin(t * 4 + j)) ** 5, 0xFFFDF7DA)
        c.restore()


def scene(c, n, i, u, t):
    if i in (3, 4, 5):
        assay(c, n, i, u, t)
        return
    if i not in (0, 7):
        return
    a = tau * t / 3
    if n == 1:
        for j in range(10):
            x = 24 + (j % 2) * 486
            y = 263 + (j // 2) * 96
            v = (t * 1.33 + 0.31 * j) % 1
            star(c, x, y, 19 * sin(v * pi), 0xFF211833)
            star(c, x, y, 14 * sin(v * pi), 0xFFFFFCDA)
    elif n == 2:
        for j in range(12):
            x = 62 + 106 * sin(0.46 * t + 1.27 * j)
            y = 278 + (j * 181 + 34 * t) % 385
            oval(c, x, y, 4.6, 1 + 1.33 * abs(cos(t * 2 + j)), 0xBFCA5539)
            c.drawLine(x - 5, y, x + 5, y + sin(t + j) * 3, _ink(0xAA5F3A26, 1))
    elif n == 3:
        for j in range(19):
            x = 67 + 415 * (j % 2) + 38 * sin(7 * j + 0.4 * t)
            y = 673 - (61 * j + 25 * t) % 429
            r = 1.3 + 1.2 * sin(j + t)
            c.drawCircle(x, y, r, _ink(0x98EBE6C2))
    elif n == 4:
        y = 443 + 198 * cos(a)
        for x in (83, 459):
            c.drawCircle(x, y, 12, _ink(0xB8FFC673, 1))
            for h, v in ((0, 18), (18, 0)):
                c.drawLine(x - h, y - v, x + h, y + v, _ink(0xFFFFCC55, 1.5))
    elif n == 5:
        for j in range(6):
            x, y = 26 + 92 * j, 286 + 119 * cos(1.11 * j)
            v = (t * 0.51 + j * 0.27) % 1
            c.drawLine(
                x, y + 147 * v, x + 8, y + 147 * v - 34, _ink(alpha(0xFF77E9, 0.64 * sin(pi * v)), 1.4)
            )
        for j in range(3):
            arc(c, 270, 695, 160 + 8 * j, 32 + 4 * j, t * 88 + j * 120, 65, 0xFF82FAFF, 1.6)
    elif n == 6:
        for j in range(11):
            x = 22 + 10 * j
            c.drawLine(x, 688, x, 688 - 13 - 13 * sin(a + j * 0.53), _ink(0xFFFFF5DF, 2))
    elif n == 7:
        for j in range(16):
            x = 60 + 422 * (j % 2) + 31 * sin(t + 0.91 * j)
            y = 249 + (j * 79 + t * 33) % 431
            star(c, x, y, 7 + 4 * cos(t * 4 + j), 0xFFEFB947, 0.37)
            star(c, x - 1, y - 1, 4 + 3 * cos(t * 4 + j), 0xFFFFFAE5, 0.37)
    elif n == 8:
        for j in range(4):
            x = 387 + j * 33 + 28 * sin(a * 0.5)
            y = 285 + 14 * sin(t + j * 0.73)
            for k in (-1, 1):
                c.drawLine(x, y, x + k * 8, y - 5 * cos(t * 4 + j) - 3, _ink(0xFF245889, 2))
        for j in range(10):
            x = (21 + 493 * (j % 2)) + 19 * sin(j + t)
            y = 466 + 14 * j
            oval(c, x, y, 10 + 7 * sin(j + t * 3), 0.9, 0xD9FFFCE7)
    elif n == 9:
        for j in range(11):
            x = 58 + 422 * (j % 2) + 30 * sin(t * 0.6 + j)
            y = 657 - (t * 28 + 91 * j) % 418
            star(c, x, y, 13 * max(0, cos(2 * t + j)) ** 6, 0xFFFFD2BE)
    elif n == 10:
        for j in range(3):
            x, y = 61 + j * 207 + 21 * sin(t + j + 1), 302 + j * 97 + 21 * cos(1.3 * t + j)
            if j == 1:
                continue
            for side in (-1, 1):
                z = 4 + 4 * sin(t * 6 + j * 2)
                oval(c, x + side * z, y, z, 8, 0xCCE49B30)
                oval(c, x + side * z * 0.6, y + 7, z * 0.65, 4, 0xCCF2B745)
            oval(c, x, y, 1.1, 6, 0xFF413323)
    elif n == 11:
        # Pin-point light on the evidence and a sweep through the rain.
        for j in range(13):
            x = 28 + 37 * j + 13 * sin(0.67 * t + j)
            y = 260 + (j * 101 + t * 14) % 380
            if x < 201 or x > 458:
                c.drawCircle(x, y, 0.8 + 0.9 * abs(sin(t + j)), _ink(0xA6FFFFDF))
        for j in range(2):
            y = 245 + 55 * j + 12 * cos(a)
            poly(c, [(0, y), (194, y - 47), (194, y - 31), (0, y + 16)], 0x21FFF3DD)
        star(c, 95, 669, 9 * max(0, cos(t * 3)) ** 6, 0xFFFFF5EF)
    elif n == 12:
        # Caustics and schools visible outside the sealed porthole.
        for side in (-1, 1):
            for j in range(7):
                x = 270 + side * (157 + 24 * (j % 3) + 14 * cos(t * 0.88 + j))
                y = 419 + 16 * j + 7 * sin(t * 2 + j * 0.77)
                color = alpha(0x48FFE1, 0.42 + 0.18 * cos(t * 3 + j))
                oval(c, x, y, 8, 2.7, color)
                d = 12 + 2 * sin(t * 7 + j)
                poly(c, [(x + side * 5, y), (x + side * d, y - 3.5), (x + side * d, y + 3.5)], color)
            for j in range(4):
                xx = 270 + side * (179 + 13 * cos(1.41 * t + j))
                yy = 337 + 23 * j
                arc(c, xx, yy, 34, 6, 190, 153, 0x734AF8E7, 1.4)
    elif n == 13:
        # A wind-driven tumbleweed rolls over the lower board.
        v = (t / 3 + 0.63) % 1
        x, y = -31 + 602 * v, 696 - 15 * abs(sin(v * 18 * pi))
        c.save()
        c.translate(x, y)
        c.rotate(v * 1440)
        for j in range(8):
            c.rotate(23)
            arc(c, 0, 0, 22 + j % 3, 7 + j % 4, 15 + j * 46, 314, 0xFF6F3320, 2.5)
            arc(c, 0, 0, 22 + j % 3, 7 + j % 4, 15 + j * 46, 276, 0xFFFFBE62, 0.95)
        c.restore()
        for j in range(7):
            x = (j * 137 + 117 * t) % 650 - 55
            y = 717 + 13 * sin(3 * j + t)
            c.drawLine(x, y, x + 32, y - 2, _ink(0xBAFEDBA0, 1.6))
    elif n == 14:
        for j in range(16):
            ang = j * pi / 8
            x, y = 270 + 206 * cos(ang), 457 + 209 * sin(ang)
            f = max(0, cos(ang * 3 - a * 2)) ** 6
            if f > 0.01:
                c.drawCircle(x, y, 12 * f, _ink(0x60FFDD51))
                star(c, x, y, 18 * f, 0xFFFFF6B6)
                star(c, x, y, 9 * f, 0xFFFFFFFF)
    elif n == 15:
        # Running stitch traces the embroidery hoop in two directions.
        for side in (-1, 1):
            for j in range(18):
                v = (t / 3 + j / 18) % 1
                ang = pi / 2 + pi * v * side
                arc(c, 270, 468, 217, 217, ang * 180 / pi, 5, alpha(0xFFDF9A, 0.75 * sin(pi * v)), 1.75)
            for j in range(5):
                y = 278 + 98 * j + 7 * sin(t + j)
                x = 270 + side * (211 + 18 * sin(j + t))
                c.drawLine(x, y, x + side * 9, y + 8, _ink(0xFFE7B659, 1.7))
                c.drawLine(x + side * 9, y, x, y + 8, _ink(0xFFF2D493, 1.7))
    elif n == 16:
        for side in (-1, 1):
            for j in range(17):
                v = (t * 0.7 + j * 0.17) % 1
                x = 270 + side * (183 + 67 * v + 18 * sin(j * 3))
                y = 498 + j * 8 - 62 * sin(v * pi)
                r = (2 + j % 4) * sin(v * pi)
                oval(c, x, y, r * 0.69, r, 0xEAF9EDCF)
            for j in range(6):
                x = 270 + side * (182 + j * 11)
                y = 593 + j * 13 + 6 * sin(a * 2 + j)
                arc(c, x, y, 39, 12, 188, 120, 0xC1FFF2CF, 1.5)
