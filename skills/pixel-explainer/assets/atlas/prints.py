"""Eight original short films. Coordinates are in a 960 by 540 drawing space."""
from math import cos,sin,pi,atan2,degrees,hypot
from functools import lru_cache
from random import Random
import re
import numpy as np
import skia

tau=2*pi
cream='fff0ce'
ink='211e2a'
white='fff9e8'

def sm(t,a,b):
    v=min(1,max(0,(t-a)/(b-a)))
    return v*v*(3-2*v)

def turn(x,y,deg):
    a=deg*pi/180
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)

def blink(t,*at):
    return max(.06,min(1,min(abs(t-x) for x in at)*9))

@lru_cache(None)
def color(s):
    return int(('ff'+s) if len(s)==6 else s,16)

@lru_cache(4096)
def paint(s,w=0):
    p=skia.Paint(AntiAlias=True,Color=color(s))
    if w:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeWidth(w)
    return p

def rect(x,y,w,h,s):
    c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),paint(s))

def grad(y0,y1,*cols):
    p=skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear([(0,y0),(0,y1)],list(map(color,cols))))
    c.drawRect(skia.Rect.MakeXYWH(-200,y0,1400,y1-y0),p)

def halo(x,y,r,s='bbfff0a0'):
    p=skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((x,y),r,[color(s),color(s)&0xffffff]))
    c.drawCircle(x,y,r,p)

def e(x,y,a,b,s,w=0):
    if a>0 and b>0:
        c.drawOval(skia.Rect.MakeXYWH(x-a,y-b,2*a,2*b),paint(s,w))

def o(x,y,r,s,w=0):
    if r>0:c.drawCircle(x,y,r,paint(s,w))

def l(x,y,u,v,s,w=1):
    c.drawLine(x,y,u,v,paint(s,w))

def g(x=0,y=0,r=0,a=1,b=None):
    c.save()
    c.translate(x,y)
    if r:c.rotate(r)
    c.scale(a,a if b is None else b)

def end():
    c.restore()

def poly(s,*xy,w=0):
    p=skia.Path()
    p.addPoly(list(zip(xy[::2],xy[1::2])),not w)
    c.drawPath(p,paint(s,w))
    return p

@lru_cache(5500)
def svg(d):
    p=skia.Path()
    parts=re.findall(r'[MLQCZ]|-?(?:\d*\.\d+|\d+)(?:e[+-]?\d+)?',d)
    i=0
    while i<len(parts):
        if parts[i].isalpha():
            op=parts[i]; i+=1
            if op=='Z':p.close();continue
        n=6 if op=='C' else 4 if op=='Q' else 2
        vl=map(float,parts[i:i+n]); i+=n
        if op=='M':p.moveTo(*vl);op='L'
        elif op=='L':p.lineTo(*vl)
        elif op=='Q':p.quadTo(*vl)
        else:p.cubicTo(*vl)
    return p

def d(s,path,w=0):
    p=svg(path)
    c.drawPath(p,paint(s,w))
    return p

def mask(path):
    c.save()
    c.clipPath(svg(path) if isinstance(path,str) else path,True)

def leaf(x,y,r,a,b,s,z=None):
    g(x,y,r,a,b)
    d(s,'M0 0Q0.42-1 1 0Q0.44 1 0 0')
    if z:d(z,'M0 0Q0.42-1 1 0')
    end()

def blossom(x,y,a,s,z,n=6,r=0):
    g(x,y,r,a)
    for i in range(n):
        c.rotate(360/n);e(.57,0,.52,2.34/n,s)
    o(0,0,.29,z);end()

def star(x,y,r,s,n=4,ratio=.25,rot=0):
    poly(s,*[v for i in range(n*2) for v in (x+cos(rot+i*pi/n)*r*(ratio if i%2 else 1),y+sin(rot+i*pi/n)*r*(ratio if i%2 else 1))])

def spiral(x,y,r,rot,s,w=2,num=1.65):
    poly(s,*[v for i in range(52) for v in (x+r*(1-i/53)*cos(rot+tau*i/51*num),y+r*(1-i/53)*sin(rot+tau*i/51*num))],w=w)

# Multi-scale brush pigment with dry skips, locked to the paper.
@lru_cache(2)
def grain(stroke):
    from PIL import Image
    q=np.random.default_rng(21)
    def noise(w,h):
        ar=q.normal(size=(h,w)).astype('float32')
        return np.asarray(Image.fromarray(ar).resize((1440,810),Image.Resampling.BILINEAR))
    f=noise(1440,810)*11+noise(590,352)*7+noise(130,90)*6+noise(54,39)*4
    if stroke:
        u=noise(158,700)
        f+=np.roll(u,30)*10+24*(noise(312,625)>1.55)
    a=np.clip(128+f,0,255).astype('uint8')
    v=np.where(a>128,255,0).astype('uint8')
    ar=np.stack((v,v,v,np.clip(abs(f)*1.82,0,255).astype('uint8')),axis=2)
    return skia.Image.fromarray(ar)

def pigment(alpha,stroke):
    p=skia.Paint(Alphaf=alpha)
    c.drawImageRect(grain(stroke),skia.Rect.MakeWH(960,540),skia.SamplingOptions(skia.FilterMode.kLinear),p)

@lru_cache(4)
def painting(fun):
    global c
    main=c
    sur=skia.Surface(1728,972)
    c=sur.getCanvas();c.scale(1.8,1.8)
    fun()
    c=main
    return sur.makeImageSnapshot()

def cached(fun):
    c.drawImageRect(painting(fun),skia.Rect.MakeWH(960,540),skia.SamplingOptions(skia.FilterMode.kLinear))

def draw(canvas,key,t):
    global c
    c=canvas
    save=c.getSaveCount()
    c.save()
    globals()['film'+key](t)
    c.restoreToCount(save)
    pigment(*{'101':(.55,True),'106':(.58,True),'111':(.68,False),'201':(.91,True),
              '203':(.28,False),'209':(.68,False),'210':(.62,True),'213':(.51,False)}[key])

def film101(t):
    bg='fff7ea'; red='f14a19'; deep='bf2f20'; navy='17365b'; blue='087e81'; yellow='ffb409'; skin='ffb380'
    c.clear(color(bg))
    a=t*4.7; j=2.8*sin(2*a)
    # Wheel contact and brush trails.
    e(495,487,363,7,'51355472')
    for i in range(27):
        x=(i*203.4-t*490)%1150-130
        l(x,493-10*cos(i),x+20+58*(1+sin(i)),491-10*cos(i),'60335579',1.2)
    for x in (304,691):
        e(x,487,53,3,'80304c63')
        g(x,369,degrees(t*490/118))
        o(0,0,113,ink,10);o(0,0,106,blue,2.5)
        for i in range(17):
            c.rotate(360/17);l(0,0,20,103,'99404651',1.2)
        l(78,-38,87,-42,yellow,7)
        o(0,0,11,navy);o(0,0,6,yellow);end()
        d(blue,f'M{x-111} 308Q{x} 158 {x+112} 308',6)
    def pedal(phi,back):
        x=457+57*cos(phi);y=371+57*sin(phi)
        # The sole pivots about the pedal. Solve the knee from the two fixed leg lengths.
        tilt=8*sin(phi+.35)
        dx,dy=turn(-13,-17,tilt)
        hx,hy=389,219+j
        ax,ay=x+dx,y+dy
        u,v=ax-hx,ay-hy
        dist=hypot(u,v)
        reach=(dist*dist+113**2-118**2)/(2*dist)
        bow=max(0,113**2-reach**2)**.5
        kx=hx+(u*reach+v*bow)/dist
        ky=hy+(v*reach-u*bow)/dist
        l(457,371,x,y,navy,6)
        g(x,y,tilt)
        l(-21,1,24,1,ink,6)
        end()
        l(kx,ky,ax,ay,skin,24)
        dx,dy=turn(-13,-9,tilt)
        g(x+dx,y+dy,tilt)
        d(navy,'M-13-17L9-16Q21-6 44 0Q51 3 47 9L-18 10Z')
        d(white,'M-18 7L48 6L47 11L-18 11Z')
        for i in (12,20,28):l(i,-6,i-3,0,white,2)
        end()
        col='e28b13' if back else yellow
        l(hx,hy,kx,ky,col,64)
        g(kx,ky,degrees(atan2(ay-ky,ax-kx)))
        poly(col,-17,-30,76,-25,76,25,-17,31)
        poly('a55925' if back else 'f28d15',-7,22,76,12,76,25,-17,31)
        poly('ffcf53',67,-27,82,-27,82,26,67,26)
        l(81,-24,83,23,cream,3);end()
        l(413,220+j,kx,ky+13,'65a56417',2)
    pedal(a+pi,True)
    poly(blue,304,369,399,261,457,371,304,369,w=9)
    l(390,247,457,371,blue,11)
    d(navy,'M304 357L455 340M304 381L455 403',3)
    o(304,369,12,navy,3)
    d(blue,'M457 371Q570 376 649 239L691 369',11)
    l(656,257,626,173,ink,6)
    l(355,248,424,248,ink,14);l(624,171,587,172,ink,11)
    o(457,371,33,'fff6de');o(457,371,33,navy,5);o(457,371,19,blue,4)
    for i in range(5):
        g(457,371,degrees(a)+72*i)
        l(0,0,23,0,navy,3)
        end()
    l(691,369,776,269,navy,3)
    l(691,369,682,269,navy,3)
    d(navy,'M652 234L668 268L787 268',5)
    o(630,159,10,yellow);l(619,163,641,163,navy,4)
    # Flower market basket.
    q=Random(51)
    for i in range(26):
        x=q.uniform(653,818); y=q.uniform(81,193)
        nod=sin(t*5.4+.05*y+i*.32)
        x+=(y-230)*.085*nod
        y+=3*nod
        l(719,248,x,y,blue,2)
        leaf((x+719)/2,(y+248)/2,q.uniform(-168,-10),47,18,q.choice([blue,'42ad78',navy]))
        rad=q.uniform(7,21)
        blossom(x,y,rad,q.choice([red,yellow,'e04b70',blue]),cream,q.choice([5,8]),i+14*nod)
        if rad>13:
            for n in range(6):
                o(x+.39*rad*cos(n*pi/3),y+.39*rad*sin(n*pi/3),1.2,cream)
    poly('da813b',656,194,804,194,786,271,680,271)
    for i in range(12):l(659+i*13,196,682+i*9.2,269,'ffc054',4)
    for i in range(5):l(658+i*5,198+i*15,802-i*3.8,198+i*15,'ac542b',3)
    poly('60924a21',657,196,710,196,697,270,680,270)
    for i in range(5):
        for n in range(i%2,12,2):
            u=660+n*12.8+(1.7-n*.57)*i
            l(u,195+i*15,u+1,202+i*15,'ffda85',3)
    l(655,194,805,194,'ec9933',9)
    # A tied market ribbon wraps the lip. Its split ends lag the stems.
    g(695,197,7*sin(5*t))
    v=9*sin(t*5-1)
    d(deep,f'M0 1Q-26 31-75 {26+v}L-57 {33+v}L-64 {43+v}Q-12 36 1 7')
    d(red,f'M5 1Q-8 34-43 {53+v}L-29 {51+v}L-26 {60+v}Q4 34 8 2')
    for side in (-1,1):
        g(0,0,0,side,1)
        d(red,'M-2 2C19-34 54-5 23 3Q6 6-2 2')
        d(deep,'M5 1Q27-12 31-4Q29 2 5 1');end()
    o(0,0,7,deep);o(-2,-1,5,red);end()
    pedal(a,False)
    # Striped pullover, articulated arms.
    g(421,160+j,-6)
    sweater='M-78 56Q-58-23 2-54Q31-58 41-29Q45 4-7 78Q-45 87-78 56'
    d(navy,sweater);mask(sweater)
    for i in range(9):
        y=-43+i*16;d('fff2cc',f'M-108 {y-42}Q-32 {y+18} 58 {y+9}',7)
    end()
    d(red,'M-17-42L30-62L46-35L-2-18Z')
    d(deep,'M-1-39L-31-50L-29-14L10-37')
    end()
    for i in range(2):
        g(412,120+j)
        y=-27+48*i+20*sin(t*6+i)
        d(deep if not i else red,f'M22 5C-77-38-146 {y+40}-289 {y-8}L-245 {y+20}L-267 {y+32}Q-138 {y+66} 22 14')
        d('ffae35',f'M14 8Q-137 {y+61}-246 {y+16}',2)
        end()
    l(496,177+j,594,173,skin,20)
    l(444,139+j,516,180+j,navy,31)
    for i in range(5):l(451+i*14,126+j+8*i,438+i*14,151+j+8*i,cream,6)
    e(596,172,18,12,skin)
    for i in range(3):l(593+i*5,177,595+i*5,182,'be6748',1.6)
    # Hair, ear, face, and a nose-to-nose encounter.
    mt=sm(t,1.6,3.23)-sm(t,4.43,5.62)
    tilt=-2-13*mt
    g(458,78+j,tilt)
    l(-18,39,-5,13,skin,22)
    d(ink,'M17-30C-34-77-100-1-53 31Q-26 45 0 16')
    # Vary the length, bend and phase of each lock as the head turns.
    for i in range(4):
        y=-37+14*i+12*sin(6*t+i*.66)
        v=12*sin(6*t+i*.66+1.7)
        h=155+17*sin(4*i+t*2)
        d(ink,f'M-14-30C-77-59-103 {y+26+v} {-h} {y}Q-122 {y+39+v} -36 14')
        d('70514a',f'M-43-19Q-112 {y+28+v} {5-h} {y+5}Q-112 {y+35+v} -43-19')
    g(-61,-17,-16)
    l(0,-3,9,17,yellow,3);blossom(0,-3,11,red,yellow,5);end()
    d(skin,'M-16-35Q25-48 33-8L46 2Q46 6 35 6Q34 43-5 30L-23 9Q-34 8-36-5Q-37-17-24-11Z')
    e(3,11,12,8,'f58266');o(-27,12,10,yellow)
    for i in range(3):l(-3+i*4,10,-5+i*4,15,deep,.8)
    d(ink,'M-34-6Q-38-50 9-42Q11-22-21-8L-9-27Q-12-11-23 2')
    eye=blink(t,1.18,3.52,5.24)
    e(20,-5,8,9*eye,white)
    gaze=sm(t,4.12,4.8)-sm(t,4.8,5.56)
    e(23+mt,-5+(1.7*mt-4*gaze)*eye,3.7,6*eye,ink)
    e(24+mt,-5+(mt-4*gaze-2)*eye,1.3,1.3*eye,white)
    d(ink,'M11-18Q15-23 23-21',2.4)
    d(deep,'M20 14Q25 19 32 14',2)
    end()
    # Keep open wings above and to the right of the lifted nose.
    nx,ny=turn(46,3,tilt)
    near=sm(t,.49,3.21)
    away=sm(t,4.12,5.97)
    x=800*(1-near)+(458+nx+25)*near+488*away+9*sin(6*t)*(1-near)
    y=112*(1-near)+(78+j+ny-5)*near+sin(t*4.6)*(30-27*near)-42*away-16*sin(tau*away)
    g(x,y,23+9*sin(t*6)-47*sm(t,3.83,4.37))
    for k in [-1,1]:
        g(0,0,0,k*(.24+.76*abs(sin(t*14)))+sin(t*14)*.12,1)
        d('502978','M0 0C1-47 56-44 25-9Q35 24 0 0')
        d('9154cc','M2-5Q9-41 29-32Q35-22 2-5M4-3Q32-10 19 5Q11 5 4-3')
        o(18,-22,6,'ff99aa');o(14,0,3,cream)
        d('e5b2ed','M2-4L12-24M3-5Q19-13 28-15M3-2L20 4',1.2)
        o(18,-22,3,'732b75');o(19,-23,1.5,cream)
        for i in range(3):o(29-2*i,-27+6*i,1.5,cream)
        end()
    l(0,6,0,-12,ink,3)
    d(ink,'M0-11Q-3-20-8-19M0-11Q4-20 9-19',1.4)
    end()
    for i in range(18):
        x=(i*361-t*152)%1120-90
        y=(183*i+40*sin(i+t*2))%478
        size=1-sm(x,209,280)+sm(x,770,841)
        if size:leaf(x,y,143*i+t*130,27*size,11*size,[yellow,red,blue][i%3])


