"""Dos pueblos a las seis. Los tiempos siguen la grabación de BLUE."""

from math import *
from functools import lru_cache
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import motor_v2 as m
from motor_v2 import M, I, sat
from personaje import draw_character_v2

cv2.setNumThreads(1)
SECONDS = 53
subs = """0 En este pueblo,
.98 si no te amarras
1.94 antes de las seis…
3.58 ¡te caes|al cielo!
5.43 Cada tarde,
6.35 cuando suena|la campana,
7.68 la gravedad|se invierte.
9.81 Los árboles
10.57 tienen cadenas,
11.7 los carros están
12.6 atornillados|al suelo
14 y hasta las vacas
15.08 usan cinturones.
16.58 Durante 18 años
18.06 jamás olvidé|amarrarme.
19.9 Hasta ayer.
20.8 Estaba jugando|fútbol
22.03 cuando escuché
22.81 la última|campanada.
24.12 Intenté agarrarme
25.05 de una cerca,
25.86 ¡pero se rompió!
27.16 Atravesé|las nubes
28.32 a toda velocidad.
29.54 Pensé que|iba a morir…
31.05 ¡Hasta que vi
31.91 algo imposible!
33.03 ¡Había otro pueblo
34.08 encima del nuestro!
35.32 Caí en medio
36.21 de una plaza
37.09 y todos comenzaron
38.42 a correr hacia mí.
40.09 Un anciano
40.74 me miró
41.43 y dijo…
42.32 ¡Por fin!
43.22 Llevamos años
44.04 intentando|averiguar
45.08 qué hay debajo
45.95 de las nubes.
46.98 Entonces|entendí algo.
48.9 Para ellos…
50.15 ¡nosotros
51 éramos el cielo!
52.66"""
check = "check" in sys.argv
W = 360 if check else 1080
H = W * 16 // 9
# Iluminación de dos colores y sombra direccional. El cielo se dibuja al final.
m.FRAG_SHADER = """#version 330
uniform bool shadow;
uniform vec3 sky_bot,sky_top,fog_col,eye;
uniform sampler2DShadow depth;
in vec3 N,C,P,Q,MP,light;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),rgb;
 if(C.x<0.){
  rgb=mix(sky_bot,sky_top,smoothstep(-.31,.78,-v.y));
  float sun=length(v+normalize(vec3(.29,.38,-1.)));
  rgb+=vec3(1.,.59,.18)*(.34*exp(-5.*sun)+.96*(1.-smoothstep(.064,.069,sun)));
 }else if(C.g<0.)rgb=abs(C)*1.14;
 else{
  vec3 uv=light*.5+.5;
  float d=distance(eye,P);
  float nl=max(dot(n,normalize(vec3(-.45,1.,.4))),0.);
  float vis=1.;
  if(max(abs(light.x),abs(light.y))<.995 && nl>0. && light.z>-.99)
    vis=texture(depth,uv-vec3(.0,.0,.00115));
  rgb=C*(vec3(.68,.696,.79)+n.y*.12+nl*vis*vec3(.63,.491,.30));
  float rim=1.-abs(dot(n,v));rim*=rim;
  rgb+=rim*rim*mix(vec3(.13,.39,.66),vec3(.91,.47,.15),.5-.5*n.x);
  rgb+=vec3(.92,.71,.53)*vis*(1.-MP.x)*pow(max(0.,dot(n,normalize(v+vec3(-.42,.84,.34)))),24.)*.37;
  if(MP.z>2.5 && MP.z<3.5)rgb*=.985+.026*sin(140.*Q.x)*cos(153.*Q.y);
  if(MP.z==1.)rgb*=1.-.19*smoothstep(.47,.496,max(abs(fract(P.x*.65)-.5),abs(fract(P.z*.65)-.5)));
  rgb=mix(rgb,fog_col,.8*smoothstep(12.,56.,d));
 }
 vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(rgb*(1.065-.39*dot(a,a)),1.);
}"""
sphere = m._sphere_mesh
m._sphere_mesh = lambda *_: sphere(12, 9)


class Set(m.StudioV2):
    def box(self, *a, **kw):
        if a[3:6] == (1.06, 1.04, 1.02):
            self.head = kw["g"]
        if a[3:6] == (0.25, 0.17, 0.18):
            self.hands.append(kw["g"])
        super().box(*a, **kw)

    def frame(self):
        for fbo, sh in ((self.shadow_fbo, True), (self.fbo, False)):
            fbo.use()
            fbo.clear()
            self.prog["shadow"].value = sh
            if not sh:
                self.shadow_tex.use(0)
            for (buf, vao), arr in zip(self.meshes, self.objs):
                if not arr:
                    continue
                if sh:
                    buf.write(np.asarray(arr, "f4").tobytes())
                vao.render(instances=len(arr))
        return (
            np.frombuffer(self.color_tex.read(), np.uint8).reshape(H, W, 3)[::-1].copy()
        )


