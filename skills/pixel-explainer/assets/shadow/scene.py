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
    surface = art.setCanvas(pixels)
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


def draw(shot, u, t):
    pixels = static().copy()
    surface = art.setCanvas(pixels)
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
    foot = iso(0, 0, 0)
    shadow = iso(-x, 0, 0)
    floor = [iso(184 * cos(j * pi / 36), 105 * sin(j * pi / 36), 0) for j in range(72)]
    # A drawn light cone with its silhouette touching the floor ellipse.
    slope = lambda p: (p[0] - lamp[0]) / (p[1] - lamp[1])
    pg([lamp, min(floor, key=slope), max(floor, key=slope)], "4affee7d")
    pg(floor, "58ffed8a")
    pg([iso(0, -8, 0), iso(-x, -16, 0), iso(-x, 16, 0), iso(0, 8, 0)], "14344e")
    oval(*shadow, 16, 8.3, "14344e")
    if i:
        q = ease(u / 0.37) if i == 1 else 1
        for j in range(int(14 * q)):
            p = j / 14
            a, b = tip
            dx, dy = shadow[0] - a, shadow[1] - b
            ln(a + dx * p, b + dy * p, a + dx * (p + 0.032), b + dy * (p + 0.032), "177f94", 3)
        if q > 0.98:
            oval(*shadow, 21, 11, "178a9d", 2.5)
    # Fixed red post.
    pipe(0, 0, 0, 13, 7, GRAY, B, D)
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
        arrow(*iso(-x, 76, 0), 30 + (180 if d > 0 else 0), "73f2e5")
    # Motor, reflector and emitter.
    block(x - 13, -12, 323, 26, 24, 22, P, B, D)
    pipe(x, 0, 313, 7, 11, GRAY, D, N)
    xx, yy = lamp
    for k in range(5):
        disc(xx, yy, 55 - 7 * k, "28ffff72")
    disc(xx, yy, 16, "ffcb34")
    disc(xx, yy, 12, "ffffbc")
    disc(xx, yy, 7, "ffffff")
    pg([(xx - 14, yy - 26), (xx + 14, yy - 26), (xx + 28, yy - 6), (xx - 28, yy - 6)], O)
    oval(xx, yy - 26, 14, 6, "ffbd46")
    box(xx - 29, yy - 9, 58, 7, D, 3)
    for a in (35, 62, 118, 145):
        dx, dy = cos(a * pi / 180), sin(a * pi / 180)
        ln(xx + 21 * dx, yy + 21 * dy, xx + 29 * dx, yy + 29 * dy, "ffb01c", 3)
    art.worker(-160, 21, 0, t, 1.03)
    art.worker(122, -78, 0, t + 0.6, 0.95)
    art.end()
    return Image.frombytes("RGB", (1080, 1920), pixels, "raw", "BGRX"), []
