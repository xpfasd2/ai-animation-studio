"""Nine short nature fantasies. Scene units are 1/960 frame width, time in seconds."""
from functools import lru_cache
from math import sin, cos, atan2, degrees, pi, tau, exp
from pathlib import Path
from random import Random

import skia as s

cream = 'fff6cf'


def smooth(v):
    v = min(1, max(0, v))
    return v*v*(3-2*v)


def color(k, a=1):
    return (min(255, max(0, int(a*255))) << 24) + int(k,16)


def paint(k, a=1, w=0):
    p = s.Paint(AntiAlias=True)
    if isinstance(k,str):
        p.setColor(color(k,a))
    else:
        p.setShader(k)
        p.setAlphaf(min(1,max(0,a)))
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeCap(s.Paint.kRound_Cap)
        p.setStrokeJoin(s.Paint.kRound_Join)
        p.setStrokeWidth(w)
    return p


def grad(x,y,u,v,*cols):
    return s.GradientShader.MakeLinear([(x,y),(u,v)], [color(i) for i in cols])


def oval(c,k,x,y,r,h=None,a=1,w=0):
    if h is None:
        h=r
    c.drawOval(s.Rect.MakeXYWH(x-r,y-h,r*2,h*2),paint(k,a,w))


def glow(c,k,x,y,r,a=1):
    shader=s.GradientShader.MakeRadial((x,y),r,[color(k,1),color(k,.38),color(k,0)], [0,.33,1])
    oval(c,shader,x,y,r,a=a)


def path(*pts):
    p=s.Path().moveTo(*pts[0])
    for v in pts[1:]:
        if len(v)==6:
            p.cubicTo(*v)
        elif len(v)==4:
            p.quadTo(*v)
        else:
            p.lineTo(*v)
    return p


def ink(c,k,*pts,a=1,w=0):
    p=path(*pts)
    c.drawPath(p,paint(k,a,w))
    return p


def start(c,x,y,angle=0,scale=1,h=None):
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(scale,scale if h is None else h)


@lru_cache(5)
def plate(key):
    return s.Image.open(str(Path(__file__).with_name(key+'.png')))


def setpiece(c,key):
    c.drawImageRect(plate(key),s.Rect.MakeWH(960,540),s.SamplingOptions(s.FilterMode.kLinear))


def glints(c,x,y,w,h,t,n=100,k=cream):
    r=Random(441)
    for i in range(n):
        u,v=r.uniform(x,x+w),r.uniform(y,y+h)
        g=max(0,cos(3*t+r.random()*30))**4
        oval(c,k,u+sin(t+i)*6,v,g*r.uniform(1,9)+.2,.4+g*.6,.8*g)


def gull(c,x,y,a,z,k):
    start(c,x,y,0,z)
    for side in [-1,1]:
        start(c,0,0,0,side,1)
        v=sin(a)
        ink(c,k,(0,0),(5,-6-4*v,11,-2-10*v),(16,-1-12*v,25,-4-17*v),
            (20,1-15*v,11,1-10*v),(5,-2-4*v,0,3))
        c.restore()
    c.restore()


def whale(c,t):
    # The spine's travelling wave reaches the tail one beat after the shoulder.
    q=1.63*t
    fin=34*sin(q-.36)
    y=61*sin(q-2.12)
    x=685-84*t
    # Lift over the lantern instead of intersecting its roof on the final beat.
    lift=smooth((t-3.68)/1.2)
    start(c,x,193+47*cos(t*.92)-84*lift,-7*cos(q*.6),1.14-.026*t)
    dark='223443'
    # Far fin, tail stock, paired flukes
    start(c,-96,37,26*lift,1,1-.27*lift)
    c.translate(96,-37)
    ink(c,grad(0,10,0,112,'142734','56636c','b2b9b1'),(-103,20),
        (-168,70+fin,-147,115+fin,-195,130+fin),(-162,137+fin,-125,112+fin,-70,48))
    c.restore()
    start(c,210,y,17*sin(q-1.2))
    # The aft edge flexes about the notch, later than the peduncle.
    bias=12*sin(q-2.54)
    fluke=ink(c,grad(0,-79,0,78,'d2dcd8','6c828d','35495a','172637','4e6271','a1adae'),(-23,-6),
        (10,-14,64,-36,89+bias,-81),(89+bias,-41,56,-16,31,-1),
        (46,17,38,48,26-bias,80),(26,39,-13,13,-21,6))
    c.save()
    c.clipPath(fluke,doAntiAlias=True)
    for i in range(10):
        f=i/10
        ink(c,'b2c1ca',(-14+39*f,1),(64+f*22,-36+21*f,89+bias,-81),a=.23,w=1.5)
        ink(c,'8b969f',(-14+39*f,1),(26*f+11,24,26-bias,80),a=.22,w=1.4)
    c.restore()
    ink(c,'fffcf0',(-13,-8),(10,-14,64,-36,89+bias,-81),a=.83,w=1.5)
    c.restore()
    spine=.48*y
    ink(c,dark,(50,spine+5),(83,spine-28,85,spine-42,103,spine-52),
        (100,spine-19,108,spine-11,134,spine+10))
    body=ink(c,grad(0,-74,0,74,'b7c1bf','637a84','344958','1c2d3c','293b4a','7e8990','dcdad0'),
        (-244,-10),(-229,-56,-112,-84,-32,-67),(81,-55,119,y-18,217,y-7),
        (220,y+8),(118,y+17,80,58,-64,67),(-149,72,-215,51,-240,19),(-248,9,-244,-10))
    c.save()
    c.clipPath(body,doAntiAlias=True)
    # Subtle reflected light along the muscle groups. Curvature follows the tail.
    for i in range(19):
        v=-51+i*4.6
        ink(c,'9db6c2' if i%3 else '122d43',(-242,v*.32),(-132,v*1.3,-53,v,6,v*.89),
            (87,v*.74,132,y+v*.28,219,y+.12*v),w=1+i%5,a=.065)
    for i in range(5):
        a=cos(q+i*.36)
        ink(c,'f3eadc',(-234,-30+i*3),(-110,-55+a*13,4,-41+a*7,131,y*.74-22),w=1.3,a=.17)
    ink(c,grad(0,8,0,75,'333f48','a6adb0','ede2d3','6c7985'),(-253,-3),
        (-208,-2,-172,7,-127,9),(-71,18,-95,29,5,38),(44,40,73,37,142,83+y),(116,154),(-240,93))
    for i in range(19):
        ink(c,'243647',(-246+i*5,-5+i*.88),(-196+i*4,54-i*2,-127+i*5,77-i*2,24+i*5,66-i*1.5),w=1.2,a=.55)
    for i in range(14):
        ink(c,'f8ebcf',(-244+i*5,-5+i*.88),(-194+i*4,54-i*2,-125+i*5,77-i*2,26+i*5,66-i*1.5),w=1.25,a=.52)
    # Moving sun pools run along the shoulder as it rolls toward the light.
    for i in range(5):
        u=-171+61*i+12*sin(q+i)
        v=-46+6*cos(i*2+t)+.18*i*i
        glow(c,'b8ebff',u,v,45,.22+.12*cos(i+q))
        for j in range(6):
            p=u+j*6
            ink(c,'d2fbff',(p,v-16+sin(p*.16+q)*7),(p+8,v+8,p+18,v+12+6*sin(q+j*.55)),a=.12,w=2.7)
    ink(c,'131b23',(-245,-5),(-197,7,-157,-2,-108,15),w=3)
    ink(c,'e1d9c9',(-245,-7),(-203,4,-175,-8,-119,11),w=1,a=.76)
    r=Random(196)
    for i in range(1450):
        u,v=r.uniform(-248,190),r.uniform(-80,76)
        oval(c,'fff6db' if i%3 else '0f1f28',u,v+smooth((u-45)/160)*y,r.uniform(.3,3),r.uniform(.3,1.4),r.uniform(.05,.22))
    c.restore()
    ink(c,'fff3df',(-239,-18),(-212,-55,-111,-78,-43,-67),w=1.6,a=.85)
    for i in range(29):
        a=i%3
        u=-226+i*4
        v=-24-28*sin(i/17)+7*sin(i*4)
        oval(c,'233c49',u,v,2+a,1+a)
        oval(c,'b3b5aa',u-1,v-1,1+a,.65+a)
    for i,k in enumerate(['233442','92897a','13202e','f4edd7']):
        oval(c,k,-111-i*.65,10-.3*i,9-i*2.6,5-i*1.4)
    ink(c,'dfd5c4',(-125,12),(-109,22,-93,11),w=1.25,a=.66)
    blink=exp(-((t-2.42)/.096)**2)
    ink(c,'1f3340',(-122,6),(-112,4+13*blink,-101,7),w=4+4*blink)
    start(c,-66,20,fin*.76-27*lift)
    ink(c,grad(20,0,56,87,'485c68','1b2c3a','576773','eeebda'),(-12,2),
        (-5,-16,32,-3,46,13),(77,40,95,89,159,111),
        (131,123,80,107,53,84),(31,70,18,62,12,47),(-3,38,-9,20,-12,2))
    for i in range(11):
        f=i/10
        ink(c,'bfc7c0',(6+19*f,7+10*f),(50,56,70+42*f,89+8*f,130+16*f,108),a=.13,w=1.2)
        oval(c,'dfdfd9',27+i*8,61+i*4.76,4,1.5,.48)
    ink(c,'dce9e4',(-8,2),(34,-7,59,31,83,57),w=1.3,a=.62)
    c.restore()
    # Translucent vapour has a soft leading edge and drifts away before
    # the heavier droplets return.
    for i in range(56):
        age=t-1.04-1.05*((i*.618)%1)
        if 0<age<1.44:
            f=age/1.44
            u=-95+f*(32*sin(4*i)+64*f)
            v=-68-(123+35*cos(i))*f*(1.4-f)
            glow(c,'f9ffff',u,v,6+47*f,.145*sin(pi*f))
    # Sample each particle's entire trajectory even while dormant. Otherwise
    # each new droplet shifts the random stream and the whole plume flickers.
    for i in range(490):
        age=t-1.07-r.random()*.72
        speed=r.uniform(117,285)
        drift=r.uniform(-28,112)
        size=r.uniform(.4,2.35)
        f=age/1.65
        if 0<f<1:
            px=-95+f*drift+30*f*f
            py=-68-speed*f+150*f*f
            if py<-67:
                if i%10==0:
                    glow(c,'fffcf2',px,py,13+16*f,.12*(1-f))
                oval(c,'fffcf1',px,py,size*(.45+f),a=(1-f)*.81)
    c.restore()


