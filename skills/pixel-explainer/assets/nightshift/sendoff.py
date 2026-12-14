"""The sixth departure. Folding supports, a rolling wake and loose drawings."""

from math import cos, pi, sin, tau

from ink import (
    DARK, GOLD, ICE, alpha, at, circ, cog, colors, curve, glow,
    led, line, oval, path, poly, rect, sat, smooth, star, stroke,
)


def _blade(c, n, t, release):
    # Draw one support from its lower hinge to its top. Positive x faces out.
    light, paint, white, dark, rim = colors(n)
    if n == 31:
        # Open lattice lets the moving launch lights show through.
        for x in (-7, 7):
            line(c, x, 0, x, -88, DARK, 6)
            line(c, x, 0, x, -88, rim, 3)
        for i in range(5):
            h = -17 * i
            line(c, -7, h, 7, h - 17, white, 2)
            line(c, 7, h, -7, h - 17, rim, 1.5)
        rect(c, -17, -92, 26, 12, dark, 2)
        rect(c, -17, -91, 24, 5, paint)
        led(c, 0, -94, 3, GOLD)
    elif n == 32:
        for i in range(6):
            h = -14 * i
            power = .5 + .5 * sin(12 * t + i)
            pts = [(-8, h - 1), (-8, h - 10), (0, h - 14), (8, h - 10), (8, h - 1), (0, h - 5)]
            poly(c, pts, alpha(light, .13 + .8 * power))
            poly(c, pts, white, 1.3)
        stroke(c, [(-23, -80), (-23, -91), (13, -91), (13, -68)], white, 2)
        line(c, -8, -87 - 4 * cos(9 * t), 8, -87 - 4 * cos(9 * t), light, 1.5)
    elif n == 33:
        for i in range(5):
            at(c, 0, -i * 15, 1, (i - 2) * 3)
            path(c, "M-3 2 Q-18 -8 0 -27 Q18 -8 3 2Z", paint)
            path(c, "M-3 2 Q-18 -8 0 -27 Q18 -8 3 2Z", light, 1.4)
            curve(c, -6, -13, 0, -4, 6, -13, white, 1.2)
            c.restore()
        for side in (-1, 1):
            curve(c, 0, -79, 20 * side, -88, side * 13, -98, light, 2.1)
        led(c, 0, -90, 5, GOLD)
    elif n == 34:
        for i in range(5):
            r = 13 - i
            h = -16 * i
            circ(c, 0, h, r, 0xFF4776A1)
            circ(c, 0, h - 1, r - 1.4, 0xFFFFFAEF)
            oval(c, -3, h + 3, r * .64, 3, 0xFFA1DBFA)
        at(c, 0, -82, 1, -10 * release)
        for i in range(6):
            c.rotate(60)
            line(c, 0, 0, 0, -15, dark, 4)
            line(c, 0, 0, 0, -15, white, 2)
            stroke(c, [(-5, -12), (0, -8), (5, -12)], rim, 2)
        circ(c, 0, 0, 5, 0xFFFF8BAC)
        c.restore()
    elif n == 35:
        rect(c, -9, -84, 18, 86, dark, 4)
        for x in (-7, 7):
            line(c, x, -3, x, -84, light, 2)
        for i in range(4):
            h = -15 - 21 * i
            circ(c, 0, h, 11, dark)
            cog(c, 0, h, 10.4, white, (release * 90 + 6) * (-1) ** i)
        for x in (-13, 13):
            line(c, x, -86, x, -72, white, 2)
    elif n == 36:
        poly(c, [(-10, 0), (-8, -88), (13, -93), (10, 0)], 0xFF0F3949)
        for i in range(2):
            for j in range(8):
                x, y = -8 + i * 9, -11 - j * 10 - i * 3
                if (i + j) % 2:
                    poly(c, [(x, y), (x + 9, y - 3), (x + 9, y + 7), (x, y + 10)], white)
        poly(c, [(-10, -91), (13, -99), (13, -90), (-10, -82)], paint)
        line(c, 11, -89, 11, -3, light, 2)
    elif n == 37:
        # Flexible ribs trailing the tendon by a fraction of a cycle.
        for i in range(8):
            y = -i * 11
            r = 9 + 5 * sin(i * .55)
            x = 4 * sin(t * 8 - i * .61)
            curve(c, 0, y, x + r, y - 7, x, y - 14, light, 2.5)
            curve(c, 0, y, x - r, y - 7, x, y - 14, paint, 1.7)
            circ(c, x, y - 12, 2.5, ICE)
        for r in (6, 11):
            circ(c, 0, -89, r, light, 1.2)
        led(c, -3, -93, 2.4, white)
    elif n == 38:
        curve(c, 0, 0, -8, -32, 1, -82, dark, 6)
        curve(c, 0, 0, -8, -32, 1, -82, GOLD, 1.6)
        for i in range(5):
            at(c, -2, -14 * i, 1, (1 if i % 2 else -1) * 28)
            path(c, "M0 0 Q-13 -14 0 -28 Q14 -14 0 0Z", dark)
            path(c, "M0 0 Q-13 -14 0 -28 Q14 -14 0 0Z", white, 1.3)
            line(c, 0, 0, 0, -23, light, 1.1)
            c.restore()
        at(c, 0, -84, 1, release * 96)
        for i in range(6):
            c.rotate(60)
            oval(c, 0, -8, 4.7, 8.2, paint)
            oval(c, 0, -8, 4.7, 8.2, GOLD, 1)
        circ(c, 0, 0, 5, light)
        c.restore()
    else:
        # The station semaphore drops as the last signal changes.
        rect(c, -6, -84, 12, 86, dark, 2)
        for x in (-5, 5):
            line(c, x, -3, x, -85, GOLD, 1.5)
        for h in (-20, -42, -64):
            star(c, 0, h, 8, white, t * 50 + h)
        circ(c, 0, -84, 13, dark)
        circ(c, 0, -84, 12, light, 2)
        led(c, 0, -84, 6, 0xFF72FFAE if release > .48 else 0xFFFF8747)


