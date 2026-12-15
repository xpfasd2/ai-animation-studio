"""List, prompt, proof and render the landscape collection. No network access."""

import argparse
import hashlib
import importlib
import json
import sys
import subprocess as sp
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
CUT_NOTES = json.loads((ASSETS / "cut_notes.json").read_text("utf8"))
HOME = ASSETS / "atlas"
FPS, SECONDS = 24, 6
sys.path[:0] = [str(HOME), str(ASSETS / "stylebook")]


def catalog():
    items = {}
    for path in sorted(HOME.glob("*.json")):
        for key, obj in json.loads(path.read_text("utf8")).items():
            if key in items:
                raise ValueError(f"Duplicate scene {key}")
            focus = obj.get("focus", [])
            if not (len(focus) == 3 and 0 <= focus[0] < focus[1] < focus[2] < SECONDS
                    and focus[1] >= 1.96
                    and len(set(frame_ids(obj))) == 3):
                raise ValueError(f"Expected three distinct in-range frames for {key}")
            for field in ("style", "title", "art", "action", "avoid", "polish", "recipe"):
                pair = obj[field]
                if len(pair) != 2 or not all(isinstance(t, str) and t.strip() for t in pair):
                    raise ValueError(f"Expected Chinese and English for {key}/{field}")
            items[key] = dict(obj, module=path.stem, finish=CUT_NOTES[key])
    return dict(sorted(items.items()))


def frame_ids(item):
    return [min(FPS * SECONDS - 1, round(t * FPS)) for t in item["focus"]]


SUBJECT = ["[新主题与动作]", "[new subject and action]"]


def adapt(item, lang, topic=None, beats=None):
    """Build a transferable brief without carrying over names or story beats."""
    j = int(lang == "en")
    topic = topic or SUBJECT[j]
    beats = beats or ([
        "Establish the silhouette and the direction of movement.",
        "Show one decisive change and its visible effect on the surroundings.",
        "Let the secondary motion settle. Hold the result for the last half-second."
    ] if j else [
        "交代主体轮廓和运动方向。",
        "聚焦一次关键变化，让周围环境作出看得见的回应。",
        "让次要动作逐渐停稳，最后半秒留给结果。"
    ])
    timing = "\n".join(f"{2*i}–{2*i+2} " + ("s" if j else "秒") + "  " + beat
                       for i, beat in enumerate(beats))
    return "\n\n".join([
        item["style"][j] + " · " + topic,
        "16:9 · 6 s · 24 fps\n" + item["recipe"][j],
        timing,
        ("Keep the subject, scale and light direction consistent. Check the motion at full speed and the contact points at half speed."
         if j else "保持主体造型、比例和光向一致。正常速度看节奏，半速检查接触点。")
    ])


def prompt(item, lang, part="full"):
    if part == "recipe":
        return adapt(item, lang)
    j = int(lang == "en")
    lines = [item["style"][j] + " · " + item["title"][j]]
    if part == "polish":
        markers = " → ".join(f"{n/FPS:.2f} s" for n in frame_ids(item))
        lines.append(("Review at " if j else "逐帧检查 ") + markers)
        lines.append(item["polish"][j])
        lines.append(item["finish"][j])
        lines.append("Keep the six-second cut, character design, title and music. Compare both editions at these frames."
                     if j else "保留六秒时长、角色造型、片名和配乐。在上述时间点逐帧对照两种语言的版本。")
        return "\n\n".join(lines)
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
    if key == "220":
        from airmail import music
        return music(target)
    if key == "220b":
        from quiet_mail import music
        return music(target)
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
    if key == "220":
        from airmail import stamp
        return stamp(title,lang,width)
    if key == "220b":
        from quiet_mail import stamp
        return stamp(title,lang,width)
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


def signature(key, item, width, lang):
    """Invalidate old renders after edits to art, timing, fonts or the encoder."""
    from font_paths import font_path
    import imageio_ffmpeg
    import skia
    import numpy
    files = [Path(__file__), HOME/(item["module"]+".py"),
             Path(font_path("georgia.ttf")), Path(font_path("msyhbd.ttc" if lang=="zh" else "georgiab.ttf"))]
    if key == "220b":
        files.append(HOME/"airmail.py")
    plate = HOME/f"{key}.png"
    if plate.exists():
        files.append(plate)
    h = hashlib.sha256()
    for path in files:
        h.update(path.read_bytes())
    h.update(json.dumps([key, lang, width, item, skia.__version__, numpy.__version__,
                         imageio_ffmpeg.get_ffmpeg_version()], sort_keys=True).encode())
    return h.hexdigest()


