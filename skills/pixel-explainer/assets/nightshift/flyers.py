"""Nine original contraptions. Local origin is the middle of the landing skids."""

from math import cos, sin, tau

from ink import (
    DARK,
    GOLD,
    ICE,
    alpha,
    at,
    circ,
    cog,
    colors,
    curve,
    fade,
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
    shape,
    star,
    stroke,
)

HEIGHT = [200, 105, 129, 193, 123, 110, 128, 180, 152]


def metal(l, r, base=ICE):
    return grad(l, 0, r, 0, fade(base, 0.48), base, fade(base, 1.15), fade(base, 0.85), fade(base, 0.52))


def port(c, x, y, r, v):
    circ(c, x, y, r + 2, DARK)
    circ(c, x, y, r, metal(x - r, x + r))
    circ(c, x, y, r * 0.8, 0xFF15253D)
    circ(c, x, y, r * 0.66, grad(0, y - r, 0, y + r, v, 0xFF081633))
    oval(c, x - 0.22 * r, y - 0.23 * r, r * 0.29, r * 0.15, 0xC4FFFFFF)


def rocket(c, t, i, on, light, red, white, ink, rim):
    # Polished racer waiting at right, painted salvaged prototypes at left.
    body = 0xFFEFF2FA if i != 4 else 0xFFFFB667
    dark = 0xFF222A3D
    stripe = red if i in (0, 1, 5, 6) else (0xFF2CA3AF if i == 2 else 0xFF3172B8)
    for sign in (-1, 1):
        c.save()
        c.scale(sign, 1)
        poly(
            c,
            [(13, -59), (42, -24), (43, -2), (12, -14)],
            grad(15, 0, 44, 0, fade(stripe, 0.59), stripe, fade(stripe, 0.78)),
        )
        stroke(c, [(17, -58), (43, -24), (43, -2)], DARK, 1.4)
        line(c, 39, -21, 39, -12, 0x8DFFF5D3, 1)
        if i >= 5:
            rect(c, 21, -98, 16, 86, metal(21, 37, body), 7)
            rect(c, 21, -50, 16, 6, stripe)
            poly(c, [(21, -13), (37, -13), (39, -4), (19, -4)], dark)
            if on:
                glow(c, 29, 0, 25, light, 0.89)
        c.restore()
    poly(c, [(-10, -18), (10, -18), (14, -1), (-14, -1)], metal(-14, 14, 0xFF76869F))
    rect(c, -14, -5, 28, 5, dark)
    if on:
        led(c, 0, 0, 5, light)
    nose = "M-19 -13 L-19 -150 Q-18 -177 0 -200 Q18 -177 19 -150 L19 -13Z"
    path(c, nose, metal(-19, 19, body))
    path(c, nose, DARK, 1.3)
    if i:
        path(c, "M-18.5 -151 Q-18 -177 0 -200 Q18 -177 18.5 -151Z", metal(-19, 19, stripe))
    for y, z, v in [
        (-151, 1, dark),
        (-141, 11, metal(-19, 19, dark)),
        (-128, 3, stripe),
        (-49, 2, stripe),
        (-18, 4, dark),
    ]:
        rect(c, -18.6, y, 37.2, z, v)
    port(c, 0, -108, 8, rim)
    if i:
        numeral(c, 0, -76, i, 19, dark)
    else:
        path(c, "M0 -81 L-8 -65 L0 -69 L8 -65Z", stripe)
    for y in [-54, -21, -145]:
        for x in range(-15, 16, 6):
            circ(c, x, y, 0.82, 0x7224293C)
    if i >= 6:
        for x in (-22, 22):
            led(c, x, -85, 2.3, light)
    line(c, -13, -124, -13, -56, 0x96FFFFFF, 1.3)


