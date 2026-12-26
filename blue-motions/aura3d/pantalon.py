"""Perneras deformables. Cada fila es una sección cerrada de tela."""

import numpy as np

N = 40
theta = np.arange(N) * 2 * np.pi / N


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def tela(leg, sign):
    # La bisectriz conserva el ancho de la rodilla al flexionar.
    h, k, a = leg.hip, leg.knee, leg.ankle
    d, e = unit(k - h), unit(a - k)
    f = unit(np.cross(leg.side, d))
    g = unit(np.cross(leg.side, e))
    y = np.array([0.0, 1.0, 0.0])

    def ring(center, front, r, w):
        side = unit(leg.side - unit(front) * (unit(front) @ leg.side))
        return (
            center
            + r * np.cos(theta[:, None]) * front
            + w * np.sin(theta[:, None]) * side * sign
        )

    top = unit(np.cross(leg.side, -y))
    rows = [
        ring(h + 0.095 * y, top, 0.222, 0.192),
        ring(h, top, 0.223, 0.19),
        ring(h + 0.155 * d, unit(top + f), 0.216, 0.185),
        ring(h + 0.33 * d, f, 0.201, 0.176),
    ]
    # Bézier por generatriz. La curva exterior se alarga y el interior se pliega.
    start = ring(k - 0.29 * d, f, 0.18, 0.16)
    end = ring(k + 0.29 * e, g, 0.152, 0.143)
    mid = ring(k, (f + g) / (1 + f @ g), 0.16, 0.15)
    for t in np.linspace(0, 1, 15):
        rows.append((1 - t) ** 2 * start + 2 * t * (1 - t) * mid + t * t * end)
    for distance, r, w in [
        (0.42, 0.153, 0.139),
        (0.31, 0.144, 0.133),
        (0.20, 0.128, 0.12),
        (0.163, 0.133, 0.123),
        (0.146, 0.119, 0.114),
        (0.075, 0.115, 0.11),
        (0.066, 0.101, 0.097),
        (0.0, 0.095, 0.091),
    ]:
        rows.append(ring(a - distance * e, g, r, w))
    return np.array(rows)


def panels(p):
    pairs = []
    for leg, sign in zip(p.legs, (1, -1)):
        pos = tela(leg, sign)
        n = unit(
            np.cross(
                np.gradient(pos, axis=0),
                np.roll(pos, -1, axis=1) - np.roll(pos, 1, axis=1),
            )
        ) * (-sign)
        grid = np.concatenate([pos, n], axis=-1)
        # Triángulos vecinos comparten posiciones y normales, incluso en las franjas.
        b = np.roll(grid, -1, axis=1)
        faces = np.stack([grid[:-1], grid[1:], b[1:], grid[:-1], b[1:], b[:-1]], axis=2)
        if sign == 1:
            faces = faces[:, :, ::-1]
        rows, cols = np.indices(faces.shape[:2])
        mat = np.zeros(rows.shape, int)
        mat[(cols == 9) | (cols == 10)] = 1
        mat[(cols == 8) & (rows < 10)] = 2
        mat[rows >= 22] = 3
        mat[rows >= 24] = 2
        pairs.append([faces[mat == idx].reshape(-1, 6) for idx in range(4)])
    return [np.vstack(parts).astype("f4") for parts in zip(*pairs)]


def zapato():
    # Perfil longitudinal, altura y anchura variable de la suela y el empeine.
    rings = []
    x, z = np.cos(theta), np.sin(theta)
    for y, back, tip, w in [
        (-0.18, -0.14, 0.262, 0.105),
        (-0.173, -0.156, 0.283, 0.121),
        (-0.144, -0.16, 0.29, 0.128),
        (-0.096, -0.16, 0.29, 0.128),
        (-0.08, -0.155, 0.286, 0.124),
        (-0.053, -0.148, 0.275, 0.12),
        (-0.032, -0.145, 0.25, 0.118),
        (-0.015, -0.144, 0.19, 0.114),
        (0.025, -0.144, 0.153, 0.111),
        (0.082, -0.139, 0.085, 0.108),
        (0.096, -0.137, 0.078, 0.106),
        (0.096, -0.052, -0.013, 0.025),
    ]:
        u = np.sign(x) * np.abs(x) ** 0.56
        v = np.sign(z) * np.abs(z) ** 0.65
        rings.append(
            np.column_stack(
                [
                    (tip + back) / 2 + u * (tip - back) / 2,
                    np.full(N, y),
                    w * v * (1 + 0.06 * u),
                ]
            )
        )
    xyz = np.array(rings)
    normal = unit(
        np.cross(
            np.gradient(xyz, axis=0), np.roll(xyz, -1, axis=1) - np.roll(xyz, 1, axis=1)
        )
    )
    grid = np.concatenate([xyz, normal], axis=-1)
    b = np.roll(grid, -1, axis=1)
    faces = np.stack([grid[:-1], grid[1:], b[1:], grid[:-1], b[1:], b[:-1]], axis=2)
    bottom = np.stack(
        [np.tile([0.06, -0.18, 0.0, 0.0, -1.0, 0.0], (N, 1)), grid[0], b[0]], axis=1
    )
    return (
        np.vstack([faces[:2].reshape(-1, 6), bottom.reshape(-1, 6)]),
        faces[2:7],
        faces[7:9],
        faces[9:],
    )
