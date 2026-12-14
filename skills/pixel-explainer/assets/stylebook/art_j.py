"""A custom LCD handheld, video transmission and isometric miniature production line."""

import os
from functools import lru_cache as cache
from math import sin, cos, sqrt, tau
from random import Random
from PIL import Image, ImageDraw, ImageFont
import skia as sk
import numpy as np

if __package__:
    from .font_paths import font_path
    from .meniscus import joining
    from .can_optics import opening, _travel
    from .condensate import condensate
    from .vapor import closeup, pickup
else:
    from font_paths import font_path
    from meniscus import joining
    from can_optics import opening, _travel
    from condensate import condensate
    from vapor import closeup, pickup

EN = os.environ.get("PIXEL_LANG", "zh") == "en"


def lang(zh, en):
    return en if EN else zh


def ease(x):
    a = min(1, max(0, x))
    return a * a * (3 - 2 * a)


@cache(90)
def font(name, z):
    return ImageFont.truetype(font_path(name), z)


# 24 / Soda League. Engraved console casing behind LCD with a 4 px cell pitch.
@cache(1)
def casing():
    w, h = 1080, 1920
    y, x = np.ogrid[:h, :w]
    g = np.minimum(x / 75, 1) * np.minimum((1080 - x) / 75, 1)
    val = 0.84 + 0.13 * g + 0.065 * np.exp(-((x - 175) ** 2 + (y - 245) ** 2) / 340000) - 0.06 * y / 1920
    val += np.random.default_rng(27).standard_normal((h, w), dtype="f") * 0.012
    base = Image.fromarray(
        np.uint8(np.minimum(255, val[:, :, None] * np.array([255, 202, 27], np.float32)))
    )
    d = ImageDraw.Draw(base)
    ink = "#1c1c2a"
    shell = "#393951"
    silver = "#666478"
    Y = "#feca20"
    ice = "#eee8ca"
    orange = "#e45833"
    rr = lambda a, r, c: d.rounded_rectangle(a, r, c)

    def tag(x, y, t, s, c=ice, f="arialbd.ttf"):
        d.text((x, y), t, font=font(f, s), anchor="mm", fill=c)

    for i in (40, 1040):
        for j in [125, 1512]:
            d.ellipse((i - 24, j - 23, i + 24, j + 26), "#ffdf52")
            d.ellipse((i - 24, j - 25, i + 24, j + 23), "#a66a24")
            d.ellipse((i - 16, j - 17, i + 16, j + 15), shell)
            d.line((i - 9, j + 6, i + 9, j - 7), ink, 7)
    rr((61, 55, 1019, 1481), 92, "#ffe474")
    rr((61, 41, 1019, 1461), 90, "#b56911")
    rr((71, 54, 1009, 1463), 87, ink)
    rr((77, 50, 1003, 1446), 80, shell)
    rr((79, 74, 1001, 1446), 80, "#292939")
    for j in range(5):
        X = 138 + j * 28
        d.polygon(
            [(X, 103), (X + 21, 103), (X + 3, 137), (X - 18, 137)],
            [orange, "#ff9337", Y, "#b3dc33", "#60b6aa"][j],
        )
    tag(523, 121, "S O D A    L E A G U E", 33)
    tag(827, 122, "PWR", 24, silver)
    d.ellipse((887, 105, 921, 139), ink)
    d.ellipse((890, 108, 918, 136), "#ff3d1c")
    d.ellipse((896, 112, 907, 123), "#fff5af")
    rr((94, 165, 986, 1320), 24, "#787180")
    rr((94, 157, 986, 1311), 24, ink)
    rr((104, 165, 976, 1305), 21, "#494540")
    tag(534, 1374, "B U B B L E     /     P O C K E T", 37, ice, "arialbi.ttf")
    for j in range(7):
        d.line((134 + j * 20, 1350, 117 + j * 20, 1396), silver, 7)
        d.line((824 + j * 20, 1350, 807 + j * 20, 1396), silver, 7)
    d.ellipse((-35, 1488, 421, 1944), "#ffe368")
    d.ellipse((-31, 1487, 417, 1928), "#b98017")
    d.ellipse((-20, 1493, 404, 1913), "#e8b32c")

    def cross(off, c):
        rr((128, 1524 + off, 258, 1884 + off), 13, c)
        rr((15, 1641 + off, 370, 1771 + off), 13, c)

    cross(22, "#774a21")
    cross(13, ink)
    cross(0, "#55526d")
    cross(-7, "#262635")
    d.ellipse((149, 1655, 237, 1743), "#595375")
    d.ellipse((149, 1658, 237, 1743), ink)
    for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        d.polygon(
            [
                (193 + 148 * dx, 1699 + 148 * dy),
                (193 + 97 * dx + 23 * dy, 1699 + 97 * dy + 23 * dx),
                (193 + 97 * dx - 23 * dy, 1699 + 97 * dy - 23 * dx),
            ],
            "#5f5a70",
        )
    for i, (x, y) in enumerate([(785, 1790), (946, 1682)]):
        for shift, r, col in [
            (8, 104, "#ffe77a"),
            (-2, 104, "#c98321"),
            (-1, 93, ink),
            (-14, 86, "#883147"),
            (-32, 81, "#fc5a35"),
            (-45, 66, "#ff6944"),
        ]:
            d.ellipse((x - r, y - r + shift, x + r, y + r + shift), col)
        tag(x, y - 34, "BA"[i], 58, "#9b3140")
    for i, name in enumerate(["MODE", "GO"]):
        x = 478 + 136 * i
        tag(x, 1744, name, 23, ink)
        rr((x - 49, 1768, x + 49, 1817), 25, "#a1661b")
        rr((x - 49, 1760, x + 49, 1807), 24, ink)
        rr((x - 45, 1758, x + 45, 1796), 20, shell)
    for i in range(6):
        x = 403 + i * 48
        rr((x, 1864, x + 19, 1940), 10, "#f8d248")
        rr((x, 1864, x + 18, 1940), 9, "#714b29")
    controls = base.crop((0, 1490, 1080, 1920))
    base.paste(base.crop((0, 1470, 31, 1481)).resize((1080, 208)), (0, 1490))
    base.paste(controls.resize((1080, 245), Image.Resampling.LANCZOS), (0, 1687))
    rr((84, 1548, 996, 1691), 46, ink)
    rr((91, 1555, 989, 1683), 43, shell)
    rr((97, 1560, 983, 1677), 42, "#22222f")
    return base


L = ["#cffa56", "#93c437", "#478631", "#122b23"]


def pbox(x, y, w, h, k=3):
    dd.rectangle((round(x), round(y), round(x + w - 1), round(y + h - 1)), L[k])


def circ(x, y, r, k=3):
    dd.ellipse((round(x - r), round(y - r), round(x + r), round(y + r)), L[k])


def st(x, y, s, z=11, k=3, b=False):
    f = font("msyhbd.ttc" if not s.isascii() else ("arialbd.ttf" if b else "consolab.ttf"), z)
    dd.fontmode = "1"
    dd.text((int(x), int(y)), s, font=f, fill=L[k], anchor="mm")


def tw(x, y, r):
    pbox(x - r, y, 2 * r + 1, 1)
    pbox(x, y - r, 1, 2 * r + 1)


def plop(x, y, r):
    if r < 1:
        return
    r = round(r)
    circ(x, y, r)
    circ(x, y, r - 1, 1)
    if r > 2:
        circ(x, y + r * 0.3, r * 0.55, 2)
        circ(x - r * 0.3, y - r * 0.3, r * 0.31, 0)


