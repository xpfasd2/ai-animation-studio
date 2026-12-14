"""List, prompt, proof and render the landscape collection. No network access."""

import argparse
import importlib
import json
import sys
import subprocess as sp
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
HOME = ASSETS / "atlas"
FPS, SECONDS = 24, 6
sys.path[:0] = [str(HOME), str(ASSETS / "stylebook")]


def catalog():
    items = {}
    for path in sorted(HOME.glob("*.json")):
        for key, obj in json.loads(path.read_text("utf8")).items():
            if key in items:
                raise ValueError(f"Duplicate scene {key}")
            for field in ("style", "title", "art", "action", "avoid"):
                pair = obj[field]
                if len(pair) != 2 or not all(isinstance(t, str) and t.strip() for t in pair):
                    raise ValueError(f"Expected Chinese and English for {key}/{field}")
            items[key] = dict(obj, module=path.stem)
    return dict(sorted(items.items()))


def prompt(item, lang, part="full"):
    j = int(lang == "en")
    lines = [item["style"][j] + " · " + item["title"][j]]
    if part != "action":
        art = item["art"][j]
        prefix = "16:9 横构图。" if not j else "Landscape 16:9. "
        lines.append(art if "16:9" in art else prefix + art)
    if part != "art":
        lines.append(("6 秒，24 fps。" if not j else "6 seconds, 24 fps. ") + item["action"][j])
    lines.append(item["avoid"][j])
    return "\n\n".join(lines)


def score(key, target):
    """Compose a short two-channel cue with a distinct mode and contour per film."""
    import numpy as np
    import wave
    code = int(key[:3]) + 60 * key.endswith("b")
    rng = np.random.default_rng(code)
    rate = 48000
    x = np.arange(rate * SECONDS) / rate
    mix = np.zeros((len(x), 2))
    root = 196 * 2 ** ((code * 7 % 12 - 5) / 12)
    scale = ((0, 2, 4, 7, 9, 12, 14), (0, 3, 5, 7, 10, 12, 15),
             (0, 2, 5, 7, 9, 12, 17), (0, 4, 7, 9, 11, 14, 16))[code % 4]

    def note(t, freq, sustain, strength, pan, attack=.012, chime=.09):
        i = int(t * rate)
        u = x[:len(x)-i]
        phase = 2*np.pi*freq*u + .035*np.sin(u*27)
        part = np.sin(phase) + .18*np.sin(2*phase) + chime*np.sin(3.003*phase)*np.exp(-3*u)
        env = (1-np.exp(-u/attack))*np.exp(-u/sustain)
        mix[i:] += (strength*part*env)[:,None] * [1-pan, 1+pan]

    pulse = (.333, .4, .375, .5, .44)[code % 5]
    for i in (0, 1):
        note(2.81*i, root*(.5 if not i else .375), 2.35, .55, -.14, .25)
        note(2.81*i, root*(1.5 if not i else 1), 1.9, .21, .22, .33)
    for n, t in enumerate(np.arange(.12, 5.15, pulse)):
        if n % 5 == 3:
            continue
        step = int(rng.integers(0, 6)) if n not in (0, 5) else 0
        f = root*2**(scale[step]/12)
        pan = rng.uniform(-.48, .48)
        note(t, f, pulse*1.21, .44, pan, .01+.025*(code%3), .06*(code%5))
        note(t+.08, 2.005*f, .33, .12, -pan)
    note(5.02, root*2, .58, .49, .15)
    # Air and room reflections. Leave the first and last samples silent.
    for channel in range(2):
        noise = np.cumsum(rng.standard_normal(len(x)))
        mix[:, channel] += (noise-np.roll(noise, 78))*.003*(.6-.4*np.cos(2.3*x))
        for dt in (5109, 8111, 15893):
            mix[dt:, channel] += mix[:-dt, 1-channel]*.12
    mix *= (np.minimum(x/.08, 1)*np.clip((6-x)/.63, 0, 1)**2)[:,None]
    with wave.open(str(target), "wb") as w:
        w.setparams((2, 2, rate, 0, "NONE", ""))
        w.writeframes((mix * (25400 / np.abs(mix).max())).astype("<i2").tobytes())


def lettering(key, title, lang, width):
    import skia as s
    from font_paths import font_path
    f = s.Font(s.Typeface.MakeFromFile(font_path("msyhbd.ttc" if lang=="zh" else "georgiab.ttf")), 30)
    if 0 in f.textToGlyphs(title):
        raise ValueError(f"Missing glyph in {title}. Install a font for {lang}.")
    if f.measureText(title)>540:
        f.setSize(30 * 540 / f.measureText(title))
    serif = s.Font(s.Typeface.MakeFromFile(font_path("georgia.ttf")), 16)
    def overlay(surface, t):
        c = surface.getCanvas()
        c.save()
        z = width/960
        c.scale(z,z)
        a = min(1, (1.96-t)/.5)
        c.translate(-18*max(0,1-t/.52)**3,0)
        shade = s.GradientShader.MakeRadial((130,542),max(272,f.measureText(title)+64),
                                             [0xde090c17,0x00090c17])
        c.drawPaint(s.Paint(Shader=shade, Alphaf=a))
        gold = s.Paint(Color=0xffffcf84, Alphaf=a, AntiAlias=True)
        c.drawString(key.upper(),43,452,serif,gold)
        c.drawRect(s.Rect.MakeXYWH(43+serif.measureText(key.upper())+10,446,42,1.6),gold)
        c.drawString(title,41,491,f,s.Paint(Color=0xfffffaf1,Alphaf=a,AntiAlias=True))
        c.restore()
    return overlay