def drone(c, t, i, on, v, z, white, ink, rim):
    for x in [-57, 57]:
        d = 1 if x > 0 else -1
        line(c, x, -51, x - 31 * d, -34, ink, 13)
        line(c, x, -51, x - 31 * d, -34, white, 7)
        rect(c, x - 11, -72, 22, 26, metal(x - 11, x + 11, ink), 6)
        for y in range(-67, -48, 5):
            line(c, x - 8, y, x + 8, y, v if y % 2 else z, 1.5)
        at(c, x, -74, 1)
        a = t * (51 if on else 5)
        oval(c, 0, 0, 30, 6, alpha(v, 0.28 if on else 0.08))
        oval(c, 0, 0, 30, 6, v, 2)
        for j in range(3):
            b = a + j * tau / 3
            line(c, 0, 0, 28 * cos(b), 6 * sin(b), ICE, 2)
        led(c, 0, 0, 3, z)
        c.restore()
        stroke(c, [(d * 23, -24), (d * 34, -5), (d * 46, -5)], white, 4)
        line(c, d * 10, -76, d * 21, -98, v, 1.8)
        led(c, d * 21, -98, 2, z)
    rect(c, -37, -78, 74, 56, grad(0, -78, 0, -22, white, v, ink), 19)
    rect(c, -37, -78, 74, 56, DARK, 19, 2)
    rect(c, -32, -70, 64, 29, 0xFF110E27, 12)
    glow(c, 0, -54, 48, v, 0.23)
    for x in (-14, 14):
        rect(c, x - 3.5, -63, 7, 14, v, 3)
    rect(c, -19, -34, 38, 5, z, 2)
    port(c, 0, -19, 7, v)
    if i >= 5:
        for x in [-76, 76]:
            stroke(c, [(x * 0.86, -48), (x, -30), (x, -18)], z, 4)
            led(c, x, -17, 3, v)


def fish(c, t, i, on, v, z, white, ink, rim):
    # A silk carp. Fins and tail flex independently of the hull.
    w = sin(t * 5) * 6
    at(c, -40, -70, 1, 12 * sin(t * 4))
    path(c, "M0 0 Q-8 -32 -45 -40 Q-42 -12 -29 0 Q-46 12 -44 38 Q-14 30 0 0Z", grad(-45, 0, 1, 0, v, z))
    for y in [-36, -21, 22, 33]:
        curve(c, 0, 0, -32, y * 0.44, -42, y, ink, 1)
    c.restore()
    for x in (-25, 15):
        line(c, x, -50, x + w, -18, ink, 1.3)
        led(c, x + w, -20, 3, v)
        for j in [-3, 0, 3]:
            line(c, x + w, -16, x + 2 * w + j, -3, z, 2)
    path(c, "M-35 -84 Q-18 -126 24 -123 L36 -92Z", z)
    glow(c, 0, -72, 109, v, 0.45)
    oval(c, 5, -72, 62, 39, radial(9, -81, 69, 0xFFFFF7AE, 0xFFFFB52B, z, ink))
    oval(c, 5, -72, 62, 39, ink, 1.9)
    for x in range(-37, 21, 13):
        h = 33 * (1 - ((x - 5) / 62) ** 2) ** 0.5
        curve(c, x, -72 - h, x - 17, -72, x, -72 + h, alpha(ink, 0.46), 1.5)
        for m in [-1, 0, 1]:
            y = -72 + m * 15
            curve(c, x - 4, y - 7, x - 17, y, x - 4, y + 7, 0xFFBF421B, 1.2)
    for d in [-1, 1]:
        curve(c, -38, -72 + d * 25, 2, -72 + d * 52, 54, -72 + d * 22, v, 2)
    curve(c, 28, -104, 7, -71, 28, -39, ink, 2)
    circ(c, 41, -79, 13, white)
    circ(c, 41, -79, 10, ink)
    circ(c, 45, -83, 4, ICE)
    curve(c, 52, -62, 62, -59, 66, -67, ink, 2.5)
    curve(c, 60, -62, 90, -72, 78, -35 + w, v, 1.9)
    curve(c, 60, -62, 84, -47, 62, -29 + w, v, 1.6)
    at(c, 9, -59, 1, w)
    path(c, "M0 0 Q-15 28 -44 21 Q-25 -10 0 0Z", z)
    curve(c, 0, 0, -27, 16, -43, 21, v, 1.8)
    c.restore()
    if i >= 5:
        star(c, -12, -83, 14, ICE, t * 20)


