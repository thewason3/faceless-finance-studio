from math import *
import sys, random
from PIL import Image
from scipy.io.wavfile import read
import numpy as np
import skia as k
import film as g
from film import R, P, L, E, text, go, end, white, ink, actor, gold, ice, nav
from ciudad import S, B, stage, red, neon
from motor import W, H
from marcha import pose
from rig import lower

sr, audio = read("narracion.wav")
levels = np.sqrt(np.mean((audio.astype(float).reshape(-1, 1600) / 7800) ** 2, axis=1))
levels = np.convolve(np.minimum(1, levels), [0.19, 0.62, 0.19], "same")


def sm(x):
    return g.smooth(x)


def hit(x):
    return exp(-((x / 0.083) ** 2))


def col(c, v):
    return "%02x" % int(255 * min(1, max(0, v))) + c


def flash(v, c="fff3cd"):
    R(col(c, v), 0, 0, 540, 960)


def line(c, x, y, X, Y, w):
    g.C.drawLine(x, y, X, Y, g.paint(c, w))


def speak(w, x, y, s=1, m="smile", say=False, **kw):
    g.mouth_open = levels[round(30 * t)] if say else None
    actor(w, x, y, s, m=m, **kw)
    g.mouth_open = None


def badge(x, y, kg, bad=True):
    c = "ff2345" if bad else "06d7b7"
    go(x, y, 1 + 0.028 * sin(t * 16), -3 * sin(t * 7))
    R("4d101337", -119, -38, 238, 85, 22)
    R(ink, -114, -40, 228, 78, 18)
    R(c, -110, -36, 220, 66, 15)
    text(kg, 0, 11, min(39, 315 / len(kg)), white, 3)
    end()


def particles(at, x, y, n=42, energy=1):
    r = random.Random(33)
    dt = t - at
    if not 0 <= dt < 1.1:
        return
    for i in range(n):
        speed = r.uniform(145, 830) * energy
        a = r.uniform(-2.9, -0.21)
        u = x + cos(a) * speed * dt
        v = y + sin(a) * speed * dt + 665 * dt * dt
        h = r.uniform(3, 21)
        go(u, v, 1 - dt * 0.65, dt * i * 28)
        P(
            r.choice(["864332", "ffbb63", "694257", "ffd9a1"]),
            "M-12 -7 L7 -12 L15 6 L-4 10Z",
            1.6,
        )
        end()
        if i % 3 == 0:
            E(
                col("fff2cc", 0.32 * (1 - dt)),
                u,
                y + (v - y) * 0.54,
                12 + h * dt * 5,
                16 + h * dt * 4,
            )


def burst(x, y, v, c):
    for i in range(22):
        a = 2 * pi * i / 22 + 0.3 * t
        r = 102 + i % 4 * 30
        line(
            col(c, v),
            x + r * cos(a),
            y + r * sin(a),
            x + 460 * cos(a),
            y + 540 * sin(a),
            3 + i % 5,
        )


def crack(x, y, v):
    r = random.Random(935)
    for i in range(13):
        a = i * 2 * pi / 13
        u, w = x, y
        for j in range(9):
            d = r.uniform(36, 81) * min(1, max(0, v * 10 - j))
            b = a + r.uniform(-0.57, 0.57)
            X = u + d * cos(b)
            Y = w + 0.54 * d * sin(b)
            if d:
                line(ink, u, w, X, Y, 15 - j)
                line("ff823d", u, w, X, Y, (10 - j) * 0.56)
                if j % 2:
                    line(ink, X, Y, X + d * 0.56 * sin(b), Y - d * 0.4 * cos(b), 4)
            u, w = X, Y


def rain():
    for i in range(47):
        x = (i * 91.77) % 540
        y = (i * 61 - 1770 * t) % 1200
        line("92ffffff", x, y, x + 12 * sin(t * 8), y + 68 + i % 9 * 15, 1 + i % 3)


