"""Emblems, textures and moving trim for the second set of Moon Race airframes."""

from math import cos, sin, tau

from ink import (
    alpha,
    at,
    circ,
    curve,
    glow,
    grad,
    led,
    line,
    numeral,
    oval,
    path,
    poly,
    radial,
    rect,
    s,
    shape,
    star,
    stroke,
)

TAR = 0xFF251526
IVORY = 0xFFFFF4CC
GILT = 0xFFFFD576
AMBER = 0xFFB87632


def disk(c, x, y, rx, ry):
    p = s.Path()
    p.addOval(s.Rect.MakeXYWH(x - rx, y - ry, rx * 2, ry * 2))
    c.save()
    c.clipPath(p, doAntiAlias=True)


def scan(c, t, i, on):
    # Vector phosphor scope. The wireframe rotor blades still turn above the model.
    dark = 0xFF02140C
    jade = 0xFF56FA92
    pale = 0xFFD3FFBC
    wire = 0xFF168449
    for d in (-1, 1):
        c.save()
        c.scale(d, 1)
        stroke(c, [(32, -34), (57, -51), (57, -74)], dark, 8)
        stroke(c, [(32, -34), (57, -51), (57, -74)], jade, 1.2)
        for dy in (-1, 1):
            line(c, 30, -34 + dy * 4, 51, -48 + dy * 4, jade, 1)
        rect(c, 46.5, -71, 21, 24, dark, 4)
        rect(c, 46.5, -71, 21, 24, jade, 4, 1)
        for q in range(4):
            y = q * 5 - 67
            line(c, 49, y, 65, y, jade if q == int(t * 6) % 4 else wire, 1.4)
        for r in (10, 20, 30):
            oval(c, 57, -74, r, r * 0.20, pale if r == 30 else wire, 0.86)
        for j in range(3):
            a = t * (51 if on else 5) + tau * j / 3
            line(c, 57, -74, 57 + 30 * cos(a), -74 + 6 * sin(a), pale, 0.94)
        led(c, 57, -74, 2.1, pale)
        for dx, dy, ax, ay in [(29, -85, 11, 0), (29, -85, 0, -8), (92, -61, -6, 0), (92, -61, 0, -9)]:
            line(c, dx, dy, dx + ax, dy + ay, jade, 1.5)
        stroke(c, [(20, -24), (33, -3), (47, -3)], jade, 1.2)
        c.restore()
    box = "M-25 -78 L25 -78 L37 -65 L37 -35 L25 -22 L-25 -22 L-37 -35 L-37 -65 Z"
    path(c, box, dark)
    path(c, box, pale, 1.8)
    c.save()
    c.clipPath(shape(box), doAntiAlias=True)
    for x in range(-36, 37, 9):
        curve(c, x, -78, 1.50 * x, -50, x, -22, wire, 0.72)
    for y in range(-74, -18, 6):
        curve(c, -37, y, 0, y + (y + 50) * 0.33, 37, y, wire, 0.75)
    y = -78 + t * 33 % 56
    rect(c, -38, y - 17, 76, 17, grad(0, y - 17, 0, y, alpha(jade, 0), alpha(jade, 0.48)))
    line(c, -38, y, 38, y, pale, 0.9)
    c.restore()
    rect(c, -30, -68, 60, 27, dark, 7)
    rect(c, -30, -68, 60, 27, jade, 7, 1.4)
    for q in range(2):
        x = -13 + q * 26
        h = 0.8 + 6.3 * min(1, abs(sin(t * 2.8 + 1.7)) / 0.2)
        rect(c, x - 3, -55 - h, 6, 2 * h, pale, 1)
        glow(c, x, -55, 12, jade, 0.4)
    for x in range(-17, 18, 6):
        rect(c, x - 1.4, -36, 3, 5, jade if x < 17 * sin(t * 6) else wire)
    if not i:
        circ(c, 0, -19, 9, dark)
        circ(c, 0, -19, 8, jade, 1)
        circ(c, 0, -19, 4, pale, 1)
        line(c, 0, -19, 7 * cos(4 * t), -19 + 7 * sin(4 * t), pale, 1)


