"""El niño que rompió el tiempo. Segundos de la voz original, 24 fps."""

import sys, random
from math import sin, cos, pi, exp, floor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sol import film as s
from sol.film import M, box as B, cam, kid, ice, light, black, white, skin, steel
from prueba.reloj import clock, brass
from functools import lru_cache

W, H = s.W, s.H
jade = "096160"
rose = "ff4384"
pine = "053439"
oak = "9e4c28"
subs = """0 Detuve el tiempo…
1.29 y alguien me|robó el reloj.
2.83 Lo peor es que,
3.86 si volvía a correr,
4.91 yo tenía|tres segundos
6.02 de vida.
6.73
7 Acababa de|encender el Sol
8.48 cuando el puente|bajo mis pies
9.86 se hizo pedazos.
10.82
11.11 Apreté el botón|de mi reloj
12.63 justo antes|de caer.
14.42 La lluvia se|quedó flotando.
16.12 Y entonces…
17.36 escuché pasos.
18.75 Una figura|con casco
19.93 me arrancó el reloj|de la muñeca
21.36 y salió corriendo.
22.6 Salté de piedra|en piedra
23.84 detrás de ella.
24.97 Atravesamos|una cascada
26.38 congelada
27.07 y llegamos a|un taller
28.1 lleno de relojes.
29.48 Todos marcaban|la misma hora.
31.52 En la pared había
32.54 treinta fotos|de mi hermana.
34.09 Una por cada|cumpleaños
35.37 que me perdí.
36.39 La figura se|quitó el casco.
37.93
38.34 Era ella.
39.5 Para mí habían|pasado
40.73 tres segundos.
41.88 Para ella…
42.95 treinta años.
44.2 Me agarró|de la mano
45.2 y apretó el botón.
46.42 Esta vez,
47.08 debajo de mis pies,
48.57 había un|puente nuevo.
50.03 Y en la última tabla
51.44 había escrito|dos palabras.
52.81
53.12 Bienvenido,|hermanito.
54.35"""


def E(a, b):
    return 0.5 - 0.5 * cos(pi * max(0, min(1, (t - a) / (b - a))))


def glow(pos, q):
    s.p["sun"].value = pos
    s.p["power"].value = q


def group(fn, *args):
    s.objs = [[], []]
    fn(*args)
    return s.objs


def highlands():
    rng = random.Random(67)
    for j in range(48):
        a = j * 2.4
        r = rng.uniform(14, 34)
        h = rng.uniform(-8, 13)
        x, z = sin(a) * r, cos(a) * r
        for k in range(3):
            B(
                x + 0.7 * k,
                h - 17 - k * 1.7,
                z + 0.9 * k,
                4 - k * 0.49,
                34,
                3,
                "146264" if k % 2 else "20506a",
            )
            B(
                x + 0.7 * k,
                h - k * 1.7,
                z + 0.9 * k,
                4.1 - k * 0.49,
                0.59,
                3.1,
                "48bfb0",
            )
        B(x, h + 1.55, z, 0.24, 3, 0.26, brass)
        B(x, h + 3, z, 0.44, 0.53, 0.46, light)
    for j in range(105):
        a = j * 2.4
        r = rng.uniform(2, 24)
        B(r * sin(a), rng.uniform(-14, -9), r * cos(a), 8, 4, 7, "d4f9ff", 1)
    for k in (-1, 1):
        for z in [-9, 9]:
            x = 2.58 * k
            B(x, -7, z, 0.93, 24, 1.06, jade)
            for y in [0, 4.2, 5]:
                B(x, y, z, 1.19, 0.37, 1.24, brass)
            B(x, 5.67, z, 0.63, 1, 0.69, light)
            B(x, 6.19, z, 1.26, 0.19, 1.29, brass)
        for j in range(36):
            z = j * 0.5 - 9
            B(2.5 * k, 1.68 + 0.032 * z * z, z, 0.084, 0.1, 0.54, brass)
            if j % 3 == 0:
                B(k * 2.5, 0.65, z, 0.063, 2.1, 0.06, brass)


land = group(highlands)
rng = random.Random(17)
drops = [
    (rng.uniform(-8, 8), rng.uniform(0, 16), rng.uniform(-12, 6)) for i in range(540)
]