def pc(x, y, s, t, wet=0):
    def b(a, h, w, z, k=3):
        pbox(x + a * s, y + h * s, w * s, z * s, k)

    b(-32, -72, 64, 142)
    b(-39, -66, 78, 130)
    b(-43, -58, 86, 114)
    b(-29, -69, 58, 134, 0)
    b(-36, -63, 72, 124, 0)
    b(-40, -56, 80, 110, 1)
    b(-39, -59, 76, 5, 3)
    b(-39, 49, 77, 5, 3)
    b(-20, -68, 32, 4)
    b(-7, -69, 7, 2, 0)
    b(28, -54, 8, 102, 2)
    b(-32, -53, 5, 102, 0)
    b(-24, -53, 2, 102, 0)
    for j in range(5):
        b(28 + j, -38 + j, 4, 2, 3)
    # Dithered aluminum and a scrolling diagonal reflection.
    for sign in (-1,1):
        for j in range(8):
            b(-18+j*5,sign*45,3,2,2)
        for j in range(9):
            b(22+j%2*3,sign*(6+j*4),2,2,2)
        for j in range(6):
            b(-35+10*j,sign*59,6,2,2)
    for j in range(6):
        b(-37+j,-45+int(t*42)%78-j,2,4,0)
    dd.polygon(
        [(round(x + a * s), round(y + h * s)) for a, h in [(-40, -14), (39, -38), (39, 14), (-40, 38)]],
        L[3],
    )
    circ(x, y, round(30 * s))
    circ(x, y, round(26 * s), 0)
    circ(x, y, round(22 * s))
    for j in range(8):
        a=j*tau/8+t
        b(23*cos(a)-1,23*sin(a)-1,3,3,2)
    for j in (-1,1):
        for k in range(5):
            b(-6+k*3,15*j-1,2,2+(int(t*8)+k)%3,0)
    st(x, y, "POP", round(16 * s), 0, True)
    for i in range(14):
        a, h = Random(i).randint(-34, 35), Random(i + 8).randint(-49, 44)
        if a * a + h * h > 660:
            plop(x + a * s, y + h * s, (2 + 2 * (i % 2)) * s * wet)
    if wet > 0:
        f = (0.43 * t) % 1
        plop(x + 32 * s, y + (-25 + 70 * ease(f)) * s, 6 * s * wet)
        plop(x - 18 * s, y - 32 * s, 5 * s * wet)
        plop(x - 24 * s, y + 32 * s, 4 * s * wet)
    if 0 <= t < 3.5:
        # Keep the highlight, wake and pool strictly on the four-color LCD.
        slide, _ = _travel(t, 24)
        for j in range(7):
            if slide > 0.12 * j + 0.09:
                b(-31 + 2 * (j % 2), -44 + 10 * j, 2, 2, 0)
        for h in (0.46, 0.835):
            plop(x - 30 * s, y + (-44 + 86 * h) * s, 4.5 * s * ease((h - slide) * 14))
        plop(x - 30 * s, y + (-44 + 86 * slide) * s, (6 + 2 * slide) * s)


def bot(x, y, z, t, fog=None):
    # wind-up frog, ear antennas, two dials
    def bx(a, b, w, h, k=3):
        pbox(x + a * z, y + b * z, w * z, h * z, k)

    def dot(a, b, r, k=3):
        circ(x + a * z, y + b * z, r * z, k)

    # Two-pixel winding key, foreshortened as the frog hops.
    if fog is None:
        bx(-1,-25,3,14)
        for side in (-1,1):
            key=round(5*abs(cos(t*4)))
            dot(side*key,-25,4)
            dot(side*key,-25,2,0)
    bx(-17, -14, 35, 24)
    bx(-14, -16, 29, 30)
    bx(-14, -12, 29, 22, 1)
    bx(-12, 10, 25, 2, 2)
    for k in (-1, 1):
        bx(k * 12 - 4, 13, 9, 5)
        dot(k * 9, -12, 8)
        dot(k * 9, -12, 6, 0)
        if cos(t * 3) < 0.92:
            dot(k * 9, -12, 3)
        else:
            bx(k * 9 - 3, -12, 6, 1)
        a = round(4 * sin(t * 6 + k))
        bx(k * 17 - 3, 0, 7, 3)
        dot(k * 20, a, 3)
        if fog != None:
            dot(k * 10, -12, 10)
            dot(k * 10, -12, 9, 1)
            dot(k * 9, -12, 4, 2)
            # Keep every cap and its clear track on the native LCD raster.
            age = t - 23 - (0.31 if k < 0 else 0)
            join = ease((age - 2.01) / 0.24)
            fall = ease((age - 2.35) / 0.96) if k > 0 else 0
            cx = k * 10
            for j in range(int(fog * 89)):
                p = j * 2.39996
                r = 7.9 * sqrt((j * 1.31) % 1)
                sx, sy = cos(p) * r, sin(p) * r
                if k > 0 and -4 < sy < -3 + 9 * fall and abs(sx) < 2.3:
                    continue
                dot(cx + sx, -12 + sy, 0.89, 0)
            grow = ease((age - 0.85) / 1.18)
            if grow > 0.18:
                for i in ((-1, 1) if join < 1 else (1,)):
                    dx = cx + i * 1.75 * (1 - join)
                    dy = -15 + 9 * fall + i * 0.45 * (1 - join)
                    size = (1.69 * grow + 0.91 * join) * (0.74 if k < 0 else 1)
                    dot(dx, dy, size)
                    if size > 0.79:
                        dot(dx, dy, size - 0.44, 2)
                        dot(dx - 0.3 * size, dy - 0.3 * size, 0.32 * size, 0)
    for side in (-1,1):
        bx(side*10-2,-2,4,2,2)
        bx(side*10-3,13,6,2,1)
    for j in range(3):
        bx(-3+3*j,7,2,2,0 if int(t*5)%3==j else 3)
    bx(-5, -1, 11, 2)
    bx(-3, 1, 7, 1)
    bx(-4, 6, 10, 4, 2)
    if fog != None:
        bx(-3, -13, 7, 2)


