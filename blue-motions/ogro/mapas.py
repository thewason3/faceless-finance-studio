from reparto import *
import random

rng = random.Random(846)


def reset():
    w = S.objs
    S.objs = [[] for row in w]
    B(0, 0, 0, 111, 111, 111, (-1, 0, 0))
    return w


def cyl(x, y, z, w, h, c, g=I):
    B(x, y, z, w, w, h, c, g, r=pi / 2, shape="tube")


def banner(g):
    B(0, 0, 0, 1.8, 4, 0.083, ruby, g, k=5)
    for j in [-1, 1]:
        B(j * 0.81, 0, 0.062, 0.065, 4, 0.045, gold, g, k=5)
    for j in range(-6, 7):
        B(j * 0.13, -1.98 - abs(j) * 0.069, 0.01, 0.142, 0.84, 0.061, ruby, g, k=5)
    B(0, 0.37, 0.068, 0.79, 0.79, 0.062, gold, g, a=0.785, k=5)
    B(0, 0.37, 0.104, 0.45, 0.45, 0.052, "85064a", g, a=0.785, k=5)
    B(0, -0.546, 0.081, 0.19, 0.19, 0.06, gold, g, a=0.785, k=5)


def tower(g):
    for y, d, h, c in [
        (5, 4, 10, "c29a96"),
        (1, 4.44, 2, "766386"),
        (8.7, 4.45, 0.58, "8c7184"),
        (10, 4.48, 0.38, gold),
    ]:
        cyl(0, y, 0, d, h, c, g)
    for j in range(8):
        f = g @ M(b=j * pi / 4)
        B(0, 7, 1.956, 0.58, 2, 0.101, navy, f)
        B(0, 7, 2.018, 0.26, 1.67, 0.04, glow, f)
        B(0, 9.68, 2.06, 1.16, 1.29, 0.56, "efbc91", f)
    cone(0, 10, 0, 5.3, 5.5, "24428c", g)
    cone(0, 10.39, 0, 5.13, 5.1, "334eb6", g)
    cyl(0, 15.6, 0, 0.114, 2.4, gold, g)
    B(0.99, 16.38, 0, 2, 0.79, 0.066, ruby, g, k=5)


def fortress(g):
    for j in range(-8, 9):
        B(j * 1.42, 7.7, 0, 0.94, 1.48, 1.4, "c49380", g)
        if abs(j) > 1:
            B(
                j * 1.42,
                3.65,
                0,
                1.42,
                7.3,
                1.21,
                "c78772" if j % 2 else "e1a88a",
                g,
                k=9,
            )
    B(0, 6.58, 0, 24, 1.65, 1.36, "edbea0", g, k=9)
    B(0, 6, 0, 24, 0.241, 1.65, gold, g)
    for s in [-1, 1]:
        for x in [4.5, 11]:
            tower(g @ M(s * x, 0, 0, s=0.91))
        tower(g @ M(6 * s, 0, -9, s=1.38))
        banner(g @ M(4.5 * s, 5, 2.01))
    tower(g @ M(0, 0, -12, s=1.78))


def trees(x, z, s):
    g = M(x, 0, z, s=s)
    cyl(0, 2.7, 0, 0.96, 5.6, "5b3043", g)
    for i in range(6):
        f = g @ M(b=1.047 * i)
        B(0.73, 3.7, 0, 0.48, 3, 0.47, "632c40", f, a=-0.72)
        B(
            1.61,
            5.51 + rng.random() * 1.44,
            0,
            3.65,
            3.4,
            3.5,
            rng.choice(["285a65", "209468", "3b946b", "348482", "206566"]),
            f,
            shape="rock",
        )
        B(0.64, 0.18, 0, 0.75, 0.85, 0.51, "318063", f, a=-0.6, shape="rock")
        B(
            1.16,
            0.29,
            0,
            0.48,
            0.37,
            0.51,
            "f13c69" if i % 2 else "ffb237",
            f,
            shape="rock",
        )