def koi(c, t, i, on):
    # Nested enamel scales outlined in gold, and chased metal fins.
    lacquer = 0xFF840F29
    bright = 0xFFED2E24
    ink = 0xFF360E25
    gold = 0xFFFFDA73
    white = 0xFFFFF1AE
    at(c, -40, -70, 1, 12 * sin(t * 4))
    sh = "M0 0 Q-8 -32 -45 -40 Q-42 -12 -29 0 Q-46 12 -44 38 Q-14 30 0 0Z"
    path(c, sh, grad(-43, 0, -2, 0, bright, lacquer, ink))
    path(c, sh, gold, 1.65)
    for y in (-36, -26, -17, 17, 26, 34):
        curve(c, -5, 0, -29, y * 0.31, -41 if abs(y) > 26 else -37, y, gold, 0.9)
    c.restore()
    dorsal = "M-35 -84 Q-18 -126 24 -123 L36 -92Z"
    path(c, dorsal, lacquer)
    path(c, dorsal, gold, 1.35)
    for x in range(-20, 24, 6):
        curve(c, x + 8, -100, x - 2, -110, x - 1, -119 + (23 - x) ** 2 * 0.006, gold, 0.85)
    oval(c, 5, -72, 62, 39, grad(0, -112, 0, -33, 0xFFFB7C31, lacquer, 0xFF810E1B, ink))
    disk(c, 5, -72, 62, 39)
    for k in range(7):
        x = -48 + k * 12
        for j in range(-2, 3):
            y = -72 + 19 * j + (k % 2) * 9
            if (x - 4) ** 2 / 62**2 + (y + 72) ** 2 / 39**2 > 1.32:
                continue
            at(c, x, y)
            sh = "M9 -10 Q-15 0 9 10 L17 0Z"
            path(c, sh, grad(-3, 0, 12, 0, bright if (k + j) % 3 else 0xFFF27A1D, lacquer))
            path(c, sh, gold, 1.12)
            curve(c, 8, -6, -5, 0, 8, 6, alpha(gold, 0.84), 0.86)
            circ(c, 7, 0, 1.5, white)
            c.restore()
    path(
        c,
        "M31 -110 Q2 -71 31 -33 L72 -34 L74 -112Z",
        radial(52, -94, 60, 0xFFFF9846, 0xFFEB3823, lacquer, ink),
    )
    for x in (32, 37):
        curve(c, x, -108, x - 29, -72, x, -36, gold, 1.4)
    line(c, -46, -100, 14, -103, alpha(gold, 0.46), 1.2)
    glow(c, -3 + 33 * sin(t * 2.3), -87, 29, white, 0.44)
    c.restore()
    oval(c, 5, -72, 62, 39, gold, 1.8)
    oval(c, 5, -72, 59.2, 36.6, alpha(white, 0.68), 0.92)
    circ(c, 42, -79, 13.4, gold)
    circ(c, 42, -79, 10.7, ink)
    circ(c, 42, -79, 7.1, 0xFF125551)
    circ(c, 42, -79, 4.8, ink)
    circ(c, 45, -83, 3.4, IVORY)
    curve(c, 50, -63, 60, -58, 66, -67, ink, 2.3)
    curve(c, 50, -61, 61, -56, 66, -65, gold, 1.2)
    for n in (-1, 1):
        curve(c, 59, -62, 89, -62 + n * 19, 73 + 6 * n, -30 - 4 * n + sin(t * 5) * 6, gold, 1.6)
    at(c, 9, -59, 1, sin(t * 5) * 6)
    fin = "M0 0 Q-15 28 -44 21 Q-25 -10 0 0Z"
    path(c, fin, grad(0, 0, -40, 22, 0xFF13706E, 0xFF0D323F))
    path(c, fin, gold, 1.5)
    for h in (0, 5, 9):
        curve(c, -2, 0, -28, 5 + h, -42 + h, 21, gold, 0.79)
    c.restore()
    if i >= 4:
        star(c, -17, -84, 9, white, t * 24)


