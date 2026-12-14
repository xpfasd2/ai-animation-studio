"""Narration, timing and soundtrack mix. Cache only by voice + exact text."""

import asyncio, hashlib, json, subprocess, wave, os, base64
from pathlib import Path
import imageio_ffmpeg, numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100


def ff(*args, data=None):
    return subprocess.run(
        [FF, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        input=data,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout


async def neural(plan, pending):
    import edge_tts

    gate = asyncio.Semaphore(3)

    async def get(text, path):
        async with gate:
            for i in range(3):
                try:
                    tmp = path.with_suffix(".part")
                    await edge_tts.Communicate(
                        text,
                        plan.get("voice", "zh-CN-XiaoxiaoNeural"),
                        rate=plan.get("rate", "+5%"),
                        connect_timeout=10,
                        receive_timeout=25,
                    ).save(str(tmp))
                    if tmp.stat().st_size < 500:
                        raise ValueError("empty narration")
                    tmp.replace(path)
                    return
                except Exception:
                    if i == 2:
                        raise
                    await asyncio.sleep(1 + i * 2)

    await asyncio.gather(*(get(*a) for a in pending))


def desktop(pending, lang):
    ps = r"""
    $ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'
    $v=New-Object -ComObject SAPI.SpVoice
    $token=$v.GetVoices("Language=$env:LAB_LANG").Item(0)
    if (!$token) {throw 'Install the Windows speech pack for this language'}
    $v.Voice=$token
    foreach ($item in (Get-Content -LiteralPath $env:LAB_BATCH -Encoding UTF8 -Raw | ConvertFrom-Json)){
      $file=New-Object -ComObject SAPI.SpFileStream
      $file.Open($item.path,3,$false)
      $v.AudioOutputStream=$file
      [void]$v.Speak($item.text)
      $file.Close()
    }"""
    batch = pending[0][1].parent / "speech.json"
    batch.write_text(
        json.dumps([dict(text=t, path=str(p.resolve())) for t, p in pending]), encoding="utf8"
    )
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-EncodedCommand",
            base64.b64encode(ps.encode("utf-16-le")).decode(),
        ],
        env={**os.environ, "LAB_LANG": lang, "LAB_BATCH": str(batch)},
        check=True,
    )
    batch.unlink()


def clip(path):
    a = np.frombuffer(ff("-i", path, "-ac", 1, "-ar", SR, "-f", "f32le", "-"), "<f4")
    nz = np.flatnonzero(np.abs(a) > 0.004)
    if not len(nz):
        raise ValueError("Silent clip " + str(path))
    a = a[max(0, nz[0] - 1200) : nz[-1] + 2000]
    return a


def stamp(t):
    m, s = divmod(round(t * 1000), 60000)
    return f"{m // 60:02}:{m % 60:02}:{s // 1000:02},{s % 1000:03}"