def sky(u, wet=1):
    s.load(land)
    for j, (x, y, z) in enumerate(drops):
        h = (y - u * 11) % 16 - 6
        if z > -0.94 and abs(x) < 1.28 and h < 3.6:
            continue
        B(x, h, z, 0.023, 0.042 + 0.23 * wet, 0.023, (0.53, -0.94, 1))


def bridge(d, wood=False):
    for j in range(-13, 14):
        z = j * 1.08
        if wood:
            B(0, -0.14, z, 4.86, 0.28, 1.046, oak if j % 2 else "bd6934")
            for k in [-1, 1]:
                B(k * 2.13, 0.01, z, 0.27, 0.051, 1.08, brass)
                B(k * 2.13, 0.05, z, 0.1, 0.054, 0.1, steel)
            for k in range(3):
                B(
                    0.53 * sin(j + k),
                    0.003,
                    z + k * 0.21 - 0.26,
                    1.43 + 0.52 * sin(j),
                    0.008,
                    0.022,
                    "733922",
                )
            continue
        for k in range(-1, 2):
            v = max(0, d - 0.015 * abs(j) - 0.035 * abs(k))
            L = M(
                k * (1.56 + v * 3.8),
                -0.23 - v * v * (5 + k) + v * sin(j * 2) * 0.89,
                z * (1 + v * 0.8),
                r=v * sin(j + 1),
                a=v * k * 0.81,
            )
            B(0, 0, 0, 1.53, 0.45, 1.05, "6f9491" if (k + j) % 2 else "70929c", g=L)
            B(0, 0.24, 0, 0.09, 0.02, 1.02, light if v else brass, g=L)
    if d > 0 and not wood:
        for j in range(84):
            r = 0.05 + j % 5 * 0.046
            B(
                0,
                0,
                0,
                r,
                r,
                0.17,
                "a9dfce" if j % 3 else brass,
                g=M(
                    sin(j * 8) * (1.8 + 3 * d),
                    -1 + sin(j) * d * 5 - 3 * d * d,
                    cos(j * 5) * 6,
                    a=d * j,
                ),
            )


def shadow(x=0, z=0):
    B(x, 0.041, z, 1.76, 0.032, 0.89, "213642", 1)


def helmet(G):
    B(0, 0, 0, 1.91, 1.77, 1.77, pine, g=G)
    B(0, 0.85, 0, 1.69, 0.18, 1.62, brass, g=G)
    B(0, 0, 0.89, 1.79, 1.04, 0.14, brass, g=G)
    B(0, 0, 0.98, 1.66, 0.89, 0.1, black, g=G)
    B(0, 0.06, 1.044, 1.5, 0.116, 0.036, ice, g=G)
    for i in [-1, 1]:
        B(i, 0, 0, 0.29, 0.77, 0.77, brass, g=G)
        B(i, 0.63, 0.91, 0.23, 0.14, 0.14, light, g=G)


def sister(G, unmask=0, run=0):
    for i in [-1, 1]:
        L = G @ M(i * 0.27, 1.25, 0, r=i * run)
        B(0, -0.6, 0, 0.47, 1.16, 0.5, steel, g=L)
        B(0, -1.07, 0.07, 0.52, 0.36, 0.72, pine, g=L)
        L = G @ M(
            i * 0.73, 2.17, 0, r=-i * run * 0.7, a=i * (0.14 + 1.98 * sin(unmask * pi))
        )
        B(0, -0.46, 0, 0.39, 1.06, 0.5, jade, g=L)
        B(0, -0.99, 0, 0.41, 0.25, 0.51, brass, g=L)
        B(0, -1.19, 0, 0.4, 0.34, 0.48, black, g=L)
    B(0, 1.69, 0, 1.08, 1.29, 0.67, jade, g=G)
    B(0, 1.34, 0, 1.14, 0.17, 0.72, brass, g=G)
    B(0, 2.22, 0, 1.29, 0.22, 0.81, rose, g=G)
    Hh = G @ M(0, 2.98, 0, r=-0.09 * unmask, b=0.06 * sin(3 * t))
    if unmask:
        B(0, 0, 0, 1.38, 1.27, 1.27, skin, g=Hh)
        B(0, 0.57, -0.04, 1.53, 0.43, 1.45, "492034", g=Hh)
        for i in (-1, 1):
            B(0.73 * i, -0.14, -0.36, 0.27, 1.68, 0.86, "492034", g=Hh)
            B(0.32 * i, -0.02, 0.64, 0.36, 0.34, 0.1, white, 1, Hh)
            B(0.31 * i, -0.039, 0.693, 0.198, 0.26, 0.066, black, 1, Hh)
            B(0.31 * i - 0.03, 0.017, 0.73, 0.066, 0.08, 0.026, white, 1, Hh)
            B(
                0,
                0,
                0,
                0.39,
                0.07,
                0.06,
                black,
                g=Hh @ M(i * 0.32, 0.21, 0.682, a=-i * 0.21),
            )
            B(0.49 * i, -0.215, 0.645, 0.21, 0.06, 0.04, "ff7565", g=Hh)
            B(
                0.67 + i * 0.131,
                0.55,
                0.68,
                0.24,
                0.29,
                0.14,
                rose,
                g=Hh @ M(a=i * 0.06),
            )
        B(0, -0.38, 0.644, 0.42, 0.128, 0.036, "a02841", 1, Hh)
        B(0, -0.347, 0.668, 0.32, 0.05, 0.02, white, g=Hh)
        if 38 < t < 44:
            B(0.36, -0.18 - 0.39 * E(38.6, 40), 0.671, 0.068, 0.124, 0.06, ice, 1, Hh)
    if unmask < 1:
        helmet(Hh @ M(0, 2.45 * unmask, 0.22 * unmask))


