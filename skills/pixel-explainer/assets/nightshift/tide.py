"""Reflected skylight, moving contact shadows and rings caused by a launch."""

from math import cos, exp, pi, sin
from ink import alpha, colors, glow, line, oval, smooth, at, s

# The key light follows each world's sky, including the dark solar eclipse.
LIGHTS = (
    (0xFFCDE1FF, 0.68, 0.8),
    (0xFF4FFFB3, 0.45, 1.0),
    (0xFFFFB44F, 0.76, 1.1),
    (0xFFFFFAEA, 0.88, 1.4),
    (0xFF5E3426, 0.43, 0.9),
    (0xFFFFB43B, 0.73, 1.1),
    (0xFF48FCFE, 0.62, 1.5),
    (0xFFFFD97F, 0.76, 1.25),
    (0xFFEBC1FF, 0.68, 1.0),
)


def footing(c, n, x, distance, scale, dt, progress):
    # Contact is dense and small. A departing vehicle casts a larger, softer shadow.
    penumbra = smooth(0, 143, distance)
    if penumbra >= 1 or progress < 0.01:
        return
    rim, _, _, dark, _ = colors(n)
    cover = (1 - penumbra) * progress
    width = scale * (32 + 15 * penumbra) * progress
    for j in range(3):
        oval(c, x, 640, width * (1.3 - 0.23 * j), 6 - j + 2 * penumbra, alpha(dark, 0.32 * cover))
    heat = smooth(-0.42, -0.04, dt) * (1 - smooth(0.03, 0.38, dt))
    if heat:
        at(c, x, 639)
        c.scale(1, 0.21)
        glow(c, 0, 0, 92, rim, heat * 0.9)
        c.restore()


def shimmer(c, n, t, y, dx, zoom, body, launches, impacts, hits, pad):
    """All centers are in the same camera space as their reflected objects."""
    hue, brightness, spread = LIGHTS[n - 31]
    x = body[0] * zoom + dx
    events = [(k, pad, 0.94 if k < 30 else 1.36) for k in launches if 0 <= t - k < 1.85]
    for i, when in enumerate(impacts[:-1]):
        if 0 <= t - when < 1.85:
            events.append((when, hits[i][0], 0.83 if i < 3 else 0.5))
    # The light path widens toward the viewer. Every fleck has a fixed lifetime.
    c.save()
    c.clipRect(s.Rect.MakeXYWH(0, y, 540, 960 - y))
    flare = smooth(34.5, 34.76, t) * (1 - smooth(34.9, 35.95, t))
    at(c, x, y + 114)
    c.scale(0.42 * spread, 1.8)
    glow(c, 0, 0, 124, hue, 0.17 * brightness + flare * 0.18)
    c.restore()
    for i in range(84):
        q = (i * 0.618034 + t * (0.08 + 0.005 * (i % 5))) % 1
        phase = t * (1.5 + i % 7 * 0.2) + i * 31.73
        u = x + (sin(i * 145.81) * (20 + q * 61) + 7 * sin(phase)) * spread
        b = y + 4 + q * (960 - y) + 1.4 * cos(phase)
        width = (2.0 + 10 * q) * (0.85 + 0.56 * cos(phase))
        opacity = brightness * sin(q * pi) ** 0.55 * (0.48 + 0.42 * sin(phase))
        if n == 32:
            b = y + round((b - y) / 4) * 4
        line(c, u - width, b, u + width, b, alpha(hue, opacity * (0.72 + 0.28 * flare)), 0.8 + q * 1.6)
    for start, center, weight in events:
        age = t - start
        px = center * zoom + dx
        tone = colors(n)[0] if n != 35 else hue
        at(c, px, y + 21)
        c.scale(1, 0.54)
        glow(c, 0, 0, 96, tone, weight * 0.65 * exp(-3.8 * age))
        c.restore()
        for wave in range(3):
            q = (age - 0.125 * wave) / 1.56
            if 0 <= q < 1:
                r = (15 + 210 * (1 - (1 - q) ** 2)) * weight
                amp = 0.62 * weight * smooth(0, 0.053, q) * (1 - q) ** 2
                oval(c, px, y + 32 + 59 * q, r, 4 + 0.16 * r, alpha(tone, amp), 1.8 - 0.85 * q)
                oval(c, px, y + 35 + 59 * q, r, 4 + 0.16 * r, alpha(colors(n)[3], amp * 0.7), 1.5)
    c.restore()
