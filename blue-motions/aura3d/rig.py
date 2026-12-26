"""Banco de movimiento de Aura. El tamaño de salida sigue al motor."""

from math import cos, sin
import numpy as np
import film as g
from motor import S, B, W, H
import skia as k
from pantalon import panels, zapato


def axes(origin, x, y, z):
    m = np.eye(4)
    m[:3, :3] = np.column_stack([x, y, z])
    m[:3, 3] = origin
    return m


def lower(p):
    for leg in p.legs:
        a = leg.ankle
        m = axes(a, leg.forward, leg.up, leg.side)

        # Secciones de la zapatilla, con suela plana y empeine redondeado.
        def piece(x, y, l, h, w, c, shape="cube", angle=0):
            B(x, y, 0, l, h, w, c, m, shape=shape, a=angle)

        if "shoe0" not in S.cache:
            for i, vertices in enumerate(zapato()):
                S.cache["shoe" + str(i)] = len(S.meshes)
                S.meshes.append(S._make_vao(vertices.astype("f4").reshape(-1, 6)))
        for i, c in enumerate(["172349", "fffaf2", "1355bf", "172349"]):
            piece(0, 0, 1, 1, 1, c, "shoe" + str(i))
        for i in range(3):
            piece(
                0.042 + i * 0.048,
                0.103 - i * 0.030,
                0.021,
                0.024,
                0.161,
                "ffffff",
                angle=-0.46,
            )
        for j in (-1, 1):
            B(0.009, 0.012, 0.114 * j, 0.155, 0.033, 0.025, "ffbf23", m, a=0.31)

    for i, (verts, color) in enumerate(
        zip(panels(p), ["252f57", "1865d1", "f7f7ff", "15203e"])
    ):
        key = "fabric" + str(i)
        if key not in S.cache:
            S.cache[key] = len(S.meshes)
            vbo = S.ctx.buffer(reserve=verts.nbytes, dynamic=True)
            S.extra[key] = vbo
            inst = S.ctx.buffer(reserve=88)
            vao = S.ctx.vertex_array(
                S.prog,
                [
                    (vbo, "3f 3f", "pos", "nor"),
                    (inst, "16f 3f 3f /i", "model", "col", "matp"),
                ],
            )
            S.meshes.append((inst, vao))
        S.extra[key].write(verts)
        S.box(0, 0, 0, 1, 1, 1, color, S.cache[key], rough=1)


def upper(p, t, who="B", spread=0):
    vp = np.frombuffer(S.prog["vp"].read(), np.float32).reshape(4, 4).T
    q = vp @ np.r_[p.root, 1]
    x, y = np.array([270, 480]) + np.array([270, -480]) * q[:2] / q[3]
    scale = 480 * np.linalg.norm(vp[1, :3]) / q[3] / 156
    lateral = vp[0, :3] @ [cos(p.yaw), 0, sin(p.yaw)] / np.linalg.norm(vp[0, :3])
    angle = p.lean * lateral
    g.t = t
    g.shot = -1
    g.frac = 0
    g.go(x, y, scale, angle)
    arm = -24 * p.swing

    g.actor(
        who,
        0,
        -277,
        legs=None,
        arms=(-12 + arm - spread, 13 - arm + spread),
        el=(-18, 15),
        look=lateral * 0.8,
        tilt=-angle * 0.6,
        shut=max(0, 1 - abs(t % 2.7 - 1.63) * 14),
    )
    g.end()


def render(p, t, who="B", spread=0):
    lower(p)
    visible = [len(r) for r in S.objs]
    # Volúmenes para la sombra del torso y la cabeza dibujados por Skia.
    x, y, z = p.root
    B(x, y + 0.70, z, 0.89, 1.71, 0.56, "303966", shape="round")
    B(x, y + 1.76, z, 1.13, 1.19, 1.08, "303966", shape="round")
    raw = S.draw(t, visible)
    surface = k.Surface(W, H)
    g.C = surface.getCanvas()
    g.C.scale(W / 540, W / 540)
    bg = k.Image.fromarray(
        np.dstack([raw, np.full((H, W), 255, np.uint8)]),
        colorType=k.ColorType.kRGBA_8888_ColorType,
    )
    g.C.drawImageRect(bg, k.Rect.MakeWH(540, 960))
    upper(p, t, who, spread)
    return surface.makeImageSnapshot().toarray(
        colorType=k.ColorType.kRGB_888x_ColorType
    )[:, :, :3]
