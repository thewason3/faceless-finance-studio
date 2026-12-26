from motor import S, B, M
import random
from math import sin, cos, pi

nav = "212648"
pearl = "fff3d3"
mint = "19e0d4"
red = "ed3856"
gold = "ffb813"
neon = (0.38, -1.0, 1.13)
warm = (1.22, -0.88, 0.33)


def base(key):
    S.objs = [[] for _ in S.objs]
    r = random.Random(53)
    B(0, 0, 0, 160, 160, 160, (-1, 0, 0))
    if key in ("gym", "lab"):
        for i in range(-9, 10):
            for j in range(-5, 5):
                B(
                    i,
                    -0.17,
                    j * 1.6,
                    0.993,
                    0.33,
                    1.59,
                    r.choice(["f3b56e", "ffcc8c", "f6bd83"])
                    if key == "gym"
                    else "b7dee1",
                    k=6,
                )
        for i in [-1, 1]:
            B(i * 3, 0.01, 0, 0.09, 0.02, 16, pearl)
            B(i * 8, 4, 0, 0.4, 8, 16, nav)
            for j in range(-4, 4):
                B(i * 7.75, 4, j * 2, 0.18, 7.5, 1.71, "69b7eb", k=4)
                B(i * 7.61, 4, j * 2, 0.12, 0.15, 2, pearl)
        for n in range(52):
            b = n * pi / 26
            B(2.18 * cos(b), 0.008, 2.18 * sin(b), 0.083, 0.016, 0.29, pearl, b=b)
        B(0, 4, -6, 16, 10, 0.3, "e16d52" if key == "gym" else "357faf")
        for j in range(-6, 7):
            x = j * 1.16
            c = ["17437f", "12899c", "2575b4"][j % 3]
            B(x, 1.56, -5.54, 1.14, 3.1, 0.6, c)
            B(x, 1.56, -5.22, 1.05, 3, 0.055, "145077")
            B(x, 1.56, -5.16, 1, 2.94, 0.08, c)
            B(x - 0.36, 1.6, -5.08, 0.09, 0.4, 0.1, pearl)
            for a in range(3):
                B(x, 2.5 + 0.1 * a, -5.1, 0.59, 0.05, 0.05, nav)
            B(x, 4.68, -5.7, 1.02, 2.46, 0.15, "8dd3ff", k=4)
            B(x, 4.66, -5.58, 1.15, 0.13, 0.13, pearl)
            B(x, 6.77, -5.65, 0.82, 1.44, 0.18, red if j % 2 else gold)
            B(x, 6.63, -5.5, 0.42, 0.42, 0.09, pearl, a=0.785)
        for j in range(-4, 4):
            B(0, 8, j * 2, 16, 0.33, 0.3, nav)
            B(0, 7.79, j * 2, 8, 0.089, 0.29, neon)
        if key == "gym":
            B(0, 5, -4.9, 4.1, 2.51, 0.18, nav)
            B(0, 5, -4.78, 3.88, 2.3, 0.16, pearl)
            B(0, 4.82, -4.67, 1.85, 1.47, 0.09, red)
            B(0, 4.82, -4.6, 1.57, 1.18, 0.1, pearl)
            for j in range(20):
                b = j * pi / 10
                B(
                    0.67 * cos(b),
                    4.16,
                    -3.96 + 0.67 * sin(b),
                    0.105,
                    0.1,
                    0.24,
                    "ff401b",
                    b=b,
                )
                if j % 2 == 0:
                    B(
                        0.54 * cos(b),
                        3.8,
                        -3.96 + 0.54 * sin(b),
                        0.037,
                        0.69,
                        0.04,
                        pearl,
                    )
    elif key in ("street", "pre"):
        for j in range(-7, 8):
            B(j * 2, -0.17, 0, 1.98, 0.33, 13, "585979")
            B(j * 2, 0, 2.27, 1.36, 0.024, 0.16, pearl)
            B(j * 2, 0.11, -4, 1.995, 0.22, 2.48, "e0cabe")
            h = r.uniform(9, 22)
            x = j * 4
            B(
                x,
                h / 2,
                -9,
                3.94,
                h,
                7,
                r.choice(["ef7871", "edb24f", "84c5de", "995fa9"]),
            )
            for i in range(int(h / 2)):
                B(x, i * 2 + 1.2, -5.4, 3.47, 1.26, 0.21, nav, k=4)
                B(x, i * 2 + 0.49, -5.27, 3.79, 0.17, 0.44, pearl)
                B(x, i * 2 + 1.2, -5.22, 0.115, 1.3, 0.21, pearl)
            B(x, 3.55, -5, 3.68, 0.2, 1.57, red if j % 2 else mint, r=0.24)
            if j % 2:
                B(x, 2.9, -3.5, 0.12, 5.8, 0.12, nav)
                B(x, 5.7, -3.3, 0.94, 0.39, 1.04, warm)
        if key == "pre":
            return [o.copy() for o in S.objs]
        for j in range(28):
            b = j * pi / 14
            B(
                1.65 * cos(b) - 1.44,
                0.09,
                1.1 + 0.76 * sin(b),
                0.33,
                r.uniform(0.15, 0.74),
                0.57,
                "64586b",
                a=b,
                r=2 * b,
            )
        B(-1.44, 0.022, 1.1, 3.2, 0.03, 1.64, "161528", shape="round")
    elif key == "metro":
        B(0, 4, -7, 31, 12, 0.55, "19516f")
        for j in range(-7, 8):
            B(j * 2, 3, -5, 1.96, 8, 0.12, "228398")
            B(j * 2, 3.6, -4.88, 1.99, 0.42, 0.17, gold)
            B(j * 2, 6, -2, 1.53, 0.08, 2, neon)
            B(j * 2, -0.38, 0, 1.995, 0.75, 10, "a7b3ce")
            if j % 3 == 0:
                B(j * 2, 3, -4, 0.72, 7, 0.65, red)
        B(0, 0.01, -1, 30, 0.04, 0.38, gold)
    elif key == "core":
        for j in range(76):
            x = r.uniform(-12, 12)
            y = r.uniform(-4, 10)
            B(
                x,
                y,
                -8 + r.random() * 2,
                r.uniform(1, 4),
                r.uniform(2, 6),
                3,
                r.choice(["742136", "321835", "ba3028"]),
                a=x,
            )
            B(x, y, -4.91, 0.08, 2.83, 0.08, (1.3, -0.43, 0.05), a=0.48 * sin(j))
        B(0, -0.3, 0, 36, 0.55, 22, (1.32, -0.43, 0.04))
        for j in range(130):
            B(
                r.uniform(-12, 12),
                0.01,
                r.uniform(-5, 5),
                r.uniform(0.13, 1.34),
                0.05,
                0.27,
                r.choice(["fc4622", "ffd331", "ab1d29"]),
                a=0.05,
            )
    return [o.copy() for o in S.objs]