def film106(t):
    bg='ffd781'; red='fc493f'; shadow='151733'; indigo='333263'; violet='55508c'
    c.clear(color(bg))
    q=Random(4)
    s=sm(t,.5,3.7)-.44*sm(t,4.1,6)
    g(480,270,0,1+.093*s);c.translate(-480,-270)
    o(615,139,186,'fff1af')
    for i in range(20):
        x=653+i*23;y=q.randint(145,345)
        poly('f57e50',x-100,529,x,y,x+36,y-35,x+32,519)
        for j in range(6):
            o(x+q.randint(-27,30),y+q.randint(-57,33),q.randint(14,40),'f57e50')
    for i in range(9):
        x=q.randrange(28,1037)
        if 443<x<720:continue
        poly(red,x-18,540,x-26,254,x-22,275,x+22,220,x-14,298,x+15,540)
        for j in range(15):
            leaf(x,q.randint(248,353),q.randrange(-171,-8),q.randint(22,110),q.randint(16,61),red)
    # The striped sentinel.
    breath=sm(t,2,3.18)-sm(t,3.94,5.1)
    tx,ty,rot=-54+52*s,-64+50*s+2.2*sin(3*t),3*s
    follow=sm(t,.45,2.98)-sm(t,4.05,5.63)
    g(tx,ty,rot)
    d(shadow,'M-80-80L536-70Q469-11 482 37Q539 62 583 157L687 306L659 370Q587 413 501 365L442 412L458 364Q348 439 222 460L256 420L-30 571Z')
    d(indigo,'M-14 379L125 269L-16 317L-37 125L178 39L494-27L392 58L167 111L333 99L311 132L141 165L245 171L88 257L217 229Z')
    d('29254a','M238 189Q329-28 208-33Q86-20 155 163L166 104Z')
    d(violet,'M219 127Q258-17 183 11Q147 35 205 103L192 36Z')
    d(indigo,'M592 180L687 306L651 355L575 339L554 327L481 339L530 277L487 234L547 269L516 194Z')
    d(violet,'M612 252L685 306L659 369Q628 393 542 373L561 349L504 365L548 313L541 342L589 314L577 336Z')
    poly(shadow,627,298,687,306,678,335,656,346,657,326)
    poly(red,627,298,684,307,665,312)
    poly('ffaf59',633,294-23*breath,686,306,651,301)
    poly('ffdf94',684,307,656,355+8*breath,679,321)
    poly('ff8154',669,308,678,309,672,313+4*breath)
    d(shadow,'M655 344Q637 372 590 364L625 358L609 358Z')
    d('ffd591','M658 368L687 306L680 338Z')
    for j in range(5):
        g(544-j*17,310+j*10,j*7-22+2*sin(t*3-.3*j))
        d('cca5a6d7','M0 0Q-143 0-274 58',1.6)
        o(0,0,3,shadow);end()
    for j in range(3):
        g(300-j*37,251+j*52,9*j)
        d(indigo,'M-66-38Q11 33 125-1Q89 48-26 29L9 21Z')
        end()
    for j in range(3):
        g(457+j*34,49+19*j,12*j)
        d(violet,'M-32-40L-8 45L-43 5L12 92L-6-23')
        end()
    # Cut the iris and the reflected spark to the aperture of the lid.
    g(437,193,-22)
    lid=1-blink(t,1.26,4.12)
    d('a63041','M-105-75Q-56 39 84 24Q-57 48-105-75')
    g(0,0,0,1,1-.35*lid)
    d('c13941','M-103-73Q-82 65 84 25Q-12 5-103-73')
    aperture=f'M-98-64Q-57 40 76 24Q{51-108*lid} {-51+91*lid}-98-64'
    d('ff573d',aperture);mask(aperture)
    g(-12+13*follow,-11+18*follow)
    d('ff993f','M-33-52L52-42L60-8L21 21L-10 13Z')
    d('df3731','M-29-36L18-27L-18-23L-2-14Z')
    poly(shadow,4,-36,43,-19,29,22,13,3)
    star(29,-6,5+6*breath,cream,4,.37,.41)
    o(21,-1,2,white)
    end()
    d('ffc061','M-88-57Q-2-45 49 8Q-5-25-88-57')
    end();end();end()
    d(violet,'M345 118L424 132L412 109L504 177Q429 124 345 118')
    end()
    poly(indigo,0,472,140,446,354,492,678,480,753,424,937,393,1000,370,1000,550,-10,550)
    poly(shadow,496,556,717,438,836,416,781,448,1022,397,1000,560)
    for i in range(45):
        x=q.randint(-30,1010)
        leaf(x,q.uniform(501,581),q.randint(-170,-12),q.randint(54,138),q.randint(9,38),q.choice([shadow,indigo,'cd3546',red]))
    # Stance feet hold their world coordinates until the opposite pair lands.
    stride=sm(t,.14,2.18)
    ox=809-33*stride
    oy=416-(ox-776)*.185+2*sin(4*pi*stride)
    g(ox,oy,0,1.04)
    for i,x in enumerate((-24,22,-9,35)):
        step=sm(t,.13+i*.45,.75+i*.45)
        foot=(809-33*step-ox)/1.04+x
        ground=(424-(ox+foot*1.04-756)*.18-oy)/1.04
        lift=sin(step*pi)
        h=ground-14*lift
        knee=x+(foot-x)*.42+(-9*lift if x<0 else 9+3*lift)
        e(foot,ground,9-6*lift,1.6,shadow)
        poly('e5a663' if i<2 else white,x-5,-51,x+9,-51,knee+4,-20-5*lift,foot+2,h,foot-3,h,knee-3,-20-5*lift)
        poly(shadow,foot-3,h-4,foot+2,h-4,foot+3,h,foot-7,h+2)
    d('f9cf83','M-40-62L-23-48L31-40L24-31L-16-42')
    d(white,'M-56-99L-26-98Q-18-66 16-72Q48-79 46-53Q45-24 24-33L-14-46Q-39-40-42-58Z')
    leaf(32,-67,-34+13*sin(5*t),26,13,white)
    for i in range(3):poly('ffce82',-6+i*10,-62,1+i*10,-64,-3+i*10,-57)
    nod=5*(sm(t,2.13,2.94)-sm(t,3.12,3.71))
    g(-43,-93,13*s-nod)
    for i in (0,12):
        g(i,0,i+7,.78+i*.024)
        d('8f493c' if i==0 else shadow,'M-3-10Q-12-56 24-76Q-6-49 2-12M-2-37L-29-58L0-42M6-52L-5-79L1-49M8-63L26-59L5-59')
        end()
    g(0,-9,-24+23*(sm(t,3.45,3.63)-sm(t,3.63,4.21)))
    leaf(0,0,0,34,15,white)
    leaf(3,0,0,23,6,'efa648');end()
    d(white,'M-38-3L-13-18L5-15L9 0L-14 6L-37 5Z')
    o(-38,1,3,shadow);e(-12,-6,3,3*blink(t,2.14,4.73),shadow)
    d('efa648','M-37 4L-23 4L-10 2L-23 6L-34 6Z')
    end();end()
    # A small ember floats midway between the two moving silhouettes.
    a,b=turn(687,306,rot)
    u,v=turn(-38,1,13*s-nod)
    midx=(a+tx+ox+1.04*(u-43))/2
    midy=(b+ty+oy+1.04*(v-93))/2
    rise=sm(t,4.05,6)
    fall=sm(t,.11,2.96)
    x=midx+19*sin(3*t)*(1-fall)+47*rise
    y=midy-(1-fall)*231-301*rise
    halo(x,y,52)
    star(x,y,9+3*sin(7*t),white,4,.27,.6*(1-fall+rise))
    o(x,y,3,cream)
    for i in range(29):
        x=(q.uniform(0,1150)-97*t)%1150-100
        y=(q.uniform(0,640)+46*t+20*sin(3*t+i))%640-40
        clear=sm(hypot(x-691,y-302),103,149)*sm(hypot(x-425,y-185),72,120)
        length,width=q.uniform(8,37),q.uniform(4,14)
        if clear:leaf(x,y,136+20*sin(3*t+i),length*clear,width*clear,red if i%4 else 'ffa83b')
    end()

def paper(s,path):
    g(3,6)
    d('73071a28',path,3);d('63071a28',path)
    end();d('ffeac2',path,2);d(s,path)

