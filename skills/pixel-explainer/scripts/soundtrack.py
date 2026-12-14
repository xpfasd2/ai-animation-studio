"""Original mono chip-bossa score and procedural spot effects, no sample files."""

from functools import lru_cache
import math

import numpy as np


# G major. Bass, upper voicing, lead entries (sixteenth, note, length).
_CHART = [
    (43, (59, 62, 64, 69), [(0, 71, 2), (3, 74, 2), (6, 76, 3), (11, 74, 2)]),
    (47, (57, 62, 66, 71), [(2, 71, 4), (10, 69, 1), (12, 71, 2)]),
    (45, (55, 60, 64, 71), [(0, 72, 3), (6, 71, 2), (9, 69, 3)]),
    (38, (54, 60, 64, 71), [(3, 66, 2), (6, 69, 3), (14, 71, 1)]),
    (48, (55, 59, 62, 64), [(0, 79, 3), (6, 76, 2)]),
    (47, (57, 62, 66, 71), [(2, 74, 2), (5, 71, 4)]),
    (45, (55, 60, 64, 71), [(6, 69, 2), (9, 72, 2), (12, 76, 2)]),
    (38, (54, 60, 64, 69), [(0, 74, 5), (14, 69, 1)]),
    (43, (59, 62, 64, 69), [(0, 71, 2), (3, 74, 2), (6, 76, 3), (11, 74, 2)]),
    (48, (55, 59, 62, 64), [(0, 79, 4), (7, 76, 2), (10, 74, 2), (13, 72, 2)]),
    (38, (54, 60, 64, 71), [(0, 71, 2), (3, 69, 3), (10, 66, 2), (13, 69, 2)]),
    (43, (55, 59, 62, 64), [(0, 67, 5), (3, 71, 3), (5, 74, 3), (8, 79, 6)]),
]