def outputs(out, lang, key):
    return [out/lang/f"{key}.mp4", out/lang/f"{key}.txt", out/"polish"/lang/f"{key}.txt"]


def hashes(paths):
    return [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]


def current(out, lang, key, stamp):
    record = out/".atlas-cache"/f"{key}-{lang}.json"
    files = outputs(out, lang, key)
    if not record.is_file() or not all(p.is_file() for p in files):
        return False
    try:
        return json.loads(record.read_text("utf8")) == [stamp, *hashes(files)]
    except (OSError, ValueError):
        return False


def render(job):
    import numpy as np
    import skia as s
    import imageio_ffmpeg as ff
    from PIL import Image
    from contextlib import ExitStack
    key, item, out, width, languages, preview, resume = job
    if not preview:
        stamps = {lg: signature(key,item,width,lg) for lg in languages}
        if resume:
            languages = tuple(lg for lg in languages if not current(out,lg,key,stamps[lg]))
            if not languages:
                return key+" verified, skipping"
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
        for i, index in enumerate(frame_ids(item)):
            t = index / FPS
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
            video, create, polish = outputs(out, lg, key)
            polish.parent.mkdir(exist_ok=True, parents=True)
            (tmp/f"{lg}.mp4").replace(video)
            create.write_text(prompt(item,lg)+"\n", "utf8")
            polish.write_text(prompt(item,lg,"polish")+"\n", "utf8")
            record = out/".atlas-cache"/f"{key}-{lg}.json"
            record.parent.mkdir(exist_ok=True)
            record.write_text(json.dumps([stamps[lg], *hashes([video,create,polish])]), "utf8")
    return key


# Common names for techniques that may be absent from the formal style label.
ALIASES = {
    "101":"平面插画 海报 色块 flat poster gouache",
    "102":"毛线 缝线 毛毡 针织 felt yarn knitted stop-motion",
    "103":"橡皮泥 粘土 claymation plasticine stop-motion",
    "104":"实景 写实 巨物 摄影 photoreal live action compositing",
    "105":"荧光 微距 发光薄膜 macro iridescent translucent",
    "106":"极简 抽象 图形 负空间 minimalist abstract negative space",
    "107":"花卉 浪漫 月光 floral moonlight",
    "108":"夜景 极光 剪影 水花 silhouette aurora splash",
    "109":"古典 欧式 童话 绘画 sculptural storybook",
    "110":"三维 国风 透明 3D translucent Chinese fantasy",
    "111":"手工纸 纸雕 剪影 cut paper layered silhouette",
    "112":"民俗 版画 雨夜 民间 folk art rain",
    "113":"手绘 卡通 动漫 赛璐珞 cel cartoon anime",
    "201":"丝网印刷 孔版印刷 错版 套色 riso screen print halftone",
    "202":"欧洲 油画 水彩 山城 painterly watercolour watercolor",
    "202b":"星空 夜景 天文 painterly night sky astronomy",
    "203":"东方 山水 国风 建筑 architecture landscape",
    "204":"三维 夜景 烟火 romance night spark",
    "205":"瓷器 陶瓷 暗黑 人偶 ceramic gothic doll",
    "206":"剪贴 拼贴 撕纸 蒙太奇 collage cut paper montage",
    "207":"金粉 重彩 矿物颜料 gold leaf mineral pigment",
    "208":"三维 玩具 手办 vinyl designer figure",
    "209":"民间传说 编织纹 凯尔特结 folk myth knotwork",
    "210":"几何 平涂 海报 graphic poster flat",
    "211":"定格 微缩模型 机械 miniature stop-motion clockwork",
    "212":"水墨 水墨画 国画 山水 水彩 国风 水墨动画 ink wash shanshui Chinese painting watercolor",
    "213":"波斯 装饰 纹样 手抄本 ornament manuscript",
    "214":"古风 国风 手绘 赛璐珞 动漫 cel anime historical",
    "215":"国画 古风 水墨 绢本 国风 工笔画 silk ink Chinese painting",
    "216":"绘本 儿童 插画 森林 picture book children's illustration",
    "217":"水粉画 绘本 手绘 动物 插画 gouache storybook illustration",
    "218":"美式 动漫 手绘 赛璐珞 cartoon retro cel",
    "219":"三维 童话 动物 3D fairy tale materials",
    "220b":"留白 极简 黑白 手绘 套色 纸本 线描 节制 安静 midcentury minimal negative space quiet ink",
    "220":"复古 手绘 钢笔 炭笔 套色 纸纹 欧式 线描 双色版画 midcentury pen and ink hand drawn print paper grain"
}