def path():
    B(0, -0.31, 0, 61, 0.5, 64, "57a759", k=1)
    B(0, -0.135, 0, 6, 0.256, 64, "c48c59", k=1)
    for i in range(280):
        x = rng.uniform(-5.6, 5.6)
        z = rng.uniform(-20, 20)
        if abs(x) > 3:
            B(x, 0.11, z, 0.19, 0.42, 0.15, "97c537", a=rng.uniform(-0.5, 0.5))
        else:
            B(x, 0.005, z, rng.uniform(0.1, 0.5), 0.016, 0.12, "eba966", b=x * 0.25)


def mountains():
    for j in range(26):
        a = j * pi / 13
        d = rng.uniform(23, 39)
        cone(
            sin(a) * d,
            -6,
            cos(a) * d,
            15,
            rng.uniform(11, 31),
            rng.choice(["554780", "585998", "595289", "363163"]),
        )


reset()
# Patio real con trono, columnas y corredores abiertos
mountains()
for j in range(-9, 10):
    for i in range(-8, 9):
        B(
            i * 1.51,
            -0.184,
            j * 1.51,
            1.49,
            0.36,
            1.49,
            rng.choice(["bf9c8a", "eac5a1", "d69e85"]),
            k=9,
        )
B(0, 0, 0, 5.7, 0.026, 22, "ae0e38", k=3)
for a in [-1, 1]:
    for u in [2.59, 2.71]:
        B(a * u, 0.02, 0, 0.045, 0.022, 22, gold)
    for j in range(-2, 3):
        x = a * 6
        z = j * 5
        for y, w, h, c in [
            (5, 1.38, 10, "b96a49"),
            (0.59, 2.11, 1.18, "f29650"),
            (1.25, 1.89, 0.2, gold),
            (7.88, 1.93, 0.48, gold),
            (8.73, 2.21, 1.4, "d87e4b"),
        ]:
            B(x, y, z, w, h, w, c, k=9)
        banner(M(x - a * 0.99, 5, z, b=a * pi / 2, s=1.24))
        cyl(x - a * 1.18, 1.72, z, 0.19, 1.84, navy)
        cone(x - a * 1.18, 2.36, z, 0.62, -0.58, gold)
        cone(x - a * 1.18, 2.32, z, 0.48, 1.14, (1, -0.54, 0.05))
    for j in range(4):
        tower(M(a * (9 + j * 2), -2, -9 + j * 6, s=1.16))
B(0, 5, -10, 20, 10, 0.7, "683750", k=9)
for x in range(-8, 9, 2):
    B(x, 5.69, -9.54, 1.67, 7.65, 0.21, glow)
    B(x, 5.69, -9.35, 0.11, 7.65, 0.24, gold)
    B(x, 5.1, -9.34, 1.76, 0.13, 0.241, gold)
for j in range(3):
    B(0, 0.188 + j * 0.37, -6 - j, 8 - j, 0.37, 4.7, "f4ae73", k=9)
B(0, 3.3, -6.55, 3.84, 5.92, 0.74, gold)
B(0, 3.33, -6.11, 3.15, 5.37, 0.38, ruby)
for j in range(-4, 5):
    cone(0.415 * j, 6, -6.56, 0.42, 1.61 - 0.28 * abs(j), gold)
gem(I, 0, 4.89, -5.83, 0.98)
court = reset()
path()
mountains()
for a in [-1, 1]:
    for j in range(-7, 8):
        trees(a * rng.uniform(4.5, 9.5), 3 * j, rng.uniform(0.86, 1.76))
    for j in range(-14, 15):
        z = j * 1.47
        x = a * rng.uniform(3.21, 4.3)
        s = rng.uniform(0.24, 0.83)
        cyl(x, s * 0.5, z, s * 0.32, s, cream)
        cone(x, s, z, s * 1.62, s * 0.63, "ff438b" if j % 2 else "21e8fb")
