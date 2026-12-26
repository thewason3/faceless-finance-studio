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


def eye(x, y, size, ax, blink, shock, focus):
    go(x, y, size)
    C.scale(1, (1 - 0.94 * blink) * (1 + 0.36 * shock - 0.22 * focus))
    d = "M-23 -6 Q-8 -17 7 -13 Q19 -11 22 1 Q14 15 -7 12 Q-19 10 -23 -6Z"
    P(white, d)
    C.save()
    C.clipPath(path(d), doAntiAlias=True)
    a = 7 - shock * 3
    E(ink, a, -1, 11 - shock * 3, 15 - shock * 3)
    E(
        "df8322" if ax else ("08edff" if focus > 0.3 else "167aca"),
        a,
        3,
        8 - shock * 3,
        10 - shock * 3,
    )
    E(ink, a, -3, 6, 10)
    E("ffffff", a - 4, -6, 3.6, 3.6)
    E("ffffff", a + 4, 5, 1.5, 1.5)
    end()
    L(ink, 1.7, "M-19 6 Q-7 17 12 9")
    P(ink, "M-29 -11 L-23 -10 Q2 -23 15 -12 L22 0 C9 -17 -12 -11 -22 -4 Z")
    L("953e37", 1.5, "M-23 -16 Q-12 -24 3 -21")
    end()
    go(x, y - 23 - 14 * shock, size, focus * 17 + (13 if ax else -5) - 24 * shock)
    P(
        "39213a" if not ax else "602627",
        "M-28 2 Q-23 -7 -16 -7 L21 -3 L24 4 L-17 -1 Z",
        1.6,
    )
    end()


def head(ax, shock, focus, blink):
    skin, shade = ("df8653", "ac4f39") if ax else ("ffbe7d", "dc784c")
    P(
        skin,
        "M-75 0 Q-86 -91 9 -91 Q85 -96 78 -9 L76 9 Q84 28 70 55 L57 79 L29 96 Q21 99 11 95 L-39 69 L-61 44Z",
        3,
    )
    P(
        shade,
        "M-70 -40 L68 -49 L77 -19 L57 -23 L51 -10 L40 -24 L18 -13 L5 -23 L-16 -8 L-29 -13 L-35 34 L-48 40 L-7 78 L26 96 L12 95 L-41 68 L-64 37Z",
    )
    P(skin, "M-48 12 C-82 -24 -91 20 -62 41 Q-48 49 -42 36", 2.6)
    P(shade, "M-68 12 Q-61 3 -52 25 Q-63 21 -56 34 Q-66 28 -68 12")
    L("8a4034", 1.4, "M-68 13 Q-60 6 -53 21")
    if ax:
        E(gold, -56, 39, 4, 4, 1.7)
    eye(-5, 8, 1, ax, blink, shock, focus)
    eye(58, 6, 0.72, ax, blink, shock, focus)
    P(shade, "M36 9 L47 32 L34 36 L29 32 L37 30Z")
    L(ink, 1.8, "M43 28 L47 32 L39 34")
    for j in range(3):
        L("c55a45", 1.5, f"M{-19 + 6 * j} 30 l".replace("l", f"L{-22 + 6 * j} 35"))
    if shock > 0.25:
        E("501e2a", 30, 60, 11, 4 + 10 * shock, 2)
        E("f77b75", 30, 64 + 4 * shock, 6, 3)
    elif ax:
        P(white, "M-2 46 Q17 59 54 49 Q26 77 6 55 Z", 2.4)
        L("8a3430", 1.5, "M-4 47 L0 42 M23 69 L33 70")
    else:
        L(ink, 2.55, "M11 61 Q28 55 49 59" if focus < 0.5 else "M10 56 Q24 66 50 52")
        L(shade, 2, "M23 68 L32 68")
    if ax:
        P(
            "6d2d27",
            "M-52 13 L-74 1 L-81 -40 L-108 -63 L-78 -64 L-108 -119 L-47 -98 L-67 -132 L-7 -118 L34 -143 L23 -115 L80 -127 L66 -104 L96 -107 Q93 -50 63 -47 Q12 -67 -24 -37 L-36 11 L-43 20Z",
            3,
        )
        P(
            "ffb331",
            "M-87 -105 L-39 -86 L-48 -116 L-6 -104 L22 -130 L11 -97 L69 -119 L48 -91 L88 -100 Q63 -64 31 -66 Q-16 -70 -46 -42Z",
        )
        P(
            "ffe993",
            "M-65 -88 L-30 -80 L-39 -105 L-4 -87 L12 -106 L6 -82 L51 -101 Q29 -74 -19 -73 L-36 -63Z",
        )
        L("ffbd65", 3, "M-70 -36 L-51 -30 M-70 -28 L-53 -22")
        L("f9a262", 3, "M-21 -22 L-14 -35")
    else:
        P(
            "191832",
            "M-51 12 L-77 0 L-77 42 L-96 62 L-87 26 L-109 41 L-99 -12 L-122 -6 L-103 -41 Q-77 -121 25 -93 L79 -73 L104 -27 L77 -43 L91 -19 L53 -38 L56 -16 L28 -39 L9 -17 L9 -39 L-22 -14 L-18 -40 L-38 -23 L-43 21Z",
            3,
        )
        P(
            "394171",
            "M-105 -18 L-84 -61 L-39 -62 L-76 -32 L-65 -49Z M-35 -32 L-19 -60 L35 -73 L6 -48 L15 -61Z M38 -66 L84 -46 L55 -51 L62 -42Z",
        )
        P("c11738", "M-94 -54 L-176 -7 Q-193 4 -151 3 L-77 -7Z", 3)
        P("fa3144", "M-106 -27 C-122 -153 35 -172 75 -88 L81 -49 Q7 -85 -106 -27Z", 3)
        P(
            "b90d37",
            "M-105 -28 Q-111 -87 -67 -110 Q-82 -93 -64 -63 Q-17 -85 78 -57 L80 -49 Q-8 -82 -105 -28",
        )
        P("ff8061", "M-57 -116 Q-6 -145 49 -108 Q-3 -124 -49 -105Z")
        P("211832", "M-11 -67 Q-10 -99 20 -96 Q49 -96 52 -61Z", 2)
        P("fff1ce", "M-18 -75 L59 -69 L59 -57 L-18 -63Z", 2)
        for i in range(5):
            E("823348", -6 + 12 * i, -68 + i, 2.6, 2.6)
        E("f52840", -24, -130, 10, 4, 2)
        L("a52038", 2, "M-27 -125 Q-49 -105 -43 -68")
        P(white, "M-93 -74 L-82 -95 L-83 -81 L-74 -85 L-87 -62 L-86 -78Z")


