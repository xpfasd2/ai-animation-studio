"""Projected motifs for Fantasy Express and the landscape stories."""
from math import pi,tau,sin,cos,exp
from random import Random
from wilds import ink,oval,start,glow,grad,smooth

# Light, reverse face and shape for each destination.
WORLDS = [
 ('ffcf63','8b5ae3','ring'), ('d13425','511821','plum'),
 ('c3ffff','6c5ae7','prism'), ('9ef8ff','379fee','bubble'),
 ('ffdd26','ff315d','tile'), ('ffd15e','8f4615','wheel'),
 ('fff599','7bd535','spore'), ('ffb6ce','ac69eb','sweet'),
 ('ffbd34','e92c0d','ember'), ('ff9f52','1956c2','glass'),
 ('fff6ae','bc6331','page'), ('fbfeff','1944af','china'),
 ('35faff','fe1ba4','chip'), ('ffdb6b','1e9699','sun'),
 ('fffae7','ce3826','fold'), ('ffa539','ee5fd6','star'),
 ('fff1ac','dd730e','wax'), ('b4e958','036857','leaf'),
 ('96f4ff','2675ef','bolt'), ('59ffba','243786','eye')]


def motif(c,form,k,b,t):
    if form in ('plum','china','sweet'):
        for i in range(5):
            c.rotate(72)
            oval(c,b,0,-.54,.34,.51)
            oval(c,k,0,-.54,.26,.4)
            ink(c,b,(0,-.2),(0,-.65),w=.09)
        oval(c,'ffd371',0,0,.24)
    elif form in ('bubble','ring','wheel','sun'):
        if form=='bubble':
            oval(c,k,0,0,1,a=.23)
            oval(c,k,0,0,.98,w=.11)
            ink(c,'ffffff',(-.73,-.14),(-.61,-.76,-.19,-.74),w=.16)
            oval(c,b,.36,.55,.24,.11)
        else:
            oval(c,b,0,0,.78)
            oval(c,k,0,0,.7,w=.21)
            if form=='ring':
                oval(c,k,0,0,1.43,.31,w=.13)
                oval(c,'ffffff',-.25,-.35,.18)
            else:
                for j in range(10):
                    c.rotate(36)
                    ink(c,k,(0,-.7),(0,-1.04),w=.19 if form=='wheel' else .1)
                oval(c,k,0,0,.26)
    elif form in ('prism','glass','tile','wax','chip'):
        n=4 if form in ('chip','tile') else 6
        for i in range(n):
            a=tau*i/n
            d=a+tau/n
            ink(c,(k,b,'ffffff')[i%3],(0,0),(cos(a),sin(a)),(cos(d),sin(d)))
        if form in ('chip','wax'):
            oval(c,b,0,0,.59)
            oval(c,k,0,0,.38)
    elif form=='bolt':
        ink(c,k,(.25,-1),(-.61,.15),(-.08,.1),(-.29,1),(.61,-.31),(.23,-.26))
    elif form in ('page','fold'):
        ink(c,b,(-1,-.6),(0,-.25),(1,-.7),(.8,.48),(0,.84),(-.8,.52))
        ink(c,k,(-1,-.6),(0,-.25),(0,.82),(-.81,.46))
        ink(c,'fff5de',(0,-.23),(1,-.7),(.2,.25))
        ink(c,b,(0,-.23),(0,.83),w=.085)
    elif form in ('leaf','eye','ember'):
        ink(c,b,(-1.5,0),(-.46,-.94,.69,-.72,1.44,0),(.61,.54,-.88,.91,-1.5,0))
        ink(c,k,(-1.5,0),(-.46,-.94,.69,-.72,1.44,0),(.08,-.14,-1.5,0))
        if form=='eye':
            oval(c,'ffd852',.34,0,.55)
            oval(c,b,.34,0,.39)
            oval(c,k,.22,-.17,.14)
    else:
        glow(c,k,0,0,2,.71)
        if form=='spore':
            oval(c,k,0,0,.62)
            oval(c,'ffffff',-.1,-.1,.31)
        else:
            ink(c,k,(-1,0),(-.21,-.21),(0,-1.35),(.21,-.21),(1,0),(.21,.21),(0,1.35),(-.21,.21))


def express(c,n,t):
    k,b,shape=WORLDS[n-40]
    # The forward running lights spread with the dolly-in. Stop at the cut.
    if t<1.67:
        q=smooth(t/1.68)
        x=76+32*q
        y=124+17*q*q
        for side in (-1,1):
            u=x+side*(11+5*q)
            a=(.58+.36*sin(5*t+side))*smooth((1.67-t)*5)
            glow(c,k,u,y,13+4*q,a)
            oval(c,'ffffe1',u,y,1.4+q,.89+q,a)
            ink(c,k,(u-9,y),(u+9,y),w=.33,a=a)
        # Reflected flicker and a short wake along the track.
        for i in range(14):
            age=(t*1.67+i*.618)%1
            u=x-13-age*92
            v=142+q*23-age*(18+6*sin(i*7))-sin(age*pi)*(i%6)
            ink(c,k,(u,v),(u+3+3*sin(i),v+.9),a=.85*(1-age),w=.85)
    # Two depth planes, each with a different speed and tumbling period.
    rng=Random(791+n)
    shot=0 if t<1.7 else 1 if t<3.2 else 2
    t0,t1=((0,1.7),(1.7,3.2),(3.2,5))[shot]
    phase=(t-t0)/(t1-t0)
    weight=smooth(phase*5)*smooth((1-phase)*6)
    for i in range(11):
        f=(phase*(.52 if i<7 else .89)+rng.random())%1
        spin=3.6*t+i*2.47
        x=156-173*f
        y=rng.uniform(30,185)-32*sin(pi*f)+6*cos(spin)
        if shape in ('spore','bubble','ember'):
            y=193-f*180
            x=17+i*11+7*sin(spin)
        size=(1.68 if i<7 else 4.5)*(.84+.17*sin(i*4))
        # Keep the close-up face and the localized title free of particles.
        if shot==1:
            size*=.18+.82*smooth((abs(x-74)-26)/16)
        size*=weight*smooth(f*9)*smooth((1-f)*9)
        if size<.16:
            continue
        start(c,x,y,57*spin,size*(.35+.65*abs(cos(spin))),size)
        motif(c,shape,k,b,t)
        c.restore()


def world_pass(c,key,t):
    if len(key)==2:
        return express(c,int(key),t)
    from cut_wide import landscape
    return landscape(c,key,t)
