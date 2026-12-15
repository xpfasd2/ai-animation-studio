"""The quiet cut of By Airmail. Two impressions, separated by bare paper."""
from math import sin, cos, pi, tau, exp
from random import Random
from functools import lru_cache
import wave

import numpy as np
import skia as sk

from airmail import Pen, INK, pigment, ramp, paper_path, dry

PAGE = 'f6efe1'
CORAL = 'df7462'


@lru_cache(1)
def stock():
    # A pale, uneven wash and fine, fixed grain. No noise regeneration on holds.
    rng = np.random.default_rng(119)
    h,w = 1080,1920
    g = rng.normal(size=(h,w))
    for d,v in [(2,.56),(4,.26),(8,.12),(12,.09),(24,.08)]:
        g += v * rng.normal(size=(h//d,w//d)).repeat(d,0).repeat(d,1)
    y,x = np.ogrid[-1:1:h*1j,-1:1:w*1j]
    g += .32-.58*(x*x+y*y)
    a = np.empty((h,w,4),np.uint8)
    a[:,:,:3] = np.where(g[:,:,None]>0,[255,254,246],[113,74,37])
    a[:,:,3] = np.clip(np.abs(g)*14,0,90)
    return sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType)


def plate(p,path,k):
    # A porous edge with missing ink at the ends of a hand-pressed block.
    r = path.getBounds()
    paint = pigment(k,.85)
    paint.setPathEffect(dry(13,1.4))
    p.c.drawPath(path,paint)
    p.c.save()
    p.c.clipPath(path)
    rng = Random(27)
    for i in range(int(r.width()*r.height()*.025)):
        u,v = rng.random(),rng.random()
        edge = max(abs(u-.5),abs(v-.5))*2
        radius = (.2+1.5*edge**9)*rng.uniform(.2,1.5)
        p.c.drawCircle(r.left()+u*r.width(),r.top()+v*r.height(),radius,
                       pigment(PAGE,.21+.57*edge**6))
    p.c.restore()


def seal(p,x,y,r,tilt,red):
    p.at(x,y,tilt,r/26)
    curve = [(0,24),(-12,13,-38,-6,-23,-19),(-14,-27,-5,-23,0,-12),
             (8,-30,27,-24,26,-9),(25,3,10,15,0,24)]
    if red:
        p.at(-2,2)
        plate(p,paper_path(curve).close(),CORAL)
        p.back()
    p.shape(None,*curve,w=1.75*26/r)
    p.back()


def letter(p,x,y,size,angle,t,span,heart=True):
    p.at(x,y,angle,size)
    if span>.01:
        for side in (-1,1):
            p.at(side*70,-7,0,side,1)
            phase = 13*t+.095*side
            hinge = -20-36*sin(phase)
            tip = -23-62*sin(phase-.64)
            length = 8+83*span
            p.shape(PAGE,(0,-14),(length*.48,hinge*span-13,length,tip*span),
                    (length-6,tip*span+13,length-20,tip*span+16),
                    (length-9,tip*span+18),(length-18,tip*span+32,length-32,tip*span+32),
                    (length-25,tip*span+36),(length*.42,24,0,22),w=2.6)
            p.line((3,8),(length*.5,hinge*span+2,length-13,tip*span+9),w=1.45)
            p.line((4,14),(length*.45,hinge*span+14,length-26,tip*span+26),w=1.2)
            p.back()
    p.shape(PAGE,(-76,-44),(74,-46),(77,45),(-77,46),w=3.1)
    p.line((-76,45),(-14,-1),(9,-3),(76,45),w=1.8)
    p.shape(PAGE,(-76,-44),(74,-46),(4,18,-4,14),w=2.25)
    if heart:
        seal(p,0,6,13,-5,False)
    p.back()


def post(p,t):
    p.seed = 2
    p.line((-5,427),(247,423,415,429),(574,430),w=2.4)
    p.line((630,430),(816,429),w=1.4,a=.62)
    p.line((508,-4),(711,88,976,76),w=2.1)
    # A solitary bird turns to look as the envelope leaves.
    hop = sin(pi*ramp(t,1.22,1.65))
    p.at(776,69-21*hop,-3+6*hop)
    for x in [-7,3]:
        p.line((x,-12),(x+2,1),(x-6,1),w=1.7)
    p.shape(INK,(-19,-24),(2,-24,5,-16,34,-34),(24,-21),(31,-22),
            (7,-2,-17,-1,-19,-24),w=2)
    p.at(-11,-21,-17+31*ramp(t,.68,1.26))
    p.oval(-3,-6,11,12,INK,1)
    p.oval(-8,-8,2,2,PAGE,0)
    p.line((-14,-6),(-24,-3),(-13,-2),w=1.6)
    p.back()
    p.line((-7,-18),(-4,-9,8,-16),k=PAGE,w=1.35)
    p.back()
    plate(p,paper_path([(146,211),(336,207),(338,397),(148,400)]).close(),'76afa9')
    p.at(270,426,2*sin(37*t)*ramp(t,.32,.5)*(1-ramp(t,.5,.72)))
    p.seed = int(t*12)%5
    p.line((-68,-2),(-69,-214),(-66,-268,62,-273,67,-216),(68,-3),w=3.3)
    p.line((-78,-208),(79,-209),w=3.3)
    p.line((-67,-201),(66,-203),w=1.5)
    p.shape(INK,(-55,-178),(53,-179),(53,-162),(-54,-160),w=2)
    p.line((-25,-127),(27,-128),(28,-92),(-27,-91),(-25,-127),(0,-106),(27,-128),w=1.9)
    for i in range(11):
        p.line((43+i*2,-12),(49+i*1.5,-90+i*3),a=.74,w=1.27)
    for i in range(45):
        p.line((-83+i*3.5,1),(-78+i*3.5,-13+i%5),w=2.5)
    p.back()
    a = ramp(t,.48,1.04)
    b = ramp(t,.94,1.88)
    if a:
        p.c.save()
        p.c.clipRect(sk.Rect.MakeLTRB(0,0,960,263))
        letter(p,270+316*b,290-85*a-95*sin(pi*b)-34*b,.6+.21*b,
               6-9*a+18*sin(pi*b),t,ramp(t,.91,1.32))
        p.c.restore()


def drift(p,t):
    # Cross a nearly empty page. A single chimney passes below the flight.
    q = (t-1.75)/1.75
    x = 570-q*803
    p.at(x,488)
    p.line((-395,79),(-307,-34),(307,-37),(382,79),w=2.1)
    p.line((-304,-26),(309,-29),w=1.3)
    for u in range(-292,292,21):
        p.line((u,-22),(1.06*u,65),w=1.25,a=.65)
    p.shape(PAGE,(61,-38),(62,-118),(99,-117),(101,-37),w=2.4)
    p.line((54,-119),(54,-132),(107,-133),(106,-116),(55,-117),w=2.3)
    for i in range(8):
        p.line((82+i*2,-42),(89+i*1.4,-106),w=1.25)
    p.back()
    px = 218+399*q+280*ramp(q,.64,1.16)
    py = 214-66*sin(q*tau)+9*sin(13*t)
    s = .86+.53*sin(pi*q)
    for i in range(8):
        u = (i/8+q*1.6)%1
        def trail(a):
            return px-157*s-211*a,py+12+24*sin(5*a-4*q)+45*a
        p.line(trail(u),trail(u+.045),w=1.65,a=sin(pi*u))
    letter(p,px,py,s,-12*cos(q*tau),t,1)


def portrait(p,t,lift,rise):
    # The long unpainted profile is outlined against the same stock as the sky.
    p.line((573,555),(579,404,588,345,646,330),w=3)
    p.line((716,334),(795,358,805,430,841,561),w=3)
    p.line((646,330),(675,351,716,334),w=2.5)
    p.line((641,334),(654,379,678,342),(706,380,723,340),w=2)
    p.line((679,345),(676,464,689,551),w=1.3)
    for i in range(4):
        p.oval(696+i,382+i*44,3,3.6,INK,0)
    tilt = 4*sin(3*t)-9*lift+12*rise
    theta = tilt*pi/180
    for x,y,u,v in ((647,305,646,330),(716,300,716,334)):
        nx = 684+(x-684)*cos(theta)-(y-296)*sin(theta)
        ny = 296+(x-684)*sin(theta)+(y-296)*cos(theta)
        p.line((nx,ny),(u,v),w=3)
    p.at(684,296,tilt)
    p.c.translate(-684,-296)
    # Loops of ink replace the solid mass of the old bun.
    for i in range(23):
        d = i*2.4
        r = 10+1.77*i
        p.oval(806+r*cos(d),154+r*sin(d),12+i%6,14,None,2.25)
    p.shape(PAGE,(646,310),(649,278),(586,276,581,243,580,205),
            (506,203),(596,151),(607,77,758,66,763,170),
            (762,225,746,251,716,276),(716,305),w=0)
    p.line((647,305),(649,278),(586,276,581,243,580,205),
           (506,203),(596,151),(607,77,758,66,763,170),
           (762,225,746,251,716,276),(716,300),w=3.2)
    p.line((592,149),(663,158,654,124,695,195),(701,210,718,242,716,266),w=2.1)
    for i in range(42):
        f=i/41
        x=595+124*f
        y=148-11*sin(f*pi)+111*f**5
        p.line((x,y),(x+24,105+21*f,x+36,104+27*f),w=2.2)
    p.oval(698,203,17,18,PAGE,2.6)
    p.line((690,205),(702,190,705,206,697,208),w=1.6)
    p.oval(701,229,4.6,6,None,1.9)
    p.at(672,112,-12+3*sin(4*t))
    p.shape(PAGE,(-101,18),(-100,-32,-36,-55,-2,-54),
            (93,-51,101,4,93,21),(25,10,-101,18),w=3.3)
    p.line((-95,24),(6,14,91,26),w=3.7)
    p.line((-4,-54),(-7,-67,1,-71),w=3.3)
    for i in range(15):
        p.line((22+i*4,9),(34+i*4,-14+i*.52),w=1.42)
    p.back()
    p.oval(608,182,25,25,None,2.45)
    p.line((633,181),(683,193),w=2)
    p.line((583,177),(570,174),w=1.85)
    p.line((593,150-5*rise),(605,143-8*rise,620,149-5*rise),w=2.65)
    shut = exp(-((t-4.58)/.058)**2)
    look = 4*lift-10*rise
    p.oval(601,182+look,3.8,7*(1-shut)+.28,INK,0)
    p.line((594,183+look),(600,179-8*(1-shut)+7*shut+look,609,181+look),w=1.8)
    smile=ramp(t,4.99,5.55)
    p.line((586,238),(602,239+21*smile,626,237-13*smile),w=2.8)
    if smile:
        p.line((621,236-13*smile),(629,238-12*smile),w=1.65,a=smile)
    p.back()


def catch(p,t):
    lift = ramp(t,3.58,4.45)
    rise = ramp(t,4.83,5.54)
    dt = max(t-4.5,0)
    hx = 439-37*lift-6*rise
    hy = 468-112*lift+19*sin(21*dt)*exp(-8*dt)-15*rise
    portrait(p,t,lift,rise)
    elbow = 537+6*lift,522-31*lift
    sleeve = paper_path([(618,376),(596,397,elbow[0]+17,elbow[1]-39),
            (hx+41,hy+3),(hx-5,hy+35),(elbow[0]-18,elbow[1]+22),
            (elbow[0]+27,elbow[1]+63,653,416,655,397)])
    p.c.drawPath(sleeve,pigment(PAGE))
    p.stroke(sleeve,3.1)
    p.line((hx+3,hy+42),(hx+50,hy+12),w=1.8)
    p.oval(hx+26,hy+19,3.3,3,INK,0)
    for i in range(11):
        p.line((541+i*6,elbow[1]+26-i*4),(559+i*6,elbow[1]+6-i*4),w=1.3)
    p.at(hx,hy)
    p.shape(PAGE,(38,3),(19,-13,5,-31,-5,-31),(-18,-31,-12,-17,0,-11),
            (-65,-8,-93,-26,-99,-15),(-105,-4,-74,7,-40,12),
            (-18,16,-16,25,1,33),w=2.65)
    p.line((-94,-8),(-65,1,-48,0),w=1.46)
    p.line((-80,0),(-59,6,-33,6),w=1.36)
    p.back()
    a = ramp(t,3.5,4.5)
    x = -172+(hx+132)*a
    y = hy-56-229*(1-a)-94*sin(pi*a)
    angle = -11*(1-a)+12*sin(pi*a)
    letter(p,x,y,.84+.16*a,angle,t,1-ramp(t,4.13,4.53),t<4.83)
    p.line((hx+4,hy+2),(hx-12,hy-14,hx-47,hy-10),w=2.6)
    if t>=4.83:
        seal(p,x+15*rise+12*sin(pi*rise),y+6-151*rise,13+22*rise,
             -5+11*sin(pi*rise),True)


def draw(c,key,t):
    c.clear(0xfff6efe1)
    t = int(t*12+.0001)/12
    p = Pen(c,t)
    if t<1.75:
        post(p,t)
    elif t<3.5:
        drift(p,t)
    else:
        catch(p,t)
    c.drawImageRect(stock(),sk.Rect.MakeWH(960,540),sk.SamplingOptions(sk.FilterMode.kLinear))


def stamp(title,lang,width):
    from font_paths import font_path
    font = sk.Font(sk.Typeface.MakeFromFile(font_path(
        "msyhbd.ttc" if lang=="zh" else "georgia.ttf")),26 if lang=="zh" else 31)
    if 0 in font.textToGlyphs(title):
        raise ValueError("Missing title glyphs")
    def overlay(surface,t):
        opacity = ramp(t,-.15,.14)*(1-ramp(t,1.23,1.68))
        if opacity:
            c = surface.getCanvas()
            c.save()
            c.scale(width/960,width/960)
            c.translate(515,366)
            c.rotate(-1.2)
            c.drawString(title,0,0,font,pigment(INK,.92*opacity))
            c.restore()
    return overlay


def music(target):
    """Use rests for the takeoff and the beat between contact and the smile."""
    rate = 48000
    stereo = np.zeros((rate*6,2))
    rng = np.random.default_rng(2202)
    def add(at,y,pan):
        i = round(at*rate)
        n = min(len(y),len(stereo)-i)
        stereo[i:i+n] += y[:n,None]*[1-pan,1+pan]

    t = np.arange(rate*3)/rate
    for at,chord,level,pan in [
            (.08,[50,57,64,65],.105,-.13),(1.19,[72],.116,-.07),
            (1.82,[43,55,62,70],.085,.05),(2.82,[69,76],.073,.15),
            (3.67,[48,55,64],.077,-.11),(5.02,[60,67,74,76],.095,.12)]:
        for j,n in enumerate(chord):
            phase = tau*440*2**((n-69)/12)*t
            y = np.zeros_like(t)
            for h,g in enumerate([1,.32,.14,.06,.023],1):
                a = phase*h*(1+.00017*h*h)
                y += g*(.6*np.sin(a)+.4*np.sin(a*1.0023))*np.exp(-t*(1.65+.67*h))
            add(at+.019*j,y*level*(1-np.exp(-130*t)),pan)
    u=t[:8200]
    for at,pan,amp in [(.45,-.3,.044),(1.08,-.22,.065),(2.05,-.14,.031),
                       (2.53,0,.023),(3.01,.23,.021),(4.38,-.12,.05)]:
        noise = np.diff(np.convolve(rng.normal(size=len(u)),np.hanning(13),mode='same'))
        add(at,amp*noise*np.sin(pi*u[:-1]/u[-1])**3,pan)
    for at,f in [(.43,612),(.56,475),(4.5,364)]:
        add(at,.1*np.sin(tau*f*t)*np.exp(-57*t)*(1-np.exp(-1200*t)),-.15)
    stereo *= np.clip((6-np.arange(len(stereo))/rate)/.37,0,1)[:,None]
    with wave.open(str(target),'wb') as out:
        out.setparams((2,2,rate,0,"NONE",""))
        out.writeframes((stereo*(21500/np.max(np.abs(stereo)))).astype('<i2').tobytes())