def search_text(key, item):
    terms = [key, ALIASES.get(key, "")]
    for field in ("style", "title", "art", "action", "recipe"):
        terms.extend(item[field])
    return " ".join(terms).casefold()


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["list","prompt","proof","render","review"])
    p.add_argument("ids", nargs="*", help="IDs such as 105 202b, or vol1, vol2, all")
    p.add_argument("--out",type=Path)
    p.add_argument("--lang",choices=["zh","en","both"],default="both")
    p.add_argument("--part",choices=["full","art","action","polish","recipe"],default="full")
    p.add_argument("--search",help="Find a title, medium or motion across both languages (list or prompt)")
    p.add_argument("--topic",help="Transfer only the shot's style to a new prompt. The built-in film stays unchanged.")
    p.add_argument("--beats",nargs=3,metavar=("START","CHANGE","RESULT"),
                   help="Optional custom two-second beats for --topic, in the target language")
    p.add_argument("--resume",action="store_true",help="Skip unchanged, verified render outputs")
    p.add_argument("--films",type=Path,help="Root of rendered language folders for review")
    p.add_argument("--before",type=Path,help="Optional previous render root for matched-frame review")
    p.add_argument("--pairs",action="store_true",help="Add side-by-side comparison videos to review with --before")
    p.add_argument("--width",type=int,choices=[640,960,1280,1920])
    p.add_argument("--jobs",type=int,default=1,choices=range(1,9))
    args = p.parse_args()
    if args.search is not None and (args.command not in ("list","prompt") or not args.search.strip()):
        p.error("--search needs non-empty text with list or prompt")
    if args.topic is not None:
        if args.command!="prompt" or args.part not in ("full","recipe") or not args.topic.strip():
            p.error("Use prompt --topic with a subject and either --part recipe or the default part")
        args.topic = args.topic.strip()
    if args.beats and (not args.topic or not all(v.strip() for v in args.beats)):
        p.error("--beats needs --topic and three non-empty actions")
    if args.part!="full" and args.command!="prompt":
        p.error("--part only works with prompt")
    if args.resume and args.command!="render":
        p.error("--resume only works with render")
    if (args.films or args.before) and args.command!="review":
        p.error("--films and --before are review inputs")
    if args.pairs and (args.command!="review" or not args.before):
        p.error("--pairs needs review with --films and --before")
    if args.command=="review" and not args.films:
        p.error("review needs --films with the path to rendered language folders")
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
    if args.search:
        keys = [k for k in keys if args.search.strip().casefold() in search_text(k,items[k])]
        if not keys:
            p.error("No matching scene. Try another term or use list without a filter.")
    if args.command in ("list","prompt"):
        for k in keys:
            for lg in langs:
                j = int(lg=="en")
                if args.command=="list":
                    print(k,items[k]["style"][j],"·",items[k]["title"][j])
                else:
                    body = adapt(items[k],lg,args.topic,args.beats) if args.topic else prompt(items[k],lg,args.part)
                    print(k,body,"\n")
        return
    if args.out is None:
        p.error("--out is required for proof, render and review")
    args.out.mkdir(parents=True,exist_ok=True)
    if args.command=="review":
        from atlas_review import review
        review({k:items[k] for k in keys}, langs, args.films, args.before, args.out, args.jobs, args.pairs)
        return
    proof = args.command=="proof"
    jobs = [(k,items[k],args.out,args.width or (640 if proof else 1280),langs,proof,args.resume) for k in keys]
    with ProcessPoolExecutor(args.jobs) as pool:
        for k in pool.map(render,jobs):
            print(k,"OK",flush=True)


if __name__ == "__main__":
    main()
