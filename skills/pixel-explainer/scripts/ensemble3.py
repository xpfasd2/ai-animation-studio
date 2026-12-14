"""Original arrangements; all notes and Foley synthesized locally."""

import numpy as np, wave
from math import tau, ceil
from functools import lru_cache

S = 44100


def read(file):
    with wave.open(str(file), "rb") as w:
        assert (w.getnchannels(), w.getframerate(), w.getsampwidth()) == (1, S, 2)
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def store(file, a):
    with wave.open(str(file), "wb") as w:
        w.setparams((1, 2, S, 0, "NONE", "NONE"))
        w.writeframes(np.round(np.clip(a, -0.97, 0.97) * 32767).astype("<i2").tobytes())
    return file


# root, tempo, harmonic motion, voice, lead contour
styles = {
    21: (50, 94, [0, -5, 5, -5], "lute", [9, 7, 4, 2, 0, 7, 2, 4]),
    22: (48, 76, [0, 2, 5, 7], "china", [12, 9, 7, 2, 4, 7, 9, 12]),
    23: (45, 80, [0, 3, 5, -2], "flute", [0, 3, 5, 10, 12, 10, 7, 5]),
    24: (47, 136, [0, -5, 3, -2], "chip", [7, 10, 3, 12, 10, 7, 14, 12]),
    25: (48, 106, [0, 5, 7, 3], "tape", [10, 7, 0, 3, 7, 12, 10, 5]),
    26: (50, 116, [0, 5, 9, 7], "mallet", [4, 12, 9, 7, 2, 4, 0, 9]),
    27: (51, 78, [0, 7, 2, 5], "glass", [14, 12, 7, 4, 9, 7, 4, 2]),
    28: (43, 92, [0, 0, 3, -2], "saw", [7, 3, 5, 3, 7, 0, 10, 0]),
    29: (45, 68, [0, 1, 5, -2], "oud", [12, 8, 7, 5, 4, 1, 0, 7]),
    30: (48, 72, [0, 3, -2, 5], "forest", [14, 15, 19, 22, 19, 15, 14, 12]),
}


