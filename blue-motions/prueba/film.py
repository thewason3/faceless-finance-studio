"""Prueba de cámara continua. El mundo y el niño tienen relojes distintos."""

import random
import sys
from math import sin, cos, pi, exp
import cv2
import numpy as np
from PIL import Image
from sol import film as s
from reloj import stage

s.W, s.H = 720, 1280
s.f = s.c.simple_framebuffer((s.W, s.H))
s.f.use()
rng = random.Random(90)
rain = [
    (rng.uniform(-7, 7), rng.uniform(0, 12), rng.uniform(-10, 4)) for _ in range(720)
]


def ease(t, a, b):
    return 0.5 - 0.5 * cos(pi * min(1, max(0, (t - a) / (b - a))))


def frame(t):
    # La lluvia se frena durante 0,4 s y vuelve a caer al final del giro.
    u = min(t, 1.4) + max(0, t - 5)
    if t > 1.4:
        k = min(1, (t - 1.4) / 0.4)
        u += 0.4 * (k - k * k / 2)
    freeze = ease(t, 1.4, 1.8) - ease(t, 4.92, 5.12)
    s.t = u
    s.f.clear()
    s.objs = [[], []]
    s.p["t"].value = u
    s.p["day"].value = 0.71
    s.p["sun"].value = (-1.0, 3.0, -2.0)
    s.p["power"].value = 4 * ease(t, 1.1, 1.5)
    s.box(0, 0, 0, 500, 500, 500, (0, 0, -1))
    stage(u)
    for x, y, z in rain:
        h = (y - u * 13) % 12
        if abs(x) < 1.15 and z > -0.85 and h < 3.65:
            continue
        s.box(x, h, z, 0.018, 0.29 - 0.25 * freeze, 0.018, (0.41, -0.84, 1))
    # Sombra de contacto y giro de cabeza independientes del tiempo exterior.
    s.box(0.12, 0.018, 0.14, 1.98, 0.028, 1.25, "10152c", 1)
    s.t = t
    a = -0.68 + 1.57 * ease(t, 0.92, 4.91) - 0.68 * ease(t, 4.95, 6)
    run = sin(t * 10) * (1 - freeze)
    s.kid(
        s.M(0, 0.11 * abs(run), 0, b=-0.48 * a, r=0.11 * (1 - freeze)),
        run=run,
        sad=1,
        look=0.16 * freeze,
    )
    d = 6.75 - 2.3 * ease(t, 1.2, 4.75) + 2 * ease(t, 5, 6)
    shake = 0.065 * sin(t * 58) * exp(-abs(t - 1.36) * 6)
    s.cam(
        (d * sin(a), 1.32 + 0.8 * freeze, d * cos(a)),
        (0, 2.12 + 0.39 * freeze, 0),
        1.6,
        0.085 * sin(2 * t) + shake,
    )
    im = s.draw()
    glow = cv2.GaussianBlur(
        cv2.subtract(cv2.resize(im, (120, 214)), (145, 145, 145, 0)), (0, 0), 4
    )
    flash = exp(-(((t - 1.43) / 0.075) ** 2))
    return cv2.addWeighted(
        im, 1.04, cv2.resize(glow, (720, 1280)), 0.6, 145 * flash - 5
    )


if __name__ == "__main__":
    if "check" in sys.argv:
        Image.fromarray(
            np.hstack(
                [
                    cv2.resize(frame(t), (180, 320))
                    for t in (0.6, 1.6, 2.6, 3.6, 4.8, 5.6)
                ]
            )
        ).save("check.jpg", quality=93)
    else:
        for i in range(144):
            # Dos muestras temporales por fotograma, con geometría recalculada.
            sys.stdout.buffer.write(
                cv2.addWeighted(
                    frame(i / 24), 0.5, frame((i + 0.42) / 24), 0.5, 0
                ).tobytes()
            )
