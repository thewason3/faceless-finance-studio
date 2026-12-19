"""Prueba de actuación en el puerto. Tiempos absolutos de la voz de BLUE."""

from math import exp
import numpy as np

# Tiempo, apertura, ancho. Anticipar consonantes y cerrar los labios en la b.
frase = [
    (56.93, 0.033, 0.38),
    (56.99, 0.035, 0.33),
    (57.086, 0.213, 0.50),
    (57.18, 0.186, 0.52),
    (57.29, 0.055, 0.48),
    (57.39, 0.031, 0.48),
    (57.68, 0.032, 0.44),
    (57.78, 0.17, 0.5),
    (57.86, 0.07, 0.38),
    (57.96, 0.254, 0.44),
    (58.066, 0.05, 0.45),
    (58.17, 0.051, 0.44),
    (58.25, 0.113, 0.58),
    (58.35, 0.054, 0.46),
    (58.47, 0.24, 0.43),
    (58.56, 0.02, 0.35),
    (58.63, 0.157, 0.493),
    (58.71, 0.062, 0.38),
    (58.81, 0.161, 0.46),
    (58.89, 0.074, 0.32),
    (58.99, 0.244, 0.44),
    (59.09, 0.113, 0.41),
    (59.18, 0.033, 0.5),
]


def pose(t, girl, E):
    def pulse(a, d):
        return exp(-(((t - a) / d) ** 2))

    if girl:
        turn = E(55.71, 56.54)
        rise = pulse(57.07, 0.24) + 0.69 * pulse(58.25, 0.18)
        nod = 0.14 * pulse(57.26, 0.13) + 0.12 * pulse(58.37, 0.125)
        return nod - 0.085 * rise, 0.29 * turn, -0.13 * turn + 0.094 * rise
    return (
        0.26 * E(59.43, 59.84),
        -0.25 + 0.32 * E(59.39, 59.91),
        0.16 * E(59.32, 59.68),
    )


def face(t, girl, G, B, box, M, E):
    def pulse(a, d):
        return exp(-(((t - a) / d) ** 2))

    if girl:
        h, w = [
            np.interp(t, [p[0] for p in frase], [p[j] for p in frase]) for j in (1, 2)
        ]
        blink = pulse(56.39, 0.063) + pulse(57.56, 0.049)
        lift = pulse(57.05, 0.25) + 0.8 * pulse(58.25, 0.21)
        gaze = -0.061 * E(55.61, 56.04)
        smile = 0.36 + 0.64 * E(56.52, 56.91)
    else:
        shock = pulse(59.28, 0.18)
        smile = E(59.52, 60.19)
        blink = pulse(59.61, 0.079)
        lift = shock
        gaze = 0.059 - 0.07 * E(59.43, 59.71)
        h = 0.031 + 0.134 * shock + 0.075 * smile
        w = 0.29 - 0.092 * shock + 0.19 * smile
    for i in [-1, 1]:
        lid = max(0.034, 1 - blink)
        x = i * 0.322 + gaze
        if lid > 0.14:
            B(i * 0.34, -0.045, 0.622, 0.388, 0.403 * lid, 0.139, "fffaff", 1)
            B(x, -0.043, 0.681, 0.22, 0.3 * lid, 0.109, "211029", 1)
            B(
                x - 0.037,
                -0.043 + 0.071 * lid,
                0.734,
                0.069,
                0.077 * lid,
                0.025,
                "ffffff",
                1,
            )
        else:
            B(i * 0.34, -0.045, 0.633, 0.36, 0.038, 0.037, "170f2b", 1)
        box(
            0,
            0,
            0,
            0.375,
            0.061,
            0.065,
            "250e24",
            g=G
            @ M(
                i * 0.34,
                0.19 + lift * (0.081 if i == -1 else 0.03),
                0.717,
                a=i * (0.068 - 0.22 * lift - 0.2 * smile),
            ),
        )
        B(i * 0.51, -0.243, 0.617, 0.181, 0.045 + 0.045 * smile, 0.017, "ff735f")
    # Secciones de la boca sobre el rostro 3D. Las comisuras se elevan al sonreír.
    for j in range(-16, 17):
        u = j / 16.5
        x = w * u * 0.5
        y = -0.333 - 0.35 * h + 0.067 * smile * u * u
        d = h * (1 - u * u) ** 0.54
        B(x, y, 0.628, w / 32, d + 0.008, 0.028, "2c0d24")
        if h > 0.082 and abs(u) < 0.79:
            B(x, y + 0.318 * d, 0.647, w / 32, 0.229 * d, 0.012, "fff6ec")
        if h > 0.127 and abs(u) < 0.63:
            B(x, y - 0.322 * d, 0.647, w / 32, 0.25 * d, 0.013, "ff5a73")
