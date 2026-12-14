"""Instruments shared by the three books. The Foley is synthesized entirely in memory."""

import numpy as np

SR = 48000
N = 5 * SR
TAU = 2 * np.pi


def db(v):
    return 10 ** (v / 20)


def frames(t):
    return int(round(t * SR))


def time(t):
    return np.arange(frames(t)) / SR


def level(x):
    return np.sqrt(np.mean(x**2) + 1e-15)


def band(x, lo=32, hi=22000):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = 1 / np.sqrt((1 + (lo / (f + 0.01)) ** 6) * (1 + (f / hi) ** 6))
    spectrum = np.fft.rfft(x, axis=0) * gain.reshape((-1,) + (1,) * (x.ndim - 1))
    return np.fft.irfft(spectrum, axis=0, n=len(x))


def fade(n, attack, release):
    u = np.arange(n)
    y = np.minimum(1, np.minimum(u / max(1, frames(attack)), u[::-1] / max(1, frames(release))))
    return np.sin(np.pi / 2 * y) ** 2


def effect(cue, offset, duration, rate, scene):
    """Use the scene's local clock to excite oscillators and noise filters."""
    rng = np.random.default_rng([scene, frames(offset), frames(duration)])
    t = time(duration)
    u = t / duration
    v = t * rate
    clock = v + offset

    def sin(hz):
        return np.sin(TAU * hz * v)

    def hiss(low, high):
        filtered = band(rng.standard_normal(len(t)), low * rate, high * rate)
        return filtered / level(filtered)

    def shimmer(frequency):
        return np.sin(TAU * np.cumsum(frequency) / SR)

    def accent(centre, width):
        return np.exp(-np.square((u - centre) / width))

    if cue == "train":
        beats = np.mod(clock * 3.6, 1.0)
        steam = (0.25 + 1.2 * np.exp(-beats * 5.1)) * hiss(310, 4600)
        piston = np.sin(TAU * (84 * clock + np.sin(clock * 22) * 0.10))
        body = hiss(46, 252) + 0.28 * piston + 0.16 * sin(151)
        y = 0.74 * body + steam * (0.7 + 0.36 * accent(0.48, 0.24))
    elif cue in ("swing", "pullback", "burner"):
        base = {"swing": 140, "pullback": 50, "burner": 72}[cue]
        wind = hiss(base, base * 5)
        gust = hiss(480, 3800) * (0.52 if cue == "swing" else 0.24)
        y = wind * (0.28 + 0.91 * accent(0.56, 0.26)) + gust * accent(0.43, 0.21)
        if cue == "burner":
            y += 0.48 * hiss(51, 198) * (0.83 + 0.14 * sin(19) + 0.17 * sin(29))
    elif cue in ("latch", "knock", "tick", "ratchet", "windup"):
        repeat = {"tick": 2.0, "ratchet": 16.0, "windup": 13.0}.get(cue)
        if repeat:
            phase = v * repeat * (1 + 0.27 * u if cue == "windup" else 1)
            q = np.mod(phase, 1) / repeat
            height = 1 - 0.21 * np.mod(np.floor(phase), 2)
        else:
            q = np.maximum(0, v - 0.031)
            height = v > 0.031
        base = {"latch": 609, "knock": 232, "tick": 1382, "ratchet": 881, "windup": 721}[cue]
        tone = np.sin(TAU * q * base) + 0.46 * np.sin(TAU * q * base * 2.38)
        decay = 42 if cue == "knock" else 78
        y = height * (tone * np.exp(-q * decay) + 0.52 * hiss(560, 8900) * np.exp(-q * 186))
        y += 0.011 * hiss(148, 590)
    elif cue in ("fabric", "page", "paper"):
        y = hiss(410, 7300) * (0.13 + 0.91 * accent(0.33, 0.16) + 0.64 * accent(0.63, 0.15))
        if cue == "fabric":
            y += hiss(132, 944) * accent(0.55, 0.30)
        else:
            y += 0.45 * hiss(217, 1100) * accent(0.57, 0.14)
            y *= 1 + 0.22 * sin(42) + 0.22 * sin(85)
    elif cue == "wood":
        squeal = shimmer(rate * (277 - 77 * u + 13 * sin(5)))
        y = 0.38 * hiss(190, 960) + (squeal + 0.42 * squeal**3) * (0.8 + 0.16 * sin(26))
    elif cue == "fire":
        y = 0.25 * hiss(92, 430) + 0.11 * hiss(550, 3960)
        # Individual embers are independent of the continuous flame bed.
        for n in rng.integers(0, len(t), size=int(38 * duration)):
            k = min(len(t) - n, frames(0.036))
            y[n : n + k] += rng.uniform(0.4, 2.0) * rng.normal(size=k) * np.exp(-np.arange(k) / 313)
    elif cue == "birds":
        y = 0.028 * hiss(1570, 3770)
        for start in np.arange(0.048, duration, 0.84):
            for delay in (0, 0.13, 0.259):
                q = (t - start - delay) * rate
                pitch = rng.uniform(2480, 3640)
                trill = np.sin(TAU * (pitch * q + 4632 * q * q))
                y += trill * np.exp(-(((q - 0.066) / 0.033) ** 2))
    elif cue in ("surf", "splash", "forest", "mountain"):
        slow = 0.6 + 0.24 * np.sin(2.09 * clock) + 0.15 * np.sin(3.17 * clock + 1)
        if cue in ("surf", "splash"):
            weight = 0.4 + 0.6 * accent(0.27, 0.31) if cue == "splash" else slow
            y = weight * (hiss(35, 451) + weight * 0.39 * hiss(520, 5360))
        else:
            y = (0.45 + slow) * hiss(67, 305) + 0.35 * slow * hiss(345, 1990)
            if cue == "forest":
                y += 0.37 * hiss(1954, 6900) * (0.56 + 0.39 * sin(2.16))
            else:
                y += 0.13 * shimmer((332 + 19 * slow) * rate)
    else:
        raise ValueError(f"Unknown sound cue {cue}")
    return y