def headland(c,t):
    setpiece(c,'104')
    glints(c,513,402,174,53,t)
    # A shadow crosses the water before the flukes clear the cape.
    start(c,725-41*t,440,0,1,.14)
    glow(c,'163a52',0,0,242,.44)
    c.restore()
    for i in range(7):
        u=501+i*65
        v=482+32*sin(i*5)
        ink(c,'d5faf6',(u,v),(u+16,v+sin(3*t+i)*6,u+41,v-3),w=1.45,a=.37+.22*sin(i+t*3))
    whale(c,t)
    for i in range(11):
        gull(c,(i*71+97*t)%1150-70,333+24*sin(.94*t+i*1.2)-i*7,6*t+i,.28+i*.038,'384251')
    glow(c,'fff1c1',78,63,205,.19+.12*sin(t))
    glow(c,'ffdc9a',123,274,28,.26+.7*max(0,cos(2.6*t))**10)
    r=Random(79)
    for i in range(61):
        x=r.random()*421
        y=535+r.uniform(-4,53)
        f=r.uniform(31,87)
        a=11+sin(4.2*t+x*.025)*11+5*sin(t*2.2+i)
        k=r.choice(['ddab43','a3792d','896529','ffd275'])
        ink(c,k,(x,y),(x+a*.25,y-.6*f,x+a,y-f),w=1.24)
        for j in range(4):
            ink(c,'ffe5a6',(x+a-j*1.2,y-f+j*3),(x+a+2+j%2*2,y-f+j*3-7),w=1.55)


def moth(c,t):
    setpiece(c,'105')
    x,y=474-96*cos(t*.99),240+44*sin(t*1.25)+6*sin(t*9)
    # Dim horizontal echo in the pool breathes with the wing area.
    for i in range(32):
        dx=sin(i*1.77+t*4)*28
        w=(22+61*(.61+.35*sin(t*8.2-.08)))*(1-i/50)
        oval(c,'ffbc57',x+dx,466+i*1.9,w,1.35,.11+.085*cos(3*t+i))
    glow(c,'ffb947',x,485,133,.17)
    glints(c,x-87,468,165,55,t,180,'ffcd69')
    start(c,x,y,11*sin(1.1*t),.86+.17*sin(t*.7))
    glow(c,'e47917',0,0,249,.32)
    for d in [-1,1]:
        # Project the rib lengths into the screen as the wing hinges.
        z=.66+.33*sin(t*8.2+d*.07)
        start(c,0,0,2*d*sin(t*8),d*z,1)
        for j in range(2):
            start(c,0,8,33-49*j,.9+.18*j,.94)
            wing=ink(c,grad(0,0,230,-96,'fff8ab','eb8b21','558e8a','ffc760'),
                     (0,0),(64,-31,144,-130,237,-108),(226,-100,209,-76,208,-51),
                     (201,-14,129,19,81,24),(38,28,22,21,0,0),a=.56)
            c.drawPath(wing,paint('ffecad',.96,2.1))
            c.save()
            c.clipPath(wing,doAntiAlias=True)
            # A copper/blue specular band travels in wing space.
            beam=75+145*z
            glow(c,'73fef7',beam,-54,80,.38)
            for idx in range(3):
                u=beam+idx*6
                ink(c,'d5ffff',(u-38,-136),(u+16,-60,u+22,24),w=4-idx,a=.27)
            for idx in range(58):
                u=50+(idx*47)%183
                v=-96+(idx*31)%127
                oval(c,'fffa9b',u,v,1+idx%3*.35,a=.57+.36*sin(t*5+idx))
            c.restore()
            for i in range(17):
                f=i/16
                u=42+167*f
                v=23-3*f-67*f**4
                ink(c,cream,(u,v),(u-16,v-35,73*f,-77*f,7,-3),w=1.1,a=.85)
                oval(c,'fee17f',u-1,v-6,2.5-f,.9+f,.85)
                ink(c,cream,(3,3),(113,-57-26*f,176,-56-48*f,230,-102),w=.75,a=.32)
            for r,k in [(18,'ffd564'),(16,'284346'),(11,'418583'),(5,cream)]:
                oval(c,k,163,-33,r,r*.84,.9)
            for n in range(21):
                q=n*tau/21
                oval(c,cream,163+21*cos(q),-33+18*sin(q),1.4,a=.86)
            ink(c,'fdffc5',(153,-35),(159,-48,171,-41),w=1.8,a=.93)
            c.restore()
        # Silk streamers follow the hindwing with increasing phase delay.
        def ribbon(f,n):
            roll=sin(t*4-3.1*f)
            return 11+81*f+24*sin(pi*f)+f*37*roll+n*11*f,14+f*(190+12*sin(3*t-2*f))-n*f*4
        ink(c,'fab85c',*[ribbon(i/40,0) for i in range(41)],
            *[ribbon(i/40,3) for i in range(40,-1,-1)],a=.16)
        for i in range(5):
            ink(c,'ffcf78',*[ribbon(j/40,i) for j in range(41)],a=.79,w=3-.45*i)
        for j in range(12):
            oval(c,'fff2a3',*ribbon(.19+j*.068,2),2,2.6,.8)
        c.restore()
        # Antennae are attached to the head, separately from the folding wings.
        start(c,d*4,-23,d*(4*sin(6*t+d)-3),d,1)
        def feeler(f):
            return 70*f+4*sin(f*6),-95*f+10*sin(8*f)
        ink(c,'ffedb9',*[feeler(i/48) for i in range(49)],w=1.85)
        for i in range(15):
            f=.16+i*.054
            u,v=feeler(f)
            ink(c,'ffeaba',(u,v),(u-9*sin(pi*f),v-5,u-8*sin(pi*f),v-13*sin(pi*f)),w=1.1,a=.92)
        glow(c,cream,*feeler(1),11)
        oval(c,'fff5e6',*feeler(1),2,3)
        c.restore()
    for i in range(10,-1,-1):
        oval(c,'ab5814',0,i*9-24,12-i*.7,12)
        oval(c,'ffd452',0,i*9-26,10-i*.7,9)
        oval(c,'fffce4',-2,i*9-28,6-i*.4,8)
    glow(c,'ffbb32',0,-3,52,.73)
    for d in (-1,1):
        oval(c,'8d4e25',d*9,-26,5,7)
        oval(c,'ffec9e',d*9-1,-29,2,2)
        for idx in range(10):
            ink(c,'fff1a5',(d*8,-18+idx*2),(d*(22-idx*.6),-19+idx*3),w=1.3)
    c.restore()
    r=Random(8)
    for i in range(115):
        u,v=r.uniform(128,806)+sin(i+t)*30,(r.uniform(0,600)-t*r.uniform(18,46))%600
        glow(c,'ffc364',u,v,r.uniform(3,14),.45+.44*sin(i+t*4))
    for i,u in enumerate((210,422,763)):
        phase=(t*.8+.33*i)%1
        v=(213,102,61)[i]
        oval(c,'d6ffff',u,v+(478-v)*min(1,(phase*1.72)**2),1.2,3.8,.75 if phase<.58 else 0)
        if phase>.58:
            age=phase-.58
            for j in (0,1):
                spread=max(.01,age-.065*j)
                oval(c,'caefde',u,478,152*spread,23*spread,.66*(1-age/.42),1.4-j*.5)
            for j in range(8):
                oval(c,'bcfbfa',u+sin(5*j)*age*92,478-(18+j*5)*sin(min(1,age*5)*pi),1.15,a=max(0,1-age*5))