def mix(plan, out, mode, compose):
    if mode == "demo":
        from narrate import cues
        from ensemble import read

        root = Path(__file__).resolve().parents[1] / "assets/audio"
        lang = "en" if plan.get("voice", "").startswith("en") else "zh"
        demo = plan.get("example", "soda")
        durations = {"soda": [3.5, 4, 2.5, 4, 5, 4, 4, 3], "moon": [2.25, 2.25, 4.5], "shadow": [3, 3, 4]}
        if demo not in durations:
            raise ValueError("No matching demo track. Choose kokoro, files, local or none.")
        key = lang if demo == "soda" else demo + "-" + lang
        times = list(cues(root / (key + ".srt")))
        if [txt for _, _, txt in times] != [l for s in plan["shots"] for l in s["lines"]] or [
            s["seconds"] for s in plan["shots"]
        ] != durations[demo]:
            raise ValueError(
                "Demo voices require the original script and timings. Use kokoro, files, local or none."
            )
        speech = read(root / (key + ".wav"))
        marks = []
        start = 0
        for shot in plan["shots"]:
            marks.extend((start + t, effect) for t, effect in shot.get("sfx", []))
            start += shot["seconds"]
        return write_mix(out, plan, compose, start, marks, speech, times)

    cache = out / "voice"
    cache.mkdir(exist_ok=True)
    script = [l for s in plan["shots"] for l in s["lines"]]
    files = []
    lang = "409" if plan.get("voice", "").startswith("en-") else "804"
    for text in script:
        key = hashlib.sha256(
            json.dumps(
                [
                    mode,
                    plan.get("voice"),
                    plan.get("rate"),
                    plan.get("speaker"),
                    plan.get("speed"),
                    plan.get("soda"),
                    plan.get("pronunciation", {}),
                    text,
                ]
            ).encode()
        ).hexdigest()[:16]
        files.append(cache / (key + (".mp3" if mode == "edge" else ".wav")))
    if mode == "files":
        files = [Path(plan["_project"]) / "voice" / f"{j + 1:03d}.wav" for j in range(len(script))]
        for f in files:
            if not f.is_file():
                raise FileNotFoundError(f"Missing voice clip {f}")
    pending = [
        (t, p) for p, t in dict(zip(files, script)).items() if not p.exists() or p.stat().st_size < 500
    ]
    if mode == "kokoro" and pending:
        from narrate import speak

        speak(pending, plan)
    if mode == "edge" and pending:
        asyncio.run(neural(plan, pending))
    if mode == "local" and pending:
        desktop(pending, lang)
    duration = sum(s["seconds"] for s in plan["shots"])
    speech = np.zeros(round(duration * SR))
    cues = []
    subtitles = []
    base = 0
    n = 0
    for s in plan["shots"]:
        cues.extend((base + c, name) for c, name in s.get("sfx", []))
        texts = s["lines"]
        chunks = (
            [clip(p) for p in files[n : n + len(texts)]]
            if mode != "none"
            else [np.zeros(round(SR * 0.13 * len(l))) for l in texts]
        )
        length = sum(map(len, chunks)) / SR
        gap = 0.12
        available = s["seconds"] - 0.24 - gap * (len(texts) - 1)
        if available <= 0:
            raise ValueError(f"{s['id']}: extend the shot or combine some lines")
        speed = max(0.5 if mode == "none" else 0.96, length / available)
        if mode != "none" and speed > 1.32:
            raise ValueError(
                f"{s['id']}: {length:.2f}s of speech needs {speed:.2f}x. Shorten lines or extend shot."
            )
        if mode != "none":
            print(f"{s['id']} {length:.2f}s, tempo {speed:.2f}", flush=True)
        if mode == "none":
            chunks = [np.zeros(int(len(a) * available / length)) for a in chunks]
        else:
            chunks = [
                np.frombuffer(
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
                        f"atempo={speed:.5f}",
                        "-f",
                        "f32le",
                        "-",
                        data=a.tobytes(),
                    ),
                    "<f4",
                )
                for a in chunks
            ]
        spare = s["seconds"] - sum(map(len, chunks)) / SR - gap * (len(chunks) - 1)
        if len(chunks) > 1:
            gap += max(0, spare - 0.36) * 0.48 / (len(chunks) - 1)
        start = base + min(0.38, max(0.06, spare * 0.4))
        for j, (text, a) in enumerate(zip(texts, chunks)):
            at = round(start * SR)
            if at + len(a) > round((base + s["seconds"]) * SR):
                raise ValueError("Narration overrun " + s["id"])
            gain = min(0.14 / (np.sqrt(np.mean(a * a)) + 1e-7), 0.88 / (np.max(np.abs(a)) + 1e-7))
            speech[at : at + len(a)] = a * gain
            end = start + len(a) / SR
            subtitles.append(
                (
                    max(base, start - 0.06),
                    min(
                        base + s["seconds"] - 0.03,
                        end + (min(0.32, gap - 0.08) if j + 1 < len(chunks) else 0.42),
                    ),
                    text,
                )
            )
            start = end + gap
            n += 1
        base += s["seconds"]
    if os.environ.get("PIXEL_EXPORT_VOICE") == "1":
        from ensemble import store

        store(out / "narration.wav", speech)
    return write_mix(out, plan, compose, duration, cues, speech, subtitles)


def write_mix(out, plan, compose, duration, cues, speech, subtitles):
    music = compose(duration, cues, SR)
    master = np.tanh(speech * 1.25 + music * float(plan.get("music_gain", 0.24)))
    with wave.open(str(out / "mix.wav"), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", "NONE"))
        w.writeframes((master * 32200).astype("<i2").tobytes())
    (out / "captions.srt").write_text(
        "".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{l}\n\n" for i, (a, b, l) in enumerate(subtitles, 1)),
        encoding="utf-8-sig",
    )
    return subtitles
