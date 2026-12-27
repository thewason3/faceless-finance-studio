"""Tres nuevas composiciones horizontales en los mapas del corto."""

import os

os.environ.update(AURA_WIDTH="1920", ALTO="1080")
from accion import *

world(road, 0.61)
for k in range(8):
    guard(M((k - 3.5) * 1.82, 0, -4.38, s=0.82), k)
h = horse(M(0, 0, 0.5, b=-0.72), 0.16)
actor(
    0,
    0.41,
    0,
    0.55,
    g=h,
    y=1.12,
    sz=0.86,
    sit=True,
    lean=0.12,
    mood=-1,
    arms=(-0.91, -0.91),
    yaw=0.49,
)
actor(
    1,
    0.64,
    0,
    -0.73,
    g=h,
    y=1.2,
    sz=0.843,
    sit=True,
    lean=-0.065,
    mood=1,
    arms=(-2.45, -0.9),
    yaw=0.59,
)
S.cam((-0.38, 2.27, 6.4), (0, 2.43, 0), 1.99, 0.042)
Image.fromarray(S.draw(0.42)).save("fuga.jpg", quality=95)
world(lava, 10.32)
dragon(10.32, 0)
actor(0, 0.39, 0, -0.7, dist=0.3, fast=1)
S.cam((6.5, 2.16, 0.1), (0, 2.39, 2), 1.56, 0.065)
Image.fromarray(S.draw(10.32)).save("puente.jpg", quality=95)
world(court, 1)
actor(2, 0.59, -2, 0, -0.95, mood=-0.65, arms=(0.15, -1.15))
actor(0, 0.68, 2, 0, 0.92, mood=-1, tilt=0.12)
actor(1, 0.68, 0, -1.4, 0, mood=0.89, arms=(-1.1, -0.82))
coin(M(-0.53, 2.26, 1.14, s=1.19, b=0.33))
S.cam((0.61, 1.86, 5.98), (0, 2.25, 0), 2.04, -0.02)
Image.fromarray(S.draw(0.51)).save("trato.jpg", quality=95)
