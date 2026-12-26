"""Locomoción en unidades del escenario. Y arriba. Rumbo de +X hacia +Z."""

from dataclasses import dataclass
from math import sin, cos, pi, sqrt
import numpy as np

Y = np.array([0.0, 1.0, 0.0])
BONE = 0.83
HEEL = 0.16
TOE = 0.29


def smooth(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


@dataclass
class Leg:
    hip: np.ndarray
    knee: np.ndarray
    ankle: np.ndarray
    forward: np.ndarray
    up: np.ndarray
    side: np.ndarray
    fixed: bool

    def sole(self, x):
        return self.ankle + x * self.forward - 0.18 * self.up


@dataclass
class Pose:
    root: np.ndarray
    legs: list
    swing: float
    lean: float
    yaw: float


def pose(t, origin=(0, 0, 0), yaw=0, step=1.04, rise=0, cadence=2.12, jump=False):
    """Origen en la primera huella o en el centro del salto. Tiempo en segundos."""
    F = np.array([cos(yaw), 0, sin(yaw)])
    S = np.cross(F, Y)
    O = np.asarray(origin)
    p = t * cadence
    if jump:
        # 0.32 s de preparación, trayectoria balística y amortiguación
        u = min(0.84, max(0, t - 0.32))
        lift = 4.905 * u * (0.84 - u)
        crouch = 0.49 * (smooth(t / 0.21) - smooth((t - 0.21) / 0.11)) + 0.56 * (
            smooth((t - 1.16) / 0.14) - smooth((t - 1.30) / 0.38)
        )
        tuck = sin(pi * u / 0.84) ** 2
        root = O + Y * (1.815 + lift - crouch) - F * 0.32 * crouch
        swing = 0
        lean = 28 * crouch
    else:
        axis = F * step + Y * rise
        root = (
            O
            + axis * (p - 0.5)
            + S * 0.065 * sin(pi * p)
            + Y * (1.77 - 0.065 * cos(2 * pi * (p - 0.06)))
        )
        swing = sin(pi * (p + 0.42))
        lean = 4 + 14 * rise + 1.25 * cos(2 * pi * p)
    feet = []
    for i, sign in enumerate([1, -1]):
        side = 0.192 * sign
        if jump:
            ground = (
                O
                + S * side
                + F * (sign * 0.08 + 0.19 * tuck)
                + Y * (lift + (0.35 + 0.11 * sign) * tuck)
            )
            angle = -0.43 * tuck
            fixed = lift == 0
        else:
            phase = (p - i) % 2
            v = max(0, (phase - 1.14) / 0.86)
            fixed = phase <= 1.14
            # Mantener el apoyo en coordenadas de mundo durante el doble apoyo.
            ground = O + axis * round(p - phase) + S * side
            if rise:
                ground = (
                    ground
                    + 2 * step * F * smooth((v - 0.19) / 0.81)
                    + Y
                    * (
                        rise * (smooth(v / 0.26) + smooth((v - 0.23) / 0.34))
                        + 0.20 * sin(pi * v) ** 2
                    )
                )
            else:
                ground = (
                    ground + 2 * step * F * smooth(v) + Y * 0.195 * sin(pi * v) ** 2
                )
            angle = (
                0.16 * (1 - smooth(phase / 0.16))
                - 0.40 * smooth((phase - 0.92) / 0.22)
                + 0.56 * smooth(v / 0.8)
            )
        f = F * cos(0.075) + sign * S * sin(0.075)
        lateral = np.cross(f, Y)
        front = f * cos(angle) + Y * sin(angle)
        up = Y * cos(angle) - f * sin(angle)
        pivot = -HEEL if angle > 0 else TOE
        ankle = ground + pivot * (f - front) + 0.18 * up
        feet.append((ankle, front, up, lateral, fixed))
    # Limitar la altura de pelvis antes de resolver ambas rodillas.
    offsets = [
        S * 0.176 * sign + F * (0 if jump else sign * 0.06 * swing) for sign in (1, -1)
    ]
    for off, (a, *_) in zip(offsets, feet):
        delta = root + off - a
        reach = (2 * BONE - 0.008) ** 2 - delta[0] ** 2 - delta[2] ** 2
        if reach < 0:
            raise ValueError("Zancada fuera del alcance")
        root = root - Y * max(0, delta[1] - sqrt(reach))
    legs = []
    for off, foot in zip(offsets, feet):
        hip = root + off
        d = foot[0] - hip
        pole = F - d * (d @ F) / (d @ d)
        knee = hip + d * 0.5 + pole / np.linalg.norm(pole) * sqrt(BONE**2 - d @ d / 4)
        legs.append(Leg(hip, knee, *foot))
    return Pose(root, legs, swing, lean, yaw)
