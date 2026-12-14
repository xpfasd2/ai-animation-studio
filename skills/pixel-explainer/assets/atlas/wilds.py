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
    start(c,x,206+53*cos(t*.92),-8*cos(q*.6),1.18-.03*t)
    dark='223443'
    # Far fin, tail stock, paired flukes
    ink(c,grad(0,10,0,112,'142734','56636c','b2b9b1'),(-103,20),
        (-168,70+fin,-147,115+fin,-195,130+fin),(-162,137+fin,-125,112+fin,-70,48))
    start(c,210,y,17*sin(q-1.2))
    ink(c,grad(0,-62,0,56,'aebcc8','36495a','162434','616f7a'),(-15,-6),
        (10,-29,59,-34,84,-83),(79,-39,62,-21,33,-1),(49,13),
        (39,34,35,56,29,80),(20,66,7,26,-15,6))
    ink(c,'f7efdc',(4,-7),(42,-29,75,-39,83,-78),a=.55,w=1)
    c.restore()
    spine=.41*y
    ink(c,dark,(50,spine+5),(83,spine-28,85,spine-42,103,spine-52),
        (100,spine-19,108,spine-11,134,spine+10))
    body=ink(c,grad(0,-74,0,74,'b7c1bf','637a84','344958','1c2d3c','293b4a','7e8990','dcdad0'),
        (-244,-10),(-229,-56,-112,-84,-32,-67),(81,-55,119,y-18,217,y-7),
        (220,y+8),(118,y+17,80,58,-64,67),(-149,72,-215,51,-240,19),(-248,9,-244,-10))
    c.save()
    c.clipPath(body,doAntiAlias=True)
    ink(c,grad(0,8,0,75,'333f48','a6adb0','ede2d3','6c7985'),(-253,-3),
        (-208,-2,-172,7,-127,9),(-71,18,-95,29,5,38),(44,40,73,37,142,83+y),(116,154),(-240,93))
    for i in range(19):
        ink(c,'243647',(-246+i*5,-5+i*.88),(-196+i*4,54-i*2,-127+i*5,77-i*2,24+i*5,66-i*1.5),w=1.2,a=.55)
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
    start(c,-66,20,fin*.76)
    ink(c,grad(20,0,56,87,'485c68','1b2c3a','576773','eeebda'),(-12,2),
        (-5,-16,32,-3,46,13),(77,40,95,89,159,111),
        (131,123,80,107,53,84),(31,70,18,62,12,47),(-3,38,-9,20,-12,2))
    for i in range(6):
        oval(c,'d9d7c8',27+i*15,62+i*9,4,2,.75)
    c.restore()
    # A sunlit cloud of spray disperses as droplets fall back.
    for i in range(330):
        f=(t-1.15-r.random()*.7)/2
        if 0<f<1:
            speed=r.uniform(160,470)
            oval(c,'fffcf1',-95+f*r.uniform(-40,150),-68-speed*f+370*f*f,
                 r.uniform(.4,3)*(.6+f),a=(1-f)*.7)
    c.restore()


def headland(c,t):
    setpiece(c,'104')
    glints(c,513,402,174,53,t)
    whale(c,t)
    for i in range(11):
        gull(c,(i*71+97*t)%1150-70,333+24*sin(.94*t+i*1.2)-i*7,6*t+i,.28+i*.038,'384251')
    glow(c,'fff1c1',78,63,205,.19+.12*sin(t))
    glow(c,'ffdc9a',123,274,28,.26+.7*max(0,cos(2.6*t))**10)