def wrist(q, press=0):
    # Macro oblicua del cristal y la correa. El guante arrastra la caja fuera del plano.
    B(-2.12, -0.24, 0, 3.05, 0.89, 0.96, s.gold)
    B(0, -0.24, 0, 1.4, 0.78, 0.87, skin)
    B(1.28, -0.24, 0, 1.14, 0.95, 1.02, steel)
    G = M(q * 3, 0.08 + q * 1.45, 0.52 + q, a=0.22 * q)
    B(0, -0.29, 0, 0.84, 1.1, 0.14, pine, g=G)
    clock(
        G @ M(0, 0, 0.14, 0.226),
        0.19 + (min(t, 11.54) - 11.54) * 1.3
        if 7 < t < 14
        else 0.19 + max(0, t - 45.51) * 1.9,
    )
    B(
        0.8 - 0.16 * press,
        0.07,
        0.11,
        0.26,
        0.26,
        0.24,
        ice if press > 0.88 else s.red,
        g=G,
    )
    if q or 1 < t < 3 or 19 < t < 22 or press:
        off = 1 - E(1, 1.55) if t < 3 else 1 - E(19.62, 20.18) if t < 22 else 1 - press
        L = G @ M((1.22 if press else 0.94) + off * 2, 0.14, 0.34)
        B(1.36, 0, 0, 1.85, 0.87, 0.95, jade if not 10 < t < 14 else s.gold, g=L)
        B(0.67, 0, 0, 0.21, 0.92, 0.99, brass, g=L)
        B(0.17, 0, 0, 0.87, 0.85, 0.8, black, g=L)
        for j in range(3):
            B(-0.39, 0.22 - 0.24 * j, 0.21, 0.52, 0.21, 0.35, steel, g=L)
    if press > 0.87:
        # Pulso radial desde el eje de las agujas.
        phase = E(11.44, 12.81) if t < 14 else E(45.26, 46.22)
        radius = 0.79 + phase * 2.54
        for j in range(72):
            B(
                0,
                radius,
                0.37,
                radius * 0.072,
                0.035,
                0.04,
                ice,
                g=G @ M(a=j * pi / 36 + phase),
            )
    glow((0, 1, 2), 1.3)


def workshop():
    B(0, 2, -4.5, 32, 18, 0.5, "382235")
    B(0, -0.21, 1, 29, 0.39, 14, "854432")
    for x in range(-6, 7):
        B(x * 2.3, 3, -4.09, 0.16, 15, 0.29, brass)
        for j in range(4):
            L = M(2.3 * x + 1.12, 1.1 + 2.2 * j, -3.83, 0.29)
            clock(L, 0.19)
        B(x * 2.3, 6.45, -2.2, 0.062, 3, 0.065, brass)
        B(x * 2.3, 4.8, -2.2, 0.33, 0.6, 0.35, light)


room = group(workshop)


