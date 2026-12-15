"""Flight paths, parallax and optics for the bilingual masters."""
import sys
from pathlib import Path
from math import pi, sin, cos, exp, tau
from wilds import oval, ink, glow, smooth, start

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/nightshift'))


def flight(c,n,t):
    import story,world
    # Work in launch-pad coordinates and use the original pan, roll-off and shake.
    c.scale(144/540,144/540)
    z,x,y=story.camera(t,n)
    c.translate(x,y)
    c.scale(z,z)
    light=['ffe5a0','6fffd4','ffb142','fff4a9','503122','fff2ce','73f9ff','fbb349','ffe393'][n-31]
    mx,my,r=world.moon(n)
    # A grazing arc travels around the destination after each launch.
    for i,(begin,end) in enumerate(zip(story.TAKE,story.END)):
        dt=t-begin
        if not -.15<dt<end-begin+1.35:
            continue
        if 0<dt<.94:
            for j in range(2):
                f=(dt-j*.14)/.8
                if 0<f<1:
                    oval(c,light,story.X,story.Y+1,92*f,12*f,.74*(1-f),2)
                    for k in range(12):
                        px=story.X+(k%2-.5)*f*(111+k*11)
                        py=story.Y-4*f*(1-f)*(k%4*11+9)
                        oval(c,light,px,py,2.4*(1-f),2.7*(1-f),.88)
        # Residual points on the actual earlier path. Keep a gap at the vehicle.
        for j in range(16):
            age=.15+j*.026
            q=(dt-age)/(end-begin)
            if not .01<q<.97:
                continue
            u,v,_=story.fly(n,i,q)
            a=(1-j/16)*smooth(q*8)*smooth((1-q)*7)
            drift=age*32*sin(j*2.1+t*3)
            u+=drift
            v+=79*age*age
            if n in (32,36):
                ink(c,light,(u-5,v-4),(u+1,v),(u-5,v+4),w=1.9,a=a)
            elif n in (33,38):
                start(c,u,v,j*42+t*90)
                ink(c,light,(0,0),(-6,-7,1,-11,4,-8),(10,-6,6,-1,0,0),a=a)
                c.restore()
            else:
                glow(c,light,u,v,8,a*.49)
                oval(c,light,u,v,1.9,a=a)
        pulse=(t-end+.13)/1.37
        if 0<pulse<1:
            a=sin(pi*pulse)
            for d in (-1,1):
                radius=r+6+16*pulse
                def point(k):
                    theta=-pi/2+d*pi*(pulse*.9+.63*k)
                    return mx+radius*cos(theta),my+radius*sin(theta)
                ink(c,light,*[point(m/40) for m in range(41)],w=2.4,a=.94*a)
                glow(c,light,*point(1),18,.87*a)
                oval(c,light,*point(1),3.6,a=a)


def optics(c,key,t):
    if key=='moon':
        c.scale(2/3,2/3)
        if t<4.5:
            # A moving pixel star above the terrestrial horizon.
            p=(t-.35)/1.43
            if t>=2.25:
                p=(t-2.44)/1.57
            if not 0<p<1:
                return False
            for i in range(15):
                x=round(174-83*p+i*2)
                y=round(74+27*p-i*.65)
                oval(c,'ffe790',x,y,1.8-i*.1,a=sin(pi*p)*(1-i/15))
        else:
            q=smooth(((t-4.5)/4.5+.02)/.84)
            angle=(23+106*q)*pi/180
            x,y=111+67*cos(angle),164-67*sin(angle)
            for j in range(3):
                a=angle-.13-j*.081
                if a>23*pi/180:
                    oval(c,'ffcf67',111+67*cos(a),164-67*sin(a),2-j*.44)
            for d in (-1,1):
                a=angle+(pi if d<0 else 0)
                ink(c,'fff0aa',*[(x+16*cos(a+j*.05),y-16*sin(a+j*.05)) for j in range(-7,8)],w=1.2)
    else:
        c.scale(144/540,144/540)
        x=(-111*smooth((t/3-.12)/.64) if t<3 else
           -111 if t<6 else -111+222*smooth(((t-6)/4-.08)/.65))
        # Brass ticks on the rail mirror the moving lamp across the post.
        for d in (-1,1):
            v=d*x
            y=587+.5*v-(296 if d>0 else 0)
            u=270+.8660254*v
            color='ffb024' if d>0 else '174c62'
            if d>0:
                glow(c,'fff4ba',u,y,48,.6+.15*sin(t*9))
            else:
                oval(c,'fffad2',u,y,15,8,.88,4)
                oval(c,color,u,y,15,8,.85,2)
            for j in range(2):
                f=(t*.94+j*.5)%1
                if d<0 and t<3:
                    continue
                if d<0:
                    f=1-f
                ink(c,color,(u, y),(u+(270-u)*f,y+(439-y)*f),w=2.7,a=.4*(1-f))
                oval(c,'fff8b8' if d>0 else color,u+(270-u)*f,y+(439-y)*f,4,a=.94)


def stage(c,key,t):
    if key in ('moon','shadow'):
        return optics(c,key,t)
    if key=='reel':
        from cut_light import dew
        # Original edit list, rounded on the same 24 fps boundaries.
        n=next((k for stop,k in [(28,0),(56,21),(84,19),(576,17),(600,9),(624,18),(648,28),
                                 (666,3),(684,2),(702,1),(720,30)] if round(t*24)<stop),30)
        return dew(c,n,t)
    if key=='night-reel':
        return flight(c,31+int(t//4),t)
    if len(key)==2 and int(key)<40:
        return flight(c,int(key),t)
    from cut_worlds import world_pass
    return world_pass(c,key,t)
