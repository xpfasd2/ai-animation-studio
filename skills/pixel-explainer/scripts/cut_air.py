"""Scene-specific lighting cues on the 960 × 540 landscape stage."""
from math import cos, sin, pi, tau, exp
from random import Random

from wilds import color, glow, ink, oval, s, smooth, start

# Aperture centre, direction measured from the vertical, beam length, reflected hue,
# key moment. The key light must stay on the environmental side of each portrait.
LIGHTS = {
    '102': (775, 81, -.42, 470, 'fff4c6', 2.58),
    '104': (385, -35, .39, 426, 'fff4d2', 2.42),
    '105': (354, -10, .32, 510, 'baffcf', 4.8),
    '107': (712, -8, -.28, 320, 'fff2b5', 2.88),
    '108': (635, 127, -.17, 340, '86ffe8', 2.5),
    '110': (494, -15, .07, 546, 'fff8db', 3.9),
    '111': (719, 103, -.31, 358, 'ffcb64', 4.83),
    '112': (696, 216, .32, 306, 'ffca7d', 2.3),
    '113': (770, -30, -.39, 440, 'ffd794', 4.58),
    '202': (786, 125, -.58, 440, 'ffc86b', 3.62),
    '202b': (767, 92, -.45, 328, 'bccfff', 3.75),
    '203': (401, 134, -.47, 389, 'ffe9b1', 3.71),
    '205': (684, 126, -.38, 284, 'cdeaff', 3.55),
    '208': (816, 112, .17, 389, 'ffe382', 3.85),
    '209': (695, 139, .25, 351, 'fff2a4', 4.83),
    '210': (690, 156, -.53, 342, 'ffdc91', 3.33),
    '212': (337, 117, .35, 312, 'ffb877', 3.34),
    '214': (663, 243, .17, 253, 'ffaf57', 2.96),
    '215': (154, 80, .52, 362, 'ffe5b4', 3.48),
    '216': (166, 14, .42, 455, 'ffed93', 3.36),
    '217': (843, 30, -.55, 472, 'fff292', 3.05),
    '218': (823, -25, -.26, 505, 'ffc78a', 3.79),
    '219': (821, 107, -.42, 376, 'ffeab2', 2.91),
}


def shaft(c, key, t):
    x, y, angle, length, col, beat = LIGHTS[key]
    response = exp(-((t-beat)/.74)**2)
    k = int(key[:3])
    if k==208:
        response = smooth((t-2.5)/1.6)
    intensity = .32+.66*response
    if k==208:
        intensity *= response
    if k==102:
        t = int(t*12)/12
    glow(c, col, x,y, 118, .42*intensity)
    # A narrow gap between two broader shafts traverses the illustrated background.
    start(c, x, y, -angle*57.2958+3.8*sin(t*.98+k))
    shader = s.GradientShader.MakeLinear([(0,0),(0,length)],
        [color(col,.06),color(col,.30),color(col,.13),color(col,0)], [0,.14,.56,1])
    for offset, span in ((-126,38),(-73,12),(-5,92),(49,16),(120,53)):
        mid = offset+11*sin(t*.87+offset)
        ink(c, shader, (offset*.24-3,0),(offset*.24+3,0),
            (mid+span*.5,length),(mid-span*.5,length),a=intensity*.67)
    rng = Random(327+k)
    for i in range(23):
        base = rng.uniform(-124,124)
        p = (rng.random()+t*.066)%1
        u = base*(.2+p*.86)+8*sin(t+i)
        v = length*p
        power = sin(pi*p)**2*(.5+.5*sin(i+2.4*t))**2*intensity
        if power>.03:
            r = 1.3+i%5*.58
            glow(c,col,u,v,4*r,.46*power)
            oval(c,'fffee7',u,v,r,a=power)
    c.restore()


def streak(c, x, y, col, radius, phase):
    a = max(0,cos(phase))**6
    if a<.01:
        return
    glow(c,col,x,y,radius*3,.62*a)
    for dx,dy in ((radius,0),(0,radius*.77)):
        ink(c,'fffdce',(x-dx*a,y-dy*a),(x+dx*a,y+dy*a),w=2.25,a=a)
    oval(c,'ffffff',x,y,2.6,a=a)