def archipelago(c,t):
    setpiece(c,'206')
    glints(c,519,484,276,47,t)
    # A moving circular window into another sea.
    r=Random(117)
    x,y=592,232+68*(1-smooth(t/4.8))
    start(c,x,y,0,.71+.29*smooth(t/3))
    for i in range(96):
        u=i*tau/96+t*.086
        l=180+sin(i*4+t*2)*7+(20 if i%8==0 else 0)
        ink(c,'fdca70',(147*cos(u),147*sin(u)),(l*cos(u),l*sin(u)),w=2 if i%4==0 else .65)
    for i in range(3):
        radius=165+i*32
        oval(c,'dfbc6c',0,0,radius,a=.8-i*.16,w=.8)
        # A small moon on the inner dial and two enamel bearings.
        angle=t*(.58-i*.17)*(-1 if i==1 else 1)-1.66-i*1.9
        dx,dy=radius*cos(angle),radius*sin(angle)
        if i==0:
            oval(c,'8c3927',dx+4,dy+4,15)
            oval(c,'fdf0c8',dx,dy,14)
            oval(c,'ab3830',dx+5,dy-2,10.6)
        else:
            oval(c,'c5833e',dx,dy,7)
            oval(c,'fff5ac',dx-1,dy-1,4)
    for i in range(8):
        a=i*pi/4-t*.02
        start(c,207*cos(a),207*sin(a),degrees(a))
        ink(c,'ffde8a',(-14,0),(-3,-3),(0,-9),(3,-3),(12,0),(3,3),(0,9),(-3,3))
        c.restore()
    def edge(i):
        v=i*tau/220
        rr=r.uniform(141,147)
        return rr*cos(v),rr*sin(v)
    hole=s.Path().addPoly([edge(i) for i in range(220)],True)
    start(c,5,6)
    c.drawPath(hole,paint('150f24',.76))
    c.restore()
    c.drawPath(hole,paint('f7e4bf'))
    for i in range(87):
        a=i*tau/87
        ink(c,'fff0be',(139*cos(a),139*sin(a)),((145+4*cos(i))*cos(a+.013),(145+4*cos(i))*sin(a+.013)),w=.94)
    c.save()
    c.clipPath(s.Path().addCircle(0,0,138),doAntiAlias=True)
    c.drawPaint(paint(grad(0,-132,0,71,'9d1822','ef4e2b','fd9943','f6c656')))
    for i in range(1250):
        oval(c,'fff3b6',r.uniform(-140,140),r.uniform(-140,140),r.random()*3,.7,r.random()*.41)
    # A deckled sun and two sliding strips of marbled cloud paper.
    oval(c,'90231a',2,-22,66,a=.43)
    oval(c,'fff0ba',0,-26,65)
    for i in range(22):
        oval(c,'f29a4d',0,-87+i*5.6,18+42*sin(i*pi/22),.54,a=.24)
    for i in (-1,1):
        start(c,98*i+24*sin(.7*t+i),-65+23*i,0,i,1)
        ink(c,'97332c',(-59,2),(-17,-12),(-2,-10),(32,-19),(83,1),a=.46)
        ink(c,'ffe9a6',(-62,0),(-12,-16),(4,-14),(22,-25),(83,-4))
        ink(c,'fab355',(-62,0),(-12,-16),(4,-14),(83,-4))
        c.restore()
    for i in range(8):
        v=29+i*17
        h=lambda j: v+5*sin(j*.14+i+t)+r.random()*5
        ink(c,['355361','295569','477d83','142939'][i%4],*[(-170+j*4,h(j)) for j in range(91)],(190,175),(-170,175))
        glints(c,-41,v,102,14,t+i,45)
    u=-139+47*t
    for i in range(14):
        offset=(t*52+11*i)%148
        oval(c,cream,u-offset+11,45+offset*.2+5*sin(t*4+i),
             4+offset*.037,1.5,.87-offset/200)
    start(c,u,29+5*sin(t*2),-5+6*sin(t*2))
    ink(c,'262231',(-67,-6),(68,-6),(38,14),(-38,11))
    ink(c,'ffdf94',(-67,-6),(68,-6),w=3)
    ink(c,'5b3726',(-8,2),(-8,-104),w=3)
    for i,(dx,co) in enumerate([(-59,'eccb99'),(67,'fffbea')]):
        breath=4*sin(t*3.3+i)
        ink(c,co,(-7,-97),(dx*.67,-49+breath,dx,-18),(-7,-10))
        ink(c,'966c4f',(-7,-97),(.7*dx,-20+breath),(-7,-10),a=.25)
        ink(c,'fff9d8',(-7,-97),(.46*dx,-16),(.33*dx,-16),a=.82)
        ink(c,'ceb27f',(-7,-97),(dx*.67,-49+breath,dx,-18),w=1.3)
    for i in range(7):
        oval(c,'f8c770',-34+11*i,2,1.7)
    ink(c,'73382a',(-65,-6),(-8,-98),(66,-6),a=.86,w=.85)
    for side in (-1,1):
        for n in (0,1):
            f=.42+.36*n
            ink(c,'a76035',(-8,-98),(-7+side*47*f,-14),a=.48,w=.85)
    ink(c,'d12621',(-9,-104),(-28,-109,-41,-94,-54,-105+4*sin(6*t)),
        (-47,-89,-26,-100,-9,-92))
    c.restore()
    # Curl pale paper against the bow at its moving waterline.
    for n in range(2):
        start(c,u+39,37+6*sin(t*2)+6*n,0,1,.77)
        pts=[]
        for j in range(53):
            f=j/52
            pts.append((27-j*3,7*f-(1-f)*(3+9*sin(j*.4+4*t+n)**4)-3*cos(j*3)))
        ink(c,cream if n==0 else '8dc7bd',*pts,(-122,9),(-13,10),(24,2),a=.95)
        c.restore()
    c.restore()
    c.restore()
    # The flock takes flight from the paper flowers and leaves past the column.
    for i in range(6):
        u=(t+i*.26)/7.3
        if u<1:
            strength=smooth(u*6)*smooth((1-u)*6)
            gull(c,365+533*u,180-108*sin(u*pi)-i*8,4*t+i,(.46+.24*sin(i))*strength,cream)
    for i in range(16):
        u,v=355+(i*79+t*54)%740,(i*130+t*68)%645-70
        start(c,u,v,110*sin(i+t),.62+.3*sin(i))
        ink(c,'b82424',(0,0),(-31,-16,-19,-30,-12,-25),(7,-39,12,-18,0,0))
        ink(c,'f7714a',(0,0),(-7,-17,-20,-23,-20,-13))
        c.restore()


def crane(c,x,y,z,q,white='ffefda',black='25323e'):
    start(c,x,y,-5,z)
    for j in (0,1):
        if j:
            for d in (-1,1):
                ink(c,black,(-18,d*3),(-84,d*5),(-98,d*5+3),w=1.9)
            ink(c,white,(-41,7),(-1,-20,19,-3,35,-6),(58,-7,68,-15,82,-12),
                (83,-7),(40,0,20,1,14,5),(-7,15,-22,9,-41,7))
            oval(c,black,81,-10,8,5)
            oval(c,'b93527',81,-14,5,2.6)
            ink(c,'b18559',(86,-12),(116,-14),(86,-8))
            oval(c,cream,83,-11,1.1)
        # Flexible primaries follow the wrist. Keep a short visible surface
        # when the wing goes edge on instead of flipping a flat silhouette.
        v=sin(q+j*.52)
        w=sin(q+j*.52-.32)
        k=white if j else 'c2c1b8'
        joint=(10-11*cos(q+j*.52),-46*v-6)
        end=(joint[0]-18*cos(q-.32),joint[1]-43*w-2)
        for a in range(12):
            f=a/11
            ex=end[0]*(1-f)-42*f
            ey=end[1]*(1-f)-23*v*f
            u=ex-36*sin(f*2.9)-8
            h=ey-(.4+abs(v)*.6)*cos(f*1.48)*25*w
            top=black if a<6 else k
            ink(c,top,(-23,1),(joint[0]+5-a*4,joint[1],u-6,h),
                (u+5,h-6*v,u+21,h*.87,13-a*2,0))
            ink(c,'b09d88',(u+1,h),(joint[0]-a*3,joint[1],-11,0),a=.56,w=.8)
        ink(c,k,(11,0),(joint[0]+10,joint[1],end[0]+8,end[1]*.81),
            (joint[0]-12,joint[1],-49,-7-18*v,-41,1),(-14,7,11,0))
        ink(c,'b6a17e',(13,-2),(joint[0]+8,joint[1],end[0]+7,end[1]*.81),a=.48,w=.9)
    c.restore()


def veils(c,t):
    setpiece(c,'215')
    glints(c,87,269,535,113,t,160,'ffd1a3')
    glow(c,'ffc47f',155,78,91,.18)
    # Lanterns reflected in broken brush marks in the blue distance.
    for i in range(5):
        x=187+94*i+4*t
        y=244+14*sin(i*2)+1.8*sin(t*3+i)
        start(c,x,y,0,.84+.28*cos(i))
        glow(c,'ffb548',0,-6,26,.47)
        ink(c,'702d28',(-13,-3),(13,-3),(7,1),(-7,1))
        ink(c,'f7a159',(-7,-3),(0,-20,7,-3))
        oval(c,'fff6b2',0,-6,2.3,5)
        for j in range(9):
            oval(c,'ffbe75',4*sin(j*4+t*4),4+3*j,7-4*sin(j*3+t*4),1.05,.62-.054*j)
        c.restore()
    for i in range(3):
        u=(t-1.09*i)/6
        # Rise in front of the moon and then recede, keeping the gaze clear.
        crane(c,47+558*u,224-106*sin(u*2.32)+36*i,
              (.85-.2*i)*(1-.36*smooth((u-.62)/.38)),4.3*t+i)
    for j in range(3):
        def stream(i,v=0):
            a=i/100
            u=718-798*a
            y=426+76*a-68*sin(4*a-t*1.2)*a-112*sin(pi*a)
            flutter=sin(14*a-2*t+j*.73)
            spread=smooth(a*9)
            return (u,y+(17*j-12)*spread+flutter*(54*a+8)*smooth(a*6)+v*spread*(38+20*cos(12*a-2*t)))
        e=ink(c,['e1ecff','add9da','fff3db'][j],*[stream(i) for i in range(101)],
              *[stream(i,1) for i in reversed(range(101))],a=.17)
        c.drawPath(e,paint('fceee1',.7,1))
        for n in range(4):
            v=.29+n*.13
            ink(c,'fff4df',*[stream(i,v) for i in range(101)],w=2,a=.21)
        # Satin glints travel along the weft, clipped to the ribbon.
        c.save()
        c.clipPath(e,doAntiAlias=True)
        for i in range(3):
            u,v=stream(((18*t+35*i+j*4)%104))
            glow(c,'ffebc0',u,v,55,.3)
        c.restore()
        for line in (.08,.89,.94):
            ink(c,cream,*[stream(i,line) for i in range(101)],w=.7,a=.6)
        for i in range(2,96,3):
            oval(c,'ffefca',*stream(i,.18),1.6,a=.9)
        if j==0:
            for i in range(4,95,7):
                # Place the embroidery in cloth coordinates. Both edges of
                # each petal inherit the fabric's position and twist.
                for n in range(5):
                    a=tau*n/5
                    shape=[stream(i+(.66+.57*cos(v))*sin(a)+.19*sin(v)*cos(a),
                                  .54+(.115+.115*cos(v))*cos(a)-.042*sin(v)*sin(a))
                           for v in [m*tau/12 for m in range(13)]]
                    ink(c,'ffebc7',*shape,w=.84,a=.93)
                oval(c,'ffeac0',*stream(i,.54),1.6)
    for d in range(8):
        oval(c,cream,717+9*cos(tau*d/8),426+9*sin(tau*d/8),3.6)
    oval(c,'b68131',717,426,8)
    oval(c,'397179',717,426,6)
    oval(c,'96c6b4',716,424,3)
    oval(c,cream,714,423,1.5)
    for j in (-1,1):
        start(c,717+j*3,435,12*sin(t*2+j*.41)+j*9)
        h=25+6*j
        ink(c,'c99b55',(0,0),(0,h),w=1.4)
        for i in range(4):
            oval(c,'fff0cd',0,h*i/4,2)
        oval(c,'5ca7a5',0,h,3.6,6)
        oval(c,'ffeabc',-1,h-2,1.34)
        c.restore()
    # Warm glints on hanging pearls.
    for u,v in [(783,211),(858,267),(809,72)]:
        glow(c,'ffd98b',u,v,10,.35+.33*sin(3*t+v))
    for i in range(3):
        f=(.21*t+.32*i)%1
        oval(c,'e8dbb5',152,302,74*f,11*f,.58*(1-f),1.1)
    for i in range(46):
        a=sin(t*1.4+i*99)
        x=660-(i*77+108*t)%780
        y=(i*56+37*t+26*a)%560
        start(c,x,y,120*a,.57+.39*sin(i))
        ink(c,'f7ceaa',(0,0),(-14,-12,10,-17,0,0))
        c.restore()


