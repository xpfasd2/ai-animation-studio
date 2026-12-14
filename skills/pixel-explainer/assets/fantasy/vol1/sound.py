"""The score for volume 1. Style numbers are local to this volume."""

import numpy as np
from foley import SR, TAU, N, band, db, effect, fade, frames, level, time


def tone_mix(style):
    rng = np.random.default_rng(4260 + style)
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
        y = effect(i, pos, duration, speed, 39 + style)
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

    # Every shot keeps physical sync, but each world has its own pitch material,
    # response to the lens movement, and space between the notes.
    clip(
        0,
        "train",
        [3.07, 2.29, 3.73, 4.21, 3.32][v],
        1.795,
        -27.7,
        (-0.43, 0.31),
        [1.23, 1.06, 1.4, 0.85, 1.66][v],
        0.062,
        0.226,
        48,
        [4250, 3160, 5500, 810, 4550][v],
    )
    noise(0.04, 1.71, 48, 133, -32, 0.37, 0.163, (0, 0.18), False)
    for i in range(6):
        pos = 0.022 + i * 0.295
        joint(pos, -38.4, -0.25 + i * 0.09)
        joint(pos + 0.088, -40.1, -0.12 + i * 0.07)
    whistle(0.131, 0.935, -35.1, [392, 293.66, 493.88, 185, 349.23][v], (-0.341, 0.34))
    clip(1.33, "swing", 0.11, 0.741, -31, (-0.63, 0.48), 1.34, 0.147, 0.156, 105, 3400)
    noise(1.365, 2.13, 115, 905, -33, 0.31, 0.56, (0.363, -0.254))
    clip(2.014, "fabric", 0.03, 0.696, -30.5, (0.268, -0.22), 1.14, 0.061, 0.132, 234, 5150)
    clip(2.62, "latch", 0.017, 0.437, -32, -0.124, 0.803, 0.011, 0.182, 175, 5411, 6)
    clip(2.818, "pullback", 0.106, 1.399, -30, (-0.47, 0.122), 1.193, 0.173, 0.31, 98, 2610)
    clip(3.221, "burner", 0.118, 1.489, -29.1, (0.18, -0.14), 0.884, 0.114, 0.293, 55, 3731)
    clip(3.334, "train", 4.07, 1.66, -31.1, (-0.85, 0.864), 1.27, 0.225, 0.218, 65, 2116)

    # Stereo synthesis. A bell uses decaying, inharmonic modes. The plucked
    # string has damped overtones, a pick transient and a left-hand bend.
    def note(at, key, dur, volume, kind, pan=0, bend=0):
        t = time(dur)
        f = 440 * 2 ** ((key - 69) / 12)
        drift = 2.0 ** ((bend * np.exp(-8 * t) + 0.041 * np.sin(TAU * 4.3 * t) * (1 - np.exp(-6 * t))) / 12)
        p = TAU * f * np.cumsum(drift) / SR
        attack = 0.004
        if kind == "star":
            y = (
                np.sin(p + 1.57 * np.exp(-7 * t) * np.sin(2 * p))
                + 0.22 * np.sin(p * 2.006)
                + 0.12 * np.sin(p * 0.5)
            ) * np.exp(-3 * t)
        elif kind == "glass":
            y = sum(
                a * np.sin(p * r) * np.exp(-d * t)
                for a, r, d in [
                    (1, 1, 2.12),
                    (0.39, 1.0018, 2.6),
                    (0.27, 2.691, 4.3),
                    (0.135, 4.18, 6.7),
                    (0.068, 6.08, 9.5),
                ]
            )
        elif kind == "string":
            y = sum(
                np.sin(p * k * (1 + 0.00032 * k * k))
                * np.exp(-t * (3.9 + k * 1.36))
                * np.sin(0.647 * k)
                / k**0.78
                for k in range(1, 12)
            )
            y += 0.29 * band(rng.standard_normal(len(t)), 1530, 8920) * np.exp(-81 * t)
        elif kind == "flute":
            y = (np.sin(p) + 0.159 * np.sin(p * 2) + 0.097 * np.sin(p * 3)) * (0.9 + 0.096 * np.cos(t * 33))
            y += 0.34 * band(rng.standard_normal(len(t)), 1800, 5800)
            attack = 0.067
        elif kind == "pad":
            y = np.stack(
                [
                    np.sin(p * (1 + d * 0.0024))
                    + 0.32 * np.sin(2 * p + 0.54 * np.sin(t * 3 + d))
                    + 0.19 * np.sin(3.005 * p + d)
                    for d in (-1, 1)
                ],
                1,
            )
            attack = min(0.49, dur * 0.29)
        elif kind == "drop":
            y = np.sin(p + 0.8 * np.sin(1.992 * p) * np.exp(-40 * t)) * np.exp(-15 * t)
        elif kind == "block":
            y = (
                np.sin(p) * np.exp(-9.4 * t)
                + 0.42 * np.sin(3.98 * p) * np.exp(-39 * t)
                + 0.26 * np.sin(7.84 * p) * np.exp(-82 * t)
            )
        elif kind == "bass":
            y = (np.sin(p) + 0.22 * np.sin(p * 2.01) + 0.09 * np.sin(p * 3)) * np.exp(-5.4 * t)
        lay(at, y, volume, pan, attack, min(dur * 0.37, 0.643 if kind == "pad" else 0.188))

    def chord(at, keys, dur, level):
        for j, key in enumerate(keys):
            note(at, key, dur, level, "pad", (j - 1.5) * 0.18)

    def arc(start, keys, step, kind, dur, volume, spread=0.68):
        for j, key in enumerate(keys):
            note(
                start + step * j,
                key,
                dur,
                volume - 0.84 * (j % 3),
                kind,
                spread * (2 * j / max(1, len(keys) - 1) - 1),
            )

    if style == 1:
        # A wide, suspended Lydian orbit. Each pass changes octave and direction.
        chord(0, [36, 43, 59, 66], 3.419, -30.8)
        chord(2.822, [33, 52, 59, 64], 2.251, -29.56)
        arc(0.072, [60, 67, 71, 78], 0.246, "star", 1.023, -31)
        arc(1.598, [86, 83, 78, 71], 0.178, "star", 0.952, -32, -0.739)
        note(2.675, 90, 1.146, -36, "glass", -0.159)
        arc(2.987, [52, 59, 64, 71, 76, 83, 88], 0.091, "star", 0.887, -35)
        arc(3.817, [81, 76, 71], 0.234, "glass", 0.696, -33)
        noise(2.922, 1.812, 2357, 5760, -44, 0.64, 0.8, (-0.66, 0.69))
    elif style == 2:
        # Plucked fifths under a short pentatonic bamboo-flute phrase.
        clip(1.218, "paper", 0.072, 0.834, -34, (-0.53, 0.41), 0.943, 0.09, 0.178, 650, 5420)
        clip(2.931, "paper", 0.15, 0.567, -35, (0.48, -0.275), 1.128, 0.064, 0.115, 560, 3940)
        clip(0, "forest", 2.901, 5, -37, -0.18, 0.857, 0.039, 0.258, 93, 3966)
        for t0, key in [
            (0, 38),
            (0.119, 45),
            (0.644, 57),
            (1.12, 62),
            (1.327, 69),
            (1.607, 64),
            (2.131, 57),
            (2.68, 74),
            (3.191, 38),
            (3.263, 50),
            (3.417, 57),
            (4.196, 62),
            (4.277, 69),
        ]:
            note(
                t0,
                key,
                0.823,
                -28.8 if key < 58 else -31.5,
                "string",
                0.44 * np.cos(4 * t0),
                -1.664 if key in (57, 62) else 0.136,
            )
        for at, key, d, b in [
            (0.406, 69, 0.459, -1.18),
            (0.795, 71, 0.256, -0.48),
            (1.016, 74, 0.779, -0.784),
            (1.772, 71, 0.44, 0.86),
            (2.126, 69, 0.523, 0.388),
            (3.12, 66, 0.371, -1.3),
            (3.451, 69, 0.72, -0.692),
            (4.105, 62, 0.832, 0.822),
        ]:
            note(at, key + 12, d, -30.1, "flute", 0.124, b)
        chord(2.941, [38, 45, 62], 2.073, -33.88)
    elif style == 3:
        clip(0.02, "mountain", 1.632, 4.935, -36, 0.31, 1.407, 0.2, 0.268, 189, 6060)
        chord(0, [35, 54, 57, 62], 3.377, -32.155)
        chord(2.621, [31, 50, 59, 66], 2.412, -31)
        for at, key, d in [
            (0.048, 71, 1.6),
            (0.521, 78, 1.18),
            (0.866, 86, 1.13),
            (1.607, 81, 1.51),
            (2.676, 90, 1.263),
            (3.198, 67, 1.77),
            (3.473, 78, 1.11),
            (3.913, 83, 1.09),
            (4.321, 86, 0.655),
        ]:
            note(at, key, d, -31.99, "glass", 0.531 * np.sin(at * 4.33))
        arc(1.218, [95, 90, 86, 83, 78, 74], 0.06, "glass", 0.579, -39, -0.886)
        arc(2.872, [71, 78, 83, 86, 90, 97], 0.053, "glass", 0.654, -39.51, 0.856)
        for j in range(36):
            at = rng.uniform(0.156, 4.72)
            note(at, rng.choice([86, 90, 95, 98]), 0.124, -47, "drop", rng.uniform(-0.94, 0.94), -1)
    elif style == 4:
        # A virtual cetacean. Two calls curve across the stereo field.
        clip(0.0, "surf", 8.26, 5, -28.2, 0.036, 0.655, 0.042, 0.233, 68, 778)
        chord(0, [30, 49, 54], 3.31, -31.4)
        chord(2.78, [26, 45, 52, 57], 2.22, -30.4)
        for when, dur, f, drift, pan in [
            (0.178, 1.94, 186, 0.552, (-0.61, 0.285)),
            (1.785, 1.23, 397, -0.331, (0.535, 0.119)),
            (3.033, 1.93, 144, 0.371, (0.41, -0.559)),
        ]:
            t = time(dur)
            freq = f * (1 + drift * np.sin(t / dur * np.pi * 1.146) + 0.011 * np.cos(t * 32))
            p = TAU * np.cumsum(freq) / SR
            y = np.sin(p + 0.57 * np.sin(2 * p)) + 0.16 * np.sin(p * 2.01) + 0.08 * np.sin(p * 3.93)
            lay(when, y, -27 if f < 200 else -33, pan, 0.291, 0.446)
        for j in range(63):
            at = rng.uniform(0.06, 4.783)
            note(
                at,
                rng.uniform(74, 102),
                rng.uniform(0.055, 0.141),
                rng.uniform(-47, -38),
                "drop",
                rng.uniform(-0.96, 0.96),
                -7,
            )
        arc(2.689, [64, 69, 76], 0.113, "star", 0.812, -36)
    elif style == 5:
        # Elastic geometric beats. Low square accents are answered by high woody blocks.
        for j, key in enumerate([38, 50, 45, 38, 48, 43, 43, 50, 40, 47, 52, 52, 38, 45, 50, 38]):
            t0 = j * 0.314
            note(t0, key, 0.321, -28.461, "bass", 0.123 * np.cos(j), 5.49 if j % 4 == 0 else 1.049)
            if j % 2 == 0:
                clip(t0 + 0.018, "knock", 0.017, 0.165, -38, -0.389, 0.982, 0.002, 0.085, 184, 4132)
            else:
                noise(t0 + 0.028, 0.113, 3910, 8350, -41, 0.004, 0.091, 0.493)
        for j, key in enumerate([74, 81, 78, 66, 69, 73, 76, 69, 74, 81, 78, 76, 66, 69, 74, 76]):
            note(
                0.047 + j * 0.314,
                key,
                0.409,
                -31.1,
                "block",
                0.552 * np.sin(j * 1.8),
                -2.62 if j % 3 == 0 else 0.3,
            )
            if j % 3 == 0:
                note(0.205 + j * 0.314, key + 7, 0.184, -36, "drop", -0.552, -6.68)
        note(2.68, 88, 0.38, -32, "block", -0.247, 5)
        arc(3.005, [62, 66, 69, 74], 0.062, "block", 0.344, -31.82)
    # Multiple noncoincident reflection paths keep the transient localization
    # while giving each world a different decay time.
    dry = out.copy()
    reflection = [0.963, 0.819, 1.119, 1.344, 0.411][v]
    for delay, gain in [
        (0.037, 0.118),
        (0.081, 0.089),
        (0.129, 0.082),
        (0.185, 0.071),
        (0.321, 0.061),
        (0.458, 0.043),
    ]:
        k = frames(delay * reflection)
        out[k:] += dry[:-k, ::-1] * gain * reflection
    out = band(out, 32, 14540 if style != 4 else 3890)
    out *= fade(N, 0.019, 0.139)[:, None]
    return out
