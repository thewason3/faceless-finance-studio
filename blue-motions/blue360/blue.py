from accion import *
from motor import S, B, M
from rig import lower, axes
from pantalon import unit
from math import exp

skin = "dddafa"
ink = "1c1733"
navy = "142051"
gold = "ffb50c"
red = "e9113a"
blue = "1253eb"
white = "fff9ef"
S.objs.extend([[] for i in range(14)])


def mesh(key, grid, animate=False):
    if key not in S.cache or animate:
        norms = unit(
            np.cross(
                np.gradient(grid, axis=0),
                np.roll(grid, -1, axis=1) - np.roll(grid, 1, axis=1),
            )
        )
        q = np.concatenate([grid, norms], axis=-1)
        b = np.roll(q, -1, axis=1)
        verts = (
            np.stack([q[:-1], q[1:], b[1:], q[:-1], b[1:], b[:-1]], axis=2)
            .astype("f4")
            .reshape(-1, 6)
        )
        if key not in S.cache:
            S.cache[key] = len(S.meshes)
            if not animate:
                S.meshes.append(S._make_vao(verts))
                return
            vbo = S.ctx.buffer(reserve=verts.nbytes, dynamic=True)
            S.extra[key] = vbo
            inst = S.ctx.buffer(reserve=88)
            S.meshes.append(
                (
                    inst,
                    S.ctx.vertex_array(
                        S.prog,
                        [
                            (vbo, "3f 3f", "pos", "nor"),
                            (inst, "16f 3f 3f /i", "model", "col", "matp"),
                        ],
                    ),
                )
            )
        S.extra[key].write(verts)


def lathe(name, rows, n=48):
    a = 2 * pi * np.arange(n) / n
    mesh(
        name,
        np.array(
            [
                np.stack([rx * np.cos(a), y + 0 * a, rz * np.sin(a)], 1)
                for y, rx, rz in rows
            ]
        ),
    )


lathe(
    "smooth",
    [
        (0.5 * sin(v), 0.5 * cos(v), 0.5 * cos(v))
        for v in np.linspace(-pi / 2, pi / 2, 32)
    ],
)
lathe(
    "vest",
    [
        (-0.095, 0.21, 0.31),
        (-0.082, 0.285, 0.39),
        (0.08, 0.283, 0.396),
        (0.3, 0.248, 0.352),
        (0.55, 0.286, 0.394),
        (0.79, 0.308, 0.461),
        (0.945, 0.275, 0.46),
        (1.014, 0.21, 0.34),
        (1.04, 0.134, 0.19),
    ],
)
lathe(
    "cap",
    [
        (0, 0.643, 0.659),
        (0.04, 0.664, 0.685),
        (0.2, 0.64, 0.666),
        (0.32, 0.57, 0.595),
        (0.405, 0.45, 0.477),
        (0.48, 0.30, 0.32),
        (0.515, 0.1, 0.106),
        (0.522, 0.001, 0.001),
    ],
)
lathe("halo", [(-0.038, 0.637, 0.676), (0, 0.667, 0.686), (0.047, 0.653, 0.683)])


def oval(g, x, y, z, w, h, d, c, **kw):
    B(x, y, z, w, h, d, c, g, shape="smooth", **kw)


def rod(g, start, stop, r, c):
    a, b = np.array(start), np.array(stop)
    axis = unit(b - a)
    side = unit(np.cross(axis, Y if abs(axis @ Y) < 0.9 else X))
    m = g @ axes((a + b) / 2, side, np.cross(axis, side), axis)
    B(0, 0, 0, r, r, np.linalg.norm(a - b) + 0.004, c, m, shape="tube")


def wing(g):
    for i in range(3):
        B(
            0,
            0.064 - i * 0.062,
            -0.034 * i,
            0.027,
            0.046,
            0.24 - 0.055 * i,
            white,
            g,
            r=-0.14,
        )
    B(0.001, -0.021, 0.005, 0.028, 0.203, 0.045, white, g, r=-0.63)


