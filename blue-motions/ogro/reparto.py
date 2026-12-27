from motor import *
from rig import draw_character_v2
import subprocess
from PIL import Image

audio = np.frombuffer(
    subprocess.check_output(
        "ffmpeg -v error -i voz.mp3 -ar 24000 -ac 1 -f f32le -".split()
    ),
    "f",
)
S.add("cone", tr.creation.cone(radius=0.5, height=1, sections=8))
S.add("rock", tr.creation.icosphere(radius=0.5, subdivisions=1))
gold = "ffb21d"
lemon = "ffe87a"
cream = "fff1cc"
ink = "1c112a"
steel = "59779d"
navy = "182346"
ruby = "c51043"
glow = (1, -0.87, 0.39)
ice = (0.37, -1, 1)


def box(*args, **kw):
    B(*args, shape=None, **kw)


def cone(x, y, z, w, h, c, g=I, angle=0):
    B(
        x,
        y,
        z,
        w,
        w,
        abs(h),
        c,
        g @ M(x, y, z, a=angle) @ M(-x, -y, -z),
        r=-copysign(pi / 2, h),
        shape="cone",
    )


def gem(g, x, y, z, size, c=ice):
    box(x, y, z, size, size, 0.065, gold, g, a=0.785, k=10)
    box(x, y, z + 0.039, size * 0.64, size * 0.64, 0.049, c, g, a=0.785)


def crown(h, w, s):
    box(0, 0.585, 0, w, 0.165, 1.07, gold, h, k=10)
    for i in range(-2, 3):
        cone(
            i * 0.219,
            0.64,
            0.463,
            0.22,
            0.18 + 0.22 * (1 - abs(i) * 0.5),
            gold,
            h,
            -i * 0.21,
        )
    for j in [-1, 1]:
        cone(0.49 * j, 0.63, -0.32, 0.195, 0.28, gold, h)
    gem(h, 0, 0.704, 0.536, 0.207, s)


def lips(t):
    for a, b, txt in [
        (14.94, 15.65, "ootro maas"),
        (33.66, 34.2, "te dooy"),
        (34.49, 36, "dos mil si me sacas de aqui"),
    ]:
        if a <= t < b:
            if np.std(audio[int(t * 24000) - 400 : int(t * 24000) + 400]) < 0.033:
                return "m"
            return txt[int((t - a) / (b - a) * len(txt))]


def actor(
    k,
    t,
    x=0,
    z=0,
    b=0,
    y=0,
    sz=1,
    mood=0.64,
    arms=(0, 0),
    el=(-0.41, -0.41),
    tilt=0,
    yaw=0,
    look=0,
    dist=None,
    fast=0,
    lean=0,
    shut=0,
    g=I,
    sit=False,
    roll=0,
):
    pal = [
        ("64d675", "094cff", "24152a", "ffbc0e", "14264c"),
        ("ffb381", "008d93", "591336", "571433", "133755"),
        ("ec9458", "ab1240", "49203b", "552546", "351531"),
    ][k]
    hscale = [1, 0.89, 0.94][k] * sz
    base = g @ M(x, y, z, b=b, s=hscale, sx=[1.10, 0.91, 1.08][k], a=roll)
    if not sit:
        feet.append((base[0, 3], base[2, 3], hscale * (0.95 if y < 0.25 else 0.48)))
    walk = (
        None if dist == None else (dist / (hscale * (1.44 + 0.4 * fast)), 1, 0, 1, fast)
    )
    draw_character_v2(
        S,
        base,
        pal,
        k == 0,
        mood,
        arms=arms,
        elbows=el,
        tilt=tilt,
        yaw=yaw,
        look=look,
        t=t,
        gait=walk,
        viseme=lips(t) if k == 1 else None,
        lean=lean,
        phase=k * 0.68,
        shut=shut,
        sitting=sit,
    )
    h = S.head
    c = S.chest
    for i in [-1, 1]:
        if k == 0:
            # Colmillos, orejas triangulares y hombreras de la guardia
            cone(0.222 * i, -0.358, 0.544, 0.097, 0.158, cream, h, i * 0.15)
            cone(0.53 * i, -0.106, 0.001, 0.246, 0.338, "65d876", h, -i * 1.02)
            cone(0.55 * i, 0.376, -0.24, 0.215, 0.415, "ffdb99", h, -i * 0.59)
            box(0.732 * i, 1.089, 0, 0.445, 0.26, 0.493, "153283", c, a=-i * 0.13)
            box(0.743 * i, 1.031, 0.01, 0.465, 0.076, 0.517, gold, c, a=-i * 0.13, k=10)
            box(0.48 * i, 0.47, 0.34, 0.068, 0.66, 0.058, "589aff", c, a=i * 0.09)
            B(0.335 * i, -0.178, 0.528, 0.051, 0.043, 0.024, "378559", h, shape="round")
        if k == 1:
            box(i * 0.546, -0.22, -0.292, 0.24, 1.26, 0.59, pal[2], h, a=i * 0.11)
            for j in range(3):
                box(
                    i * (0.45 - 0.14 * j),
                    0.366 + 0.075 * j,
                    0.502,
                    0.252,
                    0.335,
                    0.205,
                    "7c173e",
                    h,
                    a=-i * 0.51,
                )
            box(i * 0.52, -0.26, 0.25, 0.105, 0.105, 0.13, lemon, h, a=0.785)
            box(i * 0.354, 0.083, 0.56, 0.127, 0.028, 0.033, ink, h, a=i * 0.45)
            box(i * 0.34, 0.956, 0.332, 0.58, 0.097, 0.036, gold, c, a=i * 0.53)
            box(i * 0.46, 0.593, 0.315, 0.051, 0.52, 0.049, "50edba", c, a=-i * 0.13)
        if k == 2:
            box(i * 0.163, -0.208, 0.58, 0.382, 0.153, 0.135, cream, h, a=-i * 0.24)
            box(i * 0.526, -0.206, -0.058, 0.122, 0.42, 0.45, cream, h)
            box(i * 0.38, 1.01, 0.334, 0.61, 0.22, 0.17, cream, c, a=i * 0.35)
            for j in range(3):
                box(
                    i * 0.25,
                    0.39 + 0.155 * j,
                    0.337,
                    0.087,
                    0.087,
                    0.041,
                    gold,
                    c,
                    k=10,
                )
    if k:
        crown(h, 1.147, ice if k == 1 else ruby)
        box(0, 0.195, 0, 1.156, 0.142, 0.74, "49233a", c)
        gem(c, 0, 0.206, 0.38, 0.174)
        gem(c, 0, 0.838, 0.398, 0.213, ruby if k == 1 else ice)
        if k == 1:
            box(0, -0.184, -0.563, 1.16, 1.45, 0.343, pal[2], h, r=0.19)
            for j in range(3):
                box(
                    0,
                    0.057 - j * 0.137,
                    0,
                    1.19 + 0.071 * j,
                    0.173,
                    0.748 + 0.094 * j,
                    "00636d" if j != 2 else gold,
                    c,
                )
        else:
            box(0, -0.447, 0.369, 0.738, 0.27, 0.352, cream, h)
            box(0, 0.425, -0.482, 1.47, 1.64, 0.221, "720634", c, r=0.16)
    else:
        gem(c, 0, 0.43, 0.43, 0.126, "3482ff")
        box(0, 0.884, 0, 0.155, 0.05, 0.16, "fc2630", h)
    return h, S.hands
