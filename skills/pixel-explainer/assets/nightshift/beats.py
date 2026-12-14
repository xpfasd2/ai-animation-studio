"""Original stereo scores and synchronized Foley for the nine Night Shift films.

Run python beats.py OUTPUT_DIR [31 32 ...] to export 36-second PCM masters.
All sounds are generated here. No samples, codecs or model weights are needed.
"""

import wave
from argparse import ArgumentParser
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 44100
DURATION = 36
TAU = np.pi * 2
HITS = (3, 6, 10, 15.5, 22.5)
LIFTS = (2, 5, 8, 12.5, 19.5, 30)
DRIVE = (0.86, 1.0, 0.86, 0.82, 0.91, 0.92, 0.83, 0.81, 1.0)


@dataclass(frozen=True)
class Theme:
    root: int  # MIDI tonic
    lead: str
    answer: str
    chords: tuple  # semitone roots, negative values drop below tonic
    hook: tuple  # four composed 16-step bars, each event has (step, pitch, length)
    kick: tuple
    swing: float = 0.0  # swing offset in seconds for the offbeat


# The contrasting middle and cadential bars leave space for visual punchlines.
THEMES = {
    31: Theme(
        50,
        "brass",
        "reed",
        (0, -4, 3, -2),
        (
            ((0, 12, 4), (5, 10, 1), (6, 12, 2), (9, 7, 2), (12, 3, 2), (14, 7, 2)),
            ((0, 8, 5), (6, 12, 2), (9, 15, 2), (12, 12, 2), (15, 10, 1)),
            ((0, 15, 4), (4, 14, 1), (6, 15, 2), (9, 10, 2), (12, 7, 3)),
            ((0, 10, 3), (4, 12, 2), (7, 14, 3), (11, 10, 2), (14, 7, 1)),
        ),
        (0, 4, 7, 10, 12),
        0.006,
    ),
    32: Theme(
        49,
        "saw",
        "chip",
        (0, -2, -4, -5),
        (
            ((0, 19, 2), (3, 19, 1), (4, 12, 2), (7, 22, 2), (10, 19, 1), (12, 12, 3)),
            ((1, 17, 2), (4, 17, 2), (7, 10, 3), (12, 14, 2), (15, 10, 1)),
            ((0, 15, 2), (3, 15, 1), (4, 12, 2), (7, 20, 2), (10, 15, 1), (12, 12, 3)),
            ((0, 14, 6), (7, 10, 1), (8, 14, 1), (10, 17, 1), (12, 22, 3)),
        ),
        (0, 3, 6, 8, 11, 14),
    ),
    33: Theme(
        48,
        "zither",
        "bamboo",
        (0, -5, -3, -5),
        (
            ((0, 12, 5), (2, 14, 2), (4, 16, 4), (7, 19, 2), (8, 21, 6), (12, 19, 4)),
            ((0, 14, 5), (4, 19, 3), (6, 16, 4), (10, 14, 3), (12, 9, 6)),
            ((0, 12, 4), (3, 14, 2), (4, 16, 5), (8, 9, 3), (10, 12, 2), (12, 16, 5)),
            ((0, 19, 6), (4, 16, 4), (7, 14, 6), (11, 7, 2), (13, 9, 3)),
        ),
        (0, 4, 6, 10, 12),
        0.009,
    ),
    34: Theme(
        53,
        "ice",
        "air",
        (0, -5, -3, -7),
        (
            ((0, 16, 5), (4, 19, 6), (8, 26, 7), (12, 24, 5)),
            ((0, 23, 8), (6, 19, 5), (10, 14, 6), (14, 16, 4)),
            ((0, 21, 4), (4, 16, 5), (8, 12, 7), (12, 16, 5)),
            ((0, 17, 5), (5, 14, 3), (8, 12, 6), (13, 7, 2)),
        ),
        (0, 6, 8, 13),
        0.002,
    ),
    35: Theme(
        48,
        "reed",
        "musicbox",
        (0, -5, 3, -5),
        (
            ((0, 7, 2), (3, 12, 3), (6, 15, 2), (8, 19, 3), (12, 15, 2), (15, 12, 1)),
            ((0, 11, 4), (6, 14, 2), (8, 17, 3), (12, 14, 3)),
            ((0, 15, 2), (3, 10, 3), (6, 7, 2), (8, 10, 3), (12, 15, 2), (15, 17, 1)),
            ((0, 19, 3), (4, 17, 2), (7, 14, 2), (10, 11, 3), (14, 7, 2)),
        ),
        (0, 5, 8, 14),
        0.029,
    ),
    36: Theme(
        47,
        "twang",
        "reed",
        (0, -5, 0, -2),
        (
            ((0, 7, 5), (5, 10, 3), (8, 12, 7), (14, 15, 2)),
            ((0, 17, 5), (4, 19, 4), (9, 17, 3), (12, 14, 4)),
            ((0, 15, 4), (5, 14, 3), (8, 12, 4), (12, 7, 3)),
            ((0, 10, 5), (4, 14, 6), (10, 17, 3), (14, 14, 2)),
        ),
        (0, 4, 7, 8, 12),
        0.027,
    ),
    37: Theme(
        51,
        "water",
        "saw",
        (0, 3, -5, -4),
        (
            ((0, 12, 6), (3, 19, 3), (7, 15, 4), (9, 14, 4), (13, 12, 3)),
            ((0, 10, 5), (3, 15, 5), (7, 19, 6), (11, 22, 3), (14, 19, 4)),
            ((0, 17, 4), (3, 14, 4), (7, 10, 4), (9, 7, 4), (13, 10, 4)),
            ((0, 12, 4), (4, 8, 5), (7, 15, 3), (10, 12, 3), (14, 7, 3)),
        ),
        (0, 3, 7, 10, 14),
        0.011,
    ),
    38: Theme(
        50,
        "bamboo",
        "wood",
        (0, -7, -3, -5),
        (
            ((0, 16, 3), (3, 19, 3), (6, 21, 2), (8, 19, 4), (13, 14, 2)),
            ((0, 12, 2), (2, 14, 2), (4, 17, 6), (11, 12, 2), (14, 9, 2)),
            ((0, 9, 3), (3, 12, 3), (6, 16, 2), (8, 21, 5), (14, 19, 1)),
            ((0, 19, 5), (5, 14, 3), (10, 11, 4), (14, 7, 2)),
        ),
        (0, 3, 8, 11, 14),
        0.016,
    ),
    39: Theme(
        52,
        "cinema",
        "star",
        (0, -4, -2, -5),
        (
            ((0, 12, 6), (6, 19, 5), (12, 15, 3)),
            ((0, 15, 6), (6, 20, 3), (9, 19, 2), (12, 15, 3)),
            ((0, 10, 3), (3, 14, 4), (8, 17, 4), (12, 22, 3)),
            ((0, 19, 6), (7, 17, 2), (9, 14, 4), (14, 10, 2)),
        ),
        (0, 2, 6, 8, 10, 14),
    ),
}


