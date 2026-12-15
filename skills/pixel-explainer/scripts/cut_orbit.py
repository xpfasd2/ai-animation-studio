"""Moon-bound rim light and an inclined orbit in the camera space of each sky."""
from math import atan2, cos, degrees, pi, sin, tau
from wilds import glow, ink, oval, smooth, start

# Reflected colour, inclination and period. Match the horizon of the nine stages.
SKIES = (
    ('90baff', -26, 6.2), ('30efa8', 18, 4.6), ('ff9150', -29, 8),
    ('ff9caf', 26, 7.1), ('ceb477', -36, 10), ('f96e2f', 19, 6.3),
    ('b577ff', -17, 7.3), ('df7335', 29, 8.1), ('c195ff', -37, 9.2),
)


def orbit(c, n, t, body, light, hits):
    x, y, r = body
    tint, angle, period = SKIES[n-31]
    # Each attempt lights the edge briefly. The final approach dissolves the orbit
    # before the traveller arrives, leaving space for the landing and caption.
    pulse = sum(1.9 * sin(pi*(t-hit)/1.18)**2 for hit in hits if 0 < t-hit < 1.18)
    alpha = (1-smooth((t-33.12)/1.12))*(.73+.12*sin(t*2.5)+.18*min(1,pulse))
    start(c, x, y, angle, r/44)
    if alpha > .002:
        # Sweep a grazing highlight over a short section of the limb.
        phase = t*tau/period
        for side in (0, pi):
            theta = side+phase*.55
            u, v = 44*cos(theta), 44*sin(theta)
            glow(c, tint, u, v, 28, .53*alpha)
            for width, opacity, col in ((3.4, .28, tint), (1.2, .95, light)):
                ink(c, col, *[(44*cos(theta+j*.055), 44*sin(theta+j*.055))
                              for j in range(-8,9)], w=width, a=alpha*opacity)
        # Hide the far arc inside the planet. Taper the visible arc at both ends.
        for i in range(3):
            head = phase+i*tau/3
            for j in range(19):
                a = head-j*.039
                u,v = 74*cos(a), 27*sin(a)
                mask = smooth(((u*u+v*v)**.5-45)/6) if v < 0 else 1
                power = mask*alpha*(1-j/19)**1.7
                if power < .01:
                    continue
                if j:
                    ink(c, tint if j>5 else light, (u,v),
                        (74*cos(a-.042),27*sin(a-.042)), w=1.6*power+.38, a=power)
                    continue
                glow(c, tint, u, v, 13, .78*power)
                start(c, u, v, degrees(atan2(27*cos(a), -74*sin(a))), (1.42+.38*sin(a))*power)
                if n in (33, 38):
                    ink(c, tint, (-6,0), (2,-7,6,0), (3,6,-6,0))
                    ink(c, 'fff3c5', (-4,0), (3,0), w=.9)
                elif n in (32, 36):
                    ink(c, light, (-5,-3), (5,0), (-5,3), (-2,0))
                else:
                    ink(c, light, (0,-4), (1,-1), (7,0), (1,1), (0,4), (-1,1), (-7,0), (-1,-1))
                oval(c, 'fffbe6', 0, 0, 1.5)
                c.restore()
    if pulse>.01:
        # Short spokes propagate outwards after each flight.
        for i,hit in enumerate(hits):
            u = (t-hit)/1.18
            if 0 < u < 1:
                for j in range(18):
                    a = tau*j/18+i*.49
                    d = 47+(17+6*(j%3))*smooth(u)
                    end = d+sin(pi*u)*(9 if j%2 else 4)
                    ink(c, light, (d*cos(a),d*sin(a)), (end*cos(a),end*sin(a)),
                        a=.79*sin(pi*u), w=1.55)
    c.restore()