def photos():
    B(0, 0, -0.52, 50, 50, 0.35, "522039")
    for j in range(30):
        i = j % 6
        row = j // 6
        G = M((i - 2.5) * 1.84, (2 - row) * 2, 0, a=0.042 * sin(j * 4))
        B(0, 0, -0.16, 1.7, 1.89, 0.17, brass, g=G)
        B(0, 0, -0.05, 1.55, 1.76, 0.11, ["0b6367", "b3435d", "31519d"][j % 3], g=G)
        L = G @ M(0, -0.8, 0.15, 0.39 + 0.04 * j / 29, a=0.13 * sin(j))
        B(0, 0.58, 0, 1.6, 1.1, 0.45, rose if j < 11 else jade, g=L)
        B(0, 1.89, 0, 1.98, 1.8, 0.38, skin, g=L)
        B(0, 2.78, 0, 2.25, 0.52, 0.45, "451a35", g=L)
        for k in [-1, 1]:
            B(0.49 * k, 1.93, 0.22, 0.25, 0.33, 0.13, black, g=L)
            B(1.08 * k, 2.02, 0, 0.26, 1 + j * 0.035, 0.39, "451a35", g=L)
            B(0.84 + k * 0.23, 2.77, 0.28, 0.4, 0.44, 0.18, rose, g=L)
        B(0, 1.42, 0.24, 0.61, 0.13, 0.09, white, g=L)


wall = group(photos)


