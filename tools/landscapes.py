"""Create and check the widescreen edition from rendered bilingual masters."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/pixel-explainer/scripts"))
import atlas

SITE = ROOT/"docs/atlas"
INDEX = ROOT/"atlas-checks.json"
SCENES = atlas.catalog()
IDS = sorted([str(n) for n in (*range(101,114),*range(201,221))]+["202b","220b"])
LANG = ("zh","en")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def documents():
    require(list(SCENES)==IDS, "Expected 35 scenes including 202b and 220b")
    for j in (0,1):
        require(len({v["style"][j] for v in SCENES.values()})==len(IDS)-2, "Expected two styles with paired cuts")
        for source in ("202","220"):
            require(SCENES[source]["style"]==SCENES[source+"b"]["style"], "Check paired style "+source)
        for field in ("art","action","title","polish","recipe"):
            require(len({v[field][j] for v in SCENES.values()})==len(IDS), f"Repeated {field}")
    # Use the exact CLI template for the gallery, including the translated placeholder.
    rows = []
    for k,o in SCENES.items():
        for field in ("style","title","art","action","avoid","polish","recipe"):
            require("\ufffd" not in "".join(o[field]) and "?" not in o[field][0],
                    f"Check bilingual encoding for {k}/{field}")
        templates = [atlas.prompt(o, lg, "recipe") for lg in LANG]
        for j in (0, 1):
            require(templates[j].count(atlas.SUBJECT[j]) == 1 and o["title"][j] not in templates[j],
                    f"Check transfer template {k}/{LANG[j]}")
        rows.append(dict(id=k, frames=atlas.frame_ids(o),
                         polishText=[atlas.prompt(o,lg,"polish") for lg in LANG],
                         recipeText=templates, slot=atlas.SUBJECT, aliases=atlas.ALIASES[k],
                         **{f:v for f,v in o.items() if f not in ("module","polish")}))
    yield "collection.js", "const collection = "+json.dumps(rows,ensure_ascii=False,indent=2)+";\n"
    for j,lang in enumerate(LANG):
        title = ("流动画册 · 33 种画风与 35 个原创镜头","Moving Pictures · 33 styles and 35 original scenes")[j]
        lines = ["# "+title, "", "[▶ "+("播放短片","Watch the films")[j]+"](index.html)", ""]
        for key,item in SCENES.items():
            name = item["title"][j]
            label = ("逐镜精修","Polish the shot")[j]
            lines += [f'## {key} · [{name}]({lang}/{key}.mp4)',"",atlas.prompt(item,lang),"",
                      f"### {label}", "", atlas.prompt(item,lang,"polish"),"",
                      "### "+("换主题","New topic")[j], "", atlas.prompt(item,lang,"recipe"),""]
            yield f"recipe/{lang}/{key}.txt", atlas.prompt(item,lang,"recipe")+"\n"
            yield f"{lang}/{key}.txt", atlas.prompt(item,lang)+"\n"
            yield f"polish/{lang}/{key}.txt", atlas.prompt(item,lang,"polish")+"\n"
        yield f"{lang}.md","\n".join(lines)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def publish(job):
    key,masters = job
    import imageio_ffmpeg as ff
    result=[]
    for lang in LANG:
        name=f"{lang}/{key}.mp4"
        master, public = masters/name,SITE/name
        if master.resolve()!=public.resolve():
            if master.stat().st_size <= (5_500_000 if key in ("220","220b") else 2_150_000):
                shutil.copyfile(master,public)
            else:
                # Keep the full-quality master locally. Bound the public site's
                # footprint even for noisy material like moving risograph grain.
                subprocess.run([ff.get_ffmpeg_exe(), "-v","error","-y","-nostdin",
                                "-threads","1","-i",str(master),"-c:v","libx264",
                                "-threads","2","-preset","medium","-crf","20",
                                "-maxrate","2550k","-bufsize","2600k","-c:a","copy",
                                "-movflags","+faststart",str(public)],check=True)
        frames = ff.read_frames(str(public),output_params=["-threads","1","-vf","scale=768:432"])
        meta = next(frames)
        require(meta["source_size"]==(1280,720) and meta["fps"]==24 and
                abs(meta["duration"]-6)<.05 and meta.get("audio_codec")=="aac", (name,meta))
        start, peak, end = atlas.frame_ids(SCENES[key])
        # Leave the localized opening out of the shared previews.
        first = max(48, min(start, peak-14))
        last = min(143, max(end, peak+14))
        cuts = {round(first+(last-first)*i/11) for i in range(12)}
        motion=set()
        preview=[]
        for n,raw in enumerate(frames):
            motion.add(hash(raw))
            if lang=="zh":
                if n==peak:
                    Image.frombytes("RGB",(768,432),raw).save(SITE/f"{key}.jpg",quality=91)
                if n in cuts:
                    preview.append(Image.frombytes("RGB",(768,432),raw).resize((288,162),Image.Resampling.LANCZOS))
        require(n==143 and len(motion)>40, f"Incomplete or frozen movie {name}")
        if preview:
            preview[0].save(SITE/f"{key}.webp",save_all=True,append_images=preview[1:],loop=0,
                            duration=max(95,round((last-first)*1000/(24*11))),quality=76,method=4)
        result.append(dict(file=name,bytes=public.stat().st_size,sha256=digest(public),
                           frames=n+1,fps=24,seconds=6,format="1280x720",audio="aac"))
    print(key,flush=True)
    return result


def verify():
    for name,content in documents():
        require((SITE/name).read_text("utf8")==content,"Stale "+name)
    for name in ("index.html","screen.js","screen.css"):
        require((SITE/name).is_file(),name)
    entries=json.loads(INDEX.read_text("utf8"))
    expected={lg+"/"+k+".mp4" for k in IDS for lg in LANG}
    require(len(entries)==len({v["sha256"] for v in entries})==len(expected), "Expected unique bilingual films")
    require({row["file"] for row in entries}==expected,"Bilingual pairs")
    require({p.relative_to(SITE).as_posix() for p in SITE.rglob("*.mp4")}==expected,"Unexpected films")
    for row in entries:
        f=SITE/row["file"]
        require(f.stat().st_size==row["bytes"] and digest(f)==row["sha256"], f)
        require([row[k] for k in ("frames","fps","seconds","format","audio")]==[144,24,6,"1280x720","aac"], f)
    for k in IDS:
        with Image.open(SITE/f"{k}.webp") as im:
            require(im.is_animated and im.size==(288,162), k)
        with Image.open(SITE/f"{k}.jpg") as im:
            require(im.size==(768,432), k)
            im.verify()
    print("OK: 33 styles, 35 original scenes, 70 films and bilingual prompt packs")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--masters",type=Path,help="Render with scripts/atlas.py first")
    parser.add_argument("--text",action="store_true",help="Update just the prompt files")
    args=parser.parse_args()
    if args.text or args.masters:
        for name,text in documents():
            path=SITE/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(text,encoding="utf8",newline="\n")
    if args.masters:
        with ThreadPoolExecutor(3) as pool:
            results=pool.map(publish,((k,args.masters) for k in IDS))
            rows=[row for group in results for row in group]
        INDEX.write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")
    if not args.text:
        verify()
