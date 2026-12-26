from blue import *
from motor import W
from PIL import Image
import trimesh, random, sys

r = random.Random(108)
teal = "129baf"
sun = (1.1, -0.96, 0.61)
B(0, 0, 0, 105, 105, 105, (-1, 0, 0))
for i in range(55):
    a = i * 2 * pi / 55
    d = r.uniform(25, 58)
    h = r.uniform(7, 26)
    m = M(d * cos(a), -9, d * sin(a), b=a)
    B(
        0,
        h * 0.5,
        0,
        5.5,
        h,
        5,
        r.choice(["ff865f", "286183", "7cc7e5", "456490", "f4c280"]),
        m,
    )
    for j in range(1, int(h / 1.49)):
        B(-2.78, j * 1.49, 0, 0.09, 0.87, 4.43, "2e4974", m, k=4)
        B(-2.8, j * 1.49 - 0.48, 0, 0.46, 0.12, 5, white, m)
    B(0, h, 0, 3.86, 0.97, 3.6, navy, m)
    if i % 3 == 0:
        B(0, h + 1, 0, 0.051, 4, 0.051, red, m)
for x, w, y, c in [(-6.2, 13.2, 0, "eab587"), (17, 28.26, H, teal)]:
    B(x, y - 1, 0, w, 1.994, 20, c, k=2)
    for z in [-1, 1]:
        B(x, y + 0.005, 6 * z, w, 0.015, 0.114, white)
        B(x, y + 0.001, 7.96 * z, w, 0.024, 3.75, "f8684f")
        B(x, y + 1.11, 9 * z, w, 0.096, 0.096, navy)
        for n in range(int(w / 2)):
            B(x - w / 2 + n * 2, y + 0.55, 9 * z, 0.07, 1.12, 0.07, navy)
    for n in range(int(w)):
        B(x - w / 2 + n, y + 0.001, 0, 0.015, 0.004, 12, "436384")
for i in range(1, 4):
    x = i * 0.82
    B(x, 0.29 * i - 1, 0, 0.82, 2, 20, "ea865d", k=2)
    B(x, 0.29 * i - 0.05, 0, 0.818, 0.096, 20, "fcd299")
    B(x - 0.376, 0.29 * i, 0, 0.069, 0.013, 20, white)
for j in range(100):
    a = j * pi / 50
    B(7.5 + 3 * cos(a), H + 0.008, 3 * sin(a), 0.066, 0.016, 0.21, white, b=a)
B(7.5, H + 0.008, 0, 0.086, 0.017, 12, white)
for side in [-1, 1]:
    for x in [-7, 1, 12, 24]:
        y = 1.16 if x > 1 else 0
        B(x, y + 4, side * 9.56, 0.149, 8, 0.149, navy)
        B(x, y + 8, side * 9.56, 3, 1.18, 0.33, navy)
        for j in range(5):
            for l in [-0.23, 0.23]:
                B(x - 1.13 + j * 0.56, y + 8 + l, side * 9.56, 0.47, 0.39, 0.4, sun)
        B(x, y + 4, side * 9.56, 1.37, 3, 0.1, red, k=5)
        for j in range(3):
            B(
                x,
                y + 4.4 - 0.3 * j,
                side * 9.56,
                0.89 - 0.17 * j,
                0.14,
                0.15,
                white,
                a=0.17,
            )
    for x in [-5, -2, 6, 8, 23]:
        y = 1.16 if x > 1 else 0
        B(x, y + 0.35, 8.26 * side, 1.45, 0.68, 1.43, "d65d43")
        B(x, y + 1.26, 8.26 * side, 0.29, 2.57, 0.29, "572c2e")
        for j in range(8):
            B(
                x + r.uniform(-0.82, 0.82),
                y + r.uniform(2, 3.56),
                8.26 * side + r.uniform(-0.64, 0.64),
                1.56,
                1.6,
                1.47,
                r.choice(["218572", "65c75a", "239566"]),
                shape="round",
            )
base = [row.copy() for row in S.objs]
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


def football(t):
    pos = ball(t)
    m = M(*pos, a=-t * 0.2 - 16 * max(0, t - KICK), b=0.25 * t)
    B(0, 0, 0, 1.985 * R, 1.985 * R, 1.985 * R, "454667", m, shape="smooth")
    for i, c in enumerate(["0f1836", white]):
        B(0, 0, 0, 1, 1, 1, c, m, shape="patch" + str(i))


def goal(t):
    ballx = ball(t)[0]
    for side in (-1, 1):
        rod(
            np.eye(4), (17.7, H, 3.54 * side), (17.7, H + 3.8, 3.54 * side), 0.18, white
        )
        rod(
            np.eye(4), (17.7, H + 3.8, 3.54 * side), (19.5, H, 3.54 * side), 0.096, navy
        )
    rod(np.eye(4), (17.7, H + 3.8, -3.54), (17.7, H + 3.8, 3.54), 0.18, white)
    # Red con deformación localizada al recibir el tiro
    for y in np.linspace(0, 3.8, 17):
        for z in np.linspace(-3.54, 3.54, 30):
            x = 19.21 + max(0, ballx + R - 19.21) * exp(
                -((y - 1.74) ** 2 + (z - 1.04) ** 2) * 0.61
            )
            B(x, H + y, z, 0.028, 0.028, 0.279, white)
            B(x, H + y, z, 0.026, 0.27, 0.026, white)
    for j in range(16):
        B(18.46, H + 3.8, -3.54 + j * 0.472, 1.54, 0.024, 0.024, white)


def frame(t):
    S.objs = [o.copy() for o in base]
    p = blue_model(t)
    football(t)
    goal(t)
    # Curva continua alrededor de Blue, con anticipación del disparo
    f = blend(t, 6.73, 7.19)
    turn = blend(t, 0, 5.65)
    a = 0.26 + 2 * pi * turn + 0.88 * blend(t, 5.5, 7.26) + 1.42 * blend(t, 7.03, 7.88)
    focus = mix(p.root + np.array([0.16, 0.34, 0]), ball(t), f)
    focus += Y * (0.7 * blend(t, 5, 5.84) - 0.7 * blend(t, 6.03, 6.58))
    focus += X * (0.75 * blend(t, 5.84, 6.93))
    d = (
        6.6
        - 2.53 * (blend(t, 5, 5.8) - blend(t, 5.9, 6.58))
        + 1.12 * blend(t, 6.31, 7.15)
        - 1.2 * blend(t, 7.12, 7.72)
    )
    e = focus + np.array(
        [d * cos(a), 1.17 + 1.35 * sin(t * 1.65) - 0.23 * blend(t, 5.32, 6), d * sin(a)]
    )
    e[1] = max(e[1], 1.64)
    S.cam(e, focus, 2.12, 0.038 * sin(3 * t))
    return S.draw(t)


if __name__ == "__main__":
    if "test" in sys.argv:
        out = Image.new("RGB", (1000, 1424))
        for i, t in enumerate(
            [
                0,
                0.71,
                1.36,
                1.95,
                2.54,
                3.15,
                3.75,
                4.21,
                4.58,
                4.97,
                5.31,
                5.74,
                6.04,
                6.43,
                6.67,
                6.8,
                7,
                7.25,
                7.55,
                7.94,
            ]
        ):
            out.paste(
                Image.fromarray(frame(t)).resize((200, 356)),
                (i % 5 * 200, i // 5 * 356),
            )
        out.save("/tmp/can.jpg", quality=94)
    else:
        for i in range(240):
            sys.stdout.buffer.write(frame(i / 30).tobytes())
            if i % 30 == 0:
                print(i, file=sys.stderr)