s = Set(W, H)
B = s.box
cam = s.cam
warm = (1.35, -0.88, 0.39)
aqua = (0.32, -1.0, 1.25)
navy = "172248"
cream = "fff2cf"
wood = "873e24"


def E(a, b, t):
    v = sat((t - a) / (b - a))
    return v * v * (3 - 2 * v)


def line(a, b, w, k, g=I):
    u = np.array(a)
    v = np.array(b)
    x, y, z = v - u
    B(
        0,
        0,
        0,
        w,
        np.linalg.norm(v - u) + 0.01,
        w,
        k,
        g=g @ M(*((u + v) / 2), a=atan2(-x, y)) @ M(r=atan2(z, hypot(x, y))),
    )


def ball(x, y, z, r=0.4, rot=0):
    g = M(x, y, z, r, a=rot, b=rot * 0.6)
    B(0, 0, 0, 2, 2, 2, "fffefd", 1, g)
    for j in [-1, 1]:
        for i in range(3):
            pt = [0.0, 0.0, 0.0]
            pt[i] = 0.908 * j
            wh = [0.71] * 3
            wh[i] = 0.247
            B(*pt, *wh, navy, 1, g)


def cow(g, belt=True):
    def b(*a):
        B(*a, g=g)

    b(0, 1.42, 0, 2.25, 1.52, 2.72, cream)
    for j in [-1, 1]:
        for l in [-1, 1]:
            b(j * 0.8, 0.59, l * 0.9, 0.43, 1.05, 0.43, cream)
            b(j * 0.8, 0.21, l * 0.9, 0.49, 0.38, 0.49, "322636")
            b(j * 1.1, 1.44, l * 0.83, 0.111, 0.78, 0.68, navy)
    b(0, 2.12, 1.56, 1.87, 1.66, 1.35, cream)
    for j in [-1, 1]:
        b(j * 0.64, 3.1, 1.36, 0.28, 0.5, 0.33, "eca652")
        b(j * 1.06, 2.56, 1.44, 0.56, 0.32, 0.47, "642b2b")
        b(j * 0.46, 2.37, 2.248, 0.306, 0.39, 0.09, navy)
        b(j * 0.49, 2.45, 2.304, 0.092, 0.126, 0.036, "ffffff")
    b(0, 1.69, 2.29, 1.61, 0.68, 0.46, "fa778a")
    for j in [-1, 1]:
        b(j * 0.4, 1.7, 2.53, 0.19, 0.15, 0.04, "692a43")
    if belt:
        b(0, 1.42, 0, 2.35, 1.69, 0.48, "ed2518")
        for j in [-1, 1]:
            b(j * 1.19, 1.53, 0, 0.06, 0.59, 0.61, "ffc02a")
            b(j * 1.23, 1.53, 0, 0.055, 0.33, 0.33, navy)
            if t > 5:
                line((j * 1.19, 1.21, 0), (j * 1.7, -0.03, 0), 0.12, navy, g)


def tree(x, z, h=1, chain=False):
    g = M(x, 0, z, h)
    B(0, 1.8, 0, 0.75, 3.62, 0.72, wood, g=g)
    for i in range(3):
        B(
            0,
            3.22 + i * 0.98,
            0,
            3.64 - i * 0.93,
            1.71,
            3.64 - i * 0.93,
            ["18714a", "31a337", "7ccc24"][i],
            g=g @ M(b=i * 0.45),
        )
    if chain:
        for j in [-1, 1]:
            for u in range(14):
                f = g @ M(
                    j * (0.34 + 0.15 * u),
                    2.14 - u * 0.16,
                    0.43,
                    a=j * 0.76,
                    b=pi / 2 * (u % 2),
                )
                for k in [-1, 1]:
                    B(k * 0.105, 0, 0, 0.074, 0.35, 0.08, "414659", g=f)
                    B(0, k * 0.165, 0, 0.235, 0.075, 0.08, "a0a8ba", g=f)
            B(j * 2.35, 0.133, 0.4, 0.8, 0.3, 0.86, navy, g=g)
    B(0, 2.16, 0, 1.01, 0.27, 1.01, navy, g=g)


