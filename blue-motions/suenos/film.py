import moderngl as m, numpy as np, sys, random
from PIL import Image, ImageDraw, ImageFont
from math import *

W, H = (360, 640) if "check" in sys.argv else (1080, 1920)
c = m.create_standalone_context(backend="egl")
f = c.simple_framebuffer((W, H))
f.use()
c.enable(m.DEPTH_TEST)
p = c.program(
    vertex_shader="""#version 330
in vec3 pos,nor,col;in mat4 model; uniform mat4 vp;out vec3 n,q,w,C;out vec3 edge;
void main(){
w=(model*vec4(pos,1)).xyz;gl_Position=vp*vec4(w,1);
n=mat3(model)*nor;q=pos;C=col;
edge=mat3(normalize(model[0].xyz),normalize(model[1].xyz),normalize(model[2].xyz))*(sign(pos)*smoothstep(.462,.5,abs(pos)));
}""",
    fragment_shader="""#version 330
in vec3 n,q,w,C,edge;uniform vec3 eye;uniform float dusk;out vec4 o;
void main(){
vec3 V=normalize(eye-w),N=normalize(n);
vec3 L=normalize(vec3(-.65,.89,.52));
float key=max(dot(N,L),0.);
float rim=pow(1.-abs(dot(N,V)),4.);
vec3 sky=mix(vec3(1.,.84,.69),vec3(.08,.68,.93),smoothstep(-.14,.42,-V.y));
sky=mix(sky,vec3(.34,.27,.65),smoothstep(.43,.94,-V.y));
vec3 rgb=C*(vec3(.68,.70,.84)+vec3(.49,.4,.28)*key+N.y*.08);
rgb+=rim*vec3(.09,.15,.16)+vec3(.16,.11,.063)*pow(max(0.,dot(N,normalize(L+V))),24.);
if(C.b<0.)rgb=sky;
else if(C.g<0.)rgb=abs(C);
else {
vec3 dist=abs(q);
float d=min(max(dist.x,dist.y),min(max(dist.z,dist.y),max(dist.x,dist.z)));
rgb+=smoothstep(.462,.5,d)*.046;
rgb*=mix(vec3(1.),vec3(.55,.68,.91),dusk);
rgb=mix(rgb,sky,smoothstep(7.,40.,length(eye-w))*.79);
}
vec2 uv=gl_FragCoord.xy/vec2(SIZE);
rgb*=1.-.39*dot(uv-.5,uv-.5);
o=vec4(rgb,1);}""".replace("SIZE", f"{W}.,{H}."),
)


