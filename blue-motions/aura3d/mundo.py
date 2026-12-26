import random
from motor import *

blanco = "fff1d8"
oro = "ffb539"
azul = "18377a"
bronce = "a6553b"
hierro = "223651"
agua = "3bcaf7"
luz = (0.23, -0.91, 1.12)
rand = random.Random(678)
U = rand.uniform


def tubo(x, y, z, d, h, c, g=I):
    B(x, y, z, d, d, h, c, g, r=pi / 2, shape="tube")


def isla(g):
    for y, d, h, c in [
        (0, 26, 0.56, blanco),
        (-0.44, 26.2, 0.32, oro),
        (-1.12, 25, 1.15, azul),
        (-1.71, 25.2, 0.15, luz),
        (-2.13, 23, 0.74, "6886ad"),
        (-2.85, 18, 1.12, hierro),
        (-3.47, 17, 0.26, luz),
        (-4, 13, 1.1, azul),
        (-5.2, 7, 1.48, agua),
    ]:
        tubo(0, y, 0, d, h, c, g)
    for i in range(24):
        q = g @ M(b=i * pi / 12)
        B(0, -2.26, 10, 0.48, 1.35, 1.35, oro, q, r=0.31)


def torre(g, h, col):
    B(0, h / 2, 0, 3.3, h, 3.3, col, g, k=4)
    for i in [-1, 1]:
        for j in [-1, 1]:
            B(i * 1.61, h / 2, j * 1.61, 0.31, h, 0.31, blanco, g)
    for i in range(1, int(h / 1.21)):
        B(0, i * 1.21, 0, 3.42, 0.21, 3.42, azul, g)
    for i in range(4):
        B(
            0,
            h + i * 0.47,
            0,
            3.82 - i * 0.6,
            0.49,
            3.82 - i * 0.6,
            [blanco, azul, oro, azul][i],
            g,
        )
    tubo(0, h + 2.7, 0, 0.12, 3.7, oro, g)


def arbol(g):
    tubo(0, 1, 0, 0.23, 2.4, "784130", g)
    for j in range(9):
        B(
            0.6 * sin(j * 4),
            2.1 + 0.9 * j / 9,
            0.54 * cos(4 * j),
            1.48,
            1.39,
            1.5,
            ["198767", "4eab5f", "a0cd41", "75c247"][j % 4],
            g,
            k=5,
            shape="round",
        )


def ciudad(g):
    isla(g)
    for i in range(7):
        q = g @ M(b=i * 2.399) @ M(0, 0, 7.7)
        torre(q, U(5, 16), rand.choice(["31709b", "3279b2", "5549a6"]))
    torre(g, 19, "35a6cd")


def ventana(g):
    B(0, 0, 0, 2.22, 2.41, 0.18, "236590", g, k=4)
    for i in [-1, 0, 1]:
        B(i * 1.03, 0, 0.124, 0.09, 2.48, 0.16, blanco, g)
    for i in [-1, 1]:
        B(0, i * 1.24, 0.18, 2.55, 0.14, 0.41, blanco, g)
    B(0, 0.48, 0.14, 2.14, 0.08, 0.18, blanco, g)


def bandera(g):
    B(0, 0.21, 0, 1.69, 3.64, 0.08, "e02c43", g, k=5)
    B(0, -1.59, 0, 1.19, 1.19, 0.086, "e02c43", g, a=0.785, k=5)
    for i in [-1, 1]:
        B(0.39 * i, 0.27, 0.12, 0.97, 0.38, 0.116, oro, g, a=0.48 * i, k=5)
    B(0, -0.19, 0.12, 0.49, 0.49, 0.11, blanco, g, a=0.785, k=5)
    B(0, 2, 0, 2.1, 0.14, 0.26, oro, g)


