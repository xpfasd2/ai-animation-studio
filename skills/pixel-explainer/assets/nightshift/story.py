"""Moonbound: six trials in 36 seconds. Geometry, trails and actors share a master clock."""

import math
from functools import lru_cache
from math import cos, pi, sin, tau
from random import Random

import numpy as np
import skia as s

import actors
import arts
import canopy
import courier
import detailing
import dock
import flourish
import flyers
import ratchet
import salvage
import world
import tide
from dock import X, Y, Z
from ink import (
    GOLD,
    ICE,
    alpha,
    at,
    circ,
    colors,
    curve,
    ease,
    glow,
    grad,
    line,
    mix,
    oval,
    poly,
    rect,
    sat,
    smooth,
    star,
    stroke,
)

START = [0, 3.27, 6.26, 10.3, 15.7, 22.62]
TAKE = [2, 5, 8, 12.5, 19.5, 30]
END = [3, 6, 10, 15.5, 22.5, 34.5]
HITS = [(93, 626), (227, 635), (364, 604), (67, 548), (319, 370)]
W = [1.53, 0.87, 0.91, 1.16, 0.89, 0.92, 1.01, 1.02, 0.93]


# Four curved waypoints for every vehicle. Each flight uses a different path.
def fly(n, j, q):
    q = sat(q)
    mx, my, _r = world.moon(n)
    xx, yy = HITS[j] if j < 5 else (mx, my + 3)
    h = [81, 179, 335, 313, 340, 495][j]
    turn = sin(pi * q)
    if j == 5:
        u = smooth(0.0, 1, q)
        y = 637 + (yy - 637) * u
        x = X + (xx - X) * smooth(0.23, 0.98, q)
        dx, dy, rot = [
            (129 * turn * q, -16 * turn, 11 * sin(tau * q) - 54 * smooth(0.68, 0.98, q)),
            (102 * sin(q * tau) * turn, 72 * turn * sin(q * 2 * tau), 31 * sin(tau * q)),
            (
                188 * turn + 58 * sin(2 * tau * q) * turn,
                -60 * sin(tau * q),
                -19 - 20 * sin(tau * q),
            ),
            (-61 * sin(tau * q), -75 * turn, 10 * cos(tau * q)),
            (178 * turn, 7 * turn, -18 - 16 * turn),
            (
                123 * sin(q * tau * 1.5) * turn,
                68 * sin(2 * tau * q) * turn,
                -35 + 22 * sin(tau * q),
            ),
            (234 * turn, -72 * sin(q * tau) * turn, -38 - 21 * cos(q * tau)),
            (43 * turn * sin(q * 3 * pi), -70 * turn, 7 * sin(tau * q * 3)),
            (260 * turn, 33 * turn * sin(q * tau * 2), -25 - 16 * sin(q * tau)),
        ][n - 31]
        # Keep the leading edge of the train/biplane on its track.
        if n in (35, 36, 37, 39) and q > 0.6 and n != 36:
            rot += -118 * smooth(0.6, 0.85, q)
        if n == 31:
            rot *= smooth(0, 0.15, q)
        return max(63, x + dx), max(80, y + dy), rot * smooth(0, 0.17, q)
    x = mix(X, xx, q * q)
    y = mix(637, yy, q)
    roll = 0
    if j == 0:
        x += sin(9 * q) * 19 * turn
        y -= h * turn
        roll = 36 * sin(q * 8) - 62 * q
    elif j == 1:
        x += 34 * turn
        y -= h * turn
        roll = 156 * q * q + 19 * sin(q * 6)
    elif j == 2:
        x += 89 * turn
        y -= h * turn
        roll = 148 * q**1.7
    elif j == 3:
        x += 190 * turn * q
        y -= h * turn
        roll = 28 * sin(7 * q) - 181 * q**4
    else:
        x += 222 * turn * sin(5 * q)
        y -= h * turn
        roll = q * q * 394
    if n != 31:
        roll = roll * 0.42 - 12 * turn
    if n == 34:
        roll *= 0.3
    if n == 32:
        x += 57 * sin(17 * q) * turn
    if n == 33:
        y += 52 * sin(q * 8) * turn
    if n == 35:
        x += 73 * sin(8 * q) * turn
    if n == 36:
        x += 74 * sin(q * 9) * turn
    if n == 37:
        y += 36 * sin(q * 12) * turn
    if n == 38:
        x = mix(X, xx, q**3) + 29 * sin(q * 10) * turn
        roll *= 0.13
    if n == 39:
        x += 64 * sin(q * 10) * turn
    return max(42, min(487, x)), max(105, y), roll