def lcd(n, i, u, t):
    global dd
    a = Image.new("RGB", (212, 278), L[0])
    dd = ImageDraw.Draw(a)
    pbox(0, 0, 212, 20)
    st(32, 10, "STAGE " + str(i + 1), 10, 0)
    for j in range(8):
        pbox(68 + j * 11, 7, 8, 6, 0 if j <= i else 2)
    st(186, 10, "x " + str(100 + int(t) * 5), 10, 0)
    st(
        106,
        41,
        lang(
            [
                "冰汽水也会冒汗？",
                "哪一罐会湿？",
                "锁定罐壁",
                "空气里的水",
                "露点关卡",
                "水滴合体！",
                "眼镜起雾了",
                "水珠来自空气",
            ],
            [
                "CANS CAN SWEAT?",
                "WHICH GETS WET?",
                "ZOOM ON THE CAN",
                "VAPOR IN AIR",
                "THE DEW POINT",
                "DROPS COMBINE!",
                "FOGGY GLASSES",
                "WATER FROM AIR",
            ],
        )[i],
        20,
        3,
    )
    pbox(4, 58, 205, 2)
    for x in range(7, 209, 5):
        pbox(x, 62, 2, 1, 2)
    if i in (0, 1, 6, 7):
        for j in range(10):
            x = round(250 - ((j * 25 + 8 * t) % 275))
            pbox(x, 189 + j % 4 * 10, 24, 50, 1)
            for k in range(5):
                pbox(x + k * 4, 196 + j % 4 * 10, 2, 4, 0)
        for j in range(10):
            x = ((23 * j + 14 * t) % 241) - 14
            y = 85 + j * 39 % 98
            tw(x, y, 1 + int(t * 5 + j) % 4)
        pbox(0, 222, 212, 12)
        for l in range(22):
            pbox(l * 11, 224, 9, 4, 2)
            pbox(l * 11 - 5, 229, 8, 3, 1)
        if i in (0, 7):
            pc(119, 142 + 4 * sin(4 * t), 1, t, 1)
            hop=abs(sin(t*3))
            for k in (-1,1):
                pbox(39 + 7*k - 12,219,round(24-8*hop),3,2)
                if hop < .6:
                    pbox(39+k*round(29+10*hop),212-round(hop*9),4,2)
                    pbox(39+k*round(25+10*hop),217-round(hop*6),3,2)
            bot(39, 195 - 19 * hop, 1.5, t)
            st(176, 86, "+1", 18, 3, True)
            for j in range(3):
                plop(183 + 4 * sin(4 * t + j), 114 + (j * 38 + 41 * t) % 101, 5)
            st(44, 110, "!?", 31, 3, True)
        elif i == 1:
            for j, x in enumerate((48, 164)):
                pc(x, 151 + 6 * sin(t * 4 + j), 0.78, t, ease((u - 0.17) * 1.65) if j else 0)
                st(x, 80, lang(["常温", "冰镇"], ["ROOM TEMP", "COLD"])[j], 14)
                for k in range(7):
                    pbox(x - 27 + k * 8, 215, 6, 4, 3 if (not j or k < int(7 * u)) else 1)
            st(106, 151, "VS", 14)
        else:
            bot(106, 157 + 3 * sin(t * 5), 3.4, t, ease((u - 0.15) * 1.92))
    elif i == 2:
        z = 1.48 + ease(u) * 2.9
        pc(161 - 32 * z, 143, z, t, 1)
        for k in (-1, 1):
            for j in (-1, 1):
                x = 157 + 40 * j
                y = 147 + 55 * k
                pbox(x, y, 2, -k * 13 if k < 0 else 13)
                pbox(x - (10 if j == 1 else 0), y, 12, 2)
        pbox(0, 0, 212, 65, 0)
        pbox(0, 0, 212, 20)
        st(105, 10, "FOCUS     x" + str(round(z, 1)), 12, 0)
        st(106, 41, lang("锁定罐壁", "ZOOM ON THE CAN"), 20)
        pbox(0, 60, 212, 3)
    else:
        pbox(0, 65, 37, 168, 1)
        pbox(37, 65, 9, 168)
        for j in range(50):
            pbox(39, 65 + j * 4, 3, 2, 1)
        for j in range(18):
            pbox(1,90+8*j,3+j%3*2,1,2)
            pbox(43,88+8*j,2,4,0 if j==int(t*9)%18 else 2)
        for j in range(9):
            circ(5 + j * 7 % 27, 89 + (j * 19 - t * 18) % 139, 2, 2)
        st(18, 77, lang("汽水", "SODA"), 10)
        st(130, 77, lang("罐外空气", "OUTSIDE AIR"), 12)

        def atom(x, y, z):
            circ(x, y, z)
            circ(x - 1, y - 1, z * 0.66, 2)
            for k in (-1, 1):
                circ(x + z * k, y + z * 0.81, z * 0.64)
                circ(x + z * k, y + z * 0.81, z * 0.41, 0)

        for j in range(12):
            x = 66 + (j * 67 - t * 21) % 135
            y = 95 + j * 71 % 121
            if i == 4 and x >= 98:
                continue
            if i == 5 and (abs(y-183)<16 or x<99 or abs(y-149)<15):
                continue
            if i == 3 and 74 < x < 195 and 91 < y < 214:
                continue
            atom(x, y, 3)
        if i == 3:
            for k in (-1,1):
                for j in (-1,1):
                    xx=132+k*(40+round(3*sin(t*5)))
                    yy=135+j*36
                    pbox(xx-9*(k>0),yy,11,2,2)
                    pbox(xx,yy-9*(j>0),2,11,2)
            z, dx, dy, _ = pickup(t)
            xx, yy = round(132+38*dx), round(135+38*dy+5*sin(3*t))
            for side in (-1, 1):
                for j in range(5):
                    w = 3 + round(5*(.5+.5*sin(t*5-j)))
                    pbox(132+side*43-(w if side<0 else 0), 119+j*8, w, 4, 2)
            atom(xx, yy, round(20*z))
            pbox(xx-10*z,yy-9*z,max(1,round(6*z)),max(1,round(4*z)),0)
            pbox(xx-5*z,yy-12*z,max(1,round(4*z)),max(1,round(3*z)),0)
            pbox(xx+4*z,yy+3*z,max(1,round(4*z)),max(1,round(4*z)),1)
            st(132, 191, lang("水分子", "H2O MOLECULE"), lang(15, 13))
        if i == 4:
            temp = round(26 - 20 * ease((u - 0.17) * 1.44))
            pbox(99, 92, 106, 125)
            pbox(102, 95, 100, 119, 0)
            st(152, 110, lang("罐壁温度", "CAN TEMP"), 12)
            st(152, 139, str(temp) + "°C", 26)
            pbox(112, 160, 77, 8, 1)
            pbox(112, 160, temp * 3, 8)
            pbox(166, 156, 2, 17)
            st(152, 185, lang("露点 18°C", "DEW PT 18°C"), 12)
            st(152, 203, lang("示例", "EXAMPLE"), 10)
        if i in (4, 5):
            j = ease((u - 0.46) * 2.2) if i == 4 else 1
            v = u if i == 5 else 0
            for y, r in [(105, 7), (204, 9)]:
                plop(45 + j * r, y, j * r)
            with joining(a, 24, v, 0.61, 46, 150, 16, 27):
                if v < 0.61:
                    r = j * (4 + 12 * ease(v * 1.83))
                    for k in (-1, 1):
                        plop(46 + r, 150 + k * (27 - 14 * ease(v * 1.65)), r)
                else:
                    for k in range(6):
                        phase=k*tau/6+t
                        tw(72+30*cos(phase),151+39*ease((v-.76)*3.9)+30*sin(phase),1+k%3)
                    plop(68, 151 + 39 * ease((v - 0.76) * 3.9), 22)
            if i == 5:
                for j in range(3):
                    f=(t+j/3)%1
                    atom(169-76*f,149+9*sin(3*t+j),max(1,round(5*(1-f*f))))
                st(150, 183, lang("合体成功", "MERGED!") if v >= 0.61 else lang("水滴 +1", "DROP +1"), 14)
    pbox(0, 234, 212, 44, 0)
    pbox(0, 235, 212, 2)
    for k in range(24):
        pbox(k * 9, 240, 5, 1, 3)
    st(
        106,
        257,
        ["READY!", "P1     VS     P2", "ZOOM IN", "H2O", "COOL DOWN", "COMBO x 2", "FOG MODE", "CLEAR!"][
            i
        ],
        17,
    )
    im = a.resize((848, 1112), Image.Resampling.NEAREST)
    mask = gridmask()
    im.paste((38, 57, 25), (0, 0, 848, 1112), mask)
    base = casing().copy()
    base.paste(im, (116, 178))
    d = ImageDraw.Draw(base)
    for i in range(2):
        x = 451 + 178 * i
        d.rounded_rectangle(
            (x, 1491, x + 138, 1512),
            9,
            ("#573f21" if i else "#fff56a") if sin(t * 4) > 0 else ("#fff56a" if i else "#573f21"),
        )
    return base


@cache(1)
def gridmask():
    a = np.zeros((1112, 848), dtype=np.uint8)
    a[:, 3::4] = 39
    a[3::4, :] = 39
    return Image.fromarray(a)


if __package__:
    from .cooling import cooling
else:
    from cooling import cooling


@cooling
def draw(n, idx, u, t):
    if n == 24:
        return lcd(n, idx, u, t)
    if n == 25:
        return crt(idx, u, t)
    return mill(idx, u, t)


# 25 / "Night Signal", analogue science news.
navy = "101434"
hot = "ff3052"
pearl = "f2f1ff"
laser = "21edfc"
lemon = "ffd53e"
purp = "5138ac"


@cache(256)
def paint(color, w=0):
    q = sk.Paint(AntiAlias=True, Color=int(("ff" if len(color) == 6 else "") + color, 16))
    if w:
        q.setStyle(sk.Paint.kStroke_Style)
        q.setStrokeWidth(w)
        q.setStrokeCap(sk.Paint.kRound_Cap)
        q.setStrokeJoin(sk.Paint.kRound_Join)
    return q


@cache(70)
def typ(s, f):
    return sk.Font(sk.Typeface.MakeFromFile(font_path(f)), s)


def text(x, y, t, s, c, f="msyhbd.ttc", edge=None, b=2):
    if EN and f == "msyhbd.ttc":
        f = "arialbd.ttf"
        limit = {(1, 4): 410, (328, 665): 278, (241, 719): 363, (271, 118): 401}.get((x, y))
        if limit:
            s = min(s, s * limit / typ(s, f).measureText(t))
    a = typ(s, f)
    w = a.measureText(t)
    m = a.getMetrics()
    if edge:
        G.drawString(t, x - w / 2, y - (m.fAscent + m.fDescent) / 2, a, paint(edge, b))
    G.drawString(t, x - w / 2, y - (m.fAscent + m.fDescent) / 2, a, paint(c))


def box(x, y, w, h, c, r=0, l=0):
    G.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, paint(c, l))


def oval(x, y, w, h, c, l=0):
    G.drawOval(sk.Rect.MakeXYWH(x - w, y - h, 2 * w, 2 * h), paint(c, l))


def disc(x, y, r, c, l=0):
    if r > 0.15:
        G.drawCircle(x, y, r, paint(c, l))


def ln(x, y, X, Y, c, l=1):
    G.drawLine(x, y, X, Y, paint(c, l))