def moth(c,t):
    setpiece(c,'105')
    x,y=474-96*cos(t*.99),229+68*sin(t*1.25)+9*sin(t*9)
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
            for i in range(17):
                f=i/16
                u=42+167*f
                v=23-3*f-67*f**4
                ink(c,cream,(u,v),(u-16,v-35,73*f,-77*f,7,-3),w=1.1,a=.85)
                oval(c,'fee17f',u-1,v-6,2.5-f,.9+f,.85)
                ink(c,cream,(3,3),(113,-57-26*f,176,-56-48*f,230,-102),w=.75,a=.32)
            for r,k in [(18,'ffd564'),(16,'284346'),(11,'418583'),(5,cream)]:
                oval(c,k,163,-33,r,r*.84,.9)
            c.restore()
        for i in range(5):
            w=95+i*6
            ink(c,'ffcf78',(11,14),(91,99,8+i*11,159,w+36*sin(t*4+i*.28),204-i*4),
                a=.68,w=3-.45*i)
        ink(c,'ffeec1',(2,-21),(12,-92,66,-47,80,-104),w=1.8)
        glow(c,cream,80,-104,11)
        c.restore()
    for i in range(10,-1,-1):
        oval(c,'ab5814',0,i*9-24,12-i*.7,12)
        oval(c,'ffd452',0,i*9-26,10-i*.7,9)
        oval(c,'fffce4',-2,i*9-28,6-i*.4,8)
    glow(c,'ffbb32',0,-3,52,.73)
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
            oval(c,'caefde',u,478,149*(phase-.58),21*(phase-.58),1-phase,1)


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
        oval(c,'dfbc6c',0,0,165+i*32,a=.8-i*.16,w=.8)
    def edge(i):
        v=i*tau/220
        rr=r.uniform(141,147)
        return rr*cos(v),rr*sin(v)
    hole=s.Path().addPoly([edge(i) for i in range(220)],True)
    c.drawPath(hole,paint('f7e4bf'))
    c.save()
    c.clipPath(s.Path().addCircle(0,0,138),doAntiAlias=True)
    c.drawPaint(paint(grad(0,-132,0,71,'9d1822','ef4e2b','fd9943','f6c656')))
    for i in range(1250):
        oval(c,'fff3b6',r.uniform(-140,140),r.uniform(-140,140),r.random()*3,.7,r.random()*.41)
    oval(c,'fff0ba',0,-26,65)
    for i in range(8):
        v=29+i*17
        h=lambda j: v+5*sin(j*.14+i+t)+r.random()*5
        ink(c,['355361','295569','477d83','142939'][i%4],*[(-170+j*4,h(j)) for j in range(91)],(190,175),(-170,175))
        glints(c,-41,v,102,14,t+i,45)
    u=-116+38*t
    start(c,u,29+5*sin(t*2),-5+6*sin(t*2))
    ink(c,'262231',(-67,-6),(68,-6),(38,14),(-38,11))
    ink(c,'ffdf94',(-67,-6),(68,-6),w=3)
    ink(c,'5b3726',(-8,2),(-8,-104),w=3)
    for i,(dx,co) in enumerate([(-59,'eccb99'),(67,'fffbea')]):
        ink(c,co,(-7,-97),(dx,-18),(-7,-10))
        ink(c,'966c4f',(-7,-97),(.7*dx,-20),(-7,-10),a=.25)
    ink(c,'d12621',(-9,-104),(-52,-107+3*sin(6*t)),(-9,-92))
    c.restore()
    c.restore()
    c.restore()
    for i in range(6):
        u=(i*.084+t*.13)%1
        gull(c,394+514*u,175-112*sin(u*pi)-i*6,4*t+i,.46+.24*sin(i),cream)
    for i in range(16):
        u,v=(391+i*79+t*54)%1140,(i*130+t*68)%645-70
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
        v=sin(q+j*.39)
        start(c,0,0,0,1,(.06+v)*(.95 if j else .86))
        k=white if j else 'c2bab0'
        for a in range(14):
            i=a/13
            u,h=8-55*i,-32-60*cos(i*1.7)
            ink(c,black if a<8 else k,(-16,0),(u-22,h-14,u-18,h-29),(u+2,h-8,13,0))
        ink(c,k,(13,1),(22,-49,13,-57,3,-86),(-1,-45,-55,-34,-32,-9),(-15,6))
        for i in range(7):
            ink(c,'9b927d',(-i*4,0),(8-i*6,-11,8-i*5,-52+i*4),a=.5,w=.75)
        c.restore()
    c.restore()


