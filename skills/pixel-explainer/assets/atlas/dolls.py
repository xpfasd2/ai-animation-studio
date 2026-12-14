"""Little stages. All units use a 960 by 540 proscenium, time in seconds."""
import skia as sk
import re, random
from functools import lru_cache
from math import pi,sin,cos,sqrt,exp,hypot,atan2,degrees
from contextlib import contextmanager

TAU=pi*2
def rise(t,a,b):
    v=max(0,min(1,(t-a)/(b-a)))
    return v*v*(3-2*v)

def blink(t,*beats):
    return 1-.97*max([exp(-((t-b)/.079)**2) for b in beats])

@contextmanager
def at(x,y,a=0,s=1,v=None):
    C.save()
    C.translate(x,y)
    if a:C.rotate(a)
    C.scale(s,s if v is None else v)
    yield
    C.restore()

@lru_cache(8192)
def col(f):
    return int(f,16) | (0xff000000 if len(f)==6 else 0)

@lru_cache(8192)
def mix(f,g,t):
    a,b=col(f),col(g)
    return ''.join('%02x'%max(0,min(255,round(((a>>i)&255)*(1-t)+((b>>i)&255)*t))) for i in (16,8,0))

@lru_cache(2048)
def tones(f):
    return (mix(f,'fff2d8',.55),mix(f,'fff0d7',.19),f,mix(f,'170925',.41),mix(f,'20112a',.72),mix(f,'dcb0bf',.23))

def grad(x,y,X,Y,*colors):
    return sk.GradientShader.MakeLinear([(x,y),(X,Y)],list(map(col,colors)))

def rad(x,y,r,*colors):
    return sk.GradientShader.MakeRadial((x,y),r,list(map(col,colors)))

def silk(x,w,f):
    a,b,d,e,h,j=tones(f)
    return grad(x,0,x+w,0,j,h,e,d,b,a,d,e,b)

def vgrad(y,h,*colors):return grad(0,y,0,y+h,*colors)
def shade(f,w=0,o=1):
    p=sk.Paint(AntiAlias=True)
    if isinstance(f,str):p.setColor(col(f))
    else:p=sk.Paint(AntiAlias=True,Shader=f)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if o!=1:p.setAlphaf(p.getAlphaf()*min(1,max(0,o)))
    return p

def box(x,y,w,h,f,r=0,o=1):
    C.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,shade(f,o=o))

def oval(x,y,a,b,f,w=0,o=1):
    C.drawOval(sk.Rect.MakeLTRB(x-a,y-b,x+a,y+b),shade(f,w,o))

def glow(x,y,a,b,f,o=1):
    if a<=0 or b<=0:return
    with at(x,y,0,a,b):
        oval(0,0,1,1,rad(0,0,1,f,'00'+f[-6:]),o=o)

def line(x,y,X,Y,f,w=1,o=1):C.drawLine(x,y,X,Y,shade(f,w,o))

@lru_cache(2300)
def path(d):
    p=sk.Path()
    it=iter(re.findall(r'[A-Z]|-?\d+\.?\d*',d))
    for i in it:
        if i=='Z':p.close();continue
        if i in 'MQLC':cmd=i
        else:cmd='L'
        pts=[] if i in 'MQLC' else [float(i)]
        pts.extend([float(next(it)) for _ in range({'M':2,'L':2,'Q':4,'C':6}[cmd]-len(pts))])
        {'M':p.moveTo,'L':p.lineTo,'Q':p.quadTo,'C':p.cubicTo}[cmd](*pts)
    return p

def P(d,f,w=0,o=1):
    C.drawPath(path(d) if isinstance(d,str) else d,shade(f,w,o))

def curve(x,y,u,v,X,Y,f,w=1,o=1):
    C.drawPath(sk.Path().moveTo(x,y).quadTo(u,v,X,Y),shade(f,w,o))

@lru_cache(4)
def grain(style):
    tile=sk.Surface(256,256);c=tile.getCanvas()
    c.clear(0)
    r=random.Random(321)
    for _ in range(14500 if style else 52000):
        x,y=r.random()*256,r.random()*256
        dx,dy=(r.gauss(0,3),r.gauss(0,3)) if style else (.1,.1)
        c.drawLine(x,y,x+dx,y+dy,shade(r.choice(['ffebbd','260f1c']),r.uniform(.4,1.8),r.random()*.21))
    return tile.makeImageSnapshot().makeShader(sk.TileMode.kRepeat,sk.TileMode.kRepeat)

def ball(x,y,a,b,f,texture=0,o=1):
    with at(x,y,0,a,b):
        shader=sk.GradientShader.MakeTwoPointConical((.42,-.55),0,(0,0),1,list(map(col,tones(f))),[0,.37,.61,.86,.97,1])
        oval(0,0,1,1,shader,o=o)
    if texture:oval(x,y,a,b,grain(1),o=texture*.67)

def rope(x,y,X,Y,w,f):
    d=hypot(X-x,Y-y)
    with at(x,y,degrees(atan2(Y-y,X-x))):
        line(0,0,d,0,vgrad(-w*.5,w,*tones(f)),w)

def star(x,y,a,f,rot=0,n=4):
    p=sk.Path()
    for k in range(n*2):
        r=a*(.36 if k%2 else 1);angle=rot+k*pi/n
        (p.lineTo if k else p.moveTo)(x+sin(angle)*r,y-cos(angle)*r)
    P(p.close(),f)

def chain(d,f='ffd379',w=2):
    paint=shade(f,w)
    paint.setPathEffect(sk.DashPathEffect.Make([w*2,w*1.35],0))
    C.drawPath(path(d),paint)

def fibers(x,y,w,h,n=80,length=8):
    r=random.Random(348)
    for k in range(n):
        a=r.random()*TAU
        X,Y=x+w*sin(a),y+h*cos(a)
        z=r.uniform(-length,length)
        curve(X,Y,X+z,Y+r.uniform(-length,length),X+r.random()*z*2,Y-length*r.random(),r.choice(['ffebbd','2c151e']),r.uniform(.4,1.3),.28)

def curl(x,y,size,f,twist=0):
    with at(x,y,twist,size/50):
        ball(0,0,50,47,f,.28)
        d='M-35 29 C-69-6 -24-52 8-43 C53-33 36 16 17 19 C-12 28 -24-4 -10-13 Q6-24 13-9'
        for dx,dy,co,w,op in [(0,4,tones(f)[4],15,.9),(0,0,f,12,1),(2,-2,tones(f)[1],5,.48),(3,-4,tones(f)[0],1,.55),(1,0,tones(f)[0],.8,.56),(-1,2,tones(f)[1],1,.6)]:
            with at(dx,dy):P(d,co,w,op)
        P('M-48 13 C-81-39 -24-53 18-38',tones(f)[0],1,.55)
        P('M-39 32 C-86-18 2-85 30-21',tones(f)[1],.8,.67)

def eye(x,y,a,b,look,lift,blink,f,lashed=True):
    with at(x,y,0,a/30,b/22):
        glow(-2,-4,47,42,'601a22',.6)
        with at(0,0,0,1,blink):
            d='M-31 5 Q-13-34 13-18 Q28-10 30 5 Q8 31-31 5Z'
            P(d,vgrad(-20,40,'683330','f6dac9','fff7e8','dbab94'))
            C.save(); C.clipPath(path(d),True)
            u,v=look*13,-lift*7
            ball(u,v,16,20,f)
            oval(u,v-1,10,14,'1d1120')
            oval(u+5,v-8,4,4,'fffdf8');oval(u-4,v+5,2,2,'fff3e9',o=.68)
            C.restore()
        with at(0,0,0,1,blink):
            P('M-35 3 Q-14-33 12-19 Q25-11 30 5 Q9-28-13-10 Q-30 11-35 3','321623')
            P('M-25 10 Q0 24 23 10','933b38',1.6,.54)
            if lashed:
                for i in range(6):
                    curve(-24+i*4,-5-i*2,-28+i*4,-5-i*2,-33+i*4,-11-i*2,'391623',1.6)
        if blink<.65:curve(-32,3,-1,8,28,1,'3a1c26',4)