def pg(arr, c, l=0):
    q = sk.Path().moveTo(*arr[0])
    for pt in arr[1:]:
        if len(pt) == 4:
            q.quadTo(*pt)
        else:
            q.lineTo(*pt)
    if not l:
        q.close()
    G.drawPath(q, paint(c, l))


def tr(x, y, z=1, a=0):
    G.save()
    G.translate(x, y)
    G.rotate(a)
    G.scale(z, z)


def end():
    G.restore()


def dot(x, y, r):
    if r <= 0.4:
        return
    disc(x, y, r + 1, navy)
    disc(x, y, r, laser)
    disc(x, y - 1, 0.72 * r, "3877c9")
    if r>7:
        disc(x+.38*r,y+.29*r,.23*r,laser)
        disc(x+.45*r,y+.23*r,.12*r,pearl)
        disc(x-.60*r,y+.18*r,.065*r,pearl)
    disc(x - r * 0.23, y - r * 0.38, r * 0.31, pearl)


def spin(x, y, r, color):
    pg(
        [
            (x, y - r),
            (x + 2, y - 2),
            (x + r, y),
            (x + 2, y + 2),
            (x, y + r),
            (x - 2, y + 2),
            (x - r, y),
            (x - 2, y - 2),
        ],
        color,
    )


def setCanvas(a):
    global G
    s = sk.Surface(a)
    G = s.getCanvas()
    G.scale(2, 2)
    return s


def gridball(x, y, sz):
    tr(x, y, sz, -19)
    disc(0, 0, 118, "223eb2")
    disc(0, 0, 119, laser, 2)
    for j in range(7):
        oval(0, 0, 117 - 16 * j, 118, "4098ef", 1.8)
        oval(0, (j - 3) * 31, sqrt(118**2 - ((j - 3) * 31) ** 2), 9, "4098ef", 1.8)
    pg(
        [
            (-114, -23),
            (-94, -53),
            (-62, -61),
            (-37, -51),
            (-21, -60),
            (14, -54),
            (4, -33),
            (-12, -18),
            (-31, -17),
            (-53, 12),
            (-66, 15),
            (-83, -8),
            (-108, -5),
        ],
        "4098ef",
    )
    pg(
        [
            (-66, 11),
            (-52, 12),
            (-30, 26),
            (-23, 46),
            (-34, 63),
            (-40, 91),
            (-51, 93),
            (-54, 64),
            (-71, 36),
        ],
        "4098ef",
    )
    pg(
        [
            (2, -22),
            (61, -56),
            (81, -26),
            (51, -27),
            (29, -16),
            (46, -3),
            (72, 7),
            (76, 17),
            (48, 19),
            (21, 52),
            (-11, 9),
        ],
        "4098ef",
    )
    oval(0, 3, 150, 30, hot, 4)
    end()


@cache(2)
def tvbg(micro):
    a = np.zeros((1920, 1080, 4), np.uint8)
    s = setCanvas(a)
    box(0, 0, 540, 960, "17172c")
    box(8, 12, 524, 907, "908499", 42)
    box(9, 20, 523, 921, "494762", 42)
    box(17, 24, 506, 906, "686879", 34)
    box(24, 30, 492, 841, "191533", 29)
    box(30, 35, 480, 827, "040729", 28)
    G.save()
    G.clipRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(38, 48, 464, 802), 20, 20), True)
    box(38, 48, 464, 802, "1f226e")
    for j in range(12):
        pg([(38, 136 + j * 41), (502, 51 + j * 41), (502, 83 + j * 41), (38, 169 + j * 41)], "202c86")
    gridball(292, 350, 1.69)
    for j in range(0, 73, 3):
        y = 563 + j * 3.6
        ln(38, y, 502, y, "5160c0", 2)
    for k in range(17):
        ln(270 + (k - 8) * 15, 560, 270 + (k - 8) * 88, 766, "5160c0", 2)
    if micro:
        box(52, 220, 436, 400, navy, 12)
        box(54, 222, 432, 397, "061a4b", 11)
        for i in range(12):
            ln(67 + 36 * i, 225, 67 + 36 * i, 614, "192d62")
        for i in range(11):
            ln(54, 235 + i * 36, 485, 235 + i * 36, "192d62")
        box(53, 222, 434, 396, laser, 12, 1)
    box(38, 634, 464, 219, "070e32")
    box(38, 634, 464, 4, laser)
    pg([(38, 637), (174, 637), (149, 696), (38, 696)], hot)
    pg([(181, 637), (502, 637), (502, 696), (155, 696)], "1845bb")
    text(100, 665, lang("快 讯", "NEWS"), 24, pearl)
    box(38, 697, 464, 44, "fff3ce")
    box(38, 743, 464, 108, "0f1641")
    box(38, 837, 464, 4, "245ee7")
    pg([(38, 48), (198, 48), (173, 99), (38, 99)], "090d32")
    text(113, 74, "Q /  07", 28, pearl, "arialbi.ttf")
    for j in range(4):
        ln(153 + j * 7, 86, 162 + j * 7, 61, [laser, "719bf4", hot, pearl][j], 3)
    end()
    for j in range(30):
        box(48 + j * 7, 885, 3, 29, "232130", 1)
    for j in range(2):
        disc(431 + j * 41, 901, 17, navy)
        disc(431 + j * 41, 899, 15, "9b9ca9")
        disc(431 + j * 41, 900, 12, "474453")
        ln(431 + j * 41, 899, 436 + j * 41, 891, pearl, 1.5)
    text(333, 900, "VISION / 2000", 15, "d7dfea", "arialbi.ttf")
    disc(274, 899, 4, "c5ff57")
    return a


def anchor(x, y, z, t, fog=-1):
    # antennae, electric blue fringe, flared shoulder pads
    tr(x, y, z, 3 * sin(t * 3))
    for k in [-1, 1]:
        ln(k * 48, -69, k * 99, -136, navy, 8)
        ln(k * 48, -69, k * 99, -136, laser, 3)
        disc(k * 99, -136, 11, navy)
        disc(k * 99, -136, 8, hot)
    for i, c in enumerate([navy, "a59eef", pearl]):
        box(-104 + i * 6, -103 + i * 5, 208 - i * 12, 182 - i * 13, c, 43 - i * 3)
    for k in [-1, 1]:
        box(k * 105 - 15, -40, 30, 61, navy, 9)
        box(k * 109 - 12, -35, 24, 45, hot, 7)
        ln(k * 111, -28, k * 111, 0, pearl, 4)
    for j in range(15):
        box(-58+8*j,57,5,6,laser if j<int(t*12)%16 else navy,1)
    for k in (-1,1):
        disc(k*99,-136,12+(t*16)%11,"73f3629b",1.6)
        disc(k*99-2,-139,2.5,pearl)
    box(-84, -76, 168, 126, "0d1c4b", 28)
    box(-77, -70, 154, 110, "0e2258", 23)
    for j in range(5):
        ln(-51 + j * 7, -44, -61 + j * 7, -29, "264584", 3)
    for k in [-1, 1]:
        a = k * 42
        if cos(t * 5) > 0.91:
            ln(a - 11, -17, a + 11, -17, laser, 5)
        else:
            oval(a, -19, 10, 22, laser)
            disc(a - 2, -28, 4, pearl)
        ln(a - 8, 11, a + 8, 11, hot, 4)
    oval(0, 23, 11, 3 + 6 * abs(sin(t * 13)), laser)
    if fog >= 0:
        ln(-25, -20, 25, -20, lemon, 9)
        for k in [-1, 1]:
            a = 47 * k
            disc(a, -19, 43, navy, 12)
            disc(a, -19, 43, lemon, 7)
            condensate(G, 25, k, a, -19, 37, t - 23)
    pg(
        [(-40, 76), (-102, 82), (-146, 111), (-152, 173), (152, 173), (146, 111), (102, 82), (40, 76)],
        navy,
    )
    pg(
        [(-40, 78), (-103, 89), (-136, 119), (-141, 166), (141, 166), (136, 119), (102, 89), (40, 78)],
        "315cdf",
    )
    pg([(-44, 78), (0, 154), (44, 78)], pearl)
    pg([(-11, 94), (0, 108), (-8, 143), (0, 154), (8, 143), (2, 109), (12, 94)], hot)
    for k in [-1, 1]:
        pg([(k * 44, 76), (k * 76, 90), (k * 57, 113), (k * 72, 122), (k * 19, 150)], laser)
    end()


