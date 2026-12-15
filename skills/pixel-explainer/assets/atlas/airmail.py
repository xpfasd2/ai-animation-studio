"""By Airmail. A three-cut, hand-inked paper animation on a 960 x 540 stage."""
from functools import lru_cache
from math import sin, cos, pi, tau, exp, atan2, degrees
from random import Random
import wave

import numpy as np
import skia as sk

INK, CREAM, WHITE = '29231f', 'f6edd9', 'fff7e5'
BLUE, DARK, RED, PEACH, GOLD = '63aca4', '276865', 'de5746', 'e99782', 'eeb138'


def ease(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def ramp(t, a, b):
    return ease((t-a)/(b-a))


@lru_cache(48)
def dry(seed, dev):
    return sk.DiscretePathEffect.Make(2.4, dev, seed)


def pigment(k, a=1):
    return sk.Paint(Color=int('ff'+k, 16), AntiAlias=True, Alphaf=max(0, min(a, 1)))


def paper_path(points):
    p = sk.Path().moveTo(*points[0])
    for v in points[1:]:
        if len(v)==2:
            p.lineTo(*v)
        elif len(v)==4:
            p.quadTo(*v)
        else:
            p.cubicTo(*v)
    return p


# Stationary pulp and a second, moving dry-ink impression. Low-frequency tone
# is shared between frames to avoid compressing a fresh noise field each frame.
@lru_cache(1)
def tooth():
    rng = np.random.default_rng(2241)
    w, h = 1536, 864
    def noise(tile):
        return np.repeat(np.repeat(rng.normal(size=(h//tile,w//tile)),tile,0),tile,1)
    g = noise(1)*.82+noise(2)*.44+noise(4)*.22+noise(8)*.13
    g += .13*noise(16)+.07*noise(32)
    rgba = np.empty((h,w,4),np.uint8)
    rgba[:,:,:3] = np.where(g[:,:,None] > 0, [255,247,223], [82,51,26])
    rgba[:,:,3] = np.clip(np.abs(g)*16+np.maximum(0,g-1)*105,0,216)
    return sk.Image.fromarray(rgba,colorType=sk.ColorType.kRGBA_8888_ColorType)


class Pen:
    def __init__(self, canvas, t):
        self.c = canvas
        self.seed = int(t*12)%7

    def at(self, x, y, angle=0, scale=1, sy=None):
        self.c.save()
        self.c.translate(x,y)
        self.c.rotate(angle)
        self.c.scale(scale,scale if sy is None else sy)

    def back(self):
        self.c.restore()

    def stroke(self, path, width=2, k=INK, a=1):
        p = pigment(k,a)
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeWidth(width)
        p.setPathEffect(dry(self.seed,.58 if width>=1.6 else .32))
        self.c.drawPath(path,p)
        if width>=2:
            p.setStrokeWidth(width*.62)
            p.setPathEffect(dry(11-self.seed,1.37))
            p.setAlphaf(.39*a)
            self.c.drawPath(path,p)

    def line(self,*points,w=2,k=INK,a=1):
        self.stroke(paper_path(points),w,k,a)

    def shape(self,fill,*points,w=2,a=1,k=INK):
        path=paper_path(points).close()
        if fill:
            p=pigment(fill,a)
            p.setPathEffect(dry(2,.48))
            self.c.drawPath(path,p)
        if w:
            self.stroke(path,w,k,a)

    def oval(self,x,y,r,h,fill=None,w=1.8,a=1,k=INK):
        path=sk.Path().addOval(sk.Rect.MakeXYWH(x-r,y-h,r*2,h*2))
        if fill:
            self.c.drawPath(path,pigment(fill,a))
        if w:
            self.stroke(path,w,k,a)

    def block(self,x,y,w,h,k,angle=0,a=.86):
        self.at(x,y,angle)
        p=pigment(k,a)
        p.setBlendMode(sk.BlendMode.kMultiply)
        p.setPathEffect(dry(4,2.25))
        self.c.drawPath(paper_path([(0,0),(w,-1),(w+2,h),(1,h+1)]).close(),p)
        self.back()

    def heart(self,x,y,r,angle=0):
        self.at(x,y,angle,r/24)
        self.shape(RED,(0,23),(-9,14,-34,-4,-21,-16),(-11,-25,-2,-18,0,-10),
                   (3,-19,12,-23,20,-16),(33,-4,13,13,0,23),w=1.45)
        self.line((-17,-9),(-14,-14,-10,-13),w=2,k=WHITE)
        self.back()


def flight_line(p,x,y,w,h,t):
    for j in range(13):
        a=(j/13+t*.66)%1
        b=a+.029
        def wind(z):
            return (x+w*z,y+h*sin(z*tau))
        p.line(wind(a),wind(b),w=1.55,a=.84*sin(pi*a))


def houses(p,x,y,scale,seed,count=9):
    rng=Random(seed)
    p.at(x,y,0,scale)
    for j in range(count):
        w=rng.randint(115,179)
        h=rng.randint(123,260)
        r=rng.randint(40,76)
        drift=rng.uniform(-10,10)
        p.at(0,0,rng.uniform(-2,2))
        if j%3==1:
            p.block(5,-h+6,w-11,h,PEACH if j%2 else BLUE,-2,.47)
        p.shape(CREAM,(w*.17,-h-r+11),(w*.19,-h-r-27),(w*.25,-h-r-27),
                (w*.26,-h-r+10),w=1.45)
        p.shape(CREAM,(0,-h),(drift+27,-h-r),(w-33,-h-r-2),(w,-h),w=1.7)
        for i in range(25):
            u=(w-57)*i/25+drift+27
            p.line((u,-h-r+3),(w*i/25,-h-2),w=1.2,a=.76)
        p.line((-2,-h),(w+6,-h+1),(w-1,4),w=2.2)
        for row in range(int(h/61)):
            for col in range(3):
                u=18+col*w*.31
                v=-h+20+row*60
                p.line((u-3,v+29),(u+1,v),(u+18,v-2),(u+18,v+28),w=1.4)
                if (row+col+j)%5==1:
                    p.block(u+2,v+2,16,23,GOLD,0,.81)
                if (row+col+j)%4==0:
                    for a in range(5):
                        p.line((u+3*a,v+26),(u+3*a+3,v),w=1.5)
                p.line((u-6,v+29),(u+24,v+29),w=2.6)
                p.line((u+8,v+1),(u+9,v+26),w=1.17)
        p.back()
        p.c.translate(w,0)
    p.back()


def envelope(p,x,y,size,angle,beat,spread,seal=1):
    """Two folded paper wings hinge on the back edge and close behind the letter."""
    p.at(x,y,angle,size)
    for side in (-1,1) if spread>.065 else ():
        p.at(side*69,-7,0,side,1)
        # The inner fold follows the wing a fraction of a cycle late.
        lift=sin(beat)*spread
        bend=sin(beat-.64)*spread
        reach=10+spread*(72-9*lift)
        tip=-3+spread*(-25-55*lift)
        knee=-18-30*bend
        p.shape(WHITE,(0,-18),(45*spread,knee-16),(reach,tip),
                (reach-12,tip+17),(reach+2,tip+12),
                (reach-14,tip+35),(reach-8,tip+33),(reach-29,tip+48),
                (30*spread,22),(0,28),w=2.65)
        p.line((3,13),(32*spread,knee+6),(reach-8,tip+7),w=1.5)
        p.line((5,17),(reach-16,tip+27),w=1.25)
        p.shape(GOLD,(1,12),(34*spread,knee+5),(1,23),w=0,a=.64)
        p.back()
    p.shape(WHITE,(-78,-46),(78,-46),(79,48),(-78,49),w=3.7)
    p.shape('eaddc6',(-78,-46),(77,-46),(0,23),w=0)
    p.line((-77,46),(-20,1),w=2.2)
    p.line((78,46),(20,1),w=2.2)
    p.shape(WHITE,(-78,-46),(78,-46),(4,13,-3,13),w=2.7)
    for j in range(7):
        u=-70+j*21.6
        p.line((u,43),(u+6,36),k=RED if j%2 else DARK,w=3.2)
    if seal>0:
        p.heart(0,6,17*seal,-7)
    p.back()


def rays(p,x,y,t,radius=34):
    if not 0<t<1:
        return
    for j in range(9):
        a=tau*j/9+.23
        r=radius+22*t
        z=r+sin(pi*t)*(13+j%2*10)
        p.line((x+r*cos(a),y+r*sin(a)),(x+z*cos(a),y+z*sin(a)),
               k=INK if j%2 else RED,w=2.1,a=sin(pi*t))


def opening(p,t):
    z=1+.058*ease(t/1.8)
    p.at(410*(1-z),243*(1-z),0,z)
    p.block(-120,-50,342,279,GOLD,-4)
    p.block(136,96,355,321,BLUE,-2,.72)
    p.block(734,260,332,220,PEACH,4)
    p.oval(810,85,87,87,RED,0,.8)
    houses(p,525,410,.61,13,6)
    p.line((-22,413),(981,410),w=3.1)
    p.line((520,412),(589,435),(993,431),w=1.3)
    for j in range(30):
        xx=539+j*18
        p.line((xx,414),(xx+14,420+sin(j)*3),w=1,a=.45)
    # Shop window, striped awning and a public clock on its bracket.
    p.line((89,-35),(85,410),(165,413),(162,-17),w=3.5)
    p.line((-9,162),(129,162),(132,409),w=2)
    # A few volumes lean against the shop window.
    p.line((-8,323),(128,322),w=2.5)
    for i in range(6):
        p.at(4+i*16,321,4 if i<5 else 18)
        h=41+18*sin(i*7)+8
        p.shape((WHITE,PEACH,BLUE,GOLD)[i%4],(0,0),(0,-h),(14,-h),(14,0),w=1.7)
        p.line((2,-h+7),(12,-h+7),w=1.2)
        p.line((2,-7),(12,-7),w=1.2)
        p.back()
    for i in range(5):
        p.line((7+i*5,381),(22+i*5,352),w=1.2)
    for j in range(6):
        u=-30+j*32
        p.shape(INK if j%2 else WHITE,(u+8,43),(u+38,43),(u+31,142),
                (u+17,173,u,142),w=2)
    p.line((164,57),(271,54),(271,78),w=3.2)
    p.line((163,89),(203,86,218,55),w=1.8)
    p.oval(269,112,46,46,CREAM,3.1)
    p.oval(269,112,41,41,w=1.45)
    for j in range(12):
        a=tau*j/12
        p.line((269+33*cos(a),112+33*sin(a)),(269+39*cos(a),112+39*sin(a)),w=1.7)
    p.line((255,98),(269,112),(274,83),w=3.1)
    p.at(269,112,60*int(t*3)/3)
    p.line((0,5),(0,-37),k=RED,w=1.5)
    p.back()
    p.line((150,-6),(476,123,991,14),w=1.7)
    for j in range(4):
        u=553+67*j
        p.line((u,153+j*13),(u+9,142+j*13,u+19,154+j*13),
               (u+28,145+j*13,u+35,151+j*13),w=2)
    # An iron park bench.
    p.at(682,341)
    for j in range(4):
        p.line((0,7*j),(167,7*j-1),w=3.1)
    for u in (11,154):
        p.line((u,-7),(u+4,68),w=3)
        p.line((u,44),(u-8,68),w=2)
    p.line((-7,39),(177,38),w=5)
    hop=sin(pi*ramp(t,1.03,1.53))
    p.at(112-32*ramp(t,1.03,1.53),-18-28*hop,-8*hop)
    for u in (-6,4):
        p.line((u,8),(u+2,17),(u-4,18),w=1.8)
    p.shape(INK,(-13,4),(-25,-20,0,-19,5,-6),(32,-10),(21,-1),(9,9,-8,16,-13,4),w=2)
    p.oval(-11,-9,2.5,2.5,CREAM,0)
    p.shape(GOLD,(-17,-11),(-27,-8),(-17,-5),w=1)
    p.line((-4,1),(2,8,13,-1),w=1.5,k=WHITE)
    p.back()
    p.back()
    for j in range(19):
        p.line((314+j*6,417+j%4),(406+j*7,415-j%6),w=1.8,a=.57)
    p.at(383,412,2.5*sin(42*t)*ramp(t,.32,.59)*(1-ramp(t,.59,.79)))
    p.shape(RED,(-75,-7),(-78,-195),(-78,-248,76,-247,74,-197),(75,-6),w=3.4)
    p.line((-86,-192),(81,-194),w=4)
    p.line((-77,-185),(73,-187),w=1.6)
    p.line((-42,-222),(4,-239,40,-220),k=WHITE,w=2.4)
    p.shape(INK,(-61,-166),(57,-168),(58,-151),(-60,-149),w=2.4)
    for j in range(18):
        p.line((41+j*1.76,-20),(47+j*1.45,-94-j*2),w=1.23,a=.74)
    p.shape(CREAM,(-38,-122),(29,-122),(29,-79),(-37,-77),w=2.35)
    p.line((-37,-122),(-4,-95),(29,-121),w=1.8)
    p.line((-38,-78),(-16,-102),w=1.7)
    p.line((29,-80),(9,-102),w=1.6)
    p.shape(INK,(-85,-24),(81,-27),(84,2),(-82,2),w=3)
    p.back()
    rays(p,379,250,(t-.39)/.58,67)
    if t>.51:
        a=ramp(t,.51,1.1)
        b=ramp(t,.94,1.95)
        p.c.save()
        p.c.clipRect(sk.Rect.MakeLTRB(-120,-70,1100,254+222*b))
        envelope(p,382+531*b,284-140*a+38*b+9*sin(12*t),
                 .64+.31*b,4+13*sin(7*t),t*18,ramp(t,.74,1.13))
        p.c.restore()
    p.back()

def crossing(p,t):
    q=(t-1.75)/1.75
    p.block(640-q*840,0,270,540,PEACH,-7,.84)
    p.oval(904-200*q,140,126,126,GOLD,0,.96)
    p.block(196-q*610,342,740,230,BLUE,2)
    houses(p,-100-745*q,597,.83,83,19)
    # Laundry, antennas and telegraph wires slide at different speeds.
    p.at(-1400*q,-1)
    for i in range(5):
        x=-80+i*588
        p.line((x,-27),(x+287,164,x+592,-38),w=2.6)
        if i==2:
            for j in range(4):
                xx=x+167+j*67
                p.at(xx,53-abs(2-j)*6,-8+9*sin(9*t+j))
                p.shape((RED,CREAM,BLUE,GOLD)[j],(0,0),(46,-3),(44,59),(4,62),w=1.9)
                p.line((8,-6),(9,8),w=3.2)
                p.back()
    p.back()
    flight_line(p,-74,215,362,42,t)
    flight_line(p,-180,246,456,29,t-.02)
    for j in range(3):
        d=sin(4*t+j)
        p.line((38+25*d,300+17*j),(214+33*d,300+17*j),w=2,a=.79)
    y=244-32*sin(tau*q)+12*sin(15*t)
    x=327+310*q+233*ramp(q,.66,1)
    envelope(p,x,y,1.85+.23*sin(q*pi),-9*cos(q*tau)+5*sin(t*10),18*t,1)
    for i in range(6):
        v=1-(t*.7+.225*i)%1
        xx=v*1150-120
        yy=457+58*sin(t*5+i*4)
        p.at(xx,yy,80*sin(i+t*6))
        p.shape(RED if i%2 else GOLD,(-20,0),(2,-20,27,0),(6,11,-20,0),w=1.6)
        p.line((-27,1),(9,-2),w=1.1)
        p.back()


def woman(p,t,hand,lift):
    # A loose ribbon has a travelling wave. The knot remains fixed at the collar.
    for i in (1,0):
        band=[]
        for j in range(31):
            a=j/30
            band.append((710+307*a,308+i*39+a*(30*sin(8*a-6*t+i)+14*sin(6*a-9*t)-39)))
        p.shape(PEACH if i else RED,*band,
                *((u,v+23+4*sin(j)) for j,(u,v) in enumerate(band[::-1])),w=2)
    p.shape(BLUE,(576,583),(574,358,618,303,667,300),(737,286,797,337,834,590),w=3)
    p.line((599,563),(597,368,656,317),w=1.7)
    for i in range(4):
        y=380+i*48
        p.oval(635-i*3,y,6,7,GOLD,2)
        p.line((632-i*3,y),(637-i*3,y+1),w=1.4)
    # Fine screen-printed dots on the coat.
    for i in range(8):
        for j in range(8):
            u=673+j*21+(i%2)*8
            v=369+i*24
            if u<737+(v-334)*.33:
                p.oval(u,v,2.9,3,CREAM,0,.76)
    # The raised forearm uses the palm position as its joint target.
    hx,hy=hand
    ex=548+11*sin(t*5)+12*lift
    ey=484-37*lift
    p.shape(BLUE,(723,347),(747,381,686,449,ex+32,ey+31),
            (ex+3,ey+38,ex-31,ey+15),(hx+11,hy+35),(hx+66,hy+6),
            (ex+18,ey-40),(674,324,688,327),w=3.2)
    p.line((ex+17,ey-39),(ex+7,ey-11),w=1.8)
    for i in range(12):
        p.line((ex+23+i*7,ey+27-i*3),(ex+38+i*7,ey+14-i*3),w=1.2)
    p.shape(CREAM,(hx+13,hy+48),(hx-4,hy+20),(hx+49,hy-11),(hx+72,hy+14),w=2.6)
    p.oval(hx+50,hy+11,4,4,INK,0)
    p.line((hx+8,hy+29),(hx+58,hy-1),w=1.5)
    p.shape(CREAM,(646,304),(648,244),(703,224),(700,301),w=3)
    nod=8*sin(t*3.5)-11*lift+6*ramp(t,4.7,5.54)
    p.at(677,266,nod)
    p.c.translate(-677,-266)
    # Bun, flyaways and the uneven edge of the bob.
    for i in range(11):
        angle=tau*i/11
        p.oval(781+34*cos(angle),135+30*sin(angle),25,24,INK,1)
    p.oval(777,136,51,43,INK,1)
    for i in range(21):
        angle=i*2.41
        x=779+(20+i)*cos(angle)
        y=137+(18+i)*sin(angle)
        p.oval(x,y,9+i%4,10,None,1.14,.68,CREAM)
    for i in range(4):
        p.line((751,122),(820,57,843,99+7*i,833+i*3,81+i*3+6*sin(9*t+i)),w=1.5)
    p.shape(CREAM,(642,264),(614,262,588,254,590,222),(590,195),
            (548,191),(605,147),(611,74,723,91,727,154),
            (733,202,714,234,699,244),(699,267),w=3.5)
    p.shape(INK,(594,148),(595,79,660,74,720,104),(780,123,774,215,700,240),
            (695,216),(716,187,679,188),(660,146),(660,130),
            (638,151,597,148),w=2)
    for i in range(14):
        p.line((669+i*6,124),(683+i*6,148,689+i*5,185,703+i*3,213),w=1.15,k=CREAM,a=.77)
    for j in range(3):
        p.line((646+j*3,119),(642,136+6*j,620-j*5,156,614-j*6,147),w=2)
    p.oval(693,197,16,19,CREAM,2.5)
    p.line((687,198),(693,185,700,198,690,202),w=1.8)
    p.oval(697,219,6,7,GOLD,2)
    p.oval(650,206,20,13,PEACH,0,.88)
    for dx,dy in ((-10,-3),(-3,2),(4,-1),(8,4)):
        p.oval(650+dx,206+dy,1.25,1.2,INK,0)
    # Eyelids close on impact. Her pupil follows the seal up from her palm.
    shut=max(exp(-((t-z)/.057)**2) for z in (3.69,4.68,5.78))
    look=9*lift-14*ramp(t,4.85,5.59)
    p.line((606,155-5*lift),(616,148-8*lift,627,154-7*lift),w=3)
    p.oval(612,178,24,24,None,2.7)
    p.line((635,173),(683,175),w=2.3)
    p.line((587,175),(576,173),w=2)
    p.oval(607,176+look*.55,4,7*(1-shut)+.16,INK,0)
    p.line((599,177),(605,175-13*(1-shut)+8*shut,618,175+3*shut),w=2.35)
    for i in range(3):
        p.line((599+i*4,175-i),(593+i*5,169-i*2),w=1.7)
    smile=ramp(t,4.7,5.34)
    p.line((590,225),(605,223+19*smile,621,225-12*smile),w=2.6)
    p.line((618,214+11*(1-smile)),(623,213+11*(1-smile)),w=1.3)
    # A mustard beret, deliberately out of register by a few millimetres.
    p.at(674,100,-11+3*sin(t*5))
    p.shape(GOLD,(-91,19),(-92,-5,-61,-47,-7,-46),(65,-49,107,-7,82,21),
            (53,14,-36,13,-91,19),w=2.8)
    p.line((-88,24),(-26,15,38,22,81,27),w=4)
    p.line((-3,-46),(-4,-56,2,-60),w=4.3)
    for j in range(9):
        p.line((41+4*j,9),(49+4*j,-7+j*.88),w=1.3)
    p.back()
    p.back()
    p.shape(RED,(620,288),(650,295,704,290,730,274),(745,303),(656,332,616,309),w=2.6)
    p.line((636,303),(681,307,718,290),w=1.35)
    p.oval(734,294,21,18,RED,2)
    p.line((725,284),(729,299,741,303),w=1.7)


def landing(p,t):
    p.block(29,42,272,346,BLUE,-2,.69)
    p.block(691,-22,302,457,PEACH,2,.88)
    p.oval(313,148,104,104,GOLD,0,.92)
    houses(p,-80,439,.62,44,6)
    p.line((-24,445),(983,443),w=3.5)
    p.line((14,-20),(20,540),w=3.4)
    p.line((48,-31),(51,446),w=2.2)
    p.line((922,-20),(919,454),w=4)
    p.line((39,31),(932,30),w=1.7)
    # Printed sill and a narrow vase of dancing stems.
    p.block(-7,453,583,127,GOLD,-1,.71)
    p.line((0,477),(941,474),w=1.9)
    for i in range(5):
        x=133+32*(i-2)+6*sin(t*4+i)
        y=311+23*sin(i*4)
        p.line((147,415),(141,370,x,y),w=1.6)
        for j in range(5):
            a=j*tau/5
            p.oval(x+8*cos(a),y+8*sin(a),6,6,RED,0)
        p.oval(x,y,4,4,INK,0)
    p.shape(CREAM,(124,369),(167,369),(169,391),(189,405,176,446),
            (114,446),(106,400,124,392),w=2.6)
    for i in range(7):
        p.line((117+4*i,438),(126+4*i,415),w=1.25)
    lift=ramp(t,3.62,4.55)
    knock=12*exp(-8*max(t-4.61,0))*sin(26*max(0,t-4.61))
    hx=465-36*lift-8*ramp(t,4.91,5.52)
    hy=418-95*lift+knock-16*ramp(t,4.95,5.67)
    woman(p,t,(hx,hy),lift)
    p.at(hx,hy)
    p.shape(CREAM,(39,-2),(23,-31,8,-28,-4,-41),(-20,-46,-13,-24,0,-17),
            (-56,-15,-87,-32,-91,-18),(-89,-9,-68,5,-39,9),
            (-26,15,-14,15,3,26),w=2.65)
    p.line((-85,-12),(-63,-6,-40,-7),w=1.6)
    p.line((-72,-5),(-43,-1,-27,-3),w=1.35)
    p.back()
    f=ramp(t,3.49,4.61)
    x=-141*(1-f)+(hx-32)*f
    y=hy-59-162*(1-f)-83*sin(pi*f)
    if t<4.57:
        flight_line(p,x-274,y+12,149,18,t)
    angle=13*sin(pi*f)-9*(1-f)-3*f
    release=ramp(t,4.92,5.64)
    envelope(p,x,y,.78+.12*f,angle,18*t,1-ramp(t,4.39,4.77),1 if t<4.84 else 0)
    p.line((hx-3,hy+6),(hx-27,hy-8,hx-60,hy-9),w=2.8)
    if t>=4.84:
        u=x+19*release+9*sin(pi*release)
        v=y+6-121*release
        r=16+23*release+6*sin(pi*release)
        p.heart(u,v,r,-6+10*sin(8*t))
        rays(p,u,v,(t-5.34)/.72,42)
        for i in range(2):
            p.line((u-7+i*12,v+r+11),(u-20+i*12,v+r+17,u-9+i*12,v+r+32),
                   a=sin(pi*release),w=1.75)


def draw(c,key,t):
    c.clear(0xfff6edd9)
    # The drawing changes on twos while titles and sound stay on the 24 fps clock.
    t=int(t*12+.0001)/12
    p=Pen(c,t)
    if t<1.75:
        opening(p,t)
    elif t<3.5:
        crossing(p,t)
    else:
        landing(p,t)
    c.drawImageRect(tooth(),sk.Rect.MakeWH(960,540),sk.SamplingOptions(sk.FilterMode.kLinear))


def stamp(title,lang,width):
    """A letterpress title sits in the margin under the pavement."""
    from font_paths import font_path
    face=sk.Typeface.MakeFromFile(font_path("msyhbd.ttc" if lang=="zh" else "georgiab.ttf"))
    font=sk.Font(face,35 if lang=="zh" else 39)
    if 0 in font.textToGlyphs(title):
        raise ValueError("Missing title glyphs")
    def overlay(surface,t):
        c=surface.getCanvas()
        c.save()
        c.scale(width/960,width/960)
        c.translate(44,482+19*(1-ramp(t,0,.21)))
        c.rotate(-2)
        a=ramp(t,-.08,.22)*(1-ramp(t,1.39,1.73))
        c.drawString(title,0,0,font,pigment(INK,a))
        p=Pen(c,t)
        p.line((-1,12),(78,8,font.measureText(title)+3,11),k=RED,w=3,a=a)
        for i in range(3):
            x=font.measureText(title)+17+12*i
            p.line((x,-6),(x+7,-19),k=DARK if i==1 else RED,w=4,a=a)
        c.restore()
    return overlay


def music(target):
    """Soft felt piano, paper flicks, mailbox latch and one tiny bell."""
    rate=48000
    t=np.arange(6*rate)/rate
    stereo=np.zeros((len(t),2))
    rng=np.random.default_rng(220)

    def add(at,samples,pan=0):
        i=round(at*rate)
        signal=samples[:len(t)-i]
        stereo[i:i+len(signal)]+=signal[:,None]*[1-pan,1+pan]

    def piano(at,midi,level,sustain=.9,pan=0):
        f=440*2**((midi-69)/12)
        phase=tau*f*t
        wavelet=np.zeros_like(t)
        for n,amp in enumerate((1,.41,.17,.081,.044,.021),1):
            arg=phase*n*(1+.00016*n*n)
            wavelet+=amp*(sin(n*.4)*.08+1)*np.exp(-t*(1+.84*n)/sustain)*(
                .56*np.sin(arg)+.44*np.sin(arg*1.002))
        add(at,wavelet*(1-np.exp(-t*115))*level,pan)

    for i,(start,chord) in enumerate(((.02,[45,52,60,64,71]),(.87,[50,57,60,66,69]),
            (1.77,[43,50,59,64,69]),(2.66,[47,54,60,64]),(3.54,[48,55,59,62,67]),
            (4.61,[50,57,60,66]),(5.23,[43,55,59,62,69]))):
        for j,n in enumerate(chord):
            piano(start+.008*j,n,.14 if not j else .087,1.58 if not j else 1.17,(j-2)*.09)
    for j,(at,n) in enumerate(((.58,76),(1.1,78),(1.53,81),(1.87,83),(2.24,86),
            (2.54,83),(2.99,81),(3.18,78),(3.91,76),(4.23,74),(4.63,69),(5.04,74),(5.36,79))):
        piano(at,n,.085,.57,.17*sin(j))
    for at,pan in ((.52,-.3),(.73,-.22),(1.15,-.1),(1.46,.12),(1.94,-.21),
                   (2.3,-.12),(2.65,.08),(3,.18),(3.35,.22),(3.92,-.34),(4.29,-.23),(4.6,-.08)):
        u=t[:7200]
        noise=rng.standard_normal(len(u))
        flutter=np.diff(np.convolve(noise,np.ones(6)/6,mode='same'),prepend=0)
        add(at,.22*flutter*np.sin(pi*u/.15)**3,pan)
    for at,f in ((.49,690),(.64,482),(4.6,363),(5.01,1125),(5.25,1520)):
        u=t[:30000]
        tone=np.sin(tau*f*u)+.28*np.sin(tau*f*2.62*u)
        add(at,.12*tone*np.exp(-(8 if at>=5 else 62)*u)*(1-np.exp(-1250*u)))
    stereo*=np.clip((6-t)/.34,0,1)[:,None]
    with wave.open(str(target),"wb") as out:
        out.setparams((2,2,rate,0,"NONE",""))
        out.writeframes((stereo*(26600/np.max(np.abs(stereo)))).astype('<i2').tobytes())
