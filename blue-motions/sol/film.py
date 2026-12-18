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
in vec3 pos,nor,col;in mat4 model; uniform mat4 vp;out vec3 n,q,w,C;
void main(){w=(model*vec4(pos,1)).xyz;gl_Position=vp*vec4(w,1);n=mat3(model)*nor;q=pos;C=col;}""",
    fragment_shader="""#version 330
in vec3 n,q,w,C;uniform vec3 eye;uniform float t,space;uniform vec3 sun;uniform float power,day;out vec4 o;
void main(){
vec3 a=C,N=normalize(n),V=normalize(eye-w);float rim=pow(1.-abs(dot(N,V)),3.);
if(a.r<0.){
vec3 d=normalize(q);float u=atan(d.z,d.x)+t*.6,v=d.y;
float k=sin(4.*u+5.*v)+cos(9.*v-u)+sin(8.*u-13.*v)*.55+sin(23.*u+21.*v)*.22;
a=k>.46?vec3(.22,.87,.39):vec3(.03,.4,.98);
if(abs(v)>.91||sin(26.*v+sin(u*5.)*2.)+cos(6.*u+v*9.)>1.42)a=vec3(1);a+=rim*vec3(.2,.9,1.);
}
float l=dot(N,normalize(vec3(-.55,.83,.55)));
vec3 rgb=a*(vec3(.62,.64,.78)+max(l,0.)*vec3(.52,.47,.38)+N.y*.1)+rim*vec3(.08,.16,.24);
if(C.g<0.)rgb=vec3(C.x,abs(C.y),C.z);
if(C.b<0.){rgb=mix(vec3(.97,.9,.73),vec3(.04,.58,1.),smoothstep(-.16,.52,-V.y));rgb=mix(rgb,vec3(.025,.014,.11)+vec3(.21,.04,.33)*pow(.5+.5*sin(V.y*6.+V.x*4.+t*.35),5.),space);}

float d=distance(w,sun);
if(C.g>=0. && C.b>=0. && C.r>=0.){
rgb*=mix(vec3(.51,.62,.91),vec3(1.12,.91,.74),day);
rgb+=vec3(1.,.43,.095)*power*.43*(.12+max(0.,dot(N,normalize(sun-w))))/(.7+.55*d*d);
rgb+=rim*vec3(.05,.17,.25);
}
vec3 horizon=mix(vec3(.25,.39,.69),vec3(1.,.69,.4),day);
if(C.b<0.)rgb=mix(horizon,mix(vec3(.015,.013,.11),vec3(.26,.31,.76),day),smoothstep(-.15,.53,-V.y));
else rgb=mix(rgb,horizon,smoothstep(7.,86.,distance(eye,w))*.86);
if(C.r<0.){
float g=sin(q.x*24.+t*5.)*cos(q.y*32.-q.z*14.+t*4.);
rgb=mix(vec3(1.,.32,.015),vec3(1.,1.,.79),clamp(dot(N,V)+g*.13,0.,1.))*C.g;
}
rgb+=vec3(1.,.41,.06)*power*.023/(.42+pow(length(cross(V,eye-sun)),2.))*step(0.,dot(V,eye-sun))*step(d-.1,length(w-eye)+distance(eye,sun));
o=vec4(rgb,1);}""",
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


def orb(x, y, z, r=1, pow=3):
    p["sun"].value = (x, y, z)
    p["power"].value = pow
    box(x, y, z, r, r, r, (-1, min(1, pow * 0.35 + 0.23), 0), 1)
    for i in range(42):
        a = i * 2.4 + t * (1 + i % 3)
        v = (t * 0.82 + i * 0.361) % 1
        box(
            x + 0.54 * r * sin(a) * (1 + v),
            y + r * (v - 0.4),
            z + 0.48 * r * cos(a),
            0.024 * r,
            0.055 * r,
            0.022 * r,
            light,
        )


def kid(G, girl=False, run=0, hold=0, sad=0, look=0, shut=0, wave=0):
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
            (-0.83, 0.3, skin if girl else steel),
        ]:
            box(0, y, 0, 0.41, h, 0.5, k, g=L)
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


def city():
    random.seed(2)
    for i in range(86):
        x = random.choice([-1, 1]) * random.uniform(6.6, 43)
        z = random.uniform(-51, 12)
        y = random.uniform(-7, 28)
        if z > 0 and abs(x) < 11:
            continue
        box(
            x,
            y - 31,
            z,
            5,
            62,
            5,
            random.choice(["363872", "212660", "413266", "294684"]),
        )
        box(x, y, z, 5.18, 0.32, 5.18, "abcffa")
        box(x, y + 1, z, 0.14, 2, 0.14, steel)
        box(x, y + 2, z, 0.18, 0.2, 0.18, hot)
        for j in range(25):
            box(
                x,
                y - 1 - j * 1.65,
                z,
                5.04,
                0.45,
                5.04,
                random.choice(["4872aa", "253469", "479ac3", ice if j % 3 else light]),
            )
        box(x + 2, y - 20, z + 2.54, 0.15, 36, 0.06, ice if i % 2 else hot)


def wild():
    random.seed(14)
    for i in range(95):
        x = random.uniform(-55, 55)
        z = random.uniform(-62, -13)
        h = random.uniform(6, 23)
        L = M(x, -9, z, a=0.785)
        box(0, 0, 0, h, h, 10, "536398", g=L)
        box(h * 0.38, h * 0.38, 0, h * 0.26, h * 0.26, 10.1, "defaff", g=L)
    for i in range(74):
        x = random.choice([-1, 1]) * random.uniform(7.8, 20)
        z = random.uniform(-36, 2)
        L = M(x, -2, z, random.uniform(0.7, 2))
        box(0, 1, 0, 0.42, 3, 0.42, steel, g=L)
        for j in range(4):
            a = 2.8 - 0.6 * j
            box(0, 2 + j, 0, a, 1, a, "126284", g=L)
            box(0, 2.49 + j, 0, a + 0.04, 0.26, a + 0.04, "dcfcff", g=L)


def cache(fn):
    global objs
    objs = [[], []]
    fn()
    return objs


C = cache(city)
F = cache(wild)


def load(A):
    for a, b in zip(objs, A):
        a.extend(b)


def snow(speed=0):
    random.seed(33)
    for i in range(380):
        x = random.uniform(-10, 10) + sin(i + t)
        y = (random.random() * 17 - t * (1.2 + i % 3)) % 17 - 4
        z = (random.random() * 24 - t * speed) % 24 - 19
        r = 0.015 + 0.026 * (i % 4) / 3
        box(x, y, z, r, r + speed * 0.002, r + speed * 0.016, (0.78, -0.89, 1))


def drone(x, y, z):
    G = M(x, y + 0.29 * sin(x + t * 5), z, a=0.26 * sin(t * 4 + x))
    box(0, 0, 0, 1.5, 0.8, 1, steel, g=G)
    box(0, 0, 0.55, 1.05, 0.19, 0.1, hot, g=G)
    for i in (-1, 1):
        box(i * 1.05, 0, 0, 0.61, 0.52, 0.89, "869fc2", g=G)
        box(i * 1.05, -0.34, 0, 0.38, 0.16, 0.6, ice, g=G)
        box(0, 0, 0, 1.57, 0.07, 0.19, white, g=G @ M(i * 1.05, 0.37, 0, b=t * 37))


def blast(x, y, z, u):
    if not 0 < u < 1.65:
        return
    random.seed(44)
    for i in range(65):
        a = i * 2.4
        d = random.uniform(2, 9) * u
        r = random.uniform(0.22, 1.25) * (1 - u * 0.5)
        box(
            0,
            0,
            0,
            r,
            r,
            r,
            random.choice([hot, light, "ff6510", steel]),
            g=M(
                x + sin(a) * d,
                y + cos(a) * d + 3 * u - 3 * u * u,
                z + sin(i) * d,
                a=8 * u + i,
            ),
        )
    for i in range(8):
        r = (0.3 + u) * 3
        box(
            x + sin(i * 4) * u * 3,
            y + u * (i * 0.62),
            z - i * 0.23,
            r,
            r,
            r,
            (-1, max(0.1, 1 - u), 0),
            1,
        )


def machine():
    for i in range(18):
        G = M(0, 0, 0, b=i * pi / 9)
        box(0, 4, -9, 2.9, 18, 1, steel, g=G)
        box(0, 4, -8.46, 0.15, 15, 0.12, hot if t > 16 else ice, g=G)
    for j in range(3):
        G = M(0, 2.35, 0, r=0.4 * sin(t + j), b=t * 1.22 + j)
        for i in range(32):
            L = G @ M(a=i * pi / 16)
            box(
                0,
                2 + j * 0.33 + E(15, 16) * 3 if t > 14 else 2 + j * 0.33,
                0,
                0.48,
                0.2,
                0.26,
                "b68b5d",
                g=L,
            )
            box(
                0,
                2 + j * 0.33 + E(15, 16) * 3 if t > 14 else 2 + j * 0.33,
                0.14,
                0.29,
                0.1,
                0.04,
                light,
                g=L,
            )
    box(0, -0.55, 0, 18, 1, 18, "303360")


def room(warm):
    for i in range(17):
        box(i * 0.55 - 4.4, 1, -2, 0.54, 9, 0.3, "805263" if warm else "41496d")
    for x in [-2.95, 2.95, 0]:
        box(x, 2.6, -1.71, 0.13, 4, 0.2, "805679")
    for y in [0.6, 2.6, 4.6]:
        box(0, y, -1.71, 6, 0.14, 0.22, "875768")
    box(0, 2.6, -1.82, 6, 4, 0.05, (1, -0.74, 0.4) if warm else "599cc7")
    for i in range(10):
        box(
            i * 0.6 - 2.7,
            1,
            -1.77,
            0.54,
            1.24 + 0.64 * sin(i * 3.8),
            0.06,
            "ba685e" if warm else "345991",
        )
    for x in [-3, 3]:
        for i in range(4):
            box(
                x + i * 0.22 - 0.3,
                2,
                -1.38,
                0.31,
                6,
                0.4,
                "a44568" if i % 2 else "c95468",
            )
    box(0, 0, 0, 11, 0.2, 8, "663456")


def chase(u):
    global h
    load(C)
    for i in range(2):
        drone((-1) ** i * (2.1 + sin(t * 3 + i)), 4 + i, -5 - i * 3 + sin(t * 3))
    box(0, -0.38, -14 + u * 8, 9, 0.74, 28, steel)
    for i in range(14):
        for k in [-1, 1]:
            box(3.3 * k, 0.02, (i * 2 + u * 8) % 28 - 28, 0.14, 0.06, 1.65, ice)
    h = (
        0.13 * abs(sin(t * 10))
        + 1.2 * E(2.16, 2.83) * (1 - E(2.83, 3.6))
        + 1.12 * E(18.32, 19.28)
    )
    kid(M(0, h, 0, r=0.09), run=0.94 * sin(t * 10), hold=1)
    orb(0, h + 1.5, 1, 1.04)
    snow(11)


def summit():
    load(F)
    box(0, -2, 0, 8, 4, 7, "badaff")
    box(0, -0.08, 0, 8.1, 0.16, 7.1, "edffff")
    for i in range(9):
        box(sin(i * 3) * 3, -0.03, -2 + sin(i * 5), 0.64, 0.23, 0.54, "c7dbfa")
    snow()


def scene():
    p["t"].value = t
    p["day"].value = 0.0
    p["power"].value = 0.0
    p["sun"].value = (0.0, 0.0, 0.0)
    box(0, 0, 0, 600, 600, 600, (0, 0, -1))
    if t < 3.9:
        chase(t - 2.7)
        blast(-1, 1, -4, t - 1.56)
        a = E(0, 1.55)
        b = E(2.55, 3.9)
        cam(
            ((1 - b) * (-0.4 + 2.26 * a), 1.84 - 0.03 * a, 4.24 + 1.47 * a - 4.42 * b),
            (0, 1.57 + 0.15 * a + h * 0.79, 0.6),
            1.58,
            0.15 * sin(t * 2) + b * 1.8,
        )
    elif t < 5.55:
        load(C)
        snow()
        p["day"].value = 0.28
        box(0, -0.3, -8, 32, 0.58, 70, "badfff")
        for i in range(11):
            x = (-1) ** i * 3.4
            z = -i * 3
            box(x, 0.58, z, 2, 1.15, 3.9, steel)
            box(x, 1.36, z, 1.83, 0.68, 2.21, "5984ab")
            box(x, 1.76, z, 1.92, 0.19, 2.3, white)
            box(x, 2, z - 2, 0.1, 4, 0.1, steel)
            box(x, 4, z - 2, 0.46, 0.41, 0.48, light)
        cam(
            (1, 12 - 10 * E(3.7, 5.9), 7 - 7 * E(3.7, 5.9)),
            (0, 3, -24),
            1.5,
            0.13 * (5.55 - t),
        )
    elif t < 8.94:
        machine()
        orb(0, 2.35, 0, 3.26 - 1.7 * E(6, 8), 4)
        a = E(5.45, 8.9)
        cam((2 * sin(t * 2), 1 + 3 * a, 8 - 5.5 * a), (0, 2.35, 0), 1.45, 0.4 - a * 0.8)
    elif t < 10.36:
        room(False)
        box(0, 2.1, 0, 2.4, 3, 0.7, steel)
        box(0, 2.1, 0.37, 2.14, 2.7, 0.08, "526781")
        box(0, 2.52, 0.44, 1.8, 0.82, 0.1, black)
        for i in range(6):
            box(
                -0.65 + i * 0.26,
                2.5,
                0.53,
                0.19,
                0.43,
                0.1,
                hot if i == 0 and t < 9.65 else "3a1d3b",
            )
        box(0, 1.55, 0.44, 1.25, 0.14, 0.15, black)
        v = E(9, 9.7)
        box(0, 1.55, 1.49 - 1.32 * v, 0.84, 0.106, 0.84, gold, 1)
        cam((0.44, 2.4, 4.3 - v), (0, 2.04, 0))
    elif t < 12.75:
        room(False)
        box(0, 0.5, 0, 4, 1, 3.4, steel)
        box(0, 1.08, 0, 3.89, 0.24, 3.34, white)
        kid(M(0.044 * sin(39 * t), 0.61, 0.1, 0.82, r=-0.09), True, sad=1, look=-0.16)
        box(0, 1.31, 1.1, 3.94, 1.12, 1.77, "4c59bf")
        for i in range(7):
            box(i * 0.6 - 1.8, 1.88, 1.1, 0.11, 0.04, 1.77, "97eafc")
        p["sun"].value = (1, 3, 2)
        p["power"].value = 4 * (1 - E(10.6, 10.98))
        cam((0.64 * sin(t * 2), 2.51, 5.25 - 1.66 * E(10.3, 12.8)), (0, 2.27, 0))
    elif t < 14.04:
        for i in range(13):
            z = (i * 2 + t * 9) % 26 - 20
            box(0, -0.17, z, 8, 0.32, 2, "323564")
            for k in [-1, 1]:
                box(k * 3, 2, z, 0.38, 6, 0.4, steel)
                box(k * 2.76, 2, z, 0.15, 5, 0.18, hot)
            box(0, 0.1, z, 5.8, 0.045, 0.04, hot)
        y = 1.24 * sin(pi * sat((t - 12.93) / 0.96))
        kid(M(0, y, 0, r=0.19), run=sin(t * 11))
        cam((1.2 * sin(t * 4), 1.4, 5.33), (0, 1.59 + y * 0.74, 0), 1.55, -0.16)
    elif t < 16.07:
        machine()
        orb(0, 2.35, 0, 1.6, 3)
        kid(M(-1.38, 0, 2, 0.74, b=pi + 0.42), hold=1)
        cam(
            (-0.25 + 0.81 * E(14, 16), 3.42, 7.6 - 1.7 * E(14, 16)),
            (-0.45, 2.22, 0),
            1.54,
            0.1,
        )
    elif t < 17.93:
        machine()
        kid(M(0, 0, 1), hold=1)
        orb(0, 1.49, 1.92, 1.08)
        cam((sin(t * 3), 2, 6.23 - 1.64 * E(16, 18)), (0, 1.8, 1), 1.56, -0.13)
    elif t < 19.28:
        chase(t - 18.53)
        blast(0.2, 1, -4, t - 18.28)
        cam(
            (1.95, 1.2 + 5 * E(18.04, 19.4), 5.6),
            (0, 1.67, 0),
            1.55,
            -0.35 * E(18, 19.28),
        )
    elif t < 24.84:
        if t < 22:
            load(C)
        else:
            load(F)
        for i in range(18):
            z = (i * 3 + 23 * t) % 54 - 44
            box(0, -0.72, z, 9, 0.19, 2.98, steel if t < 22 else "8ac8ff")
            for k in (-1, 1):
                box(k * 3.6, -0.56, z, 0.16, 0.11, 2.7, ice)
        snow(19)
        for i in range(3):
            drone(sin(t * 2 + i * 4) * 3, 4 + sin(t * 3 + i), -4 - i * 1.9)
        for i in range(4):
            z = (t * 25 + 6 * i) % 24 - 18
            box((-1) ** i * 2.25, 1.85 + 0.36 * sin(5 * t), z, 0.06, 0.06, 1.86, hot)
        G = M(0, 0.23 * sin(t * 5), 0, a=0.25 * sin(t * 3))
        kid(G @ M(0, 0, 0, r=0.17), run=0.32, hold=1)
        box(0, 0.22, 0.2, 1.2, 0.42, 3.9, steel, g=G)
        box(0, 0.43, 1.31, 0.91, 0.16, 1.72, red, g=G)
        for i in [-1, 1]:
            box(i * 0.78, 0.16, 0.16, 0.44, 0.52, 3.2, "cc1e47", g=G)
            box(i * 0.78, 0.22, 1.81, 0.31, 0.17, 0.18, ice, g=G)
            box(i * 0.78, 0.06, -2, 0.26, 0.29, 1.6, ice, g=G)
        orb(*(G @ [0, 1.55, 1, 1])[:3], 0.94)
        blast(-0.55, 1, 0, t - 24.38)
        a = E(19.28, 21.99)
        b = E(22, 24.76)
        cam(
            (
                2.68 - 5.36 * a + 3 * b,
                3.78 - 2.85 * a + 1.55 * b,
                6.82 + 0.54 * sin(t * 3),
            ),
            (0, 1.77, 0),
            1.52,
            0.18 * sin(t * 3),
        )
    elif t < 28.66:
        summit()
        kid(M(0, 0, 0), hold=1, sad=1, look=-0.18)
        orb(0, 1.46, 0.91, 1, 2)
        a = E(24.8, 28.9)
        cam(
            ((1 - a) * 7, 5 - 3.6 * a, 15 - 10.5 * a),
            (0, 1.66, 0),
            1.69,
            -0.16 * (1 - a),
        )
    elif t < 32.52:
        summit()
        kid(M(), hold=1, sad=1, look=-0.32)
        orb(
            0,
            1.46,
            0.91,
            1 - 0.32 * E(29, 32),
            2.5 - 2.26 * E(29, 32) + 0.2 * sin(15 * t),
        )
        a = E(28.6, 32.54)
        cam((0.76 * sin(t * 2), 1.95, 3.28 + 0.1 * a), (0, 1.49 + 0.61 * a, 0.85), 1.63)
    elif t < 35.94:
        summit()
        kid(M(), hold=1, sad=1, look=-0.26)
        v = 0.5 + 0.5 * sin(7 * t)
        for i in [-1, 1]:
            box(
                0,
                0,
                0,
                0.37,
                0.59,
                0.1,
                hot,
                g=M(i * 0.119, 1.56, 0.91, 1 + 0.16 * v, a=-i * 0.76),
            )
        p["sun"].value = (0, 1.5, 1)
        p["power"].value = 1 + v
        cam((0.48 * sin(t * 2), 1.7, 4.44 - 1.33 * E(32.5, 35.96)), (0, 1.7, 0.7))
    elif t < 38.32:
        G = M(0, 0, 0, a=0.08 * sin(3 * t))
        box(0, 0, -0.4, 3.71, 4.35, 0.14, white, g=G)
        box(0, 0.2, -0.29, 3.41, 3.53, 0.1, "37ccee", g=G)
        kid(G @ M(-0.69, -1.43, 0, 0.86, a=-0.09))
        kid(G @ M(0.66, -1.43, 0, 0.72, a=0.13), True, wave=1)
        for i in (-1, 1):
            box(i * 1.91, -1.21, 0.2, 0.75, 0.94, 0.85, steel)
        p["day"].value = 0.88
        cam((0.3 * sin(t), 0, 6.87 - 1.5 * E(36, 38.5)), (0, 0.03, 0))
    elif t < 41.38:
        summit()
        kid(M(), hold=1, sad=1, look=-0.15, shut=t > 39)
        v = E(39.84, 41.37)
        orb(0, 1.54, 0.93, 0.58 + v * 2, 0.44 + 7 * v)
        cam((0.26 * sin(t * 2), 2.45, 2.93 + 3.4 * v), (0, 2.28 - v * 0.7, 0))
    elif t < 44.51:
        summit()
        a = E(41.37, 44.43)
        p["day"].value = a
        for i in range(44):
            x = sin(i * 3.5) * 1.26
            box(x, 15, cos(i * 3.5), 0.08, 34, 0.08, light if i % 2 else white)
        orb(0, 2.1 + 22 * a, 0, 2.1 + 5 * a, 6)
        cam(
            (5 * sin(t), 3 + 16 * a, 12 + 5 * a),
            (0, 3 + 20 * a, 0),
            1.48,
            0.19 * sin(t * 2),
        )
    elif t < 46.87:
        load(C)
        p["day"].value = 1.0
        orb(0, 8 + 2 * (t - 44.5), -23, 10, 4)
        cam((0, 4 + t - 44.5, 7 - 4 * (t - 44.5)), (0, 7, -20))
    elif t < 49.1:
        room(True)
        p["day"].value = 1.0
        kid(M(0, 0.12, 0, 0.94), True, look=0.3, wave=E(47.65, 48.45))
        p["sun"].value = (0.8, 3, 2)
        p["power"].value = 2.0
        cam((0.68 * sin(t * 2), 2, 5.2 - 1.85 * E(46.8, 49.19)), (0, 2.12, 0))
    else:
        p["day"].value = 1.0
        orb(0, 4.68, -6, 4.9, 3)
        kid(M(0, 3.42, -3.21, 0.69), wave=1)
        kid(M(-0.68, 0.12, 0, 0.84, b=pi), True, wave=1)
        for i in [-1, 1]:
            box(i * 2.51, 3, 0, 0.42, 9, 0.49, "9a4b4b")
        box(0, 0.41, -0.74, 6, 0.3, 0.49, "ad6653")
        cam((0.43, 2.98, 6.84 - 1.7 * E(49, 53)), (0, 3.1, -2), 1.59)


subs = """0 Robé el|SOL
1.15 Y ahora|todo el planeta
2.52 quiere|matarme.
3.8
4.12 Hace|doce horas
5.13 el gobierno|encerró el Sol
6.4 dentro de|una máquina
7.32 para vendernos|la luz.
8.6
9.13 Cuando se nos|acabó el dinero
10.45 mi hermanita
11.21 empezó a|congelarse.
12.51
12.82 Así que entré|en la central,
14.04 desactivé|la seguridad
15.69 y me llevé
16.45 su maldito|negocio.
17.61
18.59 Tenía que|devolverlo al cielo
20.13 antes de que|se apagara
21.19 para siempre.
22.06 Pero me perseguía
23.08 un ejército|entero.
24.19
24.82 Conseguí llegar
25.76 a la montaña|más alta del mundo.
27.39
27.62 Pero había|un problema.
28.84
29.6 El Sol necesitaba
30.84 una última fuente|de energía.
32.6 Y lo único|que me quedaba
34.21 era mi|corazón.
35.63
36.09 Miré la foto|de mi hermana
37.26 por última vez.
38.36 Cerré|los ojos.
39.68 Y pedí|un último deseo.
41.23
44.54 Desde entonces,
45.68 cada mañana,
46.65 mi hermanita|abre la ventana
48.18 y me dice…
49.04
49.55 Buenos días,|hermanito."""
subs = [(float(v.partition(" ")[0]), v.partition(" ")[2]) for v in subs.splitlines()]


def render(T):
    global t, objs
    t = T
    objs = [[], []]
    f.clear()
    scene()
    return finish(draw())


def draw():
    for (buf, vao), rows in zip(meshes, objs):
        for rr in rows:
            assert len(rr) == 19, (t, rr)
        if rows:
            buf.write(np.asarray(rows, "f"))
            vao.render(instances=len(rows))
    im = np.frombuffer(f.read(components=3), np.uint8).reshape(H, W, 3)[::-1].copy()
    return im


def finish(im):
    small = cv2.resize(im, (W // 6, H // 6), interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(cv2.subtract(small, (139, 139, 139, 0)), (0, 0), 4)
    im = cv2.addWeighted(im, 1.04, cv2.resize(glow, (W, H)), 0.37, -4)
    for v in [3.9, 8.94, 16.07, 24.84, 35.94, 41.38, 44.51, 49.1]:
        u = abs(t - v)
        k = exp(-((u / (0.26 if v == 41.38 else 0.11)) ** 2))
        if k > 0.005:
            im = cv2.addWeighted(im, 1 - k * 0.75, im, 0, k * 245)
    for v in [12.75, 17.93, 19.28, 22, 38.32, 46.87]:
        if abs(t - v) < 0.115:
            im = cv2.blur(im, (int(W * 0.22 * (1 - abs(t - v) / 0.115)) + 1, 3))
    im = Image.fromarray(im)
    start, msg = next(x for x in reversed(subs) if t >= x[0])
    D = ImageDraw.Draw(im)
    if msg:
        for i, l in enumerate(msg.split("|")):
            hi = i or "|" not in msg
            size = int(
                W
                * (0.084 if hi else 0.066)
                * (1 + 0.075 * sin(pi * sat((t - start) * 5)))
            )
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
            )
            if font.getlength(l) > W * 0.83:
                font = font.font_variant(size=int(size * W * 0.83 / font.getlength(l)))
            for off in [0.004, 0]:
                D.text(
                    (W * 0.49, H * (0.708 + 0.05 * i + off)),
                    l,
                    anchor="mm",
                    font=font,
                    fill="#130f25" if off else "#ffde70" if hi else "white",
                    stroke_width=int(W * 0.006),
                    stroke_fill="#130f25",
                )
    if t > 52.3:
        im = im.point(lambda x: x * (1 - E(52.3, 53)))
    return im


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sheet = Image.new("RGB", (1080, 1600))
        for i, T in enumerate(
            [
                0,
                2,
                3.6,
                4.8,
                6,
                8.4,
                9.5,
                11.6,
                13.35,
                15,
                16.8,
                18.7,
                20,
                23,
                24.65,
                25.6,
                28,
                29.4,
                31.6,
                33.3,
                35.3,
                36.9,
                38.8,
                40.75,
                42,
                43.8,
                45.6,
                47.7,
                49.6,
                52,
            ]
        ):
            sheet.paste(render(T).resize((180, 320)), (180 * (i % 6), 320 * (i // 6)))
        sheet.save("check.jpg", quality=93)
    else:
        for i in range(1272):
            sys.stdout.buffer.write(render(i / 24).tobytes())