def surface(c, key, t):
    if key in LIGHTS:
        shaft(c,key,t)
    if key=='101':
        # The wheels catch sunlight successively at their upper rim.
        for wheel in (329,701):
            for j in range(3):
                phase = (1.13*t+.33*j+wheel*.003)%1
                a = -2.23+.99*phase
                streak(c,wheel+128*cos(a),370+128*sin(a),'fabb46',14,(phase-.5)*pi)
    elif key=='103':
        # Heat on the inner rim of the hotplate after the pancake returns.
        for j in range(21):
            a = tau*j/21
            p = .4+.55*sin(2*t+j*.43)**2
            glow(c,'ff7324',630+106*cos(a),385+20*sin(a),27,p*.51)
            oval(c,'ffcd54',630+106*cos(a),385+20*sin(a),6,1.6,.74*p)
    elif key in ('106','109','207'):
        # Flecks of gold leaf on the outside edges, away from eyes and contact.
        rng = Random(int(key))
        for j in range(38):
            side = j%2
            x = rng.uniform(37,218) if side else rng.uniform(766,947)
            y = rng.uniform(35,483)
            phase = t*(1.5+j%3*.5)+j
            if key=='106':
                x = 95+73*(j%5)
                y = (y-t*(42+j%5*8))%535
                x += 22*sin(phase)
            power = (.45+.55*sin(phase))**2
            start(c,x,y,j*52+32*sin(phase),.8+power)
            ink(c,'ffc472',(0,-3.7),(2.2,-1),(0,4),(-1.9,1),a=power)
            c.restore()
    elif key in ('201','206'):
        # Broken reflections below the sun, on the paper sea or inside the porthole.
        x,y,width = (643,376,131) if key=='201' else (594,264,80)
        for j in range(22):
            phase = (t*.67+j*.313)%1
            u = x+width*sin(j*41+t*.76)*(.36+phase*.58)
            v = y+phase*(114 if key=='201' else 41)
            a = sin(pi*phase)**2
            ink(c,'ffdb85',(u-17*a,v),(u+13*a,v-1),w=3,a=.76*a)
    elif key=='204':
        for j in range(28):
            a = j*tau/28
            u,v = 474+89*cos(a),152+89*sin(a)
            if u<405 and v>110:
                continue
            glow(c,'ffd071',u,v,17,.54)
            streak(c,u,v,'ffcc6c',11,3.6*t-a*3)
    elif key=='211':
        alpha = .49+.14*sin(t*10)+.13*sin(t*17)
        glow(c,'ffac37',892,259,95,alpha)
        # Bounce light from the existing candle onto the gilded case.
        glow(c,'ffb548',775,346,65,.46*alpha)
        streak(c,767,321,'ffdb86',9,t*3.7)
    elif key=='213':
        # Chasing reflections on the mosaic fountain.
        for j in range(15):
            p = (t*.73+j*.51)%1
            u = 686+sin(j*7)*p*55
            v = 331-p*(1-p)*(85+39*(j%3))
            oval(c,'d5ffff',u,v,2.8,4,.93*sin(pi*p))
            if j%4==0:
                streak(c,u,v,'c6ffff',7,pi*(p-.5))
    elif key in ('111','112','203','212','215'):
        x,y,_,_,col,_ = LIGHTS[key]
        for j in range(21):
            p = (t*.44+j*.27)%1
            h = sin(pi*p)
            u = x+(51+p*63)*sin(j*45+t*.92)
            v = 346+p*136
            if key=='112' and u<701:
                continue
            ink(c,col,(u-16*h,v),(u+13*h,v),w=2.6,a=.67*h*h)
    elif key in ('105','216','217'):
        for j in range(15):
            x = 104+217*(.5+.5*sin(13*j+.72*t))
            y = 276+118*cos(.96*t+7*j)
            streak(c,x,y,'ffef87',9,3*t+j*13)
