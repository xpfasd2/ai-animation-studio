"""A miniature optical bench. Coordinates are in the style 26 isometric system."""

from math import sin, cos, pi
from functools import lru_cache
import numpy as np
from PIL import Image
import art_j as art
from art_j import block, wire, iso, pg, ln, oval, disc, box, text, lang, pipe, ease
from art_j import D, GRAY, P, ICE, B, O, Y, N, F


@lru_cache(1)
def static():
    pixels = np.zeros((1920, 1080, 4), np.uint8)
    _surface = art.setCanvas(pixels)
    box(0, 0, 540, 960, "c2e7dc")
    for j in range(-30, 31):
        wire((j * 32, -1000, -30), (j * 32, 1000, -30), "9cd4cf", 0.8)
        wire((-1000, j * 32, -30), (1000, j * 32, -30), "9cd4cf", 0.8)
    art.tr(0, 37)
    for k in range(3):
        block(-184, -113, -53 + k * 6, 380, 236, 6, "89cec6", "89cec6", "89cec6")
    for z, h, c1, c2 in [
        (-32, 19, "3b7a8d", "27546e"),
        (-13, 5, "eeb12d", "eb6d42"),
        (-8, 8, "609498", "496e70"),
    ]:
        block(-191, -116, z, 382, 232, h, "f7f1d2", c1, c2)
    for x in range(-180, 181, 20):
        wire((x, -115, 0), (x, 115, 0), "dedcbe", 1)
    for y in range(-100, 101, 20):
        wire((-190, y, 0), (190, y, 0), "dedcbe", 1)
    for x in range(-170, 171, 10):
        wire((x, 49, 0), (x, 62 if x % 50 == 0 else 55, 0), B, 1.5)
    for x in (-172, 172):
        for y in (-97, 97):
            oval(*iso(x, y, 1), 5, 3, GRAY)
            wire((x - 3, y, 1), (x + 3, y, 1), D)
    # Brass rail markings, inset socket and countersunk scale fasteners.
    for x in range(-180, 181, 10):
        a, b = iso(x, -102, 1)
        ln(a, b, a + 3, b + 1, "c9a758", 0.8)
    for pos in [-123, 0, 123]:
        oval(*iso(pos, 0, 0.5), 20, 10, "c59b6d", 1.4)
        oval(*iso(pos, 0, 0.5), 15, 7.5, "ebe3ad", 1.2)
    for y in (-93, 94):
        for x in (-170, 170):
            a, b = iso(x, y, 2)
            oval(a, b, 4.8, 2.2, "687b85")
            ln(a - 2, b, a + 2, b, "fff6c6", 1)
    # Rear power cabinet, indicator lights and lamp rail.
    art.tr(-38, 7)
    block(-166, -99, 0, 63, 36, 46, ICE, B, D)
    block(-162, -96, 46, 55, 28, 6, P, GRAY, B)
    for x in range(-155, -115, 8):
        block(x, -93, 52, 4, 20, 1, D, D, D)
    for x in (-152, -135, -118):
        disc(*iso(x, -62, 27), 4, Y if x == -152 else F)
    art.end()
    for y in (-68, 70):
        for x in (-160, 160):
            block(x - 3, y - 3, 0, 6, 6, 13, ICE, B, D)
    block(-150, -6, 329, 300, 12, 11, P, GRAY, D)
    for x in range(-147, 148, 18):
        block(x, -7, 329, 8, 14, 11, "ffdd69", Y, O)
    for x in (-148, 148):
        block(x - 5, -10, 323, 10, 20, 22, "35516a", D, N)
    art.end()
    box(0, 756, 540, 204, D)
    box(0, 756, 540, 6, Y)
    for i in range(28):
        pg([(i * 21, 749), (i * 21 + 10, 749), (i * 21, 762), (i * 21 - 10, 762)], D)
    text(393, 904, lang("光学实验室", "OPTICS  LAB"), 19, ICE)
    box(27, 40, 486, 115, "efeecf", 10)
    box(27, 40, 486, 35, D, 8)
    box(27, 55, 486, 20, D)
    for k in range(5):
        pg([(45 + k * 14, 65), (52 + k * 14, 49), (60 + k * 14, 49), (53 + k * 14, 65)], Y)
    text(263, 58, lang("等 距 工 厂", "M I N I    W O R K S"), 16, P)
    for x in (46, 494):
        disc(x, 114, 6, GRAY)
        ln(x - 2, 116, x + 2, 112, D, 1)
    return pixels