def night():
    grad(0,540,'0b2143','215786','12233e')
    q=Random(324)
    for i in range(92):
        x=q.randrange(14,946);y=q.randrange(14,258)
        star(x,y,q.choice([2,3,5,8]),'ffdc89',5,.46,-1.5)
    o(722,115,72,'112744')
    o(718,111,72,'ffdf91');o(718,111,68,'ffba43')
    d('ffe198','M758 56C679 39 662 163 769 153C727 207 638 159 652 96Q677 14 758 56')
    for x,y,r in [(732,73,8),(741,84,4),(721,132,11),(708,119,5),(753,110,3)]:
        o(x+1,y+2,r,'ffdf94');o(x,y,r,'eda344')
    for k in range(3):
        for i in range(6):
            x=i*216-63*k;y=q.randrange(116,192)+44*k
            g(x,y)
            paper(['6482a1','3d6380','21465a'][k],'M-191 181L-79 91L-54 79L0 0L47 37L65 67L127 101L194 222L-190 235Z')
            d('f8e9c9','M-54 79L0 0L47 37L65 67L23 43L14 59L-8 42')
            end()
    for j in range(125):
        x=q.randrange(965);y=297+19*sin(.018*x);h=q.randrange(9,58)
        poly('102f40',x-h*.23,y+19,x,y-h,x+h*.34,y+20)
    for x,y in [(187,282),(242,290),(805,283),(866,288)]:
        g(x,y);paper('fbd7a0','M-24-9L20-9L20 25L-24 25Z')
        paper('ac472f','M-36-6L-8-33L30-6Z');rect(-16,2,9,17,'6f3b3d');rect(0,1,10,8,'ff8b25')
        end()
    paper('236481','M-30 299Q501 328 980 298L980 580L-30 580Z')

def film111(t):
    t=int(t*12)/12
    cached(night)
    q=Random(55)
    for i in range(105):
        x=q.uniform(0,991);y=q.uniform(311,532)
        e(x+13*sin(2*t+i),y,q.uniform(8,71),q.uniform(.5,2.6),'8bc8cc' if abs(x-716)>83 else 'ffd278')
    # Paper cutouts pass through a single horizontal slit at the waterline.
    jump=max(0,min(1,(t-1.41)/3.12))
    shore=402
    fishx=531+jump*316
    fishy=509-1284*jump*(1-jump)
    angle=degrees(atan2(1284*(2*jump-1),316))
    # Mirror the pose on separate strips of lacquered paper. The reflection
    # foreshortens at the apex, touching the same slit on entry and exit.
    if 0<jump<1:
        cut=skia.Path()
        for i in range(13):
            cut.addRect(skia.Rect.MakeXYWH(490,shore+2+i*5,432,2+i%2))
        mask(cut)
        g(fishx,shore+.29*(shore-fishy),0,.98,-.29)
        c.rotate(angle)
        g(-35,2,14*sin(10*t))
        d('b9dc6e32','M0-5L-51-33Q-39 0-54 31L0 7Z')
        end()
        d('c4ffa536','M-42 0Q9-50 68 0Q21 41-42 6Z')
        d('ddffe384','M-38 2Q16 13 64 0Q12 44-38 2')
        end();end()
    if 0<jump<1:
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(0,0,960,shore))
        g(fishx,fishy,angle)
        g(-35,2,14*sin(10*t))
        paper('ed631d','M0-5L-51-33Q-39 0-54 31L0 7Z')
        d('ffc349','M-8 1L-44-25L-29-2L-46 21Z')
        d('ffe2a0','M-12 0L-44-20M-14 4L-43 21',2)
        end()
        paper('eb5b24','M-21-14L-9-41Q21-40 31-12Z')
        d('ffbc4d','M-12-19L-6-36M-3-24L4-36M7-22L14-31',2)
        paper('fa9a23','M-42 0Q9-50 68 0Q21 41-42 6Z')
        d('ffe384','M-38 2Q16 13 64 0Q12 44-38 2')
        d('bc4320','M24-18Q10-1 26 16',2)
        for i in range(4):
            for j in range(3):
                a=i*10-24; b=j*8-12+abs(i-2)*2
                d('fff3ba',f'M{a} {b}Q{a-7} {b+4} {a} {b+8}',1.5)
        g(18,5,8*sin(7*t));paper('eb6121','M0 0Q-24 3-35 25Q-6 27 0 0');end()
        o(39,-7,8,white);o(41,-8,5,ink);o(43,-10,1.6,white)
        end();end()
    for x,h in [(559,1.49),(819,4.02)]:
        v=min(1,max(0,(t-h)/1.64))
        for i in range(3):
            if 0<v<1:e(x,shore+2,137*v-i*21,18*v-i*3,'fff0bd',3*(1-v))
        for i in range(15):
            z=i/14-.5
            a=v*(1.32+.3*cos(i))
            if 0<a<1:
                leaf(x+z*252*a,shore-(48+59*sin(i*5)**2)*4*a*(1-a),-78+172*a,22*(1-a),11*(1-a),'ffedc9')
    boatx=304+t*29
    boaty=382+7*sin(t*2.8)
    rock=3.5*sin(t*3)+4*sin((t-4.2)*7)*(sm(t,4.2,4.6)-sm(t,4.6,5.82))
    e(boatx,boaty+45,128,12,'7d092337')
    for i in range(5):
        e(boatx+sin(t*3+i)*17,boaty+54+i*6,95-i*16,2,'87ffd38c')
    # Red fox folded against a paper boat.
    g(boatx,boaty,rock)
    flick=sm(t,1.54,2.4)-sm(t,3.61,4.2)
    g(-17,-15,-6+17*flick+2*sin(4*t));c.translate(17,15)
    tail='M-17-15Q-43-118-143-153Q-150-35-17-15'
    paper('bb3e21',tail);mask(tail)
    d('eb6229','M-149-159L-10-50L-17-15Q-126-48-149-159')
    d('ffedbf','M-155-162L-69-130L-73-98L-104-105L-97-82Q-114-74-156-71Z')
    d('dfbc80','M-143-153L-104-105L-98-82L-143-153')
    end();end()
    paper('ee5924','M-83-3Q-88-84-29-104L-10-145L46-102L38 7Z')
    d('ffefca','M-8-78L49-106L30-15L-12-15Z')
    look=degrees(atan2(fishy-(boaty-122),fishx-boatx))
    g(6,-122,max(-22,min(16,look*.76))-rock)
    g(-46,-30,-13*(sm(t,1.39,1.67)-sm(t,1.67,2.14)));c.translate(46,30)
    paper('ed5923','M-66-73L-9-31L-64-12Z')
    d('602b31','M-55-55L-29-34L-56-22Z');end()
    g(39,-32,17*(sm(t,4.1,4.36)-sm(t,4.36,4.87)));c.translate(-39,32)
    paper('ed5923','M8-29L48-86L64-21Z')
    d('602b31','M31-43L47-68L54-29Z');end()
    paper('ed5923','M-65-27L-20-40L22-45L64-24L112 4L26 43L-65-4Z')
    d('cf4c25','M-65-27L22-45L12 6L-65-4Z')
    paper('fff0c8','M-66-7Q-27-31 16 12Q43-16 100 3L110 6L26 44Z')
    o(108,4,10,ink);o(111,1,2.6,white)
    d('744136','M47 22Q68 23 81 12',2)
    for x in (-3,48):
        eye=blink(t,1.29,4.5)
        e(x,-11,5,8*eye,ink)
        e(x+1,-11-2*eye,1.7,2*eye,white)
    d('90431f','M28 21L4 29M32 25L11 39M66 14L94 24M69 11L101 15',1.1)
    e(-20,2,10,6,'f69f7e');end()
    paper('df8e25','M-34-84L-95-56L-74-51L-82-38L-27-61Z')
    paper('e4a532','M-52-96L50-82L46-57L-52-69Z')
    for i in range(5):l(-43+i*19,-91+i*2,-46+i*19,-71+i*2,white,3)
    paper('fff9df','M-60-22L-11-81L50-3Z')
    paper('cdb58c','M-181-63L0-5L169-59L78 48L-102 48Z')
    paper('fff2d1','M-181-63L102 39L-99 47Z')
    paper('f5daab','M-42 42L169-59L102 44Z')
    d('b2936a','M-98 44L-58-13L-43 41M103 42L76-8',1.5)
    paper('ed6428','M36-56L57-49L80-15Q90 10 65 0L49-22Z')
    d('522f30','M59-7Q70-19 80-15Q92 11 65 0Z')
    for i in range(3):l(68+i*6,-7,70+i*6,0,'a56243',1.3)
    end()
    for side in [0,1]:
        g(960*side,540,0,1-2*side,1)
        paper('102c39','M-30-160Q52-25 348-41L459 22L-30 20Z')
        for i in range(15):
            x=i*21;h=-110+48*sin(.1*i)+20*sin(14*i)
            g(x,h+48);l(0,0,-18,-63,'c5a258',2)
            for j in range(3):
                leaf(-j*6,-20*j,-146+2*sin(t+i),43,21,*[('d9632c','ff9c39'),('3f7870','83b080'),('cb3b1c','ef7532')][(i+j)%3])
                leaf(-j*6,-20*j,-49,37,18,'428575','7dac7b')
            if i%4==1:blossom(-18,-63,19,cream,'ef8b19',5,i)
            end()
        end()
    for i in range(13):
        x=(i*234+53*t)%1060-20
        y=(i*117+52*t+14*sin(i+t*2))%570-25
        if i in (5,10):x+=69
        leaf(x,y,55*t+47*i,26,14,'fd9e38','e5602b')


r_blue='193eca'; r_pink='ff4e92'; r_violet='702caa'; r_orange='ff7713'; r_cream='fff0ce'

def riso_sky():
    blue=r_blue;pink=r_pink;violet=r_violet;orange=r_orange
    c.clear(color('ffecc7'))
    q=Random(51)
    o(652,178,168,orange)
    for x,y,k in [(97,92,.94),(355,187,.55),(882,116,.68),(-36,204,1.3),(505,89,.21),(762,213,1.2)]:
        g(x,y,0,k)
        for j in range(8):
            u=-80+j*19
            e(u,-j%2*4-7,50+j*5,8+q.uniform(0,20),'ceff5083')
        for j in range(4):l(-104,20+j*5,q.uniform(30,160),19+j*5,pink,1.9)
        end()
    for j in range(2):
        g(0,225+j*40,0,1,.63 if j else 1)
        for x in range(-200,1120,114):
            y=q.uniform(-48,44)
            g(x,y)
            poly([pink,blue][j],-155,104,-30,14,0,0,52,37,67,33,172,114,170,170,-145,170)
            d('ffdfc3','M-140 98L0 0L40 28L16 19L24 35L-5 17L-35 48L-29 25')
            for i in range(23):
                u=q.randrange(12,125)
                l(u,u*.8,u-50,u*1.02,'62ffe6c5',1.4)
            end()
        end()
    rect(0,304,960,230,cream)
    for i in range(115):
        x=q.uniform(-99,1001);y=q.uniform(304,397)
        e(x,y,q.uniform(20,134),q.uniform(.45,4),orange if abs(x-636)<153 else q.choice([blue,pink,cream]))
    # Speckled offset halftone. The screen is straight on the broad sun.
    for y in range(0,540,5):
        for x in range(2*(y%2),960,5):
            o(x,y,q.uniform(.3,1.37),'66fff7e6')

