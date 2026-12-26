"""Pruebas sin GPU para las medidas de la demostración."""

import unittest
from math import pi
import numpy as np
from marcha import pose, HEEL, TOE, BONE


class Movimiento(unittest.TestCase):
    def test_contactos(self):
        for rise, step in [(0, 1.04), (0.33, 0.66)]:
            for yaw in [0, pi / 2, 0.73]:
                front = np.array([np.cos(yaw), 0, np.sin(yaw)])
                for t in np.arange(0, 2, 0.005):
                    p = pose(t, -0.04 * front, yaw, step, rise, cadence=1)
                    for i, leg in enumerate(p.legs):
                        phase = (t - i) % 2
                        for d in np.linspace(-HEEL, TOE, 13):
                            a = leg.sole(d)
                            floor = rise * np.floor((front @ a + 0.369) / step)
                            self.assertGreaterEqual(a[1] + 1e-8, floor)
                        if leg.fixed:
                            pivot = (
                                -HEEL if phase < 0.16 else TOE if phase > 0.92 else 0
                            )
                            contact = leg.sole(pivot)
                            self.assertAlmostEqual(contact[1], round(t - phase) * rise)
                            nominal = pose(
                                round(t - phase) + 0.5,
                                -0.04 * front,
                                yaw,
                                step,
                                rise,
                                cadence=1,
                            )
                            self.assertLess(
                                np.linalg.norm(contact - nominal.legs[i].sole(pivot)),
                                1e-8,
                            )

    def test_salto(self):
        for t in np.arange(0, 2, 0.005):
            for leg in pose(t, jump=True).legs:
                for a, b in [(leg.hip, leg.knee), (leg.knee, leg.ankle)]:
                    self.assertAlmostEqual(np.linalg.norm(a - b), BONE)
                h = min(leg.sole(x)[1] for x in [-HEEL, TOE])
                self.assertGreaterEqual(h, -1e-8)
                if t <= 0.32 or t >= 1.16:
                    self.assertAlmostEqual(h, 0)


if __name__ == "__main__":
    unittest.main()