def house(g, i, up=False):
    base = ["ed7139", "ffcc45", "2db59f", "fb9375"][i % 4] if not up else cream

    def b(*a):
        B(*a, g=g)

    b(0, 2.28, 0, 5.05, 4.6, 4.34, base)
    b(0, 0.31, 0, 5.16, 0.54, 4.49, "915347" if not up else "2f859b")
    b(0, 1.26, 2.19, 1.064, 2.49, 0.18, wood if not up else navy)
    for j in [-1, 1]:
        for u in [1.61, 3.53]:
            b(1.61 * j, u, 2.185, 1.1, 1.24, 0.13, navy)
            b(1.61 * j, u, 2.26, 0.90, 1.04, 0.08, aqua if up else warm)
            b(1.61 * j, u, 2.31, 0.092, 1.09, 0.038, wood)
        b(j * 2.42, 2.36, 2.21, 0.18, 4.58, 0.21, cream if not up else "ecaf37")
    if up:
        b(0, 4.58, 0, 5.4, 0.32, 4.81, "f7ac25")
        b(0, 4.71, 0, 4.8, 4.6, 4.69, "06afbc", 1)
        b(0, 7.28, 0, 0.22, 0.84, 0.22, "ffb726")
        b(0, 7.78, 0, 0.48, 0.48, 0.48, warm, 1)
    else:
        for k in range(5):
            b(
                0,
                4.8 + 0.4 * k,
                0,
                5.98 - k * 1.15,
                0.53,
                5.1,
                "b7291f" if k % 2 else "e94a20",
            )
        b(1.65, 6, 0, 0.68, 2.12, 0.74, wood)
        b(0, 5.49, 2.6, 0.88, 0.76, 0.17, navy)


def mill(x, z):
    g = M(x, 0, z)
    B(0, 3.9, 0, 3.21, 7.8, 3.31, cream, g=g)
    for i in range(4):
        B(0, 7.9 + i * 0.47, 0, 4.12 - i, 0.49, 4.14 - i, "cc3425", g=g)
        f = g @ M(0, 6, 2.4, a=i * pi / 2 + t * 0.88)
        B(0, 2.4, 0, 0.17, 4.8, 0.18, wood, g=f)
        B(0.43, 3.11, 0, 0.82, 3.21, 0.129, cream, g=f)
        B(0.46, 4.53, 0, 0.86, 0.28, 0.15, "e83224", g=f)
    B(0, 6, 2.46, 1.08, 1.08, 0.44, "ffb62b", 1, g)


def tower(g):
    def d(*a):
        B(*a, g=g)

    d(0, 3, 0, 3.83, 6, 3.84, "e77a33")
    for j in [-1, 1]:
        for k in [-1, 1]:
            d(1.67 * j, 7.91, k * 1.66, 0.46, 3.9, 0.47, cream)
    d(0, 6, 0, 4.21, 0.38, 4.2, wood)
    for i in range(5):
        d(0, 9.88 + 0.45 * i, 0, 4.74 - i, 0.48, 4.74 - i, "cb2422")
    d(0, 4, 2, 3.16, 3.16, 0.26, cream, 1)
    d(0, 4.53, 2.16, 0.113, 1.2, 0.055, navy)
    d(0, 3.56, 2.16, 0.16, 0.92, 0.09, navy)
    for i in range(12):
        a = i * pi / 6
        d(1.24 * cos(a), 4 + 1.24 * sin(a), 2.14, 0.134, 0.134, 0.07, navy)
    bell = g @ M(0, 9.56, 0, a=sin((t - 6.95) * 6) * 0.53)
    for i in range(4):
        B(
            0,
            -1.08 - 0.289 * i,
            0,
            1.13 + i * i * 0.091,
            0.42,
            1.17 + i * i * 0.09,
            "ffb309",
            g=bell,
        )
    B(0, -2.32, 0, 0.56, 0.56, 0.56, wood, 1, bell)


def car(g):
    def b(*a):
        B(*a, g=g)

    b(0, 0.93, 0, 4.86, 1.13, 2.3, "f23322")
    b(0, 1.8, 0, 2.87, 1.15, 2.12, "145279")
    b(0, 2.39, 0, 3.07, 0.21, 2.29, "fa2c22")
    for j in [-1, 1]:
        b(0, 1.89, j * 1.08, 0.19, 1, 0.14, "f53523")
        b(2.48, 1, j * 0.78, 0.14, 0.41, 0.41, warm)
        for k in [-1, 1]:
            b(j * 1.55, 0.63, 1.13 * k, 1.29, 1.29, 0.54, navy, 1)
            b(j * 1.55, 0.63, 1.38 * k, 0.74, 0.74, 0.16, "d7edee", 1)
            b(j * 1.55, 0.4, 1.59 * k, 0.235, 0.93, 0.22, "596475")
            b(j * 1.55, 0.74, 1.67 * k, 0.42, 0.42, 0.2, "ffc124")
            b(j * 1.55, 0.084, 1.59 * k, 0.64, 0.16, 0.63, "596475")


cast = [
    m.BLUE_V2_PALETTE,
    ("f5ac7b", "6f3192", "fff3dc", "e5b95a", "30345e"),
    ("b76138", "fc5f22", "201526", "ffe131", "133666"),
    ("f7b278", "10a586", "482528", "f79445", "1d2953"),
    ("fac290", "e84073", "763122", "fff1b8", "72296b"),
    ("9e5137", "10acc7", "23192f", "eaac41", navy),
    ("d78952", "ff9f26", "723922", "0cd7be", "432368"),
    ("dba97c", "5f5cdf", "d44629", "ffc755", navy),
    ("995431", "d5304d", "34214f", "f4d834", "29215a"),
    ("fab17c", "2b6b6c", "b68544", "f84124", "433775"),
]


