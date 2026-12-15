"""Reflect the same key light in a projected headlamp, telescope and distant train."""
from functools import lru_cache
from math import cos, exp, hypot, pi, sin
from pathlib import Path
import json

from wilds import color, glow, ink, oval, s, smooth


@lru_cache(maxsize=1)
def tracks():
    path = Path(__file__).resolve().parents[1] / 'assets' / 'light_tracks.json'
    return json.loads(path.read_text('utf8'))


def reflection(c, n, t, tint):
    f = round(t*30)
    x, y, u, v, h, k = tracks()[str(n)][min(149,max(0,f))]
    if 50 <= f <= 96:
        # Use the projected tangent vectors as the axes of the curved glass.
        fade = smooth((t-1.74)*5)*smooth((3.12-t)*5)
        if x>163 or not fade:
            return
        c.save()
        c.concat(s.Matrix.MakeAll(u-x, h-x, x, v-y, k-y, y, 0,0,1))
        phase = smooth((t-2.25)/.66)
        angle = .3+phase*2.24
        for side in (1,-1):
            arc = [(side*1.02*cos(angle+j*.064),side*1.02*sin(angle+j*.064))
                   for j in range(-6,7)]
            ink(c,tint,*arc,w=.115,a=.89*fade)
            ink(c,'ffffef',*arc[:6],w=.057,a=fade)
        dx,dy = cos(angle),sin(angle)
        glow(c,tint,dx,dy,.75,.7*fade)
        oval(c,'fffce3',dx,dy,.115,a=fade)
        c.clipPath(s.Path().addCircle(0,0,.96),doAntiAlias=True)
        # Low-opacity reflection so that the original miniature remains legible.
        for shift,width in ((0,.22),(.27,.053)):
            band = -1.5+phase*3+shift
            ink(c,'fffde9',(band-.56,-1.1),(band+.56,1.1),a=.36*fade,w=width)
        c.restore()
        return
    near = f<50
    fade = smooth((1.565-t)*8) if near else smooth((t-3.32)*4)*smooth((210-y)/25)
    if fade<=.001:
        return
    dx,dy = h-x,k-y
    dist = max(1,hypot(dx,dy))
    dx,dy = dx/dist,dy/dist
    # Fall off with distance from the lamp, with a narrow hot core at the housing.
    strength = fade*(.8+.2*cos(8*t))
    for i,(a,b) in enumerate(((x,y),(u,v))):
        if i and (not near or t>1.25):
            continue
        weight = strength*(smooth((1.25-t)*4) if i else 1)
        radius = 2.2+1.4*smooth(t/1.45) if near else 1.2
        spread = min(53,dist*1.58) if near else 19
        tail = radius*3.6
        endx,endy = a+spread*dx,b+spread*dy
        shader = s.GradientShader.MakeLinear([(a,b),(endx,endy)],
                   [color('fffcd9',.55),color(tint,.19),color(tint,0)],[0,.31,1])
        ink(c,shader,(a-radius*dy,b+radius*dx),(endx-tail*dy,endy+tail*dx),
            (endx+tail*dy,endy-tail*dx),(a+radius*dy,b-radius*dx),a=weight*.76)
        glow(c,tint,a,b,radius*5.3,.78*weight)
        glow(c,'fff5c4',a,b,radius*2.38,.91*weight)
        oval(c,'fffce0',a,b,radius*.73,radius*.81,a=weight)
        if near:
            power = exp(-((t-.78-.15*i)/.21)**2)
            ink(c,'fff5cc',(a-12,b+.68),(a+12,b-.68),w=.49,a=weight*power)
            for j in range(8):
                p = (t*(1.02+j*.061)+j*.61)%1
                off = sin(7*j)*p*tail
                oval(c,'fffccd',a+dx*spread*p-off*dy,b+dy*spread*p+off*dx,
                     .22+j%3*.12,a=weight*sin(pi*p))