def mesh(s):
    a = []
    for i in range(24 if s else 6):
        for j in range(16 if s else 1):
            for h, k in [(0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0)]:
                if s:
                    u = (i + h) * pi / 12
                    v = (j + k - 8) * pi / 16
                    b = [cos(u) * cos(v), sin(v), sin(u) * cos(v)]
                else:
                    b = np.roll([h * 2 - 1, k * 2 - 1, 1 - i // 3 * 2], i % 3)
                a.append(
                    [
                        *(np.array(b) * 0.5),
                        *(b if s else np.roll([0, 0, b[(2 + i % 3) % 3]], i % 3)),
                    ]
                )
    buf = c.buffer(reserve=76 * 30000)
    return buf, c.vertex_array(
        p,
        [
            (c.buffer(np.array(a, "f")), "3f 3f", "pos", "nor"),
            (buf, "16f 3f /i", "model", "col"),
        ],
    )


meshes = [mesh(0), mesh(1)]
I = np.eye(4)


def M(x=0, y=0, z=0, s=1, r=0, b=0, a=0):
    A = I.copy()
    A[:3, 3] = x, y, z
    A[:3, :3] *= s
    for i, j, d in [(0, 2, b), (1, 2, r), (0, 1, a)]:
        if d:
            A[:, [i, j]] = A[:, [i, j]] @ [[cos(d), -sin(d)], [sin(d), cos(d)]]
    return A


from functools import lru_cache


@lru_cache(None)
def color(k):
    return [int(k[i : i + 2], 16) / 255 for i in (0, 2, 4)] if type(k) == str else k


def box(x, y, z, l, h, d, k, s=0, g=I):
    A = g.copy()
    A[:, 3] = g @ [x, y, z, 1]
    A[:3, :3] *= [float(l), h, d]
    objs[s].append((*A.T.flat, *color(k)))


def unit(v):
    return v / np.linalg.norm(v)


def cam(e, target, zoom=1.65, roll=0):
    z = unit(np.subtract(e, target))
    x = unit(np.cross([0, 1, 0], z))
    y = np.cross(z, x)
    R = np.array([x * cos(roll) + y * sin(roll), y * cos(roll) - x * sin(roll), z])
    v = I.copy()
    v[:3, :3] = R
    v[:3, 3] = -R @ e
    p["vp"].write(
        np.array(
            [
                [zoom * H / W, 0, 0, 0],
                [0, zoom, 0, 0],
                [0, 0, -1.00002, -0.04],
                [0, 0, -1, 0],
            ],
            "f",
        )
        .dot(v.astype("f"))
        .T.copy()
    )
    p["eye"].value = tuple(e)


black = "170f2b"
white = "fffaff"
red = "ff2347"
gold = "ffbe09"
skin = "ffa363"
blue = "1940ca"
import cv2

cv2.setNumThreads(1)


def sat(x):
    return min(1, max(x, 0))


def E(a, b):
    return 0.5 - 0.5 * cos(pi * sat((t - a) / (b - a)))


ice = (0.2, -0.95, 1)
hot = (1, -0.12, 0.05)
light = (1, -0.84, 0.39)
pink = "ff488d"
steel = "262749"


def kid(G, girl=False, run=0, hold=0, sad=0, look=0, shut=0, wave=0, lost=0):
    def B(*args):
        box(*args, g=G)

    shirt = pink if girl else gold
    B(0, 1.37, 0, 1, 0.95, 0.62, shirt)
    B(0, 1.06, 0, 1.01, 0.082, 0.63, white)
    B(0, 1.84, 0, 1.16, 0.21, 0.75, "00decb" if girl else red)
    B(0, 1.47, 0.32, 0.17, 0.36, 0.03, black)
    B(-0.09, 1.6, 0.32, 0.15, 0.1, 0.04, black)
    for i in (-1, 1):
        L = G @ M(i * 0.26, 0.95, 0, r=i * run)
        box(0, -0.23, 0, 0.49, 0.52, 0.56, steel, g=L)
        box(0, -0.59, 0, 0.43, 0.35, 0.43, white, g=L)
        box(0, -0.8, 0.07, 0.51, 0.28, 0.75, red, g=L)
        box(0, -0.906, 0.07, 0.52, 0.07, 0.76, white, g=L)
        L = G @ M(
            i * 0.72,
            1.68,
            0,
            b=i * hold * 0.28,
            r=-1.24 * hold - i * run * 0.56 * (1 - hold),
            a=i * (0.18 + wave * (1.96 + 0.38 * sin(t * 9)) * (i == 1)),
        )
        for y, h, k in [
            (-0.17, 0.55, shirt),
            (-0.55, 0.32, skin),
        ]:
            box(0, y, 0, 0.41, h, 0.5, k, g=L)
        hand(L @ M(0, -0.8, 0, 0.36, a=pi), i, lost if i == 1 else 0)
        if run:
            B(i * 0.17, 1.82, -0.85, 0.36, 0.14, 1.25, red)
    G = G @ M(
        0,
        2.43,
        0,
        r=look + 0.033 * sin(t * 5),
        b=0.08 * sin(t * 3),
        a=0.07 * sin(t * 2),
    )
    B(0, 0, 0, 1.42, 1.24, 1.22, skin)
    B(0, 0.55, 0, 1.55, 0.38, 1.34, black)
    for i in range(5):
        B((i - 2) * 0.31, 0.4 + 0.09 * sin(i * 4), 0.6, 0.32, 0.28, 0.22, black)
    if girl:
        for i in [-1, 1]:
            B(i * 0.87, 0.02, -0.22, 0.51, 1.15, 0.66, "512237")
            B(i * 0.86, 0.5, -0.18, 0.59, 0.2, 0.7, pink)
        B(0, 0.69, 0, 1.54, 0.18, 1.37, pink)
    else:
        B(0, 0.82, 0, 1.58, 0.37, 1.41, red)
        B(-0.14, 0.68, -0.26, 1.85, 0.13, 1.87, red)
        B(0, 0.84, 0.72, 0.4, 0.17, 0.035, white)
    for i in (-1, 1):
        if shut or (t % 3.63 > 3.51):
            B(i * 0.34, -0.08, 0.622, 0.35, 0.05, 0.05, black)
        else:
            B(i * 0.34, -0.045, 0.62, 0.39, 0.41, 0.14, white, 1)
            B(i * 0.31, -0.045 + look * 0.15, 0.674, 0.225, 0.3, 0.11, black, 1)
            B(i * 0.31 - 0.04, 0.02 + look * 0.15, 0.73, 0.069, 0.076, 0.025, white, 1)
        box(
            0,
            0,
            0,
            0.42,
            0.076,
            0.075,
            black,
            g=G
            @ M(
                i * 0.34,
                0.18,
                0.72,
                a=i * ((-0.08 if girl or wave else 0.22) - sad * 0.32),
            ),
        )
        B(i * 0.53, -0.265, 0.616, 0.2, 0.065, 0.02, "f56b57")
    B(0, -0.365, 0.62, 0.48 - sad * 0.2, 0.18 - sad * 0.07, 0.06, black, 1)
    if sad < 0.5:
        B(0, -0.335, 0.651, 0.38, 0.064, 0.012, white)


def draw():
    for (buf, vao), rows in zip(meshes, objs):
        for rr in rows:
            assert len(rr) == 19, (t, rr)
        if rows:
            buf.write(np.asarray(rows, "f"))
            vao.render(instances=len(rows))
    im = np.frombuffer(f.read(components=3), np.uint8).reshape(H, W, 3)[::-1].copy()
    return im


B = box
cream = "fff1ce"
mocha = "743925"
coat = "e99345"
mint = "49dfcb"
teal = "09617d"
peach = "ff7960"
ink = "251635"
wood = "a8513d"
blue = "365ddd"


def hand(G, side=1, lost=0):
    """Palma, cuatro dedos segmentados y pulgar en oposición."""
    B(0, 0, 0, 1, 0.78, 0.42, skin, g=G)
    for j in range(5):
        R = G @ M(
            side * ((j - 1.5) * 0.249 if j < 4 else -0.435),
            0.35 if j < 4 else -0.06,
            0,
            a=side * ((1.5 - j) * 0.078 if j < 4 else 0.91),
        )
        length = [0.65, 0.74, 0.68, 0.51, 0.54][j]
        for k in range(3):
            phase = sat(lost * 1.82 - 0.14 * j - 0.115 * (2 - k))
            y = length * (k + 0.42) / 3
            if phase < 0.99:
                A = R @ M(
                    0.33 * sin(j * 7 + k) * phase,
                    y + phase * (0.85 + 0.23 * k),
                    phase * 0.28,
                    1 - phase,
                    a=phase * (j + 2),
                )
                B(
                    0,
                    0,
                    0,
                    0.211,
                    length / 3 + 0.012,
                    0.36,
                    skin if phase < 0.07 else light,
                    g=A,
                )
            if 0.02 < phase < 0.99:
                for i in range(4):
                    a = i * 6.97 + j + k
                    B(
                        phase * sin(a) * 0.78,
                        y + phase * (0.74 + cos(a)),
                        phase * 0.46,
                        0.05,
                        0.059,
                        0.057,
                        ice if i % 2 else light,
                        g=R,
                    )


def shadow(x, y, z, w, d):
    B(x, y + 0.009, z, w, 0.032, d, "735978", 1)


def dog(G, joy=1, run=0, bark=0, sleep=False, tilt=0):
    # Las patas alternan en diagonal y las orejas reaccionan al paso.
    h = abs(run) * 0.084
    G = G @ M(0, h, 0)
    B(0, 0.62, -0.18, 0.9, 0.77, 1.22, coat, g=G)
    B(0, 0.58, 0.345, 0.72, 0.65, 0.24, cream, g=G)
    for i in (-1, 1):
        for k in (-1, 1):
            leg = G @ M(i * 0.288, 0.56, k * 0.4 - 0.16, r=i * k * run * 0.78)
            B(0, -0.22, 0, 0.29, 0.48, 0.32, coat, g=leg)
            B(0, -0.44, 0.053, 0.33, 0.23, 0.46, cream, g=leg)
    tail = G @ M(0, 0.71, -0.73, r=-0.6, a=0.72 * sin(t * (4 + 9 * joy)))
    B(0, 0.31, 0, 0.22, 0.74, 0.23, coat, g=tail)
    B(0, 0.72, 0, 0.24, 0.22, 0.24, cream, g=tail)
    B(0, 1.025, 0.21, 0.91, 0.21, 0.94, teal, g=G)
    B(0, 0.9, 0.714, 0.28, 0.28, 0.09, gold, 1, G)
    head = G @ M(
        0,
        1.55 + 0.05 * sin(t * 4) + bark * 0.13,
        0.38,
        r=0.11 * joy + 0.06 * sin(t * 3),
        b=0.1 * sin(t * 3),
        a=tilt + 0.06 * sin(t * 4),
    )

    def D(*args):
        B(*args, g=head)

    D(0, 0, 0, 1.43, 1.09, 1.02, cream)
    D(-0.35, 0.099, 0.51, 0.69, 0.84, 0.089, mocha, 1)
    D(-0.36, 0.451, 0.5, 0.51, 0.19, 0.07, mocha)
    for i in (-1, 1):
        ear = head @ M(
            0.69 * i,
            0.46,
            -0.01,
            a=i * (0.23 + 0.11 * joy * sin(t * 9) + 0.29 * abs(run)),
        )
        B(0, -0.34, 0, 0.41, 1.02, 0.75, mocha, g=ear)
        B(0, -0.48, 0.39, 0.24, 0.53, 0.052, "ca6e53", g=ear)
        if sleep or t % 3.17 < 0.095:
            D(0.34 * i, -0.04, 0.57, 0.31, 0.048, 0.048, black)
        else:
            D(0.34 * i, 0.038, 0.576, 0.317, 0.375, 0.13, black, 1)
            D(0.34 * i - 0.053, 0.103, 0.644, 0.102, 0.11, 0.037, white, 1)
            D(0.34 * i + 0.036, -0.034, 0.639, 0.041, 0.044, 0.028, white, 1)
        B(
            0,
            0,
            0,
            0.23,
            0.057,
            0.042,
            mocha if i == 1 else cream,
            g=head @ M(0.34 * i, 0.292, 0.565, a=i * (joy * 0.28 - 0.22)),
        )
        D(0.52 * i, -0.19, 0.56, 0.194, 0.059, 0.037, "ff996a")
    D(0, -0.297, 0.585, 0.376, 0.16 + 0.25 * bark, 0.18, black, 1)
    if joy > 0.3 or bark > 0.2:
        D(0, -0.43 - 0.13 * bark, 0.683, 0.22, 0.23 + 0.19 * bark, 0.108, "ff7183", 1)
    for i in (-1, 1):
        D(0.139 * i, -0.217, 0.642, 0.42, 0.27, 0.29, "ffe1ac", 1)
    D(0, -0.113, 0.782, 0.33, 0.18, 0.14, ink, 1)
    D(-0.055, -0.07, 0.843, 0.083, 0.037, 0.026, white, 1)


def heart(G):
    for i in [-1, 1]:
        B(0, 0, 0, 0.33, 0.57, 0.12, red, g=G @ M(i * 0.101, 0, 0, a=-i * 0.76))


def burst(x, y, z, v, size=1):
    if not 0 < v < 1:
        return
    for j in range(64):
        a = j * 2.4
        d = (0.35 + j % 9 * 0.17) * size
        q = 0.118 * size * (1 - v)
        B(
            0,
            0,
            0,
            q,
            q,
            q,
            [ice, light, white, pink][j % 4],
            g=M(
                x + d * sin(a) * v,
                y + (d * cos(a) + 0.79) * v,
                z + sin(3 * a) * size * v,
                a=v * 7 + j,
            ),
        )


def sky():
    B(0, 0, 0, 200, 200, 200, (0, 0, -1))
    for j in range(16):
        B((j % 6 - 2.5) * 6, 4 + j % 4 * 1.94, -20 - j * 0.4, 7, 1.4, 3, "fff2fa", 1)


def village():
    sky()
    B(0, -0.12, -3, 65, 0.22, 58, "ffdb9f")
    B(0, 0.01, -2, 6.3, 0.08, 66, "dd8671")
    for i in range(32):
        z = i * 1.3 - 27
        B(0, 0.056, z, 6, 0.02, 1.244, "ffc48a")
        for k in [-1, 1]:
            B(k * 3.17, 0.1, z, 0.23, 0.23, 1.29, white)
    for j in range(10):
        z = 7 - 4.65 * j
        for k in [-1, 1]:
            x = k * 6.86
            h = 4 + j % 3
            B(x, h / 2, z, 4.6, h, 4.41, [peach, mint, "fbb938", "b09cff"][j % 4])
            for y in [1.25, 3.44]:
                for a in [-1, 1]:
                    B(x - k * 2.31, y, z + a, 0.09, 1.34, 1.32, white)
                    B(x - k * 2.37, y, z + a, 0.06, 1.16, 1.08, teal)
                    B(x - k * 2.42, y, z + a, 0.06, 1.16, 0.075, white)
            B(x, h, z, 4.85, 0.36, 4.63, wood)
            for a in range(8):
                B(
                    x - 2.7 * k,
                    2.37,
                    z + (a - 3.5) * 0.51,
                    1.41,
                    0.18,
                    0.51,
                    red if a % 2 else cream,
                )
            if j % 2 == 0:
                L = M(3.95 * k, 0, z - 1.8, a=-k * 0.08)
                B(0, 2.64, 0, 0.31, 5.55, 0.33, wood, g=L)
                for a in range(8):
                    B(
                        0,
                        0,
                        1.1,
                        0.63,
                        0.21,
                        2.82,
                        "12bb70" if a % 2 else "72ce39",
                        g=L @ M(0, 5.39, 0, b=a * pi / 4, r=0.31),
                    )


def room():
    for j in range(19):
        B(j * 0.68 - 6, -0.09, 0, 0.659, 0.18, 16, "dea176" if j % 2 else "d79069")
    B(0, 3, -3.5, 32, 24, 0.21, "6fd8cb")
    for j in range(17):
        B(j * 0.78 - 6, 3, -3.36, 0.026, 8, 0.03, "9ff2d4")
    B(-0.5, 3, -3.18, 5.3, 3.94, 0.28, white)
    B(-0.5, 3, -2.96, 5, 3.61, 0.16, (0.47, -0.86, 1))
    for j in range(6):
        B(
            -2.59 + j * 0.84,
            1.47,
            -2.81,
            0.83,
            0.88 + 0.61 * sin(2 * j),
            0.13,
            [peach, gold, pink][j % 3],
        )
    for i in [-1, 1]:
        B(-0.5 + i * 0.9, 3, -2.62, 0.12, 3.7, 0.1, white)
        for j in range(3):
            B(
                -0.5 + i * (2.61 - j * 0.21),
                2.98,
                -2.61,
                0.23,
                4.45,
                0.22,
                "ff765a" if j % 2 else "ffac77",
            )
    B(-0.5, 3.44, -2.61, 5, 0.12, 0.12, white)
    B(0, 0.54, 0, 4.4, 1.01, 4.4, wood)
    B(0, 1.09, 0, 4.55, 0.52, 4.54, white)
    B(0, 1.22, 1.24, 4.59, 0.51, 2.28, "1c9dbf")
    for j in range(9):
        B(0.51 * j - 2.04, 1.34, 1.26, 0.19, 0.31, 2.3, mint)
    B(0, 1.35, -0.84, 3.96, 0.45, 1.95, "fff0bb", 1)
    for k in [-1, 1]:
        B(k * 3.25, 0.73, -0.89, 1.45, 1.46, 1.45, wood)
        B(k * 3.25, 1.89, -0.89, 0.16, 0.91, 0.16, gold)
        B(k * 3.25, 2.44, -0.89, 1, 0.84, 1, light)


def cache(fn):
    global objs
    objs = [[], []]
    fn()
    return objs


town = cache(village)
bed = cache(room)


def load(cache):
    for target, source in zip(objs, cache):
        target.extend(source)


def car(G):
    def C(*a):
        B(*a, g=G)

    C(0, 0.62, 0, 2.79, 0.66, 4.97, red)
    C(0, 0.88, 0, 2.66, 0.34, 4.7, "ff3028")
    C(0, 1.25, -0.37, 2.34, 0.69, 2.44, ink)
    C(0, 1.62, -0.48, 2.31, 0.137, 2.36, red)
    C(0, 1.3, 0.861, 2.22, 0.48, 0.04, "274e76")
    C(0, 0.54, 2.51, 1.49, 0.23, 0.11, ink)
    C(0, 1.93, -2.01, 2.98, 0.1, 0.58, red)
    for i in [-1, 1]:
        C(0.94 * i, 0.81, 2.51, 0.67, 0.17, 0.1, light)
        C(i * 0.79, 1.46, -2, 0.12, 0.92, 0.16, ink)
        C(i * 1.21, 1.21, -0.3, 0.13, 0.15, 2.04, red)
        for z in [-1.6, 1.58]:
            C(1.36 * i, 0.49, z, 0.43, 1.07, 1.07, black, 1)
            C(1.57 * i, 0.49, z, 0.05, 0.63, 0.63, white, 1)


def teacher(G):
    kid(G, True, wave=0.87 if t < 10 else 0, sad=int(t > 10))
    for i in [-1, 1]:
        for j in [-1, 1]:
            B(0.33 * i, 2.4 + 0.21 * j, 0.83, 0.55, 0.036, 0.075, black, g=G)
            B(0.33 * i + j * 0.254, 2.4, 0.82, 0.043, 0.42, 0.065, black, g=G)


def school():
    B(0, 2, -2, 12, 7, 0.34, "ffba79")
    B(0, 2.45, -1.71, 7, 3.17, 0.27, wood)
    B(0, 2.45, -1.54, 6.76, 2.91, 0.12, "18625e")
    B(0, -0.12, 0, 13, 0.23, 12, "df9874")
    for j in range(4):
        B(-2.24, 1.78 + j * 0.39, -1.45, 1.17 - 0.15 * j, 0.046, 0.04, cream)
    for i in [-1, 1]:
        B(i * 1.61, 0.48, 1.46, 1.53, 0.94, 1.11, wood)
        B(i * 1.61, 0.96, 1.46, 1.67, 0.13, 1.21, "ffcd85")
        for j in range(3):
            B(i * 1.6, 1.1 + 0.14 * j, 1.44, 1.02, 0.13, 0.66, [mint, red, blue][j])


def desk():
    B(0, 0, -0.41, 11, 11, 0.4, wood)
    for i in range(9):
        B(i * 1.33 - 5.32, 0, -0.22, 1.3, 11, 0.14, "cb8053" if i % 2 else "e69c62")
    G = M(0.21, 0.19, 0, a=-0.12)
    B(0, 0, 0, 2.84, 3.7, 0.14, teal, g=G)
    B(0.06, 0, 0.1, 2.57, 3.49, 0.12, cream, g=G)
    for i in range(15):
        B(0.1, 1.36 - 0.2 * i, 0.173, 2.19, 0.013, 0.012, "8ac4cf", g=G)
        B(-1.28, 1.36 - 0.2 * i, 0.178, 0.34, 0.056, 0.1, ink, g=G)
    for i in range(4):
        B(-1.79, 0.96 - i * 0.28, 0.05, 0.45, 0.16, 0.32, [red, pink, mint, gold][i])


def pencil(G):
    for y, h, w, k in [
        (0, 2.41, 0.164, gold),
        (1.19, 0.21, 0.186, "7ad6cf"),
        (1.38, 0.19, 0.171, pink),
        (-1.24, 0.18, 0.13, skin),
        (-1.4, 0.17, 0.062, ink),
    ]:
        B(0, y, 0, w, h, w, k, g=G)


def kennel():
    for i in range(12):
        for j in range(7):
            B(
                (i - 6) * 1.18,
                0.5 * j + 0.15,
                -3,
                1.15,
                0.48,
                0.11,
                "6991ac" if (i + j) % 2 else "88abc6",
            )
    B(0, -0.14, 0, 13, 0.27, 14, "857796")
    for i in (-1, 1):
        for j in range(11):
            B(i * 2.41, 1.87, -2.74 + 0.55 * j, 0.095, 4, 0.096, steel)
            B(i * 2.38, 1.86, -2.74 + 0.55 * j, 0.03, 4, 0.032, "c7edff")
        B(i * 2.39, 3.78, 0, 0.22, 0.22, 6, ink)
    B(0, 0.12, 0, 3.45, 0.25, 2.93, "bc5d61")
    for j in range(7):
        B(0.49 * j - 1.47, 0.239, 0, 0.19, 0.06, 2.91, "ff9862")
    B(-1.58, 0.28, -1.52, 0.9, 0.46, 0.89, teal)
    B(-1.57, 0.53, -1.52, 1, 0.05, 1, ice)
    B(0, 3.87, -2.81, 9, 1.33, 0.45, "416677")


def scene():
    p["dusk"].value = 0.0
    if t < 4.34:
        load(bed)
        v = E(0.05, 0.93)
        dog(M(0, 1.56, -0.62, 0.99, b=-0.12), tilt=0.28 * sin(t * 4))
        a = E(0.34, 2.1)
        cam(
            (-0.15 + 0.78 * a, 3.21 + 1.38 * a, 2.48 + 3.61 * a),
            (0, 3.06 - 0.52 * a, -0.1),
            1.56,
            0.07 * sin(t * 3),
        )
        burst(0, 2.36, 0.59, E(1.23, 2.45), 2)
        for i in [-1, 1]:
            heart(
                M(
                    i * 1.41,
                    3.45 + 0.28 * sin(4 * t + i),
                    -0.33,
                    0.58 + 0.27 * v,
                    a=i * 0.24,
                )
            )
    elif t < 6.24 or 9.75 <= t < 14.53:
        load(town)
        q = E(11.76, 13.66)
        shadow(0, 0.075, 0, 3.47 * (1 - q), 5.52)
        if q < 0.999:
            car(M(0, 0.06 + q * 0.93, 0, 1 - q, b=0.22 + q * 1.8))
        burst(0, 1.31, 0, E(11.85, 14.36), 2.4)
        if t < 7:
            cam((-3.78 + 3 * E(4.4, 6.4), 1.49, 7.63), (0, 1, 0), 1.32, -0.11)
        else:
            kid(M(1.29, 0.09, -1.19), sad=q, wave=0.64 * (1 - q))
            cam(
                (4.84 - 3.77 * E(10, 14.17), 3.11, 6.9 - E(11, 14) * 3.03),
                (0.36 + q, 0.99 + q * 0.95, -q),
                1.45,
            )
    elif t < 8.04 or 16.79 <= t < 18.93:
        school()
        teacher(M(0, 0, 0))
        if t < 9:
            for i in range(68):
                y = (i * 0.75 - 3.1 * t) % 6 - 0.38
                G = M(
                    sin(i * 2.41) * 2, y, 1.45 * cos(i * 2.41), a=i + t * 3, r=i * 3 + t
                )
                B(0, 0, 0, 0.69, 0.32, 0.035, "67de6a", g=G)
                B(0, 0, 0.024, 0.22, 0.22, 0.04, "1d8d4a", 1, G)
        cam(
            (0.45 * sin(3 * t), 2.26, 5.65 if t < 9 else 5.67 - 2.53 * E(16.8, 18.97)),
            (0, 1.99, 0),
            1.5,
        )
    elif t < 9.75:
        load(town)
        cam((0.47 * sin(t * 3), 2.86, 3.49), (0, 2.4, 0))
        kid(M(0, 0, 0), sad=1, look=-0.19)
        for j in range(3):
            B(1.15 - j * 0.15, 2.8 - 0.28 * j, 0.39, 0.076, 0.21, 0.09, ice, 1)
    elif t < 16.79:
        load(town)
        z = -3.64 + (t - 14.53) * 2.61
        shadow(0, 0.09, z, 1.7, 1.14)
        kid(
            M(0, 0.14 + 0.086 * abs(sin(t * 10)), z, b=0.15),
            run=0.76 * sin(t * 10),
            sad=1,
        )
        B(0.98, 0.8, z, 0.55, 0.59, 0.34, wood)
        cam((-1.43, 1.1, 5.95 + z), (0, 1.69, z), 1.52)
    elif t < 30.41:
        load(bed)
        a = E(18.9, 21.9)
        kid(
            M(-0.85, 1.16, -0.79, 0.86, b=-0.33),
            sad=E(25, 27.39),
            look=-0.26,
            shut=t < 19.65,
        )
        dog(M(0.69, 1.49, 0.32, 0.831, b=0.32 * sin(t * 2)), tilt=0.26 * sin(t * 3))
        if t < 21.9:
            cam(
                (-0.8 + 1.42 * a, 4.67 - 0.95 * a, 6.42 - 1.11 * a),
                (0, 2.53, 0),
                1.63,
                0.09 - 0.16 * a,
            )
        elif t < 25.18:
            cam(
                (1.42 - 0.93 * E(22, 25), 2.69, 3.72 - 0.67 * E(22, 25)),
                (0.7, 2.65, 0.48),
            )
            for i in range(4):
                v = ((t - 22) * 0.68 + i * 0.27) % 1
                heart(
                    M(
                        0.71 + 0.68 * sin(i * 4),
                        3 + v,
                        0.62,
                        0.42 * (1 - v),
                        a=0.19 * sin(t * 3 + i),
                    )
                )
        elif t < 27.34:
            cam((-1.26, 3.11, 2.14), (-0.79, 3.09, -0.77), 1.6, -0.12)
        else:
            cam((1.12 * sin(t * 2), 3.15, 5.15), (0, 2.72, 0), 1.68)
    elif t < 32.29:
        load(bed)
        v = E(30.41, 32.31)
        kid(M(2.99, 0.09, 2.8 * v), run=sin(12 * t), sad=1)
        cam((3.41, 1.73, 6.8), (2.94, 1.78, 1))
    elif t < 40.89:
        # Un archipiélago imaginario pierde piezas al sonar el teléfono.
        sky()
        B(0, -0.21, 0, 55, 0.33, 44, "24d4ca")
        q = E(37.56, 40.53)
        for j in range(43):
            B(
                sin(j * 6.81) * 10,
                0.011,
                cos(j * 8.4) * 9 + 0.46 * sin(t * 2 + j),
                1.1,
                0.049,
                0.15,
                ice,
            )
        G = M(
            0,
            0.39 + 0.08 * sin(t * 4),
            0,
            max(0.001, 1 - q),
            a=0.092 * sin(t * 4),
            b=0.38 * sin(t * 1.53),
        )
        B(0, 0, 0, 3.62, 0.74, 1.84, "ef584d", g=G)
        for i in [-1, 1]:
            B(i * 1.82, 0.22, 0, 0.76, 0.48, 1.77, peach, g=G)
            B(i * 1.82, 0.5, 0, 0.19, 0.76, 0.19, wood, g=G)
        B(-0.81, 2.02, -0.44, 0.12, 3.91, 0.13, wood, g=G)
        for j in range(10):
            l = 0.16 * j + 0.11
            B(
                -0.95 - l / 2,
                3.64 - j * 0.28,
                -0.46,
                l,
                0.287,
                0.14,
                cream if j % 3 else gold,
                g=G,
            )
        B(-0.38, 3.99, -0.39, 0.91, 0.37, 0.16, red, g=G)
        kid(G @ M(0.71, 0.41, 0, 0.78), wave=0.8)
        dog(G @ M(-0.68, 0.41, 0.27, 0.53))
        burst(0, 1.7, 0, E(37.66, 40.84), 2.61)
        for i in range(5):
            z = (i * 3 + t * 1.76) % 14 - 9
            B(
                3.4 * sin(i * 7 + 0.18),
                3.89 + cos(t + i),
                z,
                0.5,
                0.28,
                0.21,
                "ff9bd9",
                1,
            )
        if t < 34.51:
            cam((1.86, 2.32, 4.24), (0.72, 2.31, 0), 1.55, 0.11)
        else:
            a = E(34.5, 39)
            cam(
                (-3.8 + 6.3 * a, 2.95 + 2 * a, 7.97), (0, 1.91, 0), 1.46, -0.11 * sin(t)
            )
        if t > 37.82:
            v = E(37.82, 38.83)
            G = M(1.32 + 0.053 * sin(t * 61), -3 + 4 * v, 2.3, a=-0.17, b=0.23)
            B(0, 0, 0, 1.21, 2.06, 0.17, black, g=G)
            B(0, 0, 0.098, 1.09, 1.86, 0.05, blue, g=G)
            for j in range(3):
                B(
                    0,
                    0.43 - 0.46 * j,
                    0.153,
                    0.88,
                    0.32,
                    0.075,
                    white if j != 1 else mint,
                    g=G,
                )
            B(0.46, 0.81, 0.26, 0.42, 0.42, 0.1, red, 1, G)
    elif t < 42.87:
        desk()
        pencil(M(0.37, 0.01, 0.32, a=0.46))
        cam((0.32, 1.23, 5.22 - 1.11 * E(41, 42.8)), (0, 0.1, 0), 1.56, -0.12)
    elif t < 47.84:
        desk()
        q = E(44.83, 47.29)
        v = E(42.93, 43.94)
        G = M(-1.76 + 1.45 * v, -0.78, 0.88, a=-0.18 + 0.27 * sin(3 * t))
        B(0, -1.5, 0, 0.91, 2.4, 0.53, gold, g=G)
        hand(G, 1, q)
        a = E(46.02, 46.64)
        pencil(
            M(-0.31 + 0.93 * a, -0.78, 0.88, a=(-0.18 + 0.27 * sin(3 * t)) * (1 - a))
            @ M(0.11, 0.54 - 0.45 * a, -0.26 - a * 0.27, a=1.32 - 0.79 * a)
        )
        cam(
            (0.27 * sin(t * 3), 0.46, 4.26 - 0.75 * E(43, 45.3) + 0.51 * q),
            (-0.23, -0.19, 0.76),
            1.65,
            0.082 * sin(t * 3),
        )
    elif t < 55.39:
        load(bed)
        bark = max(0, sin((t - 47.95) * 12))
        if t < 50.53:
            dog(M(0, 1.51, 0.31), 0.04, bark=0.88 * bark, tilt=0.1 * sin(t * 6))
            cam((0.51 * sin(t * 3), 3, 4.43 - 0.87 * E(48, 50)), (0, 2.79, 0.55))
        elif t < 51.85:
            dog(M(0, 1.51, 0.35), 0.92, bark=bark)
            G = M(-0.28, 2.28, 1.93, 0.61, a=-1.18)
            hand(G, 1, 0.68)
            B(0, -1, 0, 0.84, 1.48, 0.42, gold, g=G)
            cam((0.83, 3.24, 4.6), (0, 2.73, 1.12))
        else:
            kid(M(-0.55, 1.14, -0.74, 0.94), sad=1, lost=0.91, shut=53.92 < t < 54.53)
            dog(M(0.48, 1.47, 0.32, 0.78, b=2.39), 0.3, tilt=0.14 * sin(17 * t))
            B(-0.12, 2.61, -0.036, 0.69, 0.21, 0.28, gold, g=M(a=0.066 * sin(13 * t)))
            cam((0.58, 3.17, 4.82 - 1.31 * E(52.72, 55.39)), (-0.32, 2.82, 0))
    elif t < 59.39:
        load(bed)
        a = E(55.67, 59.18)
        kid(M(0, 1.49, 0.04, max(0.001, 1 - E(58.08, 59.39))), sad=1, lost=1, look=-0.2)
        burst(0, 3, 0.48, E(57.88, 59.37), 2)
        cam((0.31 * sin(t), 3.84, 3.18 + 2.33 * a), (0, 3.69 - 0.74 * a, 0), 1.6)
        p["dusk"].value = a
    else:
        v = E(63.71, 65.86)
        p["dusk"].value = 1 - v
        B(0, 3, -4, 32, 24, 0.12, "617594")
        kennel()
        dog(
            M(0, 0.28, 0, b=0.16 * sin(t * 3)),
            0.09 + 0.91 * v,
            tilt=0.28 * cos(t * 2.6),
            sleep=t < 60.51,
        )
        for i in [-1, 1]:
            for j in range(4):
                B(i * (0.48 + j * 0.71 + 3.5 * v), 1.66, 2, 0.092, 4, 0.12, steel)
        if t < 63.6:
            cam(
                (0.31 * sin(t * 2), 1.61, 3.45 + 3 * E(59.36, 63.53)),
                (0, 1.49, 0.33),
                1.56,
            )
        elif t < 66.86:
            sky()
            kid(M(0, 0.03, 4.91, b=pi), wave=0.46)
            for i in [-1, 1]:
                B(i * (1.5 + 2.92 * v), 2.14, 3.42, 3, 5, 0.17, teal)
            cam((0.1, 1.34, 1.05), (0, 1.83, 4.89), 1.39)
        else:
            kid(M(-0.81, -0.19, -0.82, 0.91, b=-0.51), hold=0.65)
            dogpos = E(66.9, 68.8)
            heart(M(0.73, 2.69 + 0.22 * dogpos, 0.04, 0.76, a=-0.18))
            cam((0.45, 2.26, 5.7 - 0.63 * dogpos), (-0.21, 1.58, 0.27), 1.58)


subs = """0 En mi mundo,
.92 si sueñas con algo,
2 aparece al lado|de tu cama
3.34 cuando despiertas.
4.51 Mi vecino soñó|con un Ferrari
6.2 y mi profesora|con un millón
7.38 de dólares.
8.13 Pero había un|pequeño problema…
9.88 En cuanto olvidabas
11 lo que habías soñado,
12 aquello que|había aparecido
13.36 desaparecía.
14.61 Por eso mi vecino
15.43 terminó caminando|al trabajo.
16.88 Y mi profesora
17.53 sigue siendo|profesora.
19 Una mañana,
19.85 desperté con|un cachorro
21 encima de|mi almohada.
22.34 Era exactamente
23.36 el perro que|siempre había querido.
25.26 Pero había|algo extraño…
26.9 Por más que|lo intentaba,
28.29 no recordaba haber|soñado con él.
30.52 Salí corriendo|a buscar un cuaderno.
32.4 Mi mamá|siempre decía
33.68 que al despertar,
34.66 los recuerdos de|nuestros sueños
36.36 son tan frágiles
37.82 que cualquier|distracción
39.34 puede hacernos|olvidarlos.
40.93 Tenía que escribirlo
41.94 antes de perderlo.
43.25 Pero cuando|agarré el lápiz…
44.98
45.18 ¡Mis dedos
46.06 estaban|desapareciendo!
47.95 El cachorro|empezó a ladrar
49.13 desesperadamente.
50.61 Me lamía las manos,
51.77 me mordía la camiseta
53.09 y trataba de mantener|los ojos abiertos.
55.48 Y entonces|lo entendí.
57.1 Yo nunca había soñado|con tener un perro.
59.43 Era un perrito|abandonado
61.14 que había soñado
62.09 con tener|una familia.
63.22
64.92 Mamá… ¿podemos|adoptar a ese?
66.92"""


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
    )


def render(T):
    global objs, t
    t = T
    objs = [[], []]
    f.clear()
    scene()
    im = Image.fromarray(draw())
    for v in [18.96, 32.29, 40.89, 59.39, 63.6]:
        u = abs(t - v)
        if u < 0.19:
            im = Image.blend(
                im,
                Image.new("RGB", (W, H), "#150f25" if v == 63.6 else "#fff7ce"),
                1 - u / 0.19,
            )
    D = ImageDraw.Draw(im)
    start, msg = next(
        (float(x.partition(" ")[0]), x.partition(" ")[2])
        for x in reversed(subs.splitlines())
        if float(x.partition(" ")[0]) <= t
    )
    if msg:
        for j, l in enumerate(msg.split("|")):
            hi = j or "|" not in msg
            size = int(W * (0.083 if hi else 0.07))
            F = font(size)
            F = font(int(size * min(1, 0.827 * W / F.getlength(l))))
            for off in [0.003, 0]:
                D.text(
                    (
                        W * 0.484,
                        H * ((0.135 if 43 < t < 47.84 else 0.712) + j * 0.052 + off),
                    ),
                    l,
                    font=F,
                    anchor="mm",
                    fill="#20152c" if off else "#ffe463" if hi else "white",
                    stroke_width=int(0.0066 * W),
                    stroke_fill="#20152c",
                )
    return im


if __name__ == "__main__":
    if "check" in sys.argv:
        sheet = Image.new("RGB", (1080, 1920))
        for i, v in enumerate(
            [
                0,
                3.3,
                5.4,
                7.2,
                8.5,
                11,
                12.87,
                14.28,
                15,
                18.4,
                19.21,
                21.27,
                23.21,
                26.3,
                29,
                31.74,
                33,
                36.75,
                38.58,
                40.45,
                42,
                43.46,
                44.9,
                45.6,
                46.38,
                47.26,
                48.58,
                51.13,
                52.29,
                54.4,
                56.22,
                58.68,
                60,
                62.9,
                65.99,
                68.2,
            ]
        ):
            sheet.paste(render(v).resize((180, 320)), (180 * (i % 6), 320 * (i // 6)))
        sheet.save("check.jpg", quality=94)
    else:
        for i in range(69 * 30):
            sys.stdout.buffer.write(render(i / 30).tobytes())
