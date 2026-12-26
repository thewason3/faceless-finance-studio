"""Coordenadas mundiales. +X avance, +Y altura, +Z lado derecho."""

import numpy as np
from math import exp, pi, sin, cos, sqrt
from marcha import Leg, Pose, smooth
from scipy.interpolate import PchipInterpolator

X, Y, Z = np.eye(3)
R = 0.341
H = 1.16
KICK = 6.8


def blend(t, a, b):
    return smooth((t - a) / (b - a))


def mix(a, b, w):
    return a + (b - a) * w


def joint(a, b, pole, length):
    d = b - a
    n = pole - d * (pole @ d) / (d @ d)
    return (a + b) / 2 + n / np.linalg.norm(n) * sqrt(max(0, length**2 - d @ d / 4))


def at(n):
    return X * (0.82 * (min(n, 10) - 4) - 0.04 * max(0, n - 10)) + Y * (
        0.29 * min(4, max(0, n - 4))
    )


strike = PchipInterpolator(
    [5.96, 6.22, 6.47, 6.64, KICK, 6.99, 7.26, 7.65],
    [
        [0, 0.18, 0],
        [-0.49, 0.39, -0.55],
        [-0.99, 0.84, -1.08],
        [-0.61, 0.44, -0.75],
        [0.86, 0.77, 0.24],
        [1.33, 1.48, 0.69],
        [0.89, 0.83, 0.22],
        [0.19, 0.18, 0],
    ],
)


def action(t):
    p = min(11, t * 2.65)
    w = 1 - blend(p, 9.8, 11)
    squat = blend(t, 4.16, 4.89) - blend(t, 5, 5.73)
    kick = blend(t, 5.85, 6.56) - blend(t, 7.12, 7.76)
    follow = blend(t, 6.52, 6.99) - blend(t, 7, 7.59)
    swing = sin(pi * (p + 0.41)) * w
    root = mix(at(int(p)), at(int(p) - 1), 0.5) + (p % 1) * 0.82 * X
    root[1] = np.clip((p - 0.5 - 4) * 0.29, 0, H)
    root[0] = mix(root[0], 4.9, blend(p, 9.98, 11))
    root += (
        Y * (1.793 - 0.057 * cos(2 * pi * p) * w - 0.81 * squat - 0.126 * kick)
        + Z * (0.059 * sin(pi * p) * w - 0.15 * kick)
        - X * (0.33 * squat - 0.088 * follow)
    )
    feet = []
    for i, sg in enumerate([1, -1]):
        phase = (p - i) % 2
        n = round(p - phase)
        v = max(0, (phase - 1.12) / 0.88)
        start, mid, last = [at(n + j) for j in range(3)]
        stair = last[1] > start[1]
        dist = last - start
        h = (mid[1] - start[1]) * smooth(v / 0.28) + (last[1] - mid[1]) * smooth(
            (v - 0.23) / 0.35
        )
        base = (
            start
            + dist[0] * X * smooth((v - 0.16) / 0.84 if stair else v)
            + Y * (h + 0.19 * sin(pi * v) ** 2)
            + Z * 0.211 * sg
        )
        angle = (
            0.135 * (1 - smooth(phase / 0.17))
            - 0.39 * smooth((phase - 0.92) / 0.2)
            + 0.525 * smooth(v / 0.8)
        )
        angle *= 1 - blend(p, 9.83, 10.99)
        fixed = v == 0
        if t > 5.96 and i == 0:
            dx, dy, angle = strike(min(t, 7.65))
            dy = max(dy, 0.18 * cos(angle) + max(0.16 * sin(angle), -0.29 * sin(angle)))
            a = at(10) + X * dx + Y * dy + Z * 0.211
            fixed = t >= 7.65
        front = X * cos(angle) + Y * sin(angle)
        up = Y * cos(angle) - X * sin(angle)
        if not (t > 5.96 and i == 0):
            a = base + (-0.16 if angle > 0 else 0.29) * (X - front) + 0.18 * up
        feet.append((a, front, up, Z, fixed))
    offsets = [sg * (Z * 0.174 + X * (0.052 * swing + 0.1 * follow)) for sg in [1, -1]]
    for off, (a, *_) in zip(offsets, feet):
        d = root + off - a
        root -= Y * max(0, d[1] - sqrt(1.65**2 - d[0] ** 2 - d[2] ** 2))
    legs = []
    for off, foot in zip(offsets, feet):
        hip = root + off
        legs.append(Leg(hip, joint(hip, foot[0], X, 0.83), *foot))
    return (
        Pose(root, legs, swing, 0.09 * w + 0.99 * squat - 0.21 * follow, 0),
        squat,
        kick,
        follow,
    )


PICK = X * 5.86 + Y * (H + R)
HELD = X * 5.79 + Y * (H + 2.19)


def impact():
    leg = action(KICK)[0].legs[0]
    return leg.ankle + 0.275 * leg.forward - 0.088 * leg.up + R * (X * 0.903 + Y * 0.43)


def ball(t):
    if t < 6.03:
        return mix(PICK, HELD, blend(t, 5, 5.73)) + Y * 0.05 * (
            blend(t, 5.73, 5.91) - blend(t, 5.91, 6.03)
        )
    if t < KICK:
        u = (t - 6.03) / 0.77
        return mix(HELD, impact(), u) + Y * 4.905 * 0.77**2 * u * (1 - u)
    u = t - KICK
    return (
        impact()
        + X * (13 * min(u, 0.96) + 0.67 * (1 - exp(-18 * max(0, u - 0.96))))
        + Y * (5.6 * u - 4.905 * u * u)
        + Z * 0.85 * u
    )
