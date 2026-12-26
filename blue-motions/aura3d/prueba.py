"""Banco de movimiento de Aura. El tamaño de salida sigue al motor."""

import sys
from math import cos, sin
import numpy as np
from PIL import Image
import film as g
from motor import S
from marcha import pose


from rig import render


def frame(t):
    if t < 3:
        p = pose(t, (-2.9, 0, 0))
        target = np.array([p.root[0], 1.93, 0])
        angle = 1.43 - 0.365 * t
        eye = target + np.array([6 * cos(angle), 0.26 + sin(t), 6 * sin(angle)])
        scene = "roof"
    elif t < 6:
        u = t - 3
        p = pose(u, (-0.04, 0, 0), step=0.66, rise=0.33, cadence=2.35)
        target = np.array([p.root[0] + 0.17, 1.87 + 0.33 * (u * 2.35 - 0.5), 0])
        eye = target + np.array([2.9 - u * 0.83, 1.55, 5.73])
        scene = "walk"
    else:
        u = t - 6
        p = pose(u, yaw=1.15, jump=True)
        target = np.array([0, 2.27, 0])
        eye = target + np.array([2.3 - u, 1.03, 6.85])
        scene = "roof"
    S.objs = [row.copy() for row in g.mundo.world[scene]]
    S.cam(eye, target, 1.88)
    spread = (
        0
        if t < 6
        else 98 * np.exp(-(((t - 6.68) / 0.31) ** 2))
        + 40 * np.exp(-(((t - 7.27) / 0.135) ** 2))
    )
    return render(p, t, spread=spread)


if __name__ == "__main__":
    if "test" in sys.argv:
        out = Image.new("RGB", (1000, 1068))
        for i, t in enumerate(
            [
                0,
                0.4,
                0.85,
                1.6,
                2.8,
                3,
                3.15,
                3.33,
                4.66,
                5.8,
                6.2,
                6.71,
                7.16,
                7.3,
                7.94,
            ]
        ):
            out.paste(
                Image.fromarray(frame(t)).resize((200, 356)),
                (i % 5 * 200, i // 5 * 356),
            )
        out.save("/tmp/poses.jpg", quality=94)
    else:
        for i in range(240):
            sys.stdout.buffer.write(frame(i / 30).tobytes())