gold = "ffca42"


def student(ax, x, y, s, angle, shock, focus, blink, arm):
    go(x, y, s, angle, -1 if ax else 1)
    skin = "df8653" if ax else "ffbe7d"
    coat = "373055" if ax else "1a68ee"
    dark = "1b1931" if ax else "153692"
    edge = gold if ax else "a0efff"
    go(0, 0, 1, 0)
    C.scale(1.16 if ax else 1, 1)
    P("282443", "M-88 330 L75 330 L90 612 L21 612 L-7 427 L-38 612 L-101 612Z", 4)
    for i in (-1, 1):
        go(60 * i, 601)
        P(white, "M-39 -22 L26 -22 L33 -2 Q75 9 71 33 L-49 33Z", 4)
        P(coat, "M-36 -16 L22 -16 L43 7 L-38 21Z")
        L(ink, 3, "M-43 23 L67 23 M13 -3 L23 -9 M20 4 L31 -2")
        end()
    go(68, 155, 1, -arm)
    P(coat, "M-37 14 Q-16 -49 25 -11 L42 80 L31 186 L-17 186 L-28 85Z", 4)
    R(dark, -20, 161, 55, 32, 6)
    R(edge, -19, 170, 53, 5)
    P(skin, "M-14 194 L27 194 Q37 249 22 249 L-1 244 L-21 215Z", 3)
    end()
    P(
        coat,
        "M-86 377 L-78 240 L-109 141 L-31 101 L31 99 L89 133 L75 233 L85 362 Q9 398 -86 377Z",
        4,
    )
    P(dark, "M-92 157 L-43 216 L-49 325 L-10 352 L-83 364Z M16 295 L70 265 L46 292Z")
    P(
        "ffb119" if not ax else "f6ecde",
        "M-52 110 L52 108 L32 181 L25 358 L-19 363 L-25 191 Z",
        3,
    )
    P(skin, "M-38 41 L25 66 L27 110 L43 121 L11 158 L-47 121Z", 3)
    P("b65337", "M-37 46 L25 74 L26 106 L10 125 L-36 98Z")
    if not ax:
        P(
            "ffba11",
            "M-19 186 Q-130 133 -112 99 Q-109 78 -46 95 L14 150 L51 110 Q91 108 81 141 L32 193 L16 173Z",
            4,
        )
        L("ffec85", 7, "M-99 103 Q-90 101 -77 112 L-21 157 M47 157 L71 128")
        L(white, 5, "M-16 175 L-9 245 M36 178 L42 229")
    else:
        P("bd1637", "M-2 141 L30 144 L19 172 L33 277 L14 308 L-3 280 L10 172Z", 3)
        P(
            dark,
            "M-41 94 L-83 135 L-50 148 L-62 169 L-14 227Z M36 107 L76 135 L50 143 L60 163 L33 222Z",
            3,
        )
    L(edge, 4, "M-29 182 L-25 366 M37 194 L30 361")
    P(dark, "M-86 350 Q0 369 84 344 L85 379 Q5 401 -87 381Z", 3)
    L(edge, 4, "M-80 369 Q0 384 79 363")
    P(edge, "M45 200 L75 195 L74 221 L60 235 L46 226Z", 2)
    P(dark, "M48 204 L71 200 L60 224Z")
    P(
        coat,
        "M-74 145 Q-119 120 -134 177 L-147 306 L-115 392 L-59 369 L-83 292 L-65 216",
        4,
    )
    P(dark, "M-134 181 L-131 287 L-109 271 L-128 293 L-91 366 L-117 384 L-144 305Z")
    L(edge, 6, "M-128 199 L-80 210 M-130 211 L-81 222")
    P(dark, "M-119 375 L-65 355 L-56 386 L-109 406Z", 3)
    P(skin, "M-103 404 L-61 389 Q-38 418 -42 437 L-61 458 L-86 451Z", 3)
    L(ink, 2, "M-71 433 L-62 456 M-60 427 L-53 446")
    end()
    go(0, 0, 1, -6 * focus - 9 * shock)
    head(ax, shock, focus, blink)
    end()
    end()