def veils(c,t):
    setpiece(c,'215')
    glints(c,87,269,535,113,t,160,'ffd1a3')
    glow(c,'ffc47f',155,78,91,.18)
    for i in range(3):
        u=(t-.83*i)/6
        crane(c,47+604*u,224-129*sin(u*2.32)+36*i,.83-.22*i,4.3*t+i)
    for j in range(3):
        def stream(i,v=0):
            a=i/100
            u=718-798*a
            y=426+76*a-68*sin(4*a-t*1.2)*a-112*sin(pi*a)
            flutter=sin(14*a+2*t+j*.73)
            return (u,y+17*j+flutter*(54*a+8)+v*(38+20*cos(12*a+2*t)))
        e=ink(c,'ebf7ff',*[stream(i) for i in range(101)],*[stream(i,1) for i in reversed(range(101))],a=.19)
        c.drawPath(e,paint('fceee1',.7,1))
        for line in (.08,.89,.94):
            ink(c,cream,*[stream(i,line) for i in range(101)],w=.7,a=.6)
        for i in range(2,96,3):
            oval(c,'ffefca',*stream(i,.18),1.6,a=.9)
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
    start(c,602+58*cos(t*.8),306+6*sin(t*2),0,.92)
    for u in (-42,52):
        for i in range(3):
            oval(c,'8d421c',u+i*13,103,11,17)
            oval(c,'ffbe5b',u+i*13-3,101,9,16)
    oval(c,grad(-169,0,145,0,'ffe994','ffefd1','df9a4a','74402a'),0,-14,154,133)
    for j in range(6):
        for i in range(-7,8):
            x=i*17+9*(j%2)
            y=88-21*j-.0019*x*x
            ink(c,'fff7cf',(x-14,y-17),(x-10,y+4,x,y+13),(x+12,y+6,x+14,y-16),a=.49)
            ink(c,'c37526',(x-4,y-5),(x,y+6),(x+4,y-5),a=.41)
    for side in [-1,1]:
        start(c,side*101,-61,side*(-18-12*bow+6*sin(t*2)),side,1)
        for i in range(14):
            x=7*i
            y=132-6*i
            ink(c,grad(x,0,x+45,y,'873c1d','b65a21','ffa330','fff5be'),(0,0),
                (x+38,38,x+21,y,x+5,y+12),(x-19,y-34,-12,82,0,0))
            ink(c,cream,(0,0),(x+12,41,x+9,y-2),w=1.6,a=.67)
        c.restore()
    start(c,-32-78*bow,-127+65*bow,10*sin(t*1.44)-22*bow)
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
    for i in range(250):
        a=r.random()*tau
        u=147+r.random()*13
        ink(c,'fff0ad',(u*cos(a),.73*u*sin(a)),((u+17)*cos(a-.034),(u+14)*.76*sin(a-.034)),w=r.uniform(.8,3))
    for d in [-1,1]:
        start(c,d*61,8,d*6,d,1)
        oval(c,grad(-42,-59,15,107,'fff4cb','ffdf95','fdf3d7'),0,0,77,85)
        for i in range(85):
            a=i*tau/85
            ink(c,'f4b760',(53*cos(a),58*sin(a)),(73*cos(a+.085),82*sin(a+.085)),w=1.6,a=.78)
        blink=1-.98*max(0,cos((t-3.13)*2.2))**60
        start(c,-4,2,0,1,blink)
        for v,k in [(48,'7d321e'),(43,'de721b'),(39,'f6b427'),(33,'3c2223'),(29,'211929')]:
            oval(c,k,0,0,v)
        oval(c,'ffffff',-13*d,-14,11)
        oval(c,cream,13*d,12,4)
        c.restore()
        c.restore()
    ink(c,'723222',(-16,19),(0,1,16,19),(12,53,-4,60),(-20,34,-16,19))
    ink(c,'ffc64a',(-16,19),(0,1,16,19),(-6,14,-4,60),(-20,34,-16,19))
    c.restore()
    c.restore()
    u=smooth((t-.57)/2)
    x,y=253+94*u+14*sin(3*t)*u,292-76*u+18*sin(4*t)*u
    glow(c,'ffb100',x,y,89,.84)
    glow(c,cream,x,y,44,.85)
    for d in (-1,1):
        start(c,x,y,-19,d*(.71+.29*sin(13*t)),1)
        ink(c,'fffcde',(0,0),(12,-35,37,-36,25,-9),(21,-2,15,0,10,0),(31,15,3,25,0,0))
        c.restore()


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


