"""The score for volume 2. Style numbers are local to this volume."""

import numpy as np
from foley import SR, TAU, N, band, db, effect, fade, frames, level, time


def tone_mix(style):
    rng = np.random.default_rng(9251 + style)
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
        y = effect(i, pos, duration, speed, 44 + style)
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
        -29.6,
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
    whistle(0.131, 0.935, -35.1, [329.63, 440, 392, 220, 349.23][v], (-0.341, 0.34))
    clip(1.33, "swing", 0.11, 0.741, -31, (-0.63, 0.48), 1.34, 0.147, 0.156, 105, 3400)
    noise(1.365, 2.13, 115, 905, -33, 0.31, 0.56, (0.363, -0.254))
    clip(2.014, "fabric", 0.03, 0.696, -30.5, (0.268, -0.22), 1.14, 0.061, 0.132, 234, 5150)
    clip(2.62, "latch", 0.017, 0.437, -32, -0.124, 0.803, 0.011, 0.182, 175, 5411, 6)
    clip(2.818, "pullback", 0.106, 1.399, -30, (-0.47, 0.122), 1.193, 0.173, 0.31, 98, 2610)
    clip(3.221, "burner", 0.118, 1.489, -30.6, (0.18, -0.14), 0.884, 0.114, 0.293, 55, 3731)
    clip(3.334, "train", 4.07, 1.66, -32.3, (-0.85, 0.864), 1.27, 0.225, 0.218, 65, 2116)

    # Each voice has its own excitation, pitch envelope and resonances.
    def play(at, key, dur, gain, voice, pan=0, reverse=False):
        t = time(dur)
        freq = 440 * 2 ** ((key - 69) / 12)
        p = TAU * t * freq
        a, r = 0.005, 0.096
        if voice == "carillon":
            y = sum(
                amp * np.exp(-rate * t) * np.sin(p * k)
                for amp, k, rate in [
                    (1, 1, 2.6),
                    (0.38, 2.158, 3.8),
                    (0.26, 2.868, 5.18),
                    (0.16, 4.709, 9.05),
                    (0.075, 6.331, 8),
                ]
            )
        elif voice == "pendulum":
            y = (np.sin(p) + 0.306 * np.sin(2 * p) + 0.32 * np.sin(3 * p)) * np.exp(-4.13 * t)
        elif voice == "harp":
            y = sum(
                np.sin(p * k * (1 + k * k * 0.00012)) * np.exp(-(3 + k * 1.39) * t) * np.sin(k * 1.219) / k
                for k in range(1, 10)
            )
            y += band(rng.standard_normal(len(t)), 1600, 8300) * np.exp(-72 * t) * 0.24
        elif voice == "wing":
            p += 0.3 * np.sin(TAU * 11 * t) - 6 * np.exp(-59 * t)
            y = (np.sin(p) + 0.21 * np.sin(2.007 * p)) * (1 + 0.182 * np.cos(71 * t)) * np.exp(-6 * t)
        elif voice == "cloud":
            p += 0.32 * np.sin(19 * t) - (0.047 * freq) * np.exp(-58 * t)
            y = (
                (np.sin(p) + 0.22 * np.sin(3 * p) + 0.11 * np.sin(5 * p))
                * (1 - np.exp(-39 * t))
                * np.exp(-3.217 * t)
            )
        elif voice == "pop":
            p += 0.041 * freq * np.exp(-57 * t)
            y = (np.sin(p) + 0.13 * np.sin(p * 4)) * np.exp(-21 * t)
        elif voice == "war":
            p += 3.19 * (1 - np.exp(-t * 64))
            y = (np.sin(p) + 0.235 * np.sin(1.39 * p) + 0.26 * np.sin(2.12 * p)) * np.exp(-5.131 * t)
            y += band(rng.standard_normal(len(t)), 65, 3900) * 0.85 * np.exp(-24 * t)
            a = 0.0017
        elif voice == "brass":
            f = 0.0022 * TAU * freq
            p += f * np.sin(TAU * 4.04 * t) / 6 + 0.028 * freq * np.exp(-29 * t)
            y = sum(
                np.sin(k * p + 0.18 * k * np.cos(t * 6) + 0.01 * k)
                * np.exp(-k * (0.25 + 0.45 * np.exp(-t * 18)))
                / k**0.4
                for k in range(1, 13)
            )
            y = np.tanh(1.14 * y)
            a = 0.048
            r = 0.15
        elif voice == "organ":
            # Six ranks and two slightly displaced mixtures in a stereo nave.
            y = np.stack(
                [
                    sum(
                        np.sin(p * k * (1 + s * 0.00064 * (j % 4)) + 0.1 * j) * amp
                        for j, (amp, k) in enumerate(
                            [
                                (1, 1),
                                (0.386, 2),
                                (0.22, 3),
                                (0.102, 4),
                                (0.123, 1.997),
                                (0.086, 6),
                                (0.044, 8),
                                (0.034, 10),
                            ]
                        )
                    )
                    for s in [-1, 1]
                ],
                1,
            )
            a = 0.047
            r = 0.237
        elif voice == "choir":
            # A vowel resonator made from moving unison harmonic banks.
            form = lambda x: (
                0.116
                + np.exp(-(((x - 652) / 223) ** 2))
                + 0.64 * np.exp(-(((x - 1136) / 154) ** 2))
                + 0.27 * np.exp(-(((x - 2490) / 354) ** 2))
            )
            y = np.stack(
                [
                    sum(
                        np.sin((p * (1 + s * 0.0031) + 0.137 * np.sin(t * 31 + s)) * k + 0.337 * k)
                        * form(k * freq)
                        / k**0.84
                        for k in range(1, 15)
                    )
                    for s in (-1, 1)
                ],
                1,
            )
            a = 0.19
            r = 0.317
        if reverse:
            y = y[::-1]
            a, r = r, a
        lay(at, y, gain, pan, a, min(0.4 * dur, r))

    def harmony(at, dur, keys, gain, voice):
        for i, key in enumerate(keys):
            play(at, key, dur, gain - 0.74 * i, voice, (i - 1.5) * 0.21)

    if style == 1:
        # A musical palindrome. The clock reverses under the telescope motion.
        clip(0.054, "tick", 0.38, 4.888, -32, 0.18, 1.64, 0.06, 0.21, 213, 6618)
        for j in range(10):
            t = 0.043 + j * 0.485
            clip(
                t,
                "ratchet",
                0.082,
                0.223,
                -35,
                (-1) ** j * 0.41,
                0.86 + 0.176 * (j % 2),
                0.005,
                0.047,
                190,
                4930,
            )
            play(t, 40 if j % 2 == 0 else 47, 0.544, -27.4, "pendulum", -0.052)
        motif = [64, 71, 75, 79, 78, 71]
        for j, key in enumerate(motif):
            play(0.081 + 0.234 * j, key, 0.891, -31, "carillon", 0.56 - j * 0.193)
            play(1.489 + 0.194 * j, motif[-1 - j], 0.698, -32.3, "carillon", -0.61 + j * 0.19, True)
        gear = effect("windup", 0, 1.35, 1.0, 44 + style)
        lay(1.91, gear[::-1], -32, (-0.48, 0.56), 0.093, 0.165)
        play(2.678, 87, 0.739, -35, "carillon", -0.214)
        harmony(3.211, 1.861, [40, 52, 59, 68], -28.4, "carillon")
        for j, key in enumerate([79, 78, 75, 71, 64]):
            play(3.433 + 0.219 * j, key, 0.795, -32.61, "carillon", j * 0.31 - 0.62)
    elif style == 2:
        # Two forest spirits trade phrases across a running harp figure.
        clip(0.05, "forest", 5.162, 4.925, -34, 0.138, 0.95, 0.107, 0.204, 235, 5270)
        clip(0.311, "birds", 1.37, 4.57, -36.4, (-0.38, 0.43), 1.257, 0.261, 0.38, 1031, 8490)
        for j, key in enumerate(
            [45, 52, 59, 61, 64, 68, 66, 64, 49, 56, 61, 68, 47, 54, 59, 63, 52, 59, 66, 68, 69, 76, 80, 81]
        ):
            play(
                0.042 + j * 0.199, key, 0.703, -29.16 if key < 60 else -33, "harp", 0.543 * np.cos(2.1 * j)
            )
        for at, keys, pan in [
            (0.235, [81, 83, 88], -0.6),
            (1.219, [92, 88, 85], 0.57),
            (1.817, [83, 88], -0.526),
            (2.688, [93, 92, 88, 86], 0.34),
            (3.609, [90, 92, 88], -0.559),
            (4.23, [85, 88, 93], 0.421),
        ]:
            for j, key in enumerate(keys):
                play(at + j * 0.112, key, 0.281, -34, "wing", pan + 0.104 * j)
        t = time(4.85)
        insect = (
            band(rng.standard_normal(len(t)), 2850, 4300)
            * np.maximum(0, np.cos(41 * t + np.sin(t * 17))) ** 5
        )
        lay(0.051, insect, -45, (-0.71, 0.61), 0.16, 0.39)
    elif style == 3:
        # Rubber-reed waltz, tiny candy pops and two gliding sky-whale calls.
        for j, key in enumerate(
            [43, 59, 62, 45, 60, 64, 47, 62, 67, 48, 64, 67, 43, 59, 62, 50, 57, 66, 43, 59, 67]
        ):
            play(
                0.025 + 0.231 * j,
                key,
                0.525,
                -28.73 if j % 3 == 0 else -32,
                "cloud",
                [-0.15, 0.33, -0.31][j % 3],
            )
        for j, key in enumerate([74, 79, 76, 74, 71, 72, 76, 81, 83, 86]):
            play(0.307 + 0.459 * j, key, 0.36, -31, "cloud", 0.346 * np.sin(2.235 * j))
        for at, f, d in [(1.412, 351, 0.784), (3.318, 237, 1.467)]:
            t = time(d)
            p = np.cumsum(f * 2 ** ((5 * np.sin(t / d * 3.44) + 0.136 * np.sin(t * 31)) / 12)) * TAU / SR
            lay(
                at,
                np.sin(p) + 0.146 * np.sin(p * 2) + 0.091 * np.sin(p * 3),
                -32.2,
                (0.514, -0.313),
                0.157,
                0.194,
            )
        for at in [0.232, 0.944, 1.621, 2.039, 2.679, 3.201, 3.479, 4.153, 4.38, 4.531]:
            play(at, rng.choice([79, 83, 86, 91]), 0.194, -33.921, "pop", rng.uniform(-0.66, 0.66))
    elif style == 4:
        clip(0.02, "fire", 1.357, 4.933, -32.2, 0.03, 1.271, 0.07, 0.214, 247, 8400, 6)
        clip(2.761, "burner", 0.028, 1.47, -26.24, (-0.223, 0.268), 1.29, 0.114, 0.373, 48, 5013)
        for j, at in enumerate(
            [
                0.039,
                0.358,
                0.686,
                0.837,
                1.326,
                1.631,
                2.082,
                2.39,
                2.546,
                2.701,
                3.208,
                3.562,
                3.883,
                4.208,
                4.354,
            ]
        ):
            play(
                at, 31 + (j % 3) * 4, 0.542, -25.21 if j % 2 == 0 else -29.19, "war", 0.241 * np.sin(j * 5)
            )
        for at, d, k in [
            (0.031, 0.638, 38),
            (0.596, 0.635, 41),
            (1.144, 0.677, 45),
            (1.654, 0.826, 46),
            (2.353, 0.642, 48),
            (3.104, 1.776, 50),
        ]:
            harmony(at, d, [k, k + 7, k + 12], -30.83, "brass")
        harmony(3.028, 1.94, [50, 57, 62, 66], -31.6, "choir")
        t = time(1.211)
        p = TAU * np.cumsum(588 + 649 * np.sin(t * 2.607) + 44 * np.sin(31 * t) + 22 * np.cos(67 * t)) / SR
        lay(
            3.135,
            np.sin(p + 1.1 * np.sin(1.991 * p)) + 0.46 * np.sin(2.201 * p),
            -36.5,
            (-0.81, 0.647),
            0.149,
            0.47,
        )
        noise(2.441, 0.801, 711, 3810, -32, 0.614, 0.157, (-0.38, 0.438))
    elif style == 5:
        # Antiphonal organ and wordless vowels. Wings flutter at the lens.
        for at, d, keys in [
            (0, 1.05, [41, 53, 60, 68]),
            (0.855, 0.941, [37, 53, 56, 65]),
            (1.624, 0.96, [39, 55, 58, 63]),
            (2.416, 0.944, [36, 52, 58, 67]),
            (3.151, 1.832, [41, 53, 60, 69]),
        ]:
            harmony(at, d, keys, -30.9, "organ")
            harmony(at + 0.061, d, [keys[-1], keys[-2] + 12], -32.4, "choir")
        for at, key in [(0.051, 77), (0.84, 80), (1.65, 79), (2.61, 84), (3.2, 81), (3.881, 89)]:
            play(at, key, 1.24, -37, "carillon", 0.552 * np.cos(at * 4))
        for at in [1.501, 2.732, 3.62]:
            t = time(0.639)
            wings = (
                band(rng.standard_normal(len(t)), 989, 4980)
                * (0.5 + 0.5 * np.cos(67 * t + 13 * t * t)) ** 5
            )
            lay(at, wings, -39, (-0.801, 0.741), 0.125, 0.214)
    # A distinct early reflection pattern and diffuse late field for each room.
    dry = out.copy()
    scale = [1.13, 0.703, 0.843, 1.233, 1.702][v]
    for delay, gain in [
        (0.036, 0.11),
        (0.082, 0.103),
        (0.122, 0.087),
        (0.177, 0.071),
        (0.241, 0.065),
        (0.314, 0.058),
        (0.471, 0.039),
    ]:
        k = frames(delay * scale)
        out[k:] += dry[:-k, ::-1] * gain * scale
    if style in {1, 4, 5}:
        L = 262144 * 2
        for i in [0, 1]:
            h = band(rng.standard_normal(SR), 133, 6490) * np.exp(-time(1) * 4.261 / scale)
            h /= np.linalg.norm(h)
            wet = np.fft.irfft(np.fft.rfft(dry[:, i], L) * np.fft.rfft(h, L), L)
            out[:, i] += [0, 0.15, 0, 0, 0.17, 0.322][style] * wet[:N]
    out = band(out, 30, 14940)
    out *= fade(N, 0.018, 0.151)[:, None]
    return out
