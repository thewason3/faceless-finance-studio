import skia as k, numpy as np, re, sys, random, subprocess
from math import *
from PIL import Image, ImageFilter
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


def gimnasio():
    global C
    sf = k.Surface(1800, 1920)
    C = sf.getCanvas()
    C.scale(2, 2)
    C.drawPaint(
        k.Paint(
            Shader=k.GradientShader.MakeLinear(
                [(0, 0), (0, 780)], [color("49436b"), color("ecbaa0")]
            )
        )
    )
    for x in range(-200, 1300, 170):
        L("342941", 30, f"M{x} 0 L{x + 145} 248")
        L("a4484d", 16, f"M{x} 0 L{x + 145} 245")
    R("403147", 0, 221, 900, 24)
    R("b45352", 0, 222, 900, 10)
    for x in range(0, 901, 155):
        R("504963", x, 258, 146, 203)
        for j in range(3):
            R("aedbfa", x + 5 + j * 47, 265, 42, 183)
            R("fff2cf", x + 5 + j * 47, 385, 42, 63)
            R("ffffff", x + 6 + j * 47, 266, 4, 182)
            R("75a3d9", x + 5 + j * 47, 301, 42, 6)
            R("7496c1", x + 5 + j * 47, 381, 42, 6)
            R("93bae0", x + 5 + j * 47, 425 - 10 * j, 42, 23 + 10 * j)
        R("8f494e", x, 198, 10, 497)
        L("34304c", 3, f"M{x + 69} 0 L{x + 69} 125")
        E("fff7c6", x + 69, 135, 39, 10)
        go(x + 69, 125)
        P("305471", "M-44 10 L-17 -22 L16 -22 L44 10Z", 3)
        P("13fffab6", "M-38 13 L-190 690 L200 690 L38 13Z")
        end()
    R("603853", 0, 462, 900, 242)
    for i in range(15):
        x = i * 61
        R("2d5873", x, 478, 59, 216, 3)
        R("477f93", x + 4, 481, 50, 208, 3)
        for j in range(4):
            R("1a3b57", x + 14, 495 + j * 7, 29, 3)
        R("ffd188", x + 40, 562, 6, 20)
    for x in [75, 440, 810]:
        go(x, 209)
        P("7e243d", "M-53 0 L53 0 L53 181 L0 222 L-53 181Z", 4)
        P("c63e47", "M-47 0 L45 0 L45 176 L0 209 L-47 176Z")
        P("ffce79", "M-36 91 L-7 105 L0 64 L7 105 L36 91 L0 147Z")
        L("ffce79", 4, "M-51 156 L0 196 L51 156")
        end()
    for x in [160, 578]:
        for i in [-1, 1]:
            R("3c3146", x + i * 91, 648, 12, 66)
        R("995550", x - 119, 640, 238, 21)
        R("ffac6a", x - 119, 638, 238, 7)
        for j in range(3):
            E("dd6844", x + j * 37, 618, 21, 21, 2)
            L(
                ink,
                2,
                f"M{x + j * 37 - 20} 618 l".split(" l")[0] + f"L{x + j * 37 + 20} 618",
            )
    arr = (
        sf.makeImageSnapshot()
        .toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
        .copy()
    )
    return [
        k.Image.fromarray(
            np.asarray(
                Image.fromarray(arr).filter(ImageFilter.GaussianBlur(b)).convert("RGBA")
            ),
            colorType=k.ColorType.kRGBA_8888_ColorType,
        )
        for b in [3, 10]
    ]


bg = gimnasio()
skin = "ebeaff"
shade = "bab8dc"
gold = "ffc147"
nav = "272848"