def ksize(n, j, q):
    k = W[n - 31] * [0.37, 0.48, 0.61, 0.76, 0.86, 1.07][j]
    if n == 31:
        k *= [0.79, 0.87, 0.89, 0.9, 0.88, 0.99][j]
    return k * (1 - (0.935 if j == 5 else 0.42) * smooth(0.07, 1, q))


@lru_cache(5)
def seeds(n=0):
    rng = Random(n + 900)
    return [[rng.random() for _ in range(7)] for _ in range(110)]


@lru_cache(54)
def markers(n, j):
    """Emit at equal arc distances. Sleepers and leaves keep their world positions."""
    x, y, _ = fly(n, j, 0)
    items = [(0, x, y)]
    spacing = 8 if n in (31, 39) else 11
    count = 256
    pending = spacing
    for i in range(1, count + 1):
        xx, yy, _ = fly(n, j, i / count)
        step = math.hypot(xx - x, yy - y)
        while pending <= step:
            u = pending / step
            items.append(((i - 1 + u) / count, mix(x, xx, u), mix(y, yy, u)))
            pending += spacing
        pending -= step
        x, y = xx, yy
    return items


def plume(c, n, j, t, q):
    # Older exhaust expands, detaches and drifts. Other worlds use beads, petals or ribbons.
    v, z, w, d, r = colors(n)
    age = t - TAKE[j]
    duration = END[j] - TAKE[j]
    last = 1.15 if j != 5 else 4.5
    start = max(0, (age - last) / duration)
    if q <= 0 or start >= 1:
        return
    pts = []
    weights = []
    end = sat(q)
    strength = 1 - smooth(duration, duration + (1.2 if j == 5 else 0.88), age)
    if strength <= 0:
        return
    for m, (a, x, y) in enumerate(markers(n, j)):
        if a < start or a > end:
            continue
        dt = age - a * duration
        k = strength * smooth(0, 0.079, dt) * (1 - smooth(last * 0.67, last, dt))
        if n == 31:
            # Each puff grows in place, then curls off the axis with the wind.
            size = (5 + 12 * dt**0.52) * (1 if j == 5 else 0.78)
            density = max(0, 1 - dt / last) ** 1.6 * k * (0.67 + 0.21 * sin(55 * a + dt))
            bx = x + dt * (3.5 + 4 * sin(a * 21 + dt)) + 4 * sin(12 * a + t)
            by = y - 6 * dt
            glow(c, bx, by, size * 1.7, r, 0.35 * density)
            oval(c, bx, by, size, size * 0.86, alpha(0xFFA3ACC4, 0.17 * density))
            oval(c, bx - size * 0.41, by - size * 0.31, size * 0.51, size * 0.63, alpha(w, 0.19 * density))
            if dt < 0.48:
                glow(c, bx, by, 14, GOLD, density * (1 - dt / 0.48))
            continue
        if n not in (38, 39):
            x += dt * 3.5 * sin(3 * a + t)
        pts.append((x, y))
        weights.append((m, k, dt))
    if n != 31 and pts:
        x, y, _ = fly(n, j, end)
        pts.append((x, y))
        if n == 38:
            stroke(c, pts, alpha(0xFF23342B, strength), 11)
            stroke(c, pts, alpha(0xFF8CAC43, strength), 6)
            stroke(c, pts, alpha(0xFFE3DD76, strength * 0.86), 1.1)
        elif n == 39:
            # Offset both rails perpendicular to the local tangent, even on bends.
            for side in (-1, 1):
                rail = []
                for i, (px, py) in enumerate(pts):
                    x0, y0 = pts[max(i - 1, 0)]
                    x1, y1 = pts[min(i + 1, len(pts) - 1)]
                    b = math.atan2(y1 - y0, x1 - x0)
                    rail.append((px - 5 * side * sin(b), py + 5 * side * cos(b)))
                stroke(c, rail, alpha(d, strength), 4.6)
                stroke(c, rail, alpha(r, strength), 2.2)
        else:
            for i, opacity in ((10, 0.12), (4, 0.28), (1.45, 0.84)):
                stroke(c, pts, alpha(v if n != 36 else w, opacity * strength), i)
            if n in (32, 33, 37):
                ribbon = [
                    (x + 11 * sin(m * 0.32 + t * 4), y + 5 * cos(m * 0.49 + t))
                    for (x, y), (m, _, _) in zip(pts, weights)
                ]
                if len(ribbon) > 1:
                    stroke(c, ribbon, alpha(z, strength), 1.7)
        for i, (m, k, dt) in enumerate(weights):
            if k < 0.01:
                continue
            x, y = pts[i]
            xx, yy = pts[i + 1]
            if n == 38 and m % 2 == 0:
                side = 1 if m % 4 else -1
                rot = math.degrees(math.atan2(yy - y, xx - x)) + 90
                at(c, x, y, k, rot + side * (13 + 7 * sin(t + m)))
                c.scale(side, 1)
                oval(c, 10, -4, 14, 6, r)
                line(c, 0, 0, 21, -5, v, 1)
                c.restore()
                if m % 6 == 0:
                    at(c, x, y, k * smooth(0.035, 0.34, dt), m * 7)
                    for _ in range(5):
                        oval(c, 0, 4.5, 3.1, 5.3, z)
                        c.rotate(72)
                    circ(c, 0, 0, 3, w)
                    c.restore()
            elif n == 39 and m % 2 == 0:
                b = math.atan2(yy - y, xx - x)
                line(c, x - 9 * sin(b), y + 9 * cos(b), x + 9 * sin(b), y - 9 * cos(b), alpha(v, k), 2.1)
                if m % 6 == 0:
                    star(c, x, y, 6 * k, w)
            elif n not in (38, 39):
                x += sin(47 * m + dt) * 15
                if n in (34, 37):
                    y -= 14 * dt
                    bubbles = k * (2 + 3 * sin(m) ** 2)
                    circ(c, x, y, bubbles, alpha(v, k * 0.87), 1)
                    circ(c, x - 0.47 * bubbles, y - 0.48 * bubbles, k, w)
                elif n == 33:
                    at(c, x, y, k, 33 * sin(2 * dt + m))
                    oval(c, 0, 0, 2.1, 4.5, v)
                    c.restore()
                elif m % 3 == 0:
                    star(c, x, y, k * 5.5, v, t * 56)
    if q < 1:
        x, y, a = fly(n, j, q)
        k = ksize(n, j, q)
        if n == 31:
            at(c, x, y, k, a)
            glow(c, 0, 12, 56, 0xFFFF982C, 0.86)
            yy = 47 + abs(sin(39 * t)) * 34
            poly(
                c,
                [(-11, -3), (11, -3), (6, yy * 0.56), (0, yy), (-7, yy * 0.61)],
                grad(0, 0, 0, yy, ICE, GOLD, 0x00F98014),
            )
            poly(c, [(-6, 0), (6, 0), (0, yy * 0.63)], ICE)
            c.restore()
        else:
            glow(c, x, y, 35 * k, v, 0.78)
    if age < 1.25:
        for m, (a, b, d, e, f, g, h) in enumerate(seeds(1)[:22]):
            u = age / 1.25
            x = X + (a - 0.47) * (60 + 177 * u)
            y = 642 - u * b * 66
            rad = 6 + 25 * d
            if n in (31, 35, 36, 39):
                glow(c, x, y, rad, w, (1 - u) * 0.63)
            else:
                star(c, x, y, 6 * (1 - u), v if m % 2 else z, t * 60)