def tellycan(x, y, z, t, wet=1, ang=0):
    tr(x, y, z, ang)
    box(-74, -129, 148, 261, navy, 27)
    box(-70, -126, 140, 253, "1baccc", 25)
    box(-65, -116, 120, 231, "33e5ea", 19)
    box(-56, -110, 9, 218, pearl, 3)
    for k in [-1, 1]:
        oval(0, k * 122, 63, 11, navy)
        oval(0, k * 120, 61, 10, "a3a8c7")
    oval(0, -123, 59, 8, pearl)
    oval(0, -123, 43, 4, "8b93ba")
    oval(7, -125, 15, 3, navy)
    pg([(-70, 21), (69, -87), (69, 4), (-69, 101)], hot)
    pg([(-69, 3), (69, -102), (69, -89), (-69, 17)], pearl)
    # Cyan and crimson registration stripes share the can's diagonal.
    for j in range(14):
        for k in range(3):
            disc(-61+9*j,24-6.83*j+5*k,2.2-k*.54,"af103f7d")
    for j in range(5):
        ln(-67,102+j*3,68,6+j*3,[lemon,hot,navy,pearl,laser][j],2.3)
    for j in range(8):
        x0=-38+8*j
        h=6+10*abs(sin(t*4+j))
        box(x0,-97,4,h,navy,1)
    for k in range(2):
        spin(-36+k*77,-69+138*k,8+4*sin(4*t+k),pearl)
    xx=-49+8*cos(2*t)
    pg([(xx,-101),(xx+9,-100),(xx-4,92),(xx-10,93)],"59ffffff")
    tr(0, -3, 1, -15)
    text(0, 0, "ION", 53, pearl, "arialbi.ttf", navy, 11)
    text(0, 31, "W A V E", 15, navy, "arialbd.ttf", pearl, 2)
    end()
    text(0, 96, "SODA", 15, navy, "arialbd.ttf")
    rng = Random(92)
    for j in range(32):
        x1, y1 = rng.randint(-67, 67), rng.randint(-103, 96)
        if abs(y1) < 44 and abs(x1) < 50:
            continue
        dot(x1, y1, wet * (j % 6 + 2))
    f=(.42*t)%1
    y0=-65+157*f*f
    for j in range(1,5):
        dot(55,y0-6*j,wet*(4-.7*j)*ease(f*4))
    dot(55,y0,wet*10*ease(12*f)*ease(12*(1-f)))
    opening(G, 25, t)
    end()


def crt(idx, u, t):
    a = tvbg(3 <= idx <= 5).copy()
    s = setCanvas(a)
    G.save()
    G.clipRect(sk.Rect.MakeXYWH(38, 100, 464, 534))
    if idx in (0, 7):
        anchor(186, 423, 1.23, t)
        box(34, 575, 480, 78, "0b1336")
        box(34, 563, 480, 16, "fcc438")
        tellycan(371, 419 + 3 * sin(3 * t), 1.29, t, 1, -6 + 3 * sin(t * 2))
        for j in range(3):
            spin(474, 342 + j * 73, 8 + 5 * cos(t * 6 + j), lemon)
    elif idx == 1:
        for j, x in enumerate((153, 387)):
            tellycan(x, 412 + sin(t * 4) * 7, 1.17, t, ease((u - 0.2) * 1.6) if j else 0)
            text(
                x,
                597,
                lang(["常温", "冰镇"], ["Room temp.", "Cold"])[j],
                28,
                pearl,
                "msyhbd.ttc",
                navy,
                4,
            )
        text(270, 434, "VS", 38, lemon, "arialbi.ttf", navy, 8)
    elif idx == 2:
        k = 1.25 + 3.4 * ease(u)
        tellycan(364 - 56 * k, 437, k, t, 1, -4)
        q = 104 + 13 * cos(4 * t)
        disc(355, 425, q, lemon, 4)
        for j in range(4):
            tr(355, 425, 1, 90 * j)
            ln(0, -q + 18, 0, -q - 13, lemon, 4)
            end()
    elif idx == 6:
        anchor(270, 444, 1.47, t, ease((u - 0.12) * 1.8))
    else:
        box(60, 229, 86, 380, "b3335e")
        box(131, 229, 21, 380, "cddcff")
        ln(142, 229, 142, 607, "7077a7", 4)
        for j in range(22):
            ln(145,240+16*j,149,234+16*j,navy,1.6)
            if j%3==0: ln(132,240+16*j,137,235+16*j,pearl,2)
        for j in range(16):
            box(171+j*19,589,13,3+9*abs(sin(t*5-j)),laser if j<12 else hot)
        text(96, 255, lang("汽水", "Soda"), 22, pearl)
        text(326, 259, lang("罐外空气", "Outside air"), 24, laser)

        def mol(x, y, r, an):
            for k in (-1, 1):
                xx = x + r * 1.62 * cos(an + k * 0.91)
                yy = y + r * 1.62 * sin(an + k * 0.91)
                ln(x, y, xx, yy, laser, max(1, r * 0.35))
                disc(xx, yy, r * 0.62, pearl)
            disc(x, y, r, hot)
            disc(x - r * 0.23, y - r * 0.37, r * 0.3, "ffd4da")

        rng = Random(38)
        for j in range(21):
            oval(
                rng.uniform(66, 125),
                282 + (rng.uniform(0, 309) - t * 19) % 312,
                j % 5 + 2,
                j % 5 + 2,
                "ffab94",
                1.4,
            )
            xx = 175 + (rng.uniform(0, 298) - t * 29) % 290
            yy = 339 + rng.uniform(-40, 234)
            if idx == 5 and (xx<255 or abs(yy - 420) < 42):
                continue
            if idx == 3 and abs(yy - 543) < 38:
                continue
            if idx == 3 and 195 < xx < 427 and 325 < yy < 549 or idx == 4 and xx > 240:
                continue
            mol(xx, yy, 5 + j % 4, t + j)
        if idx == 3:
            for side in (-1,1):
                for sign in (-1,1):
                    xx,yy=311+side*106,402+sign*94
                    pg([(xx-side*26,yy),(xx,yy),(xx,yy-sign*27)],laser,3)
            focus=300+198*((t*.51)%1)
            ln(211,focus,410,focus,"7767eaff",2)
            with closeup(G, 25, t, 311, 401, 95):
                mol(311, 401, 36, 1.4 + sin(t * 4) * 0.46)
            text(313, 543, lang("水分子", "Water molecule"), 28, lemon)
        if idx == 4:
            temp = 26 - round(20 * ease((u - 0.25) * 1.58))
            box(263, 292, 188, 280, navy, 10)
            box(263, 292, 188, 280, pearl, 10, 2)
            text(357, 327, lang("罐壁温度", "Can surface"), 22, pearl)
            text(357, 397, f"{temp}°C", 56, hot if temp >= 18 else laser, "arialbd.ttf")
            ln(284, 454, 431, 454, "45589f", 10)
            ln(284, 454, 284 + 4.9 * temp, 454, hot if temp >= 18 else laser, 10)
            ln(372, 438, 372, 470, lemon, 2)
            text(358, 506, lang("露点 18°C", "Dew point 18°C"), lang(25, 21), lemon)
            text(358, 546, lang("示例", "Example"), 17, pearl)
        if idx != 3:
            q = ease((u - 0.51) * 2.47) if idx == 4 else 1
            v = u if idx == 5 else 0
            for y, r in [(269, 11), (317, 23), (552, 16), (584, 9)]:
                dot(153 + r * q, y, r * q)
            with joining(G, 25, v, 0.66, 153, 419, 33, 48):
                if v < 0.66:
                    r = q * (9 + 24 * ease(v * 1.7))
                    for k in [-1, 1]:
                        dot(153 + r, 419 + k * (48 - 23 * ease(v * 1.49)), r)
                else:
                    yy=419+125*ease((v-.7)*3.5)
                    ln(155,418,155,yy,laser,3)
                    tr(153,yy)
                    recoil=.23*cos(49*(v-.66))*(1-ease((v-.66)*4.2))
                    G.scale(1-recoil,1+recoil)
                    dot(45,0,45)
                    end()
            if idx == 5:
                text(
                    lang(340, 375),
                    420,
                    lang("凝结", "Forming") if v < 0.66 else lang("汇合", "Merging"),
                    36,
                    lemon,
                    "msyhbd.ttc",
                    navy,
                    5,
                )
                for j in range(3):
                    pg([(272 - j * 16, 407), (262 - j * 16, 420), (272 - j * 16, 433)], laser, 3)
    box(38, 100, 464, 101, "122275")
    ln(38, 195, 502, 195, hot, 6)
    ln(38, 200, 502, 200, laser, 3)
    tr(270, 146)
    G.skew(-0.13, 0)
    text(
        1,
        4,
        lang(
            [
                "冰汽水也会冒汗？",
                "哪一罐先湿？",
                "追踪罐壁水珠",
                "空气里的水",
                "关键是露点",
                "水滴越聚越大",
                "镜片也起雾了",
                "水珠来自空气",
            ],
            [
                "Why do cans sweat?",
                "Which gets wet?",
                "Tracking the drop",
                "Water in the air",
                "The dew point",
                "Drops grow bigger",
                "Foggy lenses",
                "Water from thin air",
            ],
        )[idx],
        45,
        pearl,
        "msyhbd.ttc",
        navy,
        5,
    )
    end()
    end()
    box(383, 52, 111, 42, hot, 6)
    disc(401, 72, 6, lemon if sin(t * 3) > 0 else pearl)
    text(448, 73, "LIVE", 25, pearl, "arialbi.ttf")
    text(285, 74, f"00 : 00 : {int(t):02}", 19, pearl, "consolab.ttf")
    text(
        328,
        665,
        lang(
            [
                "未开封的汽水罐",
                "常温对比冰镇",
                "切入微观画面",
                "看不见的水蒸气",
                "罐壁温度下降",
                "水蒸气凝结",
                "暖湿空气碰上冷镜片",
                "罐外的水来自空气",
            ],
            [
                "Unopened soda can",
                "Room temp. vs. cold",
                "A microscopic view",
                "Invisible water vapor",
                "The can cools the air",
                "Vapor turns to liquid",
                "Cold lenses, humid air",
                "The water came from air",
            ],
        )[idx],
        26,
        pearl,
    )
    text(
        241,
        719,
        lang("气 象 台     /     科 学 特 别 报 道", "WEATHER    /    SCIENCE SPECIAL"),
        19,
        navy,
    )
    for j in range(3):
        x = 414 + j * 21 + 3 * sin(t * 4)
        pg([(x, 709), (x + 12, 719), (x, 729)], hot, 4)
    im = Image.frombytes("RGB", (1080, 1920), a, "raw", "BGRX")
    roi = im.crop((78, 99, 1000, 1693))
    r, g, b = roi.split()
    r = r.transform(r.size, Image.Transform.AFFINE, (1, 0, 3, 0, 1, 0))
    b = b.transform(b.size, Image.Transform.AFFINE, (1, 0, -3, 0, 1, 0))
    roi = Image.merge("RGB", (r, g, b))
    roi.paste((6, 5, 19), (0, 0, 922, 1594), bars())
    row = int((t * 186) % 1519)
    roi.paste(roi.crop((0, row, 891, row + 4)), (9, row))
    if 0 < t % 3.5 < 0.08:
        for i in range(7):
            y = int(24 + (t * 1290 + 80 * i) % 1510)
            roi.paste(roi.crop((30, y, 920, y + 15)), (6, y))
    im.paste(roi, (78, 99))
    return im


