"""Recreate the original instrumental score and procedurally synthesized effects."""

import re
import subprocess
import wave
from importlib import import_module
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from foley import SR, N, db


def volume(key):
    if not 40 <= key <= 59:
        raise ValueError("Choose a style from 40 through 59")
    if key < 45:
        return "vol1", key - 39
    if key < 50:
        return "vol2", key - 44
    return "vol3", key - 49


def measure(y):
    args = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-hide_banner",
        "-loglevel",
        "info",
        "-f",
        "f32le",
        "-ar",
        str(SR),
        "-ac",
        "2",
        "-i",
        "-",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(
        args, input=y.astype("<f4").tobytes(), stderr=subprocess.PIPE, check=True
    ).stderr.decode("utf-8", "replace")
    loud = float(re.findall(r"I:\s*([-0-9.]+) LUFS", log)[-1])
    peak = float(re.findall(r"Peak:\s*([-0-9.]+) dBFS", log)[-1])
    return loud, peak


def generate_score(key: int, path: Path):
    """Write exactly five seconds of stereo PCM, with headroom for the video mix."""
    book, style = volume(key)
    x = import_module(book + ".sound").tone_mix(style)
    if x.shape != (N, 2) or not np.all(np.isfinite(x)):
        raise ValueError(f"Invalid audio shape or samples for {key}")
    gain = db(-16 - measure(x)[0])
    ceiling = 0.63
    for _ in range(6):
        y = ceiling * np.tanh(x * gain / ceiling)
        samples = np.rint(y * 32767).astype("<i2")
        loud, peak = measure(samples / 32768.0)
        if abs(loud + 16) <= 0.10 and peak <= -3.4:
            break
        if peak > -3.4:
            ceiling *= 0.935
        gain *= db(-16 - loud)
    else:
        raise ValueError(f"Unexpected mix for {key}: {loud} LUFS / {peak} dBTP")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.wav")
    with wave.open(str(tmp), "wb") as w:
        w.setparams((2, 2, SR, N, "NONE", ""))
        w.writeframes(samples.tobytes())
    tmp.replace(path)
    print(f"{key}  {loud:.1f} LUFS / {peak:.1f} dBTP  {path}", flush=True)