def burst(c, n, x, y, u, num=1, final=False):
    if u < 0 or u > 1.66:
        return
    v, z, w, _d, r = colors(n)
    hot = 0xFFFF9625 if n in (31, 36, 35) else z
    dr = sat(u / 1.66)
    p = 1 - (1 - dr) ** 3
    b = sat(u * 5)
    a = sat(1 - u / 0.6)
    glow(c, x, y, (110 if final else 181) + 60 * b, hot, a * 0.82)
    for j, (l, f, h, g, m, k, q) in enumerate(seeds(num + 1)[:62]):
        ang = tau * l
        dx = cos(ang)
        dy = sin(ang)
        speed = 29 + f * 157
        xx = x + p * dx * speed
        yy = y + p * dy * speed + 70 * u * u * (0 if final else 1)
        if yy > 670:
            yy = 670 - (yy - 670) * 0.17
        col = v if j % 2 else w
        if j < 14 and not final and n in (31, 35, 36, 39):
            rad = (17 + h * 42) * (0.3 + b)
            xx = x + p * dx * 74
            yy = y + p * dy * 40 - u * 75
            glow(c, xx, yy, rad, 0xFF8D8180, (1 - dr) * 0.72)
            glow(c, xx, yy, rad, hot, a * 0.65)
        elif n == 38 or n == 33:
            at(c, xx, yy, 1 - dr, ang * 39 + 120 * u)
            oval(c, 0, 0, 3, 7, v if j % 2 else z)
            c.restore()
        elif n == 37:
            circ(c, xx, yy, (1 - dr) * (1 + g * 8), alpha(r if j % 2 else v, 1 - dr), 1.7)
        elif j % 5 == 0:
            star(c, xx, yy, 9 * (1 - dr), col, 25 + u * 140)
        else:
            line(
                c,
                xx,
                yy,
                xx - dx * (13 * h + 2) * (1 - dr),
                yy - dy * (13 * h + 2) * (1 - dr),
                alpha(col, sat(1.43 - dr * 1.66)),
                0.7 + 2 * k,
            )
    if a:
        circ(c, x, y, 5 + b * 83, alpha(v, a * 0.73), 1.2)
        star(c, x, y, (24 if final else 92) * a, w, 38)
        glow(c, x, y, 81, w, a)
        if not final:
            rect(c, 0, 0, 540, 960, alpha(w, sat(1 - u * 9) * 0.34))


