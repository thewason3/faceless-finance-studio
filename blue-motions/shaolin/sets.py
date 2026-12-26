from rig import actor
from motor import *
import random, trimesh
from PIL import Image

R = 0.159


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def mix(a, b, t):
    return a + (b - a) * t


ico = trimesh.creation.icosphere(subdivisions=0)


def skinball():
    # Parches de un icosaedro truncado. Subdividir y proyectar sobre la esfera.
    v = ico.vertices
    polys = [
        [(2 * v[i] + v[j]) / 3 for j in ico.vertex_neighbors[i]] for i in range(12)
    ]
    polys.extend(
        [
            [(2 * v[i] + v[j]) / 3 for i in face for j in face if i != j]
            for face in ico.faces
        ]
    )
    for idx, group in enumerate([polys[:12], polys[12:]]):
        tri = []
        for poly in group:
            center = np.mean(poly, axis=0)
            a = unit(poly[0] - center)
            b = unit(np.cross(center, a))
            q = sorted(poly, key=lambda vec: np.arctan2(vec @ b, vec @ a))
            for i in range(len(q)):
                tri.append(
                    [center, mix(center, q[i - 1], 0.971), mix(center, q[i], 0.971)]
                )
        tri = np.array(tri)
        for i in range(2):
            a, b, c = tri.transpose(1, 0, 2)
            d, e, f = (a + b) / 2, (b + c) / 2, (a + c) / 2
            tri = (
                np.stack([[a, d, f], [d, b, e], [e, c, f], [d, e, f]])
                .transpose(0, 2, 1, 3)
                .reshape(-1, 3, 3)
            )
        n = unit(tri.reshape(-1, 3))
        S.cache["patch" + str(idx)] = len(S.meshes)
        S.meshes.append(S._make_vao(np.c_[n * R, n].astype("f4")))


skinball()
white = "fffef4"
dark = "152748"
red = "c93025"
gold = "ffbb32"
glow = (1, -0.94, 0.62)
rng = random.Random(312)


def ball(x, y, z, t=0):
    g = M(x, y, z, r=-t * 15, b=t * 3)
    B(0, 0, 0, 0.316, 0.316, 0.316, dark, g, shape="round")
    for i, c in enumerate([dark, white]):
        B(0, 0, 0, 1, 1, 1, c, g, shape="patch" + str(i))


def cyl(x, y, z, w, h, c, g=I):
    B(x, y, z, w, w, h, c, g, r=pi / 2, shape="tube")


def ring(x, y, z, r, c, g=I):
    for i in range(40):
        a = i * pi / 20
        B(x + r * cos(a), y, z + r * sin(a), 0.028, 0.022, r * 0.16, c, g, b=a)


def tree(x, z, pink=False):
    cyl(x, 1.7, z, 0.29, 3.4, "633239")
    for j in range(6):
        B(
            x + sin(j) * 0.94,
            3.27 + rng.random() * 1.3,
            z + cos(j) * 0.84,
            2.3,
            1.98,
            2.29,
            rng.choice(
                ["ff7896", "ffbbcb", "ee5367"]
                if pink
                else ["329665", "196657", "99c634"]
            ),
            shape="round",
        )


def save():
    obj = S.objs
    S.objs = [[] for _ in obj]
    B(0, 0, 0, 120, 120, 120, (-1, 0, 0))
    return obj


save()
for i in range(54):
    a = i * pi / 27
    d = rng.uniform(24, 56)
    h = rng.uniform(8, 29)
    g = M(d * cos(a), -3, d * sin(a), b=a)
    B(
        0,
        h / 2,
        0,
        6,
        h,
        5,
        rng.choice(["558db2", "ec754f", "8dcfdf", "ffd295", "456ba8"]),
        g,
    )
    for j in range(2, int(h / 1.6)):
        B(-3, j * 1.6, 0, 0.05, 1, 4.7, "244369", g, k=4)
        B(-3, j * 1.6 - 0.57, 0, 0.49, 0.13, 5, white, g)
    B(0, h + 0.5, 0, 4, 1, 3, dark, g)
for i in range(-8, 8):
    B(0, -0.16, i * 2 + 1, 32, 0.32, 2, ["36b568", "3bbd6c"][i % 2], k=1)
for z in [-8, 12]:
    B(0, 0.005, z, 18, 0.012, 0.092, white)
for x in [-9, 9]:
    B(x, 0.005, 2, 0.092, 0.012, 20, white)
ring(0, 0.01, 6, 2.5, white)
B(0, 0.01, 6, 18, 0.013, 0.08, white)
for x in [-5, 5]:
    B(x, 0.008, -6, 0.086, 0.015, 4, white)
B(0, 0.008, -4, 10, 0.015, 0.08, white)
for x in [-4, 4]:
    cyl(x, 1.32, -8, 0.144, 2.64, white)
B(0, 2.62, -8, 8.13, 0.14, 0.14, white)
for s in [-1, 1]:
    g = M(11 * s, 0, 0, b=pi / 2 * s)
    for row in range(5):
        B(0, 0.24 * row - 0.04, -row * 0.77, 23, 0.48 * row + 0.4, 0.78, dark, g)
        for j in range(32):
            x = j * 0.69 - 10.6
            B(
                x,
                0.47 * row + 0.45,
                -row * 0.77,
                0.49,
                0.61,
                0.44,
                rng.choice([red, white, gold, "1167ec", "05afcb"]),
                g,
            )
            B(
                x,
                0.47 * row + 0.9,
                -row * 0.77,
                0.34,
                0.36,
                0.34,
                rng.choice(["fcbe98", "c78357", "ffdfc8"]),
                g,
                shape="round",
            )
    B(0, 0.42, 1, 23, 0.84, 0.15, "1044bb", g)
    for i in range(-10, 11):
        B(i, 0.42, 1.1, 0.45, 0.46, 0.03, gold if i % 3 else white, g, a=0.35)
    for z in [-10, 10]:
        cyl(9 * s, 4, z, 0.18, 8, dark)
        B(9 * s, 8, z, 3, 1.5, 0.21, dark)
        for j in range(6):
            for l in [-0.35, 0.35]:
                B(9 * s + j * 0.48 - 1.2, 8 + l, z, 0.4, 0.55, 0.3, glow)
