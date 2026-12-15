"""Local lighting, foreground animation and water accents for Moving Pictures."""
from math import sin,cos,exp,pi,tau
from random import Random
from wilds import oval,ink,start,glow,grad,smooth,gull
from cut_worlds import motif


def glint(c,x,y,r,k,a):
    if a<=0:
        return
    glow(c,k,x,y,r*2,a*.42)
    start(c,x,y,9,r*a)
    motif(c,'star',k,k,0)
    c.restore()


def blooms(c,n,t):
    # Foreground botanical shapes have separate broadside and edge-on phases.
    k,b,wind,height={
        101:('fc593a','981d24',-222,160),106:('f1a738','ae3015',73,244),
        107:('ffd1ad','ed7a6a',-65,96),109:('ffcf8e','b84525',37,353),
        209:('f5c26a','a05529',-44,200),212:('f89058','cc4828',103,110),
        213:('fdf3d1','b94a38',-52,269),214:('ffc8a3','dc4549',-112,108),
        216:('f7d04b','8ba827',-86,160),217:('c5ed5c','4c9738',-102,60)
    }[n]
    rng=Random(n)
    for i in range(15):
        depth=.56+.07*i
        x=(rng.random()*1090+t*wind*depth)%1090-65
        y=(rng.random()*604+height+t*depth*(28 if n!=209 else -47))%650-56
        p=i*6.52+t*(1.9+.07*i)
        y+=26*sin(p)
        if n in (107,109,213,216):
            if n==107:
                x=x*.42+560
            elif n==213:
                y=398+69*sin(.012*x+i)+15*sin(p)
            else:
                x*=.32
        if n==101:
            y=405+49*sin(.02*x+i)+19*cos(p)
        if n==217:
            x=90+x*.36
        if n==106:
            y=387+99*cos(.005*x+2*i)+24*sin(p)
        if n==214:
            x=528+.46*x
        size=(4 if n in (109,209,212,213) else 8)*depth
        start(c,x,y,p*29,size,size*(.14+.86*abs(sin(p))))
        if n in (101,106,216,217):
            motif(c,'leaf',k,b,t)
            ink(c,'ffe4ae',(-1,0),(1,0),w=.07)
        else:
            ink(c,b,(-1.7,0),(-1,-1.3,.22,-1.38,.88,-.59),(1.49,.15,.21,1,-1.7,0))
            ink(c,k,(-1.7,0),(-.98,-1,.38,-1.16,.97,-.38),(.18,-.41,-.87,.16,-1.7,0))
        c.restore()


def water(c,n,t):
    # A different rhythm and break-up for paper, wash, metallic foil and night water.
    x,y,k={
        104:(637,461,'fff6cd'),105:(498,488,'ffcf58'),108:(483,448,'71f9f2'),
        111:(684,474,'ffe6a1'),112:(695,426,'ffd088'),201:(521,459,'fff3c8'),
        203:(576,452,'ffd299'),206:(714,509,'ffecab'),207:(298,474,'fff1b0'),
        212:(431,429,'fffcdb'),215:(367,321,'e7c389')
    }[n]
    rng=Random(n)
    if n==111:
        t=int(t*12)/12
    for i in range(50):
        u=x+rng.uniform(-257,230)
        v=y+rng.uniform(-21,23)
        v+=3*sin(4*t+i)
        a=max(0,sin(2.7*t+i*2.84+u*.01))**5
        if a==0:
            continue
        u+=10*sin(t*2+i)
        if n==112 and abs(u-(314+55*t))<280:
            continue
        if n==212 and abs(u-(166+91*t))<162:
            continue
        if n==203 and abs(u-634)<182:
            continue
        if n==104 and u>789:
            continue
        if n==201:
            ink(c,k,(u,v),(u+9,v-5,u+26,v-4),(u+9,v+1),a=a*.94)
        else:
            oval(c,k,u,v,rng_width(i)*a,1.2,a=.85*a)
            if i%5==0:
                glint(c,u,v,6,k,a)
    if n==104:
        # The beam grazes the sea as it sweeps away from the viewer.
        a=max(0,cos(2.6*t))**6
        ink(c,'ffdf88',(124,274),(481,235+52*sin(2.6*t)),(481,300+52*sin(2.6*t)),a=.105*a)
        glint(c,124,274,14,'fff2ae',a)
    elif n in (105,112,215):
        for j in range(5):
            u=x-170+71*j
            v=y+16*sin(j*37)+(37 if n==112 else 0)
            f=(t*.83+j*.72)%1
            oval(c,k,u,v,44*f,6*f,a=.81*(1-f),w=1.3)
    elif n in (111,207):
        for i in range(24):
            v=(t-4.24-.015*i)/.91
            if 0<v<1:
                xx=(790 if n==111 else 155)+v*(i-12)*8
                oval(c,k,xx,462-4*v*(1-v)*(25+7*(i%8)),3*(1-v),5*(1-v),.95)
    elif n in (108,203,212):
        for i in range(3):
            if n==108:
                a=smooth((t-1.57)/.4)*smooth((3.3-t)/.52)
                u=284+(t-1.6)*208+i*24
                v=78+(t-1.6)*64+i*7
                ink(c,'d4fff8',(u-83,v-25),(u,v),w=1.1,a=a*.55)
                glint(c,u,v,5,'affeeb',a)
            else:
                gull(c,170+t*31+i*35,150+i*11+10*sin(t+i),5*t+i,.43-.055*i,'677776')