def gantry(c, n, x, t):
    if not 28.5 < t < 31.32:
        return
    v, z, w, d, r = colors(n)
    reach = smooth(28.5, 29.23, t) - smooth(30.47, 31.32, t)
    release = smooth(29.65, 30.16, t)
    pulse = sin(pi * smooth(29.98, 30.36, t))
    for side in (-1, 1):
        # A piston runs between a fixed shoe and the middle of the arm.
        foot = 64 if n in (31, 32, 35, 36, 39) else 57
        at(c, x + side * foot, 641 + 4 * pulse)
        c.scale(side, 1)
        c.scale(reach ** .4, reach)
        angle = 63 - 52 * smooth(28.62, 29.31, t) + 63 * release - 5 * pulse
        u = angle * pi / 180
        ex, ey = 45 * sin(u), -45 * cos(u)
        line(c, 27, 1, ex, ey, d, 8)
        line(c, 27, 1, ex, ey, w, 3.1)
        line(c, 27, 1, 27 + .44 * (ex - 27), .44 * ey, r, 6.5)
        rect(c, -14, -2, 50, 9, d, 3)
        rect(c, -12, -1, 47, 2.3, v)
        at(c, 0, 0, 1, angle)
        _blade(c, n, t, release)
        c.restore()
        circ(c, 0, 0, 12, d)
        circ(c, 0, 0, 10, w, 1.6)
        led(c, 0, 0, 4.5, z if release < .49 else v)
        c.restore()