def perform(c, n, t, tags):
    j = max(i for i, a in enumerate(START) if a <= t)
    a, b = TAKE[j], END[j]
    q = (t - a) / (b - a)
    v, _z, w, d, _r = colors(n)
    # The second workshop tends one immaculate, stationary craft.
    tide.footing(c, n, Z, 0, W[n - 31], -1, 1)
    flyers.draw(c, n, Z, 638, W[n - 31] * (0.94 if n != 31 else 1), 0, 0, t)
    detailing.embellish(c, n, Z, 638, W[n - 31] * (0.94 if n != 31 else 1), 0, 0, t, False)
    if n == 38:
        for i in (1, -1):
            curve(c, Z, 638, Z + 36 * i, 648, Z + 59 * i, 650, d, 3)
    # Spread out and cut together the different stages of assembly.
    build = 1 if not j else smooth(START[j], a - (1.8 if j == 5 else 0.4), t)
    k = ksize(n, j, max(q, 0))
    x, y, rot = fly(n, j, q)
    ht = flyers.HEIGHT[n - 31]
    if q < 0:
        y = 638
        if j > 0:
            y -= sin(pi * build) * 39
            rot = -7 * (1 - build) * sin(t * 9)
        if 0 < build < 1:
            for m in range(3):
                yy = 638 - build * ht * k - 4 * m
                line(c, 65, yy, 178, yy, alpha(v, 0.7 - m * 0.18), 2)
            for m in range(9):
                p = (t * 3 + 0.112 * m) % 1
                star(c, 174 + p * 21 * sin(m), 629 - p * 47, 3.4 * (1 - p), v if m % 2 else w)
        if t > a - 0.45:
            x += 1.5 * sin(93 * t)
            glow(c, x, y - 5, 64, v, smooth(a - 0.46, a, t) * 0.8)
    if q < 1:
        tide.footing(c, n, x, max(0, 638 - y), k, t - a, build)
    flourish.ignition(c, n, X, 638, t, t - a, j)
    plume(c, n, j, t, q)
    if j and t < END[j - 1] + 1.15:
        plume(c, n, j - 1, t, 1.1)
    if q < 1 and build > 0.01:
        lift = smooth(0, 0.68, build)
        if j != 0 and lift < 1:
            c.save()
            c.clipRect(s.Rect.MakeXYWH(0, 637 - lift * (ht * k + 68), 540, ht * k + 199))
        if j == 5 and q > 0 and n == 39:
            for m in (2, 1):
                past = q - 0.063 * m
                if past > 0:
                    xx, yy, rr = fly(n, j, past)
                    at(c, xx, yy, k * 0.78, rr)
                    rect(c, -35, -38, 68, 40, d, 8)
                    rect(c, -35, -38, 68, 40, v, 8, 2)
                    for xx1 in (-27, -8, 11):
                        rect(c, xx1, -31, 12, 16, GOLD, 3)
                    c.restore()
        if q >= 0:
            flourish.slipstream(c, n, x, y, k, rot, t, q)
        flyers.draw(c, n, x, y, k, rot, j + 1, t, q >= 0)
        detailing.embellish(c, n, x, y, k, rot, j + 1, t, q >= 0)
        if j and lift < 1:
            c.restore()
    for h, tm in enumerate(END[:-1]):
        if tm <= t < tm + 1.66:
            burst(c, n, *HITS[h], t - tm, h)

    if ratchet.START <= t < ratchet.END:
        ratchet.draw(c, n, t)
    palm = []

    def dude(who, action, start, end, xx, yy=Y, face=1, scale=1, tag=True):
        phase = sat((t - start) / (end - start))
        if yy == Y and scale == 1:
            oval(c, xx, Y - 1, 32, 4, 0x68030716)
            oval(c, xx, Y - 1, 19, 2.6, 0x72030716)
        if action == "shock" and phase < 0.62:
            amp = sin(phase / 0.62 * pi)
            for m in range(3):
                angle = -0.9 + 0.45 * m
                px, py = xx - face * 23, yy - 109
                line(
                    c,
                    px + sin(angle) * 26,
                    py - cos(angle) * 26,
                    px + sin(angle) * (26 + amp * 11),
                    py - cos(angle) * (26 + amp * 11),
                    alpha(w, amp),
                    2.8,
                )
        wrist = palm if who == 0 and 6 <= t < 7.44 else None
        pos = actors.pose(c, n, who, action, t, phase, xx, yy, face, scale, wrist=wrist)
        if tag:
            tags.append((who, pos[0], pos[1] - [35, 40, 54, 42, 51, 44, 44, 46, 43][n - 31] * scale))

    if t < 1.27:
        dude(0, "run", 0, 1.27, 267 - 36 * smooth(0, 1.12, t), face=-1)
    elif t < 2.29:
        dude(0, "press", 1.27, 2.4, 231, face=-1)
    elif t < 3.54:
        dude(0, "duck", 2.29, 3.54, 232, face=-1)
    elif t < 4.53:
        dude(0, "build", 3.54, 4.53, 229, face=-1)
    elif t < 5.21:
        dude(0, "press", 4.53, 5.24, 231, face=-1)
    elif t < 6:
        dude(0, "shock", 5.21, 6, 231, face=-1)
    elif t < 6.69:
        dude(0, "fall", 6, 6.69, 231 + 23 * ease((t - 6) * 3), face=-1)
    elif t < 7.44:
        dude(0, "rise", 6.69, 7.44, 254 - 22 * smooth(6.69, 7.44, t), face=-1)
    elif t < 8.17:
        dude(0, "press", 7.44, 8.31, 231, face=-1)
    elif t < 9.55:
        dude(0, "point", 8.17, 9.55, 231, face=-1 if t < 8.93 else 1)
    elif t < 10.58:
        dude(0, "duck", 9.55, 10.58, 233)
    elif t < 11.68:
        dude(0, "build", 10.58, 11.68, 229, face=-1)
    elif t < 15.18 or t >= 28.48 and t < 34.5:
        # Leap from the edge of the deck onto the prototype.
        final = t > 20
        a0 = 28.48 if final else 11.68
        duration = 0.91 if final else 0.74
        u = sat((t - a0) / duration)
        jump = sat((u - 0.11) / 0.89)
        f = smooth(0, 1, jump)
        # A planted crouch precedes the push. The seat compresses on contact.
        squash = 10 * sin(pi * sat(u / 0.14))
        rebound = sat((t - a0 - duration) / 0.33)
        settle = 9 * sin(tau * rebound) * (1 - rebound)
        if u < 1:
            oval(c, 227, Y - 2, 32 * (1 - f), 4, alpha(d, 0.5 * (1 - f)))
        sc = mix(1, 0.72 * k, f)
        if not final:
            sc = max(0.49, sc)
        radius = ht * k * [1, 0.80, 0.72, 0.99, 0.86, 0.75, 0.69, 0.95, 0.83][n - 31]
        if n == 38 and not final:
            radius *= 0.81
        if n == 32:
            radius *= 0.93
        if n in (33, 35, 37):
            radius *= {33: 1.16, 35: 1.13, 37: 0.95}[n]
        if n == 36:
            radius *= 1.23
        desty = y - radius * cos(rot * pi / 180)
        destx = x + radius * sin(rot * pi / 180)
        if final and t >= 33.9:
            # Dismount in the last 18 frames. The rider, not the vehicle, meets the rim.
            progress = sat((t - 33.9) / 0.6)
            phase = 3.9 / 4.5
            px, py, ra = fly(n, 5, phase)
            initial = ksize(n, 5, phase)
            rad = radius * initial / k
            px += rad * sin(ra * pi / 180)
            py -= rad * cos(ra * pi / 180)
            mx, my, mr = world.moon(n)
            target = my - mr + 3
            size = 0.365 if n in (33, 34, 36, 37, 38, 39) else 0.415
            height = 20 + 0.28 * abs(py - target)
            dude(
                0,
                "bail",
                33.9,
                34.5,
                mix(px, mx, ease(progress)),
                mix(py, target, progress) - 4 * height * progress * (1 - progress),
                1,
                mix(0.72 * initial, size, ease(progress)),
                False,
            )
        elif not final and t >= 14.24:
            u = sat((t - 14.24) / 0.94)
            px, py, ra = fly(n, 3, (14.24 - 12.5) / 3)
            rad = ht * ksize(n, 3, 0.58) * [1, 0.80, 0.72, 0.99, 0.86, 0.75, 0.69, 0.95, 0.83][n - 31]
            rad *= {32: 0.93, 33: 1.16, 35: 1.13, 36: 1.23, 37: 0.95, 38: 0.81}.get(n, 1)
            px += rad * sin(ra * pi / 180)
            py -= rad * cos(ra * pi / 180)
            # A sideways push clears the failing vehicle. The canopy catches
            # the fall halfway down and brakes before the feet plant.
            e = ease(u)
            swing = (99 - 0.42 * (px - 90)) * sin(pi * u) * (1.5 - u)
            # The biplane and express roll right before peeling away.
            if n in (36, 39):
                swing += 39 * sin(pi * sat(u / 0.8)) ** 2
            descent = 1.6 * u**2 if u < 0.5 else 0.4 + (u - 0.5) * (2 - 0.8 * u)
            if u > 0.78:
                weight = smooth(0.78, 1, u)
                oval(c, 228, Y - 1, 18 + 14 * weight, 4, alpha(0xFF030716, weight * 0.49))
            dude(
                0,
                "glide",
                14.24,
                15.18,
                mix(px, 228, e) + swing,
                mix(py, Y, descent),
                1,
                mix(max(0.49, ksize(n, 3, 0.58) * 0.72), 1, e),
                False,
            )
        else:
            dude(
                0,
                "board" if u < 1 else "sit",
                a0 if u < 1 else a,
                a0 + duration if u < 1 else END[j],
                mix(227, destx, f),
                mix(Y - 60, desty, f) + squash + settle - 89 * 4 * jump * (1 - jump),
                1,
                sc,
                tag=(q < 0.20),
            )
    elif t < 16.34:
        canopy.release(c, n, t, 228, Y)
        dude(0, "duck", 15.18, 16.34, 228, face=-1, tag=t >= 15.4)
    elif t < 18.93:
        dude(0, "build", 16.34, 18.93, 229, face=-1)
    elif t < 19.8:
        dude(0, "press", 18.93, 19.8, 231, face=-1)
    elif t < 21.95:
        dude(0, "point", 19.8, 21.95, 230, face=-1 if t < 20.4 or t > 21.41 else 1)
    elif t < 23.28:
        dude(0, "shock", 21.95, 23.28, 231)
    elif t < 24.84:
        dude(
            0,
            "run",
            23.28,
            24.84,
            231 + 57 * sin((t - 23.28) / 1.56 * pi),
            face=1 if t < 24.06 else -1,
        )
    elif t < 27.84:
        dude(0, "rivet", ratchet.START, 27.84, 230, face=-1)
    elif t < 28.48:
        dude(0, "point", 27.84, 28.48, 229, face=-1)
    if 4.4 < t < 8.4:
        # Sample the same mount at separation even when rendering out of order.
        if salvage.BREAK < t < salvage.CATCH:
            u = salvage.BREAK - TAKE[1]
            x, y, rot = fly(n, 1, u)
            k = ksize(n, 1, u)
        salvage.draw(c, n, t, x, y, rot, k, palm)
    # The perfectionist never leaves the drawing board.
    intervals = [
        (0, 2.87, "plan"),
        (2.87, 3.58, "shock"),
        (3.58, 5.83, "polish"),
        (5.83, 6.78, "duck"),
        (6.78, 9.73, "plan"),
        (9.73, 10.62, "fall"),
        (10.62, 11.53, "rise"),
        (11.53, 13.7, "polish"),
        (13.7, 15.77, "point"),
        (15.77, 18.15, "plan"),
        (18.15, 20.14, "polish"),
        (20.14, 22.49, "build"),
        (22.49, 23.37, "shock"),
        (23.37, 26.6, "plan"),
        (26.6, 29.74, "polish"),
        (29.74, 30.75, "duck"),
        (30.75, 32.57, "shock"),
        (32.57, 34.58, "point"),
        (34.58, 37, "plan"),
    ]
    for t0, t1, act in intervals:
        if t0 <= t < t1:
            xx = 353 if act not in ("polish", "build") else 372 + (13 if n == 31 else 0)
            if act == "polish" or act == "build":
                xx = mix(353, xx, min(smooth(t0, t0 + 0.18, t), 1 - smooth(t1 - 0.18, t1, t)))
                star(c, xx + 46, 594 + sin(t * 7) * 10, 5 + 3 * cos(t * 13), ICE, t * 61)
            dude(
                1,
                act,
                t0,
                t1,
                xx,
                face=-1 if act in ("point", "shock", "duck") else 1,
                tag=t < 30.9,
            )
            break
    if t >= 34.5:
        x, y, radius = world.moon(n)
        burst(c, n, x, y, t - 34.5, n % 5, True)
        flourish.wreath(c, n, x, y, radius, t)
        star(c, x, y, 20 + 5 * cos(t * 12), ICE)
        glow(c, x, y, 75, GOLD, 0.42)
        landing = smooth(34.5, 34.81, t)
        # Plant the feet on the lit rim with a short settling bounce.
        foot = y - radius + 3 - 8 * sin(landing * pi)
        oval(c, x, y - radius + 3, 15 - 5 * sin(landing * pi), 3, 0xAB0D1324)
        dude(
            0,
            "cheer",
            34.5,
            35.9,
            x,
            foot,
            1,
            0.365 if n in (33, 34, 36, 37, 38, 39) else 0.415,
            False,
        )