def balloon(c, t, i, on):
    rose = 0xFFF6839A
    chalk = 0xFFFFF5E8
    sky = 0xFF8DCBE8
    brown = 0xFF924754
    sh = "M0 -193 C-85 -194 -77 -112 -24 -66 L-15 -51 L15 -51 L24 -66 C77 -112 85 -194 0 -193Z"
    path(c, sh, chalk)
    c.save()
    c.clipPath(shape(sh), doAntiAlias=True)
    for d in (-1, 1):
        c.save()
        c.scale(d, 1)
        path(c, "M0 -194 C58 -186 62 -100 11 -49 L20 -49 C122 -130 76 -204 0 -194Z", sky)
        path(
            c,
            "M0 -194 C39 -179 34 -85 6 -49 L13 -49 C57 -126 63 -190 0 -194Z",
            grad(0, -191, 0, -51, 0xFFFFBDC2, rose, 0xFFEC748E),
        )
        curve(c, 0, -194, 66, -154, 10, -45, 0x66FFFFFF, 1.2)
        c.restore()
    oval(c, 0, -135, 23, 61, grad(0, -194, 0, -71, 0xFFFFFBDF, chalk, 0xFFFFD4AA))
    rect(c, -60, -194, 120, 145, radial(-24, -163, 128, 0x7FFFFFFF, 0x09FFFFFF, 0x43AC4365))
    for j in range(7):
        x = -60 + 19 * j
        y = -101 - (x / 22) ** 2
        curve(c, x - 9, y, x, y + 9, x + 10, y, brown, 1)
        poly(c, [(x - 6, y + 3), (x + 6, y + 3), (x, y + 14)], (rose, IVORY, sky)[j % 3])
        circ(c, x - 9, y, 1.9, chalk)
    for x, y, r in ((-46, -149, 5), (43, -133, 7), (18, -170, 4), (-37, -120, 5), (-11, -182, 3)):
        star(c, x, y, r, chalk, t * 5)
    c.restore()
    path(c, sh, 0xFF713F62, 1.8)
    for d in (-1, 1):
        x = d * 14
        oval(c, x * 1.29, -121, 6, 3.2, 0xFFF5A4A2)
        oval(c, x, -129, 3.1, 0.6 + 4.7 * min(1, abs(cos(t * 2)) / 0.22), 0xFF423046)
        circ(c, x + 1, -131, 1.1, chalk)
        line(c, d * 44, -87, d * 16, -26, brown, 1.7)
        line(c, d * 17, -56, d * 14, -26, chalk, 1.7)
    curve(c, -5, -124, 0, -116, 5, -124, brown, 1.9)
    at(c, 0, -151, 1, 4 * sin(t * 2))
    path(c, "M0 9 Q-17 -3 -10 -9 Q-4 -13 0 -7 Q5 -13 10 -9 Q17 -3 0 9Z", rose)
    oval(c, -6, -6, 2.5, 1.6, chalk)
    c.restore()
    rect(c, -16, -56, 32, 8, 0xFFB76478, 3)
    rect(c, -20, -26, 40, 24, 0xFFDC895A, 5)
    rect(c, -20, -26, 40, 24, brown, 5, 1.3)
    for z in range(-18, 20, 6):
        line(c, z, -21, z, -6, IVORY, 1.2)
    rect(c, -22, -27, 44, 6, sky, 3)
    if on:
        glow(c, 0, -51, 31, IVORY, 0.9)