def voice():
    for a, b, v in [
        (42.35, 42.99, "poor fiin"),
        (43.24, 44.03, "yevamoos años"),
        (44.03, 45.08, "intentando aberiguar"),
        (45.08, 45.98, "ke ai debajo"),
        (45.98, 46.6, "de las nubes"),
    ]:
        if a <= t < b:
            return v[int((t - a) / (b - a) * len(v))]
    return " "


def actor(
    g,
    k=0,
    mood=0.4,
    look=0,
    turn=0,
    arms=(0, 0),
    tilt=0,
    walk=None,
    fly=0,
    talk=False,
    lean=0,
):
    s.squash = 0.44 * exp(-(((t - 36.35) / 0.155) ** 2)) if not k else 0
    s.wind = fly
    s.hands = []
    draw_character_v2(
        s,
        g,
        cast[k],
        k == 0,
        mood,
        arms=arms,
        elbows=(-0.35 + 0.23 * fly, -0.35 + 0.23 * fly),
        look=look,
        yaw=-turn,
        tilt=tilt,
        viseme=voice() if talk else None,
        t=t,
        phase=k * 0.21,
        gait=walk,
        lean=lean,
    )
    h = s.head
    if k == 1:
        B(0, -0.508, 0.321, 0.81, 0.31, 0.42, cream, g=h)
        for j in [-1, 1]:
            B(
                j * 0.205,
                -0.229,
                0.584,
                0.361,
                0.124,
                0.113,
                cream,
                g=h @ M(a=j * -0.085),
            )
            for l in [-1, 1]:
                B(j * 0.25, l * 0.159, 0.602, 0.422, 0.026, 0.05, "974d18", g=h)
                B(j * 0.25 + l * 0.201, 0, 0.602, 0.026, 0.33, 0.05, "974d18", g=h)
        B(0, 0.0, 0.597, 0.101, 0.042, 0.05, "974d18", g=h)
        B(0, 0.626, 0, 1.16, 0.33, 1.05, "138994", g=h)
        B(0, 0.509, 0, 1.21, 0.109, 1.115, "ffb219", g=h)
        B(0, 0.614, 0.547, 0.194, 0.185, 0.074, aqua, 1, h)
    elif k:
        if k % 2:
            B(0, 0.57, 0, 1.34, 0.18, 1.32, cast[k][3], g=h)
        else:
            for i in [-1, 1]:
                B(i * 0.49, 0.47, -0.23, 0.51, 0.58, 0.52, cast[k][2], 1, h)
    return h, s.hands


def mountain(x, z, h):
    for i in range(4):
        w = (4 - i) * 3.7
        B(
            x,
            h * (i + 0.5) / 4 - 2,
            z,
            w,
            h * 0.27,
            w,
            "d5fafc" if i == 3 else ["48739a", "4e9188", "4ab794"][i],
            g=I,
        )


@lru_cache(None)
def world(up):
    old = s.objs
    s.clear()
    if up:
        B(0, -0.29, 0, 38, 0.58, 38, "d6a77b", tex=1)
        for i in range(24):
            a = i * pi / 12
            B(
                0,
                0.011,
                0,
                1.49,
                0.02,
                0.32,
                "0e8795",
                g=M(5.77 * sin(a), 0, 5.77 * cos(a), b=-a),
            )
        for j in [-1, 1]:
            for u in (-9, -2, 5):
                house(M(j * 11, 0, u, b=j * pi / 2), 0, True)
            for u in (-6, 0, 6):
                house(M(u, 0, j * 13, b=pi if j == 1 else 0), 1, True)
            for u in [-6, 6]:
                B(j * 7, 4.8, u, 1, 9.6, 1, cream)
                B(j * 7, 9.55, u, 1.42, 0.38, 1.42, "ffbd16")
                B(j * 7, 10.25, u, 1.21, 1.44, 1.21, "16d8df", 1)
        for i in range(12):
            a = i * pi / 6
            B(sin(a) * 5.5, 0.026, cos(a) * 5.5, 0.51, 0.03, 0.52, "ffc439")
    else:
        B(0, -0.39, 0, 40, 0.78, 38, "82ca37")
        B(0, -0.013, 0, 15, 0.034, 11, "49b34c")
        for j in [-1, 1]:
            B(0, 0.011, 5.44 * j, 14.9, 0.018, 0.091, cream)
            B(j * 7.44, 0.011, 0, 0.09, 0.018, 11, cream)
            for i in range(-2, 3):
                house(M(j * 14.7, 0, i * 7, 0.88, b=j * 1.34), i + j)
            for i in [-10, -4, 4, 10]:
                house(M(i, 0, 14 * j, 1, b=pi if j == 1 else 0), i % 3)
            for i in range(-2, 3):
                tree(9 * j, i * 4, 0.71 + 0.11 * (i % 2))
        for i in range(10):
            mountain(-34 + i * 7, -29, 14 + 9 * cos(i * 2.51))
        for i in range(65):
            x = sin(347 * i) * 9
            z = (-1) ** i * (6 + sin(765 * i))
            B(x, 0.149, z, 0.145, 0.32, 0.145, ["fff5cf", "fb5228", "ffb922"][i % 3])
    arr = s.objs
    s.objs = old
    return arr