# Three-quarter portrait, facing camera right. Shared rig, independent wigs and costumes.
def portrait(t,look=.72,lift=.3,skin='efaa88',hair='47282e',iris='945439',smile=0,style='plain',brow=0):
    h=tones(hair)
    face='M-96 6 C-121-109-46-148 26-130 Q112-118 101-29 Q94-6 104 20 Q102 51 66 87 C50 108 23 106-8 94 Q-92 74-96 6Z'
    ball(-10,-37,122,132,hair)
    P(face,rad(72,-13,179,*tones(skin)[:5]))
    P('M92-74 Q109-32 100-19 Q94 1 104 20 Q102 51 66 87','fff6e8',2,.72)
    ball(-82,19,28,34,mix(skin,'ba4536',.24))
    oval(-81,20,18,23,rad(-73,26,30,'7f3036',skin))
    curve(-92,31,-84,13,-67,22,skin,5)
    glow(-9,27,49,35,'dd4937',.7)
    glow(88,23,19,29,'e4492e',.48)
    glow(18,19,20,11,'ffedcf',.48)
    k=blink(t,1.33,4.57)
    eye(-2,-7,32,22,look,lift,k,iris)
    eye(77,-12,18,20,look,lift,k,iris,False)
    with at(0,-brow):
        P('M-43-37 Q-16-61 19-41 Q25-33 10-37 Q-17-43-43-37',hair)
        P('M58-42 Q78-62 92-46 Q80-50 62-36 Q56-34 58-42',hair)
    P('M42-9 Q43 17 34 21 Q32 32 51 32 L66 24 L52-18Z',grad(35,30,60,18,'a4a64543','00ff9966'))
    P('M47-12 Q51 15 64 18 Q74 27 54 31 Q40 29 38 22',rad(61,18,26,'fff2d4',skin,'c35647','00c35647'))
    oval(51,29,5,2.6,'914039');oval(61,20,3,2,'ffe2bf')
    if style!='gothic':
        r=random.Random(2)
        for k in range(41):
            x=r.uniform(-32,41)
            oval(x,r.gauss(25,6),1.2,.9,'9f352a',o=.5)
    with at(41,54,-5):
        glow(0,4,27,15,'823038',.62)
        P('M-20 1 Q-8-8 3-6 Q14-10 19-1 Q11 11 0 10 Q-8 9-20 1',vgrad(-8,18,'923041','db5d5a','ffab8d'))
        curve(-22,1-10*smile,4,4+3*smile,19,-1-7*smile,'531d26',2.5)
        if smile>.47:curve(-13,0,3,7*smile,15,0,'fff7df',4*smile)
        oval(7,7,5,1.2,'ffd6bb')
    P('M-87 22 Q-68-33-50-55 Q26-44 64-106 Q81-57 108-45 L88-99 Q46-158-38-123 Q-121-91-87 22',rad(49,-124,146,h[1],hair,h[4]))
    for i in range(16):
        with at(-i*1.7,-i*2.3):
            P('M62-104 Q25-38-56-56',h[0] if i%4==0 else h[2],1.3,.32)
    P('M-55-63 C-118-11-38 1-52 33 Q-61 54-36 68 Q-52 51-44 32 C-31-9-94-19-31-68Z',grad(-78,1,-37,0,h[3],hair,h[1],hair,h[4]))
    P('M-51-69 C-109-15-35 1-49 33 Q-57 54-35 67',h[0],1,.48)
    P('M48-101 Q77-52 24-35 Q58-45 43-91',hair)
    ball(-76,47,9,9,'c7964f')

def glowdust(t,n=42,seed=6,f='fff6c6'):
    r=random.Random(seed)
    for k in range(n):
        a=r.random()*TAU
        x=r.uniform(-35,985)+32*sin(t*.9+a)
        y=(r.uniform(-20,590)-t*r.uniform(8,46))%580-20
        s=r.uniform(1,3)
        o=.5+.45*sin(3*t+a)
        glow(x,y,5*s,5*s,f,o*.32)
        oval(x,y,s,s,f,o=o)

def stage(t,z=.032,x=480,y=270):
    s=1+z*rise(t,0,6)
    C.translate(x*(1-s),y*(1-s));C.scale(s,s)


@lru_cache(4)
def background(key):
    global C
    save=C
    s=sk.Surface(960,540);C=s.getCanvas();r=random.Random(7)
    if key=='102':
        box(0,0,960,540,vgrad(0,540,'528aad','c0e3e5','fff0c1'))
        glow(769,84,225,225,'fff9c7',.89)
        oval(775,85,52,52,'fff2c7')
        for i in range(64):
            x=r.uniform(0,960);y=r.uniform(240,450)
            w=r.uniform(60,190)
            oval(x,y,w,w*.5,vgrad(y-w*.5,w,'fff9e4','d3dbdc','799caf'))
        for x,y,ss in [(53,360,1.1),(840,450,.55),(940,483,.95),(742,452,.31)]:
            with at(x,y,0,ss):
                rope(0,-290,0,0,24,'834f38')
                for i in range(9):
                    w=26+10*i
                    for side in [-1,1]:
                        rope(0,-299+i*28,side*w,-254+i*28,57,'315558')
                        rope(0,-319+i*28,side*w,-278+i*28,34,'efeadc')
        for x in [0,925]:
            box(x,0,35,540,silk(x,35,'93522d'))
        box(0,461,960,79,vgrad(461,75,'ffc480','9a613b','462b2d'))
        for i in range(70):
            x=r.uniform(0,960);y=r.uniform(478,540)
            line(x,y,x+r.uniform(15,250),y,'522524',r.uniform(.8,4),.37)
    elif key=='103':
        box(0,0,960,540,vgrad(0,530,'28586a','6bb6b6','366870'))
        for y in range(0,470,91):
            for x in range(-45 if y%2 else 0,960,91):
                box(x,y,89,89,grad(x,y,x+83,y+88,'abf4e9','5cabb0','366c78'),9,.37)
                line(x+6,y+6,x+67,y+6,'dcf8ef',2,.31)
        box(0,310,960,155,'e8be81')
        for j in range(4):
            for i in range(26):
                if (i+j)%2:box(i*38,310+j*38,38,38,'b3472e',3)
        box(532,93,429,19,vgrad(93,20,'f5bf7e','a06336','603620'),3)
        for i in range(6):
            x=585+i*77
            f=r.choice(['cf6535','efba62','f7dca4'])
            ball(x,55,31,40,f)
            rope(x-23,24,x+23,24,14,'653321')
            box(x-21,48,42,25,'f9edbf',4)
            star(x,60,10,'b9552e',.2,6)
        for x in [62,934]:
            line(x,0,x,189,'7c4528',11)
            ball(x,198,76,74,'a45430')
            ball(x,198,68,66,'81442c')
            oval(x,198,53,51,rad(x-30,229,84,'fcbd68','9c502e','613626'))
            oval(x,198,42,40,'da955b',2)
        for y,w,c in [(451,90,'ae5338'),(447,29,'ddb277')]:
            box(0,y,960,w,vgrad(y,w,*tones(c)))
        for x in [103,359,618,875]:
            box(x-102,494,204,90,silk(x-102,204,'d3603d'),7)
            ball(x,523,21,19,'b1502e')
    elif key in ('211','205'):
        box(0,0,960,540,vgrad(0,540,'0c1729','49322e','1c0e12'))
        for i in range(12):
            x=i*80
            box(x,0,78,540,silk(x,78,'432827'),2,.68)
            for k in range(40):
                xx=x+r.random()*74;y=r.random()*540
                line(xx,y,xx+r.uniform(-3,3),y+120,'150c14',r.uniform(.5,2),.42)
        if key=='205':
            for x in [298,302,306,316,330]:
                box(x,-208,914-x,624,silk(298,624,r.choice(['c08340','4a2b22'])),100)
            box(335,-208,563,598,vgrad(0,389,'163457','507da3','384967'),80)
            glow(676,130,225,225,'b5ebfa',.83)
            oval(676,130,73,73,'fffadd')
            for i in range(15):
                x=345+i*36;y=r.randint(225,327)
                box(x,y,44,379-y,'1c2f49')
                for k in range(3):
                    for j in range(2):
                        box(x+j*16+5,y+12+k*22,8,12,r.choice(['ffbe68','446286']),1,.72)
            for x in [498,838]:
                box(x,0,14,390,silk(x,14,'382029'))
                for side in (-1,1):
                    with at(x,0,0,side,1):
                        P('M6 166 Q6 56 127-16','241c28',9)
                        P('M6 166 Q6 56 127-16','b5723e',2)
            glow(645,224,328,180,'91cfe6',.28)
        else:
            for x in [424,577,730,883]:
                box(x-10,0,172,411,silk(x,148,'761c2d'))
                box(x,0,68,411,silk(x,68,'953144'))
            for x in [410,731]:
                for j in range(3):
                    curve(x,j*8,x+162,165+j*9,x+322,j*8,'edb96b',3)
            for x in range(415,960,76):
                line(x,0,x,r.randint(112,190),'d7984f')
                star(x,152+37*sin(x),r.uniform(10,22),'ebb766',.35,5)
            for i in range(12):
                box(0,510-i*9,960,9,vgrad(510-i*9,9,'a96734','623114','2a101a'))
            box(0,411,960,83,vgrad(411,83,'8e4d32','bb7548','7b402e'))
            for i in range(150):
                x,y=r.uniform(0,960),r.uniform(420,493)
                line(x,y,x+110,y,'fbc88b',r.uniform(.2,1.6),.23)
        for x in [50,244 if key=='205' else 928]:
            box(x-12,0,24,540,silk(x-12,24,'925026'))
    box(0,0,960,540,grain(0),o=.21)
    im=s.makeImageSnapshot()
    C=save;return im