def arrow(x, y, angle, col):
    art.tr(x, y, 1, angle)
    pg([(-27, -4), (9, -4), (9, -12), (29, 0), (9, 12), (9, 4), (-27, 4)], D, 8)
    pg([(-27, -4), (9, -4), (9, -12), (29, 0), (9, 12), (9, 4), (-27, 4)], col)
    art.end()


def tracking_table(lamp_x):
    """The belt drives both the brass pinion and the shadow-tip carriage."""
    offset = -lamp_x
    # A strip of white ceramic tiles makes the silhouette readable. Graduations
    # on both edges continue beneath the mechanism at the central zero.
    for w, h, shade in ((149, 33, "85a189"), (148, 31, "375d63"),
                        (146, 28, "d5eaca"), (144, 25, "fffad6")):
        pg([iso(a*w, b*h, 0) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))], shade)
    for j in range(-14, 15):
        near = abs(10*j-offset) < 5
        for k in (-1, 1):
            length = 8 if j % 3 == 0 else 4
            wire((10*j, k*25, .1), (10*j, k*(25-length), .1),
                 "00a884" if near else "75978a", 3 if near else 1.6)
    # A rotating pinion set into a fixed enamel annulus. Its teeth track
    # displacement along the rack instead of turning when the lamp rests.
    for radius, color in ((44, "7536443d"), (42, "142f49"), (39, "f5b74b"),
                          (36, "ffe9a1"), (32, "245b65")):
        oval(*iso(0, 0, .4), radius, radius*.57735, color)
    for i in range(24):
        a = i*pi/12
        def radial(r, angle):
            return iso(r*cos(angle), r*sin(angle), .65)
        ln(*radial(28, a), *radial(32 if i%3 else 34, a), "c2f4cf", 1.7)
        b = a + lamp_x/21
        pg([radial(r, b+c) for r,c in [(18,-.112),(22,-.063),(22,.063),(18,.112)]],"ffbc39")
    oval(*iso(0,0,.8), 23.7, 13.7, "ec8c2b")
    oval(*iso(0,0,.9), 21, 12.1, "ffe468")
    for k in range(6):
        b = pi*k/3 + lamp_x/21
        oval(*radial(14, b), 3.7, 2.1, D)
    # The sliding fork always indicates the far edge of the geometric ray.
    # Open away from the base as the shadow grows, then park flush at zero.
    amount = ease((abs(offset)-15)/34)
    for side in (-1,1):
        start = 24*side
        throat = (24-9*amount)*side
        wire((offset,start,1),(offset,throat,1), D, 6)
        wire((offset,start,1.8),(offset,throat,1.8), "30e8c5", 3)
        oval(*iso(offset, start, 2), 6, 3.46, D)
        oval(*iso(offset, start, 2.4), 3, 1.73, "83ffde")


def reader(offset):
    """A belt-driven cursor runs on the bench rail, aligned with the shadow tip."""
    # Both pulleys see exactly the same belt displacement.
    for y in (66, 81):
        wire((-130, y, 1), (130, y, 1), D, 3.6)
        wire((-130, y, 1.4), (130, y, 1.4), "6695a6", 1.1)
    for sign in (-1, 1):
        for i in range(-10, 10):
            xx = (i * 13 + sign * offset + 130) % 260 - 130
            y = 73.5 + sign * 7.5
            wire((xx, y-1.1, 1), (xx, y+1.1, 1), "ffd561", 1.6)
        x = sign * 130
        pipe(x, 73.5, 0, 8.2, 4, Y, O, D)
        for i in range(3):
            a = 2 * pi * i / 3 - offset / 7.5
            wire((x, 73.5, 4.1), (x+7*cos(a), 73.5+7*sin(a), 4.1), D, 2)
        disc(*iso(x, 73.5, 4), 2, P)
    block(offset - 10, 67, 2, 20, 14, 7, ICE, B, D)
    pg([iso(offset+dx, y, 10) for dx, y in [(-9, 73), (9, 73), (0, 53)]], D)
    pg([iso(offset+dx, y, 10) for dx, y in [(-5, 71), (5, 71), (0, 58)]], "60ffdf")
    disc(*iso(offset, 75, 11), 2.4, "fffce0")