def plane(x, y, s, a, flip):
    go(x, y, s, a, flip)
    P("ffdb51", "M-83 -50 L99 0 L-75 46 L-45 6Z", 3)
    P("f49019", "M-48 6 L-42 44 L99 0Z", 2)
    P("fffab6", "M-83 -50 L97 0 L-50 -9Z")
    L(ink, 2, "M-46 6 L99 0")
    end()


def load(s):
    im = (
        Image.open("/tmp/campus.png")
        .convert("RGBA")
        .filter(ImageFilter.GaussianBlur(s))
    )
    return k.Image.fromarray(np.asarray(im), colorType=k.ColorType.kRGBA_8888_ColorType)


bg = [load(1.7), load(9)]


def stage(t, near, offset):
    gr = k.GradientShader.MakeLinear(
        [(0, 0), (0, 800)], [color("307ad9"), color("83deff"), color("fff9d9")]
    )
    C.drawPaint(k.Paint(Shader=gr))
    random.seed(12)
    for i in range(36):
        x = (random.random() * 950 + 24 * t) % 950 - 200
        y = random.random() * 610
        for j in range(4):
            E("aaffffff", x + 32 * j, y, 52, random.uniform(10, 39))
    w = 825 + near * 825
    C.drawImageRect(
        bg[near],
        k.Rect.MakeXYWH(270 - w / 2 + offset, 13 - 259 * near, w, w * 0.875),
        k.SamplingOptions(k.FilterMode.kLinear),
    )
    for i in range(38):
        x = (i * 37 + t * 48) % 775 - 100
        E("d9fffaf2", x, 614 + 54 * sin(i * 4), 83, 40 + 22 * cos(i))
    R("b7aac3", 0, 656, 540, 320)
    for i in range(-9, 10):
        L("746f99", 2, f"M{270 + offset + i * 85} 656 L{270 + offset + i * 215} 960")
    for i in [696, 770, 895]:
        R("807996", 0, i, 540, 3)
    for i in range(-4, 5):
        x = offset + i * 159
        R("334577", x, 476, 18, 194)
        R(gold, x, 488, 18, 8)
        R("152454", x - 7, 641, 33, 30)
    for y in [473, 535, 600]:
        R("293767", 0, y, 540, 9)
        R("75ddeb", 0, y, 540, 3)
    R("ffdd75", 0, 470, 540, 4)
    for x in [-50 + offset, 459 + offset]:
        R("354064", x, 0, 12, 475)
        P(
            "b73352",
            f"M{x - 51} 0 L{x + 59} 0 L{x + 59} 223 L{x + 4} 272 L{x - 51} 223Z",
            3,
        )
        go(x + 4, 151)
        P(gold, "M-47 -32 L0 -9 L47 -32 L0 38Z")
        P("fff7c7", "M-15 -23 L0 -52 L15 -23 L0 -5Z")
        end()