def bird(t,x,y,size,f,flap=0,wool=True):
    with at(x,y,5*sin(t*7),-size,size):
        for k in [-1,1]:
            rope(k*14,28,k*22,64,7,'a55429')
            rope(k*22,63,k*22+19,63,7,'be722c')
        with at(-42,14,12*sin(5*t)):
            rope(-45,-27,0,6,16,f);rope(-42,-3,0,7,14,f)
        ball(0,6,58,50,f,.88 if wool else 0)
        ball(25,14,32,35,'ffd99a',.67 if wool else 0)
        ball(20,-35,45,42,f,.9 if wool else 0)
        with at(58,-31,0,1,1+.5*sin(t*11)):
            P('M-5-11 L32 0 L-5 12Z',vgrad(-11,23,'fee18b','ee932f','803b20'))
        ball(36,-42,10,11,'2a191f');oval(39,-47,3.8,4,'fff6e4')
        with at(-5,-6,flap):
            ball(-34,7,44,21,mix(f,'2d2345',.31),.8 if wool else 0)
            for j in range(4):
                curve(-61+14*j,0,-57+14*j,19,-46+14*j,5,'ffdb98',2)
        if wool:
            fibers(0,6,58,50,150,14);fibers(20,-35,45,42,140,12)
        else:
            for x in [-13,0,13]:
                rope(x,-68,x-4,-98+abs(x),6,'a2632b')
                ball(x-4,-98+abs(x),7,7,'ffcb55')

def felt(t):
    stage(t,.068)
    C.drawImage(background('102'),0,0)
    t=int(t*12)/12
    breath=sin(t*3)
    leap=rise(t,1.4,3.12);fly=rise(t,3.27,4.8)
    a=sin(leap*pi)
    # Curled yarn, broad coat and embroidered edging
    with at(297,167+3*breath,-10+15*leap-16*fly):
        for i in range(13):
            curl(sin(i*.49)*135,cos(i*.49)*99,62+9*sin(i),'a64125',i*58)
    ball(285,488,170,214,'186665',1)
    P('M242 350 Q249 469 282 562','06383b',8)
    chain('M231 350 Q240 469 272 562','c3b771',3)
    for y in [424,493]:
        rope(217,y,287,y-4,15,'b9834a')
    with at(302,172+3*breath,4+12*leap-25*fly):
        ball(0,0,113,109,'e69969',.5)
        ball(-99,19,27,32,'e28560',.33)
        for i in range(6):curl(-100+i*35,-51-51*sin(i*.5),33+i*1.3,'bb4a26',19*i)
        for x in (-12,78):
            glow(x-10,32,39,35,'e04a36',.78)
            k=blink(t,1,3.24,5.52)
            ball(x,1,21,25*k,'fff2d7')
            ball(x+10,3+4*a-6*fly,10,14*k,'2a171c')
            oval(x+13,-3+4*a-6*fly,3,3*k,'ffffff')
            curve(x-16,-33-8*a,x+2,-44-9*a,x+12,-29-9*a,'64251a',6)
        ball(45,25,15,11,'de7653',.5)
        curve(25,53,46,62+12*fly,57,53,'652526',4)
        if a>.2:ball(42,57,9,11*a,'6d2e29')
        ball(-96,46,24,24,'f5b525',.78)
        fibers(-96,46,25,25)
    for y in [310,343]:
        with at(293,y,-6):
            ball(0,0,151,34,'ebaa31',1)
            for x in range(-135,136,9):
                curve(x-3,-20,x+7,0,x,23,'ffe799',3,.52)
                curve(x,-20,x+10,0,x+3,22,'95441c',2,.5)
            fibers(0,0,151,34)
    glow(571,455,194,34,'301424',.79)
    # Nest and hatchling
    ball(566,397,120,61,'bc7937',.83)
    oval(566,390,103,35,'4f241d')
    by=385-98*leap-117*fly-48*a-22*sin(fly*pi)+6*sin(5*t)
    bx=562+21*leap+105*fly
    if leap>.05:bird(t,bx,by,.45+.52*leap,'d72c31',(-20+60*sin(14*t))*fly)
    if leap<.95:
        with at(566+leap*192,376-128*a+35*leap,12*sin(t*12)+145*leap,1-leap*.75):
            ball(0,-28,58,75,'f4eace',.63);fibers(0,-28,58,75)
            for i in range(6):oval(31*sin(i*4),-29+i*9,4,5,'d6ab8f')
    for j in range(3):
        curve(455,383+j*15,560,441+j*13,675,383+j*15,'985129',19)
        for i in range(13):
            with at(459+i*17,383+30*sin(i*pi/12)+j*15,21-i*4+(-1)**j*23):
                ball(0,0,16,10,'ca8841',1)
    with at(342,452,-8-4*breath):
        ball(0,0,135,62,'146468',1)
        chain('M-121-10 Q-110 56 106 22','ffda8c',3)
        ball(115,-6,31,55,'df9d22',1)
        ball(157,-12,49,39,'dd895a',1)
        for y in range(-38,6,13):rope(161,y,198,y-7,16,'ea9c71')
    for x in [51,892]:
        for i in range(7):
            with at(x,510,i*39):
                ball(0,-62,17,54,'2f6350',.6)
                line(0,-28,0,-108,'cca262',2)
        for i in range(6):ball(x+35*sin(i*4),501+25*cos(i*4),18,18,'cc3524',1)
    r=random.Random(6)
    for k in range(65):
        x,y=r.uniform(0,950),r.uniform(0,580)
        oval(x+12*cos(t*2+x),(y+t*(27+k))%580-20,2+k%4,2+k%4,'fff8e2',o=.72)