def escuela(g):
    isla(g)
    for i in [-1, 1]:
        q = g @ M(i * 6.15, 0.26, 0, b=-i * 0.16)
        B(0, 4, 0, 7.97, 8, 6, "cd6f50", q)
        for l in range(2):
            for j in [-1, 0, 1]:
                ventana(q @ M(j * 2.55, 2.08 + l * 3.67, 3.02))
        for j in [0, 3.98, 7.73, 8.28]:
            B(0, j, 0, 8.32, 0.31, 6.58, blanco, q)
        for j in range(6):
            B(0, 8.46 + j * 0.35, 0, 8.44, 0.41, 7.03 - j * 1.1, azul, q)
        for j in range(4):
            arbol(g @ M(i * (4.1 + 1.98 * j), 0.21, 8 - j * 0.51, 0.82 + 0.19 * sin(j)))
        bandera(g @ M(i * 3.41, 6.7, 4.35))
        for j in range(2):
            q = g @ M(i * (4.7 + j * 4), 0.25, -2.82)
            tubo(0, 6, 0, 3.36, 12.4, blanco, q)
            for y in [9.7, 11.9, 12.7]:
                tubo(0, y, 0, 3.7, 0.34, oro, q)
            for m in range(8):
                tubo(0, 13 + m * 0.56, 0, 4.26 - m * 0.54, 0.69, azul, q)
            tubo(0, 17.73, 0, 0.1, 2.9, oro, q)
            B(0.82, 18.44, 0, 1.68, 0.86, 0.12, "df254f", q, k=5)
    B(0, 6.7, 0, 5.4, 13.4, 7, blanco, g)
    B(0, 5, 3.56, 4.4, 9, 0.29, azul, g)
    for i in range(-2, 3):
        B(i * 0.84, 4, 3.78, 0.73, 6.7, 0.21, agua, g, k=4)
    for j in range(3):
        B(0, 13.5 + j * 0.27, 0, 6.5, 0.31, 7.7, [azul, oro, blanco][j], g)
    for i in range(8):
        B(0, 14.4 + i * 0.46, 0, 6.8 - i * 0.84, 0.55, 8 - i * 0.93, azul, g)
    for z, d, c in [(3.62, 5.14, azul), (3.84, 4.83, oro), (4.05, 4.34, blanco)]:
        B(0, 10.97, z, d, d, 0.31, c, g, shape="tube")
    for i in range(12):
        q = g @ M(0, 10.97, 4.24, a=i * pi / 6)
        B(0, 1.83, 0, 0.11, 0.36, 0.11, hierro, q)
    for a in [-1.04, 0.72]:
        B(0, 0.69, 0, 0.16, 1.56, 0.13, hierro, g @ M(0, 10.97, 4.4, a=a))
    for i in [-1, 1]:
        B(i * 1.98, 3.9, 4.48, 0.59, 0.59, 7.1, blanco, g, r=pi / 2, shape="tube")
    for i in [-1, 1]:
        for m in range(8):
            q = g @ M(i * 5.93, 0.32, 6.08 + m * 0.55)
            B(0, 0.14, 0, 4.63, 0.29, 0.53, "56a74c", q)
            for n in range(5):
                B(
                    U(-2, 2),
                    0.52,
                    U(-0.25, 0.25),
                    0.34,
                    0.43,
                    0.31,
                    rand.choice(["f9767b", "ffbd31", "fef0e3"]),
                    q,
                    shape="round",
                )
        for m in range(4):
            farol(g @ M(i * 3.93, 0.21, 5.8 + m * 1.96, 0.64))
    for j in range(12):
        B(0, 0.305, 8 + j * 0.398, 4.88, 0.059, 0.37, "e39a80", g)
        for i in [-1, 1]:
            B(i * 2.34, 0.36, 8 + j * 0.398, 0.14, 0.09, 0.41, oro, g)
    B(0, 7.37, 4.58, 6.06, 0.52, 2.13, oro, g)
    for j in range(5):
        B(0, 0.29 + j * 0.19, 7 - j * 0.52, 6.72, 0.32, 0.83, blanco, g)


def nubes():
    for j in range(21):
        x = U(-49, 49)
        y = U(-20, -8)
        z = U(-49, -2)
        for v in range(5):
            B(
                x + 3.2 * v,
                y + sin(v * 3),
                z,
                10,
                U(5, 13),
                11,
                blanco,
                k=7,
                shape="round",
            )


def cerca(x, z, n):
    for j in range(n):
        X = x + 2 * j
        B(X, 0.83, z, 0.136, 1.71, 0.15, hierro)
        B(X, 1.62, z, 0.26, 0.33, 0.26, oro)
        B(X, 0.16, z, 0.36, 0.32, 0.35, azul)
    for y in [0.29, 0.74, 1.63]:
        B(x + n - 1, y, z, n * 2 - 0.1, 0.11, 0.12, oro if y > 1 else hierro)


def farol(g):
    tubo(0, 2.2, 0, 0.155, 4.4, hierro, g)
    for y in [0.33, 3.9, 4.71]:
        tubo(0, y, 0, 0.54, 0.17, oro, g)
    B(0, 4.29, 0, 0.44, 0.78, 0.44, (1.15, -0.85, 0.48), g)
    for i in [-1, 1]:
        B(i * 0.207, 4.31, 0.2, 0.039, 0.81, 0.05, hierro, g)


