from math import *
from functools import lru_cache
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import motor_v2 as m
from motor_v2 import M, I, sat
from porteros.personaje import draw_character_v2

check = "check" in sys.argv
W = 360 if check else 1080
H = W * 16 // 9
# Iluminación de dos colores y sombra direccional. El cielo se dibuja al final.
m.FRAG_SHADER = """#version 330
uniform bool shadow;uniform vec3 magic;
uniform vec3 sky_bot,sky_top,fog_col,eye;
uniform sampler2DShadow depth;
in vec3 N,C,P,Q,MP,light;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),rgb;
 if(C.x<0.){
  rgb=mix(sky_bot,sky_top,smoothstep(-.31,.78,-v.y));
  float sun=length(v+normalize(vec3(-.25,.21,-1.)));
  rgb+=vec3(0.51,.65,1.)*(.34*exp(-5.*sun)+.96*(1.-smoothstep(.064,.069,sun)));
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
  vec3 l=magic-P;
  rgb+=vec3(.69,.29,.041)*(.3+.7*max(0.,dot(n,normalize(l))))/(.37+dot(l,l));
  rgb*=vec3(.93,.89,.93);
  rgb=mix(rgb,fog_col,.67*smoothstep(13.,78.,d));
 }
 vec3 glow=magic-eye;
 if(length(glow)<80. && distance(eye,P)>length(glow)-.3)rgb+=vec3(.72,.42,.035)*exp(-length(normalize(glow)+v)*length(glow)*2.4);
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
                if len(arr) == 0:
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


verts = []
for axis in range(3):
    for sign in (-1, 1):
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)]:
            verts.append(
                [
                    *np.roll([sign * 0.5, a * 0.5, b * 0.5], axis),
                    *np.roll([sign, 0, 0], axis),
                ]
            )
s.meshes.append(s._make_vao(np.array(verts, "f4")))
s.far = 220


def q(*args, **kw):
    B(*args, s=2, **kw)


cv2.setNumThreads(1)
SECONDS = 48.4
subs = """0 En mi mundo,
.88 todos los deseos
1.74 de Navidad
2.35 se cumplen.
3.25 ¡Y alguien acaba
4.08 de pedir
4.48 un dinosaurio!
5.68
5.83 A las doce,
6.51 mi vecino pidió
7.38 una piscina
8.02 de chocolate.
9.09 Mi hermana pidió
10 que nevara
10.54 dentro de la casa.
11.81 Y yo
12.38 todavía tenía
13.1 mi deseo.
14.37 Menos mal,
15.34 porque un|tiranosaurio
16.46 venía corriendo
17.24 directo hacia|nosotros.
18.78 Agarré a mi hermana
19.77 y nos escondimos
20.54 debajo del árbol.
21.75 Justo cuando
22.37 iba a pedir
22.91 que desapareciera…
24.48
24.59 escuché un ruido.
25.65
26.01 Estaba llorando.
27.42 Tenía un moño
28.25 gigante en el cuello
29.38 y una tarjeta
30.3 que decía…
31.3
31.43 Para Lucas.
32.42
32.78 Miré a mi hermanito.
34.31 Lucas…
35.26 ¿qué pediste?
36.45 Un dinosaurio,|Blue.
38.07 Pero…
38.52 creo que extraña
39.35 a su mamá.
40.31 Así que usé
41 mi único deseo
41.83 para traerla.
43.1 Y ahí…
43.72 descubrimos algo.
45.28 ¡El que nos había
46 destrozado la casa
47.02 era el bebé!
48.24"""
red = "ed123c"
gold = "ffb911"
green = "16be77"
ice = "d9f6ff"
bulbs = [(1, -0.131, 0.198), warm, aqua, (0.4, -1, 0.39), (1, -0.45, 0.04)]


def star(g):
    for i in range(5):
        h = g @ M(a=2 * pi * i / 5)
        for j in range(4):
            q(0, 0.19 + 0.16 * j, 0, 0.54 - 0.13 * j, 0.21, 0.21, (1, -0.83, 0.06), g=h)


def wish(pos, r):
    if r <= 0.001:
        return
    s.prog["magic"].value = tuple(pos)
    star(M(*pos, r, b=0.42 * sin(t * 5), a=t * 0.75))
    for i in range(28):
        u = (t * 1.31 + i * 0.764) % 1
        a = i * 3.8 + t
        B(
            pos[0] + r * (1.6 - u) * cos(a),
            pos[1] + r * (2 * u - 1),
            pos[2] + r * sin(a),
            0.054,
            0.096,
            0.055,
            warm,
            1,
        )


def person(
    x, z, k=0, sz=1, mood=0.55, arms=(0, 0), turn=0, tilt=0, yaw=0, run=0, y=0.03
):
    s.hands = []
    vis = None
    for a, b, seq in [
        (34.34, 34.91, "luucas"),
        (35.28, 35.93, "kepediiste"),
        (36.48, 37.68, "undiinoosauriooblu"),
        (38.09, 38.46, "pero"),
        (38.55, 39.92, "creokeextrañaasumamaa"),
    ]:
        if a <= t < b and k == (0 if a < 36 else 2):
            vis = seq[int(len(seq) * (t - a) / (b - a))]
    pal = [
        m.BLUE_V2_PALETTE,
        ("ffc086", "ec1761", "632230", "fcdaa5", "512872"),
        ("e88747", "00c890", "281925", gold, navy),
        ("bf5e35", "ff7131", navy, red, navy),
    ][k]
    g = M(x, y, z, sz, b=turn)
    draw_character_v2(
        s,
        g,
        pal,
        k == 0,
        mood,
        arms=arms,
        elbows=(-0.36, -0.36),
        yaw=yaw,
        tilt=tilt,
        t=t,
        look=0.56 * sin(t * 3 + k),
        gait=(run * t, 1 if run else 0, 0, 1, 1),
    )
    h = s.head
    if k:
        B(0, 0.54, 0, 1.23, 0.25, 1.22, cream, g=h)
        B(0, 0.73, 0, 1.16, 0.27, 1.1, [navy, red, "00ab8a", gold][k], g=h)
        B(0, 0.99, 0, 0.41, 0.4, 0.41, cream, 1, h)
        if k == 1:
            for j in [-1, 1]:
                B(j * 0.64, 0.14, -0.18, 0.47, 0.62, 0.5, "632230", 1, h)
                B(j * 0.65, -0.32, -0.27, 0.35, 0.62, 0.39, "772c34", g=h)
        B(0, -0.6, 0, 1.26, 0.19, 0.96, cream, g=h)
    return (s.hands[-1] @ [0, -0.54, 0.09, 1])[:3]


def tree(g):
    B(0, 1, 0, 0.55, 2, 0.55, wood, g=g)
    for j in range(6):
        r = 4 - 0.54 * j
        y = 1.46 + j * 0.76
        for a in [0, 0.785]:
            q(0, y, 0, r, 1.16, r, ["086553", "00845b"][j % 2], g=g @ M(b=a))
            q(0, y + 0.54, 0, r + 0.07, 0.19, r + 0.07, ice, g=g @ M(b=a))
        for i in range(15):
            a = i * 0.419 + j
            B(
                r * 0.669 * cos(a),
                y + 0.27 * sin(2 * a),
                r * 0.669 * sin(a),
                0.22,
                0.24,
                0.22,
                bulbs[(i + j) % 5],
                1,
                g,
            )
    star(g @ M(0, 6.36, 0, 0.78))


def parcel(g, col):
    B(0, 0.39, 0, 1.13, 0.78, 0.99, col, g=g)
    B(0, 0.84, 0, 1.2, 0.17, 1.03, col, g=g)
    q(0, 0.48, 0, 0.15, 0.98, 1.05, gold, g=g)
    q(0, 0.48, 0, 1.22, 0.98, 0.14, gold, g=g)
    for j in [-1, 1]:
        B(j * 0.17, 1.06, 0, 0.43, 0.21, 0.24, gold, 1, g @ M(a=j * 0.13))


@lru_cache(None)
def decor(outside):
    old = s.objs
    s.objs = [[], [], []]
    if outside:
        q(0, -0.27, 0, 95, 0.53, 95, ice)
    else:
        for j in range(-10, 15):
            q(0, -0.136, j, 22, 0.27, 0.98, ["aa5833", "b8663b"][j % 2])
        for j in [-1, 1]:
            q(j * 9, 4, 0, 0.45, 8, 26, "933e30")
            for l in range(9):
                q(j * 8.7, 3.4, l * 3 - 10, 0.29, 5, 2.63, "334593")
                q(j * 8.45, 3.5, l * 3 - 10, 0.25, 5, 0.14, gold)
                q(j * 8.45, 3.4, l * 3 - 10, 0.26, 0.14, 2.72, cream)
        for j in range(-18, 19):
            q(
                j * 0.492,
                7.46 - 0.74 * abs(cos(j * 0.27)),
                -3,
                0.16,
                0.23,
                0.16,
                bulbs[j % 5],
            )
        q(0, 0.014, 2, 7, 0.03, 7, "bf123a")
        for j in [-1, 1]:
            q(j * 3.18, 0.039, 2, 0.13, 0.03, 6.64, gold)
        tree(M(-4, 0, -2, 1.42))
        tree(M(5, 0, -4, 1.24))
        for i in range(8):
            parcel(
                M(-4.9 + i * 0.4, 0.01, 0.58 + 0.5 * sin(i), 0.79 + 0.23 * cos(i), b=i),
                [red, "305ae1", green][i % 3],
            )
    for j in range(-3, 4):
        x = j * 7
        z = -16 - abs(j) * 1.7
        q(x, 2.8, z, 6.4, 5.6, 6, ["bf4343", "814246", "4462a4"][j % 3])
        for l in [-1, 1]:
            q(
                x + l * 1.8,
                6.43,
                z,
                4.76,
                0.47,
                7,
                ice,
                g=M(x, 6.43, z, a=-l * 0.65) @ M(-x, -6.43, -z),
            )
            for y in [1.8, 4.14]:
                q(x + l * 1.64, y, z + 3.1, 1.47, 1.41, 0.13, warm)
                q(x + l * 1.64, y, z + 3.21, 0.12, 1.44, 0.12, wood)
                q(x + l * 1.64, y, z + 3.21, 1.45, 0.13, 0.12, wood)
        for i in range(14):
            q(x + i * 0.45 - 3, 5.54, z + 3.58, 0.2, 0.26, 0.21, bulbs[i % 5])
        if outside:
            tree(M(x + 2.88, 0, z + 4, 0.76))
    arr = s.objs
    s.objs = old
    return arr


def room(outside=False):
    for a, b in zip(s.objs, decor(outside)):
        a.extend(b)


def snow(num):
    for i in range(num):
        x = 10 * sin(i * 26) + 0.55 * cos(2 * t + i)
        y = (i * 8.51 - t * (1.94 + i % 4 * 0.51)) % 15
        q(x, y, 6 - (i * 0.873) % 21, 0.064, 0.079, 0.064, (0.94, -0.99, 1.1))


def dino(g, sad=0, run=0, adult=False, cry=False):
    c = "00a76a" if adult else "30cd72"
    dark = "007656"
    light = "fff0ae"
    phase = t * 10
    g = g @ M(0, 0.14 * run * cos(phase * 2), 0)

    def part(x, y, z, w, h, d, k, mesh=0):
        B(x, y, z, w, h, d, k, mesh, g)

    part(0, 2.21, -0.17, 2.72, 2.72, 3.42, c, 1)
    part(0, 2.28, 0.69, 2.13, 2.32, 1.82, light, 1)
    for i in range(7):
        r = 1.91 - 0.235 * i
        part(
            0.17 * i * sin(3 * t + i * 0.21),
            2.1 + 0.052 * i * i,
            -1.52 - i * 0.63,
            r,
            r,
            1.51,
            c,
            1,
        )
    for j in [-1, 1]:
        f = run * j * sin(phase)
        part(j * 1.04, 1.46, -0.23, 0.97, 1.92, 1.6, dark, 1)
        part(j * 1.07, 0.81 + 0.3 * max(0, f), 0.02 + f * 0.59, 0.81, 1.31, 0.9, c)
        part(j * 1.07, 0.31 + 0.6 * max(0, f), 0.37 + 0.91 * f, 0.99, 0.56, 1.56, c)
        for i in [-1, 0, 1]:
            part(
                j * 1.07 + 0.28 * i,
                0.2 + 0.6 * max(0, f),
                1.16 + 0.91 * f,
                0.22,
                0.23,
                0.45,
                light,
            )
        part(j * 1.18, 2.58, 1, 0.41, 0.52, 1.27, c, 1)
        for i in [-1, 1]:
            part(j * 1.18 + 0.093 * i, 2.45, 1.63, 0.115, 0.21, 0.35, cream)
    part(0, 3.66, 0.44, 2.26, 1.8, 2.11, c)
    part(0, 3.28, 0.53, 2.54, 0.51, 2.42, red)
    for j in [-1, 1]:
        B(0, 0, 0, 1.25, 0.92, 0.41, red, g=g @ M(j * 0.66, 3.22, 1.87, a=j * 0.3))
        B(0, 0, 0, 0.39, 1.12, 0.15, red, g=g @ M(j * 0.42, 2.69, 1.88, a=j * 0.43))
    part(0, 3.26, 2.08, 0.62, 0.61, 0.52, "fc2047")
    if not adult:
        part(0.76, 2.7, 2.05, 0.79, 0.47, 0.09, "ffdf9b")
        glyph = {
            "L": "100100100100111",
            "U": "101101101101111",
            "C": "111100100100111",
            "A": "111101111101101",
            "S": "111100111001111",
            "P": "111101111100100",
            "R": "111101110101101",
        }
        for row, word in enumerate(["PARA", "LUCAS"] if t > 29.25 else []):
            for j, ch in enumerate(word):
                for i, pixel in enumerate(glyph[ch]):
                    if pixel == "1":
                        q(
                            0.76 + 0.035 * (4 * j - 2 * len(word) + 1 + i % 3),
                            2.7 + 0.033 * (5 - row * 6 - i // 3),
                            2.1,
                            0.036,
                            0.035,
                            0.012,
                            navy,
                            g=g,
                        )
    h = g @ M(
        0,
        4.73 + 0.13 * sin(t * 3) - 0.26 * sad,
        0.72,
        b=0.12 * sin(2 * t),
        a=0.08 * sin(2.43 * t),
        r=0.1 * sad,
    )

    def face(x, y, z, w, b, d, k, mesh=0):
        B(x, y, z, w, b, d, k, mesh, h)

    face(0, 0.15, 0.01, 3.25, 2.33, 2.78, c)
    face(0, -0.015, 1.56, 2.56, 1.08, 1.46, c)
    for j in [-1, 1]:
        face(0.68 * j, 0.34, 2.29, 0.27, 0.17, 0.08, dark, 1)
        face(0.99 * j, 0.94, 1.55, 0.96, 1.08, 0.43, cream, 1)
        face(0.99 * j, 0.96, 1.76, 0.66, 0.92, 0.32, "192041", 1)
        face(0.99 * j - 0.11, 1.17, 1.91, 0.22, 0.23, 0.12, (1, -1, 1), 1)
        B(
            0,
            0,
            0,
            0.92,
            0.18,
            0.24,
            dark,
            g=h @ M(0.99 * j, 1.48, 1.77, a=j * (0.34 - 0.76 * sad)),
        )
        for i in range(4):
            face(
                j * 1.61, 0.39 - 0.4 * (i % 2), -0.84 + i * 0.49, 0.12, 0.35, 0.31, dark
            )
        if cry:
            u = ((t - 25.92) * 0.91 + 0.04 * j) % 1
            face(j * 1.415, 0.81 - u * 1.99, 2.03, 0.22, 0.32, 0.28, aqua, 1)
    opening = 0.11 + (0.6 - 0.59 * sad) * (0.58 + 0.41 * sin(t * 8))
    jaw = h @ M(0, -0.56, 0.32, r=opening)
    B(0, -0.16, 1, 2.37, 0.47, 1.87, light, g=jaw)
    B(0, 0.1, 1, 2.19, 0.16, 1.85, "7f1834", g=jaw)
    for i in range(-3, 4):
        face(i * 0.32, -0.56, 2.13, 0.199, 0.28, 0.19, "fffcea")
    for i in range(4):
        face(0, 1.38 - i * 0.09, 1 - i * 0.68, 0.46, 0.43, 0.39, dark)


def debris(age):
    for i in range(66):
        a = i * 2.4
        r = (2 + i % 9) * age
        if age > 0:
            y = 6 + age * (i % 10 - 3) - 10 * age**2
            if y > 0:
                q(
                    0,
                    0,
                    0,
                    0.23 + i % 4 * 0.22,
                    0.24,
                    0.58,
                    [wood, ice, red, cream][i % 4],
                    g=M(r * cos(a), y, -3 + r * sin(a), a=t * i, r=a),
                )


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.append([])
    s.prog["magic"].value = (100, 100, 100)
    s.set_sky((0.34, 0.24, 0.61), (0.012, 0.04, 0.19), (0.3, 0.39, 0.76))
    room(5.72 <= t < 9.04 or t >= 43)
    if t < 5.72:
        v = E(0.01, 1.43, t)
        person(
            0.09,
            2,
            mood=-0.95,
            arms=(-1.73 * v, -2 * v),
            tilt=-0.25,
            yaw=0.5 * sin(4 * t),
        )
        dino(M(0, 1.3 - 1.3 * E(0.01, 0.82, t), -4, 1.53))
        for i in [-1, 1]:
            B(
                0,
                0,
                0,
                6,
                0.33,
                4,
                "994334",
                g=M(i * (3 + 3 * v), 6 + 3 * v, -3, a=i * v),
            )
        debris(t - 0.31)
        snow(114)
        if t < 3.28:
            cam(
                (0.39 + 0.43 * sin(t * 3), 3.16 + v * 3.93, 5.73 + v * 4.49),
                (0, 3.14 + v * 1.91, 1),
                1.64,
                0.085 * sin(t * 6),
            )
        else:
            v = E(3.21, 5.9, t)
            cam(
                (2.4 - 4 * v, 8.77, 6.58 - v), (0, 7.45, -1.44), 1.69, 0.11 * cos(t * 4)
            )
    elif t < 9.04:
        v = t - 5.72
        for j in [-1, 1]:
            B(j * 4, 0.47, 0, 0.39, 0.92, 7.65, "4cb5ec")
            B(0, 0.47, j * 3.59, 8, 0.93, 0.41, "30beb8")
        B(0, 0.59, 0, 7.7, 0.62, 6.89, "782d15")
        person(0, 0, 3, 0.94, 0.96, (-2.35, -2.36), y=-1.1 + 0.21 * cos(5 * t))
        for i in range(41):
            a = i * 2.4
            b = (v * 1.4 + i * 0.27) % 1
            B(
                (1.2 + 2 * b) * sin(a),
                0.91 + (3 + i % 6) * b * (1 - b),
                (1.22 + 1.93 * b) * cos(a),
                0.21,
                0.35,
                0.23,
                "9f481e",
                1,
            )
        snow(150)
        cam((4.7 * cos(v), 6.7 - 1.39 * v, 6.3), (0, 1.15, 0), 1.7, 0.12 * sin(t * 3))
    elif t < 11.78:
        v = t - 9.04
        person(
            0.1,
            2,
            1,
            0.87,
            0.96,
            (-2.33 + 0.32 * sin(t * 7), -2.32),
            tilt=-0.34,
            y=0.08 + 0.33 * abs(sin(v * 4)),
        )
        snow(710)
        for i in range(35):
            B(5 * sin(i * 3), 0.03, 2 + 3 * cos(i * 7), 1.44, 0.18 * v, 1.48, ice, 1)
        cam((-2 + v, 4.44 - v, 7 - v * 0.44), (0, 2.24, 2), 1.87, 0.13 * cos(v * 2))
    elif t < 15.31 or 21.66 <= t < 25.81 or 40.27 <= t < 43:
        use = t >= 40
        v = (
            E(40.32, 42.53, t)
            if use
            else E(11.74, 13.57, t) if t < 16 else E(21.66, 23.55, t)
        )
        p = person(
            -0.28,
            2,
            mood=0.82 if use or t < 14 else -0.71,
            arms=(-0.1, -0.32 - 1.2 * v),
            tilt=0.24 - 0.53 * use * v,
            yaw=-0.3 + 0.72 * E(24.22, 24.93, t),
        )
        p[1] += 0.61 + v * 0.14 + (3 * E(41.69, 43, t) if use else 0)
        wish(p, 0.32 + 0.05 * sin(t * 6) + use * E(42.44, 43, t) * 1.83)
        snow(86)
        cam(
            (
                -0.15 + 0.37 * cos(2 * t),
                3.17 + v * 0.22,
                6.27 + v * (1.61 if use else -0.31),
            ),
            (0.15, 2.81 + v * 0.69 * use, 2.28),
            1.71,
            0.076 * cos(t * 3),
        )
    elif t < 21.66:
        v = t - 15.31
        d = E(18.74, 20.53, t)
        z = -5 + min(4.23, v) * 2.98
        dino(M(0, 0, z - 8 + v * 0.55, 1.51), run=1)
        for j in [-1, 1]:
            person(
                j * 0.79 - d * 2.71,
                z,
                0 if j < 0 else 1,
                1 if j < 0 else 0.8,
                -0.93,
                (-0.4, -0.47),
                yaw=0.4 * j * sin(t * 5),
                run=1.62 if v < 4.23 else 0,
            )
        snow(162)
        if 18.72 < t < 19.54:
            B(
                -d * 2.71,
                1.35 + 0.12 * cos(20 * t),
                z + 0.31,
                0.47,
                0.26,
                0.27,
                "ffb676",
            )
        if t < 19.54:
            cam(
                (1.88 * cos(v * 1.6), 2.01 + 0.18 * cos(t * 20), z + 6.8),
                (0, 3.67, z),
                1.52,
                0.04 * sin(t * 9),
            )
        else:
            tree(M(-2.64, 1.32, z - 3.74, 1.47))
            cam(
                (-1.37, 1.42, 13.54 - 0.61 * (t - 19.54)),
                (-2.6, 2.09, z),
                1.46,
                0.11 * sin(t * 4),
            )
    elif t < 32.69:
        dino(M(0, 0, -2, 1.31), 1, cry=True)
        snow(64)
        if t < 27.42:
            v = t - 25.81
            cam((2.21 - v * 0.46, 7.26, 5.46 - v * 0.43), (1.31, 6.94, 0.2), 1.91)
        else:
            v = E(27.48, 31.78, t)
            cam(
                (0.1 + 0.96 * v, 7 - 3.46 * v, 9 - 6 * v),
                (0.96 * v, 5.89 - v * 2.35, 0.82),
                1.98,
                0.077 * sin(t * 3),
            )
    elif t < 40.27:
        v = t - 32.69
        person(-1.08, 0.6, 0, 1, -0.46, turn=-0.62, tilt=0.23, yaw=-0.24)
        person(
            0.76,
            0.65,
            2,
            0.68,
            0.54 - 1.34 * E(37.31, 39.07, t),
            (-1.44, 0.1),
            turn=0.44,
            tilt=-0.21,
            yaw=-0.27 * E(37.6, 39, t),
        )
        if t < 34.28:
            cam((0.19, 2.98, 7 - v), (-0.82 + v * 0.89, 2.24, 0.6), 1.57)
        elif t < 36.4:
            cam((0.23, 2.74, 3.71 - 0.36 * (t - 34.28)), (-1, 2.98, 0.76), 1.98)
        else:
            cam(
                (-0.78 + 0.31 * (t - 36.4), 2.33, 3.3 - 0.17 * (t - 36.4)),
                (0.71, 2.11, 0.67),
                2.17,
                0.054 * sin(t * 3),
            )
    elif t >= 43:
        v = E(44.45, 47.98, t)
        for j in [-1, 1]:
            B(j * 6, 2, -1, 2, 4, 5, "ba5541")
            B(0, 0, 0, 5, 0.44, 6, ice, g=M(6 * j, 4, -1, a=0.46 * j))
        for i in range(20):
            B(
                0,
                0,
                0,
                1.9,
                0.29,
                0.43,
                wood,
                g=M(sin(i) * 5, 0.29, 3 * cos(i), a=0.2 * i, b=i),
            )
        person(-1.31, 4, mood=-0.99, tilt=-0.51)
        person(0.63, 4, 2, 0.68, 0.88, (-2.33, -2.44), tilt=-0.32)
        dino(M(1.76, 0, -1, 1.16, b=0.08 * t - 3.42), 0.69 - 0.69 * v)
        (
            dino(M(-2, 0, -14, 5.58 * E(43.42, 45.64, t), b=-0.1), 0.55, adult=True)
            if t > 43.44
            else None
        )
        snow(250)
        cam(
            (1 + 7 * v, 2.81 + 18 * v, 11 + 21 * v),
            (0, 3.21 + 13.12 * v, -3 * v),
            1.51,
            0.06 * cos(t * 4),
        )
    B(0, 0, 0, 195, 195, 195, (-1, 1, 1))
    return s.frame()


@lru_cache(None)
def font(n):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", n
    )


def finish(u):
    raw = shot(u)
    small = cv2.resize(raw, (W // 6, H // 6))
    glow = cv2.GaussianBlur(cv2.subtract(small, (205, 205, 205)), (13, 13), 3)
    im = Image.fromarray(cv2.addWeighted(raw, 1, cv2.resize(glow, (W, H)), 0.49, 0))
    if "clean" in sys.argv:
        return im
    d = ImageDraw.Draw(im)
    txt = [
        r.partition(" ")[2]
        for r in subs.splitlines()
        if float(r.partition(" ")[0]) <= u
    ][-1].upper()
    n = int(
        (
            0.078
            + 0.013
            * exp(
                -14
                * (
                    u
                    - max(
                        float(l.split()[0])
                        for l in subs.splitlines()
                        if float(l.split()[0]) <= u
                    )
                )
            )
        )
        * W
    )
    while max(d.textlength(w, font(n)) for w in txt.split("|")) > W * 0.851:
        n -= 1
    for i, l in enumerate(txt.split("|")):
        d.text(
            (0.476 * W, 0.723 * H + 1.07 * n * i),
            l,
            font=font(n),
            anchor="mm",
            fill="#ffe233" if i or 26 < u < 27.4 or u > 47 else "white",
            stroke_width=max(2, n // 12),
            stroke_fill="#100f23",
        )
    if label:
        f = font(int(W * 0.069))
        x = 0.485 * W
        y = 0.138 * H
        w = d.textlength(label, f) / 2 + W * 0.035
        d.rounded_rectangle(
            (x - w, y - 0.054 * W, x + w, y + 0.054 * W),
            W * 0.027,
            "#10182f",
            "#a6f726",
            max(2, W // 180),
        )
        d.text((x, y - 0.003 * W), label, font=f, anchor="mm", fill="white")
    return im


if __name__ == "__main__":
    if check:
        sheet = Image.new("RGB", (900, 1920))
        for i, v in enumerate(
            [
                0,
                0.57,
                1.35,
                2.9,
                4.26,
                6.55,
                8.6,
                9.72,
                11,
                12.43,
                14.45,
                15.83,
                17.4,
                18.9,
                20.4,
                22.11,
                24.79,
                26.54,
                28,
                29.61,
                31.86,
                33.7,
                35.4,
                36.7,
                39.24,
                41.52,
                42.93,
                43.75,
                46,
                47.75,
            ]
        ):
            sheet.paste(finish(v).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        sheet.save("check.jpg", quality=93)
    else:
        for i in range(round(30 * SECONDS)):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if i % 120 == 0:
                print(i, file=sys.stderr)