def render(t):
    global C
    surf = k.Surface(1080, 1920)
    C = surf.getCanvas()
    C.scale(2, 2)
    near = 1
    shock = smooth((t - 3.5) / 0.23)
    f = smooth((t - 2.11) / 0.31)
    if t < 0.96:
        stage(t, 1, 185 - 94 * t)
        student(
            1,
            312 + 98 * smooth(t),
            352,
            1.82 - 0.76 * smooth(t),
            5 - 9 * t,
            0,
            0,
            pulse(t - 0.28, 0.05),
            59 + 21 * smooth((t - 0.5) / 0.36),
        )
        plane(114 + 44 * sin(pi * t), 550 - 136 * t, 0.77 - 0.23 * t, -12, -1)
    elif t < 1.86 or t >= 3.0 and t < 3.84:
        stage(t, 0, 29 * sin(t * 3))
        E("64656099", 126, 793, 109, 15)
        E("64656099", 421, 793, 121, 16)
        student(0, 116, 440, 0.55, 0, 0, f, pulse(t - 1.58, 0.05), -5)
        student(
            1,
            421 + 4 * shock,
            382,
            0.65,
            1 + 2 * shock,
            shock,
            0,
            pulse(t - 3.68, 0.064),
            80 - 75 * smooth((t - 0.95) / 0.5),
        )
        u = smooth((t - 0.94) / 0.92)
        rev = smooth((t - 3.04) / 0.6)
        x = 248 - 39 * u + 153 * rev
        y = 367 + 61 * u - 66 * rev
        for i in range(3 if abs(t - 2.45) > 0.72 else 0):
            R(
                "e1fff8c4",
                x - 142 if t > 3 else x + 21,
                y - 15 + i * 14,
                93 if t > 3 else 58,
                3,
                1,
            )
        plane(x, y, 0.35, (-15 if t < 2 else -19), -1 if t < 2 else 1)
    elif t < 3:
        stage(t, 1, -141 + t * 33)
        student(
            0,
            170 - 27 * f,
            390,
            2.01 + 0.26 * f,
            -6 + 6 * f,
            0.8 * (1 - f),
            f,
            pulse(t - 2.18, 0.06),
            0,
        )
        x = 439 - 18 * f
        for i in range(4):
            v = (t * 1.7 + i * 0.25) % 1
            if f > 0.1:
                C.drawOval(
                    k.Rect.MakeLTRB(
                        x - v * 99, 465 - 178 * v, x + 99 * v, 465 + 178 * v
                    ),
                    paint("ac61ffff", 4 * (1 - v) + 0.2),
                )
        plane(x, 465 + 6 * sin(t * 15), 0.83, 180 + 180 * smooth((t - 2.43) / 0.45), 1)
    else:
        v = pulse(t - 3.89, 0.14)
        stage(t, 1, 133 - 27 * t)
        go(0, v * 16, 1, 2 * v)
        student(
            1,
            302,
            390,
            2.14 - 0.24 * (t - 3.85),
            10 * v,
            1,
            0,
            max(pulse(t - 3.94, 0.11), pulse(t - 4.69, 0.05)),
            5,
        )
        plane(
            112 + 33 * v - 207 * smooth((t - 4.26) / 0.6),
            312 + 16 * v + 500 * smooth((t - 4.21) / 0.86),
            0.93,
            7 + 16 * sin(24 * t) * v - 257 * smooth((t - 4.23) / 0.85),
            1,
        )
        end()
        for i in range(17):
            a = i * 2.4
            d = 60 + 270 * smooth((t - 3.84) / 0.43)
            if t < 4.27:
                go(175 + cos(a) * d, 348 + sin(a) * d, 1, 57.3 * a)
                P("fff08b", "M0 -6 L90 0 L0 6Z")
                end()
    for i in range(14):
        x = (i * 177 + t * (119 + 8 * i)) % 650 - 55
        go(x, (i * 399 + t * 84) % 950, 0.38 + 0.15 * (i % 4), i * 39 + t * 157)
        P("ffffe7" if i % 3 else "ffaeb9", "M-12 0 Q0 -10 11 0 Q0 6 -12 0")
        end()
    return (
        surf.makeImageSnapshot()
        .toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
        .copy()
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        out = Image.new("RGB", (1080, 960))
        for i, t in enumerate([0.3, 0.85, 1.24, 1.79, 2.5, 3.42, 3.98, 4.54]):
            out.paste(
                Image.fromarray(render(t)).resize((270, 480)),
                (270 * (i % 4), 480 * (i // 4)),
            )
        out.save("/tmp/a.jpg", quality=95)
    else:
        for i in range(150):
            sys.stdout.buffer.write(render(i / 30).tobytes())