for x in range(-14, 15, 4):
    tree(x, -12)
    tree(x, 14)
pitch = save()


def temple(x, z, s, levels, b=0):
    g = M(x, 0, z, s=s, b=b)
    for i in range(levels):
        h = i * 3.66
        w = 7 - 0.48 * i
        B(0, h + 1.8, 0, w, 3.6, w, red, g)
        for j in range(4):
            a = g @ M(b=j * pi / 2)
            for l in [-1, 0, 1]:
                B(l * w * 0.3, h + 1.65, w / 2, 1.48, 2.96, 0.15, "652236", a)
                B(l * w * 0.3, h + 2, w / 2 + 0.09, 1.15, 1.51, 0.05, glow, a)
                for k in range(-2, 3):
                    B(
                        l * w * 0.3 + k * 0.24,
                        h + 2,
                        w / 2 + 0.13,
                        0.055,
                        1.54,
                        0.04,
                        "a23c22",
                        a,
                    )
            for l in [-1, 1]:
                cyl(l * w * 0.47, h + 1.8, w * 0.56, 0.33, 3.6, red, a)
                B(
                    l * w * 0.59,
                    h + 2.82,
                    w * 0.61,
                    0.53,
                    0.79,
                    0.53,
                    "ff3922",
                    a,
                    shape="round",
                )
                cyl(l * w * 0.59, h + 2.3, w * 0.61, 0.066, 0.47, gold, a)
            for k in range(11):
                u = k / 10
                d = w + 2.7 - u * (w + 2.31)
                y = h + 3.5 + u * u * 2.32
                B(0, y, 0, d, 0.19 + u * 0.52, d, dark if k else gold, a)
                for sign in [-1, 1]:
                    B(
                        sign * d * 0.485,
                        y + 0.17,
                        d * 0.49,
                        1.16,
                        0.16,
                        0.21,
                        gold,
                        a,
                        a=0.51 * sign,
                    )
    cyl(0, levels * 3.66 + 2, 0, 0.16, 2.2, gold, g)


for j in range(36):
    a = j * pi / 18
    d = rng.uniform(22, 48)
    B(
        cos(a) * d,
        0,
        sin(a) * d,
        17,
        rng.uniform(18, 43),
        18,
        rng.choice(["348276", "365b72", "448f96"]),
        shape="round",
    )
temple(0, -12, 1, 3)
temple(-13, 2, 0.82, 2, -pi / 2)
temple(12, 3, 0.73, 4, pi / 2)
temple(0, 16, 1, 1)
for i in range(-6, 7):
    for j in range(-6, 7):
        B(
            i * 2,
            -0.16,
            j * 2,
            1.985,
            0.32,
            1.985,
            rng.choice(["efc897", "dbb990", "eac89e"]),
            k=1,
        )
for i in [-1, 1]:
    for z in [-9, -4, 7, 10]:
        tree(7 * i, z, True)
    for j in range(-5, 6):
        cyl(i * 5, 0.66, j * 1.76, 0.23, 1.32, red)
        B(5 * i, 1.34, j * 1.76, 0.28, 0.17, 0.28, gold)
    B(5 * i, 1, 0, 0.11, 0.15, 18, red)
courtyard = save()
pond = [l.copy() for l in courtyard]
S.objs = pond
B(0, 0.03, 0, 9.6, 0.05, 14, "09afcb", k=11)
pond = save()
S.objs = [l.copy() for l in pond]
for i in range(-3, 4):
    for j in range(-2, 3):
        h = 2 if not i and not j else rng.uniform(0.7, 1.7)
        cyl(j * 1.62, h / 2, i * 1.81, 0.76, h, "984426")
        cyl(j * 1.62, h - 0.029, i * 1.81, 0.77, 0.06, "efbc71")
        cyl(j * 1.62, h - 0.16, i * 1.81, 0.77, 0.083, red)
posts = save()


def world(w, t):
    cast.clear()
    S.objs = [l.copy() for l in w]
    if w is pitch:
        S.set_sky((0.9, 0.97, 1), (0.04, 0.34, 0.87), (0.69, 0.86, 1))
    else:
        S.set_sky((1, 0.85, 0.56), (0.21, 0.49, 0.89), (0.98, 0.78, 0.63))
        for j in range(86):
            B(
                6 * sin(j * 31 + t * 0.51),
                (j * 1.71 - t * 1.2) % 6,
                6 * cos(17 * j + t * 0.23),
                0.066,
                0.022,
                0.098,
                "ff8191",
                r=t * 4 + j,
                a=j + t,
            )


def net(hit=0):
    for i in range(-24, 25):
        x = i / 6
        for j in range(16):
            y = j / 6
            d = hypot(x, y - 1.12)
            if hit and d < min(0.95, hit * 5):
                continue
            z = -9.2 - min(1, hit * 6) * exp(-d * d * 2)
            B(x, y, z, 0.011, 0.18, 0.011, white)
            B(x, y, z, 0.175, 0.011, 0.011, white)
    for x in [-4, 4]:
        for j in range(16):
            B(x, j / 6, -8.6, 0.012, 0.012, 1.2, white)
    for i in range(-24, 25):
        B(i / 6, 2.61, -8.6, 0.012, 0.012, 1.2, white)