def clay(t):
    stage(t,.044)
    C.drawImage(background('103'),0,0)
    t=int(t*12)/12
    toss=rise(t,1,3.6)
    toss2=rise(t,3.6,5.45)
    h=sin(toss*pi);h2=sin(toss2*pi)
    jump=h+.49*h2
    # Baker, tall soft toque
    with at(259,199-24*jump,-6+14*jump+3*sin(t*2)):
        rope(-39,60,-69,151,57,'d8804a')
        ball(-20,-10,98,123,'de814c')
        ball(-103,0,38,37,'d17d4b');ball(-106,2,23,20,'b7623e')
        for i in range(5):ball(-105+i*43,-130-34*sin(i*.75),62,63,'faf1ce')
        rope(-102,-95,67,-95,55,'eed8a9')
        for i in range(17):
            line(-90+i*9,-117,-86+i*9,-80,'724e3e',2,.37)
        for x in [26,90]:
            eyeopen=blink(t,.69,3.65)
            ball(x,-33,32,37*eyeopen,'fff8e3')
            ball(x+17,-28-jump*17,11,14*eyeopen,'291b20')
            oval(x+20,-31-jump*17,4,4,'fff9dc')
            rope(x-22,-75-9*jump,x+15,-79-7*jump,15,'4b2a23')
        oval(49,68,27,11+17*jump,'3f171d')
        oval(50,73+14*jump,13,5,'ed7b66')
        for side in (-1,1):
            with at(57,32,0,side,1):
                P('M-8 1 Q9-13 33-3 Q72 16 78-26 Q99 26 54 27 Q20 34-8 1',vgrad(-22,54,'855340','452726','160f18'))
        with at(80,9,14):
            P('M-27-21 Q9-38 113-1 Q133 9 104 18 Q-13 45-27 16Z',vgrad(-27,61,'f6bc6f','f07b37','b44425','68271d'))
            line(13,-14,69,-7,'ffcb85',4)
            oval(2,20,10,4,'913627')
        for i in range(6):curve(-72,9+i*4,-56,2+i*4,-43,21+i*3,'904731',1.6,.45)
    ball(193,467,168,184,'ce412b')
    for i in range(9):
        curve(86+i*28,350,123+i*24,424,86+i*28,550,'f8ce9f',10,.76)
    P('M160 323 L295 329 L341 547 L95 547Z',silk(95,252,'eea635'))
    rope(120,303,165,356,34,'e9aa31');rope(275,309,280,354,31,'efad3d')
    for x in [170,274]:ball(x,356,13,13,'985125')
    # Free hand tracks the toss
    with at(338,352,-11-18*jump):
        rope(-24,0,142,32,41,'da8854')
        rope(-31,-3,50,13,72,'cc472e')
        rope(42,-15,29,42,31,'ffdeb4')
        ball(160,32,41,32,'df8650')
        for i in range(4):
            rope(165,14+i*12,195+31*sin(i),-14+i*22,14,'e08a55')
    up=28*sin(5*pi*toss)*h+16*sin(4*pi*toss2)*h2
    with at(627,392-up,-4+sin(4*t)*3):
        rope(-270,17,-66,2,24,'713f29')
        ball(0,1,156,33,'50312b');oval(0,-11,151,24,'281a1c')
        oval(0,-11,149,24,'d5ad84',4)
    rope(104,385,175,471,85,'be412a')
    rope(174,469,354,417-up,52,'e18a56')
    rope(136,466,191,435,39,'f0cb94')
    for i in range(4):rope(337+i*17,395-up,338+i*17,432-up,19,'d98750')
    with at(638+56*sin(toss*pi)+28*sin(toss2*pi),343-160*h-83*h2-up,360*toss+360*toss2):
        ball(0,0,103,42,'c37026');ball(0,-7,101,35,'f2b850')
        for x in [-70,-32,3,39,71]:
            oval(x,-9+8*sin(x),9,6,'ac6429',o=.83)
        if toss>.38:
            for x in [-26,26]:
                ball(x,-9,10,13,'3c2525');oval(x+2,-12,3,3,'ffedcb')
            curve(-12,4,0,16,12,4,'6e301d',4)
            for side in [-1,1]:
                with at(80*side,0,0,side,1):
                    rope(2,0,37,-22-23*jump,9,'df8b3f')
                    ball(37,-22-23*jump,8,9,'e09d40')
    for i in range(30):
        q=toss if t<3.6 else toss2
        oval(627+sin(i*18)*216*sin(q*pi),343-(125+94*cos(i*7))*sin(q*pi),2,3,'fff1c3',o=jump)
    box(0,0,960,540,grain(0),o=.23)


def ember(x,y,t,s=1):
    with at(x,y,sin(t*11)*6,s):
        glow(0,0,143,143,'ffa136',.56)
        P('M-2-43 Q32 7 0 9 Q-18 8-2-43',vgrad(-43,57,'ff9029','fff3a3','fffac4'))
        oval(0,-5,6,14,'fffbe2')

def candle(x,y,t,s=1):
    with at(x,y,0,s):
        box(-18,0,36,99,silk(-18,36,'eca764'),5)
        oval(0,0,18,6,'ffe09e')
        rope(11,1,11,46,6,'ffd695')
        line(0,0,0,-14,'4a2115',3)
        ball(0,92,43,14,'b36d27')
        rope(0,103,0,224,22,'8e4c26')
        for y in [112,134,209]:ball(0,y,20,14,'c4883c')
        ball(0,229,65,14,'ab7137')
        ember(0,-10,t)

