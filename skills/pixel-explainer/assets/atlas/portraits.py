"""Painted portrait films. Local bones use screen coordinates and clockwise degrees."""
import skia as sk
from math import pi, sin, cos, atan2, degrees, sqrt, exp
from random import Random
from functools import lru_cache

tau=pi*2
ink='311d22'
milk='fff0cc'
gold='e5a53d'
sun='ffec99'
wine='882a23'

@lru_cache(4096)
def color(value):
    if type(value)!=str: return value
    return int('ff'+value,16)
def a(value,opacity):
    return (color(value)&0xffffff)|(int(min(255,max(0,opacity*255)))<<24)
def grad(x,y,X,Y,*palette):
    return sk.GradientShader.MakeLinear([(x,y),(X,Y)],list(map(color,palette)))
def rad(x,y,r,*palette):
    return sk.GradientShader.MakeRadial((x,y),r,list(map(color,palette)))
@lru_cache(768)
def paint(col,w=0):
    p=sk.Paint(AntiAlias=True)
    if type(col) in (int,str): p.setColor(color(col))
    else: p.setShader(col)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p
def path(x,y,*nodes):
    p=sk.Path().moveTo(x,y)
    for node in nodes:
        if len(node)==2:p.lineTo(*node)
        elif len(node)==4:p.quadTo(*node)
        else:p.cubicTo(*node)
    return p
def fill(col,x,y,*nodes,s=None,w=1):
    p=path(x,y,*nodes).close()
    C.drawPath(p,paint(col))
    if s:C.drawPath(p,paint(s,w))
    return p
def line(col,w,x,y,*nodes):
    C.drawPath(path(x,y,*nodes),paint(col,w))
def oval(col,x,y,r,h=None,s=None,w=1):
    if h is None:h=r
    rect=sk.Rect.MakeXYWH(x-r,y-h,2*r,2*h)
    if col:C.drawOval(rect,paint(col))
    if s:C.drawOval(rect,paint(s,w))
    return sk.Path.Oval(rect)
def box(col,x,y,W,H,r=0,s=None,w=1):
    rect=sk.Rect.MakeXYWH(x,y,W,H)
    C.drawRoundRect(rect,r,r,paint(col))
    if s:C.drawRoundRect(rect,r,r,paint(s,w))
def glow(col,x,y,r,p=.6,h=None):
    push(x,y,0,1,(h or r)/r)
    oval(rad(0,0,r,a(col,p),a(col,p*.55),a(col,0)),0,0,r)
    end()
def push(x=0,y=0,d=0,scale=1,sy=None):
    C.save()
    C.translate(x,y)
    if d:C.rotate(d)
    C.scale(scale,sy if sy is not None else scale)
def clip(p):
    C.save()
    C.clipPath(p,doAntiAlias=True)
def end():C.restore()
def ease(t,lo,hi):
    u=max(0,min(1,(t-lo)/(hi-lo)))
    return u*u*(3-2*u)
def blink(t,*when):
    # Brief closure, slower release. The nearest 24 fps frame always closes.
    return 1-max((ease(t,k-.115,k-.02)*(1-ease(t,k+.024,k+.174)) for k in when),default=0)
def spark(x,y,r,col=milk):
    fill(col,x,y-r,(x+.13*r,y-.12*r,x+r*.65,y),(x+.13*r,y+.12*r,x,y+r),(x-.13*r,y+.12*r,x-r*.65,y),(x-.13*r,y-.12*r,x,y-r))
def dust(t,n=45,col=milk):
    g=Random(721)
    for i in range(n):
        x=(g.random()*1020+13*t)%1020-30
        y=(g.random()*620-8*t+sin(i+t*1.4)*8)%620-40
        r=g.uniform(.4,2.1)*(1+.55*sin(i*21+3*t))
        if i%7==0:spark(x,y,r*3,col)
        else:oval(a(col,.63),x,y,r)
def pearl(x,y,r,col=gold):
    oval(rad(x-r*.35,y-r*.4,1.4*r,'ffffee',col,'7e3a28'),x,y,r,s=a(ink,.4),w=.7)
    oval('fffbd8',x-r*.31,y-r*.4,r*.18)

# Store the hand-painted scenery separately from the moving cels.
_art={}
def backdrop(key,artist):
    global C
    if key not in _art:
        main=C
        surf=sk.Surface(1440,810)
        C=surf.getCanvas()
        C.scale(1.5,1.5)
        artist()
        _art[key]=surf.makeImageSnapshot()
        C=main
    C.drawImageRect(_art[key],sk.Rect.MakeWH(960,540),sk.SamplingOptions(sk.FilterMode.kLinear))

def eye(x,y,d,w,h,iris,gaze,up,lid,liner='30171c',lashes=0):
    push(x,y,d,w/30,h/18)
    if lid>.04:
        push(0,(1-lid)*7,0,1,lid)
        aperture=fill(grad(0,-18,0,16,'be8170','ffe3bd','fff3db'),-30,4,(-20,-23,14,-23,30,1),(16,17,-15,22,-30,4))
        end()
        push(0,(1-lid)*7,0,1,lid)
        clip(aperture)
        # The eyelid moves across the eyeball. Keep the iris fixed in the socket.
        push(0,-7*(1-lid),0,1,1/lid)
        u=10*gaze
        v=-2+up*6
        R=15.4
        oval(grad(u,v-R,u,v+R,liner,iris),u,v,R,R*1.16,liner,1.3)
        oval(liner,u+1,v-3,8.5,12)
        oval(a(sun,.53),u-4,v+10,2)
        light=1 if w>0 else -1
        for j in range(9):
            k=(.16+.081*j)*pi
            line(a(milk,.25),.66,u+11*cos(k),v+14*sin(k),(u+14*cos(k),v+16*sin(k)))
        oval('fffdef',u-light*7,v-7,3.5)
        oval(milk,u+light*7,v-4,1.35)
        end();end()
        line(a(liner,.75),.95,-30,4,(-15,22,16,17,30,1))
        end()
    z=7*(1-lid)
    q=z-23*lid+3*(1-lid)
    tip=z+1
    fill(liner,-39,tip-6,(-21,q-4,15,q-4,31,tip),(13,q+2,-18,q,-29,tip+5),(-34,tip+3,-39,tip-6))
    line(a(liner,.42),1,-27,tip-8,(-18,q-10,7,q-8,20,tip-11))
    for i in range(lashes):
        Y=tip-lid*i*2.8
        line(liner,1.2,-28+i*2,Y,(-32+i*1.7,Y-2,-35+i*2,Y-10))
    end()

def lips(x,y,d,w,opening=0,smile=0,col='be3932'):
    push(x,y,d,w/23)
    k=smile*6
    h=opening*14
    fill(col,-24,-k,(-13,-k+1,-5,-10,1,-5),(7,-10,12,-1-k,22,-k),(16,4,10,h+8,1,h+8),(-10,h+9,-12,3,-24,-k))
    fill('611e22',-25,-k-1,(-12,2,4,-2,22,-k), (5,h*1.3+2,-10,h*1.3+3,-25,-k-1))
    if h>0:
        opening_path=path(-25,-k-1,(-12,2,4,-2,22,-k),(5,h*1.3+2,-10,h*1.3+3,-25,-k-1)).close()
        clip(opening_path)
        fill('de695d',-14,h*.89,(0,h*.42,10,h*.78),(10,h+4),(-10,h+4))
        teeth=7*ease(h,1,16)
        fill(a('fff3d7',ease(h,1,4)),-18,-3-k,(17,-k-3),(16,0),(9,teeth,-7,teeth+1,-17,0))
        end()
    line('ffc99c',1.5,-4,h+5,(0,h+6,3,h+5))
    end()

def face(t,gaze,up,lid,big=1,skin='ffbf8c',shade='bd6550',iris='768853',mouth=0,smile=.6,freckles=True,glam=False):
    # Close three-quarter view, chin at (35,120). Ear and cheek share a shadow plane.
    jaw=(7 if glam else 3)*mouth
    skinlight=grad(-80,5,70,-19,shade,skin,skin)
    p=fill(skinlight,-89,-37,(-79,-129,42,-150,84,-71),(107,-30,96,21,89,50),(82,78,53,113+jaw,36,120+jaw),(23,124+jaw,-41,91,-64,54),(-93,11,-91,-12,-89,-37),s='743f36',w=1.4)
    clip(p)
    glow('ed4b3c',-26,41,53,.48,32)
    glow('fb6354',81,32,33,.53,28)
    glow('ffebc8',49,-48,63,.28)
    glow(shade,14,-2,46,.2)
    if freckles:
        g=Random(155)
        for i in range(40):oval(a('893525',g.uniform(.23,.68)),g.uniform(-45,88),g.uniform(21,41),g.uniform(.4,1.25))
    end()
    fill(skin,-71,8,(-103,-15,-121,17,-102,40),(-87,59,-70,57,-62,45),s='8f4c3e')
    fill(shade,-97,28,(-99,7,-82,8,-78,19),(-92,18,-83,31,-77,32),(-80,50,-94,38,-95,34),(-88,39,-93,28,-89,24))
    eye(-12,3,-8,29*big,18*big,iris,gaze,up,lid,lashes=5 if glam else 3)
    eye(74,-4,-11,-21*big,16.6*big,iris,-gaze,up,lid,lashes=4 if glam else 1)
    brow='894521' if glam else '3f1e19'
    b=-9*mouth
    fill(brow,-51,-24+b,(-35,-42+b,-19,-44+b,2,-36+b),(9,-32+b,7,-27+b,1,-28+b),(-19,-34+b,-30,-37+b,-51,-24+b))
    fill(brow,54,-35+b,(56,-46+b,76,-48+b,90,-35+b),(69,-43+b,55,-23+b,54,-35+b))
    fill(shade,39,1,(46,26,61,29,55,35),(49,42,41,41,35,37),(40,37,46,33,39,1))
    line('954734',1.1,40,9,(44,29,62,28,53,36))
    line('89362d',1.6,32,38,(36,36,40,39))
    oval(a('fff1cc',.8),47,29,3,2)
    lips(35,63+jaw*.24,-7,25 if glam else 20,mouth,smile,'d8332a' if glam else 'c6543a')
    if glam:oval(ink,-16,64,1.7)

def blossom(x,y,r,d,pale='fff8e0',base='ee9b7d',many=6):
    push(x,y,d,r/50)
    for i in range(many):
        push(0,0,i*360/many+sin(i*7)*8,1,.95+.1*sin(i*5))
        fill(grad(-24,-12,17,-36,base,pale,pale),0,0,(-14,-6,-37,-55,-11,-53),(-4,-58,2,-51,4,-52),(28,-56,26,-10,0,0),s=a(base,.33),w=.7)
        for j in range(-3,4):
            line(a(base,.41),.55,0,0,(j*4-2,-20,j*5,-36+abs(j)*2))
        end()
    oval('dc8029',0,0,11)
    for i in range(32):
        u=i*2.39996;b=sqrt(i)*2.65
        x,y=cos(u)*b,sin(u)*b
        line(gold,.9,x*.4,y*.4,(x,y))
        oval('fff088' if i%3 else 'cb692a',x,y,1.85)
    end()

def leaf(x,y,d,r,col='27654d',tone='67994d'):
    push(x,y,d,r/90)
    fill(grad(-22,-44,22,-44,col,tone,col),0,0,(-30,-13,-26,-61,4,-90),(20,-55,42,-24,0,0))
    line(a(milk,.54),1,0,2,(8,-36,-1,-62,4,-90))
    for i in range(6):
        y=-i*10-12
        for s in [-1,1]:
            line(a(milk,.32),.55,2,y,(s*8,y-1,s*(18-i*.8),y-14))
    end()

def curl(x,y,d,r,dark,mid,light,fl=1):
    push(x,y,d,r*fl,r)
    fill(grad(0,-37,3,34,light,mid,dark),-38,15,(-56,-34,-2,-52,26,-26),(58,1,24,38,8,13),(34,21,24,-20,-2,-16),(-30,-15,-21,29,-5,39),(-23,35,-34,29,-38,15))
    for j in range(5):
        line(a(light,.47),.6+j*.19,-36+j*2,23-j,(-58+j*5,-40,28,-56+j*4,34,1))
    end()

def ribbon(x,y,d,r,t,col='1e508a',light='92cde1'):
    push(x,y,d,r)
    for k in [-1,1]:
        push(0,0,0,k,1)
        fill(grad(-12,0,62,-45,col,light,col),0,0,(25,-45,71,-66,66,-37),(61,-3,70,16,0,3))
        fill(col,0,0,(22,-14,73,-16,54,-6),(45,2,40,10,0,1))
        z=sin(t*3+k)*19
        fill(grad(0,0,80,110,light,col,light,col),0,0,(73,44,21,90,85+z,130),(59+z,119),(56+z,142),(16,99,54,67,0,0))
        end()
    pearl(0,0,10)
    end()


