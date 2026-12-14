"""Optional local Kokoro v1.0 backend. Model files are supplied by the user."""

from pathlib import Path
import os, re, wave
import numpy as np
from functools import lru_cache


@lru_cache(1)
def engine(directory):
    import sherpa_onnx as so

    d = Path(directory).expanduser().resolve()

    def part(name):
        f = d / name
        if not f.exists():
            raise FileNotFoundError(f"Missing Kokoro component {f}")
        return str(f)

    model = so.OfflineTtsKokoroModelConfig(
        model=part("model.onnx"),
        voices=part("voices.bin"),
        tokens=part("tokens.txt"),
        lexicon=str(Path(__file__).with_name("words.txt").resolve())
        + ","
        + part("lexicon-us-en.txt")
        + ","
        + part("lexicon-zh.txt"),
    )
    conf = so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=model, num_threads=3))
    if not conf.validate():
        raise ValueError("Check PIXEL_KOKORO and the Kokoro 1.0 files.")
    return so.OfflineTts(conf)


@lru_cache(1)
def english_words(root):
    words = set()
    for f in (Path(root).expanduser() / "lexicon-us-en.txt", Path(__file__).with_name("words.txt")):
        with f.open(encoding="utf-8-sig") as lex:
            words.update(row.split()[0].lower() for row in lex if row.strip())
    return words


def speak(pending, plan):
    root = os.getenv("PIXEL_KOKORO")
    if not root:
        raise ValueError("Set PIXEL_KOKORO to the extracted kokoro-multi-lang-v1_0 directory.")
    tts = engine(root)
    en = plan.get("voice", "").startswith("en")
    sid = int(plan.get("speaker", 3 if en else 47))
    for text, path in pending:
        line = plan.get("pronunciation", {}).get(text, text)
        if en:
            # Use a weak article before consonants. Distinguish the noun from the auxiliary.
            line = re.sub(r"\bthe (?=[bcdfghjklmnpqrstvwxyz])", "thuhdemo ", line, flags=re.I)
            if plan.get("soda"):
                line = re.sub(r"\bcan\b(?!\x27)", "tindemo", line, flags=re.I)
            line = line.replace("’", "'")
            missing = set(re.findall(r"[a-z]+(?:'[a-z]+)*", line.lower())) - english_words(root)
            if missing:
                raise ValueError(
                    f"Kokoro would skip these words: {sorted(missing)}. Add phonemes to scripts/words.txt, supply pronunciation in the plan, or use recordings."
                )
        out = tts.generate(line, sid=sid, speed=float(plan.get("speed", 1.04)))
        a = np.array(out.samples, dtype=np.float32)
        if len(a) < 500 or np.max(np.abs(a)) < 0.0005:
            raise ValueError(f"Empty voice for {text}")
        tmp = path.with_suffix(".part")
        with wave.open(str(tmp), "wb") as w:
            w.setparams((1, 2, out.sample_rate, 0, "NONE", "NONE"))
            w.writeframes(np.round(np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
        tmp.replace(path)


def cues(path):
    def sec(ts):
        h, m, s, ms = map(int, re.split(r"[:,]", ts))
        return h * 3600 + m * 60 + s + ms * 0.001

    for block in path.read_text(encoding="utf-8-sig").strip().split("\n\n"):
        _, times, *lines = block.splitlines()
        a, b = map(sec, times.split(" --> "))
        yield a, b, " ".join(lines)


def align(srt, target, lang, temp, sid=None):
    from voice import SR, ff, clip

    speaker = sid if sid is not None else (3 if lang == "en" else 47)
    events = list(cues(srt))
    temp.mkdir(parents=True, exist_ok=True)
    pending = [(t, temp / f"{lang}-{speaker}-{i}.wav") for i, (_, _, t) in enumerate(events)]
    speak(pending, dict(voice=lang, speaker=speaker, soda=True))
    a = np.zeros(round(SR * 30))
    for (start, stop, text), (_, f) in zip(events, pending):
        raw = clip(f)
        room = stop - start - 0.10
        speed = max(0.91, len(raw) / (SR * room))
        print(lang, text, round(speed, 2), flush=True)
        x = np.frombuffer(
            ff(
                "-f",
                "f32le",
                "-ar",
                SR,
                "-ac",
                1,
                "-i",
                "-",
                "-af",
                f"atempo={speed:.6f}",
                "-f",
                "f32le",
                "-",
                data=raw.tobytes(),
            ),
            "<f4",
        )
        i = round((start + min(0.12, (stop - start - len(x) / SR) * 0.5)) * SR)
        if i + len(x) > round(stop * SR):
            raise RuntimeError(text)
        a[i : i + len(x)] = x * min(0.139 / np.sqrt(np.mean(x * x)), 0.86 / np.abs(x).max())
    with wave.open(str(target), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", "NONE"))
        w.writeframes(np.round(a * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    import tempfile, argparse

    p = argparse.ArgumentParser(description="Synthesize the demo scripts to an output directory")
    p.add_argument("out", type=Path)
    p.add_argument("--lang", choices=["zh", "en", "both"], default="both")
    p.add_argument("--sid", type=int)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for lang in ["zh", "en"] if args.lang == "both" else [args.lang]:
        with tempfile.TemporaryDirectory() as tmp:
            align(
                Path(__file__).resolve().parents[1] / "assets/audio" / f"{lang}.srt",
                args.out / f"{lang}.wav",
                lang,
                Path(tmp),
                args.sid,
            )
