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
            oval(u,v,14,17,'251326',1.1,.72)
            curve(u-11,v+8,u,v+23,u+11,v+7,'ffdaa0',2,.57)
            oval(u,v-1,9,13,'1d1120')
            curve(u-10,v-9,u,v-14,u+10,v-8,'eef8ff',2.6,.34)
            oval(u+5,v-8,4,4,'fffdf8');oval(u-4,v+5,2,2,'fff3e9',o=.68)
            C.restore()
        with at(0,0,0,1,blink):
            P('M-35 3 Q-14-33 12-19 Q25-11 30 5 Q9-28-13-10 Q-30 11-35 3','321623')
            P('M-25 10 Q0 24 23 10','933b38',1.6,.54)
            if lashed:
                for i in range(6):
                    curve(-24+i*4,-5-i*2,-28+i*4,-5-i*2,-33+i*4,-11-i*2,'391623',1.6)
        curve(-32,3,-1,8,28,1,'3a1c26',4,1-rise(blink,.12,.75))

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
        if smile>.36:
            with at(0,-1,0,1,rise(smile,.36,.92)):
                P('M-17-5 Q4 2 17-5 Q6 12-17-5','692333')
                P('M-17-5 Q4 2 17-5 Q6 6-17-5','fff3dd')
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
                y=112+36*sin(x)
                line(x,0,x,y,'d7984f')
                ball(x,y-15,3,4,'dfbe7d')
                star(x,y,r.uniform(10,18),grad(x-7,y-11,x+7,y+15,'c28851','ffe6a6','a96831'),.35,5)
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
    with at(x,y,0,-size,size):
        tuck=rise(t,3.6,4.1) if wool else 0
        if wool:
            with at(-7,-16,flap+33):
                for j in range(3):
                    rope(-17,0,-71+7*j,-13+11*j,17,'93302c')
        for k in [-1,1]:
            toe=k*22-19*tuck
            rope(k*14,28,toe,63-6*tuck,7,'a55429')
            rope(toe,63-6*tuck,toe+19,63-7*tuck,7,'be722c')
            curve(toe+8,62-6*tuck,toe+17,57-7*tuck,toe+22,65-6*tuck,'ffbf67',2.6)
        with at(-42,14,12*sin(5*t)):
            rope(-45,-27,0,6,16,f);rope(-42,-3,0,7,14,f)
        ball(0,6,58,50,f,.88 if wool else 0)
        ball(25,14,32,35,'ffd99a',.67 if wool else 0)
        if wool:
            chain('M7 41 Q35 66 54 27','fff1d6',2.6)
        else:
            oval(25,14,32,35,'fee683',1.5)
            star(26,27,12,'af672b',.16,6)
            ball(26,27,6,6,'45a396')
        ball(20,-35,45,42,f,.9 if wool else 0)
        with at(58,-31):
            chirp=max(0,sin(8*t))**2
            P('M-5-11 L32 0 L-5 3Z',vgrad(-11,14,'fee18b','ee932f','a65e28'))
            with at(0,0,19*chirp):
                P('M-5 0 L26 1 L-5 10Z',vgrad(0,10,'77321a','ffb437','803b20'))
        ball(36,-42,10,11,'2a191f');oval(39,-47,3.8,4,'fff6e4')
        glow(28,-23,18,11,'fc8059',.6 if wool else .18)
        curve(2,-70,35,-89,57,-54,'fff4b6',1.6,.68)
        glow(-31,14,59,41,'36172b',.72)
        with at(-5,-6,flap):
            for j in range(3):
                with at(-14,j*6,-8+j*8):
                    ball(-42,1,41-j*5,12,mix(f,'581e2b' if wool else '11365b',.42),.84 if wool else 0)
                    curve(-79+j*5,1,-62,-13,-28,-6,'ffa87d' if wool else 'f7da8b',1.8)
            ball(-34,7,44,21,mix(f,'2d2345',.31),.8 if wool else 0)
            for j in range(4):
                curve(-61+14*j,0,-57+14*j,19,-46+14*j,5,'ffdb98',2)
            if wool:
                chain('M-73 2 Q-52 42-1 15','f5ca8a',1.8)
                fibers(-37,7,45,22,42,7)
            else:
                oval(-34,7,44,21,'f7c672',2.3)
                curve(-65,-5,-36,-18,-12,-8,'d9ffee',3,.78)
                ball(-7,7,8,8,'c6893d')
                ball(-7,7,4,4,'95e1d0')
                curve(-57,14,-50,19,-33,19,'78f2e8',2.5,.72)
        if wool:
            fibers(0,6,58,50,96,8);fibers(20,-35,45,42,80,7)
            for j in range(3):
                curve(7*j,-70,-18+7*j,-84,-6+7*j,-92,'e64427',5)
        else:
            for x in [-13,0,13]:
                rope(x,-68,x-4,-98+abs(x),6,'a2632b')
                ball(x-4,-98+abs(x),7,7,'ffcb55')