def balloon(c, t, i, on, v, z, white, ink, rim):
    for x in [-16, 16]:
        line(c, x, -22, 2.9 * x, -89, ink, 2.1)
        line(c, x, -22, 1.2 * x, -78, white, 1.5)
    sh = "M0 -193 C-85 -194 -77 -112 -24 -66 L-15 -51 L15 -51 L24 -66 C77 -112 85 -194 0 -193Z"
    path(c, sh, grad(-63, 0, 63, 0, ink, z, white, z, ink))
    c.save()
    c.clipPath(shape(sh), doAntiAlias=True)
    for j in [-1, 1]:
        c.save()
        c.scale(j, 1)
        path(c, "M0 -193 C53 -177 41 -103 9 -46 L2 -46 Q17 -128 0 -193Z", white)
        path(c, "M0 -193 C83 -190 69 -104 15 -49 L22 -49 C101 -111 85 -198 0 -193Z", 0xFFEA532B)
        curve(c, 0, -192, 62, -149, 9, -52, alpha(ink, 0.58), 1.1)
        for y in [-125, -97]:
            for k in [0, 1, 2]:
                poly(c, [(k * 23, y), (k * 23 + 12, y + 9), (k * 23 + 23, y), (k * 23 + 12, y - 9)], ink)
        c.restore()
    c.restore()
    path(c, sh, ink, 1.8)
    rect(c, -16, -55, 32, 7, ink)
    rect(c, -21, -25, 42, 23, 0xFF9D4625, 5)
    for y in range(-21, -3, 5):
        line(c, -18, y, 18, y, 0xFFD98B3B, 1.2)
    for x in [-15, 15]:
        rect(c, x - 2, -24, 4, 22, ink)
    line(c, -22, -26, 22, -26, white, 4)
    if on:
        glow(c, 0, -54, 47, GOLD, 0.84)
        poly(c, [(-5, -31), (5, -31), (0, -59 + 5 * sin(t * 21))], 0xFFFFF081)
    if i >= 5:
        star(c, 0, -148, 13, v, -6)


def airship(c, t, i, on, v, z, white, ink, rim):
    for x in [-41, 32]:
        line(c, x, -50, x * 0.61, -23, ink, 3)
        curve(c, x, -41, x * 0.4, -19, 0, -26, ink, 1.3)
    rect(c, -36, -33, 74, 29, metal(-36, 38, 0xFFA76531), 7)
    rect(c, -37, -23, 75, 7, ink)
    for x in [-22, -7, 8, 23]:
        port(c, x, -22, 4, v)
    for y in [-117, -45]:
        poly(c, [(-44, -77), (-86, y), (-84, -79), (-61, -88)], z)
    oval(c, 0, -80, 80, 41, grad(0, -120, 0, -39, white, 0xFFD8A76D, 0xFF97572D, ink))
    oval(c, 0, -80, 80, 41, ink, 2)
    for y in [-60, -25, 22, 57]:
        curve(c, -79, -80, 0, -80 + y, 79, -80, ink, 1.3)
    for j in range(-3, 4):
        x = j * 20
        h = 40 * (1 - (x / 80) ** 2) ** 0.5
        curve(c, x, -80 - h, x - 18, -80, x, -80 + h, ink, 1.5)
        led(c, x, -80, 1.7, v)
    port(c, 10, -81, 16, v)
    cog(c, 10, -81, 11, ink, t * 45)
    at(c, -45, -16, 1)
    line(c, 0, 0, 11, -1, ink, 4)
    oval(c, -2, 0, 3, 17 * abs(cos(t * (42 if on else 4))), rim)
    c.restore()
    if i >= 5:
        rect(c, -22, -124, 44, 5, ink, 2)