def scene():
    s.p["t"].value = t
    s.p["day"].value = 0.46
    glow((0, 0, 0), 0)
    B(0, 0, 0, 660, 660, 660, (0, 0, -1))
    if t < 2.66 or 11 <= t < 12.93 or 19.62 <= t < 21 or 44.15 <= t < 46.28:
        q = E(1.52, 2.49) if t < 3 else E(20.23, 20.99) if 19 < t < 21 else 0
        press = E(11, 11.55) if 11 <= t < 13 else E(44.14, 45.53) if t >= 44 else 0
        sky(0, 0)
        wrist(q, press)
        v = E(11.65, 12.93) if 11 < t < 13 else E(45.6, 46.27) if t > 44 else 0
        cam(
            (0.53 * cos(t * 3) * (1 - v), 0.66 * (1 - v), 4.56 - 3.25 * v),
            (0.47 * q, 0.19 * q, 0.4),
            1.63,
            0.19 * sin(t * 3),
        )
    elif t < 11 or 12.93 <= t < 19.62:
        u = t - 9.52 if t < 11 else 0.55
        d = 0.55 if t < 7 or t >= 11 else min(0.55, max(0, u) * 0.49)
        sky(d, 0.02 if d == 0.55 else 1)
        if t < 16.8:
            bridge(d)
        else:
            B(0, -1.7, -3, 3, 0.46, 11, "6f9491")
        if t < 16.8:
            kid(
                M(0, -5 * d * d + 0.14, 0, r=0.12 * sin(t * 3)),
                sad=1,
                look=-0.29 if t < 7 else 0.15,
                wave=0.53,
            )
        if t < 4.74:
            a = E(2.64, 4.74)
            cam((1.4 - a, 7 + a, 2.5 - a * 1.75), (0, -0.91, 0), 1.38, a * 0.81)
        elif t < 7:
            cam(
                (-0.41 + 0.92 * E(4.74, 6.96), 1.09, 3.78 - 0.97 * E(5, 7)),
                (0, 1, 0),
                1.66,
            )
        elif t < 11:
            s.p["day"].value = 0.94
            B(0, 6, -10, 5, 5, 5, (-1, 1, 0), 1)
            a = E(7, 10.93)
            cam(
                (4.76 * (1 - a) + 0.24, 2 + 3 * a, 10 - 4 * a),
                (0, 2 - 2 * d, 0),
                1.54,
                0.06 * sin(t * 48) * E(9.5, 9.94),
            )
        elif t < 16.8:
            a = E(12.92, 16.89)
            for i in range(18):
                x = 2.31 * sin(i * 4.86)
                z = 2.31 * cos(i * 4.86)
                B(x, -1.82 + i * 0.24, z, 0.094, 0.166, 0.097, ice, 1)
            cam(
                (4.67 * sin(a * 2 - 1), 0.48 + a, 4.67 * cos(a * 2 - 1)),
                (0, 0.59, 0),
                1.59,
                0.08,
            )
        else:
            z = -6 + 4.5 * E(16.71, 19.6)
            sister(M(0.12, -1.43, z), run=sin(t * 11) * 0.68)
            cam(
                (0.37, -1.13 + 2.35 * E(17.21, 19.38), z + 4.6),
                (0, -0.87 + 2.36 * E(17.3, 19.44), z),
                1.42,
            )
    elif t < 27.18:
        sky(0.55, 0)
        v = (t - 21) * 3.6
        for j in range(14):
            z = j * 3 - 9 - v
            B(0.29 * sin(j), -0.4, z, 2.52, 0.76, 1.86, "749b9e", g=M(a=0.058 * sin(j)))
        for i in [0, 1]:
            u = (v / 3 + i * 0.22) % 1
            y = 4 * u * (1 - u) * 1.15
            G = M(0.29 * sin(v), y, 3 * i, r=0.19)
            if i:
                sister(G, run=0.93 * sin(t * 8))
            else:
                kid(G, run=0.89 * sin(t * 8), sad=1)
        for j in range(53):
            x = (j - 26) * 0.33
            B(
                x,
                4,
                19.13 - v + 0.24 * sin(j),
                0.34,
                21,
                0.46,
                [ice, "1da7b8", "73f2fa", "75c9e2"][j % 4],
            )
        if t < 22.58:
            cam((1.69, 1, 7.86), (0, 2.13, 3), 1.44, -0.12)
        elif t < 24.83:
            cam((6.9, 2.1 + sin(t * 4), 2.4), (0, 2.17, 1.5), 1.37, 0.11)
        else:
            cam(
                (2.8 * (1 - E(24.8, 27)), 3.58, -6 + 2.74 * E(25, 27)),
                (0, 2.54, 3),
                1.3,
            )
    elif t < 31.37:
        s.load(room)
        glow((0, 3, 1), 1.24)
        if t < 29.27:
            kid(M(-0.89, 0, 0.2, b=pi + 0.38))
            sister(M(1, 0, -0.39, b=0.26))
            cam((2.92 - 4.37 * E(27, 29.6), 3.1, 7.73), (0, 2.43, -1), 1.42, -0.14)
        else:
            cam(
                (-1.18, 3.25, -0.05 - 0.69 * E(29.25, 31.4)),
                (-1.18, 3.25, -3.8),
                1.53,
                0.35 * (1 - E(29.27, 31.37)),
            )
    elif t < 36.25:
        s.load(wall)
        v = E(31.92, 36.27)
        cam(
            (4.6 * v, -4 * v, 18 - 14.4 * v),
            (4.6 * v, -4 * v, 0),
            1.45,
            -0.06 * sin(v * pi),
        )
        glow((4.6 * v, -4 * v, 2), 1.38)
    elif t < 44.15:
        s.load(room)
        glow((1, 3, 2), 1.7)
        a = E(36.62, 38.21)
        sister(M(0, 0.016, 0), a)
        if t < 39.34:
            cam(
                (0.41 * sin(t * 2), 2.88, 5.75 - 2.49 * E(36.25, 38.83)),
                (0, 2.72, 0),
                1.6,
            )
        elif t < 41.78:
            kid(M(-2.33, 0.08, 0.54, b=-0.28), sad=1, look=0.19)
            cam((-1.83, 2.75, 4.56 - 0.61 * E(39.3, 41.68)), (-2.33, 2.4, 0.6), 1.57)
        else:
            cam((-0.64, 2.87, 3.14 + 0.32 * E(41.8, 44)), (0, 2.97, 0), 1.6)
    elif t < 50.02:
        s.p["day"].value = 0.87
        sky(t - 46)
        bridge(0, True)
        for x in [-0.96, 0.96]:
            shadow(x)
        kid(M(-0.9, 0.1, 0, b=-0.37), look=0.17)
        sister(M(0.92, 0.08, 0, b=0.32), 1)
        B(0, 0.95, 0.21, 0.41, 0.29, 0.38, skin)
        a = E(46.33, 49.96)
        cam(
            (0.31 + 0.95 * a, 0.74 + 5 * a, 4.52 + 3.31 * a),
            (0, 0.91 + a, 0),
            1.44,
            -0.12 * a,
        )
    else:
        # Tablón visto de frente desde arriba, incrustaciones y remaches.
        for j in range(-4, 5):
            B(0, j * 2.14, 0, 16, 2.1, 0.43, oak if j else "d99151")
            for i in range(12):
                B(
                    3.1 * sin(i * 7),
                    j * 2.14 - 0.84 + i * 0.145,
                    0.222,
                    1.51 + 0.6 * sin(i),
                    0.012,
                    0.01,
                    "a65936",
                )
            for i in (-1, 1):
                B(i * 2.39, j * 2.14, 0.23, 0.25, 2.1, 0.06, brass)
                for k in [-1, 1]:
                    B(i * 2.39, j * 2.14 + 0.78 * k, 0.28, 0.168, 0.168, 0.09, steel, 1)
        # Dos remaches de reloj y luz rasante sobre la dedicatoria.
        for i in [-1, 1]:
            clock(M(0, 2.14 * i, 0.43, 0.19), 0.19)
        glow((1.7 * sin(t * 1.4), 2, 2), 2)
        s.p["day"].value = 1.0
        a = E(50, 52.87)
        cam(
            (0, 3 * (1 - a), 8.88 - 0.88 * a), (0, 3 * (1 - a), 0), 1.64, 0.13 * (1 - a)
        )


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
    )