def gothic(t):
    stage(t,.075)
    C.drawImage(background('205'),0,0)
    lift=rise(t,1.6,3.9)
    r=random.Random(694)
    for k in range(230):
        x=r.uniform(350,887)
        y=(r.random()*365+t*r.uniform(8,45))%365
        line(x,y,x-1,y+r.uniform(2,19),'d9faff',.8,.42)
        oval(x-1,y+4,1.1,2,'d3f5ff',o=.6)
    for x in [86,153]:
        candle(x,198+59*sin(x),t,.73)
    # Traveller in flocked black with wine velvet cravat
    with at(353,221+sin(t*2)*4,6-4*lift,1.06):
        ball(-48,-50,144,135,'211c26')
        for i in range(9):curl(-57+93*sin(i*.46),-48+109*cos(i*.46),41,'231a22',i*49)
        P('M-51 31 L28 72 L14 155 L-84 136Z',silk(-65,97,'dcab8c'))
        portrait(t,.85,-.91+lift*.39,'dfb398','251a21','9d7958',.34*lift,'gothic',5*lift)
        with at(-14,-104,-13):
            P('M-164 30 Q-174-89-114-86 Q-74-176-11-110 Q100-125 142-15Z',silk(-164,305,'252235'))
            ball(-21,0,172,23,'23202f')
            P('M-160 18 Q-86-60 138-18 Q87-51-6-53 Q-126-50-160 18',grad(-132,0,91,0,'4d1923','9b4144','350f24'))
            chain('M-160 18 Q-86-60 138-18','e3a860',2)
            star(-63,-24,29,'e2af56',.3,8)
            ball(-63,-24,13,13,'942431')
            for i in range(4):
                with at(-85,-28,-63+i*25):ball(0,-31,7,33,'ac7739')
        line(-76,47,-76,84,'ffc78c',1.7)
        ball(-76,88,8,16,'ab2e45')
    P('M80 550 Q86 385 218 334 Q253 288 329 352 Q452 300 470 454 L555 572Z',silk(68,471,'252231'))
    P('M87 547 Q152 419 245 409 Q298 430 394 386 Q314 515 87 547',grad(106,479,313,357,'1d1c28','45384a','181420'))
    chain('M91 539 Q278 506 383 388','c69452',2)
    for i in range(10):
        with at(136+i*21,509-i*4-i*i*.75,35-i*5):
            ball(-6,-5,4,12,'b07c3f');ball(6,4,4,10,'b48041')
    for i in range(3):
        curve(211,329+i*18,342,445+i*31,392,346+i*17,vgrad(322,109,'391321','963a33','4a1726','2b131e'),39)
    ball(355,416,23,24,'c38942');star(355,416,17,'452023',0,8)
    # An automaton raven carries a brass key
    with at(691,334,-7-4*sin(t*2),-1,1):
        P('M-19 3 Q-95 12-208 126 Q-216 138-185 138 L-49 114Z',silk(-214,190,'28314b'))
        ball(-29,32,101,107,'1e293e')
        for i in range(6):
            with at(-33,0,-15-i*7):
                ball(-54+i*4,9*i-5,76-i*5,15,'303750')
        with at(43,-47-11*lift,17-31*lift):
            ball(0,0,66,71,'172437')
            P('M37-14 Q111-9 128 30 L110 26 L42 21Z',vgrad(-14,45,'8991a2','25344c','121526'))
            line(54,12,118,24,'b18159',1)
            ball(19,-13,14,14,'bb824b')
            oval(19,-13,10,11*blink(t,.77,4.11),'17141e')
            oval(23,-16,3,3,'fff1cb')
            with at(101,22,-17+31*lift+9*sin(t*3)):
                oval(0,14,13,17,'e9ae60',5)
                rope(0,30,0,99,10,'d18a43')
                for j in [77,93]:rope(0,j,17,j,7,'ce9042')
                glow(0,62,75,101,'ffbe52',lift*.58)
                star(3,57,20*lift,'fff3bd',t*.7)
    box(519,472,464,83,silk(519,448,'3d221f'),13)
    rope(528,472,967,472,15,'99623c')
    box(0,0,960,540,grain(0),o=.27)
    glow(876,25,400,490,'8cbfff',.18)
    glow(45,278,310,290,'ffaa57',.15)

def theatre(t):
    stage(t,.085,535,349)
    C.drawImage(background('211'),0,0)
    t=int(t*14)/14
    k=rise(t,1.7,2.62)
    out=rise(t,2.09,3.44)
    bounce=sin(max(0,t-3.35)*9)*exp(-max(0,t-3.35)*1.5)
    # Balconies, puppeteer
    candle(876,280,t,.71)
    with at(265+21*sin(t*2),205-17*out+3*sin(t*4),15-16*out,.94):
        curl(-89,-116,83,'642f27',48);curl(-101,-164,47,'884b32',112)
        ball(0,-31,123,135,'633224')
        for i in range(6):curl(-124+i*25,-23-i*19,36,'753e2e',39*i)
        rope(-29,47,-36,149,51,'d68963')
        portrait(t,.85,-.89+out*.94,'e6a47d','683726','586257',out,'theatre',7*k)
        P('M-114-107 Q-109-201 28-164 Q-86-173-114-107','f6b556',6)
        for i in range(4):
            with at(-102,-102,-65+i*25):
                ball(0,-28,9,27,'d59441')
        ball(-103,-102,14,14,'2f8677')
    ball(219,512,151,193,'183f49',.42)
    P('M133 359 Q180 340 246 423 Q283 347 320 351 L279 486 L238 444 L191 483Z',silk(149,171,'29616a'))
    chain('M133 359 L191 483 L238 444 L279 486 L320 351','deac51',2)
    for i in range(3):ball(246,448+i*32,10,10,'cc8b37')
    with at(352,437,-4+2*sin(t*4)):
        rope(-21,-28,117,19,68,'174451')
        rope(98,-8,90,42,21,'e2a045')
        ball(132,21,44,28,'eba172')
        for j in range(3):rope(149,12+j*10,185,2+j*12,13,'f2ae83')
    # Spring-driven brass songbird
    glow(670,466,204,31,'190b15',.94)
    with at(761,323,k*107):
        box(-210,-30,212,40,silk(-210,215,'a42b35'),8)
        box(-210,-5,212,10,silk(-210,215,'d49d53'),2)
    if out>.001:
        y=355-150*out-27*bounce+5*sin(t*4)
        for i in range(8):
            yy=y+55+(327-y-55)*i/8
            oval(659,yy,24,9,'f4b948',4)
        bird(t,657+7*bounce,y,.94,'23969b',sin(24*t)*44*exp(-max(0,t-3.82)*1.6),False)
        glow(655,249,140,191,'ffd579',out*.23)
    box(553,320,211,136,silk(553,211,'a92b37'),9)
    for y in [325,446]:
        rope(551,y,765,y,14,'c6914a')
    for x in (562,753):
        rope(x,323,x,451,9,'d89d48');ball(x,456,15,13,'bc7538')
    ball(658,385,46,46,'ce9043');ball(658,385,39,39,'215261')
    star(658,385,36,'ffcd65',t*1.14,8)
    ball(658,385,10,10,'d68435')
    for i in (-1,1):
        for j in range(4):
            ball(658+71*i,345+j*26,5,5,'f4c060')
    glowdust(t,36)
    box(0,0,960,540,grain(0),o=.22)
    glow(940,90,245,529,'ff9447',.29)
    glow(15,0,303,396,'5697ed',.35)


