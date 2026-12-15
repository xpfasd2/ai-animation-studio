"""Surface details for the locked 144 × 256 portrait and 960 × 540 landscape stages."""
from math import sin,cos,pi,exp
from random import Random
from wilds import s,oval,ink,grad,glow,start,smooth

# Can centre, tilt, half-width, then the centres and radius of the two lenses.
# The tuples are in film order. The lenses leave clearance for animated frames.
STUDIES=[
 (72,128,0,31,41,124,103,124,22),(72,129,6,28,40,127,102,120,23),
 (83,126,0,29,39,124,103,124,24),(72,126,-9,27,40,121,104,127,23),
 (72,125,0,28,41,120,103,115,23),(72,117,-16,31,41,115,104,120,22),
 (84,125,19,30,40,120,103,114,22),(72,124,0,36,46,130,96,125,20),
 (72,122,-5,36,48,140,96,140,16),(68,119,-3,30,40,125,104,125,26),
 (67,122,-3,30,42,120,101,120,20),(88,127,-2,29,52,158,96,154,13),
 (78,125,2,26,53,128,90,128,15),(93,126,-3,28,51,139,87,141,13),
 (71,124,0,28,43,122,100,122,19),(71,126,0,26,44,123,100,123,19),
 (78,118,0,28,43,119,99,119,19),(72,128,2,26,52,133,92,133,15),
 (72,115,0,31,44,119,101,119,21),(56,155,7,20,51,109,92,109,15),
 (73,119,17,26,42,129,102,129,23),(92,127,0,30,56,138,82,138,9),
 (71,122,-14,31,44,127,96,125,19),(91,120,0,25,60,124,83,124,8),
 (78,96,0,20,53,87,91,87,13),(98,109,-10,21,54,112,91,112,14),
 (82,111,0,18,53,132,89,132,13),(51,122,0,29,65,122,91,122,9),
 (94,120,9,30,46,124,98,122,20),(72,125,2,31,48,119,94,118,16),
 (59,128,0,26,55,119,89,119,13)]
TINT=('a2f6ff f8feff d5efdb d3ede2 68d4ff ff9bfa c1d6ff fce59e 9dfaff ffc6a3 '
      'd9edc3 e3e3e3 5cfdf4 ffb978 ffd268 ffdfad b6e9e9 ffebb9 fdd589 b0f5ef '
      'ff93da ffeeab 9ec7ff ffc971 c6eb4b 86f6ff 95ecff a3dfff ffef7b ffd68b 9cffdd').split()


def drop(c,n,x,y,r,stretch,a):
    if r<.12 or a<=0:
        return
    tint=TINT[n]
    dark='15334c' if n!=24 else '224026'
    if n in (0,24):
        # Quantise the cluster to a single pixel grid, including its glint.
        unit=max(.2,round(r*2)/5)
        start(c,round(x*5)/5,round(y*5)/5,0,unit)
        for j,line in enumerate(('  dd  ',' dwttd','dwtttd','dttttd',' dwwd ','  dd  ')):
            for i,k in enumerate(line):
                if k!=' ':
                    c.drawRect(s.Rect.MakeXYWH(i-3,j-3,1,1),s.Paint(Color=int(a*245)<<24|int({'d':dark,'t':tint,'w':'ffffff' if n==0 else 'e4f465'}[k],16)))
        c.restore()
        return
    start(c,x,y,0,r,r*stretch)
    oval(c,dark,.15,.32,1.10,.96,.32*a)
    oval(c,grad(-.38,-1,.08,1,dark,tint,'ffffff'),0,0,1,a=.69*a)
    oval(c,dark,0,0,1,a=a*.75,w=.23 if n in (1,6,17,28) else .11)
    ink(c,'ffffff',(-.74,-.18),(-.58,-.73,-.17,-.7),w=.23,a=a)
    oval(c,'ffffff',-.28,-.37,.21,a=a)
    ink(c,tint,(-.53,.54),(.05,1.02,.68,.33),w=.15,a=a)
    c.restore()


def dew(c,n,t):
    if 4.48 < t < 7.35 or 21.4 < t < 22:
        from cut_water import surface
        return surface(c, n, t)
    x,y,angle,w,lx,ly,rx,ry,r=STUDIES[n]
    if t<3.5 or t>=27:
        p=t/3.5 if t<3.5 else (t-27)/3
        a=smooth(p*6)*smooth((1-p)*6)
        start(c,x,y,angle,w/30)
        # Gravity remains vertical even on the tilted tins.
        for side in (-1,1):
            u=side*(20+2*sin(n))
            v=-27+4*sin(n*1.3)+8*side
            travel=smooth((p-.32-.065*side)/.48)
            move=travel*(40+9*side)
            dx=sin(angle*pi/180)
            edge=u+dx*move
            if travel>0:
                ink(c,TINT[n],(u,v),(edge,v+move),a=.44*a*(1-.6*travel),w=1.8)
            for j in range(3):
                f=7+9*j
                drop(c,n,u+f*dx,v+f,1.35+.4*cos(j),1,a*smooth((f-move)/3))
            drop(c,n,edge,v+move,2.6+.95*travel,1+.32*sin(pi*travel),a)
            flare=a*exp(-((p-.53-side*.13)/.07)**2)
            if flare>.02:
                for du,dv in ((3.9,0),(0,5.3)):
                    ink(c,'fff9cf',(edge-du-1,v+move-dv-1),(edge+du-1,v+move+dv-1),w=.65,a=flare)
        c.restore()
    elif 23.5<t<27:
        p=(t-23.5)/3.5
        for side,(cx,cy) in enumerate(((lx,ly),(rx,ry))):
            a=smooth((p-.1*side)*5)*smooth((1-p)*7)
            start(c,cx,cy,0,r/20)
            c.clipPath(s.Path().addCircle(0,0,19),doAntiAlias=True)
            rng=Random(704+n*2+side)
            for i in range(12):
                u,v=rng.uniform(-17,17),rng.uniform(-17,17)
                drop(c,n,u,v,rng.uniform(.6,1.56)*smooth(3*p-i*.086),1,a*.87)
            # A narrow reflection crosses each lens in turn, within the rim.
            u=-33+66*smooth((p-.08-side*.15)/.59)
            for dx,b in [(0,4.3),(4.7,1.3)]:
                ink(c,'fffdf4',(u+dx-12,22),(u+dx+12,-22),w=b,a=.53*a)
            ink(c,TINT[n],(-16,-5),(-11,-17,-4,-16),w=.94,a=.95*a)
            c.restore()
    else:
        return False


def effect(c,key,t):
    if len(key)==2 and key.isdigit() and int(key)<31:
        return dew(c,int(key),t)
    from cut_stage import stage
    return stage(c,key,t)
