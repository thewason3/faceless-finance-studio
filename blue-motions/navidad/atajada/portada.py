"""Plano vertical independiente, frente a la portería."""

import film as f
from math import pi
from pathlib import Path
import sys


def promo(_):
    f.t = 20.6
    f.s.clear()
    f.s.objs.extend([[], []])
    f.s.prog["magic"].value = (1.7, 2.1, -7.43)
    f.s.set_sky((0.43, 0.271, 0.63), (0.012, 0.026, 0.117), (0.23, 0.21, 0.56))
    f.stadium()
    f.kid(f.M(0.36, 0, -8.64, 0.81, a=-0.14, b=0.24), -0.68, -1.69)
    f.ball((-0.51, 1.46, -7.52), 2.76, 0.524)
    f.cam((-0.38, 1.97, -4.07), (0.15, 2.36, -8.32), 1.72, -0.13)
    f.B(0, 0, 0, 195, 195, 195, (-1, 1, 1))
    return f.s.frame()


f.shot = promo
sys.argv.append("clean")
f.finish(0).save(
    "/tmp/portada.jpg" if f.check else Path(__file__).with_name("portada.png")
)