def face(g, t, squat, kick):
    oval(g, 0, 0, 0, 1.24, 1.245, 1.29, skin)
    oval(g, -0.21, 0.026, 0, 0.96, 1.21, 1.278, ink)
    blink = max(exp(-(((t - c) / 0.05) ** 2)) for c in [0.68, 3.91, 5.34, 6.84, 7.67])
    for s in [-1, 1]:
        oval(g, 0, -0.045, 0.621 * s, 0.234, 0.309, 0.149, skin)
        oval(g, 0.05, -0.044, 0.678 * s, 0.116, 0.158, 0.045, "cc9cae")
        eye = g @ M(0.568, 0.012, 0.235 * s, b=s * 0.365)
        oval(eye, 0.004, 0, 0, 0.093, 0.245 * (1 - 0.91 * blink), 0.151, ink)
        if blink < 0.73:
            oval(eye, 0.043, -0.03, 0.003, 0.025, 0.109 * (1 - blink), 0.107, "304d87")
            oval(eye, 0.053, 0.048, -0.024, 0.022, 0.059, 0.053, white)
            oval(eye, 0.054, -0.04, 0.022, 0.023, 0.024, 0.023, "4adaff")
        oval(
            eye,
            -0.013,
            0.199 - 0.028 * kick,
            0,
            0.049,
            0.043,
            0.19,
            ink,
            r=-s * (0.15 + 0.34 * kick),
        )
        oval(g, 0.486, -0.115, 0.368 * s, 0.033, 0.053, 0.112, "f6aec2", b=s * 0.64)
        oval(g, 0.017, 0.235, 0.599 * s, 0.36, 0.42, 0.094, ink, b=s * 0.29)
    # Sonrisa y apertura al esfuerzo
    breath = 0.014 + 0.095 * kick + 0.045 * squat
    curve = []
    for z in np.linspace(-0.137, 0.137, 35):
        f = sqrt(max(0.001, 1 - (z / 0.137) ** 2))
        d = np.arange(16) * pi / 8
        curve.append(
            np.stack(
                [
                    0.575 - 0.59 * z * z + 0.017 * f * np.cos(d),
                    -0.225 + 2 * z * z + (0.008 + 0.52 * breath) * f * np.sin(d),
                    z + 0 * d,
                ],
                1,
            )
        )
    mesh("smile", np.array(curve)[::-1], True)
    B(0, 0, 0, 1, 1, 1, ink, g, shape="smile")
    if breath > 0.055:
        oval(g, 0.591, -0.24, 0, 0.012, breath * 0.31, 0.106, "ff657f")
    hat = g @ M(-0.066, 0.282, 0, a=0.057, b=-0.19)
    B(0, 0, 0, 1, 1, 1, red, hat, shape="cap", k=3)
    B(0, 0, 0, 1, 1, 1, "b41239", hat, shape="halo")
    oval(hat, -0.686, -0.034, 0, 0.923, 0.087, 1.196, "811330", a=0.078)
    oval(hat, -0.687, -0.001, 0, 0.93, 0.096, 1.2, red, a=0.078)
    oval(hat, 0, 0.525, 0, 0.12, 0.079, 0.12, "b61235")
    oval(hat, 0.641, 0.106, 0, 0.072, 0.239, 0.456, ink)
    B(0.675, 0.049, 0, 0.034, 0.083, 0.536, white, hat)
    for i in range(-2, 3):
        oval(hat, 0.694, 0.049, i * 0.073, 0.021, 0.032, 0.032, "902449")
    for i in range(6):
        panel = hat @ M(b=i * pi / 3 + 0.52)
        oval(panel, 0.464, 0.401, 0, 0.041, 0.054, 0.044, "951332")
    wing(hat @ M(0.004, 0.176, 0.669, s=1.13, b=pi / 2))