def paired_scales(x):
    # Identical scales on the overhead rail and the workbench. Each carriage
    # has its own colour. The pointers meet at zero when the lamp is overhead.
    for pos, level, y, col in ((x, 345, -10, "ffd859"), (-x, 1, 60, "4cf4df")):
        start, stop = iso(-127, y, level), iso(127, y, level)
        ln(*start, *stop, "273f53", 6)
        ln(*iso(0, y, level), *iso(pos, y, level), col, 3.5)
        for j in range(-12, 13, 2):
            xx, yy = iso(j * 10, y, level)
            delta = 4 if j % 6 == 0 else 2
            ln(xx - 0.5 * delta, yy + 0.866 * delta, xx + 0.5 * delta, yy - 0.866 * delta, D, 1.3)
        xx, yy = iso(pos, y, level)
        disc(xx, yy, 8, D)
        disc(xx, yy, 6, col)
        disc(xx, yy, 2.7, D)
        disc(xx - 2, yy - 3, 1.4, P)


def side_view(x, shot, progress):
    """Keep the pole at half the source height in both projections."""
    left, right, mid = 352, 510, 431
    top, base = 183, 267
    height = (base - top) / 2
    # This instrument sits above the right end of the physical rail.
    box(left - 2, top - 10, 161, 111, "3394927a", 9)
    box(left - 3, top - 13, 162, 111, D, 9)
    box(left, top - 10, 156, 105, "20415a", 7)
    for k in range(-3, 4):
        ln(mid + 20 * k, top + 3, mid + 20 * k, base, "31536a", 1)
    for j in range(5):
        h = top + height * j / 2
        ln(left + 9, h, right - 11, h, "396077", 1)
    dx = x * 0.303
    lamp, tip = mid + dx, mid - dx
    # Front and back ray segments reveal in the same order as the main diagram.
    q = 0 if shot == 0 else ease(progress / 0.27) if shot == 1 else 1
    r = 0 if shot == 0 else ease((progress - 0.27) / 0.28) if shot == 1 else 1
    pg([(lamp, top), (mid - 56, base), (mid + 56, base)], "21fff6b1")
    if q:
        ln(lamp, top, lamp - dx * q, top + height * q, "ffea7c", 2.2)
    for k in range(7):
        a, b = k / 7, min(r, (k + 0.58) / 7)
        if b > a:
            ln(mid - dx * a, top + height * (1 + a), mid - dx * b, top + height * (1 + b), ICE, 1.8)
    ln(left + 8, base, right - 10, base, "8cb7b8", 2)
    ln(mid, base, tip, base, "50f5df", 5)
    disc(tip, base, 4.4, "adfff6")
    box(mid - 3, base - height, 6, height, O, 1.8)
    box(mid - 3, base - height, 6, 6, Y, 1.5)
    disc(lamp, top, 10, "40ffc85f")
    disc(lamp, top, 6, Y)
    disc(lamp, top, 3.5, "fffde2")
    for px in (left + 5, right - 7):
        disc(px, top - 4, 1.8, GRAY)