@cache(1)
def bars():
    y, x = np.ogrid[:1594, :922]
    rad = np.maximum(0, ((x - 461) / 470) ** 4 + ((y - 797) / 818) ** 4 - 0.32)
    a = rad * 54 + np.random.default_rng(1931).normal(9, 8, rad.shape)
    a[3::5] += 41
    a[4::5] += 19
    return Image.fromarray(np.clip(a, 0, 215).astype("uint8"))


# 26 / Isometric beverage works. Parallel projection with 120° between axes.
D = "13334d"
GRAY = "6393a3"
P = "f5f4df"
ICE = "badce0"
B = "297b96"
O = "ee5534"
Y = "ffb329"
N = "123747"
F = "62c4ca"


def iso(x, y, z=0):
    return (270 + 0.8660254 * (x - y), 550 + 0.5 * (x + y) - z)


def wire(p, q, c, w=1):
    ln(*iso(*p), *iso(*q), c, w)


def block(x, y, z, w, l, h, p=P, a="719cab", b="376780"):
    a0 = iso(x, y, z + h)
    a1 = iso(x + w, y, z + h)
    a2 = iso(x + w, y + l, z + h)
    a3 = iso(x, y + l, z + h)
    pg([a3, a2, iso(x + w, y + l, z), iso(x, y + l, z)], a)
    pg([a2, a1, iso(x + w, y, z), iso(x + w, y + l, z)], b)
    pg([a0, a1, a2, a3], p)


def pipe(x, y, z, r, h, top, front, shade):
    X, Y0 = iso(x, y, z)
    oval(X, Y0, r, r * 0.52, front)
    box(X - r, Y0 - h, 2 * r, h, front)
    box(X + r * 0.5, Y0 - h, r * 0.5, h + r * 0.18, shade)
    oval(X, Y0 - h, r, r * 0.52, top)


def worker(x, y, z, t, k=1):
    X, Y0 = iso(x, y, z)
    tr(X, Y0, k)
    oval(0, 0, 18, 7, "790b475b")
    for j in (-1, 1):
        box(j * 6 - 4, -16, 9, 17, D, 4)
        box(j * 6 - 6, -5, 11, 6, N, 2)
    box(-12, -37, 24, 26, "285695", 7)
    box(-10, -34, 20, 17, O, 2)
    box(-10, -23, 20, 4, Y)
    for j in (-1, 1):
        a = 7 * sin(t * 4) if j > 0 else 3
        ln(j * 10, -30, j * 17, -17 - a * 1.8, "294268", 8)
        disc(j * 17, -17 - a * 1.8, 4, P)
    disc(0, -41, 14, "f2b57b")
    box(-14, -48, 26, 11, D, 5)
    ln(-9, -45, -7, -41, ICE, 2)
    oval(1, -53, 15, 11, Y)
    oval(-2, -49, 18, 5, "eb7a17")
    oval(-2, -50, 18, 4, Y)
    ln(6,-46,8,-42,ICE,1.7)
    box(2,-58,5,6,P,1)
    box(-8,-34,5,5,P,1)
    box(-5, -63, 6, 9, "ffd976", 2)
    end()


def belt(v, t):
    block(-178, v - 43, 21, 356, 86, 16, "123344", "184864", "195366")
    for j in range(23):
        x = -175 + (j * 15.1 + t * 25) % 348
        block(x, v - 40, 37, 11, 80, 2, "81b7bc", "588695", "417080")
    for xx in range(-173, 171, 21):
        X, Q = iso(xx, v + 43, 29)
        disc(X, Q, 4, "b7d6ce")
        disc(X, Q, 2, D)
    for k in [-1, 1]:
        block(-181, v + 42 * k, 36, 359, 3, 3, "dde7d7", "4eaac0", "2c7382")