def felt(t):
    stage(t,.068)
    C.drawImage(background('102'),0,0)
    t=int(t*12)/12
    r=random.Random(6)
    C.save()
    C.clipRect(sk.Rect.MakeXYWH(35,0,890,461))
    for k in range(110):
        x,y=r.uniform(0,950),r.uniform(0,580)
        oval(x+12*cos(t*2+x),(y+t*(27+k))%580-20,2+k%4,2+k%4,'fff8e2',o=.72)
    C.restore()

    breath=sin(t*3)
    leap=rise(t,1.83,2.91);fly=rise(t,3.48,4.86)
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
            with at(x+7+2*fly,1+(9-11*fly)*k,0,1,k):
                ball(0,0,11,14,'2a171c')
                oval(3,-6,3,3,'ffffff')
                oval(-4,3,1.5,1.5,'ffd699')
            curve(x-20,1,x,7,x+20,1,'3c222a',4,1-k)
            curve(x-16,-33-8*a,x+2,-44-9*a,x+12,-29-9*a,'64251a',6)
        ball(45,25,15,11,'de7653',.5)
        curve(25,53,46,62+12*fly,57,53,'652526',4)
        if a>.2:ball(42,57,9,11*a,'6d2e29')
        ball(-96,46,24,24,'f5b525',.78)
        fibers(-96,46,25,25)
        # A sewn-on rosette, with thread crossing the centre button.
        with at(-107,-43,-7+5*breath):
            for n in range(6):
                with at(0,0,60*n):
                    ball(0,-17,10,17,'ffda77',1)
                    curve(-2,-13,1,-21,0,-27,'fff1b6',2.5)
            ball(0,0,13,13,'277879',.35)
            for sign in [-1,1]:line(-5,5*sign,5,-5*sign,'ffeaba',2.5)
    with at(203,342,14+4*breath):
        rope(0,0,0,81,44,'d98924')
        for j in range(8):
            curve(-19,12+j*9,0,18+j*9,19,12+j*9,'ffe088',3)
        for j in range(7):
            x=-17+j*6
            rope(x,86,x+3*sin(t*3+j*.35),106+5*cos(j*3),5,'f3b73f')
    for y in [310+2*breath,343+2*breath]:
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
    # One broken edge defines both halves. The cap lands on its flat rim.
    edge='M-57 0 L-38-16 L-21 1 L-6-12 L11 1 L28-18 L42-6 L58 0'
    rock=(1-leap)*sin(10*t)*(4+7*rise(t,.65,1.9))
    with at(566,356,rock):
        ball(0,4,57,23,'97846f')
    if leap:
        bx=566+19*leap+114*fly
        by=395-77*leap-139*fly-48*a-27*sin(pi*fly)+6*sin(t*5)*fly
        by+=12*exp(-((t-3.5)/.16)**2)+5*sin(t*14+.6)*fly
        flap=13*sin(t*9)*leap+(65*sin(t*14)-9)*rise(t,3.42,3.87)
        with at(0,0):
            C.clipRect(sk.Rect.MakeXYWH(0,0,960,390))
            bird(t,bx,by,.49+.47*leap,'c9352e',flap)
    with at(566,356,rock):
        shape=edge+' Q54 66 0 66 Q-55 66-57 0Z'
        P(shape,rad(36,0,97,'fffdeb','e3ccac','897168'))
        P(shape,grain(1),o=.6)
        for j in range(6):oval(-34+12*j,12+6*sin(j*5),3,4,'bb9078')
        P(edge,'fffce6',3,rise(t,1.22,1.77))
    u=max(0,min(1,(t-1.83)/1.37))
    rebound=sin(pi*rise(t,3.2,3.62))
    capX=566+186*(1-(1-u)**2.5)+21*rise(t,3.2,3.64)
    capY=356+110*u-730*u*(1-u)-17*rebound
    glow(capX,465,96,14,'3b1d29',.76*rise(capY,337,466))
    with at(capX,capY,rock+360*rise(u,.02,1)+12*rebound):
        top=edge+' C54-111-56-114-57 0Z'
        if not leap:
            face='M-57 0 Q-55 66 0 66 Q54 66 58 0 C54-111-56-114-57 0Z'
            P(face,rad(31,-42,119,'fffbe6','faedd7','dfc5ac','70525a'))
            P(face,grain(1),o=.48)
            for j in range(6):oval(-34+12*j,12+6*sin(j*5),3,4,'bb9078')
        else:
            P(top,rad(26,-61,90,'fffbe6','faedd7','dfc5ac','70525a'))
            with at(0,-3):P(edge,'fffce9',3)
        if leap:P(top,grain(1),o=.62)
        P(edge,'95725a',2.6,rise(t,1.22,1.77))
        for x,y in [(-24,-20),(3,-59),(11,-27),(-33,-39),(37,-42)]:
            oval(x,y,4,5,'ba8965',o=.68)
    for j in range(3):
        curve(455,383+j*15,560,441+j*13,675,383+j*15,'985129',19)
        for i in range(13):
            with at(459+i*17,383+30*sin(i*pi/12)+j*15,21-i*4+(-1)**j*23):
                ball(0,0,16,10,'ca8841',1)
                curve(-11,0,-4,-8,12,-1,'ffcf88',1.7,.63)
                curve(-10,4,-3,-3,9,4,'652c19',1.3,.45)
    with at(342,467,-5-breath):
        ball(0,0,135,62,'146468',1)
        chain('M-121-10 Q-110 56 106 22','ffda8c',3)
        ball(115,-6,31,55,'df9d22',1)
        ball(157,-12,49,39,'dd895a',1)
        for j in range(4):
            y=-31+13*j
            rope(153,y,196+8*sin(j)-j*2,y-7,15,'ea9c71')
        rope(141,-20,169,-42,21,'e59869')
        fibers(113,-6,31,55,43)
    for x in [51,892]:
        for i in range(7):
            with at(x,510,i*39):
                ball(0,-62,17,54,'2f6350',.6)
                line(0,-28,0,-108,'cca262',2)
        for i in range(6):ball(x+35*sin(i*4),501+25*cos(i*4),18,18,'cc3524',1)

