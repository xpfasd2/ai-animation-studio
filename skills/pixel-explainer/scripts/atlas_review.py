"""Create portable matched-frame review sheets from decoded Moving Pictures films."""

from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
import hashlib
import json
import logging
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat
import imageio_ffmpeg as ff

from atlas import FPS, SECONDS, frame_ids, prompt


def decoded(movie, ids):
    """Keep the actual encoded frames, including opening type and compression."""
    stream = ff.read_frames(str(movie), input_params=["-threads","1"],
                            output_params=["-threads","1","-vf","scale=480:270"])
    try:
        meta = next(stream)
        w,h = meta["source_size"]
        if (meta["fps"] != FPS or w*9 != h*16 or abs(meta["duration"]-SECONDS) > .06
                or not meta.get("audio_codec")):
            raise ValueError(f"{movie.name} must have sound, 16:9 picture, 24 fps and six seconds")
        frames, sequence = {}, set()
        count = 0
        for n, raw in enumerate(stream):
            count += 1
            sequence.add(hash(raw))
            if n in ids:
                frames[n] = Image.frombytes("RGB",(480,270),raw)
        if count != FPS*SECONDS or len(frames) != len(ids) or len(sequence) < 2:
            raise ValueError(f"Incomplete or still film {movie}")
    finally:
        stream.close()
    # Test decoded audio separately. Compare the content, not the MP4 containers.
    pcm = subprocess.check_output([ff.get_ffmpeg_exe(),"-v","error","-xerror","-i",str(movie),
                                   "-vn","-ac","2","-ar","24000","-f","s16le","-"])
    if abs(len(pcm)/96000-SECONDS)>.06 or not any(pcm):
        raise ValueError(f"Silent or truncated audio track in {movie.name}")
    return [frames[i] for i in ids], hashlib.sha256(pcm).hexdigest()


def inspect(job):
    key, item, lang, films, before, out = job
    path = Path(lang)/f"{key}.mp4"
    ids = frame_ids(item)
    now, sound = decoded(films/path, ids)
    report = {"id":key, "lang":lang, "frames":ids, "audio_sha256":sound}
    rows = [now]
    if before:
        old, original = decoded(before/path, ids)
        rows.insert(0, old)
        report["same_audio"] = original == sound
        report["mean_channel_change"] = [
            round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3, 4)
            for a,b in zip(old,now)
        ]
    sheet = Image.new("RGB",(1440,270*len(rows)))
    for y,frames in enumerate(rows):
        for x,image in enumerate(frames):
            sheet.paste(image,(480*x,270*y))
    image_path = out/lang/f"{key}.jpg"
    image_path.parent.mkdir(exist_ok=True)
    sheet.save(image_path,quality=94,subsampling=0)
    return report


def review(items, languages, films, before, out, jobs):
    if before and before.resolve()==films.resolve():
        raise ValueError("Choose two different render folders or omit --before.")
    work = [(key,item,lang,films,before,out) for key,item in items.items() for lang in languages]
    for key,_,lang,*_ in work:
        for folder in (films,before):
            if folder and not (folder/lang/f"{key}.mp4").is_file():
                raise FileNotFoundError(folder/lang/f"{key}.mp4")
    # Scaling is intentional. Keep all other decoder diagnostics visible.
    logger = logging.getLogger("imageio_ffmpeg")
    def normal_resize(record):
        return not record.getMessage().startswith("The frame size for reading ")
    logger.addFilter(normal_resize)
    try:
        with ThreadPoolExecutor(jobs) as pool:
            checks = list(pool.map(inspect, work))
    finally:
        logger.removeFilter(normal_resize)
    for key in items:
        match = [r for r in checks if r["id"]==key]
        if len(match)==2 and match[0]["audio_sha256"]!=match[1]["audio_sha256"]:
            print(f"{key} audio differs by language",file=sys.stderr)
    (out/"checks.json").write_text(json.dumps(checks,indent=2)+"\n","utf8")
    pages = []
    for lang in languages:
        j = int(lang=="en")
        title = ("流动画册 · 逐镜对照","Moving Pictures · Frame review")[j]
        note = ("上排为旧版，下排为新版。点击图片查看大图。","Previous cut above, current cut below. Open a board to enlarge it.")[j]
        if not before:
            note = ("每部短片按动作节奏选取三帧。","Three frames from each finished film.")[j]
        links = " ".join(f'<a href="#{k}">{k}</a>' for k in items)
        other = '<a href="en.html">English</a>' if lang=="zh" else '<a href="zh.html">中文</a>'
        page = [f'<!doctype html><html lang="{lang}"><meta charset="utf-8">',
                '<meta name="viewport" content="width=device-width,initial-scale=1">',
                f'<title>{title}</title>',
                """<style>
                body{margin:auto;max-width:1260px;padding:3vw;background:#faf8f2;color:#25211e;font:16px/1.65 system-ui}
                h1,h2{font-family:Georgia,"Songti SC",serif;margin:0}
                a{color:#ad4124} nav a{display:inline-block;padding:.2em .5em}
                section{padding:24px 0; border-top:1px solid #d6d1c9}img{width:100%;display:block}
                b{float:right}nav{margin:20px 0}.times{display:flex;justify-content:space-around;background:#232120;color:white}
                pre{font:inherit;white-space:pre-wrap;max-width:62em}
                </style><body id="top">""",
                f'<b>{other if len(languages)==2 else ""}</b><h1>{title}</h1><p>{note}</p><nav>{links}</nav>']
        for r in checks:
            if r["lang"]!=lang:
                continue
            k = r["id"]
            item = items[k]
            caption = escape(k+" · "+item["title"][j])
            times = "".join(f"<span>{n/FPS:.2f} s</span>" for n in r["frames"])
            photo = f"{lang}/{k}.jpg"
            page.append(f'<section id="{k}"><b><a href="#top">↑</a></b><h2>{caption}</h2>')
            page.append(f'<p>{escape(item["polish"][j])}</p><div class="times">{times}</div>')
            page.append(f'<a href="{photo}"><img src="{photo}" loading="lazy" alt="{caption}"></a>')
            if before and not r["same_audio"]:
                page.append(("<p>两版音轨有差异，请试听。</p>","<p>Audio changed. Check by ear.</p>")[j])
            details = ("精修提示词","Polish prompt")[j]
            page.append(f'<details><summary>{details}</summary><pre>{escape(prompt(item,lang,"polish"))}</pre></details></section>')
        page.append("</body></html>")
        doc = "\n".join(page)
        (out/f"{lang}.html").write_text(doc,"utf8")
        pages.append(doc)
    (out/"index.html").write_text(pages[0],"utf8")
    print(f"{len(checks)} boards · {out/'index.html'}")