def film201(t):
    blue=r_blue;pink=r_pink;violet=r_violet;orange=r_orange
    cached(riso_sky)
    q=Random(17)
    v=sm(t,.39,5.64)
    y=501-335*sin(pi*v)+156*sm(v,.74,1)
    # Keep the whale clear of the rider through the leap.
    # Large breaching humpback tucked behind the foreground rollers.
    c.save();c.clipRect(skia.Rect.MakeXYWH(0,0,960,344))
    g(690+72*v,y-4,-34+75*v,.82)
    path='M-252 35Q-179 54-83-20Q-70-43-105-53Q-84-65-46-45C3-78 110-82 174-61Q282-18 168 51Q72 119-81 57Q-177 18-243 58Z'
    g(-5,3);d(pink,path);end();d(blue,path)
    # Sweep the tips clear of the rider. Ink the ribs on the rotating flukes.
    g(-241,45,6*sin(t*4)+9*sin(pi*v),.84+.16*sm(v,.47,.73),1)
    d(blue,'M7-12Q-18-96-136-74Q-104-72-83-34Q-65-9-21-2Q-97 0-148 64Q-50 27-26 54Q2 49 7-12')
    d(pink,'M-27-9Q-102-35-98-66Q-88-29-27-9M-132 58Q-64 5-18 20Q-52 12-132 58')
    d(violet,'M-3 0Q-30-72-136-74Q-42-83-3 0M-5 0Q-55 8-140 60Q-59 20-5 0')
    for j in range(4):
        d(cream,f'M{-41-9*j} {-37-6*j}L{-36-9*j} {-32-6*j}M{-32-10*j} 29L{-39-10*j} 32',1.8)
    end()
    d(pink,'M-156 34Q-11-9 125-32Q0 1-6 47L-52 38Q-87 22-156 34')
    mask(path)
    d(cream,'M-113 39Q-16 69 106 14Q194-2 219-26Q222 18 164 55Q59 122-113 39')
    mask('M-113 39Q-16 69 106 14Q194-2 219-26Q222 18 164 55Q59 122-113 39')
    for i in range(6):
        d(violet if i<3 else pink,f'M{-114+i*22} 42 Q{139+i*8} {53+19*i} 223 {-26+2*i}',1.9)
    end()
    for i in range(5):
        for j in range(28):
            a=j*7-36+3*(i%2)
            o(a, -62 +.00091*(a-83)**2+5.2*i,2-i*.33,'92ffdcad')
    for i in range(175):
        x=q.uniform(-250,223);h=q.uniform(-83,61)
        e(x,h,q.uniform(.4,2.1),q.uniform(.5,1.5),q.choice(['99ffede6','90ff4089']))
    end()
    d(blue,'M106 15Q191 3 214-27',3.4)
    for i in range(6):
        e(150+10*i,-51+1.06*i*i,4.4,2.6,cream)
    g(105,-2,0,1,blink(t,3.62))
    e(0,0,10,8,cream);o(2,0,6,blue);o(4,-2,2,white);end()
    d(pink,'M93-4Q100-18 116-8Q100-13 93-4')
    g(17,23,-28+45*sin(pi*v))
    d(violet,'M2-14Q-43 14-103 111Q-3 98 28 9')
    d(blue,'M0-7Q-43 14-106 103Q-3 98 30 11')
    d(pink,'M-94 99Q-43 24-17 22Q-48 39-94 99')
    d(cream,'M-95 101Q-15 88 21 28Q-3 92-95 101')
    for i in range(7):
        o(-53+i*11,69-i*5-.46*i*i,2.5-i*.19,cream)
    end()
    end();end()
    # Entry and re-entry have separate spray fans, behind the foreground crest.
    for center,hit in [(822,1.25),(871,3.89)]:
        u=sm(t,hit,hit+1.56)
        if 0<u<1:
            for side in (-1,1):
                g(center+side*52*u,345,0,side*(.31+u),sin(u*pi))
                d(pink,'M-12 0Q10-83 118-114Q63-71 75-53L121-80L89-25L183-34L149 8Z')
                d(cream,'M0 3Q20-75 118-114Q31-49 46-29L106-72L63-9L167-31L146 13Z')
                end()
        for i in range(48):
            u=(t-hit-i%7*.08)/(1.11+.42*sin(i))
            if 0<u<1:
                x=center+(i-23)*7*u
                h=343-(128+52*cos(i))*4*u*(1-u)
                leaf(x,h,80+113*u+2*i,24-13*u,8-5*u,[pink,blue,cream][i%3])
    # Moving sheets of water.
    for j in range(3):
        col=[pink,blue,violet][j]
        for i in range(5):
            x=((i*264-t*(85+j*59))%1320)-245
            h=386+48*j+32*sin(i*9+j+t*1.8)
            g(x,h)
            d(col,'M-425 97Q-191 69-150 4Q-22-154 101-23Q-26-82 0 38Q164 9 317 190L-440 220Z')
            d(cream,'M-150 4Q-52-104 54-54Q-45-81-150 4')
            d('acfff2cf','M-151 21Q-46-52 36-50Q-77-35-151 21')
            end()
    # Longboard and surfer.
    bend=sin(3*t+.7)
    g(292+23*sin(t*1.7),396+23*bend,-6+6*sin(t*3.2))
    d(blue,'M-195 2Q-12 2 205-12L111 19L-145 29Z')
    d(cream,'M-189 3Q-151-5-148-38Q-134-6-105-6L28 20L-158 32Q-203 37-247 9')
    d(orange,'M-183-3Q-26 7 219-24Q194 14-156 19Z')
    d(cream,'M-176-3Q-26 5 222-26Q176-9-176 9Z')
    for i in range(28):
        v=(t*1.8+i*.463)%1
        leaf(-81-v*177,-1-v*(1-v)*q.uniform(58,290),160-60*v,46*(1-v),10*(1-v),cream if i%3 else pink)
    skin='ffb68a';knee=-74+13*bend
    for back in (True,False):
        # Both soles sit on the curved deck. Leave a sliver of outline at ink overlaps.
        x=-97 if back else 88
        at=((300**2+392*(x+176))**.5-300)/196
        h=-3+16*at-39*at*at
        k=-15+13*bend if back else 79+8*bend
        y=knee+(17 if back else -9)
        l(-14,-125+14*bend,k,y,blue,40)
        l(-14,-125+14*bend,k,y,pink if back else cream,35)
        l(k,y,x,h-12,blue,25)
        l(k,y,x,h-12,pink if back else skin,20)
        l(k-3,y,x+2,h-12,blue,3)
        tilt=degrees(atan2(16-78*at,300+196*at))
        g(x,h,tilt)
        d(blue,'M-12-18L10-17Q13-8 37-7L41-1L-14 1Z')
        l(12,-6,33,-5,cream,2);l(-11,1,39,1,violet,2.3)
        end()
    g(-21,-134+14*bend,9-8*bend)
    d(blue,'M-27-6Q-45 16-25 40L12 31L42 59L71 21L36 5Z')
    d(violet,'M-23 10L37 21L60 36L44 52L6 29L-26 35Z')
    d(pink,'M34 50L57 16L65 18L41 55Z')
    d(blue,'M-23-4Q-9-53 31-86Q53-91 60-69L27-21L38 14L-38 17Z')
    d(pink,'M-23-5L30-82L37-63L4-11L27 15L-41 14Z')
    for x in range(-5,20,7):l(x,-22,x+18,6,cream,2)
    # Counterbalance the dive with a downward sweep clear of the whale's tail.
    brace=sm(t,2.1,2.58)-sm(t,4.6,5.26)
    g(35,-59,28*brace)
    c.translate(-35,59)
    d(blue,'M38-66L78-44L167-56L187-65L209-62L204-59L184-57L175-51L185-48L175-44L160-47L77-28L21-52',3)
    d(skin,'M38-66L78-44L167-56L187-65L209-62L204-59L184-57L175-51L185-48L175-44L160-47L77-28L21-52')
    d(pink,'M30-67L76-35L153-47L73-30L19-54')
    end()
    g(39,-98,-12-9*sin(pi*sm(t,1,4.6)))
    l(-12,27,-4,3,skin,20)
    d(blue,'M-21-15Q-7-35 18-21L25-8L33-4L29 1L28 11Q19 27-6 17Z',3)
    d(skin,'M-21-15Q-7-35 18-21L25-8L33-4L29 1L28 11Q19 27-6 17Z')
    d(blue,'M-19 13Q-48-15-20-30Q12-51 29-18Q20-12-5-13Q-5 5-19 13')
    d(pink,'M-19-27Q14-39 28-18L24-16Q8-31-17-18Z')
    o(-7,9,5,orange);o(-7,9,2,cream)
    for i in range(6):
        v=-18+i*6+5*sin(5*t+i)
        d(pink if i==5 else blue,f'M-4-27Q-52-35-80 {v}Q-118 {v+15}-165 {v-3}Q-103 {v+46}-14 1')
        d('adff5397',f'M-14-24Q-61 {v-15}-86 {v+4}Q-106 {v+12}-155 {v}',1.6)
    o(20,-7,2.5,blue);l(22,5,27,4,pink,1.6)
    end()
    g(22,-68,-14+14*sin(t*3))
    d(skin,'M0-8L-52 36L-137 47L-178 63L-158 65L-136 57L-41 51L8 14')
    d(pink,'M-4 0L-47 45L-132 52L-48 52L15 15');end()
    end();end()
    for j in range(15):
        x=(j*232-416*t)%1090-80;y=q.randrange(454,566)
        d([pink,orange,cream][j%3],f'M{x} {y}Q{x+96} {y-11} {x+212} {y-49}L{x+92} {y+1}Z')


def pavilion(x,y,size,n=2):
    g(x,y,0,size)
    for i in range(n):
        rect(-32,-40,64,40,'937067');rect(-27,-29,54,29,'d4a99b')
        for u in range(-29,31,10):
            rect(u,-31,4,31,'5d4450');rect(u+5,-27,4,13,'ffe7aa')
        if i==n-1:d('384159','M0-68Q-28-35-62-44Q-58-33-35-32L40-32Q58-33 62-44Q28-35 0-68')
        else:d('384159','M-28-55Q-41-38-62-44Q-58-33-35-32L40-32Q58-33 62-44Q39-35 26-55')
        d('acc8cb','M-62-44Q-38-31 0-45Q40-31 62-44',2)
        c.translate(0,-46);c.scale(.87,.87)
    l(0,-26,0,-10,'393749',2)
    end()

def highlands():
    grad(0,390,'bfbad9','ffc6b6','fee7c7','d2daeb')
    o(410,148,73,'ffefb6');halo(413,153,182,'61ffd09a')
    q=Random(819)
    for j,(col,shade,light) in enumerate([('baafc5','a5a3c0','dad0d7'),('8899b6','738aa4','a8b8bc'),('57728b','435879','8399a5')]):
        for i in range(10-j*2):
            x=q.randrange(-120,383-j*72) if i%2==0 else q.randrange(491+j*66,1010)
            y=q.randrange(12,184)+j*46
            if i==0:y=-2+j*29
            g(x,y,q.uniform(-12,9),q.uniform(.59,1.28),q.uniform(.83,1.22))
            poly(col,-147,547,-99,232,-48,56,-33,19,2,0,29,7,51,44,75,166,93,250,176,553)
            poly(shade,-132,460,-96,209,-53,152,-32,46,17,15,-3,62,-19,222,19,106,12,365)
            for k in range(14):
                u=q.uniform(-40,42);v=q.uniform(7,121)+abs(u)*.57
                poly(q.choice([shade,light,col]),u,v,u+q.randint(-12,9),v+114,u+q.randint(2,14),v+27)
            for k in range(43):
                u=q.randrange(-43,41);v=(u*u)/53+q.randrange(1,17)
                o(u,v,q.uniform(.8,7),q.choice([col,shade,light]))
            end()
            if i%3==0:pavilion(x,y+3,.19+j*.02)
        for i in range(36):
            x=q.randrange(-200,1310);h=q.uniform(147,311)+j*43
            g(x,h,-7,1,.19)
            halo(0,0,q.uniform(104,411),'7ce1ebfa')
            end()
        grad(146+j*49,414,'00dfeaf5','c7d5dff2')
    # Distant riverside village.
    for x in range(-25,1080,51):
        y=318+21*sin(.011*x)
        o(x,y+41,68,'7a8997')
        # Keep the open arch free from unsupported roof silhouettes.
        size=q.uniform(.28,.65);stories=q.choice([1,1,1,2])
        if abs(x-403)>136:pavilion(x,y,size,stories)
    pavilion(579,292,.75,5)
    for i in range(103):
        x=q.uniform(0,990);h=312+42*sin(.011*x)
        y=h+q.uniform(-15,43)
        if 270<x<542:continue
        for k in range(14):
            o(x+q.gauss(0,9),y+q.gauss(0,7),q.uniform(1,8),q.choice(['c995a7','e6abba','f6cccf','719195','67828b']))
    grad(285,370,'00dbe6f6','b8c7d8f0')
    # Moon bridge and crossing.
    for side in [0,1]:
        g(403,367,0,1-2*side,1)
        d('435879','M-161-50Q-51-103 0-99L0-96Q-87-91-98 6L-160 11')
        d('69788b','M-525-7Q-227-57-141-93Q-30-133 0-125L0-99Q-108-95-115 5L-525 13')
        d('94a6b0','M-525-7Q-227-57-141-93Q-30-133 0-125L0-118Q-93-111-153-76L-525 2')
        d('677687','M-525-24Q-227-74-141-110Q-30-150 0-142',3)
        for k in range(19):
            x=-k*21
            h=-127+.279*abs(x) if x<-141 else -126+.00174*x*x
            rect(x-2,h-22,5,28,'63758c')
            o(x,h-22,3.3,'bbc5ce')
        for i in range(11):
            a=i*pi/22
            l(-115*sin(a),-99*cos(a),-126*sin(a),-113*cos(a),'bdccd1',1.3)
        end()
    grad(358,540,'b5c8d9','718da9','3e6074')
    for i in range(360):
        x=q.uniform(-30,1001);y=q.uniform(360,525)
        e(x,y,q.uniform(3,75),q.uniform(.4,1.4),q.choice(['8eedf2fc','505c698e','87b2d5dd']) if abs(x-404)>94 else q.choice(['fdd6b6','fabbb4','ffebe3']))
    for side in [0,1]:
        g(0,0,0,1,1) if side==0 else g(960,80,0,-.64,.82)
        d('344858','M-20 245Q93 253 213 423L-30 445')
        for i in range(82):
            x=q.random()*172;y=245+x*.86+q.uniform(-15,13)
            for k in range(14):
                o(x+q.gauss(0,10),y+q.gauss(0,6),q.uniform(1,9),q.choice(['425c6d','425760','8a6e83','b77e8a','efaeab']))
        end()