def astral(t):
    stage(t,.071,532,225)
    box(0,0,960,540,grad(76,0,801,510,'302258','7b4989','b15c97','f1aa9d'))
    glow(782,174,354,358,'ffd7cc',.53)
    r=random.Random(86)
    for j in range(67):
        x,y=r.random()*960,r.random()*540
        if j%4:oval(x,y,1.6,1.6,'fff7cd',o=.4+.32*sin(t*4+j))
        else:glow(x,y,27,27,'ffd5a9',.42)
    drift=rise(t,1.15,5.1)
    ga=.13+.8*drift
    # The evening star keeper's halo and coils
    with at(453,240+4*sin(t*2),4-10*drift,1.43):
        for i in range(4):
            oval(-37,-18,214+i*7,214+i*7,'ffe195',w=2 if i%3 else 4,o=.83)
        for j in range(29):
            a=j*TAU/29+.09*t
            star(-37+224*cos(a),-18+224*sin(a),9+8*(j%3==0),'ffe099',a)
        for i in range(15):
            a=i*TAU/15
            curl(-22+143*sin(a),-12+141*cos(a)+2*sin(t*2+i),41+i%4*6,'793f72',i*31+5*sin(t+i))
        P('M-47 41 L36 66 L42 170 L-61 170Z',silk(-66,119,'ea9c77'))
        portrait(t,ga,.25+.47*drift,'f3a181','793869','9253ba',.27+drift*.6,brow=5*drift)
        for j in range(6):
            curl(-105+33*j,-77-44*sin(j*.53),29,'88447f',36*j)
        with at(-78,53,5*sin(4*t)):
            line(0,0,0,30,'fff1a0',1.6)
            star(0,34,18,'ffe192',.15)
            ball(0,34,5,6,'d06a81')
        # Fan crown
        with at(-18,-119,0):
            for j in range(7):
                with at(0,0,-59+j*20):
                    ball(0,-31,9,26,'e2a244')
                    ball(0,-62,5,5,'fff4bc')
            ball(0,-8,32,31,'d99735')
            ball(0,-8,24,23,'6d2789')
            star(0,-8,20,'ffe290',.2)
    P('M50 556 Q121 411 333 393 Q425 374 549 435 Q628 469 704 555Z',grad(184,411,612,549,'331946','84519a','4a2a70','30183f'))
    for i in range(27):
        x=161+(i*117)%461;y=456+(i*31)%87
        if (x-370)**2<48000+(y-462)*300:
            star(x,y,9+i%5*4,grad(x-15,y-15,x+12,y+12,'b46431','fff19b','db8d45'),i*.6,6 if i%3 else 4)
    chain('M88 540 Q181 389 351 414 Q507 425 570 500','ffe098',4)
    for i in range(13):
        with at(345+i*15,403+10*sin(i*.4)+i*2,-42+i*4):
            ball(0,0,13,29,'ffe6bc')
    ball(501,466,37,39,'d79d45');ball(501,466,28,30,'922982')
    # White winter ermine over her left shoulder
    with at(246,374+3*sin(t*3),-9-9*drift):
        ball(-54,63,121,84,'f5dfca',.21)
        for x in [-76,53]:
            ball(x,-45,35,33,'f7d9be',.32)
            ball(x,-45,23,22,'e5a396')
        ball(0,0,97,76,'ffebcb',.38)
        for x in [-20,59]:
            k=blink(t,1.46,4.78)
            ball(x,-8,22,25*k,'d18d33')
            oval(x+6,-9,11,20*k,'301528')
            oval(x+10,-16,5,5*k,'fff9e8')
        ball(23,27,37,24,'fff5db')
        ball(31,14,13,9,'a45250')
        curve(28,27,38,29,45,27,'7d463e',2)
        for side in [-1,1]:
            for j in range(4):curve(29+side*16,j*6+22,22+side*66,17+j*8,side*111,j*15+10,'fff3d1',1.2,.9)
        fibers(0,0,97,76,172,14)
    for x in [187,309]:
        glow(x,473,70,38,'2b102f',.92)
        for i in [-1,0,1]:ball(x+i*20,454,20,27+7*(i==0),'ffeecc',.28)
    # A small star emerges and swims up the sightline
    x,y=680+142*drift,336-225*drift+13*sin(4*t)
    for j in range(12):
        glow(x-5*j,y+7*j,36-j*2,36-j*2,'ffda73',.55-.045*j)
    glow(x,y,114,114,'ffe598',.9)
    star(x,y,47+6*sin(t*6),'ffce52',t*1.3,5)
    star(x,y,33+5*sin(t*6),'fffad5',t*1.3,5)
    glowdust(t,38)
    glow(946,75,518,510,'ffbc8c',.19)
    box(0,0,960,540,grain(0),o=.13)

@lru_cache(1)
def cloudbank():
    global C
    save=C
    s=sk.Surface(1100,540);C=s.getCanvas()
    box(0,0,1100,540,vgrad(0,540,'38599d','659cdb','ffc2ae','ffeadd'))
    r=random.Random(20)
    for i in range(84):
        x=r.random()*1100
        y=r.uniform(257,477)-100*cos(x*.007)
        w=r.uniform(25,100)
        oval(x,y,w,w,rad(x+w*.32,y-w*.84,w*1.84,'fff9de','ffddda','d3b9cc','b0adce'))
        glow(x,y+w*.68,w*1.62,w*1.6,'d4c4db',.64)
    glow(714,340,688,239,'ffdec9',.63)
    im=s.makeImageSnapshot()
    C=save;return im

def toy(t):
    stage(t,.066)
    C.drawImage(cloudbank(),-18*t,0)
    wake=rise(t,2.3,3.9)
    glance=rise(t,1,2)
    # Tiny vinyl figure on a cloud
    glow(484,491,380,73,'483260',.64)
    ball(423,390,145,122,'323151')
    ball(416,324,141,79,'26213c')
    ball(419,319,119,54,'100e1b')
    for x in [369,429]:
        rope(x,350,x-4,410,7,'f6d8c6')
        ball(x-4,410,6,10,'eda741')
    for i in [-1,1]:
        x=478+i*57
        rope(x-10,458,x+39,382,75,'e69271')
        rope(x+39,382,x+73,457,74,'e59b76')
        rope(x+60,427,x+73,463,79,'f9dbc4')
        ball(x+89,468,66,44,'27233c')
        ball(x+130,475,36,31,'ffd695')
        rope(x+44,493,x+156,493,23,'f8d1a4')
        for j in range(3):rope(x+69+j*13,433+j*3,x+82+j*13,450+j*3,6,'ffe8cd')
    rope(307,375,336,435,81,'393350')
    rope(336,435,462,386,76,'32304b')
    ball(468,387,33,30,'ed9973')
    for j in range(3):rope(458+j*12,396,471+j*12,383,11,'f8ab88')
    star(350,428,22,'ffca72',.22,5)
    with at(420,181-3*wake+5*sin(t*2),7-15*wake):
        ball(-22,-1,190,135,'201e37')
        for i in range(9):
            with at(-153+i*37,18,-13+3*i):ball(-38,35,35,72,'282139')
        for x in [-150,159]:
            ball(x,59,36,40,'e18265')
        ball(16,23,147,114,'f4a881')
        for x in [-22,105]:
            glow(x,74,51,32,'eb6450',.71)
            with at(x,47,-8 if x<0 else 11,1,blink(t,1.23,4.4)):
                d='M-47-9 Q3-14 44-9 Q12 45-47-9Z'
                P(d,vgrad(-11,34,'8c6161','fff8e8','ffead5'))
                C.save();C.clipPath(path(d),True)
                ball(9+glance*11,3-10*wake,19,24,'716577')
                oval(16+glance*11,-5-10*wake,4,4,'fff4ce')
                C.restore()
                curve(-45,-10,0,-15,42,-9,'251726',4)
        ball(48,75,7,5,'e58e6d')
        curve(35,101,45,96+12*wake,55,100,'973f40',3)
        P('M-148 45 Q-194-42-133-100 Q-54-177 54-135 Q154-119 178 31 Q68 18-1 26 Q-108 17-148 45',rad(94,-114,252,'645469','32273d','181724'))
        for j in range(31):
            x=-141+j*10
            curve((x+58)*.44,-128+(j%4)*4,x-14,-67,x+4,19+7*cos(j*.47),'b496a1',1.2,.19)
        for j in range(5):
            curve(42,-117,-27+j*5,-196,-97+j*9,-115,'4c3547',1.6,.59)
        P('M-185 33 Q-207-168-3-154 Q178-157 188 33','e5a45e',21)
        P('M-185 33 Q-207-168-3-154 Q178-157 188 33','ffe7ab',7)
        with at(-163,28,-8):
            ball(0,0,51,69,'edaa48')
            ball(-10,0,39,49,'ffce7e')
            star(-12,-2,27,'fff3cc',-.22,5)
        ball(181,30,24,54,'f5b950')
    # Sleepy storm cloud drifts in, then turns sunny
    cx=837-108*glance;cy=177+14*sin(t*3)-34*wake
    with at(cx,cy):
        with at(21+39*wake,21-86*wake,0,.72+.28*wake):
            for i in range(9):
                with at(0,0,i*40+t*13):rope(0,-55,0,-72,8,'ffc14e')
            ball(0,0,46,46,'ffc943')
        for x,y,w in [(-41,0,38),(0,-23,47),(50,2,32),(0,14,37)]:
            ball(x,y,w,w*.85,mix('9395b9','fff7e1',wake))
        for x in [-19,19]:oval(x,4,5,7,'42304d')
        curve(-9,19,0,8+wake*22,9,19,'5d3845',3)
        if wake<.97:
            for i in range(7):
                yy=53+(t*145+i*18)%128
                line(-50+i*16,yy,-56+i*16,yy+16,'79d5ff',5,1-wake)
    for i in range(17):
        x=61*i
        y=554+22*sin(i*1.29+t*.4)
        oval(x,y,96,62,vgrad(y-62,75,'fff7e6','ffcfc4','d6bad0'))
    glowdust(t,20)