def plane(c, t, i, on, v, z, white, ink, rim):
    for x in [-36, 32]:
        line(c, x, -54, x + 8, -13, ink, 4)
        circ(c, x + 8, -12, 11, DARK)
        circ(c, x + 8, -12, 5, white)
        circ(c, x + 8, -12, 3, ink)
    path(c, "M-61 -54 Q-67 -111 -84 -96 L-83 -56 L-56 -44Z", z)
    path(
        c,
        "M-78 -61 Q32 -90 62 -74 L64 -31 Q14 -17 -78 -49Z",
        grad(0, -77, 0, -31, white, z, fade(z, 0.6)),
    )
    stroke(c, [(-69, -53), (-5, -51), (40, -43)], white, 4)
    rect(c, -87, -53, 37, 5, white, 2)
    rect(c, 46, -75, 21, 45, metal(46, 67, 0xFF474960), 8)
    for y in range(-65, -37, 5):
        line(c, 50, y, 62, y, ink, 1.6)
    path(c, "M-9 -73 Q8 -103 27 -72Z", 0xFFC6EFF7)
    path(c, "M-9 -73 Q8 -103 27 -72Z", ink, 2)
    for x in [-19, 31]:
        line(c, x, -99, x + 15, -33, ink, 2.4)
        line(c, x + 15, -99, x, -33, ink, 1.5)
    for y in [-99, -32]:
        rect(c, -38, y - 6, 97, 10, grad(0, y - 6, 0, y + 4, white, z), 4)
        rect(c, -38, y - 6, 97, 10, ink, 4, 1.2)
    line(c, 67, -54, 78, -54, ink, 5)
    oval(c, 75, -54, 7, 45, 0x5CFFFFFF)
    t1 = t * (47 if on else 7)
    line(c, 75 + 5 * cos(t1), -54 - 44 * sin(t1), 75 - 5 * cos(t1), -54 + 44 * sin(t1), white, 3)
    circ(c, 75, -54, 6, z)
    circ(c, -35, -60, 10, ink)
    star(c, -35, -60, 9, v)
    if i >= 5:
        line(c, -77, -88, -63, -86, white, 3)


def manta(c, t, i, on, v, z, white, ink, rim):
    w = t * (6 if on else 3.6)
    for k in [-1, 1]:
        curve(c, -34, -71, -76, -89 + k * 21, -88, -54 + sin(w + k) * 26, v, 1.5)
    for j in range(9):
        x = -29 - 6 * j
        circ(c, x, -72 + 4 * sin(w - j * 0.46), 4 - j * 0.3, rim)
    glow(c, 0, -60, 95, v, 0.32)
    for j in [-1, 1]:
        at(c, -4, -61)
        c.scale(1, j)
        c.skew(0, 0.11 * cos(w))
        c.scale(1, 0.77 + 0.23 * sin(w))
        path(c, "M-44 0 Q-18 -18 -38 -65 Q24 -53 44 -8 L34 0Z", grad(0, 0, -20, -62, ink, rim, z))
        path(c, "M-44 0 Q-18 -18 -38 -65 Q24 -53 44 -8", v, 2.1)
        for q in range(5):
            curve(c, 24 - q * 10, -5, -12 - q * 4, -24, -32, -57 + q * 6, alpha(v, 0.65), 1)
            circ(c, 16 - q * 8, -25 - 4 * q, 1.8, white)
        c.restore()
    path(
        c,
        "M-56 -61 Q-22 -86 30 -84 Q62 -75 66 -61 Q59 -38 19 -38 Q-21 -39 -56 -61Z",
        grad(0, -85, 0, -38, 0xFF1F1E54, 0xFF282C8A, v),
    )
    curve(c, -53, -61, -8, -95, 49, -75, v, 2)
    port(c, 38, -64, 7, z)
    for x in range(-32, 28, 9):
        led(c, x, -56 - 3 * sin(0.13 * x + t), 1.4, v)
    for y in [-1, 1]:
        curve(c, 50, -59, 78, -50 + 19 * y, 83, -61 + 23 * y + 6 * sin(w), v, 2)
    if i >= 4:
        star(c, 0, -65, 10, white)