def blimp(c, t, i, on):
    ink = 0xFF321E17
    copper = 0xFFC08951
    parchment = 0xFFF1CA8F
    for y in (-117, -45):
        fin = [(-44, -77), (-86, y), (-84, -79), (-61, -88)]
        poly(c, fin, copper)
        poly(c, fin, ink, 1.4)
        for j in (3, 7, 11):
            line(c, -85 + j * 0.25, y - j * (1 if y > -80 else -1), -62, -80, ink, 0.83)
    oval(c, 0, -80, 80, 41, grad(0, -120, 0, -39, IVORY, parchment, copper, ink))
    disk(c, 0, -80, 80, 41)
    for a in range(-85, 110, 4):
        line(c, a, -119, a - 45, -34, alpha(ink, 0.43), 0.65)
    for a in range(-80, 90, 3):
        line(c, a, -74 + 6 * cos(0.034 * a), a + 27, -30, alpha(ink, 0.58), 0.8)
    for q in (-54, -27, -10, 10, 27, 54):
        curve(c, -82, -80, 0, -80 + q, 82, -80, ink, 0.95)
    for j in range(-4, 5):
        x = j * 17
        curve(c, x, -125, x - 18, -80, x, -31, ink, 1.4)
        curve(c, x + 2, -125, x - 16, -80, x + 2, -31, parchment, 0.8)
    for y in (-87, -74):
        line(c, -81, y, 81, y, ink, 1.1)
    rect(c, -84, -86, 168, 11, 0xFF795137)
    for x in range(-76, 78, 7):
        circ(c, x, -80, 1.4, IVORY)
        circ(c, x, -80, 0.76, ink)
    c.restore()
    oval(c, 0, -80, 80, 41, ink, 2.2)
    oval(c, 0, -80, 77.5, 38.3, ink, 0.8)
    circ(c, 8, -80, 19.8, ink)
    circ(c, 8, -80, 18, parchment)
    circ(c, 8, -80, 15.6, ink, 1.1)
    for j in range(12):
        a = tau * j / 12
        line(c, 8 + 12 * cos(a), -80 + 12 * sin(a), 8 + 15 * cos(a), -80 + 15 * sin(a), ink, 1.2)
    for radius, a in ((13, t * (8 if on else 1.6)), (9, t * 0.25)):
        line(c, 8, -80, 8 + radius * cos(a), -80 + radius * sin(a), ink, 1.6)
    circ(c, 8, -80, 2, copper)
    for d in (-1, 1):
        curve(c, 72 * d, -65, 34 * d, -45, 25 * d, -27, ink, 1.1)
        curve(c, 57 * d, -56, 40 * d, -29, 16 * d, -29, parchment, 0.8)
    rect(c, -36, -34, 73, 28, alpha(ink, 0.72), 6)
    rect(c, -36, -34, 73, 28, parchment, 6, 0.96)
    for x in (-25, -9, 8, 24):
        circ(c, x, -21, 5, copper)
        circ(c, x, -21, 3.2, IVORY)
        line(c, x, -25, x, -17, ink, 0.69)
    for y in (-31, -11):
        line(c, -32, y, 33, y, parchment, 0.8)


def plane(c, t, i, on):
    blue = 0xFF123C4D
    red = 0xFFD73921
    path(c, "M-61 -54 Q-67 -111 -84 -96 L-83 -56 L-56 -44Z", red)
    poly(c, [(-83, -88), (-70, -86), (-68, -80), (-83, -82)], IVORY)
    poly(c, [(-83, -81), (-68, -79), (-67, -73), (-83, -75)], blue)
    sh = "M-78 -61 Q32 -90 62 -74 L64 -31 Q14 -17 -78 -49Z"
    path(c, sh, red)
    c.save()
    c.clipPath(shape(sh), doAntiAlias=True)
    poly(c, [(-84, -57), (66, -71), (66, -24), (-84, -24)], IVORY)
    poly(c, [(-84, -55), (66, -52), (66, -24), (-84, -24)], blue)
    for y in range(-69, -28, 5):
        for x in range(-65, 58, 6):
            circ(c, x, y, 0.59, 0x55E8B67C)
    c.restore()
    path(c, sh, blue, 1.8)
    rect(c, -87, -54, 36, 5, IVORY, 2)
    rect(c, 46, -75, 20, 44, blue, 6)
    for y in range(-69, -36, 5):
        line(c, 50, y, 62, y, IVORY, 1.6)
    for x in (-19, 31):
        line(c, x, -99, x + 15, -33, blue, 2.8)
        line(c, x + 15, -99, x, -33, blue, 1.6)
    for y in (-99, -32):
        rect(c, -38, y - 6, 97, 10, red, 4)
        rect(c, -38, y - 6, 97, 10, blue, 4, 1.4)
        line(c, -33, y - 4, 55, y - 4, IVORY, 1.8)
        for x in (-26, -19, 32, 39):
            line(c, x, y - 4, x - 4, y + 2, IVORY, 3)
    for x in (-28, 40):
        circ(c, x, -12, 10, blue)
        circ(c, x, -12, 6, IVORY)
        circ(c, x, -12, 3, red)
    circ(c, 75, -54, 5, red)
    circ(c, -36, -59, 12, blue)
    circ(c, -36, -59, 12, IVORY, 1.6)
    star(c, -36, -59, 10, IVORY)
    if i >= 4:
        star(c, -76, -68, 5, IVORY)
    if on:
        for q in range(3):
            line(c, -66, -48 + 6 * q, -102 - 8 * sin(23 * t + q), -48 + 6 * q, alpha(IVORY, 0.78), 1.4)