def bower():
    box(grad(0,0,550,540,'153853','176283','4ba3af'),0,0,960,540)
    glow('ffeacc',713,23,302,.54)
    oval('fff2bf',692,24,86)
    oval('8dc5c5',665,2,81)
    g=Random(43)
    for i in range(115):
        x,y=g.uniform(0,960),g.uniform(0,540)
        oval(a('beffc2',g.uniform(.04,.15)),x,y,g.uniform(1,24))
    for side in [0,1]:
        push(960*side,0,0,1-2*side,1)
        line('672f37',19,-45,420,(175,165,-63,85,195,-51))
        line('915137',6,84,99,(148,38,210,90,316,-35))
        for i in range(24):
            x,y=g.uniform(-30,135),g.uniform(5,500)
            if i%3==0:x+=g.uniform(20,180);y=g.uniform(-25,40)
            leaf(x,y,g.uniform(-113,156),g.uniform(58,135),'123e42','358664')
        for j in range(10):
            blossom(g.uniform(5,110),g.uniform(-20,425),g.uniform(15,64),j*37,'ffd5cd','e35456')
        for j in range(8):blossom(g.uniform(5,238),g.uniform(-18,63),g.uniform(12,47),j*37)
        end()
    for i in range(22):
        leaf(g.uniform(0,960),564,g.uniform(-45,50),g.uniform(70,146))
    for i in range(9):blossom(g.uniform(27,933),g.uniform(457,538),g.uniform(30,76),i*35)

