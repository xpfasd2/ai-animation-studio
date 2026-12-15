"""Condensation on the chilled can only and the reflected light after coalescence."""
from math import cos, exp, pi, sin
from wilds import glow, ink, oval, smooth

# Cold can x, y, safe half-width, half-height, then the merged drop's highlight.
# All positions refer to the 144 × 256 design, including asymmetric shots 17 and 26.
CONTACTS = [
    (105,137,24,45,57,137), (107,120,20,41,54,122), (107,130,21,40,68,145),
    (107,132,21,40,48,121), (104,119,22,39,56,126), (105,116,23,40,52,125),
    (106,124,23,40,45,130), (106,137,24,39,61,114), (106,137,25,41,54,116),
    (103,124,23,45,62,128), (103,119,22,42,76,124), (104,135,22,40,58,119),
    (103,130,19,41,75,124), (104,125,20,39,64,126), (104,123,17,44,74,132),
    (101,126,17,37,74,141), (102,120,21,41,75,131), (103,137,14,16,64,123),
    (104,125,19,33,62,123), (104,151,21,36,76,131), (105,123,19,38,74,131),
    (102,119,19,37,68,126), (100,121,21,32,69,115), (100,125,21,36,72,130),
    (103,101,14,18,55,100), (103,107,19,34,55,105), (99,119,16,24,68,119),
    (104,128,22,35,74,128), (105,120,21,38,54,122), (105,122,22,38,75,132),
    (105,131,22,39,76,125),
]


def caustic(c, n, x, y, tint, a):
    if a < .02:
        return
    if n in (0,24):
        k = 'faffd1' if n==0 else '26422c'
        for j in range(-3,4):
            d = 1 if j else 1.6
            for u,v in ((j,0),(0,j)):
                if abs(j)<4*a:
                    oval(c,k,round(x)+u,round(y)+v,d*.69,a=a)
    else:
        glow(c, tint, x, y, 11, .68*a)
        for k in range(4):
            b = k*pi/2+.26
            length = (6 if k%2 else 9)*a
            ink(c, 'fffbe3', (x-sin(b),y+cos(b)), (x+length*cos(b),y+length*sin(b)),
                (x+sin(b),y-cos(b)), a=a)
        oval(c,'ffffff',x,y,1.45,a=a)


def surface(c, n, t):
    from cut_light import drop, TINT
    x, y, w, h, u, v = CONTACTS[n]
    tint = TINT[n]
    if 21.4 < t < 22:
        # Follow the moment of contact, before the enlarged bead starts to slide.
        f = (t-21.4)/.6
        caustic(c,n,u+6*f-3,v+2*f,tint,sin(pi*f)**2)
    if not 4.48 < t < 7.35:
        return
    strength = smooth((t-4.48)/.62)*smooth((7.35-t)/.32)
    # Two slender bands reflect on the curved metal. Leave the dry can alone.
    for side in (-1,1):
        pos = x+side*w*.81
        for j in range(9):
            yp = y+h*(j-4)/5
            depth = sin(pi*(j+1)/10)
            radius = (.52+(j*7%5)*.16)*smooth((t-4.53-(j*3%7)*.17)*1.6)
            drop(c,n,pos+1.8*sin(j*13+side),yp,radius,1.08,strength*depth)
        if n not in (0,24):
            ink(c,tint,(pos,y-.86*h),(pos+side*2.7,y),(pos,y+.86*h),
                w=.92,a=.44*strength)
    # The lower bead absorbs the upper one. Approximate conserved volume.
    f = smooth((t-5.13)/.99)
    join = smooth((t-6.01)/.22)
    fall = smooth((t-6.21)/1.38)
    x0 = x+(-1 if n%2 else 1)*w*(.82 if n==17 else .63)
    stop = y-h*.13
    upper = stop-h*.57*(1-f)
    lower = stop+fall*h*.89
    a = strength*smooth((t-4.68)/.61)
    scale = min(1,w/20,h/32)
    ink(c,tint,(x0,stop-h*.57),(x0,lower),w=1.25*scale,a=a*.35*f)
    drop(c,n,x0,upper,2.5*scale*(1-join),1+.4*sin(pi*f),a)
    radius = scale*(2.25**3+join*2.5**3)**(1/3)
    squash = .25*exp(-6*max(0,t-6.18))*sin(21*max(0,t-6.18))
    drop(c,n,x0,lower,radius,1-squash+.26*fall,a)
    caustic(c,n,x0-1,lower-1,tint,exp(-((t-6.22)/.14)**2))