forest = reset()
mountains()
B(0, -2.45, 0, 74, 0.5, 73, ruby, k=8)
for i in range(-19, 20):
    B(0, -0.163, 0.872 * i, 3.82, 0.32, 0.823, "753b37" if i % 2 else "98513c", k=6)
    for s in [-1, 1]:
        B(1.54 * s, 0, 0.872 * i, 0.14, 0.076, 0.142, gold)
        if i % 3 == 0:
            B(1.93 * s, 0.42, 0.872 * i, 0.22, 1.86, 0.22, ink)
for s in [-1, 1]:
    B(1.93 * s, 1.14, 0, 0.114, 0.114, 34, "a34d28")
    for j in range(22):
        x = rng.uniform(5.6, 20) * s
        z = rng.uniform(-21, 21)
        cone(x, -3, z, 5, rng.uniform(4, 17), "391f41")
        cone(x, -3, z, 5.36, rng.uniform(1, 7), "722736")
tower(M(0, -3, 20, s=1.28))
lava = reset()
# Estudio de la princesa
for i in range(-9, 10):
    B(i, -0.115, 0, 0.98, 0.22, 21, "cf7952" if i % 2 else "a35343", k=6)
for j in range(4):
    g = M(b=j * pi / 2)
    for l in range(11):
        for i in range(-5, 6):
            x = 1.57 * i + 0.785 * (l % 2)
            if abs(x) < 2.5 and 1 < l < 9:
                continue
            B(
                x,
                0.425 + 0.87 * l,
                -7,
                1.55,
                0.85,
                0.63,
                rng.choice(["975f79", "ad7383", "ba8276"]),
                g,
                k=9,
            )
    B(0, 4.6, -7.6, 7, 7, 0.24, (1, -0.87, 0.66), g)
    for x in [-1.86, 0, 1.86]:
        B(x, 4.53, -6.71, 0.19, 6.66, 0.32, gold, g)
    for a in [-1, 1]:
        for x in range(4):
            B(
                a * (2.07 + 0.28 * x),
                4.62,
                -6.4,
                0.28,
                8,
                0.31,
                "851451" if x % 2 else "be2262",
                g,
                k=5,
            )
        B(a * 2.5, 3.42, -6.35, 1.28, 0.34, 0.63, gold, g)
        for i in range(2):
            B(a * 4.8, 0.44 + i * 0.89, -5, 1.8, 0.87, 1.36, "532a40", g)
B(0, 0, 0, 8, 0.027, 8, "237a8b")
for s in [-1, 1]:
    B(0, 0.022, 3.82 * s, 8, 0.027, 0.092, gold)
    B(3.82 * s, 0.022, 0, 0.092, 0.027, 8, gold)
room = reset()
mountains()
path()
fortress(M(0, 0, -12))
for j in [-1, 1]:
    for i in range(5):
        trees(j * (15 + i % 2), -6 + 5 * i, 1.08)
road = reset()


def world(w, t, night=False):
    feet.clear()
    S.objs = [v.copy() for v in w]
    if w is lava:
        S.set_sky((1, 0.36, 0.028), (0.29, 0.043, 0.32), (1, 0.405, 0.21))
    elif night:
        S.set_sky((0.31, 0.14, 0.52), (0.019, 0.02, 0.126), (0.24, 0.15, 0.49))
    elif w is forest:
        S.set_sky((1, 0.91, 0.59), (0.026, 0.54, 0.75), (0.51, 0.87, 0.81))
    else:
        S.set_sky((1, 0.86, 0.609), (0.142, 0.408, 0.9), (1, 0.77, 0.65))
    for j in range(77):
        a = t * 0.5 + j * 4.3
        s = 0.025 + 0.016 * sin(a * 5)
        x = sin(a) * 5.2
        z = cos(j * 25) * 9
        if w is lava:
            B(x, (t * 4 + j * 0.83) % 9 - 2, z, s * 2, s * 4, s * 2, glow, a=a)
        else:
            B(x, (j * 0.56 - t * 0.49) % 6, z, s, s, s, ice if night else glow, a=a)