def terrain(up=False):
    for o, c in zip(s.objs, world(up)):
        o.extend(c)
    if not up:
        mill(-6, -8)
        tower(M(1, 0, -8))


def leaves(u, scale=1):
    for i in range(72):
        x = sin(i * 5.72) * 6
        z = cos(i * 7.18) * 5
        y = (u * (2 + i % 5) + i * 3.374) % 14 - 1
        if abs(x) < 1.2 and z > 0:
            continue
        B(
            0,
            0,
            0,
            0.19,
            0.06,
            0.29,
            ["ffdf32", "7ddd19", "e74513", cream][i % 4],
            g=M(x, y, z, scale, r=i + u * 6, a=u * 3 + i),
        )


def clouds(y):
    for i in range(31):
        x = sin(2.34 * i) * 13
        z = cos(3.67 * i) * 8 - 11
        if z > 0 and abs(x) < 3:
            continue
        for k in range(3):
            B(
                x + 1.84 * k,
                (y - i * 3.5) % 38 - 14 + sin(i + 2 * k),
                z - k,
                6.5,
                4.3,
                5.6,
                "fffbfa",
                1,
            )


def flip(u):
    return M(0, 2, 0, a=u) @ M(0, -2, 0)


def skyboy(y, u, angle=0):
    g = M(0, y, 0, b=0.16 * sin(t * 3)) @ flip(angle)
    return actor(
        g,
        mood=-0.96,
        arms=(-1.78 - 0.9 * sin(t * 7), -2.13 + 0.83 * cos(t * 9)),
        tilt=0.16 * sin(6 * t),
        look=sin(t * 6),
        fly=1,
    )


def island(g, up):
    B(0, -1, 0, 23, 2, 15, "d3b287" if up else "77bf33", g=g)
    for i in range(4):
        B(
            0,
            -2.75 - 1.39 * i,
            0,
            21 - i * 4.2,
            1.5,
            13 - i * 2.4,
            "715370" if up else "8c5737",
            g=g,
        )
    for j in [-1, 1]:
        house(g @ M(j * 6, 0, 0, 1), 1, up)
        house(g @ M(j * 9.27, 0, 3, 0.64), 2, up)
    if up:
        house(g @ M(0, 0, 0, 1.27), 0, True)
    else:
        tower(g @ M(0, 0, 0, 0.78))