def render(job):
    import numpy as np
    import skia as s
    import imageio_ffmpeg as ff
    from PIL import Image
    from contextlib import ExitStack
    key, item, out, width, languages, preview = job
    draw = importlib.import_module(item["module"]).draw
    height = width*9//16
    frame = s.Surface(width, height)
    layout = frame.makeImageSnapshot().colorType()
    raw_format = {s.ColorType.kBGRA_8888_ColorType: "bgra", s.ColorType.kRGBA_8888_ColorType: "rgba"}[layout]
    c = frame.getCanvas()
    c.scale(width/960,width/960)
    # A locked fine-grain layer avoids boiling texture and preserves gradients.
    seed = int(key[:3])
    grain = np.random.default_rng(seed).normal(128, 29, size=(height,width,1)).clip(0,255).astype("uint8")
    rgba = np.concatenate([np.repeat(grain,3,axis=2),np.full_like(grain,255)],axis=2)
    paper = s.Image.fromarray(rgba,colorType=s.ColorType.kRGBA_8888_ColorType)
    paint = s.Paint(BlendMode=s.BlendMode.kSoftLight, Alphaf=.27 if key in ("109","112","212","217") else .14)
    def still(t):
        c.save()
        draw(c,key,t)
        c.restore()
        c.drawImageRect(paper,s.Rect.MakeWH(960,540),s.SamplingOptions(),paint)
        return frame.makeImageSnapshot()
    def pixels(image):
        return image.toarray(colorType=s.ColorType.kRGBA_8888_ColorType)
    if preview:
        sheet = Image.new("RGB",(3*width, height))
        for i, t in enumerate((.38, 2.92, 5.45)):
            sheet.paste(Image.fromarray(pixels(still(t))), (i*width,0))
        sheet.save(out/f"{key}.jpg", quality=95)
        return key
    titles = {lg: lettering(key,item["title"][int(lg=="en")],lg,width) for lg in languages}
    with tempfile.TemporaryDirectory(dir=out) as staging:
        tmp = Path(staging)
        score(key,tmp/"audio.wav")
        with ExitStack() as group:
            pipes = {}
            for lg in languages:
                path = tmp/f"{lg}.mp4"
                (out/lg).mkdir(exist_ok=True)
                pipes[lg] = group.enter_context(sp.Popen([
                    ff.get_ffmpeg_exe(), "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt",raw_format,
                    "-s",f"{width}x{height}", "-r",str(FPS), "-i","pipe:0", "-i", str(tmp/"audio.wav"),
                    "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf","18",
                    "-pix_fmt","yuv420p","-c:a","aac","-b:a","144k","-movflags","+faststart",str(path)
                ],stdin=sp.PIPE))
            copy = s.Surface(width,height)
            for n in range(SECONDS*FPS):
                t = n/FPS
                im = still(t)
                raw = im.tobytes() if t>=1.96 else None
                for lg, pipe in pipes.items():
                    data = raw
                    if data is None:
                        copy.getCanvas().drawImage(im,0,0)
                        titles[lg](copy,t)
                        data = copy.makeImageSnapshot().tobytes()
                    pipe.stdin.write(data)
            for pipe in pipes.values():
                pipe.stdin.close()
                if pipe.wait():
                    raise RuntimeError(f"Encoding failed for {key}")
        for lg in languages:
            (tmp/f"{lg}.mp4").replace(out/lg/f"{key}.mp4")
            (out/lg/f"{key}.txt").write_text(prompt(item,lg)+"\n","utf8")
    return key


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["list","prompt","proof","render"])
    p.add_argument("ids", nargs="*", help="IDs such as 105 202b, or vol1, vol2, all")
    p.add_argument("--out",type=Path)
    p.add_argument("--lang",choices=["zh","en","both"],default="both")
    p.add_argument("--part",choices=["full","art","action"],default="full")
    p.add_argument("--width",type=int,choices=[640,960,1280,1920])
    p.add_argument("--jobs",type=int,default=1,choices=range(1,9))
    args = p.parse_args()
    items = catalog()
    langs = ("zh","en") if args.lang=="both" else (args.lang,)
    keys = []
    for k in args.ids or ["all"]:
        group = {"vol1":"1", "vol2":"2", "all":""}.get(k)
        if group is not None:
            keys.extend(key for key in items if key.startswith(group))
        elif k in items:
            keys.append(k)
        else:
            p.error(f"Unknown scene {k}. Use list to see IDs.")
    keys = list(dict.fromkeys(keys))
    if args.command in ("list","prompt"):
        for k in keys:
            for lg in langs:
                j = int(lg=="en")
                if args.command=="list":
                    print(k,items[k]["style"][j],"·",items[k]["title"][j])
                else:
                    print(k,prompt(items[k],lg,args.part),"\n")
        return
    if args.out is None:
        p.error("--out is required for proof and render")
    args.out.mkdir(parents=True,exist_ok=True)
    proof = args.command=="proof"
    jobs = [(k,items[k],args.out,args.width or (640 if proof else 1280),langs,proof) for k in keys]
    with ProcessPoolExecutor(args.jobs) as pool:
        for k in pool.map(render,jobs):
            print(k,"OK",flush=True)


if __name__ == "__main__":
    main()