def render(T):
    global t
    t = s.t = T
    s.objs = [[], []]
    s.f.clear()
    scene()
    im = s.draw()
    sm = cv2.resize(im, (120, 214), interpolation=cv2.INTER_AREA)
    bloom = cv2.GaussianBlur(cv2.subtract(sm, (134, 134, 134, 0)), (0, 0), 3)
    flash = sum(exp(-(((t - v) / 0.122) ** 2)) for v in [6.9, 12.93, 27.18, 46.28])
    im = cv2.addWeighted(im, 1.042, cv2.resize(bloom, (W, H)), 0.52, 182 * flash - 6)
    for v in [2.66, 11, 19.62, 21, 31.37, 36.25, 44.15, 50.02]:
        if abs(t - v) < 0.12:
            im = cv2.blur(im, (1 + int(0.136 * W * (1 - abs(t - v) / 0.12)), 3))
    im = Image.fromarray(im)
    D = ImageDraw.Draw(im)
    msg = next(
        x.partition(" ")[2]
        for x in reversed(subs.splitlines())
        if float(x.partition(" ")[0]) <= t
    )
    if msg and t < 52.8:
        for j, l in enumerate(msg.split("|")):
            hi = j or "|" not in msg
            size = int(W * (0.086 if hi else 0.072))
            F = font(size)
            F = font(int(size * min(1, 0.829 * W / F.getlength(l))))
            D.text(
                (0.48 * W, H * (0.71 + 0.054 * j)),
                l,
                font=F,
                anchor="mm",
                fill="#ffdc79" if hi else "white",
                stroke_width=int(0.007 * W),
                stroke_fill="#081828",
            )
    if t > 52.8:
        for i, l in enumerate(["Bienvenido,", "hermanito."]):
            for off, k in [(0.002, "#ffd193"), (0, "#4f211c")]:
                D.text(
                    (W * 0.5, H * (0.466 + 0.066 * i + off)),
                    l,
                    font=font(int(0.102 * W)),
                    anchor="mm",
                    fill=k,
                )
    if t > 55.25:
        im = im.point(lambda x: x * (1 - E(55.25, 56)))
    return im


if __name__ == "__main__":
    if "check" in sys.argv:
        sheet = Image.new("RGB", (1080, 1920))
        for i, v in enumerate(
            [
                0.4,
                1.63,
                3.8,
                5.7,
                7.4,
                10.57,
                11.72,
                14.21,
                16.34,
                17.74,
                19.42,
                20.5,
                21.67,
                23.49,
                25.55,
                26.6,
                28.2,
                30.5,
                31.8,
                34.3,
                36,
                36.65,
                37.44,
                38.65,
                40.32,
                43.37,
                44.8,
                45.9,
                46.78,
                48,
                49.61,
                50.66,
                52.1,
                53.3,
                54.2,
                55.1,
            ]
        ):
            sheet.paste(render(v).resize((180, 320)), (180 * (i % 6), 320 * (i // 6)))
        sheet.save("check.jpg", quality=94)
    else:
        for i in range(56 * 24):
            sys.stdout.buffer.write(render(i / 24).tobytes())
