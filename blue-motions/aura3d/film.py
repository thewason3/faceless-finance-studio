import mundo
import skia as k, numpy as np, re, sys
from math import *
from PIL import Image
from functools import lru_cache

ink = "211933"
white = "fff9ed"


def color(c):
    return int(("ff" + c)[-8:], 16)


def paint(c, w=0):
    p = k.Paint(AntiAlias=True, Color=color(c))
    if w:
        p.setStyle(k.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(k.Paint.kRound_Cap)
        p.setStrokeJoin(k.Paint.kRound_Join)
    return p


@lru_cache(3000)
def path(s):
    d = k.Path()
    i = iter(re.findall("[MLQCZ]|-?\\d*\\.?\\d+", s))
    for m in i:
        if m in "MLQCZ":
            op = m
            v = []
        else:
            v = [float(m)]
        fn, n = {
            "M": (d.moveTo, 2),
            "L": (d.lineTo, 2),
            "Q": (d.quadTo, 4),
            "C": (d.cubicTo, 6),
            "Z": (d.close, 0),
        }[op]
        fn(*(v + [float(next(i)) for _ in range(n - len(v))]))
        if op == "M":
            op = "L"
    return d


def P(c, s, w=0, line=ink):
    d = path(s)
    if c:
        C.drawPath(d, paint(c))
    if w:
        C.drawPath(d, paint(line, w))


def L(c, w, s):
    P(None, s, w, c)


def E(c, x, y, a, b, w=0):
    r = k.Rect.MakeLTRB(x - a, y - b, x + a, y + b)
    C.drawOval(r, paint(c))
    if w:
        C.drawOval(r, paint(ink, w))


def R(c, x, y, w, h, r=0):
    C.drawRoundRect(k.Rect.MakeXYWH(x, y, w, h), r, r, paint(c))


def go(x, y, scale=1, angle=0, flip=1):
    C.save()
    C.translate(x, y)
    C.rotate(angle)
    C.scale(scale * flip, scale)


def end():
    C.restore()


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def pulse(x, d):
    return exp(-((x / d) ** 2))


S = smooth
nav = "182243"
ice = "78faff"
blue = "135cf0"
gold = "ffbd25"
red = "f72942"
skin = "ebeaff"
shade = "b3b3df"


def wingmark(x, y, s=1, col=white):
    go(x, y, s)
    P(col, "M-24 -16 L26 -16 L15 -5 L-5 -5 L-2 2 L12 2 L-6 22Z")
    end()


mouth_open = None


def head(w, t, m, look, tilt, shut):
    go(0, 0, 1, tilt)
    a = w == "A"
    l = w == "L"
    dad = w == "D"
    b = w == "B"
    h = "35204d" if l else "71353c"
    E("a75348" if a else shade, 0, 0, 74, 73, 3)
    E("f4a362" if a else skin, -4, -6, 68, 65)
    if b:
        P("ac1139", "M-69 -30 L-133 9 Q-148 25 -114 21 L-59 2Z", 3)
        L("ff605b", 3, "M-126 11 L-74 -17")
        P(red, "M-79 -14 Q-93 -89 -15 -96 Q58 -104 75 -33 Q18 -55 -79 -14Z", 3)
        P(
            "bd1139",
            "M-78 -16 Q-86 -52 -60 -75 Q-72 -56 -48 -42 Q14 -60 72 -39 Q-8 -48 -78 -16",
        )
        P("ff7766", "M-38 -87 Q-1 -103 38 -80 Q14 -88 -38 -87")
        L("bc1434", 2, "M-13 -94 Q-35 -74 -28 -48")
        E(red, -14, -96, 8, 3, 2)
        P(nav, "M2 -43 Q10 -72 35 -66 Q53 -64 55 -39Z", 2)
        P(white, "M-1 -49 L61 -45 L61 -35 L0 -39Z", 2)
        for i in range(5):
            E("973248", 10 + i * 10, -44 + i * 0.64, 2, 2)
        wingmark(-56, -52, 0.54)
        P(
            nav,
            "M-76 -15 Q-61 -27 -33 -31 L-50 -13 L-49 -22 L-64 -2 L-63 -14 L-71 3Z",
            1.8,
        )
    elif a:
        P(
            h,
            "M-68 12 L-86 -43 L-106 -65 L-82 -68 L-90 -104 L-40 -84 L-54 -117 L-1 -102 L35 -122 L26 -96 L79 -106 L64 -80 L90 -84 Q77 -39 42 -42 Q-19 -61 -50 -19 L-55 17Z",
            3,
        )
        P(
            "ffae29",
            "M-79 -94 L-30 -74 L-41 -104 L-9 -91 L24 -110 L10 -83 L65 -98 L49 -71 L82 -80 Q64 -51 22 -57 Q-15 -66 -45 -39Z",
        )
        P(
            "ffeb93",
            "M-41 -75 L-23 -74 L-30 -94 L-9 -80 L9 -91 L2 -76 L47 -88 L21 -71 L-23 -62Z",
        )
        E(gold, -57, 27, 5, 6, 2)
    elif l:
        P(
            h,
            "M-56 42 Q-93 15 -75 -44 Q-50 -105 20 -77 Q81 -67 78 3 L48 -39 Q8 -9 -53 -4 L-68 75Z",
            3,
        )
        P("804475", "M-70 -15 Q-55 -88 21 -66 Q-21 -66 -45 -26 L-27 -39Z")
        P(
            "f4547c",
            "M-80 -34 L-62 -44 L-56 -58 L-51 -44 L-36 -41 L-51 -32 L-53 -18 L-64 -29Z",
            2,
        )
        E(gold, -57, -39, 5, 5)
    elif dad:
        P(nav, "M-67 12 Q-104 -73 -32 -79 L-44 -96 Q58 -90 75 -43 L-36 -40Z", 3)
        P(nav, "M-58 32 Q-2 74 66 26 Q42 111 -26 73Z")
    go(look * 23, 1)
    for i in [-1, 1]:
        x = i * 28
        blink = max(shut, pulse((t + 0.37 * ord(w)) % 2.32 - 1, 0.066))
        if blink > 0.77:
            L(ink, 3, f"M{x - 10} 4 Q{x} 13 {x + 10} 4")
        else:
            go(x, 4)
            C.scale(1, 1 - 0.86 * blink)
            E(ink, 0, 0, 9, 14 if m != "angry" else 10)
            E(ice if m == "power" else ("994b96" if l else "2d4673"), 0, 5, 6, 6)
            E(white, 2, -6, 3, 3)
            if l:
                L(ink, 3, "M-12 -12 Q-6 -9 1 -12 L9 -8")
            end()
        go(
            x,
            -20 + (-9 if m == "fear" else 0),
            1,
            i * (-24 if m in ["angry", "power"] else 25 if m in ["sad", "fear"] else 4),
        )
        L(ink, 4.8 if a else 3, "M-10 0 Q2 -5 11 0")
        end()
        if l:
            E("ffafbd", i * 38, 24, 9, 4)
        if dad:
            E("284585ac", x, 3, 21, 17, 2)
    if mouth_open is not None:
        E(ink, 0, 32, 9 + mouth_open * 6, 1.6 + mouth_open * 11)
        if mouth_open > 0.4:
            E("ff6079", 0, 32 + mouth_open * 6, 7 * mouth_open, 3 * mouth_open)
    elif m in ["fear", "talk"]:
        E(ink, 0, 32, 7, 10 if m == "fear" else 5)
    elif a and m == "smile":
        P(white, "M-18 25 Q0 36 21 26 Q7 52 -18 25Z", 2)
    else:
        L(ink, 3, "M-11 30 Q0 41 13 28" if m == "smile" else "M-9 34 Q2 28 11 33")
    if m == "power":
        for i in [-1, 1]:
            E(ice, 28 * i, 4, 6, 9)
            E("4432eaff", 28 * i, 4, 21, 16)
            L("ad78ffff", 2, f"M{28 * i} 4 L{80 * i} 4")
    end()
    end()


def limb(x, y, rot, knee, c, d, leg=False, watch=False):
    go(x, y, 1, rot)
    if leg:
        P(c, "M-33 0 Q-39 -31 0 -25 Q32 -27 32 7 L23 122 Q0 145 -22 121Z", 3)
        P(d, "M-30 1 L-15 20 L-9 91 L-20 119Z")
        L(d, 3, "M-24 104 L8 92")
        go(0, 117, 1, knee)
        P(c, "M-22 -4 Q-7 -21 22 -7 Q33 37 17 114 L-16 115Z", 3)
        P(d, "M-20 1 L-10 8 L-4 104 L-14 112Z")
        P(white, "M-19 105 L19 104 L20 139 L-19 139Z", 3)
        R(d, -20, 111, 40, 7)
        go(0, 125, 1, -rot - knee)
        toe = (1 if x > 0 else -1) * 0.37
        if shot in (2, 3):
            toe = 0.98
        elif shot in (0, 1, 9, 12, 13, 16):
            toe = 0.62
        C.skew(toe * 0.49, 0)
        P(
            white,
            "M-20 -6 Q-1 -11 18 -6 L25 14 Q32 23 25 31 Q0 38 -26 31 Q-30 20 -24 13Z",
            3,
        )
        P(c, "M-19 -4 L18 -4 L23 13 L15 18 Q0 10 -18 18 L-24 13Z")
        L(ink, 2, "M-26 25 Q0 30 26 25")
        for iy in [0, 5, 10]:
            L(white, 2.5, f"M-10 {iy} L9 {iy}")
        end()
    else:
        P(
            c,
            "M-22 0 C-23 -32 21 -31 23 1 Q28 25 18 41 Q26 67 13 91 L-13 91 Q-28 63 -20 41Z",
            3,
        )
        P(d, "M-20 1 Q-14 26 -6 29 L-7 63 L-2 85 L-13 90 Q-24 58 -18 37Z")
        L(d, 2, "M17 37 Q12 48 4 49 M10 74 L15 61")
        go(0, 88, 1, knee)
        P(c, "M-14 -5 Q3 -16 16 -4 Q23 17 10 76 L-10 76Z", 3)
        P(d, "M-12 -2 L-3 11 L-4 66 L-9 65Z")
        P(nav, "M-15 46 L17 43 L14 74 L-13 74Z", 2)
        L(ice if not watch else red, 5, "M-12 57 L13 54")
        if watch:
            E(red, 0, 56, 12, 12, 3)
            L(white, 3, "M-5 52 L5 60 M-5 60 L5 52")
        P(
            c,
            "M-10 74 Q-21 94 -13 112 Q-9 118 -5 112 Q1 118 6 111 Q15 114 12 95 Q22 104 19 94 L10 74Z",
            2.8,
        )
        L(ink, 1.6, "M-5 112 L-6 98 M6 111 L4 99 M12 96 L8 89")
    end()
    end()


def actor(
    w,
    x,
    y,
    s=1,
    flip=1,
    ang=0,
    m="smile",
    look=0.83,
    tilt=0,
    arms=(-9, 10),
    el=(-7, -9),
    legs=(-7, 7),
    knees=(4, -4),
    shut=0,
    flight=0,
    pack=False,
):
    contact = (
        shot in (18, 24)
        or (shot == 5 and w == "B")
        or (shot == 8 and (w == "A" or t < 18.23))
        or (shot == 10 and t < 20.81)
    )
    if contact:
        y = mundo.foot - s * 548
        ang = 0
        legs = (-6, 6)
        knees = (4, -4)
    if shot == 23:
        y = mundo.foot - s * 548 - 113 * (1 - frac) ** 2
    if shot == 8 and w == "B" and not contact:
        y = mundo.foot - s * 548 + 410 * (t - 18.23) ** 2
    if contact or shot == 23:
        h = 1 if contact else frac
        for size, cx in [(1, "38201b48"), (0.7, "41201b48")]:
            E(cx, x - 20 * s, mundo.foot + 2, 105 * s * size * h, 17 * s * size * h)
        for sign in [-1, 1]:
            E("67202248", x + sign * 50 * s, mundo.foot, 36 * s * h, 6 * s * h)
    go(x, y, s, ang, flip)
    ax = w == "A"
    li = w == "L"
    b = w == "B"
    c, d = (blue, "123998") if b else ("ef456f", "a12754") if li else (nav, "10132e")
    body = "f4a362" if ax else skin
    dim = "be5c48" if ax else shade
    if flight:
        for i in [-1, 1]:
            go(i * 53, 132, 1, 14 * sin(9 * t) + 54 * (1 - flight), i)
            for j in range(3):
                go(0, 0, 1, j * 22)
                P("1d3c6e", "M0 4 Q25 -73 165 -151 L104 -31 L10 17Z", 4)
                P(
                    ice if li else gold,
                    "M15 -6 Q48 -69 151 -134 L86 -56 L98 -58 L42 -9Z",
                )
                L(white, 3, "M34 -24 L115 -105")
                end()
            end()
    if li:
        P(
            "33234d",
            f"M-52 -60 Q{-150 - 23 * sin(6 * t)} -85 -117 157 Q-107 240 -163 262 Q-23 244 5 43Z",
            3,
        )
    if pack:
        bag(-77, 151, 0.77, -7)
    for i in [1, -1] if legs is not None else []:
        limb(
            i * 30,
            277,
            -legs[i == 1],
            knees[i == 1],
            "30355a" if not li else "4a3262",
            nav,
            True,
        )
    go(0, 0)
    C.scale(1.18 if ax else 0.92 if li else 1, 1)
    if arms is not None:
        limb(64, 118, -arms[1], el[1], body, dim, watch=ax)
    P(
        c,
        "M-77 94 L-22 73 L29 75 L74 96 Q81 144 58 190 L51 236 L65 280 Q0 305 -65 279 L-54 229 L-79 145Z",
        3.5,
    )
    P(
        d,
        "M-69 94 L-23 148 L-7 164 L-33 160 L-25 219 L-9 231 L-27 232 L-15 283 L-61 276 L-50 226Z",
    )
    P(
        gold if b or ax else "ffbad1",
        "M-64 258 Q-7 273 58 256 L64 276 Q-9 294 -62 276Z",
        2,
    )
    L(d, 3, "M6 235 Q36 235 54 221 M-34 193 L-9 204 M-13 158 Q14 170 64 150")
    if b:
        P(gold, "M-19 132 L-10 144 L-5 263 L-16 263Z")
        P(
            "ffaf0f",
            "M-8 149 Q-121 107 -96 66 Q-87 50 -34 68 L-5 110 L43 68 Q93 65 82 94 L21 149 L10 136Z",
            3,
        )
        L("ffeb7b", 6, "M-85 73 L-39 105 M36 116 L69 85")
        L(white, 4, "M-20 132 L-15 192 M17 133 L19 181")
        wingmark(40, 164, 0.7)
    else:
        P(white, "M-41 81 L10 153 L51 86Z", 2)
        P(gold, "M-8 105 L17 107 L11 122 L20 176 L6 192 L-5 177 L0 121Z", 2)
        wingmark(43, 142, 0.68, gold)
    if arms is not None:
        limb(-68, 118, -arms[0], el[0], body, dim)
    P(body, "M-23 50 L23 48 L26 85 Q14 118 -21 92Z", 3)
    end()
    head(w, t, m, look, tilt + sin(t * 4) * 2, shut)
    end()


def bag(x, y, s, a):
    go(x, y, s, a)
    L(nav, 10, "M-23 -65 Q-24 -113 21 -72")
    R(nav, -56, -77, 112, 149, 25)
    R("e92a45", -49, -71, 96, 137, 23)
    R("9f2145", -46, -3, 92, 64, 15)
    R("ff7e3a", -42, -4, 84, 52, 12)
    L(nav, 3, "M-40 9 L40 9")
    wingmark(0, -34)
    end()


def text(s, x, y, h, col=white, outline=0):
    font = k.Font(fontface, h)
    x -= font.measureText(s) / 2
    if outline:
        C.drawString(s, x, y, font, paint(ink, outline))
    C.drawString(s, x, y, font, paint(col))


fontface = k.Typeface.MakeFromFile(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
)


def speed(t, dir=1):
    for i in range(31):
        x = (i * 227) % 540
        y = (i * 337 + t * dir * (1190 + i * 29)) % 1310 - 112
        R("7afffff2", x, y, 1 + i % 4, 36 + 6 * (i % 24), 2)


def magic(x, y, r):
    go(x, y, 1, t * 61)
    for j in range(3):
        C.drawCircle(
            0, 0, r + j * 6, paint(["6145f9ff", "fffefe", "7242deff"][j], 2 + j)
        )
    for i in range(16):
        C.rotate(22.5)
        R(ice, -2, r - 14, 4, 11)
    end()


def wind():
    for i in range(25):
        x = (i * 177 + 132 * t) % 690 - 70
        go(x, (i * 271 + t * 72) % 1040, 0.22 + 0.14 * (i % 4), t * 135 + 17 * i)
        P("ff91a8" if i % 3 == 1 else "ffffdc", "M-12 1 Q-4 -10 14 1 Q5 6 -12 1")
        end()


def scene(j, u, f):
    if j == 0:
        actor(
            "A",
            169 + 53 * f,
            444 - 259 * f,
            0.86 + 0.18 * f,
            1,
            10,
            flight=1,
            legs=(24, -21),
            knees=(59, 17),
            arms=(-32, 38),
        )
        for i in range(6):
            x = (j + 112 * i + t * 24) % 568
            y = 343 + 69 * i - 87 * t
            if abs(x - (169 + 53 * f)) < 111 and abs(y - (444 - 259 * f)) < 123:
                continue
            E(gold, x, y, 15 + 8 * cos(6 * t + i), 25, 2)
            E("ffeb87", x, y, 10 + 6 * cos(6 * t + i), 20)
    elif j == 1:
        actor(
            "L", 133, 396 - 174 * f, 0.62, 1, 14, flight=1, legs=(16, 32), knees=(6, 51)
        )
        actor(
            "A",
            366,
            660 - 633 * f,
            0.71,
            -1,
            -13,
            flight=1,
            arms=(-42, 27),
            legs=(-27, 13),
        )
        speed(t)
    elif j in (2, 3):
        stairs(t, j, f)
    elif j in (4, 5):
        if j == 4:
            actor(
                "A",
                310 - 86 * f,
                302,
                1.53 + 0.42 * f,
                -1,
                tilt=-7,
                arms=(-11, 40),
                el=(-12, -64),
                flight=0.54,
            )
        else:
            actor(
                "B", 115, 440, 0.55, 1, m="sad", tilt=-17, arms=(-19, 132), el=(-7, 3)
            )
            actor(
                "A",
                413,
                303 - 85 * f,
                0.68,
                -1,
                arms=(-5, 94 + 53 * f),
                flight=1,
                legs=(-15, 28),
            )
            bag(257 + 45 * f, 402 - 162 * f, 0.71, 23 * sin(t * 8))
    elif j == 6:
        bag(
            263 + 64 * sin(t * 3),
            411 + 42 * cos(t * 5),
            1.41 - 0.37 * f,
            18 * sin(t * 3),
        )
        magic(260 + 64 * sin(t * 3), 518 + 42 * cos(t * 5), 64)
    elif j == 7:
        actor(
            "A",
            284,
            352,
            2.17 + 0.38 * f,
            -1,
            tilt=10 * f,
            m="angry",
            look=0.3,
            arms=(9, 27),
            el=(-25, -72),
        )
    elif j == 8:
        v = S((u - 0.21) / 0.37)
        d = max(0, u - 0.55)
        actor(
            "A",
            92,
            394,
            0.648,
            arms=(-14, 14 + 78 * v),
            el=(-8, -60 + 57 * v),
            m="angry",
            tilt=-10,
        )
        actor(
            "B",
            249 + 280 * d,
            442 + 410 * d * d,
            0.55,
            1,
            4 + 67 * d,
            "fear",
            arms=(-49 - 84 * v, 44 + 83 * v),
            legs=(18 * v, -36 * v),
        )
    elif j in [9, 10, 11, 12, 13, 14, 15]:
        if j == 9:
            speed(t, -1)
            actor(
                "B",
                249,
                440,
                0.83,
                1,
                -46 - 134 * f,
                "fear",
                arms=(-119, 122),
                legs=(-37, 43),
                knees=(-21, 16),
            )
        if j == 10:
            actor(
                "L",
                127 + 223 * f,
                390 - 108 * sin(pi * f) + 175 * f,
                0.65,
                1,
                61 * f,
                "angry",
                arms=(-62, 137),
                legs=(-10, -34),
                knees=(-61, -31),
            )
        if j == 11:
            actor(
                "L",
                234,
                354,
                1.71 + 0.24 * f,
                m="sad",
                look=0.95,
                tilt=13,
                arms=(21, 35),
                el=(-30, -67),
            )
            wind()
        if j == 12:
            speed(t, -1)
            actor(
                "L",
                259,
                468,
                0.74,
                1,
                139 + 31 * f,
                "angry",
                arms=(-62, 129),
                legs=(6, -19),
                knees=(-39, -22),
            )
        if j == 13:
            speed(t, -1)
            actor(
                "L",
                264,
                296 + 34 * sin(u * 3),
                0.84,
                1,
                -13,
                "fear",
                flight=(1 - S((u - 0.97) / 0.54)) * (0.68 + 0.31 * cos(19 * t)),
                arms=(-54, 52),
                legs=(-27, 32),
            )
            for i in [-1, 1]:
                for n in range(8):
                    v = (t * 2 + n * 0.32) % 1
                    go(263 + i * (86 + n * 17), 394 - 310 * v, 0.64, n + t * 220)
                    P("ff783f", "M0 -28 L7 -4 L1 2 L5 22 L-9 2Z")
                    end()
        if j == 14:
            actor("A", 342, 263, 1.32, -1, arms=(-11, 32), el=(0, -78), tilt=11)
        if j == 15:
            speed(t, -1)
            actor("L", 234, 339, 1.31, -1, 11, "fear", arms=(-74, 54), tilt=-16)
    elif j in [16, 17]:
        speed(t, -1)
        actor(
            "B",
            159 + 28 * f,
            307,
            0.6 if j == 16 else 1.94,
            1,
            -13 + 14 * f,
            "fear" if j == 16 else "sad",
            arms=(-137, 109),
            legs=(-17, 35),
            knees=(-56, -8),
        )
        if j == 16:
            actor(
                "L",
                392 - 52 * f,
                397 - 79 * f,
                0.56,
                -1,
                13,
                "fear",
                arms=(-117, 104),
                legs=(35, -31),
                knees=(17, -40),
            )
    elif j in [18, 19]:
        if j == 18:
            actor("B", 84, 495, 0.64, tilt=-22, m="sad")
            actor("D", 345, 280, 1.04, -1, m="sad", tilt=18, arms=(-16, 29))
        else:
            actor(
                "D",
                239 + 27 * f,
                321,
                2.24,
                -1,
                tilt=7,
                m="talk" if sin(23 * t) > 0 else "sad",
            )
        wind()
        R("34ffad57", 0, 0, 540, 960)
    elif j in [20, 21]:
        speed(t, -1)
        if j == 20:
            actor(
                "L",
                368 - 33 * f,
                361,
                0.93,
                -1,
                11,
                "fear",
                arms=(-9, 24),
                shut=S(f * 2),
            )
            actor(
                "B",
                148 + 46 * f,
                363,
                1,
                1,
                8,
                "sad",
                arms=(29 + 47 * f, 79),
                el=(-31, 0),
            )
        else:
            actor("B", 258, 394, 2.52 + 0.19 * f, m="angry", look=0.2, shut=S(u * 4))
            magic(271, 413, 340 - 312 * f)
        R(f"{int(237 * S((t - 40.96) / 0.34)):02x}c5fdff", 0, 0, 540, 960)
    elif j == 22:
        magic(267, 248 + 452 * f, 183 + 39 * f)
        speed(t)
    elif j in [23, 24]:
        y = 367 - 97 * f if j == 23 else 270
        actor(
            "L",
            350,
            y + 41,
            0.607,
            -1,
            2,
            "sad" if j == 23 else "smile",
            arms=(-39, 42),
        )
        actor(
            "B",
            183,
            y,
            0.68,
            1,
            -1,
            "power",
            arms=(-62, 57) if j == 23 else (-9, 17),
            el=(-4, -17),
        )
        if j == 23:
            magic(269, y + 155, 205 + 51 * sin(5 * t))
        wind()
    else:
        actor(
            "B",
            183,
            332,
            1.78 + 0.25 * f,
            look=0.28,
            tilt=-7,
            m="power" if f < 0.42 else "smile",
            arms=(-4, 31),
            el=(4, -66),
        )
        bag(423, 483 + 45 * sin(5 * t), 0.65, 11 * cos(t * 3))
        wind()


def frame(time):
    global t, C
    t = time
    surface = k.Surface(1080, 1920)
    C = surface.getCanvas()
    C.scale(2, 2)
    cuts = [
        0,
        3.09,
        4.77,
        7.80,
        9.56,
        12.52,
        13.81,
        16.33,
        17.64,
        18.96,
        20.76,
        22,
        23.06,
        24.53,
        26.44,
        27.64,
        28.85,
        31.05,
        32.72,
        34.88,
        38.67,
        39.81,
        41.31,
        42.79,
        43.63,
        44.81,
        47.41,
    ]
    j = max(i for i, a in enumerate(cuts) if a <= t)
    u = t - cuts[j]
    global shot, frac
    shot = j
    frac = u / (cuts[j + 1] - cuts[j])
    raw = mundo.draw(j, t, frac)
    bg = k.Image.fromarray(
        np.dstack([raw, np.full(raw.shape[:2], 255, np.uint8)]),
        colorType=k.ColorType.kRGBA_8888_ColorType,
    )
    C.drawImageRect(
        bg, k.Rect.MakeWH(540, 960), k.SamplingOptions(k.FilterMode.kLinear)
    )
    if j in [4, 7, 11, 14, 19, 21, 25]:
        C.drawImageRect(
            bg,
            k.Rect.MakeWH(540, 960),
            k.SamplingOptions(k.FilterMode.kLinear),
            k.Paint(ImageFilter=k.ImageFilters.Blur(1.27, 1.27)),
        )
    scene(j, u, frac)
    if j in [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 14]:
        wind()
    if j in [8, 17, 18, 20, 22]:
        R(
            f"{int(192 * pulse(t - (18.09 if j == 8 else 32.72 if j == 17 else cuts[j]), 0.113)):02x}fffbe0",
            0,
            0,
            540,
            960,
        )
    return (
        surface.makeImageSnapshot()
        .toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
        .copy()
    )


def stairs(t, j, f):
    x = (t - 4.77) * 2.508
    d = 4 if j == 2 else 8 + 5 * f
    eye = np.array([x - 1.3, x * 0.5 + 3.45, d])
    aim = np.array([x + 0.4, x * 0.5 + 1.36, 0])

    def unit(v):
        return v / np.linalg.norm(v)

    z = unit(eye - aim)
    right = unit(np.cross([0, 1, 0], z))
    up = np.cross(z, right)

    def pt(a, b, c):
        v = np.array([a, b, c]) - eye
        return np.array([270, 480]) + 744 * np.array([v @ right, -v @ up]) / (-v @ z)

    scale = 744 / np.linalg.norm(eye - aim) / 150
    ph = x / 0.66
    feet = []
    rot = []
    knees = []
    for sign in [-1, 1]:
        seq = (ph + (sign == 1)) / 2
        u = seq % 1
        n = 2 * floor(seq) - (sign == 1) + 0.5
        v = max(0, 2 * u - 1)
        a = n + 2 * S(v)
        foot = pt(a * 0.66, 0.33 * (a - 0.5) + 0.55 * sin(pi * v), -sign * 0.18)
        feet.append(foot)
        if u < 0.51:
            E("5a221936", *foot, 31 * scale, 6 * scale)
    center = pt(x, 0.5 * x + 3.08, 0)
    center[1] = max(center[1], max(v[1] for v in feet) - 533 * scale)
    for i, foot in enumerate(feet):
        dx, dy = (foot - center) / scale - [(-1 if i == 0 else 1) * 30, 310]
        bend = acos(
            np.clip((dx * dx + dy * dy - 117**2 - 125**2) / (2 * 117 * 125), -1, 1)
        )
        rot.append(
            degrees(atan2(dx, dy) + atan2(125 * sin(bend), 117 + 125 * cos(bend)))
        )
        knees.append(degrees(bend))
    actor(
        "B",
        *center,
        scale,
        m="sad",
        tilt=7,
        pack=True,
        legs=rot,
        knees=knees,
        arms=(-22 * sin(pi * ph), 27 * sin(pi * ph)),
        el=(-44, -41),
    )
    if j == 3:
        text("8.000", 265, 183, 82, gold, 9)


if __name__ == "__main__":
    if "test" in sys.argv:
        times = list(map(float, sys.argv[2:]))
        out = Image.new("RGB", (1000, 356 * ceil(len(times) / 5)))
        for i, t0 in enumerate(times):
            out.paste(
                Image.fromarray(frame(t0)).resize((200, 356)),
                (200 * (i % 5), 356 * (i // 5)),
            )
        out.save("/tmp/aura3.jpg", quality=94)
    else:
        for i in range(int(sys.argv[1]), int(sys.argv[2])):
            sys.stdout.buffer.write(frame(i / 30).tobytes())
            if i % 100 == 0:
                print(i, file=sys.stderr, flush=True)