def owl(c,t):
    setpiece(c,'216')
    r=Random(428)
    glints(c,261,478,305,44,t)
    for i in range(116):
        glow(c,cream,r.uniform(57,915)+23*sin(t+i),(r.uniform(0,670)-19*t)%650,r.uniform(2,6),.7)
    bow=smooth((t-1.6)/1.3)-smooth((t-3.6)/1.6)
    # The toes remain on the log. The motion comes from the hips and neck.
    start(c,607,313,0,.92)
    start(c,0,137,9)
    oval(c,'2c331c',0,0,124,11,.34)
    c.restore()
    for u in (-58,55):
        start(c,0,10 if u>0 else -4)
        ink(c,'b06123',(u+6,64),(u+17,113),w=20)
        ink(c,'ffce64',(u+3,62),(u+12,109),w=8)
        for i in range(3):
            px=u+i*15
            oval(c,'8d421c',px,113,11,18)
            oval(c,'ffbe5b',px-3,112,9,16)
            ink(c,'542f26',(px-5,119),(px+4,119,px+2,136),(px-4,130,px-5,119))
        c.restore()
    c.translate(-8*bow,3*bow+2*sin(2*t))
    oval(c,grad(-169,0,145,0,'ffe994','ffefd1','df9a4a','74402a'),0,-14,150,126)
    # Overlap scalloped coverts from belly to chin. Offset each row
    # relative to its neighbour so shafts disappear under the row above.
    for j in range(6):
        for i in range(-4,5):
            x=i*24+12*(j%2)
            y=78-20*j-.0026*x*x
            ink(c,'bc6534',(x-16,y-16),(x-12,y+15,x,y+22),(x+13,y+17,x+17,y-16),a=.68)
            ink(c,grad(x,y-11,x,y+20,'edac52','ffe6a0','fff8ce'),
                (x-16,y-16),(x-12,y+12,x,y+20),(x+13,y+14,x+17,y-16))
            ink(c,'bf6825',(x-7,y-2),(x,y+10),(x+7,y-2),(x,y+2),a=.62)
            ink(c,'fffbcd',(x,y+18),(x,y-7),w=1.2)
    for side in [-1,1]:
        # Counterbalance on the far side when the head tips left.
        spread=smooth((t-1.61)/1.36)-smooth((t-3.32)/1.61)
        start(c,side*98,-59,side*(-8-23*spread+4*sin(t*2)),side,1)
        for i in range(9,-1,-1):
            fan=i/9
            start(c,3,5,-(38+spread*(13+6*side))*fan+6+2.5*sin(4*t-.29*i))
            h=146-18*fan-43*fan**3
            vane=ink(c,grad(-13,0,17,h,'673324','993f18','e88126','ffd775'),
                     (0,0),(37,41,18,h-7,4,h+12),(-12,h+2,-22,58,0,0))
            c.drawPath(vane,paint('8c481c',.65,1.3))
            for j in range(2):
                v=h-20-22*j
                ink(c,'94381b',(-9,v),(4,v+15,17,v+3),w=6,a=.68)
                ink(c,cream,(-8,v+5),(4,v+19,15,v+8),w=2,a=.85)
            ink(c,'ffe691',(0,0),(0,h*.71,4,h+5),w=1.45,a=.76)
            c.restore()
        for j in (1,0):
            for i in range(5):
                start(c,0,0,6-10*i)
                h=45+27*j-3*i
                ink(c,grad(0,0,0,h,'844620','bc541a','f5ab40'),(-5,0),(-26,h-8,1,h+12),(17,h+7,12,h-18,6,0))
                ink(c,'fff3af',(-8,h-8),(-4,h+4,3,h+5),(9,h,10,h-8),w=2)
                c.restore()
        c.restore()
    start(c,-29-58*bow,-130+50*bow,7*sin(t*1.44)-19*bow)
    for side in [-1,1]:
        start(c,0,0,0,side,1)
        ink(c,grad(17,-137,65,48,'ffe386','dc791a','ac461f'),(-6,-60),
            (100,-87,161,-129,182,-177),(180,-60,116,-47,146,18),
            (110,84,40,96,-9,95))
        for i in range(35):
            ink(c,'fffac4',(8,-59+i*2),(158-i,-123+i*2,182-i*.75,-173+i*3),
                (157-i,-118+i*2,8,-57+i*2),a=.91)
        c.restore()
    oval(c,grad(-171,-60,178,95,'fff8cd','e3903b','a9551f'),0,-2,164,122)
    for i in range(156):
        a=i*tau/156
        u=158+r.random()*9
        ink(c,'ffe79c' if i%3 else 'f4b34c',
            (151*cos(a),111*sin(a)),(161*cos(a-.052),120*sin(a-.052),(u+5)*cos(a-.031),(u+4)*.74*sin(a-.031)),
            (159*cos(a),115*sin(a),148*cos(a+.027),109*sin(a+.027)),a=.8)
    for i in range(-3,4):
        x=23*i
        y=-100+abs(i)*2
        ink(c,'99441c',(x-10,y),(x+3,y+32-abs(i)*5),(x+9,y),(x,y+7),a=.65)
    for side in (-1,1):
        ink(c,'873514',(0,-23),(15*side,-86,91*side,-92,132*side,-54),
            (85*side,-64,51*side,-43,0,-23),a=.77)
    for d in [-1,1]:
        start(c,d*61,8,d*6,d,1)
        oval(c,grad(-42,-59,15,107,'fff4cb','ffdf95','fdf3d7'),0,0,77,85)
        for i in range(85):
            a=i*tau/85
            ink(c,'f4b760',(53*cos(a),58*sin(a)),(73*cos(a+.085),82*sin(a+.085)),w=1.6,a=.78)
        blink=1-.99*exp(-((t-3.13)/.081)**2)-.96*exp(-((t-5.53)/.086)**2)
        oval(c,'612516',-4,2,49)
        c.save()
        c.clipPath(s.Path().addOval(s.Rect.MakeXYWH(-51,2-blink*47,94,94*blink)),doAntiAlias=True)
        oval(c,grad(0,-41,0,38,'7d3512','eb7314','ffdf61'),-4,2,47)
        cx=-4-d*(10+3*bow)
        cy=8+4*cos(3*t)-8*bow
        for g in range(38):
            a=g*tau/38
            ink(c,'ffe27b',(cx+29*cos(a),cy+29*sin(a)),(-4+46*cos(a),2+46*sin(a)),w=1.15,a=.64)
        oval(c,grad(0,-29,0,28,'190f1a','32122b','5f2920'),cx,cy,30+2*bow)
        ink(c,'fff0af',(-34,20),(-14,52,19,42,31,21),w=3.4,a=.61)
        oval(c,'c1e6ff',cx-4*d,cy-13,21,9,.13)
        oval(c,'ffffff',cx-12*d,cy-12,9)
        oval(c,cream,cx+13*d,cy+12,4)
        c.restore()
        if blink<.997:
            oval(c,'dfa255',-4,2,48,a=1-blink)
            ink(c,'713817',(-49,2-26*blink),(-6,20-60*blink,41,2-26*blink),w=5,a=1-blink)
        c.restore()
    ink(c,'723222',(-16,19),(0,1,16,19),(12,53,-4,60),(-20,34,-16,19))
    ink(c,'ffc64a',(-16,19),(0,1,16,19),(-6,14,-4,60),(-20,34,-16,19))
    c.restore()
    c.restore()
    u=smooth((t-.57)/2)
    x,y=253+39*u+16*sin(3*t)*u,292-50*u+16*sin(4*t)*u
    glow(c,'ffb100',x,y,89,.64)
    glow(c,cream,x,y,44,.85)
    for d in (-1,1):
        start(c,x,y,-19,d*(.71+.29*sin(13*t)),1)
        ink(c,'fffcde',(0,0),(12,-35,37,-36,25,-9),(21,-2,15,0,10,0),(31,15,3,25,0,0))
        ink(c,'ffdd79',(0,0),(11,-21,26,-30,19,-11),(12,-1,7,0,7,0),(19,11,5,18,0,0))
        ink(c,'fffde8',(3,-3),(15,-7,21,-21),w=1.3)
        ink(c,'8b521d',(0,-6),(1,-15,8,-18),w=1)
        c.restore()
    oval(c,'bd6c14',x,y,2,7)


