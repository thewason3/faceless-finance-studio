"""Retrato en contrapicado con el paquete abierto y el meteorito."""

from pathlib import Path
import sys
import film as f


def promo(_):
    s = f.s
    f.t = 26.24
    s.clear()
    s.objs.extend([[], []])
    s.prog["magic"].value = (0.47, 1.3, 1.63)
    s.prog["vortex"].value = (0, 0, 0, 0)
    s.prog["clockT"].value = f.t
    s.set_sky((0.38, 0.119, 0.43), (0.026, 0.009, 0.112), (0.44, 0.17, 0.33))
    f.city(0)
    f.meteor(f.M(-1.14, 6.93, -5, 1.08, b=0.8, a=-0.32), 0.4)
    f.blue(f.M(0.15, 0.03, 0.11, b=0.12), -0.88, (-1.36, -1.41), pitch=-0.08)
    f.gift(f.M(-0.2, 0.25, 1.46, 1.21, a=0.124), f.red, 1.36)
    f.button(f.M(-0.16, 1.72, 1.61, 0.72, a=0.081, r=0.42), 0)
    f.burst((-0.16, 1.32, 1.35), 0.19, f.aqua, 31)
    f.cam((0.22, 1.68, 5.61), (-0.071, 2.9, 0), 1.53, -0.073)
    f.B(0, 0, 0, 190, 190, 190, (-1, 1, 1))
    return s.frame()


f.shot = promo
sys.argv.append("clean")
f.finish(0).save(
    "/tmp/cover.jpg" if f.check else Path(__file__).with_name("portada.png")
)
