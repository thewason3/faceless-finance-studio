"""Banco de movimiento de Aura. El tamaño de salida sigue al motor."""

from math import cos, sin
import numpy as np
import film as g
from motor import S, B, W, H
import skia as k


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

        piece(0.065, -0.146, 0.45, 0.068, 0.246, "172349")
        piece(0.065, -0.108, 0.444, 0.068, 0.247, "fffaf2")
        piece(0.065, -0.061, 0.462, 0.197, 0.25, "fffaf2", "round")
        piece(0.005, 0.008, 0.355, 0.221, 0.249, "1355bf", "round")
        piece(-0.064, 0.02, 0.192, 0.117, 0.221, "172349")
        for i in range(3):
            piece(
                0.042 + i * 0.048,
                0.107 - i * 0.023,
                0.021,
                0.024,
                0.161,
                "ffffff",
                angle=-0.46,
            )
        for j in (-1, 1):
            B(0.009, 0.012, 0.114 * j, 0.155, 0.033, 0.025, "ffbf23", m, a=0.31)
        for i, (top, bot) in enumerate([(leg.hip, leg.knee), (leg.knee, a)]):
            y = (top - bot) / np.linalg.norm(top - bot)
            x = np.cross(y, leg.side)
            x /= np.linalg.norm(x)
            frame = axes(bot, x, y, np.cross(x, y))
            width = 0.38 if not i else 0.29
            B(
                0,
                0.43,
                0,
                width,
                1.09,
                width * 0.92,
                "303966" if not i else "202a50",
                frame,
                shape="round",
            )
            B(
                0,
                0.06,
                0,
                width * 0.71,
                0.29,
                width * 0.68,
                "222c50" if not i else "fafaff",
                frame,
                shape="round",
            )
            if i:
                B(0, 0.153, 0, 0.223, 0.045, 0.214, "1366ea", frame, shape="round")
            else:
                B(0, 0.72, 0, 0.365, 0.47, 0.33, "303966", frame, shape="round")
    B(*p.root, 0.68, 0.45, 0.52, "303966", shape="round")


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