def aurora(c,t):
    show(c,108)
    for i in range(322):
        x=i*3
        y=118+71*sin(x*.008+1.2*t)+27*sin(x*.015-t)
        h=242+46*cos(i*1.71+t)
        a=.37+.25*sin(i*.11+t*2)+.11*sin(i*2.4)
        ink(c,grad(x,y,x,y-h,'71ffe6','0aa8bc','1c2479'),(x,y),(x+84,y-h),w=3.6,a=a)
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
            ink(c,'162550',(x,y),(x-5,y+56),w=5)
            oval(c,k,x,y,14,7)
            oval(c,'7df2ff',x-4,y-3,7,2)
        c.restore()
    q=t*6.18
    x=126+116*t
    y=351-abs(sin(q/2))*32-66*exp(-((t-3.21)/.58)**2)
    glints(c,x-93,431,137,28,t,68)
    glow(c,'97ffff',x,y,187,.6)
    start(c,x,y,7*sin(q),.88)
    for d in (-1,1):
        first=d==-1
        k='9ddedb' if first else 'effffc'
        for sign in (-1,1):
            a=sin(q+d*.72+.6*sign)
            start(c,sign*47,4,-51*a)
            ink(c,k,(-15,-8),(-14,15,3*sign,33),(-9*sign,81),(2*sign,85),(6*sign,42),(16,16,14,-7))
            ink(c,k,(1*sign,80),(10*sign,89),w=6)
            c.restore()
        if first:
            ink(c,'f8fff8',(-68,-14),(-62,-49,25,-1,51,-31),(68,-51,56,-66,75,-87),
                (94,-99,101,-84,120,-85),(128,-74,103,-66,91,-67),
                (69,-50,89,11,42,18),(6,28,1,4,-48,18),(-88,26,-49,-6,-91,-36))
            oval(c,'142b54',95,-81,3.4)
            ink(c,cream,(86,-86),(55,-84,47,-106),(71,-106,86,-86))
            for j in (0,1):
                start(c,82-j*10,-83,27*j)
                ink(c,cream,(0,0),(-42,-52,-76,-10,-85,-79),w=4)
                for i in range(4):
                    ink(c,cream,(-12-19*i,-12-10*i),(-41-10*i,-44,-24-18*i,-57-i*8),w=2.5)
                c.restore()
    c.restore()
    r=Random(548)
    for i in range(88):
        u=53+(r.uniform(0,881)+43*t)%881
        glow(c,'90fffb',u,260+r.uniform(0,260)+11*sin(t+i),6+sin(i+t)*4,.75)
    for j in (1,2,4,5):
        a=(t-j*tau/6.18)*1.75
        if 0<a<1:
            for i in range(72):
                u=126+116*j*tau/6.18+(i%2-.5)*77+r.uniform(-36,36)*a
                v=428-r.uniform(23,146)*a*(1-a)
                oval(c,'acfcff',u,v,2.2*(1-a),1.8,.84*(1-a))