def crowd(y):
    for j in range(7):
        x = j * 89 + 6
        go(x, y + 8 * sin(j + 6 * t), 0.76 + 0.1 * cos(j))
        skin = ["ed996d", "ffd6b5", "ab6350", "e8c6c3"][j % 4]
        shirt = ["44cdaf", "a889ed", "f07d47", "1c5592"][j % 4]
        R(nav, -34, 74, 68, 142, 18)
        R(shirt, -38, 36, 76, 99, 18)
        E(skin, 0, 0, 43, 46, 3)
        E(["663135", "241e3a", "a24943"][j % 3], -2, -26, 47, 26, 2)
        for z in (-1, 1):
            E(ink, z * 16, 4, 4, 8)
        E(ink, 0, 25, 6, 6 + 4 * sin(j + 8 * t))
        go(38, 66, 1, 11 * cos(t * 4 + j))
        R(ink, -15, -29, 30, 55, 5)
        E(ice, -6, -19, 4, 4)
        E(skin, 7, 22, 13, 10, 2)
        end()
        end()


def fist(side, d):
    x = 270 + side * (228 - 108 * d)
    y = 598 - 163 * d
    sx = 270 + side * 125
    for color, width in [(ink, 88), (g.skin, 76)]:
        line(color, sx, 511, x, y + 61, width)
    for j in range(6):
        line(col("8dfbff", 0.5 * d), x + side * 125, y + 120 + j * 18, x, y + 14 * j, 8)
    go(x, y, 0.64 + d * 1.33, side * (23 - 43 * d), side)
    R(ink, -40, 16, 80, 92, 21)
    R("1049c5", -35, 14, 70, 89, 20)
    R(ice, -33, 43, 66, 9, 4)
    R(ink, -54, -55, 110, 102, 27)
    R(g.skin, -49, -51, 100, 93, 24)
    for i in range(4):
        R(ink, -54 + i * 26, -57 + abs(1 - i) * 5, 31, 61, 13)
        R(g.skin, -50 + i * 26, -53 + abs(1 - i) * 5, 23, 53, 11)
    E(g.skin, -32, 14, 32, 17, 3)
    end()


def world(key, eye, target, zoom=1.8, roll=0, body=None):
    stage(key, t, f, eye, target, zoom, roll)
    if body:
        lower(body)
    if key == "core":
        B(0, 0.23, 0, 3.6, 0.65, 2.3, "442644", shape="round")
        B(0, 0.16, 0, 3.9, 0.48, 2.51, "e23a17", shape="round")
    raw = S.draw(t)
    bg = k.Image.fromarray(
        np.dstack([raw, np.full((H, W), 255, np.uint8)]),
        colorType=k.ColorType.kRGBA_8888_ColorType,
    )
    g.C.drawImageRect(bg, k.Rect.MakeWH(540, 960))
    if body:
        vp = np.frombuffer(S.prog["vp"].read(), np.float32).reshape(4, 4).T
        q = vp @ np.r_[body.root, 1]
        go(270 + 270 * q[0] / q[3], 480 - 480 * q[1] / q[3], 480 * zoom / q[3] / 156, 3)
        d = body.swing * 24
        speak(
            "B",
            0,
            -277,
            1,
            "smile",
            True,
            legs=None,
            arms=(-15 - d, 14 + d),
            el=(-20, 16),
            look=0.33,
        )
        end()


def ground(key="gym", close=False):
    d = 4.17 if close else 7.6
    world(
        key,
        (0.73 * sin(t * 1.85), 2.82, d),
        (0, 2.86 if close else 1.81, 0),
        1.89,
        0.032 * sin(t * 3),
    )


def drop(w, start, step, count, key="lab"):
    # Seguimiento vertical entre forjados.
    u = (t - start) / step
    a = u % 1
    world(
        key,
        (1.27 * cos(4 * t), 5 - 4 * a, 7.5),
        (0, 4.6 - 4 * a, 0),
        1.76,
        0.12 * sin(8 * t),
    )
    rain()
    for j in range(2):
        y = 757 - 1060 * a + 1060 * j
        if y > 765:
            R("733345", 0, y, 540, 70)
            R("ffba55", 0, y, 540, 8)
        else:
            for i in (0, 415):
                R("723d48", i, y, 125, 70)
                R("ffba55", i, y, 125, 10)
    scale = 1.03 + 0.12 * sin(t * 6)
    if start == 0.61:
        scale += 0.74 * (1 - min(1, u / 3))
    go(
        270 + 23 * sin(8 * t),
        431 + 48 * cos(t * 8),
        scale,
        19 * sin(t * 9) if start != 21.18 else 360 * sm(u / 2),
    )
    speak(
        w,
        0,
        -198,
        1,
        "fear",
        arms=(-139 + 22 * sin(t * 17), 145),
        el=(27, -16),
        legs=(-25, 34),
        knees=(23, 26),
        look=0,
    )
    end()
    for j in range(count):
        particles(start + step * j + 0.039, 270, 701)
        flash(0.69 * hit(t - start - step * j - 0.045))
    if w == "A":
        badge(270, 136, "PISO " + str(min(3, 1 + int(u))))