def clay(t):
    stage(t,.044)
    C.drawImage(background('103'),0,0)
    t=int(t*12)/12
    first=t<3.72
    u=max(0,min(1,(t-(1.16 if first else 3.92))/(2.34 if first else 1.42)))
    jump=4*u*(1-u)
    flip=rise(u,.03,.91)
    stretch=1 if first else .63
    jump*=stretch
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
            with at(x+14,-33+(12-jump*17)*eyeopen,0,1,eyeopen):
                ball(0,0,13,16,'291b20')
                oval(2,-4,4,4,'fff9dc')
            curve(x-28,-32,x,-28,x+28,-32,'6f3825',5,1-eyeopen)
            rope(x-22,-75-9*jump,x+15,-79-7*jump,15,'4b2a23')
        oval(49,68,27,11+17*jump,'3f171d')
        oval(50,73+14*jump,13,5,'ed7b66')
        for side in (-1,1):
            with at(57,32,side*6*sin(t*8)*jump,side,1):
                P('M-8 1 Q9-13 33-3 Q72 16 78-26 Q99 26 54 27 Q20 34-8 1',vgrad(-22,54,'855340','452726','160f18'))
                for j in range(3):
                    curve(17,5*j,68,25+6*j,77,-9+8*j,'db9d62',1.7,.47)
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
    for x in [170,274]:
        ball(x,356,13,13,'985125')
        for dx in [-4,4]:oval(x+dx,356,2,2,'422531')
    pocket='M172 455 Q217 463 268 451 L263 513 Q223 542 180 516Z'
    with at(231,465,15):
        rope(0,0,0,-72,13,'a95f39')
        ball(0,-78,16,22,'c0723b')
        oval(0,-78,10,15,'84411a')
        curve(0,-62,13,-68,8,-84,'ffcf77',1.8)
    P(pocket,grad(166,471,258,480,'9f521e','f7bb4a','d88029'))
    chain(pocket,'ffe593',2.5)
    for j in range(4):
        curve(201,480+4*j,221,473+4*j,239,484+4*j,'ab632d',1.4,.67)
    # Free hand tracks the toss
    with at(314,341,-7-20*jump,.78):
        rope(-24,0,142,32,45,'da8854')
        rope(-31,-3,50,13,72,'cc472e')
        rope(42,-15,29,42,31,'ffdeb4')
        with at(146,32,-24*jump+13*sin(t*13)*rise(t,2.47,2.78)*(1-rise(t,3.24,3.5))):
            for i in range(4):
                rope(-1,11*i-17,46+15*sin(i),-41+i*22,15,'e08a55')
            ball(0,0,36,28,'df8650')
            rope(-9,-12,10,-45,17,'eb9558')
    # One transform for handle, rivets, grip and rim, with recoil at each catch.
    tilt=8*exp(-((t-.89)/.27)**2)-6*exp(-((t-1.2)/.15)**2)
    tilt-=5*exp(-((t-4.0)/.12)**2)
    for start in [3.5,5.34]:
        v=max(0,t-start)
        tilt+=8*sin(13*v)*exp(-5*v)
    surface=388+4*tilt
    rope(104,385,175,471,85,'be412a')
    rope(174,469,354,403,52,'e18a56')
    rope(136,466,191,435,39,'f0cb94')
    with at(627,surface,tilt):
        rope(-285,17,-66,2,24,'713f29')
        rope(-196,10,-107,4,22,'96522e')
        for i in range(4):rope(-276+i*16,-3-i,-278+i*16,31-i,19,'d98750')
        rope(-261,4,-240,-7,18,'efa163')
        ball(0,1,156,33,'50312b');oval(0,-11,151,24,'281a1c')
        oval(0,-11,149,24,'d5ad84',4)
        glow(0,-8,134,29,'040516',1-jump)
        oval(0,-10,116,17,'bd7652',1.4,.67)
        glow(30*jump,-6,122-47*jump,18,'000007',.98-.69*jump)
        for x in [-132,-118]:ball(x,-8,4,4,'ad917c')
        curve(-107,19,0,43,116,17,'ce8362',3,.68)
    # Foreshorten the pancake around its horizontal axis, exposing the reverse.
    turn=cos(pi*flip*(1 if first else 2))
    y=surface-45-(190 if first else 211)*jump-4*tilt*min(1,jump*6)
    squash=sum(exp(-((t-z)/.09)**2) for z in (3.5,5.34))
    with at(627+58*jump,y+7*squash,tilt*(1-jump)-8*jump,1+.07*squash,1-.18*squash):
        ball(0,0,104,13+31*abs(turn),'ad5426')
        ball(0,-4,103,10+30*abs(turn),'ed9838')
        with at(0,-5,0,1,abs(turn)+.06):
            ball(0,0,102,37,'f6bd5c')
            oval(0,0,96,33,'ae5128',3,.67)
            curve(-74,-17,-39,-39,34,-28,'fff29d',2,.77)
            for i in range(23):
                x=sin(i*17)*84
                oval(x,cos(i*11)*(22-.09*abs(x)),2+i%5,2+i%3,'a25022',o=.57)
            if (first and turn<0) or (not first and turn>0):
                for x in [-26,26]:
                    wink=blink(t,3.08) if x<0 else 1
                    ball(x,-5,10,13*wink,'3c2525')
                    oval(x+2,-5-5*wink,3,3*wink,'ffedcb')
                    curve(x-8,-4,x,-11,x+8,-4,'532523',3,1-wink)
                    glow(x*1.65,8,15,9,'f65234',.86)
                curve(-12,6,0,19,12,6,'6e301d',4)
                # A folded pat of butter on the reverse catches up with the turn.
                with at(48,-25-4*sin(t*14)*jump,8*sin(t*9)):
                    oval(0,5,24,9,'b15b21',o=.72)
                    box(-19,-13,38,19,'dd8f23',5)
                    box(-19,-17,38,17,vgrad(-17,16,'fffbd0','ffde62'),5)
                    line(-12,-13,7,-13,'fffdec',3)
                for side in [-1,1]:
                    with at(81*side,2,0,side,1):
                        wave=sin(14*t)*24 if side<0 else 0
                        rope(3,1,30,-14,10,'df8b3f')
                        with at(30,-14,16+wave):
                            rope(0,0,5,-26,9,'df8b3f')
                            ball(5,-28,10,11,'efa845')
                            for j in (-1,0,1):
                                rope(5+j*6,-33,5+j*10,-39-5*(j==0),6,'ffbc56')
    with at(627,surface,tilt):
        P('M-151-10 C-151 22 151 22 151-10 L151-4 C124 45-120 45-151-4Z',vgrad(10,25,'784131','312129','754531'))
        P('M-151-10 C-151 22 151 22 151-10','ffd8ac',3)
        curve(-107,19,0,43,116,17,'ce8362',3,.68)
    for i in range(16):
        q=(u+i*.016)%1
        oval(627+sin(i*18)*161*q,357-(87+40*cos(i*7))*4*q*(1-q),2,3,'fff1c3',o=jump)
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
    lift=rise(t,1.86,3.54)
    ring=max(0,t-2.18)
    swing=22*sin(5.6*ring)*exp(-.91*ring)
    gleam=exp(-((t-4.22)/.21)**2)
    r=random.Random(694)
    C.save()
    for left,right in ((350,497),(512,837),(852,887)):
        with at(left,0):
            C.clipRect(sk.Rect.MakeWH(right-left,376))
            for j in range(5):
                x=(right-left)*(.1+j*.2)
                y=(j*124+67*t+sin(3*t+j)*6)%395
                line(x,y-37,x-2,y,'bae8ff',1,.43)
                oval(x-2,y,2.4,5,'4a7195')
                curve(x-3,y-2,x-6,y+6,x,y+3,'e5ffff',1.3)
    C.restore()
    for k in range(230):
        x=r.uniform(350,887)
        y=(r.random()*365+t*r.uniform(8,45))%365
        if 496<x<514 or 836<x<854:continue
        line(x,y,x-1,y+r.uniform(2,19),'d9faff',.8,.42)
        oval(x-1,y+4,1.1,2,'d3f5ff',o=.6)
    for x in [86,153]:
        candle(x,198+59*sin(x),t,.73)
    # Traveller in flocked black with wine velvet cravat
    with at(353,221+sin(t*2)*4,6-4*lift,1.06):
        ball(-48,-50,144,135,'211c26')
        for i in range(9):curl(-57+93*sin(i*.46),-48+109*cos(i*.46),41,'231a22',i*49)
        P('M-51 31 L28 72 L14 155 L-84 136Z',silk(-65,97,'dcab8c'))
        portrait(t,.85,-.96+lift*.65,'dfb398','251a21','9d7958',.43*lift,'gothic',5*lift)
        curve(100,-21,94,-5,103,16,'ccf4ff',2.5,.78)
        oval(9,16,7,1.9,'fff1dc',o=.65)
        glow(-59,37,129,97,'ff9a4f',.24+.05*sin(t*9))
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
    ball(355,416,9,9,'af2539');oval(359,412,3,2,'ffe1a6')
    for j in range(2):
        curve(213,376,239,491-29*j,355,416,'e6ba75',1.9)
        ball(213,376,9,9,'bf7b35')
    # An automaton raven carries a brass key
    glow(723,466,159,17,'150e1a',.94)
    rope(528,472,967,472,15,'99623c')
    for x in [678,733]:
        rope(x+4,413,x,462,12,'845e4d')
        for j in range(3):
            curve(x,458,x-18+j*13,455,x-25+j*14,472,'241b29',7)
            curve(x,456,x-18+j*13,454,x-25+j*14,468,'d48b53',2.5)
    with at(691,309,-7-2*sin(t*2),-1,1):
        P('M-19 3 Q-95 12-208 126 Q-216 138-185 138 L-49 114Z',silk(-214,190,'28314b'))
        ball(-29,32,101,107,'1e293e')
        spread=sin(pi*lift)+.18*sin(8*ring)*exp(-ring)
        with at(-52,13,31*spread):
            for i in range(6):
                with at(0,0,7-i*(11+2*spread)):
                    blade='M8-4 Q-34-35-133 0 Q-111 22-40 18 Q-2 16 8-4Z'
                    P(blade,vgrad(-14,34,'6998aa','374662','1b2139','101728'))
                    P(blade,'8cc7e3',1.2,.66)
                    curve(-123,0,-55,9,1,-2,'c2eaff',1.5,.7)
                    for j in range(4):
                        x=-111+j*13
                        line(x,2,x+14,9+j,'9ec8da',1,.52)
        ball(-52,13,18,18,'ba7f44');ball(-52,13,13,13,'182538')
        star(-52,13,12,'efc37c',lift,8)
        for j in range(5):
            curve(-44+14*j,45,-37+14*j,57,-30+14*j,42,'8caccb',1.6,.54)
        with at(43,-47-11*lift,17-31*lift):
            ball(0,0,66,71,'172437')
            P('M37-14 Q111-9 128 30 L110 26 L42 21Z',vgrad(-14,45,'8991a2','25344c','121526'))
            line(54,12,118,24,'b18159',1)
            ball(19,-13,14,14,'bb824b')
            oval(19,-13,10,11*blink(t,.77,4.11),'17141e')
            oval(23,-16,3,3,'fff1cb')
            curve(-48,-47,-12,-89,37,-58,'a5d9ff',2,.58)
            with at(103,19,-24+31*lift+swing-2*sin(t*2)):
                for n in (-1,1):
                    oval(n*12,14,7,10,'e09f5c',3)
                oval(0,14,13,17,'e9ae60',5)
                curve(-11,6,-5,-5,6,0,'fff4b5',2.2)
                ball(0,17,6,6,'378691')
                rope(0,30,0,99,10,'d18a43')
                for j in [77,93]:rope(0,j,17,j,7,'ce9042')
                glow(0,62,75,101,'ffbe52',lift*.58)
                for q in [33,40,67]:
                    rope(-7,q,7,q,5,'f8c56d')
                line(3,46,3,62,'fff3cf',1.5)
                glow(15,78,57,57,'ffe482',gleam)
                star(15,78,26*gleam,'fff3bd',t*.7)
            # The tip occludes the upper arc of the moving key bow.
            P('M64 6 Q111 4 128 30 Q116 18 84 18Z',vgrad(6,22,'6b7a91','243148','0d172b'))
            curve(78,9,110,10,125,26,'d1e6fb',1.3)
    box(519,472,464,83,silk(519,448,'3d221f'),13)
    for x in (555,904):
        box(x-15,478,30,63,silk(x-15,30,'ab6a42'),4)
        for y in [488,519]:ball(x,y,5,5,'c47a30')
    box(670,479,69,62,silk(670,69,'bb803e'),12)
    ball(705,499,9,9,'241323')
    P('M703 502 L697 519 L712 519 L707 502Z','27131d')
    box(0,0,960,540,grain(0),o=.27)
    glow(876,25,400,490,'8cbfff',.18)
    glow(45,278,310,290,'ffaa57',.15)