def terraza(edge):
    end = 0 if edge else 11
    for i in range(-10, end):
        for j in range(-6, 4):
            B(
                i + 0.5,
                -0.124,
                j + 0.5,
                0.993,
                0.238,
                0.991,
                rand.choice(["e8d7c3", "e4d6cb", "ecdecd"]),
                k=1,
            )
    B((end - 10) / 2, -1, -1, 10 + end, 1.82, 10, azul)
    for z in [-3.43, 2.4]:
        B((end - 10) / 2, 0.004, z, 10 + end, 0.015, 0.13, oro)
    B(end - 0.09, 0.003, -1, 0.17, 0.01, 10, oro)
    cerca(-9, -3.95, 5 if edge else 10)
    for x in [-5.2, -8.4] if edge else [-6.1, 5.7, -9, 9]:
        farol(M(x, 0, -3.49))
        B(x, 5.42, -3.42, 0.12, 4.1, 0.13, hierro)
        bandera(M(x + 0.75, 5.97, -3.49, 0.81))
        B(x, 0.37, -2.48, 2, 0.75, 1.1, blanco)
        arbol(M(x, 0.57, -2.41, 1.24))
        for j in range(14):
            B(
                x + U(-0.85, 0.85),
                0.94,
                -2.07 + U(-0.22, 0.22),
                0.24,
                0.29,
                0.24,
                rand.choice(["fa747c", "ff4284", "ffee42"]),
                shape="round",
            )
    for x in [-4.2, 3.9]:
        if x > end:
            continue
        for j in range(5):
            B(x, 0.55, -1.33 - 0.14 * j, 1.73, 0.11, 0.128, "a4552a", k=6)
        for i in [-1, 1]:
            B(x + i * 0.68, 0.25, -1.58, 0.1, 0.5, 0.61, hierro)


def stairs():
    for j in range(-11, 33):
        x = j * 0.66
        y = j * 0.33
        B(x, y - 0.22, 0, 0.67, 0.42, 4.2, azul)
        B(x, y - 0.054, 0, 0.68, 0.108, 4.24, blanco)
        B(x - 0.33, y - 0.012, 0, 0.078, 0.058, 4.26, oro)
        B(x, y - 0.46, -2.08, 0.68, 0.14, 0.12, luz)
        if j % 2 == 0:
            B(x, y + 0.685, -1.89, 0.106, 1.38, 0.11, hierro)
            B(x, y + 1.34, -1.89, 0.22, 0.18, 0.22, oro)
            B(x + 0.66, y + 1.68, -1.89, 1.52, 0.115, 0.14, hierro, a=0.464)


def freeze():
    B(0, 0, 0, 128, 128, 128, (-1, 0, 0))
    out = [list(l) for l in S.objs]
    S.objs = [[] for _ in out]
    return out


world = {}
for key in ["air", "court", "edge", "walk", "fall", "home", "roof"]:
    if key == "air":
        escuela(M(0, 0, -8))
    if key == "walk":
        stairs()
        escuela(M(15, -1, -20, 1.24, b=0.41))
    if key in ("court", "edge", "roof", "home"):
        terraza(key == "edge")
        if key == "court":
            escuela(M(0, -1, -18, 1.49, b=0.26))
        elif key == "edge":
            escuela(M(-16, -1, -17, 1.21, b=0.4))
        elif key == "home":
            for i in [-1, 1]:
                B(6 * i, 4, -5.7, 4.12, 8.1, 3.8, "995454")
                for j in range(3):
                    ventana(M(6 * i, 1.7 + j * 2.99, -3.76))
        else:
            escuela(M(13, -3, -20, 1.24, b=-0.4))
    if key in ["walk", "edge", "roof"]:
        for ix in range(-23, 25):
            B(ix * 1.46, 0.85, -9, 1.47, 0.24, 1.59, "5571a2")
            B(ix * 1.46, 0.98, -8.19, 1.47, 0.083, 0.115, luz)
            if ix % 6 == 0:
                B(ix * 1.46, -3.22, -9, 0.52, 8.22, 0.66, blanco)
                for sign in [-1, 1]:
                    B(
                        ix * 1.46 + 0.68 * sign,
                        -0.33,
                        -9,
                        0.24,
                        2.64,
                        0.41,
                        oro,
                        a=-sign * 0.61,
                    )
    if key == "fall":
        for i in [-1, 1]:
            for j in range(3):
                g = M(i * (10 + 6 * j), -32, -5 - j * 6, s=1.4)
                torre(g, 46 - 5 * j, "2269b3")
                for n in range(7):
                    B(0, n * 5, 0, 4, 0.12, 4, luz, g)
    for x, y, z, s in [
        (-22, -8, -36, 0.84),
        (21, -6, -39, 0.92),
        (0, -14, -53, 0.71),
        (-11, -8, -19, 0.52),
        (12, -4, -23, 0.58),
    ]:
        if key == "air" and z > -28:
            continue
        if key == "court" and z > -28:
            continue
        ciudad(M(x, y, z, s))
    nubes()
    world[key] = freeze()