def draw(c,key,t):
    globals()[{'104':'headland','105':'moth','108':'aurora','112':'ferry','206':'archipelago',
               '212':'spring','215':'veils','216':'owl','217':'meadow'}[key]](c,t)


@lru_cache(8)
def landscape(key):
    """Paint the distant shore once at double resolution."""
    buf=s.Surface(1920,1080)
    c=buf.getCanvas()
    c.scale(2,2)
    r=Random(key)
    skies={
        108:['080d31','193075','4752a8','1aa6b9'],
        112:['2c4962','527889','c78b67','f8b761'],
        212:['cef0e8','fff3d7','fff7e2','c6e1d5'],
        217:['2453ad','3f7edd','68bbef','fedfac']}
    ridges={
        108:['234383','193263','171c49','080e29'],
        112:['587079','495e68','354558','243142'],
        212:['c2d4c6','98bbb0','779d92','486e66'],
        217:['8ebbc5','47779f','1d5c6b','136363']}
    c.drawPaint(paint(grad(0,0,0,397,*skies[key])))
    if key==217:
        for x,y,w in [(60,178,224),(262,232,79),(759,150,172),(568,225,77)]:
            for i in range(1600):
                a=r.uniform(-w,w)
                b=r.uniform(0,max(1,w*.6-.0026*a*a+cos(a*.05)*16))
                oval(c,'fff6e4' if b>40 or r.random()<.41 else 'cfdef3',x+a,y-b,r.uniform(1,13),r.uniform(1,8),r.uniform(.4,1))
    else:
        u,v,radius={108:(627,128,38),112:(702,216,76),212:(337,118,48)}[key]
        glow(c,cream,u,v,205,.34)
        oval(c,('f08155' if key==212 else cream),u,v,radius)
    if key==108:
        for i in range(500):
            oval(c,'b5fafa',r.random()*960,r.random()*342,r.random()*1.4,a=r.random())
    for j,k in enumerate(ridges[key]):
        peak=r.uniform(3,7)
        def hill(i):
            v=(44*sin(i*.024+peak)+22*sin(i*.011+5)+11*sin(i*.091+j))
            return 221+42*j+v*(1.1 if key==212 else .49)+r.uniform(-3,3)
        if key==212:
            for i in range(24):
                x=r.uniform(518-74*j,1073)
                y=hill(x)-r.uniform(31,126)
                a=r.uniform(52,117)
                for q in range(5):
                    w=a*(1+q*.06)
                    ink(c,grad(0,y,0,353,k,'f5ecd6'),(x-w,358),
                        (x-w*.34,y+125,x-w*.53,y-16,x+r.uniform(-11,11),y),
                        (x+.31*w,y,x+w*.2,273,x+w,369),a=.39)
                for q in range(106):
                    d=r.uniform(-.25,.32)
                    b=y+r.uniform(12,74)+d*d*302
                    ink(c,'3c6f6b',(x+d*w,b),(x+d*w-4,b+r.uniform(4,43)),w=r.uniform(.3,2.5),a=.14)
            if j<3:
                continue
        pts=[(i,hill(i)) for i in range(0,964,3)]
        ink(c,k,*pts,(963,409),(0,409))
        for x,y in pts:
            h=r.uniform(3,9)*(j+1)
            if key==108:
                ink(c,k,(x-h*.25,y+3),(x,y-2*h),(x+9,y+5))
            else:
                oval(c,k,x,y,r.uniform(2,10),r.uniform(4,h*1.1))
    if key==112:
        for i in range(123):
            x=r.random()*973
            a=r.uniform(12,80)
            ink(c,'263544',(x,381),(x-34,328-a,x,296-a),w=r.uniform(1,5))
            for j in [-1,1]:
                ink(c,'263544',(x-10,351-a*.6),(x+j*r.uniform(3,30),299-a),w=r.uniform(.5,2))
        for x in [89,152,699,766,796,833,864,893]:
            v=343-r.uniform(4,30)
            ink(c,'1e2935',(x-28,380),(x-28,v),(x,v-27),(x+26,v),(x+26,380))
            for j in [-1,1]:
                ink(c,'ffc664',(x+j*10,v+7),(x+j*10,v+18),w=6)
    if key!=217:
        c.drawRect(s.Rect.MakeXYWH(0,366,960,182),paint(grad(0,366,0,505,*{
            212:['ccdccc','f3e4c5'],112:['516878','273441','1f2535'],108:['262862','0d5876','161b51']}[key])))
        for i in range(2600):
            x,y=r.uniform(-30,971),r.uniform(368,544)
            oval(c,cream if i%3 else '215669',x,y,r.uniform(1,24),r.uniform(.4,1.2),r.uniform(.04,.19))
    return buf.makeImageSnapshot()


def show(c,key):
    c.drawImageRect(landscape(key),s.Rect.MakeWH(960,540),s.SamplingOptions(s.FilterMode.kLinear))


def bound(t):
    leap=sin(pi*max(0,min(1,(t-2.16)/1.68)))**2
    up=17*(1-cos(tau*t))*(1-leap)+87*leap
    return leap,up


def stag(c,t,leap):
    # Solve the height back from the surface during stance. The lifted
    # body otherwise carries the foot a few pixels off the water.
    _,up=bound(t)
    def leg(front,side):
        u=42*front+4*side
        phase=(t+.08*front+.033*side+.5)%1-.5
        swing=sin(tau*phase)
        folded=smooth((abs(phase)-.084)/.19)
        dx=-114/.88*phase*(1-folded)+(43*swing-26*front*cos(tau*phase))*folded
        dx+=leap*(front*48-dx*.83+side*12)
        y=(86.5+up/.88)*(1-folded)*(1-leap)+(66-8*front*swing)*(folded+leap*(1-folded))-leap*(22+side*8)
        knee=u+dx*.39+front*(5+10*folded)*(1-leap)
        joint_y=32-14*leap
        ankle=u+dx*.82-front*(2+9*folded)*(1-leap)
        px=u+dx
        tint='81cfdd' if side<0 else 'e9fff9'
        ink(c,tint,(u-15,-5),(u-18,11,knee-5,joint_y-2),(knee-4,joint_y+2),
            (ankle-3,y-12),(px-3,y-3),(px+3,y-3),(ankle+3,y-14),
            (knee+5,joint_y),(u+15,11,u+14,-5))
        ink(c,'bfe3e8' if side>0 else '649ab9',(px-4,y-6),(px+3,y-6),
            (px+9,y+1),(px-4,y+1))
    for h in (-1,1):
        leg(h,-1)
    ink(c,grad(0,-33,0,22,'feffff','f8fff4','c4f7f3'),(-64,1),
        (-67,-44,-5,-7,34,-29),(60,-51,54,-76,77,-90),
        (85,-100,99,-88,107,-87),(111,-83,126,-81,123,-75),
        (115,-68,99,-68,90,-69),(73,-49,81,14,50,17),
        (18,25,1,5,-36,13),(-52,27,-65,14,-64,1))
    start(c,-54,-16,-13*sin(tau*t-.45)+16*leap)
    ink(c,'effffd',(1,-1),(-18,5,-26,-9,-30,-22),(-14,-13,-7,-17,1,-1))
    ink(c,'66c1c6',(0,0),(-21,-3,-28,-19),(-16,-7,1,-4,0,0))
    c.restore()
    # Soft shoulder and chest planes, with tufts along the brisket.
    for i in range(6):
        p=68-2*i
        q=-38+8*i
        ink(c,'ceffef',(p-9,q-3),(p+9,q-8,p+6,q+8),(p+1,q+4,p-12,q+6))
    ink(c,'9cd7e1',(-46,6),(-15,-1,2,17,27,17),(-4,15,-14,2,-46,6))
    ink(c,'fcfff6',(80,-88),(78,-108,88,-115),(91,-91,80,-88))
    ink(c,'bbebeb',(39,-18),(67,-34,66,-70,82,-75),(68,-56,66,-29,39,-18))
    for i in range(14):
        oval(c,'a0dfe1',-49+5*i,-9-2*cos(i*.86)+3*(i%2),1.6,.96,.84)
    for h in (-1,1):
        leg(h,1)
    oval(c,'123959',96,-82,3.7,2.85)
    oval(c,'ffffff',97,-83,1)
    oval(c,'517586',122,-78,3,2.6)
    ink(c,cream,(86,-86),(55,-84,47,-106),(71,-106,86,-86))
    ink(c,'64babc',(78,-91),(58,-92,54,-102),(73,-101,78,-91))
    for j in (0,1):
        start(c,82-j*10,-83,24*j+3*sin(t*tau))
        ink(c,cream,(0,0),(-27,-48,-78,-14,-95,-84),w=4)
        for i,(p,q) in enumerate([(-12,-15),(-33,-25),(-57,-34),(-77,-49)]):
            ink(c,cream,(p,q),(p-16,q-14,p+2,q-38),w=2.6)
            glow(c,'fffcbe',p+2,q-38,6+2*cos(i+t*4),.89)
        c.restore()