def boy(t):
    q = pulse(t - 1.22, 0.095)
    lean = 4 * sin(t * 3) - 13 * q
    go(0, 0)
    for i in [1, -1]:
        go(i * 32, 203, 1, -7 * i)
        P(nav, "M-34 0 L33 0 Q44 61 27 106 L32 161 L-18 164 L-30 98Z", 3)
        P(
            "434471",
            "M-25 10 L-2 12 L-7 80 L-23 93Z M-17 112 L14 89 L-3 124 L-4 150 L-15 150Z",
        )
        P(skin, "M-16 150 L24 150 L23 185 L-12 185Z", 3)
        P("48558b", "M-24 139 L30 135 L31 159 L-21 163Z", 2)
        go(1, 184, 1, 7 * i)
        P("fdf7eb", "M-22 -13 L22 -14 L52 1 Q70 6 60 22 L-25 22Z", 3)
        P("2455b3", "M-22 -8 L17 -9 L33 2 L2 0 L-5 9 L-22 8Z")
        L(ink, 2, "M-23 13 L58 13 M19 -6 L13 2 M26 -4 L21 3")
        end()
        end()
    go(0, 222, 1, lean * 0.33)
    C.translate(0, -222)
    for i in [1, -1]:
        if i == -1:
            P(
                gold,
                "M-46 87 Q-15 107 43 85 Q63 114 53 150 L66 217 Q34 243 -58 222 L-62 124Z",
                3.4,
            )
            P(
                "df7028",
                "M-48 98 L-2 111 L-24 125 L-12 181 L-27 167 L-18 212 Q12 227 61 207 L64 216 Q32 241 -56 220Z",
            )
            L("9e5029", 2, "M36 192 Q43 191 55 179 M-5 201 Q26 211 42 197")
            P("ffffd4", "M29 122 L48 122 L34 137 L46 137 L19 164 L25 144 L13 144Z")
            P(skin, "M-22 57 L25 61 L28 100 Q4 121 -22 100Z", 3)
            P(shade, "M-22 60 L22 62 L26 101 L-13 96Z")
        go(
            i * 47,
            111,
            1,
            -i * (6 + 3 * sin(4 * t) + q * 14)
            - (
                122 * smooth((t - 4.15) / 0.53)
                + 12 * sin(21 * t) * smooth((t - 4.62) / 0.15)
                if i == 1
                else 0
            ),
        )
        P(
            skin,
            "M-13 0 Q-12 -20 7 -13 Q19 -10 17 22 L12 76 L9 131 L-13 131 L-19 73Z",
            3,
        )
        P(shade, "M-12 0 Q-3 44 -7 65 L-5 128 L-12 129 L-17 73Z")
        P("285fd0", "M-17 102 L12 101 L11 129 L-15 131Z", 2)
        L(white, 4, "M-14 112 L10 111")
        P(
            skin,
            "M-13 129 Q-23 143 -15 164 Q-9 175 -5 167 Q1 175 5 166 Q14 171 13 152 Q22 164 22 151 L9 129Z",
            3,
        )
        L(ink, 1.6, "M-5 167 L-7 152 M5 166 L4 151 M13 152 L9 145")
        end()
    go(
        0,
        2 + 3 * sin(4 * t),
        1,
        lean + 11 * smooth((t - 3.3) / 0.45) - 16 * smooth((t - 4.5) / 0.4),
    )
    C.scale(1 - 0.057 * q, 1 + 0.035 * q)
    E(shade, 0, 0, 90, 89, 3.5)
    E(skin, -6, -7, 82, 79)
    E("fafaff", -39, -60, 13, 5)
    L(ink, 4, "M-12 -88 C-55 -115 -14 -140 -5 -116 C5 -91 -48 -108 -53 -132")
    L("4966b4", 2, "M-14 -90 Q-28 -100 -26 -111")
    turn = smooth((t - 3.16) / 0.51)
    go(29 - 27 * turn, 0)
    for i in [-1, 1]:
        b = max(
            pulse(t - 0.37, 0.053),
            pulse(t - 1.22, 0.063),
            pulse(t - 3.37, 0.05),
            pulse(t - 4.54, 0.046),
        )
        h = 14 * (1 - 0.94 * b)
        x = i * (30 + turn * 4)
        E(ink, x, 4, h * 0.63 + 1, h)
        if h > 6:
            E(white, x + 2, -1, 2, 3)
        go(x, -23 - 13 * turn * (i == -1) - 6 * q, 1, 8 * i - 16 * turn * i)
        L(ink, 3.5, "M-12 1 Q0 -6 11 0")
        end()
    if 3.55 < t < 4.48:
        E(ink, 2, 33, 6, 8)
    else:
        L(ink, 3, "M-10 32 Q1 43 13 30")
    end()
    end()
    end()
    end()


def punch(x, y, t):
    go(x, y, 1, 0)
    E("342b49", 514, 0, 42, 91, 4)
    R("556589", 136, -31, 558, 62)
    R("aec4df", 136, -26, 537, 11)
    for j in range(7):
        a = 166 + 44 * j
        R("23223e", a, -37, 16, 74)
        R("9ba6c4", a + 3, -32, 9, 61)
    R("27223d", 95, -59, 77, 118, 6)
    R(gold, 103, -52, 61, 104, 5)
    for i in [-1, 1]:
        E(ink, 133, i * 33, 6, 6)
    P("ae1e40", "M123 -64 Q51 -109 10 -49 Q-14 -5 10 43 Q35 84 94 63 L122 49Z", 4)
    P("fa4543", "M116 -62 Q33 -105 9 -36 Q7 6 50 18 Q79 6 107 20Z")
    L("ffa079", 7, "M24 -39 Q37 -61 59 -59")
    P("ee3b37", "M113 18 Q39 -15 43 35 Q54 79 113 54Z", 3)
    end()


