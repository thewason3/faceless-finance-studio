from accion import *
from pathlib import Path
import bisect
from PIL import Image, ImageDraw


def line(p, q, w, c, g=I):
    v = np.subtract(q, p)
    d = np.linalg.norm(v)
    z = v / d
    x = m.unit(np.cross([0, 1, 0] if abs(z[1]) < 0.97 else [1, 0, 0], z))
    f = M(*np.mean([p, q], axis=0))
    f[:3, :3] = np.stack([x, np.cross(z, x), z], axis=1)
    B(0, 0, 0, w, w, d, c, g @ f)


def team(t, g):
    h = horse(g, t)
    actor(
        0,
        t,
        0,
        0.55,
        g=h,
        y=1.12,
        sz=0.86,
        sit=True,
        lean=0.12,
        mood=-1,
        arms=(-0.91, -0.91),
        yaw=0.34 * sin(t * 5),
    )
    actor(
        1,
        t,
        0,
        -0.73,
        g=h,
        y=1.2,
        sz=0.843,
        sit=True,
        lean=-0.065,
        mood=-0.44,
        arms=(-2.45, -0.9),
        yaw=0.44 * sin(t * 4),
    )


def siege(g, ang=0):
    for j in [-1, 1]:
        B(0.77 * j, 0.69, 0, 0.27, 0.25, 3, "6f3541", g)
        for k in [-1, 1]:
            B(0.86 * j, 0.51, k, 0.99, 0.99, 0.35, ink, g, b=pi / 2, shape="tube")
        B(0.61 * j, 1.65, 0, 0.21, 2, 0.28, "963e29", g)
    f = g @ M(0, 2.5, 0, r=ang)
    B(0, 0, -0.66, 0.23, 0.23, 4.46, "ab512e", f)
    box(0, 0.17, -2.58, 1.46, 0.34, 1.36, navy, f)


def running(t, z):
    for j in range(12):
        x = (j % 4 - 1.5) * 2.17
        zz = z - 6 - j // 4 * 2.7 + 0.42 * sin(j)
        guard(M(x, 0.14 * abs(sin(14 * t + j)), zz, s=0.87, r=0.13), t * 12 + j)
    for j in [-1, 1]:
        siege(M(j * 4.52, 0, z - 9, s=1.33), -0.52)
    for j in range(6 if not (13.6 < t < 21 or 552 < t < 556) else 0):
        a = ((t * 10 + j * 1.57) % 13) - 7
        box(
            (1.86 + 0.22 * sin(j)) * (-1) ** j,
            3.41 + sin(j * 42),
            z + a,
            0.046,
            0.046,
            1.36,
            cream,
        )


def clip(t):
    global u, f, d, i
    i = bisect.bisect_right(times, t) - 1
    d = t - times[i]
    u = d / (times[i + 1] - times[i])
    f = ease(u)
    S.bare = False
    S.plain = False
    S.voice = -1
    return names[i]


def cam(a, b, p, q=None, l=1.65, r=0):
    S.cam(lerp(a, b, f), lerp(p, p if q is None else q, f), l, r)


def movie(t):
    name = clip(t)
    if name in ("run", "crowd", "bare", "right", "edge", "drop", "hired", "rewind"):
        z = d * 4.47 - 5
        if name in ("edge", "drop"):
            world(cliff, t)
            v = 0 if name == "edge" else 1
            g = M(
                0,
                0 if not v else -2 - 9 * u,
                (-9 + u * 10) if not v else 5 + u * 6,
                r=0.1 if not v else 0.38 + u * 0.66,
            )
            team(t, g)
            if not v:
                cam((7, 5, 6), (4, 3, 6), (0, 1.3, -6), (0, 2.3, 0.4), 1.43)
            else:
                p = g[:3, 3]
                S.cam(
                    p + [7 * cos(u * 2.3), 2.8, 6.6],
                    p + [0, 2, 0],
                    1.54,
                    0.24 * sin(d * 3),
                )
        elif name in ("hired", "rewind"):
            world(court, t)
            actor(2, t, -1.63, 0, -0.92, arms=(0, -1.39))
            actor(0, t, 1.52, 0, 1, mood=-0.5)
            coin(M(0, 2.1, 0.77, s=1.44, b=t * 5))
            cam(
                (1, 2.53, 6),
                (0, 2.19, 1.53) if name == "rewind" else (-1.2, 1.71, 4.58),
                (0, 2.36, 0),
                (0, 2.16, 0.65),
            )
        else:
            world(road, t)
            team(t, M(0, 0, z))
            running(t, z)
            if name == "run":
                cam(
                    (2.86, 2.56, z + 3.46),
                    (5.87, 2.5, z + 1.22),
                    (0, 3, z + 0.22),
                    (0, 2.56, z),
                    1.55,
                    -0.075,
                )
            if name == "crowd":
                cam(
                    (6, 4, z + 1.44),
                    (-3.8, 8, z + 5),
                    (0, 2, z - 2),
                    (0, 1.76, z - 5),
                    1.4,
                )
            if name == "bare":
                S.bare = True
                S.plain = True
                actor(2, t, 4.39, z - 4, dist=d * 4.47, fast=1, mood=-1, sz=0.74)
                cam(
                    (6, 0.6, z - 1.55),
                    (5, 2, z - 0.41),
                    (4.39, 0.48, z - 4),
                    (4.39, 1.58, z - 4),
                )
            if name == "right":
                S.voice = 1 if t < 16.74 else 0
                cam(
                    (-3, 3.91, z - 0.72),
                    (-2.51, 3.62, z + 1.87),
                    (0, 3.53, z - 0.5),
                    (0, 3.47, z + 0.5),
                    1.88,
                )
    else:
        rest(t, name)
    return S.draw(t)


reset()
for j in [-1, 1]:
    tower(M(j * 9, -6, -13))
B(0, -13, -12, 39, 26, 26, "97453e", k=9)
B(0, -0.08, -12, 39, 0.17, 26, "77ab36")
B(0, -26, 0, 105, 0.3, 105, "187cbd", k=4)
cliff = reset()
if Path("acts.py").exists():
    exec(Path("acts.py").read_text())
times = []
names = []
for s in Path("cuts").read_text().splitlines():
    if s.strip():
        a, b = s.split()
        times.append(float(a))
        names.append(b)
if __name__ == "__main__":
    start, end = map(float, sys.argv[1:3])
    if test:
        indices = [j for j, t in enumerate(times[:-1]) if start <= t < end]
        out = Image.new("RGB", (960, 135 * ceil(len(indices) / 4)))
        for n, j in enumerate(indices):
            out.paste(
                Image.fromarray(movie(times[j] * 0.53 + times[j + 1] * 0.47)).resize(
                    (240, 135)
                ),
                (240 * (n % 4), 135 * (n // 4)),
            )
        out.save("/tmp/aria%d.jpg" % start, quality=90)
    else:
        for j in range(round(start * 12), round(end * 12)):
            sys.stdout.buffer.write(movie(j / 12).tobytes())