def manta(c, t, i, on):
    night = 0xFF051533
    bone = 0xFFDCFFFB
    teal = 0xFF32EDE8
    w = t * (6 if on else 3.6)
    for d in (-1, 1):
        at(c, -4, -61)
        c.scale(1, d)
        c.skew(0, 0.11 * cos(w))
        c.scale(1, 0.77 + 0.23 * sin(w))
        wing = "M-44 0 Q-18 -18 -38 -65 Q24 -53 44 -8 L34 0Z"
        path(c, wing, grad(0, 0, 0, -62, night, 0xED0B4781, 0x96068B96))
        path(c, wing, bone, 1.3)
        c.clipPath(shape(wing), doAntiAlias=True)
        for j in range(12):
            x = -40 + 7 * j
            y = -65 + 1.1 * j + j * j * 0.34
            curve(c, x, -4, x + 8, -33, x - 7, y, bone, 1.2)
            curve(c, x, -4, x + 11, -32, x - 3, y, teal, 0.65)
            circ(c, x - 3, y + 5, 1.4, bone)
        for y in (-25, -35, -45):
            curve(c, -36, y - 9, -12, y - 5, 27, y + 16, alpha(teal, 0.58), 1)
        c.restore()
    sh = "M-56 -61 Q-22 -86 30 -84 Q62 -75 66 -61 Q59 -38 19 -38 Q-21 -39 -56 -61Z"
    path(c, sh, 0xF6051533)
    path(c, sh, teal, 1.7)
    c.save()
    c.clipPath(shape(sh), doAntiAlias=True)
    for j in range(12):
        x = -46 + j * 6.6
        for d in (-1, 1):
            h = 6 + j * 1.47
            curve(c, x, -61, x + 2, -61 + d * h, x - 11, -61 + d * h, teal, 2.8)
            curve(c, x, -61, x + 2, -61 + d * h, x - 11, -61 + d * h, bone, 1.2)
            circ(c, x - 11, -61 + d * h, 1.9, bone)
    c.restore()
    line(c, -51, -61, 49, -61, teal, 2.1)
    for x in range(-46, 34, 6):
        rect(c, x, -64, 4, 6, bone, 1)
    for j in range(9):
        circ(c, -29 - 6 * j, -72 + 4 * sin(w - j * 0.46), 2.8 - j * 0.22, bone)
    for d in (-1, 1):
        oval(c, 44, -61 + d * 6, 11, 8, teal, 2)
        circ(c, 45, -61 + d * 6, 4, bone)
        circ(c, 47, -61 + d * 6, 2, night)
    led(c, 59, -61, 3, teal)
    if on:
        glow(c, -46 + t * 60 % 90, -61, 27, teal, 0.7)


def tree(c, t, i, on):
    green = 0xFF113C38
    rose = 0xFFC63954
    h = 75 + 14 * min(i, 6) if i else 107
    at(c, 0, -32, (h - 15) / 150)
    for j in range(14):
        d = (-1) ** j
        x = d * (65 - abs(8 - j) * 4) + 4 * sin(t * 2 + j)
        y = -32 - j * 7
        curve(c, 10 if y < -57 else -4, y, x * 0.72, y - 4, x, y - 31, GILT, 1.7)
        at(c, x, y - 26)
        c.scale(d, 1)
        if j % 4 in (0, 1):
            path(c, "M-6 5 C-57 69 58 17 12 12 C3 13 6 28 17 21", GILT, 1.4)
        if j >= 8:
            path(c, "M-2 0 Q-56 -52 -56 -8 Q-51 4 -42 -8 Q-41 -16 -47 -14", GILT, 1.2)
        for angle in (36, -43, 153, 198):
            at(c, 0, 0, 1.2 if angle > 100 else 1, angle + 4 * sin(j + t))
            sh = "M0 0 Q14 -11 25 0 Q13 11 0 0Z"
            path(c, sh, green)
            path(c, sh, GILT, 0.96)
            curve(c, 0, 0, 16, -3, 22, 0, GILT, 0.82)
            c.restore()
        if j % 3 == 0 or (i >= 4 and j % 4 == 1):
            at(c, 0, 0, (1 + 0.08 * sin(t * 4 + j)) * (1 if j % 3 == 0 else 0.69), j * 11)
            for k in range(6):
                c.rotate(60)
                oval(c, 0, -6, 4.4, 7, rose if j % 2 else 0xFFFF9E78)
                oval(c, 0, -6, 4.4, 7, IVORY, 1)
                line(c, 0, -3, 0, -9, GILT, 1)
            circ(c, 0, 0, 5, green)
            star(c, 0, 0, 5, GILT, 17 * t)
            c.restore()
        c.restore()
    star(c, 0, -148, 17, IVORY, t * 13)
    c.restore()
    rect(c, -24, -31, 48, 29, green, 6)
    rect(c, -24, -31, 48, 29, GILT, 6, 1.7)
    rect(c, -29, -34, 58, 6, GILT, 2)
    for x in (-18, 18, 0):
        star(c, x, -17, 6, GILT)