def hummingbird(t,x,y,sc,d):
    push(x,y,d,sc)
    for i in range(5):
        push(38,23,13+i*(7+1.9*sin(8*t-.5))+6*sin(8*t))
        fill(grad(0,0,115,0,'113c59','277194','102951'),-20,-14,(12,-16,45,-12,131-8*i,2),(42,16,2,5,-20,-14),s='52909a',w=.7)
        end()
    def wing(side):
        theta=sin(t*31+side*.55)
        push(14,-10,36+side*22+theta*31,1,.78+.20*cos(t*31+side*.55))
        for k in range(10):
            push(0,0,-10+k*5)
            r=176-k*8
            fill(grad(0,0,26,-r,'113f6c','4194a2','ebd88d'),-14,-2,(-5,-83,9,-r+9,24,-r),(14,-r*.69,28,-r*.2,3,9),s='184a64',w=.72)
            line(a(milk,.67),.75,0,0,(13,-r*.7,24,-r))
            end()
        for j in range(3):
            for k in range(6-j):
                push(0,0,k*9-11+j*4)
                q=-69+13*j+3*k
                fill(grad(0,q,0,q+35,'88d8b0','217984','184e69'),0,q,(-11,q+11,-3,q+32,6,q+37),(10,q+18,11,q+2,0,q),s=a(sun,.61),w=.85)
                end()
        end()
    wing(1)
    oval(grad(0,-38,0,48,'208473','75d7a8','fdedba'),1,0,67,38)
    oval(rad(-41,-29,47,'ade989','278976','105567'),-41,-11,34)
    for j in range(4):
        for k in range(5):
            xx=-59+k*7+j*2;yy=-30-j*3+abs(k-2)*2
            line(a('c5ffe1',.52),1.2,xx,yy,(xx+4,yy-2,xx+5,yy))
    fill('d24651',-69,4,(-42,5,-38,-1,-15,-12),(-16,2,-19,21,-28,31),(-59,30,-66,8,-69,4))
    for i in range(25):
        u,v=-56+i%5*6+(i//5)*3,7+i//5*4-i%5
        flash=.5+.5*sin(8*t+v*.2)
        fill(grad(u,v,u,v+6,'9d2259','ff8053',a(sun,.4+.6*flash)),u-3,v,(u+3,v-1),(u+3,v+3,u,v+5),(u-3,v+3,u-3,v))
    for i in range(6):
        for j in range(3):
            u=6+i*7+j*3
            v=5+j*6-i
            line(a('fff8ad',.44+.22*sin(9*t+i)),1.2,u,v,(u+3,v+4,u+6,v))
    wing(-1)
    fill('283546',-72,-13,(-148,4),(-71,-6))
    line('f8c29b',1,-143,3,(-72,-6))
    fill(milk,-55,-10,(-37,-21,-25,-19,-14,-23),(-28,-13,-32,-9,-55,-10))
    oval('101d2b',-53,-14,6,s=milk,w=1)
    oval('ffffff',-54,-16,2)
    end()

def florals(t):
    backdrop('garden',bower)
    fly=ease(t,.2,2.4)
    flee=ease(t,3.95,5.95)
    sip=ease(t,2.04,2.42)-ease(t,3.76,4.12)
    # Only the head follows the bird. Pivot about the nape above the collar.
    angle=-4+11*fly-17*flee+sin(t*1.5)
    push(328-2*t,213+4*sin(1.3*t),0,1.42)
    push(-23,94,angle)
    C.translate(23,-94)

    dark,mid,light='ad6c42','e8b578','fff4cc'
    # Waves loop behind the near shoulder.
    oval(grad(-86,-125,48,159,mid,light,dark),-25,16,150,171)
    for i in range(13):
        x=-114+i*14
        z=sin(2.4*t+i*.24)*13
        push(x,36,0,.88)
        fill(grad(-44,0,24,0,dark,mid,light,mid),-23,-91,(-99,4,8,45,-48+z,99),(-101,187,6+z,196,-76+z,281),(26+z,242,-42+z,169,-14+z,122),(46,49,-46,29,11,-71))
        for j in range(5):
            line(a(light,.76),.4+j*.13,-27+j*4,-72,(-92+j*4,3,13+j*6,44,-39+z+j*3,104),(-72+j*5,160,4+z+j*4,189,-62+z+j*4,260))
        end()
    ribbon(-136,-25,-38,1,t)
    end()
    fill(grad(-66,131,11,117,'a15d48','ed9475','ffdab0'),-39,61,(-35,117,-55,141,-88,169),(-23,155,44,201,73,234),(6,116,30,123,31,76))
    p=fill(grad(-160,160,55,278,'fff4df','fff7eb','e7bfa7'),-180,318,(-200,137,-88,121,-65,141),(-29,149,63,171,102,283),(117,340))
    clip(p)
    for i in range(23):
        x=-160+i%5*55+(i//5%2)*21
        y=159+i//5*47
        leaf(x+6,y-3,119,19,'3e714d','659565')
        blossom(x,y,17+i%3*2,i*17,'5495ce','183d70',5)
    end()
    push(-23,94,angle)
    C.translate(23,-94)
    face(t,.61+.29*fly,-.55+1.34*fly-1.62*flee,blink(t,1.45,3.87),.91,'ffd3b9','d7826c','4e9aa7',.05+.25*flee,.15+.8*fly,False,True)
    for side in [-1,1]:
        for i in range(5):
            theta=(i*18+6)*side-14
            push(0,4,theta)
            curl(0,-124,17*side,1.40-i*.052,dark,mid,light,side)
            end()
    for j in range(18):
        line(a(light,.65),.8,-14+j*.56,-136,(-102,-117+j,-39+j,-24,-101,6+j*.75))
    curl(-86,-43,-33,1.13,dark,mid,light,-1)
    push(-81,49,-angle+7*sin(3.6*t))
    pearl(0,0,9,'338dc3')
    line('b17840',1.4,0,7,(0,25))
    fill(grad(-10,0,10,0,'235584','89f4f7','16658e'),0,11,(-31,50,29,51,0,11),s=gold,w=2)
    oval('fff5d9',-3,27,1.8,3.4)
    end();end();end()
    # Stem, nectary, bill and front stamens share a single contact point.
    bend=3*sin(t*2)-3*sip+4*sin(11*(t-3.75))*exp(-((t-4.14)/.46)**2)
    push(598,550,bend)
    line('295d3a',7,0,0,(45,-84,6,-130,-20,-193))
    leaf(7,-61,62,120)
    leaf(6,-94,-66,103)
    blossom(-21,-183,74,31,'fff4d7','fa8b73',7)
    blossom(-21,-183,44-4*sip,7+4*sip,'fff8dd','ef785c',6)
    for u,v,r in [(-62,-199,5),(-50,-205,2.5),(11,-151,4.2)]:
        oval(a('b45450',.46),u+1,v+1,r)
        oval(rad(u+1,v+2,r*1.7,'fff8df','f29e7e','d98468'),u,v,r)
        oval('fffef8',u-r*.35,v-r*.46,r*.33)
    end()
    z=bend*pi/180
    fx=598-21*cos(z)+183*sin(z)
    fy=550-21*sin(z)-183*cos(z)
    d=-16-13*fly+47*flee+3*sin(9*t)
    z=d*pi/180
    bx=fx+148*cos(z)+4*sin(z)
    by=fy+148*sin(z)-4*cos(z)
    # Hover briefly before dipping. No drift or jitter during the sip.
    gap=1-sip
    bx+=gap*(193*(1-fly)+26+148*flee+8*sin(9*t))
    by+=gap*(-183*(1-fly)-25-279*flee+9*sin(8*t))
    hummingbird(t,bx,by,1,d)
    for j in range(10):
        v=j*.33
        xx,yy=fx+17*cos(v),fy+13*sin(v)
        line('dd8236',1.5,fx,fy+5,(xx,yy))
        oval('fff8a0',xx,yy,2.7,s='e18d31',w=.76)
    if 3.76<t<4.65:
        k=ease(t,3.76,4.05)*(1-ease(t,4.3,4.65))
        tipx,tipy=bx-148*cos(z)-4*sin(z),by-148*sin(z)+4*cos(z)
        push(tipx,tipy,0,k)
        glow('ffba31',0,4,17,.74)
        fill(grad(0,0,0,10,'e99223','ffeb72'),0,0,(-12,14,10,14,0,0),s=milk)
        oval(milk,-1.4,6,1.25)
        end()
    for i in range(10):
        u=(t*.27+i*.178)%1
        if i in [3,4,5,6]:continue
        push(107*i+sin(u*9+i)*36,-50+640*u,359*u+i*50,1, .9*cos(u*8+i))
        fill(grad(0,-13,0,15,'fff2df','f3989b'),0,16,(-32,-10,0,-29,10,-10),(14,1,10,8,0,16))
        end()
    for x,y,d,r in [(25,299,182,185),(48,440,40,140),(100,518,81,114),(887,540,-31,160),(927,397,-10,155)]:
        leaf(x,y,d+sin(t*2)*3,r,'0e5252','218574')
    blossom(902,432,112,7+2*sin(t))
    blossom(98,486,103,-22+3*sin(t),'ffe8cf','ef8668')
    blossom(787,526,72,36)
    dust(t,30)

def winter():
    box(rad(490,168,618,'929556','535834','303e2a'),0,0,960,540)
    g=Random(31)
    for i in range(280):
        x,y=g.random()*960,g.random()*540
        glow('cdc485' if i%2 else '2f281c',x,y,g.uniform(6,92),.06)
    oval(None,478,244,322,305,a('debf6e',.55),1.4)
    oval(None,478,244,313,296,a('debf6e',.4),1.1)
    for side in [0,1]:
        push(960*side,0,0,1-2*side,1)
        for k in range(4):
            push(30+k*24,620,-18+k*14)
            line('4e3724',16,0,0,(-51,-313,65,-381,23,-712))
            for j in range(11):
                line(a(milk,.32),.9,-7+j*1.3,0,(-61+j*2,-313,60+j,-381,16+j*1.3,-712))
            for i in range(5):
                push(22,-240-i*85,g.uniform(-80,80))
                line('ba875a',2,0,0,(12,-46,43,-71))
                leaf(31,-62,g.uniform(-52,90),g.uniform(43,77),'916037','ceb05c')
                for j in range(8):
                    x=38+g.uniform(-21,24);y=-65+g.uniform(-22,25)
                    oval(rad(x-4,y-3,16,'e6552d','a12b14','511922'),x,y,10)
                    oval('51241e',x+3,y+5,1.8)
                    oval(a(milk,.7),x-4,y-4,1.7)
                end()
            end()
        end()

def moth(t,x,y,r,angle,rest,spread):
    push(x,y,angle,r)
    for side in [-1,1]:
        push(0,0,side*(2+3*sin(3*t)+8*rest),side*((.65+.32*sin(t*22))*(1-rest)+(.47+.44*spread)*rest),1-.32*rest)
        line('5f371a',1.25,2,-4,(12,-13,10,-18,21,-20))
        hind=fill(grad(0,0,52,40,'edc284','fbefd9','b28948'),1,5,(47,-16,66,22,23,39),(15,42,19,64,33,76),(5,66,1,11,1,5),s='7a5329')
        clip(hind)
        line('b86537',4,44,16,(39,39,1,25,23,66))
        line(milk,2,44,13,(39,36,3,22,19,57))
        oval('644023',25,22,6.5,5.7,'e9b551',2)
        oval('fff2bf',26,22,3.3)
        end()
        wing=fill(grad(5,-11,75,-39,'daae61','ffefd1','fff7ec'),2,1,(26,-43,63,-45,79,-40),(49,-19,62,7,42,13),(21,19,13,7,2,1),s='ae7447')
        clip(wing)
        line('92432b',6,71,-46,(48,-25,63,-9,38,14))
        line('e6af50',2,66,-46,(44,-25,59,-9,34,14))
        for j in range(6):
            line('dcac69',.8,1,2,(36,-8,42+j*4,12-j*9))
        oval('733520',40,-16,8)
        oval('f2bb6b',41,-15,5)
        oval(milk,41,-16,2.8)
        for j in range(6):
            oval('ce853e',23+j*5,-21-j*2,1.35)
        end()
        end()
        # Legs fold independently of the wing stroke and stay planted.
        push(0,0,0,side,1)
        for i in range(3):
            y0=-4+6*i
            line('64371d',1.55,2,y0,(8+i,y0+1),(10+i*2-6*(1-rest),y0+6))
        push(0,-9,6*sin(4*t+side))
        C.translate(0,9)
        line('70432c',1.3,0,-9,(5,-28,20,-34,27,-27))
        oval('e7b04f',27,-27,2)
        end();end()
    oval('6d411d',0,2,5,16)
    for j in range(4):line('ca803b',1, -3,4*j,(3,4*j))
    oval('f9cc8c',0,-8,5)
    for i in [-1,1]:oval('46271c',4*i,-8,2.3)
    end()

def harlequin(t):
    backdrop('winter',winter)
    arrive=ease(t,.08,2.18)
    leave=ease(t,3.93,5.96)
    landed=ease(t,1.78,2.18)*(1-ease(t,3.93,4.26))
    tip=ease(t,2.27,3.43)-ease(t,4.03,5.34)
    tilt=2*sin(t*.9)-10*tip
    spread=ease(t,2.17,2.92)-ease(t,3.62,3.99)
    look=ease(t,.18,1.94)
    glance=ease(t,3.88,4.56)
    y=182+3*sin(2*t)+landed*7
    push(479,y,0,1.17)
    fill(grad(-252,216,235,210,'4d131c','ab2825','841723','481624'),-347,404,(-322,127,-285,86,-124,102),(149,98),(284,81,327,238,336,383))
    for s in [-1,1]:
        push(0,0,0,s,1)
        for i in range(10):
            fill(a('34101a',.29),183,136,(270-i*10,185,330-i*8,266,356-i*12,393),(362-i*12,399),(313-i*10,247,245-i*10,184,183,136))
        end()
    p=fill(grad(-250,160,226,320,'bc854b','fff1c6','c08a5a'),-213,401,(-224,248,-237,143,-122,134),(117,129),(217,120,245,297,214,401))
    clip(p)
    for i in range(-5,6):
        for j in range(3):
            x=i*62;y0=159+j*90-abs(i)*8
            fill('22232a',x,y0-48,(x+31,y0),(x,y0+47),(x-31,y0))
    end()
    fill(grad(-90,0,40,0,'6c3022','d89067'),-60,44,(-68,144),(65,143),(54,42))
    # Pleated ruff follows the ellipse of the collar.
    fill('4b181b',-158,105,(-129,84,-75,80,-60,81),(-60,123),(-137,130))
    fill('4b181b',158,105,(129,84,75,80,60,81),(60,123),(137,130))
    for i in range(42):
        u=pi*i/41
        push(-158*cos(u),104+70*sin(u),-62*cos(u))
        fill(grad(-11,-16,10,8,'866045','eed9b5','fff6de','a58156'),-10,-29,(-5,-36,7,-33,12,-25),(9,25),(11,36,-15,34,-12,21))
        line(milk,1,-9,-24,(-13,16,-18,34,3,29))
        end()
    push(0,218,2*sin(t*3)-3*tip)
    for i in range(10):
        v=i*tau/10
        pearl(21*cos(v),21*sin(v),4.7,'ffe8ae')
    pearl(0,0,19)
    pearl(0,0,13,'ba3028')
    line(gold,1.6,0,23,(0,36))
    pearl(0,37,6,'9a231b')
    end()
    push(0,105,tilt)
    C.translate(0,-105)
    hair=('281719','692d1c','b15e33')
    oval('3c211c',0,-29,140,137)
    for i in range(15):
        u=(i-7)*.287
        curl(sin(u)*129,-cos(u)*110-25,degrees(u),1.38+.11*cos(i),*hair,(-1)**i)
    for s in [-1,1]:
        push(0,0,0,s,1)
        oval('c47556',102,29,21,30,'592720',1.6)
        oval('903d30',104,29,12,17)
        pearl(111,52,6)
        end()
    p=fill(rad(-12,27,142,'ffe5c6','efbc99','9d5439'),-104,-46,(-96,-137,102,-139,104,-41),(102,68,62,127,12,131),(-49,139,-99,84,-104,-46),s='603425')
    clip(p)
    g=Random(12)
    for s in [-1,1]:
        glow('cc3523',57*s,40,62,.63,39)
        glow('b75336',45*s,-9,42,.69,25)
    for i in range(108):
        oval(a('7c2917',g.uniform(.17,.62)),g.uniform(-86,86),g.gauss(35,9),g.uniform(.48,1.25))
    end()
    for s in [-1,1]:
        push(0,0,0,s,1)
        eye(-46,7,4,26,11+2*landed,'818763',s*(-.87*(1-look)+.97*glance)+.9*look*(1-glance),.79-.19*look-1.46*glance,blink(t,.87,2.22,3.86,4.09))
        push(0,(-7+4*s)*landed+2*glance)
        fill('582b20',-79,-15,(-58,-34,-34,-24,-23,-21),(-16,-18,-19,-12,-25,-13),(-43,-16,-52,-28,-79,-15))
        end()
        line('cf8e70',1,-67,22,(-50,29,-32,23))
        end()
    glow('c52818',0,30,23,.94,36)
    fill(grad(-10,26,4,49,'da5036','922413'),-13,32,(-27,49,-8,41,0,48),(8,41,26,49,14,32),(5,35,-2,36,-13,32))
    oval('682516',-8,43,4,2);oval('682516',8,43,4,2)
    oval('ffe29f',-4,34,2)
    glow('963421',1,82,26,.44,12)
    lips(0,78,0,26-5*landed,.03+.52*landed,1.24*ease(t,4.19,5.33))
    for s in [-1,1]:
        for i in range(4):
            curl(s*(21+i*28),-100+i*16,-12*s,1.4-i*.09,*hair,s)
    curl(-2,-80,205,1.14,*hair)
    end();end()
    # The thorax settles on the nose. The upright wing tips clear the eyes.
    z=tilt*pi/180
    x=479+1.17*70*sin(z)-375*(1-arrive)+398*leave
    yy=y+1.17*(105-70*cos(z))+(153+53*sin(4*t))*(1-arrive)-(202+29*sin(6*t))*leave**2+30*sin(pi*leave)
    glow('662719',x+3,yy+8,45,.67*landed,14)
    moth(t,x,yy,.85+.06*cos(3*t)*(1-landed),(-38+19*sin(t*4))*(1-landed)+tilt*landed,landed,spread)
    dust(t,25,'f9d688')


def bakery():
    wood='6e3721'
    box('aa5534',0,0,960,540)
    for i in range(9):
        for j in range(10):
            box('b9663d',j*124-62*(i%2)+2,i*56+2,118,51,6,'c78050',2)
    box('673520',475,-10,418,326,2,ink,4)
    box(grad(0,0,0,311,'94aab3','fff2bb'),491,-10,386,298)
    rnd=Random(410)
    for j in range(10):
        x=j*51+438
        y=106+rnd.randint(0,85)
        box('af7252',x+24,y-36,9,35)
        box(rnd.choice(['d39869','e0ab73','dcbc84']),x,y,51,137)
        fill('a6684c',x-3,y,(x+24,y-26),(x+54,y))
        for i in range(4):
            box('715041',x+15+23*(i%2),y+13+i//2*42,9,21)
    for i in range(11):
        x=i*38+475
        col=['e6c493','9d3c22'][i%2]
        box(col,x,0,38,32)
        oval(col,x+19,32,19,18,wood)
    for x in [482,611,745,873]:
        box(wood,x,0,12,308,1,'502c20',2)
        box('db8543',x+10,0,3,295)
    for y in [85,274]:box(wood,481,y,408,12,1,ink,2)
    box('8d4c27',452,295,470,23,2,ink,3)
    for j in range(3):
        for i in range(7):
            x=67*i-29;y=121*j+25
            box(rnd.choice(['798064','a56435','9e4425','d49234','b39465']),x,y,56,83,9,ink,2)
            box('a67346',x-1,y-5,58,13,3,ink,2)
            box('efd3a0',x+6,y+30,44,29,2,wood)
            oval('c88651',x+27,y+44,10,7)
            line(a(milk,.6),3,x+7,y+14,(x+7,y+26))
        box('763f23',-6,104+j*121,460,20,1,ink,2)
        box('b37944',-5,106+j*121,460,5)
    box('7c4229',0,328,960,110)
    for x in range(0,960,48):line('562b1f',3,x,330,(x,441))
    fill(a('ffe39f',.18),490,4,(881,4),(459,433),(66,433))
    for i in range(900):
        x=rnd.random()*960;y=rnd.random()*540
        line(a(wood,.22),rnd.uniform(.5,2.5),x,y,(x+6+rnd.random()*21,y-2))

def berry(x,y,d):
    push(x,y,d)
    for i in range(7):
        push(0,0,-74+i*23)
        fill('4a6a37',0,-9,(-8,-25,0,-34),(9,-21,0,-9),s=ink)
        end()
    fill('d83520',0,25,(-48,-12,-15,-27,0,-18),(15,-29,45,-8,0,25),s=ink,w=1.7)
    fill('b52619',0,24,(19,8,25,-4,18,-12),(16,5,2,14,-10,13))
    for i in range(8):oval('ffb356',i%3*9-10+i//3*1.6,-9+i//3*10,1,2)
    oval(milk,-13,-8,3,2)
    end()

def chef(t):
    backdrop('bakery',bakery)
    up=ease(t,1.05,1.86)
    grab=ease(t,2.22,2.96)
    steal=ease(t,3.34,3.98)
    launch=max(0,min(1,(t-4.21)/1.0))
    dash=launch*(1.16-.16*launch)
    hop=4*launch*(1-launch)
    crouch=exp(-((t-4.14)/.17)**2)
    slip=ease(t,3.18,3.55)
    wobble=exp(-((t-3.62)/.45)**2)*sin((t-3.29)*14)
    blink_chef=blink(t,1.12,2.09,5.19)
    gasp=ease(t,3.08,3.3)
    jolt=exp(-((t-3.41)/.24)**2)
    lean=ease(t,4,5.5)
    skin='eca464'
    shadow='b5673a'
    white='f7e3b9'
    push(254+45*lean,327+5*sin(3*t),-4-8*jolt+7*lean)
    fill('eacb94',-214,123,(-204,-43,-105,-84,31,-56),(109,-51,145,1,178,122),s=ink,w=2.5)
    fill('c79b65',-199,105,(-152,70,-113,14,-120,-12),(-54,49,-80,126))
    fill(white,-150,-34,(-68,20,-134,84,-43,129),(-163,122),(-115,56,-150,-34),s=ink,w=2)
    fill('a63722',-93,-68,(-87,-10,-17,33,61,30),(106,29,118,15,121,8),(81,38,78,73,44,83),(16,56,49,23,66,21),(-66,4,-93,-68),s=ink,w=2.1)
    for x in [-36,52]:
        for y in [53,92]:oval('6c3828',x,y,6,s=ink,w=2)
    push(24+24*lean-37*jolt,-135-32*jolt+18*lean,12-14*gasp+19*lean)
    # Cap, jaw and sideburns.
    oval(skin,15,19,126,112,ink,2.8)
    fill(shadow,-97,-6,(-107,103,44,138,127,59),(86,149,-24,155,-90,94),(-124,54,-97,-6))
    fill('594334',-94,49,(-166,-3,-126,-123,-51,-113),(38,-139,94,-80,101,-56),(-12,-91,-56,-42,-52,20),(-70,9,-85,33,-94,49),s=ink,w=2)
    oval(skin,-87,32,22,30,ink,2)
    line(shadow,4,-99,29,(-84,9,-78,28,-85,37))
    push(-14,-70,-9-8*jolt+10*wobble)
    fill(white,-109,9,(-117,-17),(-193,-37,-179,-141,-98,-112),(-98,-160,-42,-179,6,-132),(60,-188,128,-115,105,-92),(173,-105,173,-5,111,-15),(110,11),s=ink,w=2.6)
    fill('d1ad7f',-124,-31,(-158,-51,-166,-99,-118,-97),(-144,-63,-108,-50,-66,-45),(-85,-63,-78,-79,-70,-80),(-56,-43,-18,-53,7,-37),(18,-85,27,-82,33,-95),(24,-45,80,-30,144,-55),(123,-31,104,-16,94,-6),(-83,6))
    fill(white,-114,-30,(-43,-43,74,-39,115,-26),(112,4),(-24,-12,-87,3,-113,12),s=ink,w=2.1)
    end()
    oval('d98150',-21,40,32,16)
    oval('da8154',114,32,21,13)
    for i in range(3):line('aa4727',1.5,-42+i*10,41,(-37+i*10,33))
    for i in range(2):
        x=17+71*i
        h=1+(13+11*gasp)*blink_chef
        oval('fff1cc',x,2,23-i*4,h,ink,1.8)
        if blink_chef>.17:
            v=2+blink_chef*(4+8*gasp-7*steal+5*lean)
            u=x+11-i*3-5*lean
            oval(ink,u,v,4+2*gasp,(7+4*gasp)*blink_chef)
            oval('fff8e7',u-1,v-3*blink_chef,1.6*blink_chef)
        push(x,-23-17*gasp+5*i,-3+5*i)
        fill('523a2a',-26,5,(-18,-17,14,-15,27,4),(-5,-8,3,5,-26,5),s=ink,w=1.7)
        end()
    g=12+18*slip+7*wobble
    line(ink,2.3,-78,17,(-14,g))
    for x in [14,92]:oval(a('fff3ce',.24),x,g,31,27,'4a3024',3)
    line(ink,3,43,g,(54,g-9,63,g))
    for x in [14,92]:
        line(milk,2.8,x-21,g-13,(x-16,g-19,x-8,g-21))
    oval(ink,61,79,30-12*gasp,6+17*gasp)
    oval('e27b59',61,81+12*gasp,12,4+2*gasp)
    for s in [-1,1]:
        push(55,37,(-14*gasp+sin(t*4)*3+6*wobble)*s,s*(1.05-.2*s),1)
        fill('593d2b',-4,7,(24,-14,55,38,78,4),(85,39,43,47,20,33),(35,43,55,47,68,38),(47,55,-7,48,-4,7),s=ink,w=2.4)
        line('936747',2,10,10,(28,11,45,43,69,23))
        end()
    oval('df7541',57,32,32,21,ink,2.3)
    oval('ffd68b',65,22,9,3)
    end();end()
    # Counter, footed stand and the hidden thief.
    box('a85f34',0,416,960,140,0,ink,2.8)
    for i in range(8):line('894429',1.6,0,428+i*17,(960,431+i*17))
    oval('653321',628,504,230,15)
    fill('e2d1a1',597,448,(620,492,553,481,528,498),(515,512,719,518,719,501),(698,485,651,488,650,448),s=ink,w=2.6)
    # The paws lift the fruit clear of the cream, then the mouse crouches and jumps.
    mx=814-104*grab+65*steal+317*dash+254*(1-ease(t,.61,1.65))
    my=331-27*up-51*grab-23*steal+21*crouch-138*hop+62*dash
    bx=625+steal*(mx-685)
    by=275+steal*(my-251)
    spin=8-17*grab+10*steal-11*hop
    oval(a('4d221c',.56-.38*hop),mx+12,465,63-22*hop,9-4*hop)
    push(mx,my,spin)
    curl_tip=32*sin(t*5)+72*hop
    for col,w in [(ink,7),('c98564',4)]:
        line(col,w,28,91,(168,119,41,-8,147,35+curl_tip),(179,64+curl_tip,187,21+curl_tip))
    # Hind legs extend as the mouse stands up behind the cake. Unload the
    # bent knee on takeoff and keep the heel on the counter until then.
    heel=(449-my)*(1-ease(launch,0,.21))+(128+29*(1-hop))*ease(launch,0,.21)
    for foot in [1,-1]:
        dx=foot*24+11+27*hop
        push(dx,heel-dx*spin*pi/180,(-34+24*foot)*hop-spin)
        fill('78665a',-24,-89,(-49,-55,-13,-24,-11,1),(9,2),(8,-29,39,-58,21,-96),s=ink,w=2)
        oval('cf8160',-4,0,20,9,ink,2)
        line('95492f',1.3,-16,-7,(-13,-4,-13,1))
        end()
    oval('746054',9,heel*.55,50,heel*.5,ink,2)
    oval('bda580',-4,heel*.59,31,heel*.38)
    for x in [-28,26]:
        oval('7e6c60',x,-26,28,31,ink,2)
        oval('dc8e7e',x,-27,19,22)
    fill('796659',-71,14,(-37,4,-40,-40,-5,-38),(62,-44,62,48,-4,47),(-35,44,-51,29,-71,14),s=ink,w=2)
    oval('ffebc3',-21,-3,14,19,ink,1.7)
    v=-5+9*grab-7*hop
    oval(ink,-27,v,7,11)
    oval('fffee4',-28,v-4,2.7)
    line(ink,2,-35,-23,(-28,-30,-17,-26))
    oval(ink,-69,13,8)
    line(ink,1.7,-45,25,(-29,34,-17,19))
    for i in range(3):line(ink,1.3,-44,18,(-89,4+i*14))
    end()
    oval('ddc58e',629,446,211,32,ink,2.2)
    oval('fae9ba',629,433,217,27,ink,2.2)
    box('ac5028',469,344,311,90,23,ink,2.2)
    box('eed097',467,373,314,22,3,ink,1.9)
    box('a1271a',468,395,309,9,1,ink)
    for i in range(36):
        xx,yy=483+8*i,411+(17*i%16)
        oval('823924',xx,yy,2.7,1.5)
        line('ce7534',1.4,xx,yy+2,(xx+3,yy+2))
    oval('ffe3ae',623,344,166,34,ink,2)
    for i in range(11):
        x=473+i*30
        y=348+20*sin(i*pi/10)
        oval('ffebbb',x,y,18,15+i%4*5,'753c26',1.4)
        h=15+i%4*5
        fill('efbe7e',x-14,y-1,(x-13,y+h,x+2,y+h,x+13,y+.4*h),(x+4,y+h*.58,x-8,y+.5*h,x-14,y-1))
        line('fff8df',2.2,x-10,y-3,(x+7,y-10,x+5,y+6,x-1,y+4))
    for i in range(7):
        x=557+23*i
        yy=321-13*sin(i*pi/6)
        oval(white,x,yy,25,20,ink,1.6)
        line('fff8db',3,x-16,yy-3,(x-14,yy-12,x-2,yy-13))
    # A single shallow impression remains when the fruit leaves the icing.
    oval('cb935b',621,298,17,4)
    line('fff4d8',3,605,299,(622,306,638,298))
    # The last peak of cream stretches, breaks, and recoils into the dent.
    height=2+min(18,275-by)*(1-ease(steal,.51,.67))
    fill('fff1c2',612,299,(620,297,620,297-height,621,297-height),(624,297-height,623,297,632,299),s='b8794d')
    if steal>.52:
        for j in range(3):
            k=(t-3.68-.04*j)/.54
            if 0<k<1:
                oval('fff6cc',636+24*k*(j-1),279+18*k-102*k*(1-k),3-j*.56,4-j*.8,'a65a33',1)
    if t>.54:
        reach=ease(t,2.16,3.05)
        xx=(mx-34)*(1-reach)+bx*reach
        yy=(my+49)*(1-reach)+by*reach
        for side in [-1,1]:
            u=xx+15*side
            v=yy+8
            for col,w in [(ink,18),('847062',14)]:
                line(col,w,mx-12+side*13,my+54,(xx+46+15*side,yy+42,u,v))
        berry(bx,by,9+steal*(12+16*hop))
        for side in [-1,1]:
            u=xx+17*side
            v=yy+8
            oval('e7a17f',u,v,10,9,ink,1.7)
            for j in [0,1]:line('9b4e34',1,u-7*side,v+j*4-3,(u-side,v+j*4-2))
    else:
        berry(bx,by,9)
    # Stacked plates.
    for i in range(4):
        oval('cbb693',118,525-12*i,177,27,ink,2.4)
        oval('fae4b0',118,518-12*i,175,25,ink,1.8)
    for i in range(3):
        if jolt>.06:
            push(454,141,-39+i*28)
            fill('fff1b8',0,-33,(-7,-34-jolt*58),(6,-39-jolt*52),s=ink,w=1.5)
            end()


def windows(night):
    g=Random(48)
    box(grad(0,0,0,423,*(['101731','375083','6994ab'] if night else ['e87853','ffd6a0','ffe4bb'])),0,0,960,540)
    for i in range(75):
        x=g.random()*1020
        y=g.random()*309
        if night:
            if i%4:spark(x,y,g.uniform(1,4),milk)
            else:oval(milk,x,y,1)
        else:
            oval(a('fff1ce',.32),x,y,68,7)
            oval(a('fff4cc',.38),x-3,y-2,31,12)
    glow('ecf8f8' if night else 'ffdc7d',777,138,209,.72)
    oval('fffbea',777,138,58)
    if night:
        oval('31477a',761,123,52)
    for i in range(3):
        col=(['455d84','395473','28435d'] if night else ['efa677','cd7357','a45443'])[i]
        prev=(-5,496)
        for j in range(10):
            x=j*125-100
            y=175+i*68+g.uniform(-51,50)
            fill(col,*prev,(x,y),(x+155,y+131),(x+155,498),(prev[0],498))
            if night:fill(['8db9c9','7691a8','53667e'][i],x,y,(x+74,y+63),(x+27,y+37),(x+15,y+51),(x+10,y+30),(prev[0]+(x-prev[0])*.67,y+(prev[1]-y)*.33))
            prev=x,y

def town(night):
    g=Random(82)
    colors=['192942','122235','243043'] if night else ['cb7643','a34c32','cb8459']
    sky='b4d8e3' if night else 'ffbd68'
    shade='162138' if night else '753126'
    for j in range(15):
        x=69*j-22
        y=g.uniform(277,364)
        col=g.choice(colors)
        if j%4==1:
            y-=53
            box(col,x+15,y-50,41,92)
            if night: fill(shade,x+10,y-50,(x+35,y-152),(x+61,y-50))
            else:oval(col,x+35,y-53,23,25)
            line(col,3,x+35,y-97,(x+35,y-72))
            for k in range(3):box(sky,x+20+k*11,y-55,5,18,2)
            box(shade,x+11,y-34,48,6)
        box(col,x,y,70,210)
        box(a(shade,.58),x,y,16,210)
        box(shade,x+53,y-40,8,30)
        fill(shade,x-5,y,(x+8,y-29),(x+62,y-29),(x+73,y))
        line(sky,2,x+8,y-29,(x+62,y-29))
        for k in range(16):
            xx=x+8+15*(k%4); yy=y+10+26*(k//4)
            box(shade,xx,yy,8,15)
            if g.random()<.45:box('ffd487',xx+1,yy,6,12)
            line(col,1,xx+4,yy,(xx+4,yy+14))
    if night:
        for i in range(19):
            x=g.randint(-40,950)
            for j in range(8):
                q=7*j
                y=g.uniform(255,258)+20*j
                fill('0d2332',x,y,(x+18+q,y+52),(x-18-q,y+52))
                line('7d96ad',1.6,x,y,(x+16+q,y+48))

def cabin(night):
    dark='151324' if night else '391a18'
    wood='58342f' if night else '73301d'
    lit='b27f50' if night else 'e09448'
    g=Random(89)
    box(dark,0,0,397,540)
    for j in range(3):
        x=j*126
        box(wood,x,0,109,454)
        box(grad(0,0,0,306,lit,dark),x+9,27,90,357,43,dark,4)
        box('385374' if night else 'e4a160',x+13,62,82,300,39)
        for k in range(12):line(a(milk,.14),1,x+7*k,60,(x+7*k,360))
    for i in range(2):
        x=377+i*560
        box(grad(x,0,x+64,0,dark,wood,lit,wood,dark),x,-30,71,539,0,dark,2)
        box(lit,x+65,0,3,541)
        for k in range(58):
            u=x+g.random()*63
            y=g.random()*450
            line(a(dark,.4),g.uniform(.4,2.1),u,y,(u-2,y+17,u+2,y+39,u,y+65))
    for y in [-52,409]:
        box(grad(0,y,0,y+78,dark,wood,lit,wood,dark),398,y,562,78,3,dark,3)
        line(lit,2.6,413,y+7,(960,y+7))
    box(dark,0,462,960,120)
    box(grad(0,447,0,463,lit,wood,dark),0,444,960,26,4,dark,3)
    seat='332232' if night else '822924'
    box(grad(0,252,257,486,lit,seat,dark),-47,250,464,343,59,dark,5)
    for i in range(11):
        x=i*40-20
        line(a('f8bf70',.33),1,x,261,(x+130,546))
        line(a('f8bf70',.33),1,x,261,(x-130,546))
    for i in range(8):
        pearl(21+i*40,349,5,'9a5834')
    for i in range(4):
        line(a('fff7db',.065),13+i*5,646+42*i,29,(472+42*i,410))
    pearl(837,430,7)
    # Brass reading lamp.
    line(dark,9,101,-30,(101,59))
    line(lit,2,104,-10,(104,54))
    pearl(101,45,15)
    glow('ffb843',101,117,145,.5)
    oval('fff4b9',101,105,26,36)
    fill(grad(45,0,157,0,dark,'c58641',wood,dark),37,103,(64,91,63,50,83,54),(122,54),(144,52,141,92,165,103),(165,108),(37,108),s=dark,w=2)
    line('ffe299',3,39,108,(164,108))
    glow('ffb629',101,116,67,.46)
    for j in range(890):
        x=g.uniform(0,960); y=g.uniform(0,540)
        if x<446 or y>407:line(a(g.choice((milk,dark)),g.uniform(.04,.28)),g.uniform(.5,2),x,y,(x+4,y-6))

def balloon(x,y,r,d,t):
    push(x,y,d,r)
    for i in (-1,1):
        line('58291d',1.65,9*i,112,(33*i,59))
    # Wicker basket, burner and the pilot waving on the approach.
    raise_arm=ease(t,2.64,3.25)-ease(t,4.4,4.94)
    wave=raise_arm*sin(11*t)
    fire=exp(-((t-3.42)/.41)**2)
    glow('ffcd53',0,89,23,.89*fire)
    fill('ffeca7',0,94,(-5,91,-3,89-9*fire,0,82-9*fire),(3,88,6,92,0,94))
    oval('422129',-5,96,6.6)
    oval('f1a95d',-6,98,4.4,3.4)
    line('491e1c',2,-12,96,(-4,94,-1,92))
    line('422129',9,-5,104,(-5,113))
    ex,ey=8+5*raise_arm,108-8*raise_arm
    line('421720',3.9,-1,106,(ex,ey),(ex+6+6*wave,ey+1-11*raise_arm))
    oval('452633',ex+6+6*wave,ey+1-11*raise_arm,2.7)
    line('d03a19',3,-10,102,(-2,102))
    fill('673123',-16,111,(-11,131),(12,131),(16,111),s='52251b')
    for k in range(4):line('e9b04e',1,-13,112+4*k,(13,112+4*k))
    for j in range(5):
        w=77-j*16
        fill(grad(-w,0,w,0,*(['963225','e74c22','ff9f45'] if j%2==0 else ['b77b46','ffcf75','fff0a3'])),-15+j*3,83,(-w*.6,43,-w,26,-w,-13),(-w,-107,w,-107,w,-13),(w,26,w*.6,43,15-j*3,83),s='963720')
    for i in range(8):
        x=-73+i*18
        line('ffdfa0',1.4,x,2,(x+9,23,x+18,2))
    for i in range(-2,3):line(a('652e20',.54),1.3,i*5,114,(i*5,129))
    for i in [-1,1]:
        line('fff8ce',1.3,i*51,-12,(i*53,24,i*24,44,i*13,78))
    box('5f2b26',-15,78,30,8,3)
    for i in [-1,1]:
        line('e89a40',1.4,15*i,82,(10*i,110))
        line('f7ba56',2,10*i,85,(i*8,85))
    for i in range(-3,4):
        x=i*18
        line('a44a22',1.8,x,8,(x+3,13))
        oval('ffdf83',x+3,13,2.3)
    glow('ffdc60',0,69,58,.72*fire)
    for i,col in enumerate(['b43521','f49c3d']):
        q=8*sin(4*t+i*2)
        fill(col,14,78,(42,90,42,65+q,83,79+q),(65,80+q),(70,87+q),(35,69+q,45,99,14,83),s='9d4829',w=.85)
    glow('ffefb7',49,-53,35,.34)
    end()

def orrery(t):
    push(796,395)
    oval(ink,6,117,112,15)
    oval(grad(-65,0,65,0,wine,gold,sun,'7e3918'),0,113,88,13,ink,2)
    fill(grad(-39,0,37,0,'683025',gold,sun,'804423'),-58,110,(-12,95,-7,97,-4,51),(5,51),(8,96,14,97,59,110),s=ink,w=2)
    pearl(0,81,10)
    for y,r in [(105,44),(110,59),(114,68)]:
        oval(None,0,y,r,4.6,'ffe49b',1.3)
    # Graduated ecliptic and a revolving meridian move in opposite phases.
    push(0,0,8*sin(t*1.35))
    oval(None,0,0,86,83,'783b24',7)
    oval(None,0,0,87,84,'efb858',2.3)
    for i in range(60):
        v=tau*i/60
        d=7 if i%5==0 else 3
        line('fff0ad',1.4,86*cos(v),83*sin(v),((86-d)*cos(v),(83-d)*sin(v)))
    end()
    push(0,0,19)
    line(gold,4,0,-90,(0,77))
    for i in range(4):
        theta=t*(.6+.18*i)+i*1.3
        push(0,0,9*i-29-11*sin(t*.72+i*.3))
        shader=grad(-71,-32,71,40,'633116',sun,'c38233','f8cd66','8c4828')
        oval(None,0,0,74,73-i*13,shader,5-i*.45)
        if i:pearl(74*cos(theta),(73-i*13)*sin(theta),5+i,'5e9abf' if i%2 else 'dd5b2c')
        end()
    pearl(0,0,20)
    for i in range(4):
        theta=t*(.6+.18*i)+i*1.3
        push(0,0,9*i-29-11*sin(t*.72+i*.3))
        rx,ry=74,73-i*13
        line('f6cc78',1.5,-rx,0,(-rx,.552*ry,-.552*rx,ry,0,ry),(.552*rx,ry,rx,.552*ry,rx,0))
        if i and sin(theta)>0:
            pearl(rx*cos(theta),ry*sin(theta),5+i,'5e9abf' if i%2 else 'dd5b2c')
        end()
    glow('ffdc72',0,0,91,.64*exp(-((t-1.6)/.59)**2))
    glow('ffb01e',0,0,46)
    pearl(0,-93,8)
    end();end()

def flyingfish(t):
    # Start exactly on the spindle. Sample the trail in time, so each
    # fleck stays behind and fades after the fish has left.
    def position(time):
        u=ease(time,1.25,5.68)
        return 796-281*sin(3.44*u)+11*u,395-311*u-81*sin(u*pi)
    x,y=position(t)
    k=ease(t,1.14,2.18)*(1-ease(t,5.01,5.74))
    for i in range(36):
        v=t-i*.026
        xx,yy=position(v)
        size=(1-i/36)*ease(v,1.38,2)*(.56+.44*abs(sin(t*4+i)))*(1-ease(t,5.22,5.88))
        if i%7==0:spark(xx+13*sin(i),yy+13*cos(i),8*size)
        else:oval(a(sun,.78),xx+sin(i)*11,yy+13*cos(i),2.2*size)
    glow('ffdb71',x,y,108,.61*k)
    if k<=0:return
    # Roll the dorsal fin out of view while crossing the vertical tangent.
    u=ease(t,1.25,5.68)
    d=degrees(atan2(-311-81*pi*cos(u*pi),11-281*3.44*cos(3.44*u)))
    bank=2*ease(u,.36,.54)-1
    push(x,y,d,k*1.23,k*1.23)
    oval('f6a632',-25,0,10,3.3)
    push(-24,0,27*sin(t*8))
    for i in [-1,1]:
        push(-6,0,i*(14+8*sin(t*8-.8)),1,i)
        flutter=12*sin(8*t-1.6+i*.45)
        fill(grad(0,0,-64,0,sun,a('f59930',.14)),0,0,(-32,3,-36,24,-73,7+flutter),(-41,40,-28,13,0,0),s=a(milk,.67))
        line('fff8c2',.9,-16,7,(-51,33,-66,8+flutter,-91,14+flutter))
        oval('fff3a2',-91,14+flutter,1.5)
        end()
    fill(grad(-43,4,2,5,'ef8737',sun),2,0,(-11,0,-19,-26,-48,-28),(-31,-10,-18,2,-42,28),(-17,23,-16,0,2,2),s=milk,w=1.2)
    for j in [-1,1]:
        for i in range(4):
            line(a('fffccc',.78),.7,-6,0,(-22,4*j,-24,(15-i*1.8)*j,-39+i*3,j*(24-i*3.3)))
    end()
    push(0,0,0,1,bank)
    fill('f2a33c',0,-11,(-26,-29,-28,-18,-33,-25),(-29,-16,-25,-8,-21,-4),s=milk)
    end()
    fill(grad(0,-19,0,13,'e9891a','ffc846','fff3b8'),-32,0,(-5,-26,26,-18,38,0),(21,17,-5,24,-32,0),s=sun,w=2.5)
    for i in range(4):
        for j in range(3):
            xx=i*7-13;yy=j*5-7
            line('fff8db',1,xx,yy,(xx-4,yy+3,xx,yy+5))
    push(-1,4*bank,16*sin(10*t),1,bank)
    fill('f99226',0,0,(-10,1,-19,0,-23,19),(-17,15,-6,19,0,0),s=milk)
    end()
    oval('8b3b13',25,-3*bank,3.5)
    oval(milk,26,-3*bank-1,1.45)
    line('bd5921',1.1,18,-9,(8,0,18,10))
    end()

def carriage(t,night):
    backdrop('vista'+str(night),lambda:windows(night))
    travel=t*(38 if night else 65)
    for x in [-travel,960-travel]:
        push(x,0)
        backdrop('town'+str(night),lambda:town(night))
        end()
    if not night:
        # Slow the passage as the pilot waves, then lift clear of the dome.
        balloon(1052-93*t+10*sin(t),222-17*t-59*ease(t,2.14,3.39)+16*ease(t,3.62,5.62)+5*sin(t*1.7),.77+.044*t,4*sin(2*t),t)
        for j in range(7):
            x=(1110-t*252+131*j)%1330-123
            push(x,429,2,.45+.11*cos(j*4))
            line('813821',8,0,0,(0,-172))
            for i in range(13):
                cx,cy=sin(i*4)*46,-165+cos(i)*43
                oval(['923519','d76921','f7ab38'][i%3],cx,cy,32,47)
                for m in range(4):
                    oval(['ab4722','f08b33','ffd557'][i%3],cx+21*cos(m*1.6),cy-18+27*sin(m*1.6),10,16)
            line('78311f',5,0,-87,(-1,-181))
            for i in range(4):
                line('78311f',3,0,-111-i*13,((1-i%2*2)*33,-152-i*13))
            end()
    else:
        g=Random(433)
        for _ in range(100):
            x=(g.random()*960-t*53)%960;y=(g.random()*540+t*41)%540
            oval(a('e8f1ff',.7),x,y,g.uniform(.5,1.8))
    push(0,2*sin(5*t))
    backdrop('cab'+str(night),lambda:cabin(night))
    if night:
        lift=ease(t,1.58,4.27)
        glance=ease(t,1.15,3.63)
        smile=.28+.72*ease(t,3.9,5.1)
    else:
        lift=ease(t,1.14,4.34)
        glance=ease(t,.8,3.97)
        smile=.22+.91*ease(t,3.5,4.62)
    push(313+21*lift,220+4*sin(2*t)-6*lift,1,1.24 if night else 1.31)
    hair='221921' if night else '5f2417'
    hlight='54364a' if night else 'c26537'
    coat='24355a' if night else '265047'
    seam='0f1b34' if night else '132e29'
    if night:
        p=fill(grad(-163,0,60,-30,'21305a','3b527d','7794ab'),-150,199,(-215,-12,-149,-203,37,-139),(143,-122,160,84,118,173),s=ink,w=3)
        clip(p)
        for i in range(23):spark(143*sin(i*2.4),-136+i*11,4,sun)
        end()
    oval(hair,-29,8,124,138,ink,3)
    if not night:
        for i in range(6):curl(-112+18*i,65+i*8,54+i*15,1.36,hair,'8f3925',hlight)
    fill(grad(-141,123,143,267,seam,coat,seam),-205,322,(-178,126,-118,111,-38,113),(102,87,136,125,169,337),s=ink,w=3)
    fill(grad(-44,125,35,111,'ab5036','eb8e57','ffcc8d'),-49,32,(-49,129),(-29,171),(39,139),(19,104),(26,53),s=ink,w=2)
    for i in [-1,1]:
        push(-19,143,0,i,1)
        fill(grad(0,0,104,0,coat,seam),8,55,(85,-34),(127,0),(83,3),(111,27),(48,123),(20,224),s=ink,w=2)
        line('c58a4d' if night else '45685d',1.6,90,-25,(114,-4),(73,-2),(102,27),(36,123))
        if night:
            for j in range(6):
                x=69-j*5;y=31+j*11
                fill('d3a253',x,y,(x+4,y-6,x+9,y-4),(x+5,y+4,x,y))
        end()
    if not night:
        for j in [2,1,0]:
            push(-9,132+23*j,-6)
            r=78-6*j
            fill(grad(-r,0,r,0,'76261b','d44a27','f7973e'),-r,-18,(-49,0,44,-1,r,-18),(r+9,28,39,34,-27,28),(-73,24,-r,18,-r,-18),s='58251b',w=1.8)
            for i in range(16):
                xx=-r+9+i*(r-10)/8
                yy=4-8*(xx/r)**2
                line('a9341a',1.35,xx,yy,(xx-3,yy+16))
                line(a('ffcf77',.48),1.2,xx+1,yy+2,(xx+3,yy+6,xx,yy+12))
                line(a('ffda78',.55),1.2,xx+7,yy+2,(xx+4,yy+7,xx+4,yy+12))
            end()
    else:
        line(gold,3.5,-71,130,(-74,176,13,201,67,122))
        pearl(-14,174,18)
        pearl(-14,174,13,'31868e')
    push(-18,97,3-14*lift if night else 4-10*lift)
    C.translate(18,-97)
    face(t,.91-.28*glance,.73-1.58*glance if night else .33-1.12*glance,blink(t,.94,4.79,5.09),1.04 if night else 1.08,'e7a36e' if night else 'ffb479','a64b37','41888b' if night else '918239',.59*sin(lift*pi),smile,not night)
    glow('ffe6a4',78,27 if night else 8,41,(.46 if night else .26)*sin(pi*lift))
    if not night:
        for k in range(3):
            line('f29c4e',1.2,-109+4*k,-7,(-75,-18,-74+3*k,-52,-35,-71))
    pearl(-83,45,6)
    if night:
        spark(35,-42,8,sun)
        oval('876050',-36,53,1.7)
        push(-85,55,6*sin(3*t))
        line(gold,2,0,-6,(0,19))
        spark(0,20,11,sun)
        end()
    fill(grad(-115,0,9,-97,hair,hlight,hair),-127,14,(-141,-112,-72,-147,55,-105),(26,-66,-44,-3,-83,2),(-70,-29,-65,-34,-62,-53),(-81,-15,-102,1,-139,3),(-121,-6,-100,-36,-97,-41),s=ink,w=2)
    fill(hair,42,-94,(59,-47,96,-40,120,-11),(114,-89,92,-102,42,-111),s=ink,w=2)
    for i in range(13):
        line(a('fba966',.24),.6+i%3*.32,-126+i*3,6-i*3,(-84,-43-i*2,-71,-109+i*3,46,-103))
    if night:
        fill(grad(0,-163,0,-77,'435d91',coat),-154,-38,(-139,-178,81,-190,124,-53),(58,-97,-11,-129,-154,-38),s=ink,w=3)
        line(gold,4,-151,-46,(-25,-135,63,-104,124,-60))
        for i in range(-3,4):spark(7+i*27,-123+i*i*2,6.3,sun)
        pearl(7,-98,13)
        pearl(7,-98,9,'258c91')
        for i in range(6):
            curl(-108-i*5,63+i*22,34,.49,hair,'3e2232',hlight,(-1)**i)
            if i%2:
                pearl(-107-i*5,65+i*22,3.8)
        ribbon(-144,187,-22,.55,t,'883928','f0ad59')
    else:
        push(-33,-97,-13)
        fill(grad(-137,0,131,0,'7c1d1c','bd3921','e25b29'),-126,27,(-180,-11,-129,-68,-39,-60),(59,-57,151,-17,123,19),(-20,-3,-98,26,-126,27),s='50201a',w=2.5)
        line('672016',11,-99,21,(-28,7,44,3,117,16))
        line('e7823c',2,-99,18,(-28,4,44,0,117,13))
        for i in range(19):
            u=i/18
            line('f2a463',1.4,-95+u*204,16-13*4*u*(1-u)-3*u,(-90+u*204,15-13*4*u*(1-u)-3*u))
        pearl(-65,10,9)
        for i in range(5):
            push(-65,10,-64+i*29)
            fill(gold,0,-7,(-4,-24,2,-28),(6,-18,0,-7))
            end()
        end()
    end();end()
    if night:
        orrery(t)
        flyingfish(t)
    else:
        glow('ffc266',570,216,322,.23+.07*sin(2*t))
        box(grad(0,482,0,570,'e19742','a3391c','6e231e'),568,477,455,128,14,ink,3)
        for i in range(40):line('f4b96c',1.3,580+i*10,485,(584+i*10,485))
        line('44211b',12,717,473,(718,439,792,439,797,473))
        for x in [619,872]:
            box('55241c',x,475,43,94,4,ink,3)
            box(gold,x+7,493,28,27,4,'703314',2)
            pearl(x+21,504,8)
        push(789,454,-26+5*sin(5*t-.65))
        line('593325',2.3,0,0,(2,32))
        box('b95e2a',-19,19,38,57,6,'492520',2)
        box('e9ac5c',-14,24,28,47,5,'724120')
        oval('632513',0,28,4,s=sun)
        for j in [-1,1]:
            line('a24e23',2,0,62,(j*6,39))
            line('a24e23',1.8,j*6,45,(j*11,42))
        end()
    end()
    dust(t,18)

def express(t):carriage(t,False)
def celestial(t):carriage(t,True)


def brocade():
    g=Random(71)
    box(grad(0,0,0,540,'f3e9b8','f6edc7','83c3bb','4399a6'),0,0,960,540)
    for i in range(2900):
        x=g.uniform(-50,950);y=g.random()*540
        line(a(g.choice(['ba964a',milk,'43859f']),.33),g.uniform(.35,2.35),x,y,(x+g.uniform(3,160),y+g.uniform(-4,4)))
    p=fill(grad(67,128,898,244,'dfb258','fff0ae','d49744','fff0aa','c08737'),30,260,(162,-27,759,-110,933,238),(638,451),(567,377,412,374,342,458),s='fff4b6',w=3)
    clip(p)
    for i in range(6400):
        x=g.random()*960;y=g.random()*490
        v=g.choice(['9e601d','ffedb6','fdfcd9'])
        r=g.uniform(.33,5.8)
        fill(a(v,g.uniform(.09,.46)),x-r,y,(x-2,y-r),(x+r,y-r*.46),(x,y+r))
    for j in range(18):
        push(491,587,-51+6*j)
        line(a('71471e',.16),1.6,0,0,(0,-634))
        line(a(milk,.62),1,2,0,(2,-634))
        end()
    end()
    for j in range(20):
        for k in range(6):oval(None,18+sin(2.39*j)*1050,418+j*9,89+k*12,18+k*2,a('fcf7c5',.59),1.4)

def iris(x,y,d,s):
    push(x,y,d,s)
    line('476d49',6,0,0,(8,134,-7,180,9,316))
    for j in [-1,1]:
        push(1,236,j*13,j,1)
        fill(grad(-32,0,83,-19,'326c62','cad38c','498363'),-7,0,(-8,-126,7,-198,86,-285),(39,-210,13,-121,9,0),s='51775a')
        line(milk,1,-3,-3,(2,-114,16,-196,86,-285))
        end()
    for j in [-2,2,-1,1,0]:
        push(0,0,j*37+9*j,1,(.83+.13*sin(j)))
        fill(grad(-33,0,30,-8,'1e285b','5451af','8075c5','252960'),0,7,(-19,-31,-44,-64,-22,-71),(-11,-80,-18,-104,8,-92),(18,-105,34,-55,26,-41),(18,-27,10,-19,0,7),s='e7c798',w=.86)
        fill(grad(0,-56,0,-3,'5b4ca6',milk,sun),0,0,(-3,-26,-14,-27,-17,-48),(-3,-33,8,-22,11,-41),(7,-11,5,-19,0,0))
        for k in range(7):
            line(a(milk,.57),.65,0,0,(k*2-3,-40,k*6-19,-61,k*5-15,-86+7*abs(k-3)))
        end()
    for j in [-1,1]:
        push(0,0,12*j,j,1)
        fill(grad(0,0,74,43,'fff2cd','393fa0','302873'),0,1,(41,-39,60,-10,71,24),(89,48,51,31,47,25),(33,18,38,3,0,1),s=milk)
        fill('f4ba37',0,1,(29,-9,37,-14,58,12),(22,-6,22,2,0,1))
        for k in range(4):
            line(a(milk,.62),.65,25,-5,(47,-5+k*2,52,4+k*5,64+k*3,29))
        end()
    end()

def koi(t,x,y,d,r):
    push(x,y,d,r)
    # The trailing lobes follow the bank with different delays.
    push(-38,0,19*sin(6*t)-12*exp(-((t-3.18)/.29)**2))
    fill(grad(-91,0,-39,0,'ef8346','fff2d0','b9371b'),10,0,(-34,-4,-41,-43,-91,-41),(-68,-33,-80,-10,-51,-2),(-73,-1,-72,27,-88,42),(-51,39,-37,9,10,0),s='ad642c')
    for j in range(14):
        v=(j-7)*5.5
        line(a('9b5726',.55),.86,-20,1,(-52,v*.42,-76,v))
    end()
    push(6,-17,-3+5*sin(6*t-.6))
    fill(grad(0,-30,0,4,'ef8652','ffedc5'),38,-8,(18,-39,6,-23,-7,-23),(-2,-11,-26,-8,-28,15),(40,15),s='ab6533')
    for j in range(8):
        line('d68536',.9,30-6*j,5,(17-4*j,-19+max(0,j-4)*5))
    end()
    p=fill(grad(0,-35,0,38,'be672e','ffde98','fff6d9','d49554'),-62,0,(-12,-2,33,-75,95,-6),(110,8,29,64,-23,16),(-45,3,-55,6,-62,0),s='ab5626',w=1.2)
    clip(p)
    for xx,yy,r in [(36,-29,18),(14,-10,21),(26,8,11),(4,11,8),(-41,2,17),(78,-21,19)]:oval('d64a22',xx,yy,r)
    for j in range(14):
        for i in range(5):
            x0=-47+j*7;y0=i*10-26+4*(j%2)
            line(a('b68237',.65),.87,x0,y0,(x0-9,y0+6,x0,y0+10))
    for i in range(7):
        k=exp(-((t-2.75-.061*i)/.1)**2)
        spark(45-i*7,-12+7*sin(i),7*k)
    end()
    fill('b93820',91,-8,(101,-3,96,6,92,6),(96,0,89,0,87,-1))
    for i in [-1,1]:
        line('a55827',1.4,92,i*4,(104,i*14,83,i*17,78,i*21))
    line('ad5e2c',1.65,58,-16,(51,13,73,18))
    oval('483120',78,-6,5.8,s=sun,w=2)
    oval(milk,79,-8,2)
    push(56,9,12*sin(t*7),1,.98+.28*sin(t*6-.61))
    fill(grad(0,0,-36,41,'e86831','fff9d3'),0,0,(-20,-7,-39,1,-48,33),(-34,26,-9,27,0,0),s='98562a')
    for j in range(6):line('d59f5b',.8,-4,2,(-14,2+j*2,-43+j*5,28-j*1.68))
    end()
    end()

def profile(t,classic,lift):
    # Face looking toward local left.
    dark='1f1319' if classic else '302337'
    skin='ffb18d' if classic else grad(-101,-13,57,62,'fff2d2','f9dbb3','dc906f')
    edge='603031' if classic else '935432'
    if classic:
        oval(dark,60,-121,83,82)
        oval('17111a',56,-129,69,58)
        fill('9b3230',-11,-125,(22,-83,74,-72,116,-107),(119,-94),(85,-58,31,-61,-14,-111),s=ink)
    else:
        for i in [1,-1]:
            oval(dark,106,-19+i*40,57,46)
            for j in range(15):
                oval(None,123-j*.56,-20+i*40,44-j,42-j,a('ce9854',.36),.72)
        for j in range(5):
            line(dark,.95,106,-48,(153,-153,218,-13,129,1+j*4))
    oval(dark,10,-5,112,116,ink,1.5)
    p=fill(skin,5,-96,(-27,-105,-88,-73,-88,-15),(-87,-4,-82,0,-89,7),(-92,16,-104,24,-110,28),(-114,33,-102,34,-99,38),(-96,43,-102,47,-99,50),(-101,60,-95,64,-95,68),(-96,83,-87,89,-78,89),(-38,95,-16,99,-8,109),(1,116,12,139,11,167),(76,137),(41,77,55,69,67,57),(82,-46,42,-95,5,-96),s=edge,w=1.1)
    clip(p)
    if not classic:
        glow('f27b5a',-51,34,41,.4,23)
        glow('dc6f3a',-92,45,25,.44)
    fill('df826a' if classic else a('d88762',.47),-37,88,(26,50,22,42,30,43),(3,77,4,92,14,118))
    end()
    line(edge,1,-99,36,(-94,36,-92,38))
    lid=blink(t,1.41,3.92,5.47)
    eye(-60,6,16 if classic else 8,-22 if classic else -15,7.3 if classic else 10,'37241c',.76,.84-1.59*lift,lid,lashes=3)
    fill(dark,-80,-17,(-67,-32,-52,-28,-29,-6),(-52,-21,-68,-25,-80,-17))
    fill('b62f27',-101,48,(-96,44,-93,45,-83,49-3*lift),(-93,66,-100,57,-100,53),(-95,49,-91,51,-88,50))
    line('82231c',1,-100,50,(-93,50,-81,48-2*lift))
    oval(milk,-96,54,1.6,.8)
    fill(dark,-90,-18,(-102,-79,-75,-118,-16,-118),(56,-137,121,-85,111,-1),(108,36,83,63,57,80),(10,65,-37,31,-43,-46),(-61,-48,-82,-36,-90,-18))
    fill(dark,-50,-48,(-76,-42,-27,1,-1,8),(-31,-17,-35,-28,-33,-59))
    fill('ffb58c' if classic else 'f6cd9f',8,28,(30,5,52,24,33,46),(20,63,5,51,1,48),s=edge)
    line('b1563e',1.5,12,35,(30,16,38,34,19,42))
    if not classic:
        for j in range(36):
            line(a('d8ac73',.43),.66,-54+j*.62,-58-j*.9,(-42+j*.5,-9,27,46-j*3,106,-16-j*1.9))
        for i in range(6):
            line(dark,1,-83,-47,(-107-i*2,-37,-85,-4,-129,2-i*2))
        line(dark,1.4,-24,-75,(44,-2,-43,21,6,67))
        line(dark,.85,-19,-81,(51,-8,-45,29,18,78))
    else:
        line('64303c',1.7,-80,-50,(-9,-146,87,-83,99,-35))
        line('632b3e',1.2,-43,-59,(-8,-14,46,4,105,-17))
    counter=6-16*lift if classic else 15-24*lift
    push(17,51,counter-4*sin(t*3))
    pearl(0,0,4)
    line(gold,1.6,0,0,(0,26))
    pearl(0,29,6)
    end()
    if classic:
        line(gold,3,-4,-78,(153,-127))
        pearl(153,-127,7)
        blossom(98,-91,26,4,'f7cb83','b44a30')
    else:
        push(95,-50,24)
        fill(grad(0,-28,0,4,'fbdd85','b47127'),-32,0,(-38,-46,36,-44,33,-1),(22,-7,-17,-8,-32,0),s='825328')
        for j in range(-4,5):
            line(sun,1.1,j*6,-6,(7*j,-19-(4-abs(j))*2))
        for j in [-1,0,1]:pearl(j*17,-14+(abs(j)*3),4.6,'3686ac')
        end()
        blossom(89,-18,27,-6,'fff3c9','d59948')
        blossom(111,-38,19,-2,'f3c888','e6a647')
    # The beads hang under gravity. The silk tips respond after the beads.
    lag=(7*sin(3*t-.6) if classic else 5*sin(2*t-.7))
    push(109,-24 if not classic else -91,counter+lag)
    for j in range(11):
        pearl(0,8*j,3 if j%2 else 4,'ecbe59' if classic else '4889aa')
    push(0,82,lag*.78)
    C.translate(0,-82)
    for j in range(-5,6):line('b74328' if classic else '365b98',1.6,0,82,(j*1.2,125+sin(j)*3))
    end();end()

def mineral(t):
    backdrop('brocade',brocade)
    q=(t-.8)/4.35
    glance=max(0,min(1,q+.042))
    up=4*glance*(1-glance)
    push(605,218+6*sin(2*t),0,1.18)
    push(0,131,-15+24*up)
    C.translate(0,-131)
    profile(t,False,up)
    end()
    p=fill(grad(-118,209,201,292,'ffefbf','f8ecd0','f0d1a1'),-142,367,(-101,189,-27,177,57,105),(117,87,118,129,133,143),(193,165,200,237,278,329),s='674533',w=1)
    clip(p)
    for i in range(8):
        push(25+i*26,319,-48+i*12,.4)
        iris(0,-212,8,1.2)
        end()
    end()
    for i,col in enumerate(['29416f','fff5da','4f5e97','e3b962']):
        line(col,[31,21,8,1.8][i],108,118,(-6,124,-61,252,-89,317))
    for i in range(19):
        u=i/21
        xx=108*(1-u)**3-18*u*(1-u)**2-183*u*u*(1-u)-89*u**3
        yy=118*(1-u)**3+372*u*(1-u)**2+756*u*u*(1-u)+317*u**3
        oval('ffe9a3',xx,yy,2.2)
    end()
    for x,y,d,s in [(35,295,11,1.2),(242,391,-13,.88),(903,290,9,1.23),(742,478,12,.79)]:
        iris(x,y,d+2*sin(2*t+x),s)
    # Occlude a full-size fish at the pond instead of scaling it to a point.
    x=153+261*q
    y=569-1656*q*(1-q)
    v=degrees(atan2(1656*(2*q-1),261))
    for u,onset in [(166,.72),(401,4.41)]:
        for j in range(3):
            p=(t-onset-j*.16)/1.48
            if 0<p<1:
                oval(None,u,450,167*p,31*p,a('fff8ce',1-p),2.5)
                oval(None,u,451,161*p,29*p,a('17677c',.56*(1-p)),1.6)
    if .76<t<5.3:
        # Short broken strokes of reflected red, strictly below the meniscus.
        for j in range(9):
            k=max(0,1-abs(y-448)/210)
            X=x+16*sin(6*t+j*4)
            Y=455+5*j+sin(5*t+j)
            line(a('b7512a' if j%3 else 'ffedb7',(.46-.044*j)*k),2.75,X-24,Y,(X+22,Y))
        push()
        C.clipRect(sk.Rect.MakeXYWH(0,0,960,450))
        koi(t,x,y,v,1.10)
        end()
        if abs(y-450)<158:
            p=1-abs(y-450)/158
            oval(a('e5f6dc',.85*p),x,451,58,6*p)
    for u,onset in [(164,.86),(395,4.46)]:
        f=(t-onset)/.74
        if 0<f<1:
            for side in [-1,1]:
                push(u,450,0,side*(.65+.53*f),sin(pi*f))
                fill(grad(0,0,0,-45,'498f97','afdbbf','fffed8'),5,0,(31,-8,25,-41,59,-53),(42,-29,52,-24,64,-31),(51,-5,79,-11,93,-2),(46,4,17,3,5,0),s='fff3bf',w=1.3)
                line('fffcd9',1.5,17,-3,(44,-9,33,-27,51,-42))
                end()
    for u,onset in [(163,.86),(400,4.47)]:
        for i in range(17):
            p=(t-onset-.07*(i%6))/1.08
            if 0<p<1:
                X=u+(91 if u>300 else 149)*p*sin(i*4)
                Y=449-602*(p-p*p)*(.4+.6*abs(cos(i)))
                push(X,Y,24*sin(i*4)*(1-2*p),sin(p*pi)**.42)
                fill(grad(0,-9,0,5,'88cbbb','fef6cc'),0,-10,(-16,12,14,11,0,-10),s='fff6cf')
                oval('fffdea',-1,0,1.6)
                end()
    iris(109,456,6+3*sin(t*2),.91)
    iris(941,459,-14+2*sin(t),1.17)
    dust(t,26,sun)


def dusk():
    box(grad(0,0,0,540,'372443','9f475b','ea6958','ffaf66','8c4054','40213a'),0,0,960,540)
    glow('ff9d5b',652,290,291,.76)
    oval('ffdf96',651,254,42)
    g=Random(48)
    for i in range(69):
        x=g.random()*960;y=g.random()*320
        oval(a('ff936d',g.uniform(.08,.26)),x,y,g.uniform(33,143),g.uniform(3,16))
    for j in range(4):
        points=[]
        for i in range(30):
            x=i*35
            points.append((x,256+sin(x*.011+j)*28+j*28+g.uniform(-14,14)))
        fill(['ab4f55','833d4d','633048','3b1e37'][j],0,375,*points,(960,368))
    dark='31172a'
    for j in range(3):
        push(792,276-j*44,0,1-j*.14,1)
        box(dark,-47,0,94,63)
        for i in range(6):
            box('ff914b',-39+i*14,12,7,19)
        fill(dark,0,-49,(-22,-13,-82,-4,-107,-17),(-86,4,-73,7,-39,7),(43,7),(73,7,92,0,108,-17),(70,-4,22,-16,0,-49))
        line('cf6747',2,-107,-17,(-83,5,57,14,108,-17))
        end()
    line(dark,3,792,124,(792,152))
    for i in range(4):oval(dark,792,131+i*6,3+i,3)
    box(grad(0,360,0,540,'ab4f53','582342'),0,360,960,190)
    for j in range(520):
        x=g.gauss(649,104) if j%2 else g.uniform(0,950)
        y=g.uniform(360,540)
        line(a('ffb15c',g.uniform(.11,.67) if abs(x-645)<62 else .12),g.uniform(1,4),x,y,(x+g.uniform(2,40),y))
    for x in range(0,1000,129):
        box(dark,x,424,18,116)
        box('4a2027',x+7,448,121,13)
        box('572526',x+25,501,92,13)
        line(dark,8,x+22,488,(x+66,469),(x+110,488),(x+66,511),(x+22,488))
    box('3b1920',0,413,960,18,0,dark,2)
    box('a14b32',0,413,960,4)
    for side in [0,1]:
        push(960*side,0,0,1-2*side,1)
        box('432023',0,0,90,540)
        for i in range(5):
            for k in range(3):box('b9563c',7+26*k,20+i*92,18,83,1,'1c1019',3)
        box('251221',85,0,30,540)
        line('924331',3,113,0,(113,540))
        end()
    oval(None,486,325,459,443,'2d1420',85)
    oval(None,486,325,408,406,'703024',6)
    for j in range(6):
        x=g.uniform(403,958)
        y=g.uniform(-11,65)
        line('471725',7,961,-13,(766,49,626,-23,x,y))
        for i in range(34):
            X,Y=g.gauss(x,65),g.gauss(y,36)
            blossom(X,Y,g.uniform(5,17),i*81,g.choice(['f49b7d','db5455','b23c46']),'9c2936',5)

def lantern(x,y,r,t):
    push(x,y,6*sin(t*2+r),r)
    glow('ff8a32',0,0,86,.68)
    fill(grad(0,-40,0,38,'e63a25','fb6336','ffd455'),-24,26,(-27,4,-47,-35,-29,-38),(-4,-43,31,-42,34,-31),(39,-12,22,17,24,27),s='ae3824',w=1.4)
    for j in [-1,1]:line(a('ab3828',.63),1,j*16,-38,(j*21,-22,j*11,24))
    oval('ffdf5d',0,27,24,5,'c8461b',2)
    glow('ffe076',0,22,28,.67)
    if r>.5:
        line('ffb24c',1.5,-34,-32,(0,-38,33,-32))
        for j in range(3):
            line('de6833',1.2,-22+j*16,-7,(-14+j*16,5,-6+j*16,-7))
        k=5*sin(12*t)
        fill('fffad1',0,27,(-7,27,-3,21,1+k,11),(-1,19,12,26,0,27))
    end()

def palace(t):
    backdrop('dusk',dusk)
    lift=ease(t,.51,2.61)-ease(t,3.58,5.29)
    look=ease(t,1.9,4.9)
    for i in range(15):
        base=152+(114*i)%686
        x=base+23*sin(i+t*1.34)
        u=(t*.1+i*.27)%1
        if 577<base<731:continue
        lantern(x,399-472*u,(.19+.27*abs(sin(i)))*ease(u,0,.11),t+i)
    lx=591+22*t+7*sin(t*1.8)
    ly=457-68*t+4*cos(t*2)
    for i in range(8):
        u=lx+14*sin(t*3+i*7)
        line(a('ffbc67',.49-.03*i),2.3,u-16,365+i*6,(u+22-i,365+i*6))
    lantern(lx,ly,1.07-.06*t,t)
    push(351,229+3*sin(1.67*t),0,-1.02,1.02)
    push(0,132,-6+16*look)
    C.translate(0,-132)
    profile(t,True,look)
    end()
    edge='68242a'
    fill('ed9452',-145,379,(-98,220,-52,177,-11,117),(68,92),(131,107,159,207,208,359),s=edge,w=1.8)
    fill('c04733',-134,338,(-78,170),(-37,129),(66,267),(32,343),s=edge,w=1.6)
    fill('ffe4aa',-10,115,(-72,179),(-90,246),(5,142),s=edge)
    fill('f7bc6b',74,83,(0,120,-50,189,-91,258),(-39,132,32,121,72,68),s=edge)
    fill('de6845',88,104,(8,135,-30,173,-90,264),(-47,183,4,124,72,82),s=edge)
    fill('9b2828',-120,247,(23,207),(71,258),(-141,316),s=edge)
    fill('ee8569',177,191,(89,165,80,295,-9,253),(21,297,110,351,190,318),(241,348,258,296,177,191),s=edge,w=1.6)
    line('fff1be',3,215,279,(112,297,89,265,32,281))
    for i in range(5):blossom(145-i*21,228+9*i,10,22*i,'f8b269','e37538',5)
    end()
    # The wrist follows the fan handle. Folds radiate from the moving cuff.
    x,y=539-74*lift,486-17*lift
    lag=ease(t,.68,2.78)-ease(t,3.75,5.46)
    fill('f4a65d',294,558,(393,432,x-97,y+39,x-52,y-5),(x+17,y+65),(x+44,y+72,x+36,500,642,593),s=edge,w=1.5)
    fill('f47b65',336,580,(396,487,x-95,y+51,x-40,y-17),(x-16,y+22),(432,537,428,488,425,581),s=edge,w=1.5)
    line('ffd899',3,x-47,y-8,(x-54,y+17,405-37*lag,517+16*lag,367,562))
    line('be473c',1.4,x-57,y+9,(x-74,y+42,408-27*lag,501+23*lag,369,565))
    angle=16-27*lift+2*sin(2*t)
    push(x,y,angle)
    fill('ffb18d',-33,28,(-41,3,-20,-28,2,-26),(16,-25,22,13,8,23),(-17,23),s=edge)
    line('ffe79c',3,-34,24,(-29,12))
    line('772a24',9,0,31,(0,-124))
    line(gold,3,-1,30,(-1,-123))
    oval(a('792724',.23),-4,-117,96)
    oval(grad(-95,-119,80,-100,'ffc37e','fff2b8','ffdf98'),0,-123,96,96,edge,4)
    for j in range(-10,11):
        h=sqrt(86*86-(j*8)**2)
        line(a('ae5b2b',.14),.8,j*8,-123-h,(j*8,-123+h))
    oval(None,0,-123,87,87,'de7540',1.7)
    for i in range(54):
        v=i*tau/54
        line('a05a36',1,92*cos(v),-123+92*sin(v),(96*cos(v+.025),-123+96*sin(v+.025)))
    line('794023',3,-52,-57,(-47,-109,17,-81,52,-176))
    line('794023',2,-26,-91,(-42,-119,-33,-169))
    line('794023',1.6,-34,-116,(-60,-132,-54,-156))
    line('794023',1.7,-33,-115,(39,-163))
    line('794023',1.8,-3,-105,(11,-99,23,-104,32,-109))
    line('794023',1.4,32,-140,(21,-159,20,-168))
    for u,v in [(20,-167),(32,-108),(-53,-150),(-37,-169),(52,-176)]:
        oval('be3431',u,v,4.5,5.8,'85272c')
        oval('ffc28a',u-1,v-2,1.6)
    for j in range(7):
        push(-33+j*12,-115-8*j,19*j)
        fill('676b3b',0,0,(-13,-6,-9,-16),(2,-11,0,0))
        end()
    for i,(u,v) in enumerate([(-33,-153),(-23,-123),(22,-101),(27,-144),(43,-158),(9,-119),(-29,-86)]):
        blossom(u,v,[15,11,17][i%3],i*29,'ee725b','b63335',5)
    pearl(0,-27,7)
    push(0,29,-angle+6*sin(3*t)+190*(lag-lift))
    line(gold,2,0,0,(0,16))
    pearl(0,1,5)
    pearl(0,11,6,'bd3430')
    for i in range(-4,5):
        line('b22925' if i%2 else '81242b',1.8,0,15,(i*.77,22,i*1.49+4*sin(4*t-.73),29+cos(i)))
    line('ffbc55',1.8,-2,18,(3,18))
    end()
    # The fingers and thumb rotate with the handle, never crossing the rim.
    for i in range(4):
        push(-8+i*2,-17+i*9,-8+i*3,1-i*.056,1)
        fill('ffb18d',0,0,(14,-4,30,-2,29,4),(28,10,10,9,1,9),(-6,9,-6,1,0,0),s=edge)
        line('ffe6ad',1.45,17,1,(22,1))
        end()
    fill('ffbd99',-23,-9,(-21,-18,-6,-26,10,-24),(18,-22,10,-16,4,-14),(-5,-10,-6,-3,-13,0),s=edge)
    end()
    for i in range(10):
        u=(t*.189+i*.31)%1
        if i in (5,9):continue
        push(812-i*37+64*sin(u*6+i),u*656-58,369*u+68*i,1,.56*cos(8*u+i))
        fill('ffc1a1',0,16,(-19,-11,-11,-20,0,-10),(12,-21,20,-8,0,16))
        end()

def stage():
    box(grad(0,0,0,540,'172945','404971','284259'),0,0,960,540)
    for i in range(18):
        x=i*62
        box(grad(x,0,x+52,0,'263752','53618a','364665'),x,0,60,540)
        line('657099',2,x+11,0,(x+11,540))
    for i in range(3):
        oval(None,491,314,392+i*24,328+i*22,'d58045',9)
        oval(None,491,311,391+i*24,327+i*22,'ffcf87',2)
    for i in range(24):
        u=i*tau/24
        x=491+415*cos(u); y=314+351*sin(u)
        glow('ffbb55',x,y,41,.8)
        oval('fff1a8',x,y,9)
    for j in [0,1]:
        push(960*j,0,0,1-j*2,1)
        for i in range(5):
            fill(grad(26*i,0,26*i+62,0,'571d33','b33345','5d2034'),-14,563,(-13,-12),(212-i*21,-12),(129-i*20,173,32-i*15,222,102-i*21,557))
        end()
    fill(a(milk,.08),658,-12,(785,-12),(496,556),(68,556))
    g=Random(123)
    for j in range(120):
        x=g.randint(0,960);y=g.randint(0,540)
        oval(a('ffde94',.1),x,y,g.uniform(1,12))

def singer(t):
    backdrop('stage',stage)
    # The 0.5 second pulse is shared with the score. Inhale before the long note.
    beat=(t-.12)*tau
    hit=ease(t,2.56,3.19)-ease(t,4.38,5.09)
    breath=exp(-((t-2.44)/.20)**2)
    syllable=(.65+.17*cos(beat*.5))*(.5-.5*cos(beat*2))**.56
    sing=syllable*(1-hit)*(1-breath)*(1-ease(t,5.31,5.8))+hit*(1.48+.048*sin(beat*5))
    sway=sin(beat*.5)*(1-hit)
    push(495+24*sway-85*hit+13*breath,211+5*sin(beat)-9*hit-7*breath,0,-1.39,1.39)
    dark='9e4c28';mid='e58037';light='ffcf6b'
    skin='ffab76';shadow='d67553'
    oval(dark,0,15,142,127)
    for i in range(9):
        u=i*pi/8
        curl(127*cos(u),32+68*sin(u),degrees(u)*2,1.05,dark,mid,light,(-1)**i)
    fill(skin,-223,250,(-214,124,-107,159,-61,133),(-40,120,-43,104,-44,51),(42,70),(24,126,53,136,79,141),(144,150,160,172,167,252),s='904935',w=1.35)
    fill(shadow,-42,67,(-42,107),(-22,132,19,131,33,118),(28,79))
    p=fill('fff1ce',-160,296,(-154,226,-128,161,-126,147),(-105,144),(-99,191,-99,201,-98,202),(-60,177,-18,190,10,212),(30,183,57,179,89,192),(94,151),(109,150),(129,224,153,237,124,298),s='954e42')
    clip(p)
    for i in range(43):
        oval('281e23',-157+i%9*36+(i//9%2)*16,151+i//9*27,10.5)
    end()
    line(milk,2,-79,140,(-7.5,202,64,140))
    for i in range(20):
        u=i/19
        pearl(-79+143*u,140+31*4*u*(1-u),4.5,'fff6ca')
    push(-7,171,6*sin(beat*.5-.56)+5*hit)
    oval(gold,0,9,4,6,ink,.75)
    fill(grad(-9,0,10,0,'922030','ed4d40','ac1f29'),0,9,(-29,38,28,38,0,9),s='f3b144',w=2.5)
    line('ffeca2',1.8,-4,21,(-3,18,-1,17))
    end()
    push(-3,117,3-17*hit+6*sway+6*breath)
    C.translate(3,-117)
    face(t,.81-.54*ease(t,4.5,5.75),.45-hit*.67,blink(t,.96,2.31)*(1-hit),1,skin,shadow,'398693',sing,.71+.42*ease(t,5.35,5.78)-.55*hit,False,True)
    for i in [-1,1]:
        curl(116*i,-58,12*i,.78,dark,mid,light,i)
    fill(grad(-104,0,43,-83,dark,mid,light),-119,1,(-152,-109,-65,-169,44,-121),(124,-95,124,-47,106,-22),(76,-64,66,-63,54,-84),(1,-39,-69,-74,-90,-3),s='ad512c')
    for j in range(18):
        line(a('ffe099',.53),.85,-116+j,-17,(-93,-104+j*1.9,-16,-47-j*1.7,46,-106+j*.9))
    curl(5,-101,-14,1.62,dark,mid,light)
    curl(-81,-87,13,1.23,dark,mid,light,-1)
    curl(86,-85,-5,1.03,dark,mid,light)
    swing=9*sin(beat*.5-.5)*(1-hit)+18*sin(10*(t-4.45))*exp(-((t-4.78)/.45)**2)
    push(-82,49,swing+13*hit+10*breath)
    pearl(0,0,11,'fff8e2')
    oval(None,0,25,13,18,'8b4123',5)
    oval(None,0,25,13,18,grad(-13,0,13,0,'f5cc65','e78227',milk),3.6)
    spark(-6,17,8)
    end()
    for i in range(3):blossom(-106-i*8,-78+i*21,24-i*2,-14+i*35,'e83949','9b1320')
    end();end()
    # Ribbed brass microphone.
    push(247,345,-6)
    shade=grad(-64,0,66,0,'583539','f7ce8b','b16839','f8da95','834527')
    line('4b2e30',20,0,57,(0,225))
    line('d4844a',8,3,61,(3,220))
    line(shade,13,-66,0,(-66,116,66,116,66,0))
    box(shade,-56,-77,112,146,43,ink,3)
    box('32252c',-46,-65,92,125,39,ink,2)
    grille=sk.Path.RRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(-45,-64,90,123),36,36))
    clip(grille)
    for i in range(-14,14):
        for s in [-1,1]:
            line(a('eeb565',.43),.83,i*6,-64,(i*6+60*s,61))
    end()
    for i in range(10):
        x=47-17*(abs(i-4.5)/4.5)**3
        line(shade,7,-x,-55+i*12,(x,-55+i*12))
    box(shade,-11,-67,21,126,9)
    for x in [-66,66]:
        pearl(x,0,12)
        line('603728',2,x-4,-4,(x+4,4))
    pearl(0,11,19)
    oval('7e3429',0,11,12,s=sun,w=1.3)
    spark(0,11,10,'ffdf85')
    sweep=ease(t,4.58,5.4)
    spark(-35+70*sweep,-43,4+14*sin(pi*sweep))
    for j in range(10):
        xx=-48+96*sweep+2*j-9
        yy=-56+j*12
        if abs(xx)<37:
            line(a('fff9cc',.95*sin(pi*sweep)),2,xx-6,yy,(xx+7,yy))
    end()
    for i in range(6):
        u=(t*.45+i*.324)%1
        if i%2: continue
        push(207-95*u+32*cos(7*u+i),300-335*u,-17+19*sin(u*6+i),sin(u*pi)*1.4)
        oval(sun,0,0,12,8)
        line(sun,4.5,9,0,(9,-43),(24,-34))
        end()
    dust(t,16)

_scenes={'107':florals,'109':harlequin,'113':chef,'202':express,'202b':celestial,'207':mineral,'214':palace,'218':singer}
def draw(c,key,t):
    global C
    C=c
    push(480,270,0,1.015+.006*t)
    C.translate(-480,-270)
    _scenes[key](t)
    end()