def frame(i):
    global t, f
    t = g.t = i / 30
    g.shot = -1
    g.frac = 0
    surf = k.Surface(W, H)
    g.C = surf.getCanvas()
    g.C.scale(W / 540, W / 540)
    cuts = [
        0,
        0.61,
        2.19,
        4.41,
        5.97,
        7.59,
        8.96,
        9.69,
        11.45,
        12.43,
        13.48,
        14.49,
        15.45,
        17.01,
        18.21,
        19.15,
        20.22,
        21.18,
        22.39,
        23.37,
        24.95,
        26.65,
        28.60,
        30.4,
        30.97,
        31.75,
        33.21,
        35.31,
    ]
    j = max(n for n, z in enumerate(cuts) if t >= z)
    u = t - cuts[j]
    f = u / (cuts[j + 1] - cuts[j])
    if j == 0:
        a = hit(t - 0.107)
        b = hit(t - 0.402)
        ground(close=True)
        burst(270, 360, 0.71 * (a + b), white)
        speak(
            "B",
            270 + 33 * (a - b),
            295,
            1.84 + 0.29 * (a + b),
            "power",
            True,
            look=0,
            tilt=11 * (a - b),
            arms=None,
        )
        fist(-1, a)
        fist(1, b)
    elif j == 1:
        drop("B", 0.61, 0.55, 3)
    elif j == 2:
        ground("lab", True)
        flash(0.25, "372243")
        particles(2.24, 244, 580)
        speak(
            "B",
            265,
            330 + 16 * sin(t * 5),
            1.74 + 0.48 * f,
            "sad",
            True,
            look=-0.2,
            tilt=9,
            arms=(-47, 24),
            el=(-94, 75),
        )
        badge(270, 105, str(int(65 + f**2 * 9950)) + " KG")
    elif j == 3:
        p = pose(u, (-1.71, 0, -1.31), yaw=0.95)
        world(
            "pre",
            (3 - f * 3.3, 2.59, 6.7),
            (p.root[0], 1.97, p.root[2]),
            1.87,
            -0.05 + 0.1 * f,
            p,
        )
    elif j == 4:
        ground()
        E("5a221432", 270, 756, 151, 21)
        speak(
            "B",
            270,
            225 + 47 * f,
            0.97,
            "sad",
            True,
            arms=(-33, 47),
            el=(-47, 56),
            look=0,
        )
        badge(270, 104, str(int(61 + 566 * f * f)) + " KG", f > 0.3)
        crack(270, 754, sm((f - 0.75) * 4))
    elif j == 5:
        ground("lab", True)
        speak(
            "A",
            251,
            337,
            1.68 + 0.3 * f,
            "smile",
            0.35 < u < 1.22,
            tilt=-11,
            arms=(-56, 30),
            el=(-102, 65),
            look=0.21,
        )
        for z in [-1, 1]:
            go(256 + z * 173, 178 + 33 * sin(7 * t), 1.15 + sin(t * 11) * 0.12, 18 * z)
            P(
                "ff3975",
                "M0 29 Q-51 -6 -24 -22 Q-10 -29 0 -13 Q27 -44 34 -12 Q40 1 0 29Z",
                3,
            )
            end()
    elif j == 6:
        ground("lab")
        crack(270, 743, sm(f * 2))
        speak("A", 270, 260 + 330 * f**6, 0.89, "fear", arms=(-88 * f, 88 * f), look=0)
        badge(270, 136, "840 KG")
    elif j == 7:
        drop("A", 9.69, 0.59, 3)
    elif j in [8, 9, 10, 11, 12, 13, 14]:
        ground(close=j in [10, 11, 13, 14])
        crowd(407 if j in [8, 9, 12] else 512)
        if j in [8, 9]:
            for x, w, d in [(136, "B", 1), (407, "A", -1)]:
                E("53241e38", x, 747, 95, 17)
                speak(
                    w,
                    x,
                    277 + 5 * sin(t * 5 + d),
                    0.855,
                    "sad" if w == "B" else "smile",
                    look=0.77 * d,
                    tilt=d * 5,
                    arms=(-18 if d == 1 else -71, 21),
                    el=(-8, 27),
                )
        elif j == 10:
            speak(
                "A",
                314,
                318,
                1.9,
                "smile",
                True,
                look=-0.61,
                arms=(-68, 28),
                el=(-35, 61),
                tilt=11,
            )
        elif j == 11:
            speak(
                "L",
                245,
                316,
                1.96,
                "smile",
                look=-0.45,
                tilt=-8,
                arms=(-12, 35),
                el=(6, 123),
            )
            for n in range(7):
                text("✦", 72 + n * 66, 134 + 18 * sin(n + t * 8), 27, gold, 3)
        elif j == 12:
            speak(
                "B",
                270,
                334,
                1.42 + 0.31 * f,
                "sad",
                look=0.81 * sin(u * 6),
                tilt=5 * sin(t * 6),
            )
            for z in [0, 0.33, 0.79, 1.2]:
                flash(0.37 * hit(u - z))
        else:
            if j == 14:
                burst(270, 316, 1, "ffdb34")
            speak(
                "B",
                270,
                341,
                2.09 + 0.56 * f if j == 13 else 2.47 + 0.35 * hit(u - 0.17),
                "sad" if j == 13 else "angry",
                True,
                look=0,
                arms=(-68, 68),
                tilt=-7 if j == 14 else 5,
            )
            if j == 14:
                badge(270, 101, str(int(74 + 99951 * sm(f))) + " KG")
    elif j in [15, 16]:
        world(
            "gym",
            (0.31 * sin(t * 14), 5 + 3 * f, 5.8),
            (0, 0.7, 0),
            1.72,
            0.085 * sin(t * 12),
        )
        crack(270, 657, min(1, (t - 19.15) * 0.73))
        if j == 16:
            E(ink, 270, 649, 214 * f, 94 * f)
        speak(
            "B",
            270,
            235 + 580 * (f**6 if j == 16 else 0),
            0.76,
            "fear",
            arms=(-78, 87),
            look=0,
        )
        particles(20.31, 270, 644)
    elif j == 17:
        drop("B", 21.18, 0.56, 2)
    elif j == 18:
        drop("B", 22.39, 0.49, 2, "street")
    elif j == 19:
        world("metro", (2 - 4 * f, 2.2, 7), (0, 1.6, 0), 1.66, 0.14 - 0.24 * f)
        speak(
            "B",
            270,
            273 - 753 * (1 - sm(f * 2)) + 764 * sm((f - 0.61) * 3),
            0.87,
            "fear",
            arms=(-137, 150),
            legs=(-36, 23),
            ang=12 * sin(t * 11),
        )
        particles(24.27, 270, 713)
        flash(0.54 * hit(t - 24.28))
    elif j in [20, 21]:
        ground("street")
        E(ink, 144, 718, 120, 45)
        g.C.save()
        g.C.clipRect(k.Rect.MakeLTRB(0, 0, 540, 736))
        speak(
            "B",
            147,
            738 - 458 * sm((t - 24.95) * 1.16) + 7 * sin(t * 6),
            0.86,
            "sad",
            j == 20,
            arms=(-19, 21),
            look=0.6,
            tilt=6,
        )
        g.C.restore()
        E(ink, 144, 736, 116, 22)
        if j == 21:
            x = 647 - 251 * sm(f * 1.6)
            E("52251737", x, 741, 77, 14)
            speak(
                "L",
                x,
                304,
                0.79,
                "smile",
                look=-0.6,
                arms=(-23, 12),
                legs=(-9 + 11 * sin(13 * u) * (1 - f), 12 - 10 * sin(13 * u) * (1 - f)),
            )
    elif j == 22:
        ground("street", True)
        speak(
            "L",
            278,
            334,
            1.89 + 0.29 * f,
            "smile",
            True,
            look=-0.36,
            tilt=-10 + 9 * f,
            arms=(-55, 10),
            el=(-101, 12),
        )
    elif j == 23:
        ground("street")
        crack(270, 694, sm(3 * f))
        speak("L", 270, 239 + 922 * f**3, 0.88, "fear", arms=(-124, 132))
        badge(270, 116, "999.999 T")
        particles(30.49, 270, 693)
    elif j == 24:
        ground("street", True)
        speak(
            "B",
            263,
            344,
            2.28,
            "sad" if f < 0.43 else "smile",
            True,
            look=0.35,
            tilt=-7,
        )
    elif j == 25:
        R("111434", 0, 0, 540, 960)
        for i in range(90):
            E(white, i * 97 % 540, (i * 173 - t * 44) % 960, 1 + i % 2, 1 + i % 2)
        go(270, 483, 0.96 + 0.88 * f, 9 * sin(u * 3))
        for radius, c in [
            (255, "1964ac"),
            (248, "2cf9e7"),
            (239, "29ac7a"),
            (225, "4f2535"),
            (212, "ad3535"),
            (171, "fb6027"),
            (116, "ffb51c"),
            (70, "ffed7b"),
        ]:
            E(c, 0, 0, radius, radius)
        for i in range(72):
            b = i * pi / 36
            go(0, 0, 1, i * 5)
            R(["53ce8e", "137ae5", "8bdb83"][i % 3], -10, -248, 23, 7 + i % 4 * 3)
            end()
        for i in range(8):
            R(nav, -55 + 14 * i, -253 - 6 * (i % 3), 11, 22 + 6 * (i % 3))
        y = -255 + 255 * sm(f)
        line(ink, 0, -264, 0, y, 10)
        line(white, 0, -264, 0, y, 4)
        E("fe2952", 0, y, 28, 28, 2)
        go(0, y, 0.29, 16 * sin(10 * t))
        g.head("L", t, "fear", 0, 0, 0)
        end()
        end()
        badge(267, 102, str(int(6371 * f)) + " KM")
    else:
        world(
            "core",
            (1.1 - 2.2 * f, 3.09, 7.77 - 2.1 * f),
            (0, 2, 0),
            1.67,
            -0.055 + 0.11 * f,
        )
        for sign in [-1, 1]:
            x = 276 + sign * 130 * (0.83 + 0.26 * f)
            y = 275 + 13 * sin(t * 9) - 65 * (0.83 + 0.26 * f)
            line(ink, x, 0, x, y + 18, 9)
            line(gold, x, 0, x, y + 18, 4)
            E(gold, x, y, 12, 15, 2)
            E(ink, x, y, 7, 9)
        speak(
            "L",
            276,
            275 + 13 * sin(t * 9),
            0.83 + 0.26 * f,
            "sad",
            arms=(-159, 159),
            el=(0, 0),
            look=0.43 * sin(u * 4),
        )
        badge(270, 109, "6.371 KM")
    return surf.makeImageSnapshot().toarray(colorType=k.ColorType.kRGB_888x_ColorType)[
        :, :, :3
    ]


if __name__ == "__main__":
    if "test" in sys.argv:
        out = Image.new("RGB", (960, 1700))
        for i, t0 in enumerate(
            [
                0.1,
                0.39,
                1,
                3,
                5.4,
                6.8,
                8.31,
                9.34,
                10,
                12.7,
                14,
                15,
                16,
                17.5,
                18.6,
                19.8,
                20.65,
                21.6,
                22.75,
                24.22,
                26.1,
                28,
                29.66,
                30.59,
                31.4,
                32.6,
                33.5,
                34.9,
            ]
        ):
            out.paste(
                Image.fromarray(frame(round(t0 * 30))).resize((160, 283)),
                (i % 6 * 160, i // 6 * 283),
            )
        out.crop((0, 0, 960, 1415)).save("/tmp/pesos.jpg", quality=94)
    else:
        for i in range(1059):
            sys.stdout.buffer.write(frame(i).tobytes())
            if not i % 100:
                print(i, file=sys.stderr)