def camera(t, n):
    # Reframe toward each test, back off for the moon shot.
    beats = [
        (0, 1, 255, 493),
        (1.65, 1.085, 253, 538),
        (2.8, 1.11, 197, 524),
        (3.62, 1, 220, 493),
        (5.85, 1.15, 210, 523),
        (6.34, 1.18, 223, 559),
        (7.8, 1.02, 233, 593),
        (8.94, 1.18, 254, 460),
        (9.67, 1.11, 337, 457),
        (10.35, 1.22, 332, 599),
        (11.57, 1.07, 215, 548),
        (12.49, 1.05, 182, 446),
        (13.71, 1.17, 224, 175),
        (15.48, 1.04, 249, 466),
        (17.1, 1.20, 207, 579),
        (19.45, 1.11, 196, 496),
        (21, 1.18, 245, 145),
        (22.6, 1.09, 331, 364),
        (23.2, 1.23, 306, 528),
        (25, 1.11, 240, 533),
        (27.89, 1, 218, 443),
        (29.77, 1.10, 192, 438),
        (30.52, 1.11, 166, 474),
        (32.4, 1, 247, 381),
        (34.2, 1, 240, 490),
        (36, 1.14, world.moon(n)[0], world.moon(n)[1]),
    ]
    for i, p in enumerate(beats[:-1]):
        t1 = beats[i + 1]
        if t < t1[0]:
            k = smooth(p[0], t1[0], t)
            zoom, x, y = [mix(p[j], t1[j], k) for j in [1, 2, 3]]
            break
    shake = sum(6.3 * math.exp(-6.6 * (t - b)) for b in END[:-1] if b < t) + 3 * smooth(29.88, 30, t) * (
        1 - smooth(30, 31.3, t)
    )
    # Variations on the same cuts. The compass drifts, the radar locks in steps.
    depth, travel, period = [
        (0, 0, 1),
        (0.045, 13, 2.3),
        (0.033, 20, 0.9),
        (0.044, 25, 0.77),
        (0.058, 8, 0.48),
        (0.08, 40, 1.8),
        (0.055, 39, 1.26),
        (0.019, 13, 0.7),
        (0.042, 26, 1.03),
    ][n - 31]
    lock = sin(t * period)
    if n == 32:
        level = math.floor(lock * 4)
        lock = (level + smooth(0.24, 0.76, lock * 4 - level)) / 4
    x += travel * lock
    zoom += shake * 0.006 + depth * (0.6 + 0.4 * lock)
    if ratchet.START < t < ratchet.END:
        # Keep the tool face in shot while the pilot crouches, then widen
        # to include the boarding move. The two labels stay in world space.
        q = smooth(ratchet.START, 25.85, t) * (1 - smooth(27.47, ratchet.END, t))
        x = mix(x, 149 + 8 * lock, q)
        y = mix(y, 576, q)
        zoom = mix(zoom, 1.39 + depth * 0.5, q)
    finish = smooth(33.6, 35.62, t)
    y = mix(y, 0, finish)
    zoom = mix(zoom, 1.095, finish)
    return zoom, (1 - zoom) * x + shake * sin(t * 114), (1 - zoom) * y + shake * cos(t * 97)