@cache(1)
def factory():
    a = np.zeros((1920, 1080, 4), np.uint8)
    s = setCanvas(a)
    box(0, 0, 540, 960, "c2e7dc")
    for j in range(-30, 31):
        wire((j * 32, -1000, -30), (j * 32, 1000, -30), "9cd4cf", 0.8)
        wire((-1000, j * 32, -30), (1000, j * 32, -30), "9cd4cf", 0.8)
    for k in range(3):
        block(-150, -148, -41 + k * 7, 324, 318, 7, "85c4be", "85c4be", "85c4be")
    block(-157, -157, -8, 314, 314, 32, "dfefdb", "3b7a8d", "27546e")
    block(-157, -157, 16, 314, 314, 4, "c9dada", "f1ab2c", "eb6d42")
    block(-159, -159, 21, 318, 318, 7, "bad0c8", "669498", "496e70")
    for x in range(-145, 160, 26):
        wire((x, -159, 28), (x, 159, 28), "95bcb9")
        wire((-159, x, 28), (159, x, 28), "95bcb9")
    for x in (-132, -90, -48):
        block(x, -148, 28, 39, 53, 96 + (-x) * 0.29, ICE, GRAY, B)
        for j in range(4):
            block(x + 3, -100, 44 + j * 18, 32, 6, 10, D, "23566e", D)
    # Silos, vents and stack.
    for i, x in enumerate([-98, -53, 3, 57]):
        h = [192, 151, 98, 149][i]
        pipe(x, -123, 143, 19, h - 45, P, ICE, GRAY)
        for z0 in range(149, h + 80, 40):
            pipe(x, -123, z0, 20, 17, "ffad66", O, "b63739")
        pipe(x, -123, 98 + h, 21, 8, GRAY, GRAY, D)
        oval(*iso(x, -123, 106 + h), 15, 8, D)
    block(56, -150, 28, 65, 83, 126, ICE, B, D)
    block(60, -146, 151, 48, 32, 17, P, GRAY, B)
    for i in range(5):
        block(64 + i * 8, -143, 168, 4, 25, 2, D, D, D)
        block(60, -77, 55 + i * 18, 55, 12, 9, "74bac1", D, N)
    block(143, -145, 28, 14, 160, 8, P, GRAY, B)
    for j in range(10):
        wire((151, -140 + j * 17, 37), (151, -140 + j * 17, 64), Y, 3)
    wire((151, -140, 65), (151, 15, 65), O, 4)
    # Yellow lattice crane supported from the rear left corner.
    block(-151, 41, 25, 50, 45, 47, "feca4e", O, "cc4735")
    for z in range(72, 345, 39):
        for y in [45, 73]:
            wire((-145, y, z), (-115, y, z + 39), O, 4)
            wire((-115, y, z), (-145, y, z + 39), Y, 4)
        block(-148, 42, z, 35, 34, 5, "ffdc4d", "ce6023", "b75131")
    for x in [-145, -115]:
        for y in [45, 73]:
            block(x, y, 74, 6, 6, 265, "ffe692", Y, O)
    block(-166, 40, 319, 62, 48, 31, P, Y, O)
    block(-158, 42, 324, 41, 47, 17, D, D, B)
    # Orange traversing arm.
    for z in (354, 374):
        block(-165, 27, z, 239, 30, 6, "ffe598", Y, "bf432d")
    for x in range(-161, 48, 29):
        wire((x, 57, 378), (x + 15, 57, 357), O, 4)
        wire((x + 15, 57, 357), (x + 29, 57, 378), O, 4)
    block(-165, 20, 345, 37, 43, 40, D, B, D)
    for j in range(4):
        block(-157 + j * 8, 19, 385, 5, 47, 3, Y, O, Y)
    box(0, 768, 540, 192, D)
    box(0, 768, 540, 5, Y)
    for i in range(28):
        pg([(i * 21, 760), (i * 21 + 10, 760), (i * 21, 773), (i * 21 - 10, 773)], D)
    for j in range(12):
        box(38 + j * 17, 893, 12, 22, ["66c2bf", "509699", "2a5168"][j // 4])
    text(393, 903, "BOTTLING  CO.", 18, ICE, "arialbd.ttf")
    return a


def crate(x, y, z):
    block(x, y, z, 44, 42, 33, "edb761", "c86939", "9e5637")
    block(x + 18, y, z + 33, 8, 42, 1, "fff4cd", P, "e0ac55")
    block(x + 18, y + 41, z, 8, 2, 33, "fff4cd", P, "e0ac55")


def tank(x, y, z, t, wet=1):
    tr(x, y, z)
    oval(0, 0, 78, 35, "87112e44")

    for yo, r, c in [(-8, 68, D), (-12, 69, ICE), (-15, 70, B), (-20, 74, "ae2637")]:
        oval(0, yo, r, r * 0.49, c)
    box(-74, -204, 148, 186, "f75829")
    box(-68, -194, 18, 181, "ff9a41")
    box(-64, -190, 5, 163, "fff299")
    box(45, -197, 29, 196, "c03323")
    box(65, -192, 7, 182, "ff7944")
    oval(0, -202, 74, 39, "e53823")
    oval(0, -209, 71, 38, O)
    oval(0, -218, 66, 34, D)
    oval(0, -222, 66, 34, P)
    oval(0, -222, 60, 30, GRAY)
    oval(0, -220, 55, 26, ICE)
    oval(-16, -214, 20, 13, GRAY, 3)
    oval(9, -222, 16, 10, D, 6)
    oval(10, -224, 16, 10, P, 5)
    pg(
        [(-74, -95), (-52, -114), (-11, -125), (47, -133), (74, -150), (74, -112), (4, -75), (-74, -46)],
        "ffdd66",
    )
    for j in range(20):
        a=tau*j/20
        disc(60*cos(a),-218+29*sin(a),1.5,D)
    for j in range(9):
        x0=-36+j*8
        box(x0,-157,5,9,Y if int(t*6)%9==j else "b12b18",.8)
    for j in range(5):
        ln(-57+j*6,-34,-53+j*6,-41,P,2)
        ln(36+j*6,-35,40+j*6,-42,Y,2)
    disc(0, -93, 42, D)
    disc(0, -93, 38, "007d88")
    disc(0, -93, 34, P)
    pg([(4, -122), (-22, -91), (-6, -91), (-15, -66), (19, -99), (4, -99), (17, -122)], O)
    for j in range(16):
        a=tau*j/16+t*.7
        disc(36*cos(a),-93+36*sin(a),1.35,P if j%4 else Y)
    # Embossed seams, retaining screws and a light on the pressed lid.
    for side in (-1,1):
        for y0 in (-166,-17):
            for j in range(3):
                xx=side*(50+8*j)
                yy=y0-3*j
                disc(xx,yy,3,D)
                disc(xx,yy-.5,2.2,ICE)
                ln(xx-1,yy-1.5,xx+1,yy+.5,D,1)
    phi=t*1.4
    oval(48*cos(phi),-220+21*sin(phi),6,2.3,P)
    oval(-47+5*cos(t*2),-92,4,72,"6fffee95")
    text(0, -29, "F I Z Z", 17, P, "arialbd.ttf")
    rng = Random(26)
    for i in range(35):
        xx, yy = rng.uniform(-67, 67), rng.uniform(-163, -12)
        if abs(xx) < 45 and -135 < yy < -10:
            continue
        dot(xx, yy, wet * (2 + i % 5))
    dot(52, -132 + 104 * ease((t * 0.36) % 1), 9 * wet)
    opening(G, 26, t)
    end()


def microfactory(i, t, u):
    # wall specimen in front of a travelling overhead gripper
    box(32, 258, 476, 412, D, 18)
    box(42, 268, 456, 393, "e8f6e3", 12)
    for j in range(19):
        ln(49 + j * 24, 292, 49 + j * 24, 642, "b6dcd4")
    for j in range(14):
        ln(49, 301 + j * 24, 485, 301 + j * 24, "b6dcd4")
    box(44, 532, 452, 128, "ff9837", 9)
    box(43, 519, 454, 36, "3b7986")
    box(43, 519, 454, 7, "b2ced8")
    for j in range(33):
        ln(49 + j * 14, 548, 54 + j * 14, 533, D, 2)
    for j in range(16):
        y0=312+12*j
        ln(51,y0,55+4*(j%4==0),y0,D,1.5)
    for j in range(2):
        x0=87+311*j
        for k in range(7):
            box(x0+k*9,522,6,4,Y if int(t*9)%7==k else D,.8)
    box(212, 523, 116, 23, D, 5)
    text(270, 535, lang("罐  壁", "CAN WALL"), 16, P)
    text(270, 607, lang("汽 水", "Soda"), 28, D)
    text(104, 302, lang("空 气", "Air"), 22, D)

    def mol(x, y, r, a):
        for k in [-1, 1]:
            X = x + 1.45 * r * sin(a + k * 0.91)
            y0 = y + 1.45 * r * cos(a + k * 0.91)
            ln(x, y, X, y0, D, 0.33 * r)
            disc(X, y0, 0.68 * r, D)
            disc(X, y0, 0.55 * r, P)
        disc(x, y, r * 1.08, D)
        disc(x, y, r, O)
        disc(x - r * 0.24, y - r * 0.32, r * 0.24, "ffd880")

    rng = Random(51)
    for k in range(33):
        x0 = rng.uniform(56, 477)
        y0 = 571 + (rng.uniform(0, 70) - t * 26) % 78
        if abs(x0 - 270) > 55:
            disc(x0, y0, k % 6 + 2, "ffdc6a", 1.8)
        xx = 64 + (rng.uniform(0, 410) + t * 18) % 410
        yy = 344 + (k * 57 + t * 31) % 152
        if i==5 and 143<xx<407 and (yy<377 or 185<xx<312):
            continue
        if i == 3 and 162 < xx < 409 or i == 4 and xx > 208:
            continue
        if k % 2 == 0:
            mol(xx, yy, 5 + k % 4, t + k)
    if i == 3:
        # Twin inspection jaws approach, stop short of the molecule and retract.
        for side in (-1,1):
            xx=270+side*(122-18*ease(4*u)*(1-ease(4*u-3)))
            box(xx-4,326,8,101,D,3)
            box(xx-2,332,4,89,GRAY,2)
            for yy in (328,425):
                ln(xx,yy,xx-16*side,yy,D,8)
                ln(xx,yy,xx-16*side,yy,Y,4)
                disc(xx,yy,3,P)
        with closeup(G, 26, t, 270, 366, 87):
            mol(270, 366, 37, 0.34 * sin(2 * t))
        text(270, 473, lang("水分子", "Water molecule"), 28, D)
    if i == 4:
        temp = 26 - round(20 * ease((u - 0.24) * 1.58))
        box(232, 287, 239, 178, D, 12)
        text(292, 319, lang("罐壁", "Surface"), 24, P)
        text(390, 319, f"{temp}°C", 38, Y if temp >= 18 else laser, "arialbd.ttf")
        for k in range(30):
            box(
                249 + k * 6.8,
                361,
                5,
                22,
                Y if k < temp and temp >= 18 else laser if k < temp else "375363",
            )
        ln(371, 352, 371, 395, P, 2)
        text(355, 423, lang("露点 18°C（示例）", "Dew point 18°C (example)"), lang(20, 16), P)
    if i != 3:
        q = ease((u - 0.44) * 2.6) if i == 4 else 1
        f = u if i == 5 else 0
        for x, r in [(87, 12), (135, 18), (362, 15), (427, 9)]:
            dot(x, 517 - r * q, r * q)
        with joining(G, 26, f, 0.62, 249, 517, 33, 58, True):
            if f < 0.62:
                r = q * (12 + 21 * ease(f * 1.69))
                for k in [-1, 1]:
                    dot(249 + k * (58 - 33 * ease(f * 1.67)), 517 - r, r)
            else:
                tr(249,517)
                flex=.19*(1-ease((f-.62)*4))*cos(43*(f-.62))
                G.scale(1+flex,1/(1+flex))
                dot(0,-47,47)
                end()
        if i == 5:
            text(
                275,
                341,
                lang("凝结", "Drops form") if f < 0.62 else lang("汇成大水滴", "One big drop"),
                27,
                D,
                "msyhbd.ttc",
                P,
                5,
            )
            for k in range(3):
                v=(t*.97+k/3)%1
                mol(249+36*(k-1)*(1-v*.6),378+(75-31*ease(f*1.9))*v,9*(1-.8*v*v),t*3+k)
    for x in [47, 493]:
        for y in [274, 652]:
            disc(x, y, 7, D)
            disc(x, y, 5, GRAY)
            ln(x - 2, y - 2, x + 2, y + 2, D, 1)


def mill(i, u, t):
    a = factory().copy()
    s = setCanvas(a)
    for j in range(7):
        x, y = iso(-98, -123, 298)
        f = (j * 0.173 + t * 0.35) % 1
        disc(
            x + 26 * f + 3 * sin(5 * t + j),
            y - 42 * f,
            7 + 9 * f,
            ("%02x" % round(180 * (1 - f))) + "ffffff",
        )
    worker(112, -112, 29, t)
    belt(0, t)
    if i in (0, 1, 2, 7):
        if i == 1:
            for k in (0, 1):
                x = -109 + k * 214 + 25 * (ease(u * 2) - 0.5)
                xx, yy = iso(x, 0, 46)
                tank(xx, yy, 0.95, t, ease((u - 0.2) * 1.72) if k else 0)
                box(xx - 48, yy + 42, 96, 42, D, 6)
                text(
                    xx,
                    yy + 62,
                    lang(["常温", "冰镇"], ["Room temp.", "Cold"])[k],
                    lang(23, 14),
                    P if k == 0 else laser,
                )
        else:
            xx, yy = iso(22 + 28 * sin(t * 1.06), 0, 42)
            d = (1 - ease(u * 1.5)) if i == 0 else ease(u) ** 2 if i == 7 else 0
            zoom = 1.03 + 2.33 * ease(u) if i == 2 else 1.03
            xx -= 46 * (zoom - 1)
            yy += 129 * (zoom - 1)
            yy -= 31 * d
            if i == 0 or i == 7:
                x0, y0 = iso(62 + 28 * sin(t * 1.06), 40, 367)
                box(x0 - 25, y0 - 11, 50, 25, D, 4)
                for k in [-1, 1]:
                    ln(x0 + 11 * k, y0 + 8, xx + 11 * k, yy - 269, D, 3)
                    ln(xx, yy - 269, xx + 66 * k, yy - 248, D, 4)
                    box(xx + 64 * k - 5, yy - 252, 10, 33, Y, 2)
                box(xx - 16, yy - 281, 32, 23, O, 5)
            G.save()
            G.clipRect(sk.Rect.MakeXYWH(0, 176, 540, 574))
            tank(xx, yy, zoom, t)
            end()
            if i == 2:
                disc(323, 416, 106, "ffea83", 6)
                for k in range(4):
                    tr(323, 416, 1, k * 90 + t * 23)
                    ln(0, 98, 0, 116, D, 4)
                    end()
        if i != 2:
            for k in range(2):
                crate(-95 + 57 * k, 113, 29)
            worker(73, 123, 29, t, 1.1)
            worker(-104, 116, 29, t + 0.9, 0.83)
    elif i == 6:
        # close-up of the quality inspector
        tr(270, 486 + 6 * sin(t * 3))
        pg([(-157, 254), (-146, 157), (-92, 119), (92, 119), (147, 157), (157, 254)], D)
        pg([(-90, 125), (-60, 116), (-14, 255), (-49, 255)], Y)
        pg([(90, 125), (60, 116), (14, 255), (49, 255)], Y)
        box(-127, -111, 254, 260, D, 112)
        box(-119, -103, 238, 242, "ffc58d", 103)
        for k in [-1, 1]:
            disc(60 * k, 9, 12, D)
            disc(58 * k, 7, 3, P)
        pg([(-24, 88), (0, 112, 24, 88)], D, 6)
        box(-141, -187, 282, 155, Y, 70)
        box(-33, -211, 66, 151, "ffca30", 21)
        box(-162, -83, 324, 33, "ce692c", 12)
        box(-162, -90, 324, 33, "ffdb40", 12)
        disc(0, -130, 31, P)
        pg([(-5, -152), (-16, -126), (-2, -126), (-10, -109), (15, -136), (0, -136), (8, -152)], O)
        ln(-23, 0, 23, 0, D, 8)
        for k in (-1, 1):
            tr(k * 71, 10)
            G.scale(60 / 50, 1)
            condensate(G, 26, k, 0, 0, 50, 4 * u)
            end()
            box(k * 71 - 64, -45, 128, 110, D, 37, 10)
        end()
    else:
        microfactory(i, t, u)
        worker(222, 49, 4, t, 1.25)
    box(27, 46, 486, 121, "efeecf", 10)
    box(27, 46, 486, 35, D, 8)
    box(27, 63, 486, 18, D)
    for k in range(5):
        pg([(45 + k * 14, 71), (52 + k * 14, 55), (60 + k * 14, 55), (53 + k * 14, 71)], Y)
    text(263, 64, "S O D A    W O R K S", 16, P, "arialbd.ttf")
    text(463, 64, f"{i + 1:02} / 08", 15, laser, "consolab.ttf")
    text(
        271,
        118,
        lang(
            [
                "冰汽水也会冒汗？",
                "哪一罐会湿？",
                "放大罐壁",
                "空气里藏着水",
                "关键是露点",
                "水蒸气凝结了",
                "护目镜起雾了",
                "水珠来自空气",
            ],
            [
                "Why do cans sweat?",
                "Which can gets wet?",
                "A closer look",
                "Water in the air",
                "The dew point",
                "Condensation",
                "Foggy goggles",
                "Water from the air",
            ],
        )[i],
        40,
        D,
    )
    for x in [46, 494]:
        disc(x, 119, 6, GRAY)
        ln(x - 2, 121, x + 2, 117, D, 1)
    return Image.frombytes("RGB", (1080, 1920), a, "raw", "BGRX")