def score(n):
    root, bpm, changes, v, contour = styles[n]
    rng = np.random.default_rng(n)
    n = {21: 15, 22: 14, 23: 12, 24: 18, 25: 11, 26: 19, 27: 13, 28: 17, 29: 16, 30: 20}[n]
    mix = np.zeros(30 * S)
    beat = 60 / bpm

    def add(at, a, vol):
        i = round(at * S)
        if i >= len(mix):
            return
        m = min(len(a), len(mix) - i)
        mix[i : i + m] += a[:m] * vol

    def t(d):
        return np.arange(round(S * d)) / S

    @lru_cache(maxsize=80)
    def tone(m, d, voice):
        x = t(d)
        f = 440 * 2 ** ((m - 69) / 12)
        p = tau * f * x
        a = 0.006
        decay = 3.1
        if voice == "flute":
            sig = np.sin(p + 0.18 * np.sin(x * 31)) + 0.17 * np.sin(p * 2) + 0.1 * np.sin(3 * p)
            a = 0.092
            decay = 1.75
        elif voice in ("saw", "chip"):
            sig = sum((np.sin(k * p) / k for k in ([1, 3, 5, 7] if voice == "chip" else [1, 2, 3, 4, 5])))
            decay = 4
        elif voice == "tape":
            sig = (
                np.sin(p + 0.33 * np.sin(19 * x))
                + 0.37 * np.sin(2 * p + 0.41 * np.sin(24 * x))
                + 0.12 * np.sin(3 * p)
            )
        elif voice in ("china", "mallet"):
            sig = (
                np.sin(p)
                + 0.45 * np.sin((2.73 if voice == "china" else 3.82) * p) * np.exp(-8 * x)
                + 0.19 * np.sin(5.12 * p) * np.exp(-15 * x)
            )
            decay = 3.8 if voice == "china" else 7.1
        elif voice == "bass":
            sig = np.sin(p + 0.45 * np.sin(p) * np.exp(-5 * x)) + 0.27 * np.sin(2 * p)
        elif voice in ("lute", "oud"):
            p = p + 0.75 * (1 - np.exp(-31 * x))
            sig = (
                np.sin(p)
                + 0.4 * np.sin(2.003 * p)
                + 0.23 * np.sin(3 * p) * np.exp(-7 * x)
                + 0.13 * np.sin(5 * p) * np.exp(-12 * x)
            )
            decay = 4.6 if voice == "lute" else 3.4
        elif voice in ("forest", "pad"):
            a = 0.17
            sig = (
                np.sin(p + 0.37 * np.sin(x * 6.3))
                + 0.45 * np.sin(p * 1.005)
                + 0.28 * np.sin(2 * p + 1.1 * np.sin(8 * x))
            )
            decay = 0.8
        else:
            sig = (
                np.sin(p)
                + 0.46 * np.sin(p * (2.705 if voice == "toy" else 2.01)) * np.exp(-6 * x)
                + 0.23 * np.sin(p * 4.02) * np.exp(-11 * x)
            )
            decay = dict(toy=7, clock=5, glass=1.85)[voice]
        return sig * np.exp(-x * decay) * np.minimum(1, x / a) * np.minimum(1, (d - x) / 0.062)

    def play(at, k, d, voice, vol):
        add(at, tone(k, d, voice), vol)

    def noise(at, d, amp, decay):
        x = t(d)
        z = rng.normal(size=x.size)
        add(at, (z - 0.8 * np.roll(z, 1)) * np.exp(-x * decay), amp)

    for bar in range(ceil(30 / (beat * 4))):
        at = bar * beat * 4
        if at >= 27:
            break
        delta = changes[bar % 4]
        r = root + delta
        third = 3 if n in (11, 12, 14, 16, 18, 20) else 4
        for step in range(4):
            tm = at + step * beat
            if tm >= 27:
                break
            if step in (0, 2):
                play(tm, r - 12 + (7 if step else 0), beat * 1.75, "bass", 0.37)
            if n in [12, 14, 20] and step == 0:
                for q in (0, third, 7, 14):
                    play(tm, r + q, 3.25, "pad", 0.11)
            if n in [11, 13, 17, 19] and step in (1, 3):
                for j, q in enumerate([third, 7, 10 if n in [11, 17] else 12]):
                    play(tm + 0.014 * j, r + q, 0.47, v, 0.095)
            if n in (15, 16, 18):
                play(tm, r + [0, 7, 12, third][step], 0.54, v, 0.18)
            if n in (17, 19, 13, 11):
                x = t(0.22)
                add(
                    tm,
                    np.sin(2 * np.pi * (53 * x + 1.8 * (1 - np.exp(-42 * x)))) * np.exp(-x * 17),
                    0.23 if step % 2 == 0 else 0.1,
                )
                noise(tm + beat * (0.65 if n in [17, 11] else 0.5), 0.1, 0.065, 55)
            if n in (18, 15):
                x = t(0.065)
                add(
                    tm,
                    np.sin(tau * (1280 if step % 2 else 860) * x) * np.exp(-110 * x),
                    0.39 if n == 18 else 0.17,
                )
                noise(tm, 0.06, 0.12, 71)
            if (step + bar) % 4 == 3:
                continue
            note = contour[(bar * 3 + step) % 8] + root + (0 if n in [12, 14, 20] else 12)
            play(tm + 0.035, note, min(1.8, beat * 1.63), v, 0.28)
            if step == 2 and n in [11, 13, 16, 17, 19]:
                play(tm + beat * 0.64, root + 12 + contour[(bar * 3 + step + 1) % 8], beat * 0.5, v, 0.23)
    for i, q in enumerate((0, third, 7, 12, 19)):
        play(27.15 + i * 0.17, root + q, 2, v, 0.26)
    if n in (11, 12, 16, 20):
        a = rng.normal(0, 0.038, 30 * S)
        if n == 11:
            for tm in rng.uniform(0, 30, 440):
                noise(tm, 0.038, 0.08, 161)
        else:
            a = np.convolve(a, np.ones(19) / 4.36, mode="same") * (0.66 + 0.32 * np.sin(t(30) * 2.35))
        mix += a
    for j, at in enumerate(
        [0.33, 1.88, 3.6, 4.08, 6.26, 10.12, 16.71, 19.27, 20.3, 21.65, 23.3, 25.18, 27.81, 28.51]
    ):
        x = t(0.25)
        fr = (465 + 35 * (j % 4)) * (1 if n not in (11, 18) else 0.67)
        add(
            at,
            np.sin(tau * fr * (1.98 * x - 0.027 * (1 - np.exp(-34 * x))))
            * np.exp(-x * 21)
            * np.minimum(1, x * 390),
            0.51,
        )
    if n in (12, 20):
        for at in (1.3, 8.2, 11.8, 18.8, 25.1):
            x = t(1.05)
            add(at, np.sin(tau * 720 * x) * np.exp(-4.5 * x) * np.minimum(x * 60, 1), 0.37)
    if v in ("saw", "tape", "chip", "mallet"):
        for i in range(int(27 / beat)):
            if v == "saw":
                x = t(0.34)
                if i % 2:
                    noise(i * beat, 0.21, 0.25, 19)
                else:
                    add(
                        i * beat,
                        np.sin(tau * (50 * x + 2.3 * (1 - np.exp(-45 * x)))) * np.exp(-11 * x),
                        0.61,
                    )
            elif v == "mallet":
                noise(i * beat, 0.084, 0.14, 80)
            elif v == "chip" and i % 8 == 0:
                for k, m in enumerate([0, 7, 12]):
                    play(beat * i + k * 0.06, root + 24 + m, 0.11, v, 0.17)
        if v == "tape":
            for tm in [3.42, 7.45, 9.94, 13.95, 18.95, 22.95, 26.95]:
                noise(tm, 0.12, 0.15, 42)
    if v == "oud":
        for tm in [0, 3.3, 7.25, 9.8, 13.8, 18.9, 22.8, 26.75]:
            x = t(0.55)
            a = np.convolve(rng.normal(size=x.size), np.ones(9) / 3, mode="same")
            add(tm, a * np.sin(np.pi * x / 0.55) ** 2, 0.059)
    if v == "forest":
        for tm in (1.45, 6.2, 10.5, 14.8, 21.5, 26.1):
            x = t(0.28)
            add(tm, np.sin(tau * (967 * x + 970 * x * x)) * np.sin(np.pi * x / 0.28) ** 2, 0.073)
    mix += np.pad(mix[:-9600], (9600, 0)) * 0.118
    mix *= np.minimum(1, t(30) * 7) * np.minimum(1, (30 - t(30)) * 1.55)
    return mix * 0.027 / np.sqrt(np.mean(mix**2))