def draw(j, t, f):
    key = "air"
    if j in [2, 3]:
        key = "walk"
    if j in [4, 5, 7, 11, 14]:
        key = "court"
    if j in [8, 10]:
        key = "edge"
    if j in [9, 12, 13, 15, 16, 17, 20, 21]:
        key = "fall"
    if j in [18, 19]:
        key = "home"
    if j >= 23:
        key = "roof"
    S.objs = [l.copy() for l in world[key]]
    warm = key == "home"
    for k, v in zip(
        ["sky_bot", "sky_top", "fog_col"],
        [(1, 0.69, 0.45), (0.52, 0.21, 0.55), (0.95, 0.57, 0.48)]
        if warm
        else [(0.87, 0.95, 1.0), (0.045, 0.37, 0.89), (0.69, 0.85, 1.0)],
    ):
        S.prog[k].value = v
    if key == "air":
        if j == 0:
            S.cam(
                (-14 + 19 * f, 8 + 7 * f, 29 - 9 * f),
                (-2 + 5 * f, 7, -7),
                1.54 + 0.25 * f,
                0.046 - 0.093 * f,
            )
        if j == 1:
            S.cam((14 - 6 * f, 3 + 19 * f, 16), (0, 6, -7), 1.44, -0.08 + 0.13 * f)
        if j == 6:
            S.cam((14 + 12 * f, 15, 11), (-3, 0, -7), 1.34, -0.12 + 0.16 * f)
        if j == 22:
            S.cam(
                (-9 + 17 * f, 3 + 12 * f, 30),
                (0, 2 + 13 * f, -6),
                1.44 + 0.27 * f,
                -0.08 + 0.16 * f,
            )
    elif key == "walk":
        x = (t - 4.77) * 2.508
        d = 4 if j == 2 else 8 + 5 * f
        S.cam((x - 1.3, x * 0.5 + 3.45, d), (x + 0.4, x * 0.5 + 1.36, 0), 1.55)
    elif key == "fall":
        y = 12 - f * 22 if j % 2 else 17 - 26 * f
        S.cam(
            (4 * sin(t * 1.44), y, 6),
            (0, y + (5 if j % 2 else -8), -8),
            1.47,
            0.33 * cos(t * 1.6),
        )
    else:
        near = j in [4, 7, 11, 14, 19, 25]
        yaw = 0.15 * sin(t * 1.82) if key != "edge" else -0.026
        d = 3.3 + 0.48 * cos(t * 2) if near else 6.9 + 0.37 * cos(t)
        if key == "edge":
            yaw = 0.012
        py = 1.94 if near else (1.57 if key == "home" else 1.11)
        if j == 23:
            py = 2.9 - 1.79 * f
        z = 2.05
        # Camera axis and the projection of the plane at the actors' feet
        eye = py + (1.25 if not near else 0.07 + 0.5 * sin(t * 2))
        tar = py
        off = -0.22 if j == 8 else 0.15 if j == 10 else 0
        S.cam((off + d * sin(yaw), eye, d * cos(yaw)), (off, tar, 0), z)
        if not near:
            # floor projected on screen
            global foot
            foot = 480 + 480 * z * py * d / (d * d + (eye - py) * eye)
    for i in range(18):
        x = sin(i * 7.44 + t * 0.61) * 12
        B(
            x,
            8 - (t * 0.73 + i * 1.42) % 8,
            -4 + 5 * sin(i * 3.41),
            0.102,
            0.06,
            0.152,
            "ff8284",
            a=i + t * 3,
            r=t,
        )
    if key not in ("fall", "home", "air", "court"):
        x = 24 - (t * 4.55) % 51
        for j in range(3):
            g = M(x + j * 3.72, 1.96, -9, 0.91)
            B(0, 0, 0, 3.62, 0.97, 1.05, blanco, g)
            B(0, -0.25, 0, 3.69, 0.14, 1.12, azul, g)
            for a in range(5):
                B(a * 0.66 - 1.32, 0.17, 0, 0.54, 0.41, 1.09, "214271", g, k=4)
            B(0, -0.53, 0, 3.21, 0.09, 0.8, luz, g)
    return S.draw(t)