sets = {name: base(name) for name in ["gym", "lab", "street", "pre", "metro", "core"]}


def stage(key, t, f, eye, target, zoom=1.73, roll=0):
    S.objs = [o.copy() for o in sets[key]]
    S.cam(eye, target, zoom, roll)
    if key == "metro":
        for i in range(4):
            x = 15 - 39 * f + 8 * i
            B(x, 1.68, -2.85, 7.96, 3.32, 2, pearl)
            B(x, 0.64, -2.85, 7.96, 0.55, 2.12, red)
            for j in range(5):
                B(x + (j - 2) * 1.5, 2, -2.85, 1.3, 1.31, 2.1, nav, k=4)
    if key == "core":
        for j in range(43):
            B(
                6 * sin(53 * j),
                0.16 + 0.23 * sin(j + t * 3),
                4 * cos(j * 33),
                0.63,
                0.3,
                0.43,
                "5f243c",
                a=j,
            )
            B(
                4 * cos(j * 53),
                (t * 2.26 + j * 0.39) % 7,
                -1 + sin(j) * 2,
                0.038,
                0.12,
                0.04,
                warm,
                a=j,
            )
    if key == "street":
        x = (t * 9) % 24 - 12
        B(x, 1, -2, 4.3, 1.13, 1.42, gold)
        B(x, 1.82, -2, 2.6, 0.73, 1.32, nav, k=4)
        for i in [-1, 1]:
            B(x + i * 1.33, 0.57, -1.36, 0.87, 0.87, 0.38, nav, shape="tube")