def film203(t):
    c.clear(color('bcb2c8'))
    g(-19-6*t,-6,0,1.07)
    cached(highlands)
    # The tiny parasol procession walks in bridge space, beneath passing birds.
    for i,x0 in enumerate((310,341,382,408,442)):
        a=t*7.2+2.43*i
        u=x0+10.4*t
        h=242+.00174*(u-403)**2
        g(u,h, degrees(atan2(.00348*(u-403),1)))
        for side in (-1,1):
            l(0,-6,side*3*cos(a),-1.5*max(0,side*sin(a)),'46475e',2)
        g(0,-sin(a)**2)
        poly('46475e',-5,-3,0,-20,5,-3);o(0,-18,3,'343449')
        g(1,-10,4*sin(a/2))
        l(3,-18,0,1,'3a364e',1)
        d('a34546','M-10-11L3-19L16-9Z')
        d('e67461','M-10-11L3-19L6-10Z')
        end();end();end()
    end()
    q=Random(223)
    for i in range(48):
        x=q.uniform(112,753);y=q.uniform(363,497)
        e(x+14*sin(i+1.3*t),y,4+q.random()*42,.94,'ddffe2c7')
    # Crimson junk, with reflection broken by the small waves.
    x=787-44*t
    pitch=1.3*sin(2.6*t)
    water=436+3*sin(3*t)
    # The hull rocks, reflected strips stay horizontal in river coordinates.
    for i in range(14):
        z=i/14
        e(x+sin(2*t+i)*7,water+14+4*i,151*(1-z)**2,2,'65233140')
    def swing(u):
        return 10*sin(t*3+u*.01-.6)
    for u in [-31,151]:
        dx,dy=turn(0,21,swing(u))
        xx,_=turn(u+dx,-79+dy,pitch)
        for i in range(16):
            e(x+xx+6*sin(i+3*t),water+14+i*4,4+8*sin(i+t)**2,1.25,'ceffb870' if i<7 else '78ffd08b')
    for i in range(34):
        e(x+6*sin(t*5+i)+q.uniform(-39,79),water+20+i*2.5,q.uniform(14,105),q.uniform(.3,2.9),'76a14150' if i>7 else '91344652')
    g(x,water,pitch)
    d('253342','M-186-49Q-53-17 182-45L137 1Q-6 31-128 1Z')
    d('6e4236','M-186-49Q-53-17 182-45L171-33Q0-13-173-39')
    d('d09468','M-186-49Q-53-17 182-45M-145-11Q-29 9 148-12',2)
    for n in range(15):
        a=n*19-134
        l(a,-21-.00036*a*a,a,-14-.00036*a*a,'935d42',1.8)
        o(a,-18-.00036*a*a,1.5,'dc9b62')
    l(21,-322,21,-19,'302937',6)
    for u in [-172,151]:l(21,-297,u,-39,'5b4a4d',1.3)
    g(18,-285,1.8*sin(2*t))
    gust=10*sin(2.7*t+.4)+3*sin(5.3*t)
    sail=f'M-79 30L69-12Q{154+gust} 115 72 227L-119 219Q{-150+gust*.6} 105-79 30'
    d('b53934',sail)
    mask(sail)
    for i in range(7):
        y=18+i*33
        d('e4573d',f'M-143 {y+24}Q-62 {y+31} 131 {y-12}L138 {y+9}Q-14 {y+50}-161 {y+44}')
        d('833a36',f'M-144 {y+24}Q-62 {y+31} 131 {y-12}',3)
    d('a3552b3b','M-153-20L-17-20L-17 249L-166 268')
    for n in range(6):
        u=-116+n*38
        d('84ff9371',f'M{u} 0Q{u+18+gust} 129 {u} 232',1.6)
    d('65ffa961',f'M37-6Q{84+gust} 99 47 240Q{111+gust} 86 53-6')
    l(0,-5,0,269,'a1422d35',3);end()
    d('702d32',sail,2.6)
    d('ffd097',f'M69-12Q{154+gust} 115 72 227',1.7)
    end()
    f=7*sin(8*t);fold=8*sin(8*t+2)
    d('b7282a',f'M22-321Q71 {-329+fold} 124 {-310+f}L89 {-309+f}L107 {-299+f}Q71 {-313+fold} 22-303Z')
    d('ffb870',f'M22-317Q71 {-325+fold} 110 {-311+f}',1.5)
    # Painted cabin.
    rect(-1,-95,142,61,'643537')
    for i in range(10):
        rect(6+i*13,-90,9,41,'e6a256')
        for j in range(3):l(6+i*13,-84+j*11,15+i*13,-84+j*11,'752f30',1.2)
    d('202d39','M-27-76L4-112L114-110L162-83Q113-72-27-76')
    l(-25,-78,156,-82,'875044',3)
    for xx in [-31,151]:
        g(xx,-79,swing(xx))
        l(0,0,0,44,'c79c50',2);halo(0,23,41,'aaffc950');e(0,21,10,14,'ff8b39');e(0,21,6,11,'ffd277')
        for yy in (7,35):l(-5,yy,5,yy,'593438',3)
        for k in (-2,1,3):l(k,37,k+2*sin(t*6),47,'b44432',1.4)
        end()
    # Passenger with traveling cape and bamboo hat.
    g(-107,-36)
    l(-11,0,-11,-37,ink,9);l(7,1,3,-37,ink,9)
    l(-17,1,-8,1,ink,4);l(2,2,10,2,ink,4)
    d('273745','M-9-65L11-63L28-27L8-33L11-7L-26-9')
    d('8ca3a0','M-13-62L7-63L20-29L-29-21L-23-45Z')
    d('394751','M-4-62L7-63L24-28L7-30Z')
    e(-5,-68,9,11,'312d34')
    poly('c69a63',-33,-69,-4,-87,25,-69);poly('895e47',-33,-69,-4,-87,-13,-69)
    d('d44a33',f'M0-60Q44 {-66+fold} 82 {-54+f}L52 {-55+f}L67 {-46+f}L0-56')
    d('dfb589','M-26-35L-37-51L-32-55L-24-44Z')
    d('678581','M-12-59L-24-44L-31-49L-34-41L-21-29L-4-45')
    g(-35,-54,-11+sin(t*2.7)*4)
    l(0,0,0,12,'864929',1.8)
    d('654541','M-10-4L0-6L9-4L9 3L-11 3Z')
    for k in (-7,-3,1,5):l(k,-4,k,2,'bc7a43',1)
    end()
    l(-29,-68,22,-68,'4c3834',2)
    for j in range(-3,4):l(-4,-86,-4+j*7,-69,'ffce83',.85)
    end();end()
    d('dbedfcff',f'M{x-159} {water-15}Q{x-145} {water+13} {x-53} {water+16}Q{x-131} {water+20} {x-172} {water+4}Q{x-153} {water+7} {x-159} {water-15}')
    for j in range(26):
        e(x-164+j*15,449+j%4*3+sin(5*t+j)*2,10+7*cos(j+t*3),1.5,'cde8f7fb')
    # The flock lifts successively from a ripple at the foot of the arch.
    for i in range(9):
        age=t-1.28-i*.134
        v=sm(age,0,3.88)
        start=335+52*cos(i*1.91)-6*t
        if age<1:
            e(start,392+6*sin(i),10+23*sm(age,0,1),1,'fff9db',1.3*(1-sm(age,0,1)))
        g(start+243*v,387+6*sin(i)-v*(283+42*sin(i*1.5))-35*sin(pi*v),-9,.53+.51*v)
        beat=sm(age,-.1,.25)
        phase=8*t+i*.71
        h=17*sin(phase)*beat
        g(0,0,0,.25+.75*beat,.19+.81*beat)
        for side in (-1,1):
            g(0,0,0,side,1)
            wrist=9*sin(phase+.95)-4
            wing=f'M-1 3Q6 {wrist-5} 12 {wrist}L27 {h}L19 {h+1}L23 {h+4}L12 {wrist+8}L0 6Z'
            g(0,2);d('94556674',wing);end()
            d('fff8df',wing)
            poly('d8c7ac',0,5,12,wrist+5,23,h+4,12,wrist+8)
            end()
        end()
        e(2,2,9,3.7,white);l(7,2,11,-4,white,2)
        o(11,-4,2.1,white);l(13,-4,16,-3,'da9652',1.4)
        end()
    # Close hanging branch and silhouettes.
    g(-17*t,-6)
    d('263747','M-5-10L78-4L187 62L397-45L303 26L470 55L294 45L165 94L-25 39')
    for i in range(64):
        x=q.uniform(19,438);y=85-min(59,abs(160-x)*.36)+q.uniform(-29,11)
        leaf(x,y,q.uniform(-55,163),q.uniform(16,43),16,'223947','3f565b')
        if i%6==1:
            h=q.uniform(33,122);l(x,y,x-14,h+y,'283a42')
            for j in range(10):leaf(x-1.4*j,y+j*h/10,69+35*sin(i+j),16,10,'253b43')
    end()
    for i in range(25):
        x=q.randrange(-150,292)-23*t
        y=q.randrange(411,538)
        d('1d3847',f'M{x} 551Q{x+12} {y} {x+73} {y-7}Q{x+42} {y} {x+14} 551')
        if i%3==0:leaf(x+58,y,-34+6*sin(i+t*4),65,12,'fdcfb5')
    for i in range(42):
        x=(q.randrange(1100)+t*70)%1100-68
        y=(q.randrange(620)+t*41+23*sin(t*2.7+i))%620-26
        leaf(x,y,t*70+i*69,11,5,'f9c1bd')


def ring(x,y,r,n,col):
    g(x,y,0,r*.01)
    for i in range(n):
        c.rotate(360/n)
        for side in [1,-1]:
            g(0,0,0,side,1)
            d(col,'M0-95Q9-110 21-94Q9-81 0-95',1.3)
            end()
    o(0,0,107,col,1.5);o(0,0,84,col,1.5)
    end()

def celtic_coast():
    grad(0,540,'052e3a','3e8d87','eac682')
    q=Random(16)
    for j in range(128):
        x=q.randrange(960);y=q.randrange(213)
        star(x,y,q.uniform(1,4),'fee3ac')
    for x,y,r in [(49,178,132),(124,33,76),(423,30,133),(956,43,143),(768,21,28),(585,46,51)]:
        for i in range(4):
            spiral(x,y,r+i*7,.45,'5885b5a5',q.uniform(1,4))
    halo(697,153,221,'78fcf3bd')
    o(697,153,107,'fae8b2');ring(697,153,136,28,'f7d69a')
    for j in range(4):
        col=['72a899','4c8673','2f6859','20494b'][j]
        for x in range(-225,1181,216):
            y=q.randint(155,233)+j*44
            g(x,y)
            poly(col,-232,167,-12,0,186,107,261,260,-198,434)
            d('69b8c576','M-232 167L-12 0L185 107Q-51-16-232 167')
            for i in range(39):
                u=q.uniform(-195,162)
                h=u*.54 if u>0 else -u*.74
                poly(col,u-9,h+12,u,h-q.uniform(2,33),u+9,h+12)
            end()
    # Ring fort on the headland.
    for i in range(7):
        x=512+i*67;y=318-35*sin(i*.4)
        g(x,y,-6+11*sin(i))
        poly('123d3c',-13,12,-10,-53,4,-70,16,-63,22,19)
        poly('6f9664',-10,-53,4,-70,-3,19,-13,12)
        spiral(5,-43,8,2,'e9c27c',1.4)
        end()
    d('173e42','M482 426Q558 219 1044 278L1054 515Z')
    d('9eae4d','M492 396Q578 214 1044 278Q565 247 492 396')
    g(791,255)
    for x,y,h in [(-49,8,34),(-8,1,85),(28,6,47),(64,8,26)]:
        rect(x-17,y-h,34,h,'1a4b4a')
        poly('375754',x-17,y-h,x-3,y-h,x,2,x-17,4)
        poly('153a3a',x-23,y-h+4,x,y-h-45,x+22,y-h+4)
        poly('37625c',x-23,y-h+4,x,y-h-45,x-5,y-h+4)
        for u in (-8,6):
            rect(x+u,y-h+11,4,10,'ffc668')
        l(x,y-h-39,x,y-h-52,'243939')
    end()
    for i in range(88):
        x=q.randrange(550,969);y=q.randrange(308,435)
        leaf(x,y,q.uniform(-171,-26),q.uniform(9,42),9,q.choice(['40705a','113b38','355d3d']))
    for i in range(14):
        x=q.randrange(44,995);y=q.randrange(373,492)
        for j in range(3):spiral(x,y,48+4*j,-2,'899fcec0',1.8)
    # Engraved jamb.
    g(7,0,-8)
    rect(-70,-20,142,601,'103236')
    for j in range(7):
        spiral(33,11+j*87,38,-1.6,'b79651',4)
        spiral(33,11+j*87,32,-1.6,'5c8770',2)
    end()