def theatre(t):
    stage(t,.085,535,349)
    C.drawImage(background('211'),0,0)
    t=int(t*14)/14
    turns=sum(rise(t,b,b+.3) for b in [.26,.86,1.46])
    press=min(1,1.34*sin(pi*turns)**2)
    k=rise(t,1.76,2.63)
    out=rise(t,2.42,3.28)
    dt=max(0,t-3.28)
    bounce=sin(dt*9)*exp(-dt*1.69)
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
    # At full depression the index pad ends at the button's near edge.
    with at(344+16*press-19*k,409,-10+16*k):
        rope(-21,-28,117,19,68,'174451')
        rope(98,-8,90,42,21,'e2a045')
        ball(132,21,44,28,'eba172')
        for j in range(3):rope(149,12+j*10,181-j*10,10+j*13,13,'f2ae83')
        rope(123,10,147,-8,19,'ebb080')
        curve(101,1,98,23,93,37,'ffe2a6',2)
        oval(177,8,5,3,'ffcea7',o=.84)
        for j in range(3):line(84-j,-10+j*17,81-j,1+j*17,'ffdb92',2)
        ball(81,20,7,7,'c39559')
        ball(81,20,4,4,'57b5ae')
    # Spring-driven brass songbird
    glow(670,466,204,31,'190b15',.94)
    box(555,313,205,16,'341627',7)
    with at(761,323,k*107):
        box(-210,-30,212,40,silk(-210,215,'a42b35'),8)
        box(-210,-5,212,10,silk(-210,215,'d49d53'),2)
        box(-195,-24,183,14,silk(-195,183,'831936'),4)
        for j in range(5):star(-170+j*34,-17,6,'ffdb84',.2,5)
    # The platform under the toes travels with the top coil.
    if out>.001:
        C.save()
        C.clipRect(sk.Rect.MakeXYWH(0,0,960,324))
        y=439-236*out-30*bounce
        base=y+62
        if base<329:
            # Trace a single wire and alternate the front and rear of each turn.
            pitch=(326-base)/6
            for i in reversed(range(6)):
                yy=base+i*pitch
                curve(634,yy,658,yy-13,682,yy+.5*pitch,'6f3820',6)
                curve(634,yy,658,yy-13,682,yy+.5*pitch,'c78338',3.8)
                curve(682,yy+.5*pitch,658,yy+pitch+13,634,yy+pitch,'733822',6)
                curve(682,yy+.5*pitch,658,yy+pitch+13,634,yy+pitch,'f9c359',4)
                curve(670,yy+.83*pitch+5,661,yy+.91*pitch+7,650,yy+pitch+5,'fff6bb',1.6)
            rope(611,base,695,base,9,'d8903f')
            rope(627,base+5,681,base+5,6,'cb8c40')
            for side in (-1,1):ball(653+44*side,base,6,6,'f8cc76')
        bird(t,657,y,.94,'23969b',sin(21*t)*50*exp(-max(0,t-3.75)*1.8),False)
        glow(655,249,140,191,'ffd579',out*.23)
        C.restore()
    box(553,320,211,136,silk(553,211,'a92b37'),9)
    for side in (-1,1):
        with at(658,385,0,side,1):
            for sign in (-1,1):
                with at(0,0,0,1,sign):
                    P('M35 47 Q67 47 79 33 C101 9 68 3 74 20 Q77 28 81 21','ffda8e',2.1)
                    P('M47 45 Q60 24 65 28 Q64 43 47 45Z','da9152')
                    ball(80,21,4,5,'4ba9aa')
    for y in [325,446]:
        rope(551,y,765,y,14,'c6914a')
    for x in (562,753):
        rope(x,323,x,451,9,'d89d48');ball(x,456,15,13,'bc7538')
    ball(658,385,46,46,'ce9043');ball(658,385,39,39,'215261')
    rope(546+9*press,388,562,388,13,'e6b451')
    ball(546+9*press,388,8,17,'c7873c')
    ball(761,324,11,11,'b8783c')
    ball(761,324,5,5,'733628')
    with at(658,385,turns*100):
        for j in range(12):
            with at(0,0,j*30):box(-2,-40,4,7,'ffdf93',1)
        star(0,0,32,'ffcd65',.12,8)
        ball(0,-25,6,6,'f1f2cf')
    for j in range(3):
        lit=turns>j+.5
        ball(640+18*j,437,7,7,'b68139')
        ball(640+18*j,437,5,5,'ffdb6a' if lit else '5a1b26')
        if lit:
            glow(640+18*j,437,18,17,'ffba36',.65)
            oval(641+18*j,435,2,2,'fffde0')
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
    def orbit(q):
        u=rise(q,1.48,4.89)
        return 711+95*u-22*sin(pi*u),345-240*u+12*sin(q*3)
    drift=rise(t,1.64,5.1)
    ga=.5+.43*drift
    sniff=rise(t,1.02,3.17)
    reach=rise(t,1.64,2.69)-rise(t,2.97,4.1)
    # The evening star keeper's halo and coils
    with at(453,247+4*sin(t*2),4-10*drift,1.24):
        for i in range(4):
            oval(-37,-18,214+i*7,214+i*7,'ffe195',w=2 if i%3 else 4,o=.83)
        for j in range(29):
            a=j*TAU/29+.09*t
            star(-37+224*cos(a),-18+224*sin(a),9+8*(j%3==0),'ffe099',a)
        for i in range(15):
            a=i*TAU/15
            curl(-22+143*sin(a),-12+141*cos(a)+2*sin(t*2+i),41+i%4*6,'793f72',i*31+5*sin(t+i))
        P('M-47 41 L36 66 L42 170 L-61 170Z',silk(-66,119,'ea9c77'))
        portrait(t,ga,-.65+1.37*drift,'f3a181','793869','9253ba',.27+drift*.6,brow=5*drift)
        for j in range(6):
            curl(-105+33*j,-77-44*sin(j*.53),29,'88447f',36*j)
        glow(86,36-69*drift,79,95,'ffcf73',.28+.17*reach)
        with at(-78,53,4*sin(4*t)+9*sin(6*(t-.15))*reach):
            line(0,0,0,30,'fff1a0',1.6)
            star(0,34,18,'ffe192',.15)
            ball(0,34,5,6,'d06a81')
            ball(0,54,4,7,'fff1bd')
        # Fan crown
        with at(-18,-119,0):
            for j in range(7):
                with at(0,0,-59+j*20):
                    ball(0,-31,9,26,'e2a244')
                    oval(0,-34,4,13,'ac5788')
                    line(1,-45,1,-31,'ffdda8',1.5)
                    ball(0,-62,5,5,'fff4bc')
            ball(0,-8,32,31,'d99735')
            ball(0,-8,24,23,'6d2789')
            for i in range(10):
                with at(0,-8,i*36):
                    P('M0 0 L-7-21 L7-21Z',grad(-5,0,6,-19,'501753',mix('70205d','ffadde',.45+.42*cos(i*1.25-4*drift))))
                    ball(0,-27,3,3,'ffe194')
            star(0,-8,17,'ffe290',.2)
            curve(-19,-16,-9,-33,9,-27,'ffeadf',2)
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
    for j in range(2):
        curve(532,466+10*j,611,523+14*j,634,505+21*j,'ffcf81',2)
        ball(634,505+21*j,5,5,'e9ba64')
    for j in range(14):
        a=j*TAU/14
        ball(501+33*sin(a),466+35*cos(a),4,4,'ffe79e')
    # White winter ermine over her left shoulder
    star(501,466,21,'e889a5',t*.22,6)
    star(504,457,11,'fff4b8',-.12)
    # The ermine leans out of its haunches. The shoulders and planted paw stay fixed.
    glow(221,469,168,89,'2d1037',.9)
    ball(189,441,113,78,'f5dfca',.32)
    fibers(189,441,113,78,135,9)
    ball(251,432,75,61,'ffebd0',.32)
    with at(246+8*sniff+13*reach,374+3*sin(t*3)-16*reach,-7-13*sniff):
        for x in [-76,53]:
            twitch=sin(24*t)*exp(-((t-(1.75 if x<0 else 1.61))/.26)**2)
            with at(x*.86,-29,twitch*21):
                ball(.14*x,-16,35,33,'f7d9be',.32)
                ball(.14*x,-16,23,22,'e5a396')
                curve(.14*x-16,-16,.14*x-5,-45,.14*x+16,-25,'fff2ca',2.5)
        ball(0,0,97,76,'ffebcb',.38)
        for x in [-20,59]:
            k=blink(t,1.46,4.78)
            ball(x,-8,22,25*k,'d18d33')
            oval(x+7,-8-(1+4*sniff)*k,11,18*k,'301528')
            oval(x+10,-8-(8+4*sniff)*k,5,5*k,'fff9e8')
            star(x+13,-8-4*sniff*k,4*k,'ffe495',t)
            curve(x-20,-8,x,-4,x+20,-8,'784335',3,1-k)
            glow(x,22,33,18,'f5948b',.42)
        for a in (-1,1):
            ball(21+14*a,25,24,19,'fff5db')
        curve(18,30,27,39,32,23,'ac514c',2)
        ball(31,14,13,9,'a45250')
        oval(35,10,4,2,'ffd9bb')
        curve(28,27,38,29,45,27,'7d463e',2)
        for side in [-1,1]:
            for j in range(4):curve(29+side*16,j*6+22,22+side*66,17+j*8,side*111,j*15+10,'fff3d1',1.2,.9)
        fibers(0,0,97,76,172,14)
    for side in [-1,1]:
        x=248+61*side
        h=reach if side==1 else 0
        glow(x,473,70,38,'2b102f',.92-.72*h)
        with at(x,455,-3*h):
            if h:
                # Use two tapered segments with the elbow below the wrist.
                arm=sk.Path().moveTo(-19,-22).quadTo(24*h,25*h,97*h,-61*h).lineTo(79*h,-94*h).quadTo(24*h,-28*h,-29,-48).close()
                P(arm,grad(21,-49,51,0,'fff0d2','edcba8','987262'),o=rise(h,0,.24))
                P(arm,grain(1),o=.22*rise(h,0,.24))
                fibers(43*h,-34*h,28*h,24*h,22,6)
            with at(90*h,-76*h,145*h):
                ball(0,-4,36,29,'f9dec3')
                oval(0,-11,14,11,'d6877d',o=h)
                oval(2,-13,10,6,'ffb8a7',o=h)
                for i in [-1,0,1]:
                    ball(i*19,3,15,19+5*(i==0),'ffeecc',.28)
                    oval(i*19,9,7,8,'ec9886',o=h)
                    oval(i*19+1,6,4,3,'ffd5bc',o=h)
    x,y=orbit(t)
    for j in range(12):
        tx,ty=orbit(t-j*.045)
        glow(tx,ty,33-j,33-j,'ffda73',.38-.029*j)
        star(tx+12*sin(j),ty+13*cos(j),6-j*.47,'ffefb4',t)
    glow(x,y,114,114,'ffe598',.82)
    star(x,y,47+6*sin(t*6),'ffce52',t*1.3,5)
    with at(x,y,degrees(t*1.3),1+.12*sin(t*6)):
        for i in range(5):
            with at(0,0,i*72):
                P('M0 0 L-10-14 L0-47 L10-14Z',grad(-9,-18,10,-18,'e88532','fff9b3','ffba45'))
                P('M0 0 L0-47 L10-14Z','fffce6',o=.64)
        star(0,0,16,'fffce1',0,5)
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
    glow(484,495,380,73,'483260',.64)
    glow(418,489,186,25,'31263e',.78)
    tap=0
    for beat in [3.26,3.86,4.46,5.06,5.66]:
        tap+=exp(-((t-beat)/.15)**2)
    glow(717,124,298,252,'ffdb9d',.39*wake)
    ball(423,390,145,122,'323151')
    ball(416,324,141,79,'26213c')
    ball(419,319,119,54,'100e1b')
    for x in [369,429]:
        rope(x,350,x-4,410,7,'f6d8c6')
        ball(x-4,410,6,10,'eda741')
    # Far sneaker clears the tucked near knee. The toe rocks around the heel.
    for i in [1,-1]:
        x=457+i*52
        heel=x+69
        glow(heel,494,49,15,'482b44',.74)
        glow(heel+65,494,64,13,'482b44',.73-.51*(tap if i==1 else 0))
        rope(x-15,458,x+38,373,62,'e69271')
        rope(x+38,373,heel,453,60,'e59b76')
        rope(heel-10,421,heel,455,60,'f9dbc4')
        # Plant the heel at the end of the welt, not in the centre of the shoe.
        with at(heel-38,484,-12*tap if i==1 else 0):
            ball(47,-24,58,37,'27233c')
            ball(89,-18,33,24,'ffd695')
            curve(72,-34,98,-45,112,-25,'fff9ca',3.4)
            P('M1-46 Q35-38 42-12 L3-6Z',vgrad(-46,41,'6c5271','372c4f'))
            for j in range(3):
                rope(33+j*13,-54+j*3,44+j*13,-34+j*3,6,'ffe8cd')
                ball(44+j*13,-34+j*3,3,3,'f6b147')
            rope(0,0,114,0,20,'f8d1a4')
            line(-3,1,116,1,'be795f',2)
            for j in range(10):line(5+j*11,4,7+j*11,9,'bc715b',2,.75)
            star(16,-26,13,'ffc872',.2,5)
    rope(307,375,336,435,81,'393350')
    rope(336,435,462,386,76,'32304b')
    ball(468,387,33,30,'ed9973')
    for j in range(3):rope(458+j*12,396,471+j*12,383,11,'f8ab88')
    rope(451,382,470,372,14,'f1a17d')
    with at(428,402,-21):
        rope(0,-28,0,28,26,'37334f')
        for i in range(-3,4):
            line(i*3,-25,i*3,25,'89788b',1,.7)
    with at(351,427,-18):
        ball(0,0,28,26,'252340')
        oval(0,0,24,22,'b7a1b0',1.4)
        star(0,0,20,'ffca72',.22,5)
    with at(420,192-3*wake+5*sin(t*2)+4*tap,7-15*wake+2*tap):
        wire=sk.Path().moveTo(-163,66).cubicTo(-181,159,-65,230,-50,145)
        P(wire,'201d34',8)
        P(wire,'fab855',4)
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
                ball(6+glance*11,3-6*wake,19,24,'716577')
                oval(7+glance*11,2-6*wake,10,15,'282134')
                oval(12+glance*11,-4-2*wake,4,4,'fff4ce')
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
        for j in range(4):
            with at(-176+j*6,-48-10*j,22):
                rope(-8,0,8,0,4,'9e5e44')
        with at(-163,28,-8):
            ball(0,0,51,69,'edaa48')
            ball(-10,0,39,49,'ffce7e')
            star(-12,-2,27+3*tap,'fff3cc',-.22,5)
            oval(-10,0,36,46,'ffe9c1',1.8)
            for j in range(13):
                a=j*TAU/13
                oval(-10+42*cos(a),54*sin(a),1.8,2.2,'87523c')
                if tap:
                    oval(-10+42*cos(a),54*sin(a),2.5,3,'fffde1',o=tap**(1+j*.17))
            for j in range(5):
                h=(3+14*tap)*(.5+.4*cos((j-2)*1.8))
                line(-24+j*7,30-h,-24+j*7,30,'94522f',3)
            glow(-10,0,61,65,'ffcc47',.64*tap)
        ball(181,30,24,54,'f5b950')
        glow(176,24,117,143,'ffc464',.41*wake)
        curve(155,-76,187,-38,187,5,'fff0b2',4,.83*wake)
    # Sleepy storm cloud drifts in, then turns sunny
    cx=837-108*glance;cy=181+12*sin(t*3)-19*wake
    with at(cx,cy):
        with at(6+62*wake,-6-44*wake,0,.08+.92*wake):
            glow(0,0,157,157,'ffe57e',.82*wake)
            for i in range(9):
                with at(0,0,i*40+t*13):rope(0,-55,0,-72,8,'ffc14e')
            ball(0,0,46,46,'ffc943')
            curve(-6,-38,21,-46,36,-19,'fff2ac',3,.82)
        cloud='M-51 31 C-93 19-87-31-47-36 C-31-82 33-82 44-33 C91-36 100 26 59 32 Q8 51-51 31Z'
        P(cloud,rad(14,-42,94,mix('c8bace','fffeea',wake),mix('888cb8','ffecce',wake),mix('46476d','ba8f99',wake)))
        P(cloud,'fff1d8',1.8,.36+.5*wake)
        P('M-46-19 C-41-63 18-86 40-31 Q20-45 1-33 Q-21-24-46-19','fffce8',o=.25+.43*wake)
        curve(-70,-13,-62,-28,-46,-28,'fff4df',3,.87)
        for x in [-19,19]:
            k=blink(t,2.33,4.46)
            oval(x,4,5,7*k,'42304d')
            oval(x+1,4-3*k,1.8,2*k,'fff2ed')
            curve(x-6,4,x,8,x+6,4,'42304d',2,1-k)
            glow(x*1.58,15,15,10,'ff9389',.7*wake)
        curve(-9,19,0,8+wake*22,9,19,'5d3845',3)
        if wake<.97:
            for i in range(7):
                yy=42+(t*145+i*18)%128
                with at(-44+i*16-yy*.13,yy,17,1-wake):
                    P('M0-7 Q-11 9 0 10 Q10 10 0-7',vgrad(-5,16,'b6f5ff','5dafe7','478fc9'))
                    oval(1,4,1.5,3,'e5fcff')
    for i in range(17):
        x=61*i
        y=565+13*sin(i*1.29+t*.4)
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
                with at(0,-91,-22.5*i-4*t+4*sin(1.5*t+i)):
                    line(-7,6,0,-1,'524064',1.4)
                    line(7,6,0,-1,'524064',1.4)
                    box(-8,5,16,13,'733d56',4)
                    box(-6,7,12,6,'ffdf83',2)
                    line(0,6,0,14,'83403b',1)
        oval(0,0,91,91,'ffc881',2)
        oval(0,0,84,84,'ffd887',1)
        oval(0,0,31,31,'fedfaa',2)
    for x in (425,473,520):
        line(474,157,x,299,'2e2854',4)
    ball(474,157,11,11,'b5795c')
    star(474,157,8,'fff3b3',t*.22,6)
    cheer=rise(t,2.58,3.63)
    flash=exp(-((t-2.76)/.36)**2)*rise(t,2.57,2.73)
    part=rise(t,3.08,5.35)
    for k in range(13):
        y=344+k*6
        x=472+21*sin(t*2.7+k*3.2)
        line(x-25,y,x+27+15*cos(k+t),y,'ffe394',2,.34+.22*sin(k+t*3))
    near=rise(t,.45,2.57)
    # A pause on the bridge
    with at(246+55*near,229+9*near+4*sin(t*3),8+3*near):
        P('M-58 9 L28 30 L25 135 L-88 131Z',silk(-85,115,'cf735a'))
        P('M-211 369 L-191 213 Q-185 120-76 94 L25 111 Q97 128 116 371Z',silk(-193,297,'355070'))
        P('M-68 119 L50 121 L89 321Z',grad(-40,102,83,231,'ab6953','fff0ce','e9aa80'))
        P('M-123 148 L-90 86 L84 321 L-67 183 L-48 157Z',silk(-120,190,'47668a'))
        chain('M-117 146 L-93 94 L79 317','f0b774',2)
        P('M-74 106 L-20 116 L-33 143Z',grad(-73,106,-20,139,'5f729e','b4d0dc'))
        P('M-21 115 L21 117 L34 148Z',silk(-18,53,'6689a1'))
        ball(-63,175,12,12,'b47947')
        star(-63,175,10,'fff4b7',.3,6)
        for j in range(2):ball(28+j*35,275+j*42,9,9,'c69661')
        # Long narrow face, sculpted brow and cheek
        P('M-97-31 Q-99-108 6-115 Q93-108 94-54 L96-23 Q87-14 118 19 Q125 32 95 32 Q91 92 58 102 Q-44 92-75 24Z',rad(83,-12,177,'ffd2a3','e99676','b75646','5b2631'))
        ball(-70,14,27,30,'d8775a')
        curve(-79,21,-83,-2,-55,8,'ac4233',7)
        glow(43,23,45,35,'ec6f46',.65)
        for i in range(10):curl(-20-89*cos(i*.27),-70-65*sin(i*.27),35+5*cos(i),'38252c',i*63)
        P('M-99-36 Q-93-130-17-134 Q59-173 89-80 Q47-34 9-39 Q28-47 28-64 Q-12-34-54-36 L-57 8 Q-79-18-99-36',rad(52,-136,127,'754239','38252c','1e1724'))
        eye(49,-14,26,17,.87,-.79+.8*cheer,blink(t,.91,4.12),'412d33',False)
        glow(87,35,89,78,'ffbd6f',.16+.47*flash)
        curve(84,62,74,104,53,101,'ffe1a1',2,.4+.5*flash)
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
        smile=rise(t,2.81,3.96)
        portrait(t,.88,-.73+1.26*smile,'f7ad88','74362e','62726d',.3+.7*smile,brow=5*smile)
        glow(86,34,90,79,'ffbf73',.17+.42*flash)
        P('M-192 358 Q-185 177-120 133 Q-78 91 22 112 Q100 147 116 370Z',silk(-182,294,'e6aa76'))
        for j in range(3):
            curve(-113,94+25*j,-41,196+24*j,56,105+20*j,vgrad(75,149,'6e1429','f4543b','bc2929','651026'),46)
        for j in range(3):
            curve(-105,106+22*j,-42,196+22*j,50,119+19*j,'ffb274',1.6,.77)
        with at(-81,137,6*sin(t*4)+9*part):
            P('M0-27 Q-142 63-313-75 L-289 15 Q-134 112 10 24Z',vgrad(-45,101,'e4492d','9a1e21','df3529','702126'))
            chain('M-11-2 Q-121 51-308-59','ffa36b',2)
            P('M-23 19 Q-142 80-286-4','ff8c52',2,.75)
            for j in range(10):line(-303+j*2,-47+8*j,-334+j*2,-60+7*j,'ffc188',4)
        for j in range(3):ball(32,234+j*37,10,10,'6d4530')
        ball(-75,52,12,17,'e8bb62')
        with at(-76,62,12+16*sin(t*4-.4)):
            line(0,0,0,24,'ffdb87',2.1)
            ball(0,25,7,11,'b74431')
            oval(2,19,2,3,'fff9dd')
    # Two sparklers meet
    def tip(side,sec):
        gap=1-rise(sec,.45,2.57)
        apart=rise(sec,3.08,5.35)
        return 480+side*(102*gap+46*apart),323+40*gap+23*apart
    for side in [-1,1]:
        x,y=tip(side,t)
        with at(x,y,-side*28):
            rope(0,119,0,3,5,'7b5844')
            ball(0,119,25,34,'e4906c')
            for i in range(4):rope(-14,95+i*12,13,97+i*12,14,'f2a47e')
            rope(13*side,123,-6*side,100,16,'f7b58c')
            rope(0,161,0,296,64,'394e74' if side<0 else 'e5a277')
            rope(-22,143,22,143,15,'ffdab0')
            rope(-25,156,25,156,7,'976249' if side>0 else '202f51')
            ball(18*side,173,5,5,'c5833f')
        glow(x,y,82+51*cheer,82+51*cheer,'ffb642',.88)
        r=random.Random(side+89)
        for j in range(24):
            speed=r.uniform(1.4,3)
            u=(t*speed+j*.231)%1
            ox,oy=tip(side,t-u/speed)
            a=j*2.39996
            w=(34+66*cheer)*u
            line(ox+w*cos(a),oy+w*sin(a)+18*u*u,ox+w*.7*cos(a),oy+w*.7*sin(a)+8*u*u,'fff1b8',2.5,1-u)
        star(x,y,19,'fffde8',t,7)
    # The initial burst belongs to the contact point even as the rods draw apart.
    if 2.56<t<4.08:
        r=random.Random(220)
        for j in range(54):
            q=(t-2.57-r.uniform(0,.09))/r.uniform(.68,1.41)
            a=j*2.4
            vx=r.uniform(96,179)*cos(a)
            vy=r.uniform(110,226)*sin(a)-68
            if not 0<q<1:continue
            def mote(u):return 480+vx*u,323+vy*u+181*u*u
            x,y=mote(q)
            line(*mote(max(0,q-.12)),x,y,'ffcb74',2.4,1-q)
            glow(x,y,10,10,'ffa845',1-q)
            oval(x,y,2,2,'fff1bf',o=1-q)
    glowdust(t,27)
    glow(947,178,338,490,'ffae5a',.27)
    glow(18,137,312,467,'f69252',.26)