def scene(now):
    global t
    t = now
    s.clear()
    upper = t >= 32.98
    s.set_sky(
        (1, 0.72, 0.51) if not upper else (0.88, 0.62, 0.88),
        (0.038, 0.451, 0.883) if not upper else (0.129, 0.085, 0.415),
        (0.83, 0.838, 0.977),
    )
    if t < 5.39:
        terrain()
        y = 2.1 + 1.39 * t + 0.29 * t * t
        skyboy(y, t, 0.24 * sin(t * 2.9))
        cow(
            M(2.25 - 0.11 * t, y + 1.23 - 0.32 * t, -2.55, 0.63, b=0.48, a=0.87 * t),
            False,
        )
        ball(-1.3 + 0.22 * t, y + 0.3 + t * 1.28, -1, 0.38, t * 3)
        leaves(-t * 2)
        if t < 1.45:
            cam((-0.42, y + 4.42, 5.45), (0.25, y + 2.59, 0), 1.79, 0.13 - t * 0.21)
        elif t < 3.49:
            cam(
                (1.3, y + 3.86, 8.41),
                (0.56, y + 2.25, 0),
                1.63,
                -0.18 + 0.15 * (t - 1.45),
            )
        else:
            cam((-2, y + 6.22, 6.87), (0, y + 1.84, 0), 1.59, -0.24 * (t - 3.49))
    elif t < 6.42:
        terrain()
        cam((-11 + (t - 5.39) * 4, 15, 16), (0, 3, -3), 1.23, -0.09)
    elif t < 7.68:
        terrain()
        cam((-1.2 + 1.6 * (t - 6.42), 6.85, -1.5), (1, 7.25, -8), 1.84, 0.07)
    elif t < 9.78:
        terrain()
        u = t - 7.68
        skyboy(1.48 * u * u + 0.03, u, 0.14 * u)
        leaves(-u * 2)
        cam(
            (2.2 * sin(u), 3 + u * u, 8.83),
            (0, 1.7 + 1.38 * u * u, 0),
            1.65,
            pi * E(0, 2.08, u),
        )
    elif t < 11.66:
        terrain()
        tree(0, 0, 1, True)
        cam(
            (-2.4 + 2.1 * (t - 9.78), 1.41, 9.38 - 0.91 * (t - 9.78)),
            (0, 2.41, 0),
            1.57,
            0.05,
        )
    elif t < 13.99:
        terrain()
        car(M())
        cam(
            (5.9 - (t - 11.66) * 1.77, 1.04, 7.6 - 0.93 * (t - 11.66)),
            (0, 1.14, 0),
            1.52,
            -0.076,
        )
    elif t < 16.55:
        terrain()
        cow(M(b=-1.19 + 0.254 * (t - 14)))
        cam(
            (0.42, 2.01, 8.67 - (t - 14) * 0.46),
            (-0.73, 1.7, 0),
            1.57,
            0.04 * sin(t * 4),
        )
    elif t < 20.8:
        terrain()
        u = t - 16.55
        h, _ = actor(
            M(0, 0.02, 0),
            mood=0.88 - 1.84 * E(19.72, 20.2, t),
            tilt=0.33 * (1 - E(18.76, 19.87, t)),
            look=sin(t * 4),
            arms=(-0.44, -0.4),
        )
        if t < 19.85:
            B(0, 1.58, 0, 1.18, 0.26, 0.89, navy)
            B(0, 1.56, 0.48, 0.45, 0.32, 0.12, "ffba1e")
            line((0.48, 1.54, 0.235), (1.62, 0.12, 0), 0.124, "f52e19")
            B(1.63, 0.09, 0, 0.52, 0.19, 0.52, "425579")
        if t < 18.78:
            cam((1.81 - 0.69 * u, 2.25, 6.75 - u), (0, 1.95, 0), 1.65)
        else:
            cam(
                (0.2 * sin(t * 3), 3.07, 3.51 - 0.48 * E(19.76, 20.34, t)),
                (0, 3.11, 0.23),
                2.34,
            )
    elif t < 23.21:
        terrain()
        u = t - 20.8
        z = -2.5 + 2.6 * u
        actor(
            M(0, 0.02, z),
            mood=0.69 - 1.48 * E(22.24, 22.86, t),
            walk=(u * 1.5, 1, 0, 1, 1),
            tilt=-0.41 * E(22.16, 22.94, t),
        )
        for j in [-1, 1]:
            actor(
                M(j * 2.47, 0.02, z - 1, 0.86, b=0.18 * j),
                2 if j > 0 else 3,
                walk=(u * 1.48 + 0.31 * j, 1, 0, 1, 1),
            )
        ball(
            0.28 * sin(t * 6),
            0.404 + 0.24 * abs(sin(u * 7.3)) + 6.35 * max(0, u - 1.52) ** 2,
            z + 1.42,
            0.404,
            u * 5,
        )
        cam(
            (1.52 - 0.91 * u, 1.17 + 0.5 * u, z + 7.24),
            (0, 1.76, z),
            1.39,
            0.045 * sin(t * 6),
        )
    elif t < 24.13:
        terrain()
        cam((1.7, 8.32, -2.42 - 1.45 * (t - 23.21)), (1, 7.92, -8), 2.21, -0.16)
    elif t < 27.13:
        terrain()
        u = t - 24.13
        v = max(0, t - 26.3)
        y = 0.52 + E(0, 1.5, u) * 0.59 + 6 * v * v
        g = M(0, y, 0, b=0.09 * sin(t * 6))
        _, hands = actor(
            g,
            mood=-0.88,
            arms=(-0.23 - 0.64 * v, -0.25 - 2.57 * v),
            tilt=0.26 - 0.71 * E(1.9, 2.81, u),
            fly=0.6,
        )
        point = (hands[1] @ [0, -0.535, 0.035, 1])[:3]
        if v == 0:
            for j in [-1, 1]:
                line(
                    (j * 2.07, 2.31, 0.69),
                    (point[0] - 0.72 + j * 0.94, point[1] - 0.066, point[2] + 0.035),
                    0.167,
                    "c57739",
                )
        for j in [-1, 1]:
            B(j * 2.07, 1.5, 0.69, 0.26, 3, 0.29, wood)
            line((j * 2.07, 1.13, 0.69), (0, 1.13, 0.69), 0.16, wood)
            for k in range(3):
                B(j * (1.55 + k * 0.5), 1.29, 0.66, 0.24, 2.44, 0.15, wood)
            for k in range(6):
                p = M(
                    0.87 + j * 0.31 + j * v * (2 + k),
                    2.36 + v * (4 + k) - 6 * v * v,
                    0.77 + k * 0.054,
                    a=j * (k + v * 7),
                )
                if v:
                    B(0, 0, 0, 0.067, 0.29, 0.091, "ec9935", g=p)
        B(
            0,
            0,
            0,
            1.9,
            0.15,
            0.147,
            "c57739",
            g=M(
                point[0] - 0.72 * cos(v * 2),
                point[1] - 0.066 - 0.72 * sin(v * 2),
                point[2] + 0.035,
                a=v * 2,
            ),
        )
        if t < 25.39:
            cam((-1, 2.28, 7.77 - u), (0, 2.6, 0), 1.67, 0.13)
        elif t < 26.31:
            cam((1.42, point[1] + 0.5, 2.55), point, 1.79, -0.18)
        else:
            cam((0.72, 1.36, 8.45), (0, 2.83 + 2.48 * v, 0), 1.47, 0.18)
    elif t < 32.98:
        u = t - 27.13
        skyboy(0, u, 0.2 * sin(t * 3) + pi * E(3.92, 5.85, u))
        clouds(-u * 16)
        for i in range(35):
            a = 2.4 * i
            B(
                2.22 * cos(a),
                (-23 * u + 1.316 * i) % 10 - 3,
                2.34 * sin(a),
                0.016,
                0.76,
                0.016,
                (0.86, -0.97, 1.14),
            )
        leaves(-u * 2)
        ball(1.69 * cos(t * 1.4), 5 - u * 1.2, -1.3, 0.45, t * 5)
        if t < 29.48:
            cam((-2 + u * 1.63, 1.41, 6.8), (0, 2, 0), 1.63, 0.59 * sin(u * 2))
        elif t < 31.05:
            cam((0.22, 3.22, 3.33), (0, 3, 0.44), 2.09, -0.05)
        else:
            cam((1.08, 3, 6.96), (0, 2, 0), 1.85, pi * E(31.1, 32.98, t))
    elif t < 35.3:
        terrain(True)
        cam(
            (8 - 4 * (t - 33), 25 - 4.5 * (t - 33), 14),
            (0, 0, 0),
            1.28,
            pi * (1 - E(33.41, 35.25, t)),
        )
    elif t < 39.98:
        terrain(True)
        u = t - 35.3
        land = max(0, 1 - (u / 0.96) ** 2)
        actor(
            M(0, 0.022 + 8.3 * land, 0),
            mood=-0.75,
            fly=land,
            arms=(-2 * land, -2 * land),
            tilt=-0.2 * sin(t * 3),
            lean=0.52 * exp(-(((u - 1.03) / 0.17) ** 2)),
        )
        for i in range(8):
            a = (i - 3.5) * 0.57
            d = 8 - 4.78 * E(1.58, 4.55, u - 0.042 * i)
            actor(
                M(d * sin(a), 0.02, -d * cos(a), 0.72 + 0.043 * (i % 4), b=a),
                i + 2,
                mood=-0.34,
                walk=((8 - d) / 1.45, sin(pi * E(1.58, 4.55, u - 0.042 * i)), 0, 1, 1),
            )
        for i in range(18):
            a = i * pi / 9
            v = sat((u - 0.95) * 1.79)
            if 0 < v < 1:
                B(
                    (1 + v * 2) * sin(a),
                    0.19 + v * (1 - v) * 2,
                    (1 + v * 2) * cos(a),
                    0.47 * (1 - v),
                    0.42 * (1 - v),
                    0.56 * (1 - v),
                    cream,
                    1,
                )
        if t < 37.18:
            cam(
                (1.64, 3.53 + land * 4, 10),
                (0, 2.11 + land * 6.22, 0),
                1.57,
                0.04 * sin(t * 12),
            )
        else:
            cam(
                (5.9 * sin((t - 38.65) * 0.37), 6.33, 12 - (t - 37.18)),
                (0, 1.68, -0.61),
                1.19,
                0.05,
            )
    elif t < 46.92:
        terrain(True)
        actor(M(-1.45, 0.02, 0.88, b=-1.38), mood=-0.34, look=1, turn=0.37)
        u = t - 40
        actor(
            M(0.96, 0.02, 0, 0.96, b=0.47),
            1,
            mood=0.4 + 0.41 * sin(t * 3),
            look=-0.7,
            turn=-0.18 + 0.16 * sin(t * 3),
            tilt=0.12 * sin(t * 4),
            arms=(
                -0.35 - 1.75 * E(42, 42.7, t) * (1 - E(43.15, 44, t)),
                -0.25 - 2.27 * E(44.77, 46, t),
            ),
            talk=True,
        )
        if t < 42.28:
            cam((-1.43, 2.96, 5.71 - u * 0.71), (0.41, 2.67, 0.11), 1.79)
        else:
            cam(
                (-0.31 + 0.28 * sin(u), 3.09, 3.78 + 0.55 * sin(u * 1.85)),
                (0.88, 2.78, 0.06),
                2.09,
                0.05 * sin(t * 2),
            )
    elif t < 50.12:
        terrain(True)
        actor(
            M(0, 0.02, 0),
            mood=-0.36 + 0.94 * E(48.5, 50.2, t),
            tilt=-0.59 * E(47.18, 49.34, t),
            look=sin(t * 3),
        )
        cam(
            (1.24 - 0.49 * (t - 47), 3.42 + 1.08 * (t - 47), 3.64),
            (0, 3.04, 0.22),
            2.31,
            -0.096,
        )
    else:
        u = t - 50.12
        island(M(0, -13.6, 0, b=0.18 * u), False)
        island(M(0, 13.6, 0, b=0.18 * u, a=pi), True)
        for i in range(25):
            B(
                sin(3 * i) * 17,
                sin(i * 7) * 0.58,
                -2 + cos(i * 3.9) * 6,
                7,
                2.9,
                6,
                "fff0ff",
                1,
            )
        for i in range(76):
            B(18 * sin(5 * i), 21 * cos(9 * i), -14, 0.09, 0.09, 0.09, warm)
        cam((3.5 - 2 * u, 0, 29 + 4.8 * u), (0, 0, 0), 1.47, -0.12 + 0.046 * u)
    B(0, 0, 0, 128, 128, 128, (-1.0, 1.0, 1.0))
    return s.frame()