def film209(t):
    q=Random(41)
    gold='d49f47';deep='0e4040';light='fff0c7';sage='85ab8a'
    s=sm(t,1.3,4.5)
    g(-28*s,-17*s,0,1+.065*s)
    cached(celtic_coast)
    # Neck, mane and gold torc.
    d('0f4642','M-54 569Q-5 370 223 339Q333 330 337 175L433 191Q452 258 400 410L534 612Z')
    d(light,'M-42 571Q-4 384 223 344Q334 335 339 177L425 203Q453 261 394 410L517 592Z')
    d('b4caa2','M-58 550Q20 406 217 371Q330 356 339 177L357 193Q353 362 229 383Q92 411-5 570')
    for j in range(3):
        spiral(193,476,101-10*j,3.13,gold,4)
        spiral(333,394,62-8*j,1.42,gold,3)
    d(deep,'M274 338Q374 365 444 285L420 335Q372 399 250 346')
    for j in range(14):
        v=j/14
        g(264+163*v,346+20*sin(v*pi)-32*v**3,13-57*v*v)
        d('ffe596','M-4-7Q7 8 12 4Q15-11 22-4Q28 16 3 0L-4-7',2.6);end()
    pendulum=sm(t,2.49,2.99)-sm(t,2.99,3.65)
    g(407,329,5*sin(t*2.8)+12*pendulum)
    ring(0,23,29,28,gold);o(0,23,22,deep);star(0,23,21,'ffdb80',8,.54)
    o(0,23,6,deep);o(0,23,3,light)
    for i in range(3):
        g((i-1)*13,49-3*abs(i-1),6*sin(t*4+i)-12*pendulum)
        leaf(0,0,90,14+6*(i==1),8,gold,light);end()
    end()
    lean=sm(t,2.04,4.34)
    hy=215+9*sin(t*1.24)-18*lean
    tilt=9-23*lean
    g(387,hy,tilt)
    def tine(side):
        g(-25,0,17*side,1 if side<0 else .83,.95 if side<0 else .71)
    # Crown of branching gold.
    for j in [-1,1]:
        tine(j)
        for col,w in [('503f27',12),(gold,10),('ffdf7a',4)]:
            d(col,'M-7 6Q-30-86-138-96Q-217-94-263-169M-107-89Q-164-137-163-208M-44-58Q-105-133-52-183M-73-112Q-132-138-111-197M-179-99Q-239-99-255-124',w)
        for x,y,b in [(-162,-202,3),(-52,-183,2),(-262,-169,-2)]:
            spiral(x+17 if b==3 else x+8,y+1 if b==3 else y+17,19,b,'f2cb73',4)
        end()
    # Flower stems share the antler transforms but sit in front of both branches.
    tips=[(-1,-255,-124,-44),(-1,-163,-208,-52),(-1,-111,-197,-46),(-1,-52,-183,-12),(1,-52,-183,-4)]
    for i,(j,x,y,angle) in enumerate(tips):
        bud=t-4.63-.153*i
        grow=sm(bud,0,.38)
        bloom=sm(bud,.24,.68)
        if grow:
            tine(j)
            g(x,y,angle,grow)
            for side in (1,-1):
                leaf(0,0,side*(10+46*grow),29,15,'47816b','fff0a8')
            l(0,0,30,0,gold,3)
            g(31,0,27*bloom,.28+.72*bloom+.08*sin(pi*bloom))
            blossom(0,0,20,deep,gold,7)
            blossom(0,0,18,'ffd36e',deep,7)
            blossom(0,0,11,light,gold,7,26)
            for k in range(7):
                g(0,0,k*360/7)
                l(8,0,13,0,'cb8237',1.3);o(13,0,1.9,deep);end()
            o(0,0,5,'af4851');o(-1,-1,2,light)
            end()
            end();end()
    g(-31,21,6*sin(t*4)+14*(sm(t,2.48,2.7)-sm(t,2.7,3.06)));c.translate(31,-21)
    d(light,'M-28 23Q-112 40-145-33Q-57-40-28 23')
    d('648d79','M-41 16Q-90 22-131-26Q-69-30-41 16')
    d('cce4b0','M-41 16Q-68 5-120-21Q-87 10-41 16')
    spiral(-73,5,9,1.1,'e8c371',1.8)
    end()
    d(light,'M-10-25Q-8-66 38-91Q55-26 13-18')
    d(sage,'M2-23L32-73Q40-43 2-23')
    d(light,'M-62 22Q-36-59 29-31L57-11L148 27Q173 50 136 67L36 50Q7 87-54 50')
    d('cfcca2','M-23 62Q4 78 37 40L149 58L145 67L36 50Q14 80-23 62')
    d(deep,'M129 22Q170 28 153 55Q132 50 129 22')
    o(146,35,4,light)
    d(deep,'M102 48Q124 59 142 53',2)
    g(23,6,-4,1,blink(t,1,4.5))
    d(deep,'M-39-14Q-6 17 16-2Q-7-19-23-7Z')
    track=sm(t,.2,2.62)-sm(t,3.48,4.27)
    o(-5,-2,10,deep);o(-5+5*track,-2,5,'b78346');o(-3+5*track,-4,2.8,light);end()
    d(gold,'M-8-19Q11-27 36-4Q16-15-8-19')
    spiral(-28,28,19,0,gold,2.6)
    for j in range(7):o(32+7*j,14+2*j,2.3,gold)
    end()
    # Flight of light from the grass to the muzzle and the crown.
    v=sm(t,.1,2.59);u=sm(t,3.51,4.84)
    nx,ny=turn(181,35,tilt)
    x=(786+22*sin(4*t))*(1-v)+(387+nx)*v
    y=(401+13*cos(4*t))*(1-v)+(hy+ny)*v
    # Arc above the brow, clear of the eye, then settle into the lowest blossom.
    dx,dy=turn(31,0,-44)
    ax,ay=turn(-255+dx,(-124+dy)*.95,-17)
    ax,ay=turn(ax-25,ay,tilt)
    x+=(387+ax-x)*u
    y+=(hy+ay-y)*u-94*sin(pi*u)
    fade=1-sm(t,4.78,5.14)
    for i in range(27):
        a=i*.52+2.5*t
        r=(7+1.65*i)*(1-.57*v+.72*sin(pi*u))*fade
        star(x+r*cos(a),y+.81*r*sin(a),(2.6+1.7*sin(.3*i+4*t))*fade,'fff6b5')
    g(x,y,0,max(.001,fade))
    halo(0,0,67);star(0,0,19+4*sin(t*6),white)
    x=y=0
    for j in range(5):
        g(x,y,72*j+45*t)
        leaf(6,0,0,15,9,'ffcf43','fff7ac');end()
    end()
    end()
    d('0c3935','M-10 451Q75 528 267 491Q449 455 715 450Q827 421 988 385L999 561L-10 559')
    for i in range(96):
        x=q.uniform(0,990); y=522-.078*x+35*sin(.01*x)+q.uniform(-21,33)
        g(x,y,15*sin(i+2*t))
        leaf(0,17,q.uniform(-147,-37),65,14,'55815e','86a05c')
        if i%3==0:
            l(0,0,0,-56,'e7b14e',1.5)
            for j in range(8):e((-1)**j*4,-j*6-20,4,6,q.choice(['bb5881','db8fa3','d5b5af']))
        elif i%3==1:blossom(0,-21,9,light,gold)
        end()