def lotus(x,y,s,c,t):
    with at(x,y,0,s):
        glow(0,-10,84,72,'fff6bc',.73)
        for i in (-1,1):
            with at(0,-3,i*(30+41*t)):
                P('M0 0 Q-22-19 0-46 Q15-14 0 0',vgrad(-46,46,c,'fff3b4','d78b52'))
        for i in range(7):
            with at(0,0,(i-3)*(13+9*t)):
                petal='M0 0 Q-19-13 0-45 Q19-13 0 0'
                P(petal,grad(-8,-39,7,-9,mix(c,'ad534a',.22),'fffef5','fff7ce',c))
                P(petal,'b77943',1.4,.85)
                curve(0,-4,2,-19,0,-41,'fffbdf',1.4)
                ball(0,-45,2.8,3,'f8cf77')
        for i in [-1,0,1]:
            with at(0,-2,46*i):
                P('M0 0 Q-17-6 0-26 Q17-6 0 0',vgrad(-26,26,'fff8cd',c,'c0875e'))
                curve(0,-2,4,-11,0,-22,'ffffdf',2)
        ball(0,0,11,6,'cda86b')
        star(0,-22,14,'ffffdc',.25)

def dancer(t,j,x,y,s,f,hair):
    wave=t*3+j*1.22
    lift=rise(t,.68+j*.23,2.61+j*.17)
    send=rise(t,2.66+j*.13,4.89+j*.15)
    foot=sin(wave)*.76*(1-rise(t,4.51,5.81))
    with at(x,y,0,s):
        for d in [-1,1]:
            step=21*max(0,d*foot)
            footX=d*(18+5*max(0,d*foot))
            glow(footX,0,30,6,'414164',.54-.02*step)
            rope(13*d,-80,footX,-11-step,21,'f6ece0')
            with at(footX,-8-step,d*step*.58):
                ball(d*4,-1,18,10,mix(f,'f5edae',.25))
                curve(-12,4,1,9,14,4,'705476',2)
                rope(-9,-11,9,-9,3,'fff3c7')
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
                    curve(-29,depth-10,1,depth-19,30,depth-10,'d9a261',2)
                    curve(-29,depth-15,1,depth-24,30,depth-15,'fff4cb',1.5)
                    with at(0,depth-28,0,.85):
                        for m in (-1,0,1):
                            with at(0,0,42*m):
                                P('M0 0 Q-9-10 0-26 Q9-10 0 0Z',grad(0,-28,0,0,'fff9e5','ddac63'),o=.84)
                        ball(0,1,4,5,'fddc92')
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
                with at(11*k,-1,0,k,blink(t,1+j*.15,4+j*.13)):
                    oval(0,0,6,2.8,'fff5ed')
                    oval(-1,-1.4*send,3,3.6,'382943')
                    oval(-.6,-1.4*send-1,1.1,1.1,'fffce3')
                    curve(-6,1,0,-3,7,-2,'45304a',1.6)
                    glow(2,6,9,6,'ec816a',.44)
            curve(-5,14,0,16,5,14,'be715f',1.7)
            if j in (0,3): # structured bamboo hats
                P('M-69-18 Q-45-41 0-60 Q48-43 69-18Z',silk(-69,138,f))
                oval(0,-18,69,5,'ffeac3',2)
                for m in range(-4,5):line(0,-58,m*14,-19,'ffefcc',1,.61)
                for side in (-1,1):
                    with at(56*side,-16,5*sin(wave-.7)):
                        line(0,0,0,36,'e3ba79',1.5)
                        ball(0,20,3,3,'fffeda')
                        ball(0,39,4,9,f)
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
                    P('M6 38 Q45 102 78 157 Q28 117 6 38',grad(15,31,25,163,'00ffffff','e4fff6cd','4cffffff'))
            # Double gold piping and a jade clasp follow the cuff.
            for k in [-1,1]:
                with at(k*36,48,k*(19+17*lift+5*sin(wave)),k,1):
                    P('M0 142 Q47 185 91 170','f7d492',1.8,.93)
                    ball(45,163,5,6,mix(f,'5e927b',.48))
            # Palms carry the base up together, then unfold as the lantern drifts away.
            base=105-46*lift
            for k in [-1,1]:
                with at(0,0,0,k,1):
                    tx=16+24*send
                    ty=base+4+13*send
                    rope(44,58,51,96,26,b)
                    rope(51,96,tx,ty,22,b)
                    rope(tx+3,ty-8,tx-3,ty+9,7,'e7c08b')
                    with at(tx-8,ty,-8+25*send):
                        ball(0,0,11,5,'f7c7a9')
                        rope(-1,-2,-7,-6,4,'f6d6bf')
            # Stay outside each face and hat, then travel in above the crown.
            side=-1 if j<2 else 1
            def trail(u):
                extent=112 if j in (0,3) else 85
                return side*extent*(rise(u,0,.23)-rise(u,.86,1)),base-154*u
            arc,level=trail(send)
            for q in range(5):
                u=max(0,send-.025*q)
                if 0<u<1:
                    star(*trail(u),5-q*.78,'fff6c3',t)
            lotus(arc,level,.65+.14*lift,f,lift)
            glow(arc,level,58,84,'fffbdc',.16+.14*send)