def aurora(c,t):
    show(c,108)
    for i in range(361):
        x=i*2.7
        y=122+59*sin(x*.008+1.2*t)+23*sin(x*.015-t)
        h=211+28*cos(i*.13+t)
        a=.34+.16*sin(i*.14+t*2)+.1*sin(i*1.77)
        ink(c,grad(x,y,x,y-h,'71ffe6','0aa8bc','1c2479'),(x,y),(x+44,y-h),w=3.4,a=a)
        glow(c,'31ffe2',x,y,27,.073)
    glints(c,200,379,640,100,t,202,'84fff3')
    for side in (-1,1):
        start(c,480+480*side,0,0,-side,1)
        ink(c,'090d24',(-20,0),(63,0),(175,288,30,301,125,440),(0,540),(-25,540))
        for j in range(6):
            ink(c,'090d24',(62,227-j*29),(153,76,182+j*46,99,286+j*26,-32),w=23-2*j)
            for i in range(10):
                x=67*j+16*i
                v=111+sin(i+j)*51
                ink(c,'0c1435',(x,-14),(x-5,55,x+7*sin(t+i),v),w=1.6)
                for g in range(6):
                    oval(c,'10204d',x+(g%2-.5)*7,13+g*(v-29)/6,5,11)
        for j in range(21):
            x=j*12
            y=472+32*sin(j)+.18*x
            k=['9e5bea','217dd2','238daf'][j%3]
            glow(c,k,x,y,32,.45)
            ink(c,'193960',(x,y),(x+5,y+16,x-5,y+56),w=5)
            ink(c,'5de8f5',(x,y),(x+2,y+7,x+1,y+20),w=2,a=.66)
            start(c,x,y,14*sin(j*4),.8+.25*cos(j))
            oval(c,'92edee',0,0,15,5)
            ink(c,grad(0,-14,0,4,k,'6452ab'),(-16,1),(-12,-18,8,-19,16,1),(4,4,-12,3,-16,1))
            for m in range(3):
                oval(c,'c2fbff',6*m-6,-4-5*sin(m*2),1.8,1.3,.86)
            c.restore()
        c.restore()
    x=134+114*t
    leap,up=bound(t)
    y=344-up
    # Light shed from the running antlers retains the height it had at release.
    for j in range(3):
        for i in range(40):
            age=i*.018
            u=t-age
            p=x-114*age-12*j
            v=344-bound(u)[1]-121-14*j+age*(12*sin(6*u+j)+49)
            oval(c,'a5ffe7',p,v,(1-age)*1.85,a=(.6+leap*.27)*(1-age/.72))
    glints(c,x-93,431,137,28,t,67)
    # Project the same animated animal below the line of contact.
    c.save()
    strips=s.Path()
    for i in range(18):
        h=422+i*5+sin(4*t+i*.71)*2
        strips.addRect(s.Rect.MakeXYWH(x-176,h,353,2.2+.7*sin(i*3+t)))
    c.clipPath(strips,doAntiAlias=True)
    c.saveLayer(None,paint('ffffff',.38))
    start(c,x+3*sin(4*t),421+(421-y)*.52,0,.88,-.46)
    stag(c,t,leap)
    c.restore()
    c.restore()
    c.restore()
    glow(c,'97ffff',x,y,183,.49)
    start(c,x,y,0,.88)
    stag(c,t,leap)
    c.restore()
    r=Random(548)
    for i in range(73):
        u=53+(r.uniform(0,881)+43*t)%881
        glow(c,'90fffb',u,260+r.uniform(0,260)+11*sin(t+i),6+sin(i+t)*4,.68)
    for beat in (0,1,2,4,5,6):
        for front in (-1,1):
            for side in (-1,1):
                plant=beat-.08*front-.033*side
                dt=t-plant+.084
                if not 0<dt<.62:
                    continue
                px=134+114*plant+.88*(42*front+4*side)
                oval(c,'b1faed',px,421,dt*106,dt*19,.65-dt,1.5)
                for i in range(16):
                    f=dt/(.26+.25*(i%9)/8)
                    if f<1:
                        u=px+sin(i*4)*dt*116
                        v=420-(25+97*(i%7)/7)*f*(1-f)
                        oval(c,'bbffff',u,v,1.9*(1-f),2.1,1-f)


def ferry(c,t):
    show(c,112)
    r=Random(123)
    for i in range(154):
        x,y=(r.random()*1040-t*62)%1030,(r.random()*595+t*151)%602
        ink(c,'e1f1df',(x,y),(x-5,y+12),w=.8,a=.27)
    x=314+55*t
    bob=3*sin(t*3)
    roll=1.6*sin(t*2.24)
    swing=14*sin(t*2.24-.5)
    # Below the lamp, ripples stretch its warm reflection vertically.
    lamp=x+120-63*sin((swing+roll)*pi/180)
    start(c,lamp,491,0,.56,1.6)
    glow(c,'f39025',0,0,59,.28)
    c.restore()
    for n in range(27):
        oval(c,'ffbe60',lamp+sin(t*2+n*.75)*14,446+3.73*n,
             9+12*cos(t*4+n)**2,1.7,.68-.014*n)
    glints(c,lamp-59,447,135,88,t,92,'fec184')
    oval(c,'14232b',x,445,191,10,.69)
    glints(c,684,375,97,47,t,42)
    for n in range(53):
        k=(n*.618+t*1.9)%1
        u=9+941*((n*.347)%1)
        v=376+(n*37)%163
        oval(c,'c4dedc',u,v,14*k,3.5*k,a=.53*(1-k),w=1.05)
        if k<.41:
            oval(c,'bce0dc',u,v-6*sin(k*7.65),1,2,.6-k)
    start(c,x,428+bob,roll)
    for i in range(2):
        start(c,-140+i*117,-87-i*32,4*sin(t*2+i),.92+i*.09)
        base='a52f20' if i else '2c5853'
        ink(c,grad(-15,2,55,0,base,'281e24'),(-88,59),(-63,-107,-50,-155,0,-149),
            (57,-144,42,-83,50,-32),(60,4,104,28,84,81))
        for j in range(7):
            for b in range(8):
                u=-71+j*15+b*2
                v=40-b*13
                ink(c,'f6bc71',(u,v),(u+5,v-6),(u+11,v),w=1.5,a=.66)
                oval(c,'f4cf8a',u+6,v,1.2)
        oval(c,grad(-26,-113,35,-89,'78321d','ef9050','f6c47a'),12,-95,37,43)
        ink(c,'e99150',(40,-111),(60,-88),(40,-84))
        ink(c,'532c23',(17,-110),(32,-116,41,-110),w=3.2)
        blink=max(0,1-abs(t-(1.87+1.9*i))*8)
        oval(c,'261d22',33,-102,3,5-4.6*blink)
        oval(c,cream,34,-104,1.05,a=1-blink)
        ink(c,'632927',(32,-75),(40,-73,44,-77),w=1.5)
        oval(c,'bb472d',25,-82,11,7,.6)
        ink(c,'281e24',(-44,-91),(-36,-158,41,-155,48,-119),(5,-127,8,-97,-26,-65))
        if not i:
            ink(c,'e4c6a2',(-7,-78),(29,-66,48,-87),(49,-41,13,-24),(-8,-53,-7,-78))
            for b in range(11):
                ink(c,'875a42',(1+b*4,-64),(6+b*3,-51,13+b*2,-37),w=1.12,a=.65)
        if i:
            ink(c,'f09c3e',(-31,-64),(-4,-34,21,-49,44,-67),w=2)
            for j in range(8):
                u=-26+9*j
                v=-49-.011*(u-3)**2
                oval(c,'ffe691',u,v,2.75)
                oval(c,'884026',u,v+2,1.1)
            # Brass earring lags a nod, with a garnet at its low point.
            start(c,-17,-87,8*sin(t*2.5-.45))
            oval(c,'ffc25a',0,8,6,10,w=2)
            oval(c,'f58a32',0,21,4,6)
            oval(c,'ffe99d',-1,19,1.7)
            c.restore()
        ink(c,'ffc66b',(-35,-24),(-6,5,46,25),w=3)
        for row in range(4):
            ink(c,'ffdb89',(-57+row*2,-63),(-54,-164+row*2,4,-174,39,-124-row*2),w=1.43,a=.65)
        for j in range(9):
            oval(c,'ffba47',-54-j*.7,-79+7*j,1.7)
        c.restore()
    # Amber cabin lantern swings from the high prow.
    ink(c,'1d1c20',(-283,-73),(-156,-25,154,-31,281,-96),
        (247,-2,193,16,153,18),(-144,21),(-252,8,-283,-73))
    for i in range(6):
        ink(c,'c98048',(-269+i*7,-55+i*10),(-71,4+i*4,146,-32+i*8,264-5*i,-72+i*10),a=.8,w=1.6)
    # Copper rail, carved rosettes and clench nails rise with the sheer.
    ink(c,'f5b559',(-278,-68),(-156,-21,154,-27,275,-90),w=2.35)
    for i in range(-9,10):
        u=i*24
        v=-21-.041*u-.00054*u*u
        oval(c,'dfa05d',u,v,2)
        if abs(i)>4:
            for j in range(6):
                a=j*pi/3
                oval(c,'e6aa5c',u+6*cos(a),v+4*sin(a),2,1.2,.85)
    # Lift through the recovery stroke and dip into the power stroke.
    beat=2.76*t
    hand=34*sin(beat)
    pivot=-59+25*cos(beat)
    for d in (-1,1):
        u,v=52+21*d*sin(hand*pi/180),pivot-21*d*cos(hand*pi/180)
        ink(c,'732c28',(-54,-140),(-46,-48,u,v),w=28)
        ink(c,'b74025',(-51,-140),(-39,-59,u,v),w=21)
        oval(c,'d9955a',u,v,14,12)
    c.save()
    shore=37-bob
    slope=-roll*pi/180
    c.clipPath(path((-260,-240),(200,-240),(200,shore+200*slope),(-260,shore-260*slope)))
    start(c,52,pivot,hand)
    ink(c,'664435',(0,-61),(0,79),w=10)
    oval(c,grad(-15,0,17,0,'a35e33','daad6f','6d321c'),0,76,16,41)
    for i in range(4):
        ink(c,'7a472a',(-9+i*5,55),(-6+i*5,78,-8+i*5,103),w=1.2)
    for v in (-21,21):
        for i in range(-1,2):
            ink(c,'ffa564',(-8,v+i*6),(2,v+i*6-3,9,v+i*6),w=5)
    c.restore()
    c.restore()
    # Intersect the shaft with the surface in the boat's coordinate system.
    a=hand*pi/180
    length=(shore+52*slope-pivot)/(cos(a)+slope*sin(a))
    px=52-length*sin(a)
    py=shore+px*slope
    water=smooth((117-length)/17)
    oval(c,'394956',px,py+4,28,5,.73*water)
    for i in range(5):
        offset=(t*52+i*8)%40
        oval(c,'ffd087',px-offset,py+offset*.32,12+offset,1.35,water*(1-offset/40))
    for i in range(11):
        f=(beat/tau-.095-.007*i)%1
        if f<.14:
            oval(c,'f4dab1',7-100*f-i*2.1,37-(11+i*2)*sin(pi*f/.14),1.45,2,.92-4*f)
    ink(c,'351d1b',(167,-57),(167,-171),(118,-171),w=7)
    start(c,120,-170,swing)
    ink(c,'392327',(0,0),(0,33),w=3)
    glow(c,'ff851c',0,62,136,.71+.075*sin(9*t))
    for j in range(4):
        oval(c,'d98735',0,3+j*5,2.7,4,w=1.45)
    ink(c,'4f2217',(-37,40),(0,15),(37,40),(24,96),(-24,96))
    ink(c,'ffd866',(-28,42),(28,42),(19,89),(-19,89))
    glow(c,'ffffca',0,67,34+4*sin(t*9))
    ink(c,'e68624',(-6,78),(-18,69,4,55,-2,45),(9,56,12,73,-6,78))
    oval(c,'fffdd0',0,71,4,9+3*sin(t*9))
    for i in (-1,1):
        ink(c,'9d4022',(-26*i,41),(18*i,90),w=2)
    c.restore()
    c.restore()
    for i in range(75):
        x=r.choice((0,802))+r.uniform(-28,192)
        k=r.choice(['161e25','162d32','172332'])
        ink(c,k,(x,554),(x-8,468,x+sin(t+i)*12,r.uniform(385,523)),w=r.uniform(2,6))