def frequency(note):
    return 440 * 2 ** ((note - 69) / 12)


@lru_cache(maxsize=140)
def clock(length):
    return np.arange(round(SR * length), dtype=np.float64) / SR


def fade(t, attack=0.002, release=0.01):
    return np.clip(t / attack, 0, 1) * np.clip((t[-1] - t) / release, 0, 1)


def phase(f, t, bend=0, depth=0):
    # Integrate an exponential note scoop. Vibrato increases as the note blooms.
    return TAU * f * (t + bend * (1 - np.exp(-23 * t)) + depth * np.sin(32 * t) * (1 - np.exp(-4 * t)))


@lru_cache(maxsize=92)
def instrument(kind, note, length):
    f = frequency(note)
    a = 0.007
    d = 0.064
    t = clock(length + d)
    p = phase(f, t)
    if kind in ("brass", "cinema", "reed"):
        # Separate reed and mouthpiece vibrations; formant brightness tracks attack.
        p = phase(f, t, -0.0037 if kind != "reed" else -0.0017, 0.00027)
        bright = 0.68 + 0.32 * np.exp(-2 * t)
        q = p + 0.19 * np.sin(p) * bright
        if kind == "reed":
            s = (
                np.sin(p)
                + 0.18 * np.sin(2 * p)
                + 0.52 * np.sin(3 * p)
                + 0.25 * np.sin(5 * p) * bright
                + 0.12 * np.sin(7 * q)
            )
            s += 0.28 * np.sin(p * 1.009) + 0.18 * np.sin(3 * p * 0.993)
            s = 0.7 * s * (0.88 + 0.12 * np.sin(29 * t))
        else:
            s = np.sin(q) + 0.67 * np.sin(p * 2 + 0.4) + 0.41 * np.sin(p * 3) * bright
            s += bright * (0.34 * np.sin(4 * p) + 0.19 * np.sin(5 * p) + 0.15 * np.sin(7 * q))
            s = np.tanh(s * 1.18) * 0.87 + 0.24 * np.sin(p * 1.007) + 0.12 * np.sin(p * 0.994)
            if kind == "cinema":
                a = 0.053
                s = (
                    0.72 * s
                    + 0.34 * np.sin(p / 2)
                    + 0.25 * np.sin(p * 0.498)
                    + 0.18 * np.sin(3 * p * 0.5)
                )
    elif kind in ("chip", "saw"):
        p = phase(f, t, -0.001, 0.0002)
        if kind == "chip":
            s = np.tanh(2 * np.sin(p) + 0.8 * np.sin(2 * p)) * (1 - 0.3 * (t // 0.06 % 2))
        else:
            s = np.zeros_like(t)
            for k in range(1, 10):
                s += (np.sin(k * p) + np.sin(k * p * 1.006) + np.sin(k * p * 0.992)) / (k**0.83)
            s = np.tanh(0.45 * s + 0.15 * np.sin(p * 0.5)) * (0.82 + 0.18 * np.cos(12 * t))
    elif kind in ("zither", "twang"):
        d = 0.29
        t = clock(length + d)
        p = phase(f, t, -0.0022, 0.00012) if kind == "twang" else phase(f, t, 0.0008, 0.00012)
        s = 0.81 * np.sin(p) + 0.27 * np.sin(p * 1.003) + 0.4 * np.sin(2.002 * p) * np.exp(-3 * t)
        s += (0.38 * np.sin(p * 3.006) + 0.24 * np.sin(p * 4.013) + 0.21 * np.sin(p * 5.02)) * np.exp(
            -7 * t
        )
        s += 0.24 * np.sin(7.08 * p) * np.exp(-34 * t)
        if kind == "twang":
            s = np.tanh(1.8 * s) * (0.9 + 0.1 * np.cos(36 * t))
        s *= 1.24 * np.exp(-2.7 * t)
        a = 0.002
    elif kind in ("ice", "star", "water", "musicbox", "wood"):
        d = 0.51 if kind in ("ice", "star") else 0.2
        t = clock(length + d)
        a = 0.002
        ratio = {"ice": 2.46, "star": 3.01, "water": 2.014, "musicbox": 4.14, "wood": 3.9}[kind]
        p = phase(f, t, -0.003 if kind == "water" else 0, 0.00006)
        s = np.sin(p + 0.9 * np.exp(-14 * t) * np.sin(p * ratio))
        s += 0.23 * np.sin(p * 2.006) * np.exp(-3 * t) + 0.22 * np.sin(p * ratio) * np.exp(-7 * t)
        s += 0.17 * np.sin(p * 0.996)
        s *= 1.2 * np.exp(-t * {"ice": 2.5, "star": 2.9, "water": 3.6, "musicbox": 4.1, "wood": 9}[kind])
        if kind == "wood":
            s *= 1.25
    elif kind in ("bamboo", "air"):
        a = 0.042 if kind == "bamboo" else 0.09
        p = phase(f, t, -0.0018, 0.00028)
        s = 0.8 * np.sin(p) + 0.29 * np.sin(2 * p) + 0.12 * np.sin(3 * p) + 0.16 * np.sin(p * 1.006)
        s *= 0.83 + 0.17 * np.cos(25 * t)
        if kind == "air":
            s += 0.38 * np.sin(p * 0.499) + 0.3 * np.sin(p * 0.501)
    elif kind == "bass":
        p = phase(f, t, 0.009)
        s = (
            np.sin(p)
            + 0.38 * np.sin(2 * p)
            + 0.2 * np.sin(3 * p + 0.15)
            + 0.12 * np.sin(4 * p) * np.exp(-10 * t)
        )
        s = np.tanh(1.45 * s) * np.exp(-1.25 * t)
        a = 0.004
        d = 0.029
    elif kind == "pad":
        d = 0.35
        a = 0.22
        s = (
            0.53 * np.sin(0.996 * p)
            + 0.5 * np.sin(p * 1.004)
            + 0.3 * np.sin(2 * p)
            + 0.11 * np.sin(3.006 * p)
        )
    else:
        raise ValueError(kind)
    return s * fade(t, a, d)


def score(n):
    """Render one 36-second score as floating point (samples, stereo channels)."""
    spec = THEMES[n]
    rng = np.random.default_rng(n + 318)
    drive = DRIVE[n - 31]
    total = DURATION * SR
    drums, body, melody, fx, stereo = [np.zeros(total) for _ in range(5)]
    pulse = np.ones(total)
    accent = np.ones(total)
    root = spec.root

    def put(bus, at, sound, gain, pan=0):
        i = round(at * SR)
        if i >= total:
            return
        if i < 0:
            sound = sound[-i:]
            i = 0
        end = min(total, i + len(sound))
        bus[i:end] += gain * sound[: end - i]
        if pan:
            stereo[i:end] += pan * gain * sound[: end - i]

    def dip(bus, at, amount, release):
        t = clock(release)
        start = round(at * SR)
        end = min(total, start + len(t))
        shape = (1 - t / release) ** 2 * np.minimum(1, t / 0.004)
        bus[start:end] = np.minimum(bus[start:end], 1 - amount * shape[: end - start])

    def play(bus, at, kind, note, length, gain, pan=0):
        put(bus, at, instrument(kind, note, length), gain, pan)

    def mist(t, low, high):
        # Smooth bandpass noise. Independent random seeds per theme and event.
        size = len(t)
        freq = np.fft.rfftfreq(size, 1 / SR)
        a = np.fft.rfft(rng.normal(size=size))
        a *= np.exp(-((freq / high) ** 2)) - (np.exp(-((freq / low) ** 2)))
        s = np.fft.irfft(a, n=size)
        return s / np.std(s)

    def kick(at, vol=1):
        t = clock(0.42)
        lo = frequency(root - 12) + 1.5
        p = TAU * (lo * t + 1.88 * (1 - np.exp(-45 * t)) + 1.52 * (1 - np.exp(-165 * t)))
        s = np.tanh(1.93 * np.sin(p) + 0.42 * np.sin(p * 2))
        s += 0.39 * np.sin(4 * p) * np.exp(-110 * t)
        put(drums, at, s * fade(t, 0.0006) * np.exp(-t * 10), vol * 0.89 * drive)
        dip(pulse, at, 0.69 * vol, 0.225)

    def snare(at, vol=1):
        t = clock(0.28)
        s = 0.93 * np.sin(TAU * ((156 + n) * t + 0.39 * (1 - np.exp(-91 * t)))) * np.exp(-26 * t)
        s += 0.52 * mist(t, 950, 9800) * np.exp(-17 * t)
        put(drums, at, s * fade(t, 0.00065), 0.48 * vol)
        for j in range(3):
            s = mist(t, 1200, 4800) * np.exp(-t * (22 if j == 2 else 136))
            put(drums, at + 0.006 + j * 0.012, s * fade(t, 0.001), 0.16 * vol, 0.5 - j * 0.5)

    def hat(at, vol=1, openhat=False):
        t = clock(0.21 if openhat else 0.083)
        s = mist(t, 5800, 13100) + 0.22 * np.sin(TAU * 9230 * t)
        put(
            drums,
            at,
            s * fade(t, 0.0008) * np.exp(-t * (24 if openhat else 69)),
            0.073 * vol,
            rng.uniform(-0.5, 0.5),
        )

    def clink(at, vol, f, pan=0):
        t = clock(0.38)
        s = np.sin(TAU * f * t) * np.exp(-13 * t)
        s += 0.65 * np.sin(TAU * f * 2.75 * t) * np.exp(-20 * t) + 0.4 * np.sin(
            TAU * f * 3.61 * t
        ) * np.exp(-19 * t)
        s += mist(t, 910, 9400) * np.exp(-146 * t)
        put(fx, at, s * fade(t, 0.0006), 0.22 * vol, pan)

    def sweep(at, length, vol, up=True, pan=0):
        t = clock(length)
        u = t / length
        env = u if up else (1 - u)
        s = mist(t, 260, 2600) * 0.6 + mist(t, 5700, 10400) * 0.28
        put(fx, at, s * env**1.4 * fade(t, 0.026, 0.02), vol, pan)

    def pad(at, chord, third, vol, length):
        for j, k in enumerate((0, third, 7, 12)):
            play(body, at + j * 0.017, "pad", root + chord + k, length, vol / 4, (-1) ** j * 0.29)

    def low(at, note, length, vol):
        while note < 30:
            note += 12
        while note > 40:
            note -= 12
        play(body, at, "bass", note, length, vol)

    def drumbar(at, b):
        # Slightly sparser downbeat then a syncopated back half.
        for j in spec.kick:
            if b == 9 and j >= 10:
                continue
            kick(at + j * 0.125, 1 if j in (0, 8) else 0.72 if j % 4 else 0.88)
        for j in (4, 12):
            if b == 9 and j == 12:
                continue
            snare(at + j * 0.125, 0.98 if j == 12 else 0.8)
        if b in (1, 3, 7):
            snare(at + 1.844, 0.33)
        for j in range(0, 16, 2):
            if b == 9 and j >= 12:
                continue
            hat(
                at + 0.125 * j + (spec.swing if j % 4 else 0),
                0.9 if j % 4 else 0.52,
                j in (6, 14) and b % 2 == 0,
            )
        if b in (3, 7, 8):
            for k in range(4):
                hat(at + 1.75 + k * 0.0625, 0.72 + 0.06 * k)

    def phrase(at, b, version=0):
        # Alternate lead lines with instrument answers across 4-bar phrases.
        motif = spec.hook[b % 4]
        solo = spec.answer if version == 1 else spec.lead
        layer = spec.lead if version == 1 else spec.answer
        harmony = spec.chords[b % 4]
        third = (
            4
            if harmony in (-4, 3, -7, -2)
            or (n in (33, 34, 38) and harmony != -3)
            or (n == 35 and harmony == -5)
            else 3
        )
        pad(at, harmony, third, 0.25 if n not in (34, 38, 39) else 0.34, 2.35)
        for k, (j, key, steps) in enumerate(motif):
            atnote = at + j * 0.125 + (spec.swing if j % 4 in (2, 3) else 0)
            vol = (0.29 if n in (31, 32, 35, 36, 39) else 0.304) * (1 if j % 4 == 0 else 0.86)
            length = steps * 0.112
            if version == 1:
                # Echo-a-response bridge heard in the second pair of attempts.
                if k == len(motif) - 1:
                    key = key - 12 if key > 14 else key
                length *= 0.85
            if version == 3 and b % 4 == 1 and j >= 12:
                continue
            play(melody, atnote, solo, root + key, length, vol, 0.055)
            if version >= 2 or (j % 4 == 0 and steps >= 3):
                answer_octave = -12 if n in (31, 32, 35, 36, 37, 39) else 12
                play(
                    melody, atnote + 0.012, layer, root + key + answer_octave, length * 0.92, 0.105, -0.17
                )

        # Bass avoids overlapping kick transients by a few milliseconds.
        r = root + harmony
        groove = [(0, r, 4), (6, r, 2), (8, r + 7, 3), (12, r, 3)]
        if n in (32, 37):
            groove = [(0, r, 3), (3, r + 12, 2), (7, r, 2), (10, r + 7, 2), (13, r, 2)]
        if n in (34, 39):
            groove = [(0, r, 6), (7, r + 12, 1), (8, r, 4), (13, r + 7, 3)]
        if n in (35, 36):
            groove = [(0, r, 5), (7, r + 7, 1), (8, r + 7, 4), (13, r, 2)]
        for j, note, steps in groove:
            low(at + 0.125 * j + 0.023, note - 12, 0.115 * steps, 0.46 * drive)
        if n in (31, 32, 35, 36):
            for j in (2, 6, 10, 14):
                for offset in (0, third, 7):
                    play(
                        body,
                        at + 0.125 * j + spec.swing,
                        "wood" if n == 36 else "chip" if n == 32 else "reed",
                        r + offset,
                        0.087,
                        0.047,
                        -0.35,
                    )
        if n in (33, 34, 37, 38, 39):
            for j, k in enumerate((0, 7, 12, third, 7, 12, 19, 7)):
                play(
                    body,
                    at + 0.25 * j,
                    "star" if n in (34, 39) else "wood" if n == 38 else spec.lead,
                    r + k,
                    0.18,
                    0.081 if n != 37 else 0.054,
                    (-1) ** j * 0.34,
                )
        if n == 35:
            for j in range(8):
                clink(at + 0.25 * j, 0.19, 1270 if j % 2 else 870, 0.22 * (-1) ** j)

    # Seven-second cold open. The later hook is foreshadowed in half-time.
    for k in range(3):
        at = 2 * k
        harmony = spec.chords[k]
        pad(at, harmony, 4 if harmony in (-4, 3, -2, -7) or n in (33, 34, 38) else 3, 0.36, 2.55)
        low(at + 0.04, root + harmony - 12, 1.5, 0.34)
        for j, (_, key, steps) in enumerate(spec.hook[k][:3]):
            play(
                melody,
                at + (0, 0.76, 1.47)[j],
                spec.lead,
                root + key - 12,
                (0.68, 0.45, 0.24)[j],
                0.29 - j * 0.05,
                0.1,
            )
            if not j:
                play(melody, at + 0.036, spec.answer, root + key, 0.64, 0.13, -0.13)
        if k == 0:
            kick(at, 0.64)
        elif k == 2:
            kick(at, 0.54)
            for j in range(4):
                hat(at + j * 0.5, 0.66)
    sweep(5.65, 1.35, 0.16)
    for j in range(8):
        snare(6 + j * 0.125, 0.23 + 0.068 * j)
    for at in (7, 15, 23, 30):
        sweep(at, 0.81, 0.16, False, 0.27)
    # 120 bpm phrase blocks with alternate melody and drum voicings.
    for b in range(10):
        at = 7 + 2 * b
        drumbar(at, b)
        phrase(at, b, 1 if b in (4, 5, 6) else 2 if b >= 7 else 0)
    # A final mechanical flourish followed by the long look to the sky.
    kick(27)
    low(27, root - 12, 0.78, 0.46)
    play(melody, 27, spec.lead, root + 12, 0.68, 0.33)
    sweep(27.05, 0.83, 0.17, False, -0.25)
    for i in range(3):
        play(melody, 28.13 + i * 0.48, "ice", root + [19, 24, 26][i], 0.6, 0.136, 0.26 * (-1) ** i)
    sweep(28.85, 1.15, 0.163)
    for j in range(3):
        kick(29.47 + j * 0.182, 0.36 + j * 0.13)
    for b in range(2):
        at = 30 + 2 * b
        drumbar(at, b)
        phrase(at, b, 3)
    kick(34, 0.85)
    play(melody, 33.51, spec.answer, root + 19, 0.29, 0.158)
    play(melody, 33.82, spec.lead, root + 21, 0.24, 0.21)
    play(melody, 34.06, spec.lead, root + 22, 0.34, 0.22)
    play(melody, 34.50, spec.lead, root + 24, 1.13, 0.31)
    play(melody, 34.51, spec.answer, root + 12, 1.18, 0.18)
    pad(34.28, 0, 4 if n in (33, 34, 38) else 3, 0.51, 1.7)
    low(34.51, root - 12, 1.1, 0.45)
    for i, k in enumerate((12, 19, 24, 31, 36)):
        play(fx, 34.5 + i * 0.064, "star", root + k, 0.74, 0.16, -0.37 + 0.18 * i)

    # Ornament the traditional melodies with rapid grace notes and delayed
    # string doubling. All ornaments land before the next downbeat.
    if n in (33, 38):
        for at in (6.75, 14.75, 22.75, 29.75, 33.75):
            for i, k in enumerate((7, 9, 12, 14)):
                play(melody, at + i * 0.054, "zither", root + 12 + k, 0.17, 0.107, -0.43 + i * 0.18)
    if n == 35:
        for at in (4.62, 11.55, 18.61, 28.25):
            play(fx, at, "reed", root + 12, 0.32, 0.105, -0.22)
            play(fx, at + 0.072, "bamboo", root + 19, 0.28, 0.09, 0.23)
    if n == 39:
        for at in (7, 11, 15, 19, 23, 30):
            for i, k in enumerate((0, 7, 12, 0, 7, 12, 0, 7)):
                play(
                    body,
                    at + 0.25 * i,
                    "cinema",
                    root + spec.chords[int((at - 7) // 2) % 4] + k,
                    0.109,
                    0.13,
                    0.2 * (-1) ** i,
                )
    # Flight gestures. Each vehicle has its own transient and sustained sound.
    for j, at in enumerate(LIFTS):
        span = (0.95, 0.94, 1.94, 2.9, 2.95, 4.41)[j]
        amp = (0.72, 0.8, 0.84, 0.92, 1, 1.2)[j]
        dip(accent, at, 0.26, 0.25)
        t = clock(span)
        u = t / span
        if n in (31, 32, 35, 36, 39):
            rumble = mist(t, 35, 330)
            rush = mist(t, 275, 2400)
            phase_rpm = TAU * (26 * t + 12 * t * t / span)
            if n == 31:
                tone = 0.88 * rumble + 0.64 * rush
                tone *= 0.92 + 0.08 * np.sin(phase_rpm)
            elif n == 32:
                rotor = phase_rpm * 2.8
                tone = (
                    0.49 * rumble
                    + 0.2 * rush
                    + 0.71 * np.sin(rotor)
                    + 0.48 * np.sin(5 * rotor + 0.2 * np.sin(rotor))
                )
                tone += 0.42 * np.sin(rotor * 7.095)
            elif n == 35:
                tone = rumble * 0.65 + (0.6 + 0.5 * np.sin(phase_rpm * 0.35)) * rush * 0.53
                clink(at - 0.09, 0.87, 487, 0.42)
            elif n == 36:
                tone = (
                    rumble * 0.57
                    + 0.51 * rush
                    + 0.63 * np.sin(phase_rpm * 2)
                    + 0.41 * np.sin(phase_rpm * 4.01)
                )
                tone *= 0.61 + 0.39 * np.cos(phase_rpm)
            else:
                tone = 0.64 * rumble + (0.5 + 0.5 * np.cos(phase_rpm * 0.175)) ** 3 * rush
                play(fx, at, "cinema", root + 7, 0.4, 0.17)
                play(fx, at, "cinema", root + 12, 0.38, 0.09)
            put(fx, at, tone * (0.48 + 0.52 * (1 - u)) * fade(t, 0.038, 0.08), 0.149 * amp, -0.08)
        else:
            # Flare, gale, water plume and leafy wind.
            tone = mist(t, 310, 4200) * 0.42 + mist(t, 70, 790) * 0.77
            tone *= np.sin(np.pi * (0.08 + 0.83 * u)) ** 0.8
            put(fx, at, tone * fade(t, 0.012, 0.024), 0.111 * amp, -0.11)
            for k in range(6 + j * 2):
                tr = at + rng.uniform(0.02, span)
                f0 = frequency(root + 24 + rng.choice((0, 2, 7, 9, 12)))
                tt = clock(0.16)
                if n == 37:
                    grain = np.sin(TAU * f0 * (tt - 0.009 * (1 - np.exp(-65 * tt))))
                    put(fx, tr, grain * np.exp(-23 * tt) * fade(tt, 0.004), 0.16, rng.uniform(-0.6, 0.6))
                elif n == 38:
                    grain = mist(tt, 970, 6700) * np.sin(84 * tt) * np.exp(-27 * tt)
                    put(fx, tr, grain * fade(tt, 0.003), 0.091, rng.uniform(-0.6, 0.6))
                else:
                    put(
                        fx,
                        tr,
                        np.sin(TAU * f0 * tt) * fade(tt, 0.007) * np.exp(-25 * tt),
                        0.062,
                        rng.uniform(-0.4, 0.4),
                    )
        # Abrupt ignition and short pitch glissando cued to the first movement.
        t = clock(0.31)
        f0 = 76 + (n - 31) * 18
        whoop = np.sin(TAU * f0 * (t + 3.5 * t * t)) + 0.47 * np.sin(TAU * f0 * 2.011 * (t + 3.5 * t * t))
        put(
            fx,
            at,
            whoop * np.exp(-9 * t) * fade(t, 0.009),
            (0.083 if n in (33, 34, 37, 38) else 0.175) * amp,
            -0.14,
        )
        sweep(at, 0.4, (0.115 if n in (33, 34, 37, 38) else 0.216) * amp, False, -0.21)
        if j == 5:
            sweep(at + 1.3, 3.16, 0.168)

    for j, at in enumerate(HITS):
        strength = (0.97, 1.22, 1.0, 1.07, 1.14)[j]
        dip(accent, at, 0.7, 0.46)
        t = clock(1.08)
        blast = (
            0.61 * mist(t, 35, 186) * np.exp(-5 * t)
            + 0.33 * mist(t, 250, 1130) * np.exp(-9 * t)
            + 0.47 * mist(t, 1400, 8500) * np.exp(-26 * t)
        )
        impact = np.sin(TAU * (45 * t + 2.15 * (1 - np.exp(-43 * t)))) * np.exp(-8 * t)
        put(
            fx,
            at,
            (blast + impact) * fade(t, 0.0011),
            (0.62 if n in (33, 34, 37, 38) else 0.754) * strength,
            -0.11,
        )
        for k in range(11):
            t = clock(0.055)
            spark = mist(t, 2500, 10100) * np.exp(-t * 167)
            put(fx, at + rng.uniform(0.05, 0.56), spark * fade(t, 0.0004), 0.14, rng.uniform(-0.65, 0.65))
        for k in range(3):
            tt = at + 0.09 + k * 0.103
            if n in (31, 32, 35, 36, 39):
                clink(tt, 0.84 - 0.12 * k, rng.uniform(300, 1300), 0.34 - 0.31 * k)
            else:
                play(
                    fx,
                    tt,
                    "wood" if n == 38 else "ice",
                    root + (17, 14, 7)[k],
                    0.22,
                    0.17,
                    0.31 - k * 0.3,
                )
        if j == 1:
            t = clock(0.56)
            s = np.sin(TAU * frequency(root + 36) * t)
            put(fx, at + 0.09, s * np.exp(-6 * t) * fade(t, 0.024), 0.075)

    # Assembly / punch-in cuts / last countdown.
    for j, at in enumerate(
        (
            0.71,
            1.25,
            1.79,
            4.13,
            4.59,
            7.52,
            11.02,
            11.53,
            12.05,
            16.61,
            17,
            17.32,
            17.71,
            18,
            18.26,
            18.63,
            19,
            23.59,
            24,
            24.47,
            24.79,
            25.22,
            25.49,
            25.77,
            26.02,
            26.51,
            27,
        )
    ):
        vol = 0.73 if at < 16 else 1.06
        if n in (33, 34, 37, 38):
            play(fx, at, "wood", root + (12, 19, 17, 7)[j % 4], 0.13, 0.37 * vol, 0.2 * (-1) ** j)
        else:
            clink(at, vol, rng.uniform(480, 945), 0.26 * (-1) ** j)
        t = clock(0.13)
        hit = (
            np.sin(TAU * (106 * t + 0.44 * (1 - np.exp(-81 * t)))) + 0.66 * mist(t, 180, 1200)
        ) * np.exp(-32 * t)
        put(fx, at, hit * fade(t, 0.0006), 0.37 * vol, -0.08)
    clink(28.07, 0.69, 1340, 0.1)
    clink(29.01, 0.84, 1650, -0.1)

    # Space: center the bottom end, keep the melody and Foley spread and distinct.
    wet = melody + 0.42 * fx + 0.24 * body
    center = (body * pulse + melody) * accent + drums + fx
    sides = np.zeros((total, 2))
    for ch, direction in enumerate((1, -1)):
        mix = center + direction * stereo
        for delay, wet_level in (
            (0.029, 0.063),
            (0.045, 0.052),
            (0.061, 0.061),
            (0.093, 0.045),
            (0.135, 0.048),
            (0.187, 0.041),
            (0.25, 0.071),
            (0.375, 0.082),
            (0.5, 0.048),
            (0.75, 0.029),
        ):
            k = round((delay + 0.007 * ch) * SR)
            mix[k:] += wet[:-k] * wet_level
        sides[:, ch] = mix
    # Slow program-level gain, gentle saturation for the fast transients, and
    # -2.05 dBFS ceiling. Leave headroom for subsequent AAC conversion.
    rms = np.sqrt(np.mean(sides**2))
    sides = 0.79 * np.tanh(sides * (0.235 / rms))
    sides[:440] *= np.linspace(0, 1, 440)[:, None]
    sides[-13230:] *= np.linspace(1, 0, 13230)[:, None]
    return sides


def write(directory, n):
    a = score(n)
    assert a.shape == (SR * DURATION, 2) and np.isfinite(a).all()
    out = directory / f"{n:02}.wav"
    tmp = out.with_suffix(".tmp.wav")
    with wave.open(str(tmp), "wb") as f:
        f.setparams((2, 2, SR, 0, "NONE", "NONE"))
        f.writeframes(np.round(a * 32767).astype("<i2").tobytes())
    tmp.replace(out)
    print(
        n,
        "peak dBFS",
        round(20 * np.log10(np.max(np.abs(a))), 2),
        "rms dBFS",
        round(20 * np.log10(np.sqrt(np.mean(a * a))), 2),
        flush=True,
    )
    instrument.cache_clear()
    clock.cache_clear()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("output_dir", type=Path)
    p.add_argument("ids", type=int, nargs="*")
    args = p.parse_args()
    if any(n not in THEMES for n in args.ids):
        p.error("IDs must be 31 to 39.")
    args.output_dir.mkdir(exist_ok=True, parents=True)
    for number in args.ids or THEMES:
        write(args.output_dir, number)