def compose(duration: float, cues: list[tuple[float, str]], sr: int = 44100) -> np.ndarray:
    """Render a score fitted to duration in seconds. Cues start at their time in seconds.

    Available effects are drop, zoom, sparkle, pop and chill. Returns float32 at
    about -17 dBFS RMS. Attenuate for mixing with a voice recording.
    """
    if not math.isfinite(duration) or duration < 0 or sr < 8000:
        raise ValueError("Expected nonnegative duration and a sample rate of at least 8000 Hz.")
    dest = np.zeros(round(duration * sr), np.float32)
    if not dest.size:
        return dest
    rng = np.random.default_rng(506)
    tau = 2 * np.pi

    def time(length):
        return np.arange(round(length * sr)) / sr

    def add(at, signal, gain=1.0):
        i = round(sr * at)
        left, right = max(0, i), min(len(dest), i + len(signal))
        if right > left:
            dest[left:right] += gain * signal[left - i : right - i]

    def window(t, attack=0.004, release=0.025):
        return np.minimum(t / attack, 1) * np.minimum((t[-1] - t) / release, 1)

    @lru_cache(maxsize=128)
    def note(role, key, length):
        t = time(length)
        p = tau * 440 * 2 ** ((key - 69) / 12) * t
        if role == "bass":
            phase = p + 0.24 * (1 - np.exp(-75 * t))
            osc = np.sin(phase) + 0.35 * np.sin(2 * phase) + 0.16 * np.sin(3 * phase)
            return osc * window(t, 0.007, 0.068) * np.exp(-t * 2.4)
        if role == "keys":
            # Mellow electric keys with a short FM strike.
            osc = np.sin(p + 0.53 * np.exp(-17 * t) * np.sin(2 * p)) + 0.22 * np.sin(p * 1.004)
            return osc * window(t, 0.011, 0.085) * np.exp(-t * 4.4)
        # Rounded chip pulse, with less harmonic energy as the note rings out.
        p += 0.045 * np.sin(tau * 5.1 * t)
        pulse = 0.26 * np.sin(3 * p) + 0.12 * np.sin(5 * p) + 0.065 * np.sin(7 * p)
        osc = np.sin(p) + pulse * np.exp(-t * 7) + 0.18 * np.sin(2.005 * p) * np.exp(-t * 16)
        return osc * window(t, 0.005, 0.045) * np.exp(-t * 4.6)

    t = time(0.27)
    kick = window(t, 0.002) * np.sin(tau * (54 * t + 1.7 * (1 - np.exp(-65 * t)))) * np.exp(-19 * t)
    t = time(0.15)
    rim = (
        window(t, 0.001)
        * (np.sin(tau * 475 * t) + 0.43 * np.sin(tau * 815 * t) + 0.31 * rng.normal(size=len(t)))
        * np.exp(-49 * t)
    )
    bars = max(1, round(duration / 2.5))
    # Land the cadence on the final bar, even for edits of other lengths.
    unit = max(1.9, duration / bars) / 16
    for bar in range(bars):
        end = bar == bars - 1 and bars > 1
        idx = 11 if end else 10 if bar == bars - 2 and bars > 2 else bar % 12
        root, chord, tune = _CHART[idx]
        start = bar * unit * 16

        def pos(tick):
            return start + (tick + 0.09 * (tick % 2)) * unit

        for tick, interval, length, gain in [
            (0, 0, 5, 0.26),
            (6, 7, 2, 0.165),
            (8, 0, 4, 0.22),
            (14, 7, 2, 0.145),
        ]:
            if end and tick:
                break
            add(pos(tick), note("bass", root + interval, (9 if end else length) * unit), gain)
            if tick in (0, 8):
                add(pos(tick), kick, 0.23)
        stabs = (
            [(0, 10, 0.089)]
            if end
            else (
                [(0, 5, 0.079), (6, 3, 0.061), (11, 4, 0.066)]
                if bar % 2 == 0
                else [(0, 4, 0.077), (5, 3, 0.054), (10, 5, 0.069)]
            )
        )
        for tick, length, gain in stabs:
            for i, key in enumerate(chord):
                add(pos(tick) + 0.009 * i, note("keys", key, length * unit), gain)
        for tick, key, length in tune:
            sound = note("lead", key, (length + 0.45) * unit)
            gain = 0.108 if idx in (4, 5, 6, 7) else 0.135
            add(pos(tick), sound, gain)
            add(pos(tick) + unit * 3, sound, gain * 0.17)
            add(pos(tick) + unit * 6, sound, gain * 0.048)
        if not end:
            for tick in (4, 12):
                add(pos(tick) + 0.009, rim, 0.103)
            if bar % 4 == 3:
                add(pos(15), rim, 0.05)
            for tick in range(0, 16, 2):
                t = time(0.098)
                shake = np.diff(rng.normal(size=len(t) + 1)) * window(t, 0.005) * np.exp(-38 * t)
                add(pos(tick) + rng.uniform(0, 0.007), shake, 0.011 if tick % 4 == 0 else 0.022)

    def breeze(t, pitch):
        # Narrow-band wind from detuned sweeps, without a white-noise hiss.
        phase = tau * np.cumsum(pitch) / sr
        return sum(
            np.sin(phase * f + rng.uniform(0, tau)) for f in rng.uniform(0.57, 1.5, 28)
        ) / math.sqrt(14)

    for at, kind in cues:
        if not 0 <= at < duration:
            continue
        if kind in ("drop", "pop"):
            f = rng.uniform(0.92, 1.08)
            t = time(0.23)
            if kind == "drop":
                p = tau * f * (1350 * t - 29 * (1 - np.exp(-32 * t)))
                add(at + 0.055, np.sin(p * 0.75) * window(t, 0.003) * np.exp(-32 * t), 0.145)
            else:
                p = tau * f * (240 * t + 9.5 * (1 - np.exp(-58 * t)))
            add(at, window(t, 0.002) * (np.sin(p) + 0.15 * np.sin(2 * p)) * np.exp(-26 * t), 0.46)
        elif kind == "zoom":
            t = time(0.56)
            gust = breeze(t, 120 + 1150 * t * t)
            add(at, gust * np.sin(np.pi * t / 0.56) ** 2, 0.13)
        elif kind in ("sparkle", "chill"):
            cold = kind == "chill"
            if cold:
                t = time(0.88)
                add(at, breeze(t, 1700 - 1300 * t) * np.sin(np.pi * t / 0.88) ** 2, 0.057)
            notes = [95, 90, 88, 86] if cold else [79, 83, 86, 91]
            for j, key in enumerate(notes):
                t = time(0.57)
                p = tau * 440 * 2 ** ((key - 69) / 12) * t
                chime = (np.sin(p) + 0.2 * np.sin(2.01 * p)) * window(t, 0.002) * np.exp(-8.5 * t)
                add(at + 0.071 * j, chime, 0.118 if cold else 0.174)
                add(at + 0.071 * j + 0.227, chime, 0.034)
        else:
            raise ValueError(f"Unknown cue {kind!r}")

    fade = min(round(sr * 0.35), len(dest) // 3)
    if fade:
        dest[-fade:] *= np.linspace(1, 0, fade)
    rms = np.sqrt(np.mean(dest**2))
    dest *= 0.144 / max(rms, 0.05)
    return 0.845 * np.tanh(dest / 0.845)