def rng_width(i):
    return 5+2.3*(i%7)


def paper_wake(c,t):
    # Draw on twos, following the same two trajectories as the folded paper.
    t = int(t*12+.0001)/12
    if 1.75<=t<3.5:
        q = (t-1.75)/1.75
        x = 327+310*q+233*smooth((q-.66)/.34)
        y = 228-32*sin(tau*q)+12*sin(15*t)
        x -= 335
    elif 3.5<=t<4.62:
        q = smooth((t-3.49)/1.12)
        rise = smooth((t-3.62)/.93)
        x = -141*(1-q)+(433-36*rise)*q-146
        y = 418-95*rise-59-162*(1-q)-83*sin(pi*q)
    else:
        return
    for i in range(3):
        dx = 18*sin(t*13+i)+9*i
        v = y+14*i-6
        ink(c,'352920',(x-66-dx,v+9),(x-28-dx,v-3,x-6-dx,v),
            w=1.4+i*.35, a=.82*(1-smooth((t-4.37)/.25)))
        ink(c,'b35338',(x-77-dx,v+12),(x-73-dx,v+11),w=2.1,a=.78)


def landscape(c,key,t):
    if key=='220b':
        if t>=3.5:
            t = int(t*12+.0001)/12
            lift = smooth((t-3.58)/.87)
            rise = smooth((t-4.83)/.71)
            dt = max(t-4.5,0)
            x = 439-37*lift-6*rise
            y = 468-112*lift+19*sin(21*dt)*exp(-8*dt)-15*rise
            for i in range(5):
                u,v = x+8+4*i,y+33-i*2.6
                ink(c,'302621',(u,v),(u+2,v+4.8),w=1.4,a=.9)
        return
    if key=='220':
        return paper_wake(c,t)
    from cut_air import surface
    surface(c,key,t)
    n=int(key[:3])
    if n in (101,106,107,109,209,212,213,214,216,217):
        blooms(c,n,t)
    if n in (104,105,108,111,112,201,203,206,207,212,215):
        water(c,n,t)
    if n==102:
        # Hold the snowy layer on twos like the felt actors.
        t=int(12*t)/12
        for i in range(48):
            x=626+(i*59+16*sin(i+t)+10*t)%264
            y=(i*31+(33+10*(i%3))*t)%255
            a=smooth(y/40)*smooth((255-y)/36)
            oval(c,'fffbee',x,y,1.3+i%4,a=a*.94)
            if i%7==0:
                glint(c,x,y,8,'f7ffff',a*.88)
    elif n in (103,113):
        # A gust of flour breaks up after the catch / the theft.
        for i in range(53):
            p=(t-(4.29 if n==103 else 3.8)-i*.009)/1.11
            if 0<p<1:
                x=(637 if n==103 else 586)+p*(i-26)*6
                y=(414 if n==103 else 361)-sin(p*pi)*(39+i%9*8)+p*28
                oval(c,'fff0b8' if i%3 else 'c76f35',x,y,(2+i%4)*sin(p*pi),a=.88)
        for i in range(3):
            x=726+i*32
            for j in range(8):
                p=(j/8+t*.56+i*.32)%1
                glow(c,'fff5d6',x+18*sin(p*7+i+t),417-p*137,15+25*p,.104*sin(pi*p))
    elif n==110:
        for j,k in enumerate(['7dbcd8','70d9bf','c3adff','ffc393','f9e471']):
            for i in range(3):
                f=(t*.51+i*.28-.06*j)%1
                oval(c,k,122+j*179,474+4*sin(j),92*f,12*f,.71*(1-f),1.9)
                glint(c,122+j*179+68*cos(t*2+j),463,10,k,max(0,sin(3*t-j*.81)))
    elif n==202 and key=='202b':
        for j in range(3):
            p=(t*.32+j*.28)%1
            x=818-225*p
            y=38+j*41+70*p
            glow(c,'ffe081',x,y,22,.41*sin(p*pi))
            ink(c,'ffe080',(x,y),(x+65,y-20),w=1.36,a=.79*sin(pi*p))
            glint(c,x,y,9,'fff7c4',sin(pi*p)**2)
    elif n in (202,210):
        # Paired reflections in the compartment window, behind the portrait.
        for i in range(2):
            p=(t*.25+.36*i)%1
            x=1164-p*583
            for offset,w in [(0,29),(34,5)]:
                ink(c,'ffedbf',(x+offset,-14),(x-139+offset,345),w=w,a=.22*sin(pi*p)**2)
            if n==210:
                gull(c,x-156,110+17*sin(t*2+i),6*t+i,.64,'573131')
    elif n==204:
        for i in range(42):
            p=(t-2.56-.014*i)/1.12
            if 0<p<1:
                a=i*2.4
                x=475+p*cos(a)*(109+14*(i%4))
                y=307+p*sin(a)*134+119*p*p
                ink(c,'ffcb66',(x,y),(x-9*cos(a),y-11*sin(a)-18*p),w=1.9,a=1-p)
                glint(c,x,y,6,'fff8ce',sin(p*pi))
    elif n==205:
        for i in range(19):
            x=545+i*11
            f=(i*.7+t*(.37+.017*i))%1
            y=f*219
            a=sin(f*pi)
            ink(c,'e3faff',(x-2,y-42),(x,y),a=a*.43,w=1.6)
            oval(c,'b2d2ea',x,y,2.4,4,a*.8)
            oval(c,'ffffff',x+.6,y+.6,1.1,a=a)
    elif n==208:
        p=smooth((t-2.4)/1.5)
        for i in range(23):
            u=643+i*13
            f=(i*.7+t*.92)%1
            v=135+f*224
            ink(c,'c4eeff',(u,v),(u-7,v+18),a=.84*(1-p)*sin(pi*f),w=2)
        for i in range(12):
            a=i*tau/12+t*.29
            radius=123+17*sin(t*5+i)
            x,y=804+cos(a)*radius,162+sin(a)*radius
            glint(c,x,y,9,'ffed90',p*(.64+.31*sin(t*4+i)))
    elif n==211:
        for j in range(3):
            p=smooth((t-2.89-.33*j)/1.18)
            x,y=680+116*p+j*29,161-88*p+36*sin(p*pi*2)
            if 0<p<1:
                start(c,x,y,17*sin(t*7),sin(pi*p))
                oval(c,'ffe185',0,0,9,6)
                ink(c,'ffe185',(7,0),(7,-30),(20,-24),w=4)
                c.restore()
    elif n in (218,219):
        for i in range(19):
            a=i*tau/19
            k='ffe79e' if n==218 else 'fff0c2'
            p=max(0,cos(4*t-i*.7))**6
            x=(482 if n==218 else 485)+(403 if n==218 else 337)*cos(a)
            y=283+300*sin(a)
            glint(c,x,y,12+i%4,k,p)
        if n==218:
            for i in range(3):
                p=(t*.88-i*.27)%1
                x=173-88*p
                y=310-159*p
                start(c,x,y,12+22*sin(6*t+i),sin(pi*p))
                oval(c,'fff0b1',0,0,10,7)
                ink(c,'fff0b1',(8,0),(8,-32),(24,-27),w=4)
                c.restore()