def train(c, t, i, on):
    navy = 0xFF111746
    cobalt = 0xFF353794
    rect(c, -72, -37, 143, 10, navy, 2)
    rect(c, -72, -37, 143, 10, GILT, 2, 1.5)
    rect(c, -66, -113, 55, 84, navy, 4)
    rect(c, -66, -113, 55, 84, GILT, 4, 1.4)
    rect(c, -71, -119, 67, 10, cobalt, 3)
    rect(c, -71, -119, 67, 10, GILT, 3, 1.2)
    for x in (-59, -38):
        rect(c, x, -105, 19, 26, GILT, 8)
        rect(c, x + 2, -103, 15, 24, cobalt, 7)
        star(c, x + 9, -93, 7, IVORY, 13 * t)
    rect(c, -22, -84, 80, 53, navy, 13)
    rect(c, -22, -84, 80, 53, GILT, 13, 1.7)
    for x in (-16, 33):
        rect(c, x, -83, 3, 48, GILT)
    for x, y, r in [(-40, -56, 20), (10, -59, 21)]:
        at(c, x, y, 1, 17 * t)
        circ(c, 0, 0, r, cobalt)
        circ(c, 0, 0, r, GILT, 1.4)
        circ(c, 0, 0, r * 0.81, GILT, 0.86)
        for k in range(16):
            c.rotate(22.5)
            line(c, 0, -r, 0, -r * (0.85 if k % 2 else 0.67), IVORY, 1.1)
        if x < 0:
            star(c, 0, 0, 13, GILT)
            star(c, 0, 0, 8, IVORY, 45)
        else:
            for k in range(3):
                c.rotate(60)
                oval(c, 0, 0, 14, 5, IVORY, 0.99)
            led(c, 0, 0, 4, GILT)
        c.restore()
    for x, r in ((-49, 17), (-10, 17), (27, 11), (48, 11)):
        circ(c, x, -r - 2, r, GILT, 1.6)
        circ(c, x, -r - 2, r * 0.72, cobalt)
        star(c, x, -r - 2, r * 0.72, IVORY, t * (361 if on else 65))
    line(
        c, -49 + 9 * cos(6 * t), -19 + 9 * sin(6 * t), -10 + 9 * cos(6 * t), -19 + 9 * sin(6 * t), GILT, 2
    )
    for q in range(4):
        a = (t * 1.2 + q / 4) % 1
        star(c, 26 + 11 * sin(q + a * 3), -111 - 38 * a, 6 - a * 4, alpha(GILT, 1 - a * 0.72), t * 25)


def embellish(c, n, x, y, k, angle, i, t, on=False):
    if n == 31:
        return
    at(c, x, y, k, angle)
    [scan, koi, balloon, blimp, plane, manta, tree, train][n - 32](c, t, i, on)
    if i:
        color = [0xFF7EFFAD, GILT, IVORY, IVORY, IVORY, 0xFFB8FFF6, GILT, GILT][n - 32]
        dark = [0xFF07190C, TAR, 0xFF98505F, 0xFF48281A, 0xFF153D49, 0xFF09274B, 0xFF12362A, 0xFF101541][
            n - 32
        ]
        rect(c, -13, -29, 26, 20, dark, 4)
        rect(c, -13, -29, 26, 20, color, 4, 1.2)
        numeral(c, 0, -19, i, 11, color)
    c.restore()