def frame(t):
    global C
    surf = k.Surface(1080, 1920)
    C = surf.getCanvas()
    C.scale(2, 2)
    dt = t - 1.21
    hit = pulse(dt, 0.085)
    x = (
        416
        - 370 * smooth((t - 0.81) / 0.4)
        + 9 * smooth((t - 1.21) / 0.16)
        + 311 * smooth((t - 1.55) / 0.52)
    )
    if t < 0.73:
        zoom = 1.83 + 0.27 * t
        cx = 44
        cy = 48
    elif t < 2.3:
        zoom = 1.03 + 0.055 * cos(6 * t)
        cx = 118
        cy = 114
    elif t < 3.32:
        zoom = 1.26 + 0.12 * (t - 2.3)
        cx = 316
        cy = 80
    elif t < 4.48:
        zoom = 2.13 + 0.25 * (t - 3.32)
        cx = 12
        cy = 45
    else:
        zoom = 0.93 - 0.08 * (t - 4.48)
        cx = 148
        cy = 117
    C.drawImageRect(bg[int(zoom > 1.2)], k.Rect.MakeXYWH(-125 - 0.31 * cx, 0, 900, 960))
    go(270 + hit * 14 * sin(dt * 100), 480 + hit * 10 * cos(dt * 79), zoom)
    C.translate(-cx, -cy)
    R("c08774", -600, 298, 1660, 700)
    for j in range(-8, 9):
        L("985f64", 2, f"M{j * 86} 298 L{j * 186} 720")
    for j in [316, 350, 404, 485, 590]:
        R("edb88a", -600, j, 1660, 4)
    R("b3384b", -600, 358, 1600, 136)
    R("fae4bc", -600, 371, 1600, 4)
    E("83412352", 1, 407, 144, 18)
    # Blue and the training machine
    for i in [0, 1]:
        R("25213a", 428 + 68 * i, 240, 35, 175)
        R("435574", 417 + 68 * i, 363, 55, 56, 5)
    R("242038", 412, -36, 228, 402, 19)
    R("3b5371", 421, -26, 213, 371, 17)
    R("151932", 434, -13, 179, 84, 9)
    for i in range(6):
        R("ff5e32" if t < 1.56 else "63e2d3", 443 + 24 * i, 3, 15, 53, 2)
    if t > 2.1:
        v = smooth((t - 2.12) / 0.61)
        go(460, 2, 1, -22 * v)
        R(ink, -5, -211 * v, 10, 214 * v)
        if v > 0.06:
            C.scale(v, v)
            P(
                "fffaf1",
                f"M-4 -211 C-67 {-239 + 9 * sin(13 * t)} -77 {-181 + 11 * sin(13 * t)} -170 -212 L-169 -110 C-90 {-82 + 12 * sin(13 * t)} -75 {-131 + 13 * sin(13 * t)} -4 -103Z",
                3,
            )
        end()
    boy(t)
    if 0.87 < t < 1.21:
        for j in range(13):
            a = 80 + 12 * j
            L(
                "caffefb0",
                1 + 2 * (j % 3),
                f"M{x + 55 + (j * 31) % 72} {a} L{x + 375} {a}",
            )
    go(x, 155 + 4 * cos(t * 18), 1, 0)
    C.scale(1 - 0.16 * hit, 1 + 0.16 * hit)
    punch(0, 0, t)
    end()
    if 0 <= dt < 0.84:
        a = smooth(dt / 0.83)
        go(65, 149, 1, -13)
        for j in range(2):
            v = a + j * 0.1
            C.drawOval(
                k.Rect.MakeLTRB(-135 * v, -413 * v, 135 * v, 413 * v),
                paint("eefffceb", max(0.2, 13 * (1 - v))),
            )
        for i in range(18):
            go(0, 0, 1, i * 20)
            P(
                "fff7ce",
                f"M{a * 330} {-6 * (1 - a)} L{a * 330 + 88 * (1 - a)} 0 L{a * 330} {6 * (1 - a)}Z",
            )
            end()
        end()
        for j in range(21):
            d = dt * (130 + 18 * j)
            go(
                55 + d * cos(j * 2.4),
                400 - d * abs(sin(j * 2.4)) + dt**2 * 180,
                1 - a,
                j + t * 730,
            )
            P("f6d59c", "M-4 6 L-10 -3 L6 -8 L12 5Z", 1)
            end()
    end()
    if abs(dt) < 0.026:
        R("85fff4c9", 0, 0, 540, 960)
    for j in range(18):
        E(
            "87fff5d3",
            (76 * j + 20 * t) % 540,
            (172 * j - 22 * t) % 960,
            1 + j % 3,
            1 + j % 3,
        )
    return (
        surf.makeImageSnapshot()
        .toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
        .copy()
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        out = Image.new("RGB", (1000, 888))
        for j, t in enumerate([0.15, 0.84, 1.17, 1.43, 2.81, 3.65, 4.32, 4.91]):
            out.paste(
                Image.fromarray(frame(t)).resize((250, 444)),
                (250 * (j % 4), 444 * (j // 4)),
            )
        out.save("planos.jpg", quality=95)
    else:
        for i in range(150):
            sys.stdout.buffer.write(frame(i / 30).tobytes())