def spring(c,t):
    show(c,212)
    r=Random(762)
    glints(c,68,384,802,148,t,182,'fffef4')
    for i in range(5):
        crane(c,-223+144*t+58*i,156-41*sin(i*.65+t*.63),.34+.09*cos(i),5.8*t-i*.83,
              'fffbec','373f40')
    for i in range(3):
        x,y=667-i*77,277-i*38
        ink(c,grad(0,y+34,0,366,'68948a','426d62'),(x-104,365),(x-32,y+58),(x+31,y+56),(x+76,365))
        ink(c,'735a44',(x-28,y+66),(x-28,y),(x+28,y),(x+28,y+66),a=.78)
        for n in range(25):
            dx=r.uniform(-48,49)
            oval(c,r.choice(['558878','436d61','629386']),x+dx,min(344,y+71+abs(dx)*.52),10,r.uniform(9,22))
        for j in range(6):
            ink(c,'ffe4b1',(x-23+j*9,y+5),(x-23+j*9,y+37),a=.7,w=6)
        ink(c,'405755',(x-54,y-14),(x-32,y-7,x,y-35),(x+32,y-7,x+54,y-14),
            (x+42,y+14,x-42,y+14,x-54,y-14))
        ink(c,'405755',(x,y-25),(x,y-51),w=2.4)
        for n in range(-8,9):
            ink(c,'e9c494',(x+n*3.15,y-22+abs(n)*2),
                (x+n*4,y-10,x+n*5,y-1),w=.78,a=.73)
        ink(c,'815439',(x-38,y+41),(x+38,y+41),w=3)
        for n in range(-4,5):
            ink(c,'6e4434',(x+9*n,y+39),(x+9*n,y+51),w=1.3)
        ink(c,'5a4539',(x-41,y+53),(x+41,y+53),w=2)
        oval(c,'c99941',x,y-51,3.4)
        for d in (-1,1):
            ink(c,'694527',(x+d*39,y-2),(x+d*39,y+13),w=.9)
            oval(c,'cd5639',x+d*39,y+15,4.5,6.7)
            oval(c,'ffce88',x+d*39,y+14,1.9,5.1)
            ink(c,'c45430',(x+d*39,y+20),(x+d*39+3*sin(t*3+i),y+26),w=1)
    # Fine pine silhouettes break the hard lower edge of the island.
    for j in range(21):
        u=386+j*19
        h=12+33*sin(j*2.1)**2
        ink(c,'3d5952',(u,366),(u+1,366-h*.8,u-3,365-h),w=2)
        for i in range(6):
            v=363-h+i*h/7
            w=5+2*i
            ink(c,'335a54' if j%2 else '497265',(u-w-3,v+4),(u-3,v-5,u+w,v+3),(u+3,v+6),a=.89)
        for i in range(6):
            oval(c,'366c67',u+3*sin(i*2+t*3),369+i*5,9+i,1.8,.27-i*.037)
    x=166+91*t
    for j in range(32):
        u=x+13+sin(j*4+t*2)*16
        v=450+2.86*j
        a=.27-.006*j
        ink(c,'b3542a',(u-63+j*.86,v),(u+68-j*1.32,v),w=2.4,a=a)
        ink(c,'ac4424',(u-32+j*.45,v+1),(u+j*.38,v+1),w=1.7,a=a)
    start(c,x,442+2*sin(4*t),1.5*sin(t*2))
    for j in range(24):
        u=r.uniform(-95,108)
        ink(c,'506752',(u,8+j*2.4),(u+sin(t*j)*32,8+j*2.4),w=r.random()*3,a=.31)
    ink(c,'493328',(-162,-21),(13,2,159,-33),(129,0,104,4),(-133,8))
    ink(c,'b58354',(-139,-11),(13,6,141,-21),w=3)
    ink(c,'442d22',(25,0),(28,-186),w=3)
    # Brush-dry wake; longer fibres remain behind as the hull moves on.
    for i in range(31):
        f=(t*.78+.618*i)%1
        u=-119-f*102
        v=7+f*15+4*sin(i*3)
        ink(c,'fff6ca',(u,v),(u+26+10*f,v+1),w=1.7,a=.94*(1-f))
    ink(c,'6c4034',(57,-17),(62,-37,71,-41,99,-37),(108,-35,114,-24,115,-17))
    for j in range(8):
        u=58+5*j
        ink(c,'d9aa63',(u,-15),(u+7,-42,u+17,-34),w=2)
    ink(c,'b5422b',(114,-22),(130,-24),(129,-10),(115,-8))
    oval(c,'fff2b1',122,-16,4,6)
    for d in (-1,1):
        length=59 if d==1 else 99
        start(c,26,-20,0,d,.78 if d==1 else 1)
        def batten(i):
            u=length*(.7+.3*sin(2+i*.51+t)*.27)+23*sin(i*.32)
            v=-153+i*17
            return (0,v),(u*.58,v+3+3*sin(t*2-.4*i)),(u,v+13)
        for i in range(8):
            # Adjacent cloth panels share a curved spar.
            a,b,g=batten(i)
            p,q,h=batten(i+1)
            ink(c,grad(0,a[1],0,p[1]+7,'923822','d97646','ae3b24') if d==-1 else 'dd7950',
                a,(*b,*g),h,(*q,*p),a=.97)
            ink(c,'74321f',a,(*b,*g),w=1.8)
            ink(c,'773925',g,h,w=1.6)
            for l in range(4):
                f=l*3.5+2
                ink(c,'ffdfaf',(2,a[1]+f),(b[0],b[1]+f,g[0],g[1]+f),w=.65,a=.53)
        ink(c,'71351d',p,(*q,*h),w=2)
        c.restore()
    for d in (-1,1):
        ink(c,'73543c',(28,-172),(d*126,-11),a=.95,w=1.32)
        for i in range(6):
            oval(c,'f0c684',d*(9+13*i),-2,2.4,1.8)
    ink(c,'a1442f',(27,-185),(-7,-181,-50,-198+14*sin(t*4),-77,-184),
        (-41,-190+14*sin(t*4),-5,-171,27,-173))
    ink(c,'285455',(-114,-14),(-112,-79,-92,-85,-87,-17))
    oval(c,'d2956c',-98,-64,8,9)
    ink(c,'713c20',(-126,-64),(-101,-82),(-73,-68))
    swing=sin(t*3)
    p=-184+28*swing
    ink(c,'543124',(-81,-67),(p,30+9*cos(t*3)),w=3)
    for f in (.14,.32):
        u=-81+(p+81)*f
        v=-67+f*(97+9*cos(t*3))
        ink(c,'397363',(-101,-49),(-99,-34,u,v),w=6.8)
        oval(c,'dea576',u,v,3.3)
    for n in range(3):
        f=(t*.78+.31*n)%1
        oval(c,'647f71',p-13*f,31+9*cos(t*3)+f*11,44*f,6*f,a=.85*(1-f),w=1.26)
    c.restore()
    for i in range(11):
        x=23+i*19
        y=43+71*sin(i*.74)
        ink(c,'3b4137',(-6,151),(59,130,x,y),(x+93,y-47),w=8-i*.63)
        for j in range(12):
            u=x+12*j+r.uniform(-12,12)
            v=y-4*j+r.uniform(-19,19)
            for h in range(5):
                oval(c,r.choice(['df8660','efb99a','cd623c','ffdbb4']),u+5*sin(h*1.26),v+5*cos(h*1.26),r.uniform(2,5))
            oval(c,'84362b',u,v,1.8)
    for i in range(35):
        phase=(t+i*.42)%6
        u=i*37%276+phase*98+18*sin(t*2+i)
        v=27+phase*93+34*sin(i*9+phase)
        start(c,u,v,141*sin(t*2+i))
        oval(c,'d35a3b',0,0,6,2,.72)
        c.restore()