@lru_cache(1)
def harbor():
    global C
    save=C
    s=sk.Surface(960,540);C=s.getCanvas()
    r=random.Random(331)
    box(0,0,960,540,vgrad(0,450,'18295e','415595','ae7893','ffb17c'))
    for j in range(163):
        x,y=r.random()*960,r.random()*200
        oval(x,y,1,1,'fff4d8',o=r.random()*.84)
    for x in range(-30,960,34):
        y=r.randint(236,302)
        c=r.choice(['3b3862','1b305c','38467a','554467'])
        box(x,y,33,111,c)
        if r.random()<.46:line(x+17,y,x+17,y-15,c,3)
        for i in range(6):
            for j in range(3):
                if r.random()<.76:box(x+4+9*j,y+6+13*i,5,7,r.choice(['ffb779','fce5a1','7992c9']),1,.83)
    box(0,0,960,540,grain(0),o=.16)
    box(0,331,960,215,vgrad(331,215,'27346a','724f81','4a3a5b'))
    for i in range(440):
        x,y=r.uniform(0,960),r.uniform(335,488)
        line(x,y,x+r.uniform(6,28),y,'ffc47c',r.uniform(.5,3),.56)
    for x in range(0,960,41):
        glow(x,331,31,32,'ffb55f',.62);oval(x,331,3,4,'fff4b0')
    for x in [64,897]:
        rope(x,106,x,538,16,'1b2237')
        with at(x,98):
            P('M-36-18 L36-18 L24 43 L-24 43Z',vgrad(-18,60,'ff9023','fff6ad','fda444'))
            P('M-47-17 L0-49 L47-17Z',silk(-45,92,'2e2734'))
            rope(-23,43,23,43,8,'372531')
            for side in [-1,1]:line(side*15,-17,side*10,44,'67402c',3)
            glow(0,15,134,134,'ffad42',.81)
    for x in range(0,960,74):rope(x,438,x,569,9,'18233b')
    rope(-23,437,988,437,19,'202134')
    im=s.makeImageSnapshot()
    C=save;return im

def festival(t):
    stage(t,.08,482,274)
    C.drawImage(harbor(),0,0)
    # Lights on the far bank
    with at(474,157,4*t):
        for i in range(16):
            with at(0,0,22.5*i):
                line(0,0,0,-91,'fde4ab',1.1,.79)
                glow(0,-91,16,16,'ffb654',.95)
                oval(0,-91,4,4,'ffe8b0')
        oval(0,0,91,91,'ffc881',2)
        oval(0,0,84,84,'ffd887',1)
    for x in (425,473,520):
        line(474,157,x,299,'2e2854',4)
    cheer=rise(t,2.13,3.71)
    near=rise(t,.45,2.57)
    # A pause on the bridge
    with at(246+55*near,229+9*near+4*sin(t*3),8+3*near):
        P('M-58 9 L28 30 L25 135 L-88 131Z',silk(-85,115,'cf735a'))
        P('M-211 369 L-191 213 Q-185 120-76 94 L25 111 Q97 128 116 371Z',silk(-193,297,'355070'))
        P('M-68 119 L50 121 L89 321Z',grad(-40,102,83,231,'ab6953','fff0ce','e9aa80'))
        P('M-123 148 L-90 86 L84 321 L-67 183 L-48 157Z',silk(-120,190,'47668a'))
        chain('M-117 146 L-93 94 L79 317','f0b774',2)
        for j in range(2):ball(28+j*35,275+j*42,9,9,'c69661')
        # Long narrow face, sculpted brow and cheek
        P('M-97-31 Q-99-108 6-115 Q93-108 94-54 L96-23 Q87-14 118 19 Q125 32 95 32 Q91 92 58 102 Q-44 92-75 24Z',rad(83,-12,177,'ffd2a3','e99676','b75646','5b2631'))
        ball(-70,14,27,30,'d8775a')
        curve(-79,21,-83,-2,-55,8,'ac4233',7)
        glow(43,23,45,35,'ec6f46',.65)
        for i in range(10):curl(-20-89*cos(i*.27),-70-65*sin(i*.27),35+5*cos(i),'38252c',i*63)
        P('M-99-36 Q-93-130-17-134 Q59-173 89-80 Q47-34 9-39 Q28-47 28-64 Q-12-34-54-36 L-57 8 Q-79-18-99-36',rad(52,-136,127,'754239','38252c','1e1724'))
        eye(49,-14,26,17,.87,-.27,blink(t,.91,4.12),'412d33',False)
        P('M9-34 Q31-52 66-41 Q72-30 59-33 Q28-37 9-34','34212a')
        P('M83-12 L88 33 L113 27Z',grad(87,0,116,0,'ae4a3c','ffc888'))
        curve(85,29,99,34,113,27,'8c3b32',2.4)
        for i in range(33):
            x=3.78*i-41
            line(x,58+i,x+1,61+i,'723231',1.1,.6)
        curve(41,44-4*cheer,55,65+4*cheer,88,50,'753135',3+6*cheer)
        if cheer>0:curve(45,43,59,62,86,49,'fff3de',5*cheer)
    # Ribbon scarf, hair caught in the breeze
    with at(711-52*near,259+3*sin(t*3+.89),-6-5*near,-.91,.91):
        for i in range(11):
            curl(-68-98*sin(i*.31),-23+113*cos(i*.31)+5*sin(t*3+i),52+7*sin(i),'713329',i*54+12*sin(t*4))
        rope(-21,58,-29,154,66,'df8261')
        portrait(t,.85,.51,'f7ad88','74362e','62726d',.35+.65*cheer,brow=5*cheer)
        P('M-192 358 Q-185 177-120 133 Q-78 91 22 112 Q100 147 116 370Z',silk(-182,294,'e6aa76'))
        for j in range(3):
            curve(-113,94+25*j,-41,196+24*j,56,105+20*j,vgrad(75,149,'6e1429','f4543b','bc2929','651026'),46)
        with at(-81,137,8*sin(t*4)):
            P('M0-27 Q-142 63-313-75 L-289 15 Q-134 112 10 24Z',vgrad(-45,101,'e4492d','9a1e21','df3529','702126'))
            for j in range(10):line(-303+j*2,-47+8*j,-334+j*2,-60+7*j,'ffc188',4)
        for j in range(3):ball(32,234+j*37,10,10,'6d4530')
        ball(-75,52,12,17,'e8bb62')
    # Two sparklers meet
    for side in [-1,1]:
        x=480+side*(102-92*near);y=326+31*(1-near)
        with at(x,y,-side*28):
            rope(0,92,0,4,4,'7b5844')
            ball(0,119,25,34,'e4906c')
            for i in range(4):rope(-14,95+i*12,13,97+i*12,14,'f2a47e')
            rope(0,161,0,296,64,'394e74' if side<0 else 'e5a277')
        glow(x,y,82+51*cheer,82+51*cheer,'ffb642',.88)
        r=random.Random(side+89)
        for j in range(24):
            u=(t*r.uniform(1.4,3)+j*.231)%1
            a=j*2.39996
            w=(34+66*cheer)*u
            line(x+w*cos(a),y+w*sin(a)+18*u*u,x+w*.7*cos(a),y+w*.7*sin(a)+8*u*u,'fff1b8',2.5,1-u)
        star(x,y,19,'fffde8',t,7)
    glowdust(t,57)
    glow(947,178,338,490,'ffae5a',.27)
    glow(18,137,312,467,'f69252',.26)


