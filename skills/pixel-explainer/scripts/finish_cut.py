"""Finish one of the built-in cuts from its ungraded master. Keep frame timing and audio."""
import argparse
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import imageio_ffmpeg as ff
import skia as s
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets/atlas'))
FF=ff.get_ffmpeg_exe()


def recipe(key):
    if key in ('moon','shadow'):
        return (720,1280,24,9 if key=='moon' else 10,1670)
    if key in ('reel','night-reel') or (len(key)==2 and key.isdigit()):
        n={'reel':0,'night-reel':31}.get(key)
        if n is None:
            n=int(key)
        if n<31:
            return 720,1280,24,30,1690
        if n<40:
            return 720,1280,30,36,2480
        if n<60:
            return 720,1280,30,5,4200
    if key in ('220','220b'):
        # Preserve the small dry-ink gaps and uncoated paper texture.
        return 1280,720,24,6,6500
    if key in [str(i) for i in (*range(101,114),*range(201,220))]+['202b']:
        return 1280,720,24,6,2480
    raise ValueError(f'Unknown film ID {key}')


def check_master(key, source):
    width, height, rate, seconds, _ = recipe(key)
    stream=ff.read_frames(str(source))
    try:
        meta=next(stream)
    finally:
        stream.close()
    w,h=meta['source_size']
    if (w*height!=h*width or rate!=meta['fps'] or abs(meta['duration']-seconds)>.055
            or not meta.get('audio_codec')):
        raise ValueError(f'Check source ID, aspect, frame rate, sound or duration for {key}')


def render(key,source,out,audio=None,replace=False):
    width,height,rate,seconds,limit=recipe(key)
    from cut_light import effect
    audio=audio or source
    if out.resolve() in (source.resolve(),audio.resolve()) or out.suffix.lower()!='.mp4':
        raise ValueError('Choose a separate MP4 output')
    if out.exists() and not replace:
        raise FileExistsError(out)
    check_master(key, source)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        video=Path(temp)/'cut.mp4'
        # Set luma detail only after resizing. No temporal filtering on held poses.
        sharp=.08 if key in ('220','220b') else .14 if key in ('00','24') else .29 if width>height else .25
        graph=(f'[0:v]scale={width}:{height}:flags=lanczos,setsar=1,format=yuv420p,'
               f'unsharp=5:5:{sharp}:3:3:0,eq=contrast=1.014:saturation=1.026[base];'
               '[base][1:v]overlay=format=yuv420:shortest=1[out]')
        cmd=[FF,'-v','error','-xerror','-threads','2','-i',str(source),
             '-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{height}','-r',str(rate),'-i','pipe:0']
        if audio!=source:
            cmd+=['-i',str(audio)]
        cmd+=['-filter_complex_threads','1','-filter_complex',graph,'-map','[out]',
              '-map','0:a:0' if audio==source else '2:a:0','-c:a','copy',
              '-c:v','libx264','-threads','3','-preset','veryfast','-crf','18',
              '-maxrate',str(limit)+'k','-bufsize',str(int(limit*1.44))+'k',
              '-pix_fmt','yuv420p','-movflags','+faststart',str(video)]
        # Draw into the encoder buffer directly. Avoid a new RGBA snapshot every frame.
        buf=np.zeros((height,width,4),dtype=np.uint8)
        surface=s.Surface(buf,colorType=s.ColorType.kRGBA_8888_ColorType,
                          alphaType=s.AlphaType.kUnpremul_AlphaType)
        c=surface.getCanvas()
        scale=5 if width<height else width/960
        c.scale(scale,scale)
        pixels=memoryview(buf)
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for frame in range(rate*seconds):
                c.clear(0)
                c.save()
                effect(c,key,frame/rate)
                c.restore()
                proc.stdin.write(pixels)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f'Encode failed for {key}')
        if ff.count_frames_and_secs(str(video))[0]!=rate*seconds:
            raise ValueError('Unexpected frame count')
        video.replace(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('id',help='00–59, moon, shadow, reel, night-reel, or a landscape ID')
    p.add_argument('master',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--replace',action='store_true',help='Replace the previous output, keeping the master intact')
    args=p.parse_args()
    render(args.id,args.master,args.out,replace=args.replace)
