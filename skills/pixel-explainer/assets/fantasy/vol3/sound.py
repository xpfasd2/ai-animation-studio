"""The score for volume 3. Style numbers are local to this volume."""

import numpy as np
from foley import SR, TAU, N, band, db, effect, fade, frames, level, time


def tone_mix(style):
    rng = np.random.default_rng(71907 + style)
    out = np.zeros((N, 2))
    v = style - 1

    def lay(when, y, rms, pan=0, a=0.005, r=0.05, peak=11):
        n = len(y)
        if y.ndim == 1:
            y = np.repeat(y[:, None], 2, axis=1)
        y = y / (level(y) + 1e-9)
        y = peak * np.tanh(y / peak)
        vol = fade(n, a, r) * db(rms)
        p = np.linspace(pan[0], pan[1], n) if isinstance(pan, tuple) else np.full(n, pan)
        y *= vol[:, None] * np.sqrt(np.stack([1 - p, 1 + p], axis=1))
        j = frames(when)
        end = min(N, j + n)
        start = max(0, j)
        if end > start:
            out[start:end] += y[start - j : end - j]

    def clip(when, i, pos, duration, rms, pan=0, speed=1.0, a=0.005, r=0.05, lo=32, hi=16500, peak=9):
        y = effect(i, pos, duration, speed, 49 + style)
        lay(when, band(y, lo, hi), rms, pan, a, r, peak)

    def noise(when, dur, lo, hi, rms, a, r, p=0, stereo=True):
        shape = (frames(dur), 2) if stereo else frames(dur)
        lay(when, band(rng.standard_normal(shape), lo, hi), rms, p, a, r)

    # A directional chime whistle. Slightly mismatched pipes, unstable breath,
    # non-harmonic air, and a restrained falling pitch near the end of the pass.
    def whistle(when, dur, rms, f0, pan):
        t = time(dur)
        pressure = (
            1
            - 0.064 * np.exp(-t * 27)
            - 0.043 * (1 + np.tanh((t - 0.76 * dur) * 10))
            + 0.004 * np.sin(36 * t)
        )
        w = band(rng.standard_normal(len(t)), 1, 17)
        phase = TAU * f0 * np.cumsum(pressure + 0.0022 * w / level(w)) / SR
        signal = np.zeros(len(t))
        for ratio, amp in [(1, 0.96), (1.213, 0.56), (1.485, 0.38)]:
            p = phase * ratio + rng.uniform(0, TAU)
            signal += amp * (np.sin(p) + 0.26 * np.sin(2 * p) + 0.085 * np.sin(3 * p))
        hiss = band(rng.standard_normal(len(t)), 640, 3300)
        signal = signal * (0.86 + 0.14 * np.sin(22 * t)) + hiss / level(hiss) * 0.175
        lay(when, signal, rms, pan, 0.085, 0.203)
        lay(when + 0.133, signal, rms - 12, -0.42, 0.141, 0.294)
        lay(when + 0.214, signal, rms - 17, 0.54, 0.141, 0.31)

    # Two impacts per pair of wheels. Separate transients from the low body ring.
    def joint(t, gain, pan):
        q = time(0.182)
        metal = sum(
            np.sin(TAU * q * f) * np.exp(-q * d) * a
            for f, d, a in [
                (98, 27, 0.68),
                (194, 42, 0.33),
                (703, 76, 0.18),
                (1356, 116, 0.115),
                (2588, 163, 0.18),
            ]
        )
        body = metal + 0.72 * band(rng.standard_normal(len(q)), 135, 2880) * np.exp(-q * 52)
        lay(t, body, gain, pan, 0.001, 0.028)

    # Train, wind, hand movement and burner stay locked to the common shot times.
    f0 = [330, 392, 311, 294, 415, 349, 370, 330, 293, 392][v]
    clip(
        0,
        "train",
        2.83 + 0.211 * v,
        1.812,
        -28.5,
        (-0.38, 0.32),
        1.23 + 0.051 * (v % 4),
        0.074,
        0.231,
        64,
        5120,
    )
    noise(0.025, 1.748, 41, 126, -30, 0.382, 0.207, (0, 0.19), False)
    for i in range(6):
        joint(0.04 + i * 0.295, -37, -0.29 + 0.091 * i)
        joint(0.131 + i * 0.295, -38.6, -0.151 + 0.076 * i)
    whistle(0.158, 0.979, -35.5, f0, (-0.36, 0.3))
    clip(1.299, "swing", 0.154, 0.756, -30.2, (-0.43, 0.41), 1.572, 0.147, 0.182, 143, 4890)
    noise(1.339, 2.143, 115, 855, -31.4, 0.35, 0.58, (0.29, -0.12))
    clip(2.021, "fabric", 0.033, 0.705, -29.8, (0.252, -0.243), 1.104, 0.063, 0.128, 187, 5988)
    clip(2.617, "latch", 0.017, 0.435, -31.6, -0.132, 0.834, 0.009, 0.189, 186, 6450, 6)
    t = time(0.389)
    lay(
        2.69,
        sum(
            np.sin(TAU * f * t) * np.exp(-t * d) * a
            for f, d, a in [(716, 29, 0.59), (1343, 21, 0.39), (2467, 34, 0.32)]
        ),
        -39.5,
        -0.178,
        0.002,
        0.091,
    )
    clip(2.794, "pullback", 0.144, 1.319, -29.8, (-0.27, 0.237), 1.17, 0.175, 0.348, 93, 3198)
    clip(3.215, "burner", 0.127, 1.521, -30.7, (0.15, -0.14), 0.8, 0.116, 0.31, 65, 3640)
    clip(3.42, "fire", 0.51 + v, 1.565, -37.5, 0.214, 0.76, 0.224, 0.24, 148, 4170, 5.8)
    clip(3.272, "train", 4.148, 1.728, -30.4, (-0.83, 0.822), 1.17, 0.251, 0.213, 92, 2465)
    for i in range(4):
        joint(3.548 + i * 0.306, -42.6, -0.76 + i * 0.425)

    # Instrument bank. Pitches are MIDI values; fractional notes allow slow beating.
    def voice(at, key, dur, dbfs, kind, pan=0):
        t = time(dur)
        f = 440 * 2 ** ((key - 69) / 12)
        p = TAU * f * t
        a = 0.004
        r = min(0.153, dur * 0.331)
        if kind in ("porcelain", "celesta", "mallet"):
            modes = {
                "porcelain": [(1, 1, 2.61), (0.65, 1.009, 4.172), (0.38, 2.746, 5.3), (0.13, 4.98, 9.32)],
                "celesta": [(1, 1, 2.4), (0.187, 1.991, 3.94), (0.38, 3.986, 7), (0.07, 7.166, 14)],
                "mallet": [(1, 1, 8), (0.28, 3.81, 30), (0.25, 7.74, 76)],
            }[kind]
            y = sum(g * np.sin(p * k) * np.exp(-t * d) for g, k, d in modes)
        elif kind in ("zither", "harp", "sitar", "oud"):
            pos, decay, tilt, damping = {
                "zither": (0.167, 3.19, 0.824, 0.196),
                "harp": (0.33, 2.651, 1.241, 0.337),
                "sitar": (0.134, 2.74, 0.41, 0.131),
                "oud": (0.224, 4.657, 0.861, 0.154),
            }[kind]
            if kind == "sitar":
                p += 0.037 * f * np.exp(-27 * t) + 0.382 * np.cos(t * 38)
            if kind == "zither":
                p += 0.0041 * f * np.exp(-21 * t)
            y = sum(
                np.sin(p * k * (1 + 0.000089 * k * k))
                * np.sin(k * np.pi * pos)
                * np.exp(-t * decay * (1 + damping * k))
                / (k**tilt)
                for k in range(1, 13)
            )
            y += 0.212 * np.exp(-91 * t) * band(rng.normal(size=len(t)), 1870, 7366)
            if kind == "sitar":
                y = np.tanh(2.29 * y) + 0.223 * np.sin(p * 2.007) * np.exp(-1.66 * t)
        elif kind in ("tabla", "taiko", "kick"):
            if kind == "tabla":
                p += 4.1 * (1 - np.exp(-51 * t))
                y = (
                    np.sin(p) + 0.542 * np.sin(2.02 * p) + 0.294 * np.sin(3 * p) + 0.17 * np.sin(6.74 * p)
                ) * np.exp(-12.1 * t)
            else:
                p += 7.4 * (1 - np.exp(-47 * t))
                y = np.sin(p) * np.exp(-8 * t)
                if kind == "taiko":
                    y += 0.393 * np.sin(p * 1.403) * np.exp(-7 * t) + 0.314 * np.sin(2.288 * p) * np.exp(
                        -9 * t
                    )
            y += 0.634 * band(rng.normal(size=len(t)), 145, 3817) * np.exp(-52 * t)
            a = 0.001
        elif kind == "circuit":
            y = sum(np.sin(k * p) * np.exp(-k * (0.18 + 1.39 * t)) for k in range(1, 14)) * np.exp(-5 * t)
        elif kind == "pulse":
            y = (np.sin(p) + 0.292 * np.sin(3.003 * p) + 0.14 * np.sin(4.996 * p)) * np.exp(-4.277 * t)
        elif kind == "reed":
            y = (np.sin(p) + 0.37 * np.sin(p * 3) + 0.128 * np.sin(p * 5)) * np.exp(-4.7 * t)
        elif kind == "water":
            y = np.sin(p + 15 * np.exp(-97 * t)) * np.exp(-24 * t)
        else:
            p += 0.041 * f * np.exp(-32 * t) + 0.00036 * f * np.sin(28 * t)
            a = min(0.11, dur * 0.171)
            if kind == "flute":
                y = (
                    np.sin(p)
                    + 0.214 * np.sin(2 * p)
                    + 0.087 * np.sin(3 * p)
                    + 0.33 * band(rng.normal(size=len(t)), 1537, 5660)
                )
            elif kind == "organ":
                y = sum(
                    g * np.sin(p * k)
                    for g, k in [(1, 1), (0.57, 2), (0.374, 2.991), (0.223, 4), (0.111, 6)]
                )
            elif kind == "horn":
                y = np.tanh(
                    sum(np.sin(k * p) * np.exp(-k * (0.16 + 0.55 * np.exp(-14 * t))) for k in range(1, 13))
                )
            elif kind == "theatre":
                p += 0.53 * np.sin(37 * t)
                y = sum(
                    np.sin(k * p)
                    * (
                        0.062
                        + np.exp(-(((k * f - 831) / 214) ** 2))
                        + 0.487 * np.exp(-(((k * f - 1181) / 155) ** 2))
                    )
                    / k**0.659
                    for k in range(1, 10)
                )
            elif kind == "mist":
                y = np.stack(
                    [
                        np.sin(p * (1 + 0.0029 * s))
                        + 0.312 * np.sin(2.001 * p + 0.592 * np.sin(5 * t + s))
                        + 0.167 * np.sin(3.004 * p)
                        for s in (-1, 1)
                    ],
                    1,
                )
                a = min(0.275, dur * 0.24)
                r = min(0.492, dur * 0.274)
        lay(at, y, dbfs, pan, a, r)

    def phrase(inst, start, q, notes, level, length=1, pan=0.184):
        for j, n in enumerate(notes):
            k, d = n if isinstance(n, tuple) else (n, 1)
            if k is not None:
                voice(start, k, q * d * length, level + 0.825 * np.cos(2.719 * j), inst, pan)
            start += q * d

    def chord(inst, start, notes, dur, level, spread=0.009):
        for j, k in enumerate(notes):
            voice(start + j * spread, k, dur, level - 0.599 * j, inst, -0.302 + j * 0.174)

    def pad(start, notes, dur):
        chord("mist", start, notes, dur, -32.144)

    if style == 1:
        clip(0.093, "fire", 6.662, 4.843, -37, 0.369, 0.86, 0.088, 0.249, 367, 5729)
        for a in [0.792, 1.498, 2.623, 3.21]:
            clip(
                a,
                "page",
                0.06,
                0.614,
                -32.4,
                (-0.71, 0.361),
                rng.uniform(0.84, 1.46),
                0.056,
                0.173,
                422,
                4710,
            )
        pad(0, [40, 47, 55], 2.817)
        pad(2.276, [36, 47, 52], 2.783)
        phrase(
            "harp",
            0.021,
            0.306,
            [52, 59, 67, 66, 63, 59, 47, 54, 63, 59, 48, 55, 64, 67, 71, 76],
            -30.722,
            2.24,
            -0.291,
        )
        phrase(
            "celesta",
            0.107,
            0.302,
            [(76, 3), 75, (71, 2), (None, 2), 78, 79, (83, 2), 79, (76, 3)],
            -33.56,
            1.413,
        )
    elif style == 2:
        clip(0, "surf", 6.772, 5, -33, 0.282, 0.827, 0.08, 0.32, 56, 2930)
        for at in [0.533, 1.26, 2.611, 3.419]:
            clip(at, "splash", 0.045, 0.824, -36, (-0.63, 0.541), 1.147, 0.092, 0.181, 312, 4431)
        for i in range(31):
            voice(
                rng.uniform(0.12, 4.84),
                rng.uniform(73, 96),
                0.141,
                -41.9,
                "water",
                rng.uniform(-0.87, 0.87),
            )
        pad(0, [43, 62], 3.19)
        pad(2.72, [36, 52], 2.305)
        phrase(
            "porcelain",
            0.043,
            0.207,
            [72, 79, 81, (86, 3), 83, 79, 74, (76, 3), 81, 86, (88, 2), 86, 83, 79, 74, (72, 4)],
            -32.36,
            1.594,
            -0.272,
        )
        phrase("flute", 0.361, 0.39, [(67, 2), 69, (74, 2), 71, 69, (64, 2), 62, (60, 2)], -32.21)
    elif style == 3:
        for j in range(12):
            at = 0.047 + j * 0.412
            voice(at, 34, 0.359, -27, "kick")
            noise(at + 0.215, 0.091, 4748, 9802, -38, 0.002, 0.064, 0.311)
            if j % 2:
                noise(at, 0.187, 549, 5178, -33, 0.005, 0.142, -0.21)
        phrase(
            "circuit",
            0.064,
            0.206,
            [
                39,
                51,
                39,
                46,
                39,
                51,
                37,
                49,
                35,
                47,
                35,
                42,
                35,
                47,
                42,
                47,
                37,
                49,
                37,
                44,
                37,
                49,
                39,
                51,
            ],
            -29.35,
            1.291,
            -0.116,
        )
        phrase(
            "pulse",
            0.138,
            0.205,
            [70, 75, (78, 3), 77, 73, 70, 66, 71, (75, 2), 70, None, 78, 77, (73, 3), 70, 68, 70, 75],
            -31.091,
            1.348,
        )
        for at in [1.606, 2.665, 3.157]:
            t = time(0.196)
            lay(at, np.sin(TAU * 398 * t * (1 + 12 * t)), -38, (-0.781, 0.719), 0.049, 0.072)
    elif style == 4:
        clip(0, "mountain", 13.279, 5, -30.8, (-0.348, 0.398), 0.847, 0.031, 0.201, 62, 2674)
        for j in range(8):
            voice(0.037 + j * 0.61, 37, 0.516, -27.49, "taiko", -0.091)
            voice(0.468 + j * 0.61, 54, 0.213, -35.17, "tabla", 0.372)
        phrase(
            "oud",
            0.051,
            0.203,
            [
                50,
                57,
                58,
                62,
                63,
                62,
                58,
                57,
                54,
                51,
                50,
                45,
                50,
                51,
                54,
                55,
                57,
                58,
                62,
                66,
                67,
                63,
                62,
                57,
            ],
            -31.56,
            2.115,
            -0.287,
        )
        phrase("horn", 0.206, 0.4, [(50, 2), 51, 54, (57, 2), 58, 54, 51, (50, 3)], -30.81, 0.956)
    elif style == 5:
        for i in range(9):
            t0 = 0.117 + i * 0.521
            clip(
                t0,
                "paper",
                0.102,
                0.43,
                -34.2,
                (-0.864, 0.683) if i % 2 else (0.732, -0.618),
                1.032 + 0.052 * i,
                0.047,
                0.139,
                537,
                6660,
            )
        phrase(
            "zither",
            0.043,
            0.192,
            [
                56,
                63,
                68,
                69,
                75,
                76,
                75,
                68,
                64,
                63,
                59,
                56,
                51,
                56,
                57,
                63,
                68,
                69,
                75,
                80,
                76,
                75,
                69,
                68,
                63,
            ],
            -31.5,
            2.41,
            -0.203,
        )
        phrase("harp", 0.036, 0.619, [44, 40, 39, 44, 39, 40, 39, 44], -29.453, 1.241, -0.306)
        phrase(
            "flute",
            0.426,
            0.294,
            [80, 76, (75, 2), 69, 68, (63, 2), None, 68, 75, 76, (80, 3)],
            -32.51,
            1.115,
            0.341,
        )
    elif style == 6:
        clip(0.392, "wood", 0.091, 1.361, -33.31, -0.376, 0.71, 0.124, 0.273, 217, 2467)
        for j, k in enumerate([41, 36, 37, 36, 41, 48]):
            voice(j * 0.797, k, 0.722, -30.21, "organ", -0.24)
            for a in [0.26, 0.521]:
                chord("organ", j * 0.797 + a, [k + 12, k + 15, k + 19], 0.189, -35.25)
        phrase(
            "theatre",
            0.227,
            0.26,
            [(72, 2), 73, (72, 2), 68, 65, 64, (67, 3), 68, 72, 76, 79, (77, 3)],
            -29.94,
            1.072,
            0.216,
        )
        for j in range(4):
            voice(2.047 + j * 0.171, 74 - j * 2, 0.251, -34, "reed", -0.178)
    elif style == 7:
        for t0, f, d in [(0.029, 197, 1.365), (1.449, 246, 1.685), (3.244, 219, 1.614)]:
            t = time(d)
            p = TAU * np.cumsum(f + 19 * np.sin(6 * t) + 4 * np.sin(67 * t)) / SR
            y = sum(np.sin(i * p) * np.exp(-0.53 * i) for i in range(1, 6))
            lay(t0, y, -34.63, (-0.737, 0.692), 0.31, 0.34)
        phrase(
            "reed",
            0.062,
            0.271,
            [46, 53, 58, 53, 48, 55, 60, 55, 50, 57, 62, 57, 51, 58, 63, 58, 53, 46],
            -29.975,
            1.129,
            -0.238,
        )
        phrase(
            "mallet",
            0.105,
            0.133,
            [
                70,
                74,
                77,
                74,
                79,
                77,
                74,
                70,
                72,
                75,
                79,
                75,
                81,
                79,
                75,
                72,
                74,
                77,
                81,
                77,
                82,
                81,
                77,
                74,
                75,
                79,
                82,
                79,
                84,
                82,
                79,
                75,
                77,
                74,
                70,
            ],
            -32.016,
            1.782,
        )
        for at in [0.808, 2.758, 3.64]:
            voice(at, 76, 0.193, -33, "water", 0.219)
    elif style == 8:
        clip(0, "forest", 7.04, 5, -34.61, 0.226, 1.221, 0.089, 0.237, 168, 7164)
        clip(0.833, "birds", 1.621, 3.966, -39.412, (-0.561, 0.627), 0.913, 0.214, 0.326, 1667, 6200)
        for at in [0.152, 1.549, 2.737, 3.149, 4.386]:
            clip(at, "knock", 0.038, 0.276, -38, 0.35, 0.741, 0.008, 0.155, 215, 3489)
        phrase(
            "harp", 0.056, 0.413, [40, 47, 59, 54, 52, 47, 43, 45, 52, 59, 57, 52], -29.301, 1.681, -0.273
        )
        phrase(
            "flute",
            0.249,
            0.218,
            [(71, 3), 74, 76, (78, 3), 76, 74, (71, 3), None, 69, 67, 66, 62, (64, 3)],
            -28.59,
            1.087,
            0.276,
        )
    elif style == 9:
        clip(0, "mountain", 4.206, 5, -30.19, (-0.7, 0.37), 1.151, 0.072, 0.189, 70, 3600)
        for at in [0.235, 1.562, 3.208]:
            noise(at, 0.21, 348, 7581, -28.5, 0.004, 0.165, 0.443)
            noise(at + 0.074, 1.372, 28, 114, -25.9, 0.097, 0.982, (0.509, -0.539), False)
            voice(at, 32, 0.92, -26.16, "taiko", -0.19)
        for j, k in enumerate([38, 41, 43, 46, 45, 38]):
            chord("horn", 0.03 + j * 0.804, [k, k + 7, k + 12], 0.813, -31.74, 0.023)
            voice(0.551 + j * 0.804, 40, 0.383, -29.38, "taiko", 0.319)
        pad(2.811, [38, 50, 57, 62], 2.224)
    else:
        clip(0.097, "birds", 1.714, 4.806, -38.129, 0.381, 1.092, 0.169, 0.483, 1779, 7400)
        for j in range(8):
            for k, pitch in enumerate([43, 62, 58]):
                voice(
                    0.035 + 0.618 * j + [0, 0.307, 0.465][k],
                    pitch,
                    0.307,
                    -29.621 if k == 0 else -34.14,
                    "tabla",
                    -0.26 + k * 0.271,
                )
        pad(0, [43, 50, 59], 4.991)
        phrase(
            "sitar",
            0.087,
            0.151,
            [
                67,
                68,
                71,
                74,
                75,
                74,
                71,
                68,
                67,
                65,
                62,
                63,
                62,
                59,
                56,
                55,
                62,
                67,
                68,
                71,
                74,
                75,
                79,
                77,
                75,
                74,
                71,
                68,
                67,
                62,
                59,
                55,
            ],
            -31.841,
            1.788,
        )
        phrase("flute", 0.432, 0.46, [(79, 2), 75, 74, 71, 68, (67, 3)], -34.214, 1.108, -0.39)
    dry = out.copy()
    space = [1.28, 1.152, 0.58, 1.614, 0.713, 1.357, 0.512, 0.971, 1.482, 1.174][v]
    for delay, gain in [(0.034, 0.126), (0.079, 0.092), (0.121, 0.074), (0.201, 0.056), (0.321, 0.045)]:
        k = frames(delay * space)
        out[k:] += dry[:-k, ::-1] * gain * space
    if style in (1, 2, 4, 6, 9, 10):
        for i in [0, 1]:
            h = band(rng.standard_normal(SR), 147, 4863) * np.exp(-time(1) * 4.143 / space)
            h /= np.linalg.norm(h)
            wet = np.fft.irfft(np.fft.rfft(dry[:, i], 524288) * np.fft.rfft(h, 524288), 524288)
            out[:, i] += 0.129 * space * wet[:N]
    out = band(out, 32, 15100)
    out *= fade(N, 0.021, 0.149)[:, None]
    return out