def observer(side, x, t, target, lamp_x):
    """Two spotters track opposite ends of the demonstration with hinged arms."""
    px, py = (-160, 21) if side == 1 else (122, -78)
    a, b = iso(px, py, 0)
    # The lamp is twice the post height. Project the hard-hat silhouette onto
    # the bench, clipped to its edges, and keep the boot contacts anchored.
    v = 65 / (296 - 65)
    sx = min(177, max(-177, px + (px - lamp_x)*v))
    sy = min(104, max(-104, py*(1+v)))
    tip = iso(sx, sy, .5)
    ln(a, b, *tip, "48355367", 14)
    oval(*tip, 13, 6, "37355367")
    art.tr(a, b, 1.08 if side == 1 else 1.0)
    oval(0, 0, 19, 6, "6615304a")
    for j in (-1, 1):
        box(7*j-4, -16, 8, 13, D, 3)
        box(7*j-6+side, -5, 12, 6, N, 2)
        ln(7*j-4, -2, 7*j+3, -2, B, 1.3)
    angle = np.arctan2(target[1] - b + 37, abs(target[0] - a))
    lean = side * (4 + 3 * sin(.017*x))
    art.tr(0, -11, 1, lean)
    box(-13, -27, 26, 27, "235688", 7)
    box(-11, -24, 22, 18, O, 3)
    box(-11, -12, 22, 3, Y)
    box(-7, -21, 5, 6, P, 1)
    for j in (-1, 1):
        if j == side:
            pitch = angle + .09*sin(t*4)
            elbow = (side*(10 + 12*cos(pitch+.37)), -18 + 12*sin(pitch+.37))
            hand = (elbow[0] + side*13*cos(pitch-.37), elbow[1]+13*sin(pitch-.37))
        else:
            elbow, hand = (j*18, -10), (j*11, -5)
        ln(j*10, -19, *elbow, D, 8)
        ln(*elbow, *hand, "31578b", 7)
        disc(*elbow, 3.8, B)
        disc(*hand, 4.9, D)
        disc(*hand, 3.9, P)
        if j == side:
            ln(*hand, hand[0]+side*7*cos(angle), hand[1]+7*sin(angle), P, 3.5)
    art.tr(0, -33, 1, side*angle*22 - lean)
    disc(0, 0, 14, "f2b57b")
    box(-14, -5, 28, 11, D, 5)
    for j in (-1, 1):
        xx = j*6 + side*2
        disc(xx, 1 + 2*sin(angle), 1.9, "81e9ee")
    ln(-10, -4, -7, 0, ICE, 1.6)
    oval(0, -10, 16, 11, Y)
    oval(side*2, -6, 19, 4, "df7117")
    oval(side*2, -8, 19, 4, Y)
    box(-4, -21, 7, 11, "ffb338", 2)
    box(-2, -19, 4, 6, "fff9d7", 1)
    art.end()
    art.end()
    art.end()