def tree(c, t, i, on, v, z, white, ink, rim):
    # Sapling in a hand-thrown pot, opening to full bloom in the final lift.
    rect(c, -25, -30, 50, 28, metal(-25, 25, 0xFFCA653C), 6)
    rect(c, -29, -34, 58, 9, 0xFFFFB866, 3)
    h = 75 + 14 * min(i, 6)
    if not i:
        h = 107
    at(c, 0, -32, (h - 15) / 150)
    path(
        c,
        "M-13 0 Q-21 -39 2 -74 Q24 -102 -1 -150 Q28 -107 17 -75 Q-5 -38 17 0Z",
        grad(-16, 0, 21, 0, ink, 0xFFAD6741, ink),
    )
    for j in range(14):
        sign = (-1) ** j
        y = -32 - j * 7
        x = sign * (65 - abs(8 - j) * 4) + 4 * sin(t * 2 + j)
        xx = 10 if y < -57 else -4
        curve(c, xx, y, x * 0.72, y - 4, x, y - 31, 0xFFA26B3C, 4.8)
        for k in range(4):
            at(c, x + (k % 2 - 1) * 17 * sign, y - 22 - k * 4, 1, 44 + 90 * k + 9 * sin(t + j))
            oval(c, 0, 0, 16, 7, [ink, rim, 0xFF369572, 0xFF2FBC8A][k])
            line(c, -14, 0, 14, 0, 0xB1CEFFD5, 0.9)
            c.restore()
        if i >= 4 or j % 3 == 0:
            glow(c, x, y - 26, 19, z, 0.59)
            for k in range(5):
                circ(c, x + 4 * cos(k * tau / 5), y - 26 + 4 * sin(k * tau / 5), 3.8, z)
            circ(c, x, y - 26, 3, v)
    star(c, 0, -148, 17, v, t * 13)
    c.restore()


def train(c, t, i, on, v, z, white, ink, rim):
    for j in range(2):
        x = 26 + j * 6 * sin(t * 2)
        oval(c, x, -113 - j * 12, 17 + j * 4, 6 + j * 3, alpha(v, 0.46 - 0.2 * j))
    rect(c, -66, -113, 55, 84, grad(-66, 0, -10, 0, ink, rim, ink), 4)
    rect(c, -71, -119, 67, 11, v, 4)
    rect(c, -57, -105, 35, 24, 0xFFFFD464, 4)
    rect(c, -57, -105, 35, 24, ink, 4, 2)
    line(c, -39, -104, -39, -81, ink, 3)
    rect(c, 18, -103, 20, 48, metal(18, 38, ink))
    path(c, "M13 -110 L43 -110 L38 -91 L18 -91Z", v)
    rect(c, -22, -84, 80, 55, grad(0, -84, 0, -29, rim, ink, DARK), 13)
    for x in [-17, 11, 36]:
        rect(c, x, -83, 4, 51, v)
    oval(c, 54, -57, 13, 25, ink)
    oval(c, 54, -57, 13, 25, v, 3)
    led(c, 60, -59, 6.4, v)
    rect(c, -72, -37, 143, 10, z, 2)
    poly(c, [(49, -28), (65, -28), (79, -6), (55, -6)], v)
    for j, x in enumerate([-49, -10, 27, 48]):
        r = 17 if j < 2 else 11
        y = -r - 2
        circ(c, x, y, r, DARK)
        cog(c, x, y, r * 0.89, v, t * (361 if on else 65))
    line(
        c,
        -49 + 9 * cos(6 * t),
        -19 + 9 * sin(6 * t),
        -10 + 9 * cos(6 * t),
        -19 + 9 * sin(6 * t),
        white,
        3,
    )
    star(c, -39, -57, 14, v, t * 18)
    if i >= 5:
        glow(c, 68, -58, 44, v, 0.8)


def draw(c, n, x, y, k, angle, i, t, on=False):
    at(c, x, y, k, angle)
    if n == 31:
        rocket(c, t, i, on, *colors(n))
    else:
        [drone, fish, balloon, airship, plane, manta, tree, train][n - 32](c, t, i, on, *colors(n))
        if i:
            rect(c, -13, -29, 26, 20, alpha(DARK, 0.89), 4)
            numeral(c, 0, -19, i, 11, colors(n)[0])
    c.restore()