def spirits(t):
    global C
    stage(t,.038)
    box(0,0,960,540,vgrad(0,540,'b3c6e0','d6d8ed','f4f7ff','b1c3da'))
    glow(496,202,367,388,'fffcf1',.9)
    oval(482,194,161,161,'fff9df',o=.33)
    oval(482,194,169,169,'fffdea',2,.69)
    # Cloud-scroll balustrades recede behind the white stone dais.
    for side in (-1,1):
        with at(482,194,0,side,1):
            P('M167 11 Q337-1 492-126 L492 192 L0 192Z',vgrad(-68,248,'76fffdf1','0afffffb'))
            for d in [0,7]:
                curve(167,11+d,337,-1+d,492,-126+d,'fffbe9',2,.67)
            for i in range(6):
                u=.13+.16*i
                x=167+340*u-15*u*u
                y=11-24*u-113*u*u
                line(x,y,x,y+27,'fef1c2',1.5)
                star(x,y+31,7,'fff9db')
                glow(x,y+31,30,45,'fffae1',.47)
    for radius in (353,433,460):
        oval(482,455,radius,radius*.142,'fff9e6',2,.63)
    cast=[(130,447,.84,'647c9a','272d45'),(303,460,.81,'80b4ac','363446'),(480,472,.91,'a5badf','bdcfe3'),(660,458,.85,'ce8276','332c3b'),(838,444,.83,'9789b7','4d425a')]
    for x,y,s,f,h in cast:
        glow(x,y,126,13,'666985',.43)
        oval(x,y,80,16,'fffadc',1.7,.85)
    # Mirror the actual dancers onto polished stone.
    back=C
    sheet=sk.Surface(960,495);C=sheet.getCanvas()
    C.clear(0)
    for j in [0,4,1,3,2]:
        dancer(t,j,*cast[j])
    im=sheet.makeImageSnapshot()
    C=back
    for x,y,s,f,h in cast:
        with at(0,2*y,0,1,-1):
            C.clipRect(sk.Rect.MakeXYWH(x-91,0,182,y))
            C.drawImage(im,0,0,sk.SamplingOptions(sk.FilterMode.kLinear),sk.Paint(Alphaf=.23))
    C.drawImage(im,0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
    for i in range(5):
        line(0,484+i*11,960,484+i*11,'f4fcff',.9,.66)
    glowdust(t,39,34,'fff9d7')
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