@lru_cache(9)
def water(n):
    layer = s.Surface(64, 720)
    cs = {
        34: (0x81DEECFF, 0xC0AACEDA, 0xFF8FBBD0),
        36: (0xB7353549, 0xF0163341, 0xFF132332),
        38: (0xB3689C75, 0xE531654B, 0xFF153531),
    }.get(n, (0x58010A19, 0xBD060C19, 0xE80A0914, 0xFF03040E))
    rect(layer.getCanvas(), 0, 0, 64, 720, grad(0, 0, 0, 720, *cs))
    return layer.makeImageSnapshot()


def image(n, t, width=1080):
    t = min(35.999, t)
    ratio = width / 540
    h = round(width * 16 / 9)
    buf = np.empty((h, width, 4), dtype="uint8")
    sf = s.Surface(buf, colorType=s.ColorType.kBGRA_8888_ColorType, alphaType=s.AlphaType.kPremul_AlphaType)
    c = sf.getCanvas()
    c.scale(ratio, ratio)
    c.save()
    z, dx, dy = camera(t, n)
    c.translate(dx, dy)
    c.scale(z, z)
    world.draw(c, n, t)
    arts.sky(c, n, t)
    courier.orbit(c, n, t, world.moon(n), TAKE)
    dock.site(c, n, t)
    tags = []
    perform(c, n, t, tags)
    dock.weather(c, n, t)
    c.restore()
    # Horizontal strips place a gently rippling, attenuated reflection on the water.
    base = round((681 * z + dy) * ratio)
    if base < h:
        a = base
        while a < h:
            span = round((4.8 + 3.6 * sin(a * 0.15) + 1.1 * cos(a * 0.25)) * ratio) + 1
            b = min(h, a + span)
            shift = round(
                (0.18 + (a - base) / (h - base) * 0.93)
                * ratio
                * (sin(a * 0.128 + t * 2) + 1.4 * sin(a * 0.039 + t * 5))
            )
            src = buf[2 * base - a - 1 : 2 * base - b - 1 : -1]
            if shift > 0:
                buf[a:b, shift:] = src[:, :-shift]
                buf[a:b, :shift] = src[:, :1]
            elif shift < 0:
                buf[a:b, :shift] = src[:, -shift:]
                buf[a:b, shift:] = src[:, -1:]
            else:
                buf[a:b] = src
            a = b
        y = base / ratio
        c.drawImageRect(
            water(n), s.Rect.MakeXYWH(0, y, 540, 964 - y), s.SamplingOptions(s.FilterMode.kLinear)
        )
        for i in range(44):
            x = i * 377 % 573 - 11
            q = y + 10 + (i * 37 % 209) + 3 * sin(i * 31 + t * 1.1)
            line(
                c,
                x,
                q,
                x + 6 + 13 * sin(i + t),
                q,
                alpha(colors(n)[4], 0.135 + 0.085 * cos(i + t)),
                1.1,
            )
        tide.shimmer(c, n, t, y, dx, z, world.moon(n), TAKE, END, HITS, X)
    arts.finish(c, n, t, buf)
    # Only the names and the epilogue differ between language editions.

    adj = [(i, min(478, max(62, x * z + dx)), max(55, y * z + dy)) for i, x, y in tags]
    if len(adj) == 2:
        (_, x, y), (_, b, d) = adj
        if abs(x - b) < 121 and abs(y - d) < 37:
            x = max(61, min(357, (x + b) / 2 - 61))
            adj = [(0, x, y), (1, x + 124, d)]
    return buf, adj