def film210(t):
    dark='261f24';black='1a1b1e';jade='235056';red='c33926';gold='e2a360';dusk='a94b37'
    skin='edab7b';blush='ce7156'
    q=Random(81)
    # Coastal sunset, foothills, rolling band of buildings, train posts.
    grad(0,410,'e28452','ffc88e','f9b776')
    o(693,171,103,'ffe3a3')
    for i in range(33):
        e((q.random()*1100-9*t)%1100-50,q.randrange(69,186),q.uniform(26,100),q.uniform(1,6),'66ffdfab')
    for i in range(12):
        x=(q.random()*1575-12*t)%1575-284;y=q.randrange(184,238)
        poly('83625a',x-270,287,x-21,y,x,y+12,x+49,y+23,x+293,290)
    rect(0,262,960,155,'658581')
    for i in range(113):
        x=q.uniform(-100,990);y=q.uniform(262,421)
        e(x,y,q.uniform(8,85),q.uniform(.5,2.3),'f9bb81' if abs(x-694)<76 else 'a9aba07d')
    for i in range(4):
        g(437+106*i-34*t,268+7*i,0,.7+.2*i)
        poly(dark,-42,0,32,1,28,7,-32,8)
        poly('ffe8b8',-5,-2,-5,-67,-33,-5)
        poly('ffce98',-2,-55,22,-3,-2,-2);end()
    for j in range(2):
        for i in range(21):
            x=(i*70-(82+65*j)*t)%1470-88
            y=q.randrange(203,284)+58*j+86*cos(.46*i)
            g(x,y)
            col=q.choice(['af6046','ca7850','de9162'])
            poly(col,-18,8,22,-21,60,6,60,223,-18,223)
            poly('885147',44,-1,70,8,70,226,44,226)
            d('733b37','M-24 8L20-24L76 7L41 7L18-10L-18 12')
            rect(37,-22,6,19,'864035')
            for k in range(2):
                for n in range(3):
                    rect(-10+n*17,18+k*29,10,19,q.choice(['5e4242','653c38','ffd492']))
            end()
    for i in range(3):
        x=(i*796-490*t)%2388-80
        rect(x,0,18,434,'41373a');rect(x+14,0,5,434,'b3735b')
        poly('41373a',x,179,x-97,0,x-88,0,x+5,153)
    for i in range(5):
        poly('23ffefbf',367+i*64,0,392+i*64,0,579+i*64,418,481+i*64,418)
    # Mahogany panelling and tied-back curtains.
    rect(0,0,960,49,'4a2926');rect(0,28,960,13,'b16b42');rect(0,33,960,3,'ffce84')
    rect(0,393,960,148,'4d2d28')
    for y,col,h in [(390,'2e2625',13),(401,'b57949',19),(404,'ffc478',4),(422,'261f22',12),(439,'87523a',9)]:
        rect(0,y,960,h,col)
    for x,f in [(975,-1),(0,1)]:
        g(x,0,0,f,1)
        d('812e22','M2-8L191-6Q73 114 66 256Q64 291 122 404L0 404')
        for i in range(5):
            x=28+i*37
            d(['a13e2c','b64b2e'][i%2],f'M{x}-11Q{x*.49} 69 48 271L{31+i*12} 402L{21+i*8} 402Q1 264 {x-21}-11')
        l(3,267,71,259,'e2a359',13);l(67,259,108,330,gold,3);o(106,327,9,gold)
        poly(gold,104,327,128,363,94,366)
        end()
    d('662e28','M0 21Q126 27 182 222L212 549L-10 548')
    for i in range(6):l(11+i*27,104+i*18,27+i*33,541,'502328',4)
    # Tailored coat, turned collar and scarf.
    lift=sm(t,1.16,2.89)-sm(t,3.67,5.46)
    g(0,2*sin(t*6))
    d(jade,'M27 570L80 358Q111 298 202 281L274 311L366 381L432 565')
    d('16393e','M45 563L83 359L147 337L125 417L182 576Z')
    d('537069','M174 292Q211 327 251 322L345 539L137 397L168 372L82 350Z')
    d('df9e63','M161 310Q200 348 244 332L322 533L151 394L179 370L108 353')
    d('ffdb9a','M189 295L312 499L187 369L116 352Z')
    d('d6945f','M251 313L345 350L318 364L365 384L334 480Z')
    d(skin,'M200 189L299 230L244 337L170 312Z')
    d('b15c42','M195 202L282 242L250 316L182 272Z')
    d(red,'M165 248Q201 289 272 289L254 346L175 314Z')
    d('8d2921','M170 279Q211 320 266 298L257 319L202 324Z')
    d('d94225','M208 311Q140 254 123 310L146 347L203 322Q142 350 158 443L191 404L213 424Q238 367 208 311')
    for j in range(8):
        o(182+9*sin(j*4),332+j*11,3,cream)
        o(177+j*11,272+j*5,3,cream)
    # Asymmetric bob and cheek in warm reflected light.
    head=2+4*lift-2.4*(sm(t,2.92,3.36)-sm(t,3.36,3.73))
    g(258,207,head)
    d(black,'M-84 66Q-158 79-198-28Q-175-15-171-71L-133-131Q-123-177-33-155Q31-187 64-126Q163-109 109-37Q91-23 91 24L-33 56Z')
    d(skin,'M-64-75L37-111L80-75L83-17L104 10L84 21L77 50L60 70Q17 71-44 18L-63 28L-88 0L-80-25L-59-14Z')
    d('ffcd8e','M37-109L80-75L83-17L104 10L88 15L71-17L60-70')
    d(blush,'M55-9L84 14L64 21L63 13Z')
    d('9e503b','M62 12L76 15L66 17')
    d('da805c','M-40-7L25 2L-14 20')
    for i in range(9):o(-8+i*5,-3+(i%3)*4,1.35,'9c4b3b')
    d('922e29','M43 37L61 29L69 31L74 29L82 34Q69 49 43 37')
    poly('ea5334',45,38,81,34,69,43)
    d(dark,'M-38-59Q-17-80 26-62L25-54Q-13-69-38-59M61-56L78-70L80-63L63-50')
    for x,scale in [(12,1),(72,.48)]:
        if lift>.84:
            g(x,-31,-4,scale,1);d(black,'M-38-3Q-16 3 22-2Q-13 10-38-3');end();continue
        g(x,-31,-4,scale,blink(t,.94,4.17)*max(.07,1-.94*lift))
        d(cream,'M-25 1Q-3-11 21-4Q3 16-25 1')
        e(7+7*(1-lift),-1,7,8,dark);o(15,-3,2,white)
        d(dark,'M-25 3L-44-10L-23-4Q6-11 24-3Q-6-6-25 3')
        end()
    d(black,'M-162-73Q-81-197 54-122Q36-79-21-76Q-69-72-52 7L-97-33L-55 51Q-129 35-162-73')
    d('544342','M-132-66Q-62-155 27-124Q-62-134-132-66M-119-29Q-93-101-29-94Q-86-93-119-29M54-119Q99-106 108-64L92-88Z')
    d(black,'M-4-82Q-34-67-45-10L-67-71ZM54-130Q116-92 80-64L74-94L77-65')
    d(skin,'M-62 18Q-98-4-85-20Q-81-28-56-12L-40 11')
    g(-68,12,-head+4*sin(t*4.2)+8*sin(pi*lift)*cos(4*t))
    e(0,28,16,29,'ffd779',5);o(0,0,7,'ffefbc')
    o(-2,-2,2.8,white);l(-11,43,-7,49,cream,3);end()
    g(-54,-119,-24);l(-33,0,47,1,gold,7)
    for j in range(5):
        o(-24+14*j,0,5.8,'ffdfad');o(-25+14*j,-2,2,white)
    end();end()
    # Espresso cup reaches her lips, wrist and forearm pivot at different rates.
    sip=sm(t,2.9,3.34)-sm(t,3.34,3.67)
    angle=-2-4*lift-10*sip
    lipx,lipy=turn(82,34,head)
    rimx,rimy=turn(-51,-24,angle)
    x=510*(1-lift)+(258+lipx-rimx)*lift
    y=350*(1-lift)+(207+lipy-rimy)*lift-16*sin(pi*lift)
    dx,dy=turn(-91,52,angle)
    wristx,wristy=x+dx,y+dy
    ex,ey=259-14*lift,538-28*lift
    g(ex,ey,degrees(atan2(wristy-ey,wristx-ex)))
    forearm=hypot(wristx-ex,wristy-ey)
    poly(skin,0,-34,forearm,-19,forearm,21,0,33)
    poly(blush,0,7,forearm,17,forearm,21,0,33)
    end()
    l(218,572,ex+29,ey-48,jade,107)
    g(ex+29,ey-48,40-25*lift)
    d('2d6063','M-57 4Q-6-51 53-5L47 35Q3 3-59 41Z')
    d('c49a5c','M-53 8Q-6-38 49 1',3)
    o(34,10,6,gold);o(34,10,3,'8e5b37')
    end()
    g(x,y,angle)
    e(-61,7,22,20,'bb7748',10)
    e(-61,6,22,20,cream,8)
    d('f9d3a1','M-54-23Q-52 48 0 42Q53 45 54-23')
    d('ffefc7','M-2-22Q-21 1 16 40Q48 36 53-22')
    d('ab6545','M-31 30Q-8 48 29 32Q2 55-31 30')
    d('deb07c','M-27 35Q1 45 25 35Q27 46 0 45Q-26 46-27 35')
    d('985538','M-23 40Q3 48 24 40',1.8)
    e(0,-23,54,10,white);e(0,-23,47,7,'633726')
    mask(skia.Path().addOval(skia.Rect.MakeXYWH(-47,-30,94,14)))
    g(0,-23,-angle)
    c.translate(-9*sip,1.3*sin(6*t)+1.4*sip)
    e(1,0,43,5,'b7653e')
    d('ffd692','M-43 1Q-25-5-3-1Q8 1 31 0Q11 5-11 1Q-29-2-43 1')
    for k in range(3):e(15+k*6,-2+sin(4*k),1.5,1,'ffdea2')
    end();end()
    d('b64128','M-53-13Q-6 1 52-13M-51-6Q0 7 50-6',3.5)
    # Small hand-painted cobalt sprig, foreshortened against the bowl.
    d(jade,'M-20 21Q-2 24 19 4',1.8)
    for u,v in [(-12,21),(-2,17),(8,11)]:
        leaf(u,v,-107,11,5,jade)
        leaf(u,v,19,12,5,'39736b')
    blossom(18,5,6,red,cream,5)
    d(white,'M35-4Q40-6 43-5Q39 12 29 19Q35 7 35-4')
    d(skin,'M-117 68L-108 15L-86-6Q-78-17-63-16L-58-8L-84-1L-84 23L-64 28Q-70 48-74 70')
    d(blush,'M-85-2Q-62-24-49-16Q-42-10-58-5L-79 4Z')
    d('ffc38d','M-87-3Q-60-24-50-16Q-48-10-61-7L-79 1Z')
    for j in range(3):
        g(-84,3+j*11,9+j*5)
        d(blush,'M-6 2Q-5-8 20-4Q31-1 21 8L1 8')
        d('ffc38d','M-5 2Q-4-6 20-4Q27-1 20 4L1 5')
        l(15,-1,20,0,red,3)
        end()
    l(-64,-12,-56,-14,red,4)
    d('b95f4a','M-102 12Q-88 7-84 3M-84 32Q-74 36-72 33',1.3)
    d('ffdc8c','M-89 17L-87 23M-85 18L-83 23',2.6)
    g(0,-32,-angle)
    for j in range(3):
        u=(t+.43*j)%1.45/1.45
        g(-19+20*j+sin(8*u)*6+15*lift,-u*49,0,(1-u)*(1-.34*lift),(1-u)*sm(u,0,.23))
        d('91ffefd3','M0 0Q-29-20 0-31Q16-41-2-64Q24-44 4-29Q-22-18 0 0');end()
    end();end();end()
    poly('7c3a26',459,551,592,467,960,462,960,541)
    poly('da9759',459,551,592,463,960,458,960,492)
    e(696,492,101,12,'4b2827')
    e(676,485,108,12,'e6af7a');e(679,481,92,9,'ffedbc');e(679,481,73,6,'d0965d',2)
    d('995038','M703 485L789 480L792 483L696 488')
    e(696,486,17,4,'a86136');e(696,485,16,3,'fabb68')
    l(704,485,783,480,'f9c577',3);l(685,485,693,484,cream,2)
    # Brass table lamp.
    e(870,463,54,12,'44251e');e(862,453,52,11,'bf7b3d');l(862,450,862,272,'c38955',12)
    l(865,441,865,271,'ffcd76',4);o(862,411,14,'c79250')
    halo(854,290,126,'8bffdc92')
    o(862,292,22,'ffe8a1')
    poly('ba4327',809,183,920,183,965,303,771,303)
    for i in range(10):
        poly('eb6b3c',813+i*11,183,819+i*11,183,782+i*19,303,773+i*19,303)
    l(771,302,955,302,'ffcd74',6);l(806,184,924,184,gold,5)


lp_gold='edc174';lp_azure='174486';lp_coral='bf4333';lp_teal='268c8c';lp_cream='ffe4ae'

def tile(x,y,a,col):
    g(x,y,0,a)
    rect(-1,-1,2,2,col)
    for k in range(4):
        c.rotate(90)
        d(lp_gold,'M-1-1L0-.71L1-1L.71 0',.052)
        leaf(0,-.5,-135,.53,.22,lp_cream)
        leaf(0,-.5,-45,.53,.22,lp_cream)
    star(0,0,.69,lp_gold,8,.62)
    blossom(0,0,.46,lp_coral if col!=lp_coral else lp_azure,white,6)
    end()

def garden():
    q=Random(370)
    gold=lp_gold;blue=lp_azure;coral=lp_coral;teal=lp_teal;ivory=lp_cream
    grad(0,540,'0c306c','265caa','9ccbcb')
    for i in range(150):star(q.randrange(956),q.randrange(180),q.uniform(.6,3),gold)
    o(498,108,55,'ffd280')
    for i in range(240):
        a=q.random()*tau;r=q.uniform(3,55)
        o(498+r*cos(a),108+r*sin(a),q.uniform(.6,2),'6afff2cf')
    for x,y in [(431,135),(660,72),(817,120)]:
        g(x,y)
        d(gold,'M-134 8Q-89-7-68-1Q-51-25-29-8Q4-44 15-7Q41-9 51 1L118 5L76 6Q62 13 19 9Q-4 27-38 9Z')
        for u in [-58,-21,3,32]:spiral(u,1,8,-1.57,'a8763d',1)
        end()
    for i in range(27):
        x=q.randrange(991);y=q.randrange(131,223)
        poly('ab7663',x-146,y+81,x,y,x+219,y+121,x-101,y+164)
        poly('d39571',x-146,y+81,x,y,x-14,y+47,x+11,y+26,x+12,y+124)
    def arch(x,y,a,col):
        g(x,y,0,a)
        d(col,'M-24 0L-24-37Q-23-55 0-69Q23-55 24-37L24 0')
        d(gold,'M-24 0L-24-37Q-23-55 0-69Q23-55 24-37L24 0',3)
        d('886045','M-15 0L-15-27Q-15-41 0-50Q15-41 15-27L15 0')
        end()
    rect(0,257,960,266,'918d58')
    for i in range(45):
        x=q.randrange(1,978);y=q.randrange(192,273)
        rect(x,y,51,112,ivory)
        for j in range(3):arch(x+9+j*17,y+34,.33,teal)
    def dome(x,y,a):
        g(x,y,0,a)
        rect(-62,-9,124,112,'e7ac6c')
        for u in range(-52,62,18):arch(u,91,.32,blue)
        arch(0,96,1.15,teal)
        for side in (-1,1):
            g(66*side,0)
            rect(-8,-55,16,150,ivory);rect(2,-44,5,135,'cb8d59')
            for v in (-53,-26,35,64):tile(0,v,8,blue)
            o(0,-63,10,teal);l(0,-81,0,-68,gold,2)
            end()
        d(teal,'M-47 1C-89-61-28-57 0-103C25-57 89-58 47 1Z')
        d('4cae9b','M-47 0Q-75-36 0-103Q-44-37-20 0')
        d(gold,'M-47 1C-89-61-28-57 0-103C25-57 89-58 47 1Z',3)
        for j in range(-4,5):
            d(gold,f'M{11*j} 1Q{21*j} -37 0-103',1.3)
        for j in range(-3,4):
            for k in range(3):
                blossom(14*j*(1-.12*k),-13-18*k,4,ivory,coral,5)
        for j in range(11):tile(-60+12*j,7,6,blue)
        l(0,-117,0,-98,gold,3);o(0,-119,5,gold)
        end()
    dome(541,207,.57);dome(877,197,.77);dome(695,151,1.18)
    for i in range(21):
        x=q.randrange(960);y=q.randrange(266,345);a=q.uniform(.45,1.1)
        g(x,y,0,a)
        d('173f35','M0 2Q-48-10 0-160Q44-22 0 2')
        d('2e6148','M0-3Q-42-12 0-160')
        for j in range(41):
            v=q.uniform(-119,-16);u=q.uniform(-10,10)
            l(u,v,u+5,v-5,'818344',1.3)
        end()
    # Pool, water steps and terrace.
    poly(ivory,593,293,767,293,985,516,289,516)
    poly(teal,608,301,755,301,939,495,342,495)
    for i in range(102):
        y=q.randrange(311,477);x=q.uniform(638-(y-311),736+(y-311)*.81)
        e(x,y,q.uniform(6,37),.86,'a2ffdba8')
    e(683,385,108,21,gold);e(683,381,105,17,'4fa49c')
    rect(672,315,22,68,ivory)
    e(683,365,23,9,gold);e(683,332,44,12,ivory);e(683,329,42,9,gold)
    for i in range(3):
        for j in range(18):tile(j*56+12,449+56*i,28,blue if i%2==0 else teal)
    rect(0,414,960,13,gold);rect(0,485,960,20,gold)
    # Gold arcade and a flowering pomegranate.
    d(blue,'M0 0L960 0L960 68Q522-81 121 156L74 369L0 412')
    for i in range(19):
        tile(i*52,11,26,blue)
    for j in range(10):tile(37,46+52*j,26,blue)
    d(gold,'M72 237Q211-74 971 47',8)
    d(ivory,'M76 249Q217-69 971 52',3)
    for i in range(7):
        x=q.randrange(52,347);y=q.randrange(1,139)
        d('613b29',f'M-11 306Q42 {y} {x} {y}',10)
        for j in range(29):
            u=x+q.uniform(-61,55);v=y+q.uniform(-28,31)
            leaf(u,v,q.randrange(360),q.uniform(8,27),8,'32644b','9a9b4f')
            if j%2:blossom(u,v,q.uniform(6,14),q.choice([ivory,white,'d25143']),gold,6,j*17)
    for i in range(190):
        x=q.uniform(-19,998)
        if 524<x<860:continue
        y=q.uniform(305,414)
        leaf(x,y,q.randrange(-168,-34),43,16,'365533','65804b')
        if i%2:blossom(x,y,q.uniform(7,14),q.choice([coral,'f89576','ffcea2']),ivory,8)
    for i in range(22):l(59+i*22,521,55+i*22,531,gold,3)
    rect(54,398,476,123,coral)
    for i in range(15):
        tile(68+i*32,503,15,coral);tile(68+i*32,416,15,coral)
    rect(62,431,454,55,'802937')
    for i in range(12):blossom(74+i*39,457,19,gold,blue,8)