@lru_cache(2)
def slope(fore):
    surf=s.Surface(1920,1080)
    c=surf.getCanvas()
    c.scale(2,2)
    r=Random(448+fore)
    for i in range(2156):
        x=r.uniform(-26,996)
        y=400+54*cos(x*.004)+(120 if fore else 0)+r.uniform(-8,210)
        k=r.choice(['386f35','6b9a2c','376f52','317452','92b32e','efde62'])
        if fore and not i%3:
            k='13574a'
        w=r.uniform(5,19)
        ink(c,k,(x-6,y+28),(x-w*2,y+1,x+w,y-w),(x+16,y+18,x-6,y+28))
        ink(c,cream,(x-5,y+25),(x+w*.9,y-w*.8),w=.9,a=.48)
        if i%6==0:
            k=r.choice(['fff4c7','fec954','fffdeb','9f8ad3','ed7c45'])
            size=r.uniform(5,10)*(1.65 if fore else 1)
            for j in range(7):
                a=j*tau/7
                oval(c,k,x+size*cos(a),y+size*sin(a),size*.7,size*.88)
            oval(c,'f4a928',x,y,size*.63)
    return surf.makeImageSnapshot()


def meadow(c,t):
    show(c,217)
    dest=s.Rect.MakeWH(960,540)
    c.drawImageRect(slope(0),dest,s.SamplingOptions(s.FilterMode.kLinear))
    r=Random(55)
    ink(c,'674438',(842,-31),(904,197,816,340,766,431),(992,404),(935,96,994,-42))
    for i in range(154):
        x=r.uniform(833,957)
        ink(c,'e9b043' if i%3 else '332b2b',(x,0),(x+13,164,x-43,357),w=r.uniform(1,8),a=.26)
    for i in range(289):
        u=r.uniform(468,1019)
        v=r.uniform(-92,67)+.00097*(u-585)**2
        start(c,u,v,r.uniform(0,360)+6*sin(t*2+i))
        ink(c,r.choice(['baec4e','58a330','235330','386f42','193b33','a2c84c']),(0,0),
            (-3,-36,23,-43),(30,-12,0,0))
        ink(c,'ccec70',(0,0),(10,-4,20,-38),w=1.7,a=.58)
        c.restore()
    # Daisies lean progressively as a breeze runs down the hillside.
    for j in range(129):
        px=772+r.uniform(0,214)
        py=419+23*sin(j*53)
        k=r.choice(['235832','44732b','609b35','90b83c','49882b'])
        ink(c,k,(px-11,py+16),(px-13,py-29,px+8,py-r.uniform(30,86)),(px+14,py-3,px-11,py+16))
    for n in range(28):
        px=20+37*n+9*sin(n*4)
        py=427+54*cos(px*.004)+9*cos(n*39)
        tip=px+15*sin(t*2+px*.009)
        h=50+32*sin(n*7.6)+9*cos(n*4.22)
        ink(c,'82ab29',(px,py),(px,py-h*.5,tip,py-h),w=3)
        for m in range(7):
            a=tau*m/7+.27*sin(n+t*2)
            oval(c,'fffce6' if n%4 else 'c995dd',tip+9*cos(a),py-h+7*sin(a),5.7,5)
        oval(c,'f3a71e',tip,py-h,6,5)
        oval(c,'ffdd84',tip-1,py-h-1,3.7,2.7)
    oval(c,'244d39',595,427,148,19,.34)
    # A paw follows the butterfly, then settles back into the daisies.
    reach=smooth((t-1.85)/1.1)-smooth((t-3.22)/.74)
    # Paw coordinates also set the insect's landing point.
    # Slide the shoulder forward without bringing the paw across the eye.
    arm=(-15+55*reach)*pi/180
    shoulder=-63-37*reach
    toe_x=589+.91*(shoulder-116*cos(arm))
    toe_y=333+.91*(-7-116*sin(arm))
    rest=smooth((t-2.39)/.53)-smooth((t-3.18)/.36)
    x0=319+60*reach-59*cos(t*1.3)
    y0=128+54*reach+27*sin(t*2.6)
    x=x0+(toe_x-7-x0)*rest
    y=y0+(toe_y-29-y0)*rest-32*exp(-((t-3.55)/.23)**2)
    start(c,589,333,0,.91)
    milk='fff9dd'
    # Paint bands on the centreline. The tip reverses after the base.
    def tail(a):
        v=a*a
        return (57+154*sin(a*1.52)+v*(32*sin(t*2.6-1.6*a)-12),
                76+55*sin(a*pi)-v*(186+14*cos(t*2.6-1.3*a)))
    for k,w in [('c57a38',31),(milk,28)]:
        ink(c,k,*[tail(i/48) for i in range(49)],w=w)
    for i in range(5):
        f=.38+.13*i
        ink(c,'ed9d3c',tail(f),tail(f+.036),w=28)
        ink(c,'b96026',tail(f+.01),tail(f+.015),w=27,a=.52)
    oval(c,'c9772d',6,24,94,100)
    oval(c,'efa33b',3,24,94,100)
    for i in range(3):
        ink(c,'ae5724',(96-3*i,17+19*i),(70,21+18*i,58,14+17*i),(76,36+16*i,96-3*i,17+19*i))
    oval(c,'f9dfae',-14,29,79,99)
    oval(c,milk,-21,26,76,91)
    oval(c,'ecc186',-24,-5,76,43,.45)
    # A planted foreleg gives weight to the lifted one.
    ink(c,'edc88d',(-2,25),(10,52,7,94),w=35)
    ink(c,milk,(-5,25),(4,51,4,95),w=33)
    for side in [-1,1]:
        oval(c,milk,side*59,91,52,26)
        for k in range(2):
            ink(c,'ceb78f',(side*59+k*11,116),(side*59+2+k*11,105),w=1.65)
    ink(c,'e44829',(-59,-23),(-6,13,43,-25),w=14)
    start(c,-15,-6,10*sin(4*t)+14*reach)
    oval(c,'a65822',0,11,14)
    oval(c,'ffbc39',-1,10,12)
    ink(c,'a15729',(-12,12),(0,10,12,12),w=2)
    oval(c,'884526',0,12,3.2)
    oval(c,cream,-4,5,4,2.4)
    c.restore()
    tilt=9-20*reach+1.8*sin(4*t)
    start(c,-31,-83,tilt)
    for d in [-1,1]:
        start(c,d*57,-42,d*13*exp(-((t-3.39-.065*d)/.09)**2),d,1)
        ink(c,milk,(-26,-8),(40,-70),(27,29))
        ink(c,'f29885',(-5,-4),(31,-50),(19,20))
        for j in range(4):
            ink(c,cream,(4+j*4,-3),(15+j*4,-23+j*4),w=2)
        c.restore()
    oval(c,'ecbc77',0,2,97,80)
    oval(c,milk,0,0,96,79)
    ink(c,'e89530',(-94,-12),(-91,-75,-15,-91,36,-70),(-12,-49,-6,-9,-94,-12))
    for i in range(3):
        ink(c,'98491e',(-39+i*22,-69),(-54+i*20,-47),w=6)
    for d in [-1,1]:
        blink=1-.96*exp(-((t-1.24)/.088)**2)-.94*exp(-((t-3.53)/.085)**2)
        start(c,-18+d*38,-13,0,1,blink)
        oval(c,'20463e',0,0,18)
        oval(c,'7ba55b',0,2,16)
        # Rotate the line of sight back into head space before offsetting both pupils.
        theta=tilt*pi/180
        dx,dy=x-561,y-257
        a=atan2(dy,dx)-theta
        offset=6.7*cos(a)
        height=6*sin(a)
        oval(c,'152b34',offset,height,10.5,12)
        oval(c,'ffffff',offset-4,height-5,4.8)
        oval(c,'ffebad',offset+4,height+4,2)
        c.restore()
        oval(c,'f18977',d*54,9,12,6,.6)
        for i in range(3):
            ink(c,'775842',(d*55,11+i*6),(d*123,12+i*14),w=1.7)
        ink(c,'643e32',(-21,19),(-24+7*d,33,-21+d*16,22),w=2.6)
    ink(c,'a15248',(-34,9),(-9,9),(-21,22))
    c.restore()
    start(c,shoulder,-7,degrees(arm))
    ink(c,'f8d799',(0,0),(-49,35,-100,9),w=42)
    ink(c,milk,(0,0),(-49,31,-100,4),w=40)
    oval(c,milk,-105,1,30,26)
    for i in range(3):
        cx=-121+5*abs(1-i)
        oval(c,'ffe3b2',cx,14*i-14,14,10)
        oval(c,milk,cx+1,14*i-15,13,9)
        oval(c,'f3ab86',cx,14*i-15,6,4.8)
    oval(c,'f3b189',-94,0,11,13)
    c.restore()
    c.restore()
    flap=(1-rest)*(.65+.34*sin(t*12))+rest*(.29+.12*sin(5*t))
    for d in (-1,1):
        start(c,x,y,(1-rest)*20*sin(4*t),d*flap,.87)
        ink(c,'fff9a8',(0,0),(68,-122,98,-12,30,-4),(89,32,11,58,0,0))
        ink(c,'fa9e22',(0,0),(54,-91,77,-18,27,-10),(52,24,21,29,0,0))
        for i in range(4):
            oval(c,'ce4228',20+i*9,-22-i*4,3)
            ink(c,'ffda75',(1,0),(29+9*i,-36+i*6),w=1)
        ink(c,'753425',(0,13),(0,-32,21,-38),w=1.4)
        c.restore()
    oval(c,'9c5220',x,y,3.6,14)
    oval(c,'542e20',x,y-12,4.3)
    for i in (-1,1):
        ink(c,'783619',(x,y+6),(x+i*6,y+11,x+i*5,y+15),w=1.35)
    c.drawImageRect(slope(1),dest,s.SamplingOptions(s.FilterMode.kLinear))