@lru_cache(None)
def font(n):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", n
    )


noise = np.random.default_rng(15).random((430, 32), dtype=np.float32)


def finish(u):
    raw = scene(u)
    small = cv2.resize(raw, (W // 6, H // 6))
    glow = cv2.GaussianBlur(cv2.subtract(small, (190, 190, 190)), (13, 13), 3)
    raw = cv2.addWeighted(raw, 1, cv2.resize(glow, (W, H)), 0.48, 0)
    flash = max(
        exp(-abs(u - f) * 13) for f in [5.4, 7.68, 23.2, 26.31, 32.99, 36.26, 50.12]
    )
    if flash > 0.01:
        raw = cv2.convertScaleAbs(raw, alpha=1 - 0.55 * flash, beta=170 * flash)
    if 27.13 < u < 32.98:
        # Capas de vapor con ruido a varias escalas en el paso entre las nubes.
        den = max(
            exp(-(((u - f) / 0.26) ** 2)) for f in (27.29, 28.63, 29.37, 31.09, 32.93)
        )
        if den > 0.02:
            vapor = np.zeros((160, 90), np.float32)
            for j in (1, 2, 4):
                v = int(u * 185 / j) % 354
                vapor += (
                    cv2.resize(
                        noise[v : v + 13 * j, : 7 * j],
                        (90, 160),
                        interpolation=cv2.INTER_CUBIC,
                    )
                    / j
                )
            alpha = cv2.resize(np.clip((0.4 + vapor * 0.52) * den, 0, 0.94), (W, H))
            raw = cv2.blendLinear(
                raw, np.full_like(raw, (249, 253, 255)), 1 - alpha, alpha
            )
    im = Image.fromarray(raw)
    if "clean" in sys.argv:
        return im
    d = ImageDraw.Draw(im)
    txt = [
        r.partition(" ")[2]
        for r in subs.splitlines()
        if float(r.partition(" ")[0]) <= u
    ][-1].upper()
    n = int(0.09 * W)
    while max(d.textlength(w, font(n)) for w in txt.split("|")) > W * 0.844:
        n -= 1
    for i, l in enumerate(txt.split("|")):
        d.text(
            (0.474 * W, 0.738 * H + 1.09 * n * i),
            l,
            font=font(n),
            anchor="mm",
            fill="#ffdc29" if i or 25.85 < u < 27.16 or 42.32 < u < 43 else "white",
            stroke_width=max(2, n // 13),
            stroke_fill="#101329",
        )
    return im


if __name__ == "__main__":
    if check:
        im = Image.new("RGB", (900, 1920))
        for i, u in enumerate(
            [
                0.21,
                1.73,
                3.91,
                6,
                7,
                8.81,
                10.44,
                12.61,
                15.57,
                17.56,
                20.14,
                21.7,
                23.66,
                24.9,
                25.88,
                26.89,
                28.42,
                30.32,
                32.06,
                33.75,
                35.7,
                36.6,
                38.51,
                39.87,
                41.25,
                42.78,
                45.44,
                48.71,
                50.5,
                52.62,
            ]
        ):
            im.paste(finish(u).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        im.save("clean.jpg" if "clean" in sys.argv else "check.jpg", quality=92)
    else:
        for i in range(
            int(os.getenv("FIRST", 0)), int(os.getenv("LAST", SECONDS * 30))
        ):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if not i % 30:
                print(i, file=sys.stderr, flush=True)
