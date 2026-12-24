"""Plano promocional independiente, creado con el mismo reparto."""

from pathlib import Path
import sys
import film as f
from math import pi


def promo(_):
    f.t = 5.98
    s = f.s
    s.clear()
    s.objs.append([])
    s.set_sky((0.97, 0.42, 0.23), (0.04, 0.13, 0.44), (0.22, 0.24, 0.5))
    s.prog["magic"].value = (1.48, 2.34, 1.8)
    f.home(True, 0.58)
    g = f.M(-0.18, 0, 1.28, b=-0.32, a=0.045)
    p = f.actor("agent", g, 0.93, 0.49, arms=(-0.32, -1.82), gaze=0.73)
    h = f.M(*p, a=-0.41)
    for j in range(16):
        f.B(0, 0.191, 0.09, 0.103, 0.099, 0.113, f.gold, g=h @ f.M(a=j * pi / 8))
    f.B(0, -0.53, 0.09, 0.144, 0.72, 0.137, f.gold, g=h)
    for i in range(2):
        f.B(0.095, -0.83 + i * 0.26, 0.09, 0.32, 0.134, 0.137, f.gold, g=h)
    f.B(-0.43, 1.89, 2.13, 1.46, 1.24, 0.06, "512630", g=f.M(a=-0.035))
    f.photo(f.M(-0.37, 1.89, 2.24, 0.88, a=-0.035), True)
    f.cam((0.41, 2.58, 5.38), (0.11, 2.73, 1.65), 1.51, -0.096)
    f.B(0, 0, 0, 195, 195, 195, (-1, 1, 1))
    return s.frame()


f.shot = promo
sys.argv.append("clean")
f.finish(0).save(
    "/tmp/cover.jpg" if f.check else Path(__file__).with_name("portada.png")
)