def wake(c, n, x, t):
    """Air rolls along the deck before it catches the drawings farther downwind."""
    if not 30 < t < 32.19:
        return
    light, paint, white, dark, rim = colors(n)
    for side in (-1, 1):
        at(c, x, 637)
        c.scale(side, 1)
        for i in range(3):
            age = sat((t - 30 - .094 * i) / (1.54 + .22 * i))
            if not 0 < age < 1:
                continue
            force = smooth(0, .12, age) * (1 - age) ** 1.45
            size = (22 + i * 8) * sin(pi * age) ** .6
            reach = 40 + (116 - 16 * i) * (1 - (1 - age) ** 5)
            h = 5 + (91 + 33 * i) * age ** 1.23
            band = [(22, -5), (reach * .47, -3)]
            for j in range(27):
                v = j / 26
                a = v * 1.7 * tau * smooth(-.22, .49, age)
                radius = size * (1 - .9 * v)
                band.append((reach + radius * sin(a), -h - size + radius * cos(a)))
            if n in (31, 34, 35, 39):
                # Backlit steam and wind-borne powder.
                for j in range(2, len(band), 2):
                    u, v = band[j]
                    rad = size * (.68 + .24 * sin(j * 13 + i))
                    tone = dark if n == 35 else rim if n in (31, 39) else white
                    circ(c, u, v, rad, alpha(tone, force * .39))
                    if j % 4 == 0:
                        curve(c, u - rad, v, u, v - 1.55 * rad, u + rad, v, alpha(white, force * .43), 1.4)
            elif n == 32:
                for j in range(1, len(band) - 1, 3):
                    line(c, *band[j], *band[j + 1], alpha(light, force * .94), 3.4)
            elif n in (33, 38):
                for j in range(3, len(band), 4):
                    at(c, *band[j], force, j * 35 + age * 300)
                    oval(c, 0, 0, 9, 4, paint)
                    oval(c, 0, 0, 9, 4, light, 1.3)
                    c.restore()
            elif n == 36:
                poly(c, [(14, -2), (reach, -h - 18), (reach - 12, -h - 5)], alpha(paint, force))
            else:
                for j in range(3, len(band), 3):
                    u, v = band[j]
                    radius = 4 + 3 * cos(j * 31)
                    circ(c, u, v, radius, alpha(light, force), 1.4)
                    circ(c, u - 1, v - 1, 1.2, alpha(white, force))
            stroke(c, band, alpha(white if n != 35 else dark, force * .68), 1.4)
        c.restore()


def papers(c, n, t):
    # Four existing notes lift in order. The two faces share a bent center
    # fold. Perspective changes sign as the paper tumbles edge-on.
    _, z, w, d, _ = colors(n)
    for j in range(4):
        x = 280 + j * 5
        y = 665
        angle = 8 * sin(j + t)
        u = sat((t - 30.14 - j * .106) / (3.22 - .24 * j))
        if not 0 < u < 1:
            at(c, x, y, 1, angle)
            rect(c, -10, -6, 20, 11, 0xFFE8DCB8, 1)
            line(c, -6, -3, 7, -3, 0xFF8C7967, .7)
            c.restore()
            continue
        h = 4 * u * (1 - u)
        phase = tau * u
        drift = sin(pi * u)
        x += (12 + 47 * j) * drift + 44 * sin(phase * 1.53 + j * .22) * h
        y -= (290 - 51 * j) * h + 13 * sin(4 * phase + j) * h
        # The nearest sheet flutters back past the watcher's reaching hand.
        tilt = cos(phase * (2 + j % 2))
        at(c, x, y, 1 + .81 * h, angle + (82 * sin(phase * 2 + j) + 50 * cos(phase)) * h)
        c.scale(1, tilt)
        edge = 1.9 * sin(5 * phase) * h
        rect(c, -10, -6, 20, 11, 0xFFE8DCB8, 1)
        line(c, -6, -3, 7, -3, 0xFF8C7967, .7)
        poly(c, [(-10, -6), (1, -6 + edge), (1, 5 + edge), (-10, 5)], alpha(w, .75 * h))
        line(c, 1, -6 + edge, 1, 5 + edge, alpha(d, .52 * h), .66)
        for i in range(3):
            line(c, -8, -3 + i * 2 + edge, -2, -3 + i * 2 + edge, alpha(d, h), .61)
        circ(c, 6, 1, 2.7, alpha(z, h))
        circ(c, 6, 1, 1.5, alpha(w, h), .62)
        c.restore()