def draw(shot, u, t):
    pixels = static().copy()
    _surface = art.setCanvas(pixels)
    i = ("lamp", "block", "reverse").index(shot["id"])
    text(465, 58, f"{i + 1:02} / 03", 16, "9dfbf6", "consolab.ttf")
    text(270, 114, shot["title"], 34 if i == 1 else 38, D)
    for j in range(20):
        box(38 + j * 11, 894, 7, 20, F if j <= t * 2 else "315365")
    art.tr(0, 37)
    x = [-111 * ease((u - 0.12) / 0.64), -111, -111 + 222 * ease((u - 0.08) / 0.65)][i]
    # Single point source at twice the post height. The ray through the tip
    # intersects z=0 at (-x,0,0). The post and shadow are drawn at true scale.
    lamp = iso(x, 0, 296)
    tip = iso(0, 0, 148)
    shadow = iso(-x, 0, 0)
    floor = [iso(184 * cos(j * pi / 36), 105 * sin(j * pi / 36), 0) for j in range(72)]
    # A drawn light cone with its silhouette touching the floor ellipse.
    slope = lambda p: (p[0] - lamp[0]) / (p[1] - lamp[1])
    pg([lamp, min(floor, key=slope), max(floor, key=slope)], "4affee7d")
    pg(floor, "58ffed8a")
    # Broader cone in the penumbra, with a bright centre on the moving axis.
    for j in range(6):
        r = 57 - 8 * j
        pg([lamp, iso(x * 0.55 - r, 0, 0), iso(x * 0.55 + r, 0, 0)], "0afffbd3")
    # Smooth falloff around the foot, with stationary scale lines showing through.
    for k in range(7):
        oval(*iso(x * 0.37, 0, 0), 118 - 13 * k, 58 - 6 * k, "0affeb91")
    for k in range(19):
        f = (k * 0.164 + t * 0.29) % 1
        xx, yy = floor[(k * 41) % 72]
        px, py = lamp[0] + (xx - lamp[0]) * f, lamp[1] + (yy - lamp[1]) * f
        disc(px, py, 0.45 + 1.25 * sin(f * pi) ** 2, "b6fffad6")
    tracking_table(x)
    # An illuminated scale on the bench shows equal and opposite travel.
    for j in range(-12, 13):
        tick = j * 10
        near = abs(tick + x)
        bright = near <= 5
        col = "0f7686" if bright else ("527e7a" if j % 3 == 0 else "8fb4a2")
        wire((tick, 44, 0.4), (tick, 44 + (11 if j % 3 == 0 else 6), 0.4), col, 2.5 if bright else 1.2)
    for shift in (-1, 1):
        wire((shift * 120, 42, 0.5), (shift * 120, 56, 0.5), "155360", 2.2)
    # Project the moving end of the shadow onto the scale.
    if abs(x) > 2:
        for y in range(15, 49, 6):
            wire((-x, y, 0), (-x, y + 2, 0), "488a88", 1)
        oval(*iso(-x, 52, 1), 6, 3, "0e7e89")
        oval(*iso(-x, 52, 1), 3, 1.5, "93fff6")
    reader(-x)
    paired_scales(x)
    for j in range(3, 0, -1):
        oval(*shadow, 16 + j * 1.4, 8.3 + j * 0.8, "16142a3a")
    pg([iso(0, -8, 0), iso(-x, -16, 0), iso(-x, 16, 0), iso(0, 8, 0)], "14344e")
    oval(*shadow, 16, 8.3, "14344e")
    if i:
        q = ease((u - 0.27) / 0.28) if i == 1 else 1
        for j in range(int(14 * q)):
            p = j / 14
            a, b = tip
            dx, dy = shadow[0] - a, shadow[1] - b
            ln(a + dx * p, b + dy * p, a + dx * (p + 0.032), b + dy * (p + 0.032), "177f94", 3)
        if q > 0.98:
            oval(*shadow, 21, 11, "178a9d", 2.5)
            phase = ((u - 0.55) * 2.5 if i == 1 else u * 3) % 1
            disc(a + dx * phase, b + dy * phase, 4.1, "125568")
            disc(a + dx * phase, b + dy * phase, 2.4, "74ffe7")
    # Fixed red post.
    pipe(0, 0, 0, 13, 7, GRAY, B, D)
    # Two polished brass bands catch the moving lamp at the post's foot.
    pipe(0, 0, 6, 11, 3, "ffe88a", "ffb64a", "bd6326")
    pipe(0, 0, 7, 8, 139, Y, O, "ba392c")
    for z in (15, 25, 117, 127):
        pipe(0, 0, z, 8.2, 5, Y, Y, "ef8f29")
    pipe(0, 0, 143, 8, 5, "ffde7a", O, "ba392c")
    if i:
        s = ease(u / 0.27) if i == 1 else 1
        a, b = lamp
        dx, dy = tip[0] - a, tip[1] - b
        ln(a, b, a + dx * s, b + dy * s, "ccdf8530", 5)
        ln(a, b, a + dx * s, b + dy * s, "fffec1", 2)
        disc(a + dx * s, b + dy * s, 5, "fffef1")
    if i != 1:
        d = -1 if i == 0 else 1
        arrow(lamp[0] + 56 * d, lamp[1] + 29 * d, 30 + (180 if d < 0 else 0), Y)
        arrow(*iso(-x, 101, 0), 30 + (180 if d > 0 else 0), "73f2e5")
    # Motor, reflector and emitter.
    # Flexible supply cable hangs from the left stop and follows the trolley.
    ax, ay = iso(-148, 0, 333)
    bx, by = iso(x, 0, 333)
    prev = (ax, ay)
    for j in range(1, 25):
        f = j / 24
        sag = (14 + 0.095 * (111 - x)) * 4 * f * (1 - f)
        pos = (ax + f * (bx - ax), ay + f * (by - ay) + sag)
        ln(*prev, *pos, "23344d", 3.7)
        ln(prev[0], prev[1] - 0.7, pos[0], pos[1] - 0.7, "84a8b7", 1)
        prev = pos
    # Guided carriage moves over the rail. The engaged rollers turn with distance.
    for j in [-1, 1]:
        hub = iso(x + j * 13, 5, 343)
        disc(*hub, 7.5, D)
        disc(*hub, 5, "6da7b0")
        a = x * 0.1 + j * pi
        ln(hub[0] - 3 * cos(a), hub[1] - 3 * sin(a), hub[0] + 3 * cos(a), hub[1] + 3 * sin(a), P, 1.8)
    block(x - 13, -12, 323, 26, 24, 22, P, B, D)
    hub = iso(x, 0, 345)
    disc(*hub, 6, D)
    disc(*hub, 4, Y)
    disc(*hub, 1.6, "fffaca")
    for j in range(3):
        h = iso(x + 6 * j - 5, 12, 335)
        disc(*h, 1.8, "ffe076" if (int(8 * t) + j) % 3 else "84fef5")
    pipe(x, 0, 313, 7, 11, GRAY, D, N)
    xx, yy = lamp
    for k in range(5):
        disc(xx, yy, 55 - 7 * k, "28ffff72")
    disc(xx, yy, 16, "ffcb34")
    disc(xx, yy, 12, "ffffbc")
    disc(xx, yy, 7, "ffffff")
    pg([(xx - 14, yy - 26), (xx + 14, yy - 26), (xx + 28, yy - 6), (xx - 28, yy - 6)], O)
    for j in range(-3, 4):
        ln(xx + 4*j, yy-24, xx + 7.7*j, yy-9, "c74b25" if j > 0 else "ffcb58", 2)
    # The articulated sensor follows the fixed top of the post.
    art.tr(xx, yy, 1, -180 / pi * np.arctan2(tip[0] - xx, tip[1] - yy))
    for side in (-1, 1):
        box(17*side-2, -5, 4, 16, D, 2)
        disc(17*side, 8, 3.4, B)
        disc(17*side, 8, 1.6, P)
    box(-17, 8, 34, 4, D, 2)
    box(-12, 9, 24, 2, "ffe88c", 1)
    oval(0, 13, 7, 2.2, "ffffed")
    art.end()
    oval(xx, yy - 26, 14, 6, "ffbd46")
    box(xx - 29, yy - 9, 58, 7, D, 3)
    ln(xx - 18, yy - 12, xx - 9, yy - 24, "fff0a8", 2)
    ln(xx - 25, yy - 6, xx + 17, yy - 6, "68bbe2", 1.5)
    for a in (35, 62, 118, 145):
        dx, dy = cos(a * pi / 180), sin(a * pi / 180)
        ln(xx + 21 * dx, yy + 21 * dy, xx + 29 * dx, yy + 29 * dy, "ffb01c", 3)
    # A moving specular line remains on the lamp side of the cylinder.
    side = 5.6 * x / (x * x + 340) ** 0.5
    for z0, z1 in ((10, 14), (20, 24), (31, 115), (133, 141)):
        a, b = iso(0, 0, z0)
        ln(a + side, b, a + side, b - (z1 - z0), "fff0b9", 1.6)
    observer(1, x, t, lamp, x)
    observer(-1, -x, t, shadow, x)
    art.end()
    side_view(x, i, u)
    return Image.frombytes("RGB", (1080, 1920), pixels, "raw", "BGRX"), []