def arm(shoulder, hand, sign, reach):
    d = hand - shoulder
    if np.linalg.norm(d) > 1.33:
        hand = shoulder + unit(d) * 1.33
    e = joint(shoulder, hand, -X + 0.53 * sign * Z, 0.67)
    a, b = unit(e - shoulder), unit(hand - e)
    pole = unit(np.cross(a, b))
    theta = np.arange(24) * pi / 12

    def ring(p, v, r):
        return p + r * (
            np.cos(theta[:, None]) * pole + np.sin(theta[:, None]) * np.cross(pole, v)
        )

    rows = [
        ring(shoulder + a * d, a, w)
        for d, w in [
            (-0.161, 0.01),
            (-0.131, 0.102),
            (-0.058, 0.154),
            (0.054, 0.168),
            (0.23, 0.152),
            (0.36, 0.157),
            (0.47, 0.132),
        ]
    ]
    first = rows[-1]
    end = ring(e + 0.18 * b, b, 0.125)
    for u in np.linspace(0.1, 1, 10):
        rows.append(
            first * (1 - u) ** 2
            + 2 * ring(e, unit(a + b), 0.123) * u * (1 - u)
            + end * u * u
        )
    rows.extend(
        ring(e + b * d, b, w) for d, w in [(0.34, 0.116), (0.51, 0.088), (0.64, 0.08)]
    )
    key = "arm" + str(sign)
    mesh(key, np.array(rows), True)
    B(0, 0, 0, 1, 1, 1, skin, shape=key)
    for l, r, c in [
        (0.477, 0.176, navy),
        (0.527, 0.188, "3befff"),
        (0.567, 0.177, navy),
    ]:
        rod(np.eye(4), e + b * (l - 0.024), e + b * (l + 0.024), r, c)
    palm = unit(mix(Z * sign, sign * Z + 0.32 * X, reach))
    tangent = unit(np.cross(palm, b))
    m = axes(hand, tangent, b, np.cross(tangent, b))
    oval(m, 0, 0, 0, 0.249, 0.278, 0.172, skin)
    for n in range(4):
        oval(
            m,
            (n - 1.5) * 0.054,
            0.105,
            0,
            0.067,
            0.135 - 0.016 * abs(n - 1),
            0.12,
            skin,
        )
    oval(m, 0.107, 0.007, -0.045 * sign, 0.111, 0.157, 0.088, skin, a=0.49)
    return hand


def blue_model(t):
    p, squat, kick, follow = action(t)
    lower(p)
    chest = M(*p.root, a=-p.lean, b=-0.121 * p.swing + 0.22 * kick - 0.47 * follow)
    B(0, 0, 0, 1, 1, 1, blue, chest, shape="vest", k=3)
    for y, c in [(-0.037, navy), (0.016, gold)]:
        B(0, y, 0, 0.63, 0.86, 0.066, c, chest, r=pi / 2, shape="tube")
    oval(chest, 0, 1.11, 0, 0.37, 0.56, 0.372, skin)
    oval(chest, -0.253, 0.956, 0, 0.553, 0.573, 0.917, "f59408", a=-0.46)
    for s in [-1, 1]:
        oval(
            chest,
            0.051,
            0.989,
            0.232 * s,
            0.598,
            0.259,
            0.445,
            gold,
            a=-0.37,
            r=0.13 * s,
        )
        oval(chest, 0.296, 0.922, 0.126 * s, 0.17, 0.188, 0.426, gold, r=-0.47 * s)
        rod(
            chest,
            (0.31, 0.915, 0.091 * s),
            (0.314, 0.53, 0.12 * s + 0.021 * sin(t * 9)),
            0.036,
            white,
        )
        B(0.317, 0.503, 0.12 * s + 0.021 * sin(t * 9), 0.045, 0.084, 0.044, navy, chest)
        rod(chest, (0.28, 0.236, 0.124 * s), (0.20, 0.364, 0.263 * s), 0.022, navy)
    wing(chest @ M(0.27, 0.732, 0.224, b=0.31))
    wing(chest @ M(-0.303, 0.605, 0, s=1.88, b=pi))
    for s in [-1, 1]:
        shoulder = (chest @ np.array([0, 0.859, 0.461 * s, 1]))[:3]
        reach = blend(t, 4.19, 4.95) - blend(t, 6.03, 6.33)
        hand = shoulder + np.array(
            [
                0.196 - 0.63 * s * p.swing + 0.39 * kick * s,
                -1.28 + 0.24 * abs(p.swing) + kick * 0.82,
                0.105 * s + 0.91 * kick * s,
            ]
        )
        arm(shoulder, mix(hand, ball(t) + Z * s * (R + 0.061), reach), s, reach)
    head = chest @ M(
        0.055,
        1.697,
        0,
        a=0.43 * squat - 0.18 * kick,
        b=0.24 * sin(t * 2.5) - 0.27 * kick,
        r=0.054 * sin(5 * t),
    )
    face(head, t, squat, kick)
    return p
