"""Relojes suspendidos, engranajes y puente de marquetería."""

from math import pi, sin, cos
from sol.film import M, box, light, ice

brass = "f6a63c"


def clock(G, u, gear=False):
    for i in range(60):
        R = G @ M(a=i * pi / 30)
        box(0, 3.25, 0, 0.36, 0.36, 0.46, brass, g=R)
        box(0, 3.05, 0.24, 0.33, 0.042, 0.06, light, g=R)
        if gear:
            if i % 2 == 0:
                box(0, 3.55, 0, 0.36, 0.51, 0.54, brass, g=R)
            if i % 10 == 0:
                box(0, 1.5, 0, 0.31, 3, 0.28, brass, g=R)
        else:
            box(0, 1.5, -0.23, 0.32, 3.02, 0.08, "053b46", g=R)
            box(
                0,
                2.77,
                0.18,
                0.116 if i % 5 == 0 else 0.04,
                0.48 if i % 5 == 0 else 0.18,
                0.12,
                light,
                g=R,
            )
    if not gear:
        for j, (a, h) in enumerate([(1.04, 1.8), (-0.85, 2.45), (-u * 3, 2.73)]):
            box(
                0,
                h / 2,
                0.36 + j * 0.11,
                0.14 if j < 2 else 0.048,
                h,
                0.1,
                light if j < 2 else ice,
                g=G @ M(a=a),
            )
    box(0, 0, 0.45, 0.51, 0.51, 0.55, brass, 1, G)


def stage(u):
    for j in range(32):
        z = (j + u * 6) % 32 - 16
        box(0, -0.15, z, 3.25, 0.28, 0.96, "804030" if j % 2 else "9e5032")
        for i in (-1, 1):
            box(i * 1.48, 0, z, 0.14, 0.046, 0.96, brass)
    clock(M(0, 5.85, -6, 1.24), u)
    for i in (-1, 1):
        clock(M(7 * i, 4, -3, 1.15, b=i * 0.88, a=i * u * 0.45), u, True)
        clock(M(11 * i, 3, 1, 0.77, b=i * 1.56), u)
        clock(M(4.8 * i, -2, -1, 0.84, b=i * 0.56, a=-i * u * 0.76), u, True)
    for j in range(85):
        a = j * 2.4
        box(17 * sin(a), -4 + sin(j * 12), 17 * cos(a), 7, 3, 6, "ffeada", 1)
    for j in range(46):
        a = j * 2.4 + u
        r = 1.92 + 0.34 * sin(j * 4)
        box(
            0,
            0,
            0,
            0.07,
            0.15,
            0.07,
            light,
            g=M(r * sin(a), (j * 0.73 + u * 2) % 6, r * cos(a), a=a),
        )