def lotus(x,y,s,c,t):
    with at(x,y,0,s):
        glow(0,0,87,70,'fff6bc',.85)
        for i in range(7):
            with at(0,0,(i-3)*(13+9*t)):
                P('M0 0 Q-19-13 0-49 Q19-13 0 0',grad(-11,-30,14,-7,c,'fffef5','fff7ce',c))
        ball(0,0,11,6,'cda86b')
        star(0,-19,17,'ffffdc',.25)

def dancer(t,j,x,y,s,f,hair):
    wave=t*3+j*1.22
    lift=rise(t,.68+j*.23,2.61+j*.17)
    send=rise(t,2.66+j*.13,4.89+j*.15)
    foot=sin(wave)
    with at(x,y+2*cos(wave*2),0,s):
        for d in [-1,1]:
            with at(17*d,-48+6*d*foot,9*d-6*foot,1,1+d*.18*foot):
                rope(0,-30,0,34,27,'f6ece0')
                ball(d*3,39,14,11,mix(f,'f5edae',.25))
        with at(0,-355+4*sin(wave),2*sin(wave*.5)):
            a,b,_,e,d,q=tones(f)
            # Flowing silk train
            for side in [-1,1]:
                with at(0,76,-side*5+4*sin(wave),side,1):
                    P('M31-26 Q132 94 117 195 Q104 180 75 242 Q16 127 31-26',silk(27,98,f),o=.65)
                    P('M48 5 Q82 74 117 195 Q138 130 48 5',silk(56,58,'f7f9ff'),o=.61)
            # Rigid pleats and vaporous outer skirt
            for idx in [-3,3,-2,2,-1,1,0]:
                with at(6*idx,103,-idx*4.5+2*sin(wave+.56*idx)):
                    depth=230-5*abs(idx)+7*cos(wave*.8+idx)
                    c='fbf8f6' if idx==0 else (f if idx%2 else b)
                    p=sk.Path().moveTo(-13,0).quadTo(-12,131,-31,depth).quadTo(4,depth-9,32,depth).quadTo(24,124,12,0).close()
                    P(p,silk(-31,63,c));P(p,'fffef9',1,.72)
            ball(0,69,54,57,f)
            P('M-52 38 L-9 23 L43 49 L29 113 L-28 113Z',silk(-54,93,f))
            P('M-27 23 L-9 13 L38 97 L15 103Z',silk(-27,61,b))
            P('M27 22 L44 37 L-29 112 L-42 109Z',silk(-42,80,'eceaf5'))
            box(-41,103,82,13,silk(-41,82,f),4)
            line(-37,104,39,104,'ffdf8a',2)
            with at(33,110,5*sin(wave*1.1)):
                line(0,0,0,61,'b59060',1.6)
                ball(0,37,5,8,'e2a151')
                ball(0,64,6,16,'f7e6c8')
            # Buns, veils and hairpins
            ball(0,-10,36,45,hair)
            if j in (1,4):
                for k in [-1,1]:
                    ball(30*k,-22,19,18,hair);star(33*k,-23,12,'fdd899',.23,5)
                    line(37*k,-17,39*k,21,'edcb79');ball(39*k,21,4,7,'fadf93')
            else:
                ball(0,-51,18,21,hair);rope(-14,-41,14,-41,7,'f2c46f')
            ball(0,-2,26,33,'f8d3bc')
            P('M-31-7 Q-34-46-5-44 Q35-43 30-2 Q6-8 1-27 Q-3-13-31-7Z',rad(12,-38,52,b,hair,mix(hair,'271930',.51)))
            for k in [-1,1]:
                with at(11*k,-1,0,k,1):
                    oval(0,0,6,2.8,'fff5ed')
                    oval(-1,0,3,3.6*blink(t,1+j*.15,4+j*.13),'382943')
                    curve(-6,1,0,-3,7,-2,'45304a',1.6)
                    glow(2,6,9,6,'ec816a',.44)
            curve(-5,14,0,16,5,14,'be715f',1.7)
            if j in (0,3): # structured bamboo hats
                P('M-69-18 Q-45-41 0-60 Q48-43 69-18Z',silk(-69,138,f))
                oval(0,-18,69,5,'ffeac3',2)
                for m in range(-4,5):line(0,-58,m*14,-19,'ffefcc',1,.61)
            elif j==2:
                for m in range(7):
                    with at(0,-28,(m-3)*20):
                        line(0,0,0,-39,'fee5a0',2)
                        star(0,-39,6,'fff3b8')
                ball(0,-28,5,8,'a8cfdb')
            # Elbow-folded sleeves rotate about the shoulder
            for k in [-1,1]:
                with at(k*37,47,k*(19+17*lift+5*sin(wave)) ,k,1):
                    P('M-20-7 Q18-35 48 34 Q78 127 93 165 Q34 198-19 131 Q13 98-20-7',silk(-16,104,b),o=.9)
                    P('M-4 51 Q30 107 91 161 Q44 180-5 153Z',silk(-5,95,f),o=.75)
                    chain('M0 133 Q47 177 91 161','fff4ce',1.7)
                    for m in range(4):star(19+m*11,129+8*m,6,'fff8e0',m,5)
            for k in [-1,1]:
                yy=114-47*lift
                with at(45*k,94,-k*degrees(atan2(yy-94,39)),k,1):
                    rope(-34,0,0,0,25,b);ball(-41,0,12,6,'f7d5be')
            lotus(58*sin(send*pi),101-55*lift-send*(113+10*sin(j)),.58+.12*lift,f,lift)
            if send>0:glow(0,-21,58,130,'fffbdc',send*.5)

def spirits(t):
    global C
    stage(t,.038)
    box(0,0,960,540,vgrad(0,540,'b3c6e0','d6d8ed','f4f7ff','b1c3da'))
    glow(496,202,367,388,'fffcf1',.9)
    oval(482,194,161,161,'fff9df',o=.33)
    oval(482,194,169,169,'fffdea',2,.69)
    cast=[(114,438,.92,'647c9a','272d45'),(292,460,.81,'80b4ac','363446'),(480,468,1.01,'a5badf','bdcfe3'),(667,458,.93,'ce8276','332c3b'),(849,440,.86,'9789b7','4d425a')]
    for x,y,s,f,h in cast:glow(x,y,126,13,'666985',.43)
    # Mirror the actual dancers onto polished stone.
    back=C
    sheet=sk.Surface(960,495);C=sheet.getCanvas()
    C.clear(0)
    for j in [0,4,1,3,2]:
        dancer(t,j,*cast[j])
    im=sheet.makeImageSnapshot()
    C=back
    for x,y,s,f,h in cast:
        with at(0,2*y-6,0,1,-1):
            C.clipRect(sk.Rect.MakeXYWH(x-92,0,185,y))
            C.drawImage(im,0,0,sk.SamplingOptions(sk.FilterMode.kLinear),sk.Paint(Alphaf=.23))
    C.drawImage(im,0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
    for i in range(5):
        line(0,484+i*11,960,484+i*11,'f4fcff',.9,.66)
    glowdust(t,77,34,'fff9d7')
    glow(898,44,470,433,'fff9f2',.3)

_FILMS={'102':felt,'103':clay,'110':spirits,'204':festival,'205':gothic,'208':toy,'211':theatre,'219':astral}

def draw(c,key,t):
    global C
    C=c
    c.save()
    try:
        _FILMS[key](t)
    finally:
        c.restore()
        C=None