def film213(t):
    q=Random(22)
    gold=lp_gold;blue=lp_azure;red=lp_coral;teal=lp_teal;ivory=lp_cream
    dark='452829';skin='ffc78d'
    g(-7*t,-3*t,0,1+.012*t)
    cached(garden)
    for i in range(11):
        g(683,329,0,(1-2*(i%2))*(.24+.082*i),1)
        d('a5fff6dc','M0-6Q31-96 84 52',1.5)
        v=(1.1*t+i*.173)%1
        e(62*(1-v)*v+v*v*84,-6*(1-v)**2-192*(1-v)*v+52*v*v,2,3,white)
        end()
    # Falconer in a flowering robe, one gloved wrist ready.
    g(219,236)
    for x in [-45,64]:
        g(x,222)
        d(dark,'M-15-41L12-41Q9-14 38-9Q45-3 44-17Q63 14-17 4')
        d(gold,'M-12 4Q72 14 44-17',3)
        end()
    robe='M-17-43Q-69-35-71 34L-52 64Q-128 147-164 209Q-78 235 75 188L119 193L46 46L41-16L14-43'
    d(red,robe);d(dark,robe,2)
    mask(robe)
    for i in range(14):
        for j in range(10):
            x=-168+j*33+(i%2)*15;y=-52+22*i
            leaf(x,y,20,18,5,gold);leaf(x,y,133,11,5,gold)
            blossom(x,y,5,gold,ivory,6)
    d('8b2633','M-31 46L-123 224L-72 207L-15 52L29 48L52 227L113 213L42 66')
    d(blue,'M-12-49L19-46L17 56L89 216L36 224L-10 60Z')
    d(gold,'M-23-44L-5 70L28 219M21-46L25 59L89 205',6)
    for i in range(9):tile(8+max(i-3,0)*7,-26+27*i,9,blue)
    end()
    d(teal,'M-61 36Q-18 58 51 34L54 60Q-18 79-65 54Z')
    d(gold,'M-64 53Q-4 74 52 58',3)
    o(-3,58,18,gold);star(-3,58,16,blue,8,.54)
    d(ivory,'M-49-27Q-110-2-106 67L-47 32L-14 11')
    d(blue,'M-84-10L-44-34L-17 4L-44 26L-105 68')
    for j in range(5):tile(-76+j*5,13-j*7,6,blue)
    d(skin,'M-65 37L-41 19L-27 16L-5 27L-11 33L-33 29L-51 53')
    g(7,-64,-8+11*sm(t,2.3,4.2))
    l(-7,24,-8,39,skin,22)
    e(-18,-4,39,43,dark)
    d(skin,'M-23-31L33-32L43-5L55 8L46 10Q46 40 22 39L-12 20L-31-6')
    d(dark,'M-28-30L8-33Q-9-24-12-10L-5 11L-14 10Q-10 22 7 28Q-24 27-26 9')
    d(dark,'M18-14Q31-21 40-12Q30-16 18-11')
    g(31,-6,0,1,blink(t,1.13,4.64))
    d(white,'M-16-3Q-1-10 8-3Q-2 7-16-3')
    d(dark,'M-20-5Q-3-8 8-3Q-3-5-15-1Z')
    o(2-4*sm(t,2.3,3.65),-2,3.4,dark);end()
    e(19,9,9,5,'f0a373');d(red,'M28 20L44 18L37 24')
    o(-15,13,4,gold);o(-15,23,6,ivory)
    d('faf0cf','M-51-11Q-92-68-28-71Q41-98 55-47Q63-26 22-24L-6-25L-34-10')
    for j in range(6):
        d(gold,f'M{-51+j*6} {-11-j*4}Q{-70+j*6}-58 {8+j*7} {-72+j*4}',2.5)
    d(teal,'M-63-47Q-8-20 45-59L46-47Q-6-9-60-39')
    g(32,-48,-13+4*sin(4*t))
    leaf(0,0,-78,68,27,teal,blue);l(0,0,13,-61,gold,2)
    blossom(0,0,14,gold,red,8);end()
    end()
    dip=sm(t,3.65,3.91)-sm(t,3.91,4.56)
    grip=sm(t,3.59,3.8)
    rot=-3-5*sm(t,.4,2.73)+4*dip
    g(38,-12,rot)
    d(ivory,'M-10-21L109-9L141-33L164 9L102 50L-4 30')
    d(blue,'M0-19Q69 6 130-26L165 28Q70 79-4 21')
    for j in range(6):tile(13+j*22,11+8*sin(j*.63),11,blue)
    d(gold,'M-4 24Q68 78 164 27M130-30L161 31',5)
    glove='M129-17L161-23Q176-41 188-34L215-34Q232-31 223-22L215-18L210-6L153 17Z'
    d('7b4428',glove);d(dark,glove,2)
    d('b56b3e','M163-20Q180-34 189-33L218-33Q226-32 222-28L186-23L153-5')
    d(gold,'M167-19Q184-28 193-27L220-28',1.4)
    l(145,-18,155,11,gold,4)
    for i in range(3):l(189,-10+5*i,211,-17+4*i,gold,1.5)
    # Embroidered wrist guard, with two weighted cords lagging the dip.
    g(145,-5,-24)
    rect(-10,-22,20,48,'5a332c')
    for side in (-8,8):l(side,-21,side,24,gold,2)
    for h in (-15,0,15):
        star(0,h,7,gold,6,.62);o(0,h,3,teal)
    end()
    e(201,-33,17*grip,2,dark)
    swing=sin(9*(t-3.68))*sm(t,3.68,3.93)*(1-sm(t,4.04,5.31))
    for k in range(2):
        g(160+8*k,12-3*k,-rot+6*sin(t*3+k)+16*swing-12*k)
        h=37+11*k
        d(dark,f'M0 0Q-6 18 0 {h}',2)
        d(gold,f'M0 0Q-4 18 1 {h}',1.3)
        o(0,h,4,dark);o(0,h,3,ivory)
        g(0,h+4,7*sin(4*t+k)+8*swing)
        d(red,'M-2-2Q-7 4-6 16L6 16Q8 7 2-2Z')
        d(gold,'M-3 1L3 1M-5 12L6 12M0 3L0 13',1.6)
        end();end()
    end();end()
    # Falcon's feet meet the glove. Fold wings in three stages.
    v=sm(t,.13,3.65)
    x,y=turn(202,-34,rot)
    flare=sm(t,2.66,3.57)
    fold=sm(t,4.08,4.98)
    tailfold=sm(t,3.82,4.55)
    beat=sin(t*9)
    g(865*(1-v)+(257+x)*v,207*(1-v)+(224+y)*v-26*sin(pi*v)-14*sin(pi*flare)+7*beat*(1-flare),-5*(1-v),.64+.24*v)
    # Spread the striped tail before lowering the legs.
    for j in range(-2,3):
        g(27,-32+dip*7,23+j*(4+12*flare*(1-tailfold)))
        d(dark,'M0-7L72-5Q82 0 72 5L0 7Z')
        l(63,-4,63,4,ivory,3);l(49,-4,49,4,gold,2)
        end()
    for side in [-1,1]:
        stroke=44*sin(t*9+side*.21)*(1-flare)
        ang=(-19+stroke+side*24-36*flare)*(1-fold)+(13+side*3)*fold
        g(14,-44+dip*7,ang,.95-.33*fold,.78-.36*fold)
        for j in range(10):
            spread=-45+7*j+(1-flare)*9*sin(t*9-.16*j)
            reach=85+21*sin(.41*j)
            leaf(0,0,spread,reach,28,'382435','85604a' if side>0 else '553735')
            leaf(0,0,spread,.71*reach,18,'dcb06d','bc8150')
            g(0,0,spread)
            d(ivory,f'M{reach*.75} -6Q{reach*.86} 0 {reach*.75} 6',2.6)
            l(15,0,reach*.85,0,'643730',1)
            end()
        d(dark,'M-1-16Q11-39 58-20Q53 11-3 17Z')
        for j in range(4):
            leaf(3,-5,-22+j*10,52-j*5,10,'b77d43',gold)
        for j in range(3):
            g(2,-11+j*7,-12+j*13)
            d(ivory,'M0-3L21-2L28 0L19 2L0 4Z')
            o(21,0,2,dark);end()
        end()
        if side<0:
            for xx in [-8,9]:
                foot=(xx*-.26+15)*(1-flare)+3*grip
                yy=-13*(1-flare)+xx*rot*.01745
                l(xx,-22+dip*7,xx+foot,yy-3,dark,6)
                l(xx,-22+dip*7,xx+foot,yy-3,'e8a440',3)
                g(xx+foot,yy,rot)
                l(-3,-10,3,-10,gold,2)
                for j in (-4,2):
                    toe=j-8+3*grip
                    d(gold,f'M4-4Q-2-5 {toe} -1',3.8)
                    d(dark,f'M{toe}-1Q{toe-4} 3 {toe+3*grip-2} {3+3*grip}',2.6)
                end()
            g(0,dip*7)
            bird='M-31-52Q-40-1 9-10L64-16L16-61Q-11-78-31-52'
            d(ivory,bird);d(dark,bird,2)
            for i in range(3):
                for j in range(4):leaf(-25+9*j+i*3,-45+i*9,43,10,5,dark)
            g(-19,-56,-22*sm(t,4.5,5.19)+11*sm(t,5.24,5.71))
            e(0,0,24,22,dark)
            d('ecd197','M-21-6Q-2-23 15-10L5-9L-3 9L-12-6Z')
            d(gold,'M-16-7Q-40-5-30 13Q-27 3-11 1')
            g(-7,-4,0,1,blink(t,4.27,5.28))
            o(0,0,6,gold);o(0,0,4,ink);o(-1,-2,1.4,white)
            end()
            end();end()
    end()
    for i in range(37):
        x=(q.uniform(0,1011)+33*t)%1021;y=(q.uniform(0,625)+32*t+15*cos(3*t+i))%616-43
        leaf(x,y,83*t+i*30,10,6,'ffd2a5','fff2db')
    end()