def ferry(c,t):
    show(c,112)
    r=Random(123)
    for i in range(154):
        x,y=(r.random()*1040-t*62)%1030,(r.random()*595+t*151)%602
        ink(c,'e1f1df',(x,y),(x-5,y+12),w=.8,a=.27)
    x=314+55*t
    glints(c,x-74,447,168,88,t,92,'fec184')
    glints(c,684,375,97,47,t,42)
    start(c,x,428+3*sin(t*3),1.6*sin(t*2.24))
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
        oval(c,'261d22',33,-102,3,5)
        oval(c,'bb472d',25,-82,11,7,.6)
        ink(c,'281e24',(-44,-91),(-36,-158,41,-155,48,-119),(5,-127,8,-97,-26,-65))
        if not i:
            ink(c,'e4c6a2',(-7,-78),(29,-66,48,-87),(49,-41,13,-24),(-8,-53,-7,-78))
        ink(c,'ffc66b',(-35,-24),(-6,5,46,25),w=3)
        c.restore()
    # Amber cabin lantern swings from the high prow.
    ink(c,'1d1c20',(-283,-73),(-156,-25,154,-31,281,-96),
        (247,-2,193,16,153,18),(-144,21),(-252,8,-283,-73))
    for i in range(6):
        ink(c,'c98048',(-269+i*7,-55+i*10),(-71,4+i*4,146,-32+i*8,264-5*i,-72+i*10),a=.8,w=1.6)
    hand=30*sin(t*2.76)
    for d in (-1,1):
        u,v=52+21*d*sin(hand*pi/180),-45-21*d*cos(hand*pi/180)
        ink(c,'732c28',(-54,-140),(-46,-48,u,v),w=28)
        ink(c,'b74025',(-51,-140),(-39,-59,u,v),w=21)
        oval(c,'d9955a',u,v,14,12)
    start(c,52,-45,hand)
    ink(c,'664435',(0,-61),(0,79),w=10)
    oval(c,'bd774a',0,76,16,41)
    for v in (-21,21):
        for i in range(-1,2):
            ink(c,'ffa564',(-8,v+i*6),(2,v+i*6-3,9,v+i*6),w=5)
    c.restore()
    ink(c,'351d1b',(167,-57),(167,-171),(118,-171),w=7)
    start(c,120,-170,14*sin(t*2.24-.5))
    ink(c,'392327',(0,0),(0,33),w=3)
    glow(c,'ff851c',0,62,136,.8)
    ink(c,'4f2217',(-37,40),(0,15),(37,40),(24,96),(-24,96))
    ink(c,'ffd866',(-28,42),(28,42),(19,89),(-19,89))
    glow(c,'ffffca',0,67,34)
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
            oval(c,r.choice(['558878','436d61','629386']),x+dx,y+71+abs(dx)*.52,10,r.uniform(9,24))
        for j in range(6):
            ink(c,'ffe4b1',(x-23+j*9,y+5),(x-23+j*9,y+37),a=.7,w=6)
        ink(c,'405755',(x-54,y-14),(x-32,y-7,x,y-35),(x+32,y-7,x+54,y-14),
            (x+42,y+14,x-42,y+14,x-54,y-14))
        ink(c,'405755',(x,y-25),(x,y-51),w=2.4)
    x=166+91*t
    start(c,x,442+2*sin(4*t),1.5*sin(t*2))
    for j in range(24):
        u=r.uniform(-95,108)
        ink(c,'506752',(u,8+j*2.4),(u+sin(t*j)*32,8+j*2.4),w=r.random()*3,a=.31)
    ink(c,'493328',(-162,-21),(13,2,159,-33),(129,0,104,4),(-133,8))
    ink(c,'b58354',(-139,-11),(13,6,141,-21),w=3)
    ink(c,'442d22',(25,0),(28,-186),w=3)
    for d in (-1,1):
        length=59 if d==1 else 99
        start(c,26,-20,0,d,.78 if d==1 else 1)
        for i in range(8):
            v=-153+i*17
            u=length*(.7+.3*sin(2+i*.51+t)*.27)+23*sin(i*.32)
            ink(c,'ce6741' if d==1 else 'b44725',(0,v),(u,v+13),(u+3,v+33),(0,v+23),a=.95)
            ink(c,'74321f',(-2,v),(u+3,v+13),w=1.3)
            for l in range(5):
                ink(c,'ffdfaf',(3,v+4+l*4),(u,v+17+l*4),w=.65,a=.45)
        c.restore()
    ink(c,'285455',(-114,-14),(-112,-79,-92,-85,-87,-17))
    oval(c,'d2956c',-98,-64,8,9)
    ink(c,'713c20',(-126,-64),(-101,-82),(-73,-68))
    ink(c,'543124',(-113,-55),(-196,30+sin(t*3)*8),w=3)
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
        u=(t*121+i*53)%874
        v=(t*86+i*71)%569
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
    # A paw follows the butterfly, then settles back into the daisies.
    reach=smooth((t-1.85)/1.1)-smooth((t-3.22)/.74)
    start(c,589,333,0,.91)
    milk='fff9dd'
    ink(c,milk,(55,76),(201,131,142,-31,216+33*sin(t*2.6),-106),w=27)
    oval(c,'e99b32',6,24,93,100)
    oval(c,milk,-14,29,79,99)
    for side in [-1,1]:
        oval(c,milk,side*59,91,52,26)
    start(c,-37,-82,9-28*reach)
    for d in [-1,1]:
        ink(c,milk,(d*31,-50),(d*97,-112),(d*84,-13))
        ink(c,'f29885',(d*52,-46),(d*88,-92),(d*76,-22))
    oval(c,milk,0,0,96,79)
    ink(c,'e89530',(-94,-12),(-91,-75,-15,-91,36,-70),(-12,-49,-6,-9,-94,-12))
    for i in range(3):
        ink(c,'98491e',(-39+i*22,-69),(-54+i*20,-47),w=6)
    for d in [-1,1]:
        for radius,k in [(17,'386449'),(12,'202932'),(5,'ffffff')]:
            oval(c,k,-18+d*38-(5 if radius<17 else 0),-13-(8 if radius==5 else 0),radius)
        oval(c,'f18977',d*54,9,12,6,.6)
        for i in range(3):
            ink(c,'775842',(d*55,11+i*6),(d*123,12+i*14),w=1.7)
        ink(c,'643e32',(-21,19),(-24+7*d,33,-21+d*16,22),w=2.6)
    ink(c,'a15248',(-34,9),(-9,9),(-21,22))
    c.restore()
    start(c,-67,-7,-13+53*reach)
    ink(c,'f8d799',(0,0),(-49,35,-100,9),w=42)
    ink(c,milk,(0,0),(-49,31,-100,4),w=40)
    oval(c,milk,-100,1,29,26)
    c.restore()
    c.restore()
    x,y=324+69*reach-71*cos(t*1.3),133+55*reach+36*sin(t*2.6)
    for d in (-1,1):
        start(c,x,y,24*sin(4*t),d*(.66+.32*sin(t*12)),1)
        ink(c,'fff9a8',(0,0),(68,-122,98,-12,30,-4),(89,32,11,58,0,0))
        ink(c,'fa9e22',(0,0),(54,-91,77,-18,27,-10),(52,24,21,29,0,0))
        for i in range(4):
            oval(c,'ce4228',20+i*9,-22-i*4,3)
        ink(c,'753425',(0,13),(0,-32,21,-38),w=1.4)
        c.restore()
    c.drawImageRect(slope(1),dest,s.SamplingOptions(s.FilterMode.kLinear))
