from math import *
from functools import lru_cache
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import motor_v2 as m
from motor_v2 import M, I, sat
from personaje import draw_character_v2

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
  float sun=length(v+normalize(vec3(-.25,.21,-1.)));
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
  if(C.r>.98 && C.g>.74 && C.g<.78 && n.y>.95){
    float grain=fract(sin(dot(floor(P.xz*56.),vec2(12.981,78.233)))*45471.2);
    rgb=vec3(.94,.68,.41)*(.945+.057*grain+.026*sin(P.x*3.+sin(P.z*4.)))*(.66+.34*vis);
  }
  if(MP.z==1.)rgb*=1.-.19*smoothstep(.47,.496,max(abs(fract(P.x*.65)-.5),abs(fract(P.z*.65)-.5)));
  rgb=mix(rgb,fog_col,.8*smoothstep(20.,102.,d));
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


cv2.setNumThreads(1)
SECONDS = 38
subs = """0 ¿Cómo le meto|un gol
1 a 1.024 porteros?
2.96
3.37 Mi mejor amigo
4.33 me apostó que
5.02 no podía meter
5.81 once goles|seguidos.
7.51 El primero|fue fácil,
9.08 pero cada gol
10.03 duplicaba|los porteros.
11.56 ¡Dos!
12.29 ¡Cuatro!
13.18 ¡Ocho!
14.08 Con dieciséis
14.96 hice una chilena.
16.02 Con sesenta|y cuatro
17.38 rompí|el travesaño.
18.84 Con quinientos|doce…
20.04 ¡Ni veía|la portería!
21.99 Me faltaba|un gol.
23.44 Y se me ocurrió|algo.
24.78 ¡El que toque|el balón
25.99 se queda un año
26.97 sin internet!
27.94 Salieron todos
28.94 corriendo.
30.02 Pateé despacito…
31.81 Y justo|en la línea…
33.53
34.08 ¡Mi abuela|lo atajó!
35.56 Ella no usa|internet.
37.26"""
# A separate unit cube mesh for the stadium and the 1,024 articulated keepers.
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


def palm(x, z, k):
    f = M(x, 0, z, k, a=0.13 * sin(x))
    B(0, 5, 0, 0.59, 10, 0.59, "a85925", g=f)
    for j in range(8):
        r = f @ M(0, 10, 0, b=j * pi / 4)
        B(0, 0.39, 1.64, 1.41, 0.23, 3.48, "168b59", g=r @ M(r=-0.24))
        B(0, 0.43, 4.35, 1.05, 0.24, 2.56, "60c843", g=r @ M(0, 1.89, 0, r=0.54))
    for j in [-1, 1]:
        B(j * 0.44, 9.75, 0.36, 0.8, 0.86, 0.79, "794029", 1, f)


@lru_cache(None)
def field():
    old = s.objs
    s.clear()
    s.objs.append([])
    q(0, -1, 0, 134, 2, 104, "ffc474")
    q(0, -2.8, 0, 242, 2, 244, "109ac2")
    for j in (-1, 1):
        for i in range(11):
            z = i * 9 - 45
            palm(j * (29 + sin(i) * 2), z, 0.83 + 0.25 * sin(z))
            q(j * 25, 1.02, z, 1, 2.02, 9, "ed3257" if i % 2 else "164bd5")
            for l in range(4):
                q(j * (27 + l), l + 1.3, z, 1.2, 0.63, 9, "833f2b")
                for h in range(5):
                    x = j * (27 + l)
                    v = z + 1.74 * h - 3.5
                    q(
                        x,
                        l + 2,
                        v,
                        0.74,
                        0.94,
                        0.86,
                        ["277ed1", "ffc408", "fa4774", "06bea6", "f8faf3"][
                            (i + l + h) % 5
                        ],
                    )
                    q(x, l + 2.79, v, 0.58, 0.62, 0.61, "c27745" if h % 2 else "ffbf82")
        for i in (-1, 1):
            x = j * 19
            z = i * 22
            B(x, 8, z, 0.38, 16, 0.38, navy)
            B(x, 16, z, 5, 2.34, 0.64, navy)
            for k in range(5):
                for a in [-1, 1]:
                    q(x + k - 2, 16 + a * 0.53, z, 0.75, 0.79, 0.87, warm)
        for x in (-15, 15):
            palm(x, 36 * j, 1.07)
        q(j * 17, 0.02, 0, 0.18, 0.029, 65, cream)
        q(0, 0.023, j * 32, 34, 0.029, 0.16, cream)
    for i in range(28):
        a = i * 2 * pi / 28
        q(0, 0, 0, 1.42, 0.025, 0.14, cream, g=M(6 * sin(a), 0.022, 6 * cos(a), b=-a))
    for i in range(26):
        x = 17 * sin(i * 2.399)
        z = 14 * cos(i * 1.27)
        q(x, 0.006, z, 1.35, 0.01, 0.071, "e89850")
    for i in range(16):
        q(-37 + 5 * i, -1, -62, 0.2, 0.12, 3, aqua)
        q(-37 + 5 * i, 1, -51, 0.17, 3, 0.17, wood)
        q(-37 + 5 * i, 2, -51, 4.72, 0.94, 0.21, "02a8c9" if i % 2 else "ce2e59")
    arr = s.objs
    s.objs = old
    return arr


def pitch():
    for o, c in zip(s.objs, field()):
        o.extend(c)


def goal(z=-6, breakage=0):
    for j in (-1, 1):
        B(6 * j, 3.05, z, 0.295, 6.1, 0.295, "fcffff")
        B(6 * j, 3.05, z - 2, 0.11, 6.1, 0.13, "fff1ad")
        B(6 * j, 6, z - 1, 0.22, 0.22, 2, cream)
        for u in range(4):
            B(j * 6, 0.44 + 1.52 * u, z, 0.31, 0.59, 0.31, "ee3050")
        if breakage:
            f = M(j * 6, 6, z, a=-j * 0.94 * breakage)
            B(-j * 3, 0, 0, 6, 0.33, 0.33, cream, g=f)
    if not breakage:
        B(0, 6, z, 12.34, 0.34, 0.34, "ffffff")
    for i in range(25):
        q(i * 0.5 - 6, 3, z - 2, 0.048, 6, 0.05, "f6ffff")
    for i in range(13):
        q(0, i * 0.5, z - 2, 12, 0.05, 0.048, "f6ffff")


def wall(n, t, run=0, far=False):
    # Procedural 3D rows. One transform per body part and goalkeeper.
    cols = min(n, 32) if far else min(n, 5)
    k = 0.585 if far else 0.94
    if not far and n == 16:
        cols = 4
    idx = np.arange(n, dtype="f")
    row = idx // cols
    cx = idx % cols - (cols - 1) / 2
    x = cx * 2.23 * k
    z = (20 - row * 1.42) if far else -4.61 + row * 2.04
    if n == 16:
        z = -7.96 + row * 1.38
    if far and n < 512:
        z = -4.52 + row * 1.59
        x *= 0.87
    phase = idx * 0.66 + row * 0.2 + t * 7
    jump = np.maximum(0, np.sin(phase)) ** 2
    y = 0.038 + 0.47 * jump * k
    if run:
        x += np.sign(cx) * run * 23.1
        z += np.sin(row) * 0.12 * run
    skin = np.array([m.color(c) for c in ["ffc286", "ad5835", "e8905b", "733426"]])[
        np.arange(n) % 4
    ]
    hair = np.array([m.color(c) for c in [navy, "401827", "6b3425"]])[np.arange(n) % 3]
    parts = []

    def part(px, py, pz, a, b, c, col):
        data = np.zeros((n, 22), "f")
        data[:, [0, 5, 10, 15, 19]] = [a * k, b * k, c * k, 1, 0.61]
        data[:, 12] = x + k * px
        data[:, 13] = y + k * py
        data[:, 14] = z + k * pz
        data[:, 16:19] = m.color(col) if type(col) == str else col
        parts.append(data)

    part(0, 1.69, 0, 1.12, 1.21, 0.63, "68e613")
    part(0, 1.08, 0, 1.03, 0.39, 0.62, "193454")
    part(0, 2.85, 0, 1.05, 1.07, 0.93, skin)
    part(0, 3.34, 0, 1.13, 0.32, 1.02, hair)
    part(0, 3.16, 0.48, 1.116, 0.126, 0.046, "fc2962")
    part(0, 2.58, 0.477, 0.24, 0.085, 0.052, navy)
    for j in [-1, 1]:
        part(j * 0.22, 2.9, 0.473, 0.115, 0.18, 0.042, navy)
        part(j * 0.28, 0.63, 0.24 * j * np.sin(phase) * run, 0.36, 1, 0.43, "184476")
        part(
            j * 0.28,
            0.134,
            0.069 + 0.24 * j * np.sin(phase) * run,
            0.43,
            0.26,
            0.63,
            cream,
        )
        part(j * 0.721, 2.37 + 0.19 * jump, 0, 0.32, 1.32, 0.45, "23ad39")
        part(j * 0.754, 3.16 + 0.36 * jump, 0.085, 0.51, 0.56, 0.51, "f5ffff")
        part(j * 0.754, 2.98 + 0.36 * jump, 0.371, 0.51, 0.111, 0.069, "ff402d")
    s.objs[2] = np.concatenate(
        [np.asarray(s.objs[2], dtype="f4").reshape(-1, 22), *parts]
    )


def lips():
    for a, b, v in [
        (24.79, 25.37, "el ke toke"),
        (25.37, 26, "el balon"),
        (26, 26.53, "se keda"),
        (26.53, 26.98, "un año"),
        (26.98, 27.74, "sin internet"),
    ]:
        if a <= t < b:
            return v[int((t - a) * len(v) / (b - a))]
    return " "


def actor(
    g,
    k=0,
    mood=0.4,
    arms=(0, 0),
    tilt=0,
    yaw=0,
    look=0,
    walk=None,
    kick=0,
    talk=False,
    lean=0,
):
    s.hands = []
    s.kick = kick
    pal = [
        m.BLUE_V2_PALETTE,
        ("b46742", "ff5817", "2b1832", "ffbd25", navy),
        ("ffb476", "cd225c", "e2d9dc", "ffb137", "733688"),
    ][k]
    draw_character_v2(
        s,
        g,
        pal,
        k == 0,
        mood,
        arms=arms,
        elbows=(-0.44, -0.44),
        tilt=tilt,
        yaw=yaw,
        look=look,
        t=t,
        gait=walk,
        viseme=lips() if talk else None,
        lean=lean,
    )
    h = s.head
    if k == 1:
        B(0, 0.42, 0.11, 1.18, 0.19, 1.05, "ffdb32", g=h)
        for j in range(-2, 3):
            B(j * 0.218, 0.61, 0.06, 0.34, 0.39 + 0.08 * cos(j), 0.89, "28192f", 1, h)
    if k == 2:
        B(0, 0.75, -0.32, 0.77, 0.8, 0.8, "ebefff", 1, h)
        B(0, 0.59, -0.29, 0.86, 0.137, 0.86, "de2166", g=h)
        B(0, 1.86, 0.335, 0.86, 0.97, 0.07, cream, g=g)
        for j in (-1, 1):
            B(j * 0.56, -0.26, 0.24, 0.14, 0.186, 0.14, "ffbc0d", 1, h)
            for l in (-1, 1):
                B(
                    j * 0.24 + l * 0.216,
                    -0.02,
                    0.642,
                    0.035,
                    0.393,
                    0.055,
                    "550830",
                    g=h,
                )
                B(
                    j * 0.24,
                    -0.02 + 0.182 * l,
                    0.642,
                    0.437,
                    0.048,
                    0.055,
                    "550830",
                    g=h,
                )
            B(j * 0.44, 0.24, 0.444, 0.23, 0.28, 0.29, "f5eff5", 1, h)
        B(0, 0.016, 0.644, 0.12, 0.04, 0.04, "550830", g=h)
    return s.shoe, s.hands


def mitt(f):
    B(0, -0.52, 0, 0.45, 0.61, 0.43, "e42236", g=f)
    B(0, -0.29, 0, 0.474, 0.13, 0.46, cream, g=f)
    for u in [-1, 1]:
        B(0, -0.61 + 0.116 * u, 0.22, 0.395, 0.053, 0.023, "ffa82a", g=f)


def sparks(pos, u, amount=30):
    for i in range(amount):
        a = i * 2.4
        v = 2 + i % 7
        g = M(
            pos[0] + v * cos(a) * u,
            pos[1] + v * sin(a) * u - 5 * u * u,
            pos[2] + (i % 7 - 2) * u,
            a=a + u * 6,
            r=a - u * 8,
        )
        B(0, 0, 0, 0.112, 0.31, 0.092, [warm, "fff4cc", "f83452", aqua][i % 4], g=g)


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.append([])
    s.set_sky((1, 0.606, 0.282), (0.29, 0.133, 0.654), (1, 0.653, 0.51))
    pitch()
    if t < 2.26 or 19.96 <= t < 22 or 27.91 <= t < 30:
        v = t if t < 3 else t - 19.96 if t < 22 else t - 27.91
        run = E(0.07, 1.73, v) if t > 27 else 0
        goal(-26)
        if t < 3:
            r = E(-0.08, 2.28, v)
            cam(
                (0.2 + 6 * r, 3 + 40 * r, 23.6 + 26 * r),
                (0, 1, 17 - 19 * r),
                1.84 - r * 0.51,
                -0.12 + 0.21 * r,
            )
        elif t < 22:
            cam(
                (4 * sin(1.3 * v), 6 + 12 * v, 29 + 3 * v),
                (0, 1, 9 - v * 4),
                1.44,
                0.09 * cos(v * 2),
            )
        else:
            cam(
                (0, 34 - 8 * v, 46 - 8 * v),
                (0, 1, -7),
                1.18 + 0.23 * v,
                -0.13 + 0.11 * v,
            )
        label = "1.024 PORTEROS" if t < 22 else "¡SIN INTERNET!"
        if t < 2.26 and t < 0.39:
            v = E(0, 0.39, t)
            g = M(-0.09 - 1.22 * v, 3.02 + 0.83 * v, 22.04 - 0.52 * v, a=0.28 + v)
            B(0, 0, 0, 0.568, 0.68, 0.39, cream, g=g)
            B(0.262, -0.076, 0, 0.224, 0.38, 0.29, cream, g=g)
            for j in range(4):
                B(0.14 * j - 0.21, 0.349, 0, 0.121, 0.25, 0.33, "f3fdff", g=g)
            B(0, -0.395, 0, 0.591, 0.17, 0.39, "f92140", g=g)
        wall(1024, t, run, True)
    elif t < 3.32 or 21.99 <= t < 27.91:
        v = t - 2.26 if t < 4 else t - 22
        idea = E(23.41, 24.09, t)
        shout = E(24.66, 24.94, t)
        _, hands = actor(
            M(0, 0.02, 0),
            mood=-0.96 + 1.79 * idea,
            tilt=-0.15 + 0.13 * sin(t * 4),
            look=sin(t * 6),
            arms=(-0.28 - 1.64 * shout, -0.25 - 2.5 * idea),
            talk=t > 24.76,
        )
        if shout:
            f = hands[0] @ M(0, -0.48, 0.06, r=1.71)
            B(0, 0, 0, 0.15, 0.61, 0.15, navy, g=f)
            B(0, 0.36, 0, 0.32, 0.34, 0.32, "42465b", 1, f)
        if t < 3.32:
            cam((0.38 - 0.62 * v, 2.94, 3.35 - 0.66 * v), (0, 3.05, 0.48), 2.16, -0.083)
        elif t < 23.46:
            cam((-0.84 + 0.42 * v, 2.91, 4.86 - 0.68 * v), (0, 2.83, 0.22), 2.09)
            label = "10 / 11 GOLES"
        elif t < 24.76:
            cam((0.85 * sin(t * 3), 3.24, 3.03), (0, 3.13, 0.31), 2.19, 0.085)
        else:
            cam(
                (-1.01 + 0.51 * (t - 25), 2.26, 4.45 + 0.39 * sin(5 * t)),
                (0, 2.84, 0.33),
                1.98,
                -0.076 * cos(t * 3),
            )
    elif t < 7.49:
        v = t - 3.32
        actor(
            M(-1.16, 0.02, 0, b=-0.69),
            mood=0.51,
            tilt=0.11 * sin(v * 4),
            arms=(-0.25, -0.72),
            look=1,
        )
        actor(
            M(1.16, 0.02, 0, b=0.65),
            1,
            0.98,
            arms=(-0.87, -0.22 - 2.5 * E(4.21, 5.36, t)),
            look=-1,
            tilt=0.17 * cos(4 * t),
        )
        ball(0, 0.52, 0.75, 0.51)
        if t < 5.73:
            cam((-1.33 + v, 2.44, 8.41 - v * 0.59), (0, 2.02, 0), 1.66)
        else:
            cam(
                (0.07, 2.68, 4.98 - 0.45 * (t - 5.73)),
                (0.94, 2.73, 0.13),
                1.99,
                0.06 * sin(3 * t),
            )
            label = "0 / 11 GOLES"
    elif t < 9.07:
        goal()
        v = sat((t - 7.76) / 1.03)
        ball(3.71 * v, 0.52 + 2.94 * v - 1.73 * v * v, 5.6 - 12.16 * v, 0.5, v * 13)
        cam(
            (1.55 + 4.15 * v, 1.36 + v, 11.3 - 11 * v),
            (v * 2.68, 1.91, 4 - 9.3 * v),
            1.51,
            -0.12,
        )
        label = "1 / 11 GOLES" if v > 0.97 else "1 PORTERO"
        wall(1, t)
    elif t < 14.07:
        goal()
        n = 1 if t < 9.81 else 2 if t < 12.27 else 4 if t < 13.16 else 8
        start = {1: 9.07, 2: 9.81, 4: 12.27, 8: 13.16}[n]
        v = t - start
        if v < 0.56:
            sparks((0, 2, -3.4), v)
        if t > 11.53:
            p = sat((t - max(start, 11.53)) / 0.61)
            ball(5.38 * p, 0.51 + 5.1 * p, 5 - 12 * p, 0.48, p * 12)
        cam(
            (1.88 * sin(2.19 * t), 2.64 + n * 0.463, 5.43 + sqrt(n) * 2.2),
            (0, 2.2, -3.7),
            1.56,
            0.067 * cos(7 * t),
        )
        label = str(n) + (" PORTEROS" if n > 1 else " PORTERO")
        wall(n, t)
    elif t < 15.39:
        goal(-9)
        v = E(14.18, 15.81, t)
        a = -pi * 1.15 * v
        # BLUE faces +Z. Rotate around hips to bring right boot overhead.
        g = M(0, 1.32 + 2.51 * sin(pi * v) + 0.72 * v, 0, r=a) @ M(0, -1.24, 0)
        shoe, _ = actor(g, mood=-0.3, arms=(-1.7, -0.47), kick=E(14.51, 15.15, t))
        boot = (shoe @ [0, -0.07, 0.41, 1])[:3]
        u = t - 15.1
        if u <= 0:
            pos = (0.25, 5.84 - 1.83 * u, -0.437 - 1.63 * u)
        else:
            pos = (0.25 + 8 * u, 5.84 - 2.61 * u - 2.1 * u * u, -0.437 - 15 * u)
        ball(*pos, 0.455, 9 * t)
        cam((5.98 - 1.36 * v, 3.08, 6.63 + v), (0, 3.3, -0.22), 1.74, -0.15 + 0.24 * v)
        label = "16 PORTEROS"
        wall(16, t)
    elif t < 15.99:
        goal(-9)
        u = t - 15.1
        ball(0.25 + 8 * u, 5.84 - 2.61 * u - 2.1 * u * u, -0.437 - 15 * u, 0.455, t * 9)
        cam((7.61, 4.45, -4.7), (4.54, 3.39, -9.02), 1.61, -0.155)
        label = "16 PORTEROS"
        wall(16, t)
    elif t < 19.96:
        v = t - 17.94
        goal(-6, E(0, 0.62, v)) if t < 18.94 else goal(-26)
        if t < 16.23:
            label = "32 PORTEROS"
        elif t < 18.44:
            label = "64 PORTEROS"
        elif t < 18.7:
            label = "128 PORTEROS"
        elif t < 18.94:
            label = "256 PORTEROS"
        else:
            label = "512 PORTEROS"
        if t < 18.94:
            p = sat((t - 16.48) / 1.46)
            z = 10 - 15.84 * p - 4 * max(0, v)
            y = 0.55 + 5.06 * p + 1.36 * sin(p * pi) - 2.7 * max(0, v)
            ball(0, y, z, 0.49, t * 17)
            if v >= 0:
                sparks((0, 6, -6), v, 58)
            if t < 17.39:
                cam(
                    (1.88 * cos(t * 4), y + 1.38, z + 6.41),
                    (0, 2.65, -6.88),
                    1.35,
                    -0.145 * sin(t * 5),
                )
            else:
                cam(
                    (1.09 + 1.52 * v, 4.18, 3.17),
                    (0, 5.49, -6),
                    1.56,
                    0.07 * cos(t * 7),
                )
            wall(int(label.split()[0]), t, far=True)
        else:
            frac = sat((t - 18.94) / 0.97)
            ball(0.6, 2.3 + 39 * frac * (1 - frac), 25 - 52 * frac, 0.69, t * 12)
            cam((4, 21, 37), (0, 1, 5), 1.29, -0.07)
            wall(512, t, far=True)
    elif t < 31.83:
        u = t - 30
        shoe, _ = actor(
            M(0, 0.02, 0),
            mood=0.66,
            kick=E(30.01, 30.49, t) * (1 - E(30.5, 31, t)),
            arms=(-0.75, -0.78),
        )
        p = max(0, u - 0.42)
        ball(0.25, 0.49, 1.66 + 2.56 * p, 0.48, p * 5.3)
        cam(
            (1.76 - 0.61 * u, 0.54, 4.5 + 2.68 * p),
            (0.25, 0.58, 1.15 + 2.56 * p),
            1.81,
            -0.097,
        )
    else:
        goal(0)
        u = t - 31.83
        q(0, 0.019, 0, 12, 0.034, 0.184, cream)
        v = E(33.45, 34.19, t)
        z = max(0.54, 4.7 - 2.58 * u)
        hand = E(33.28, 33.445, t)
        g = M(0, 0.02, -0.43, r=0.34 * (1 - v))
        if t > 33.28:
            _, hands = actor(
                g,
                2,
                0.79,
                tilt=0.22 * cos(t * 4),
                arms=(-0.62 - 0.32 * v, -0.62 - 0.32 * v),
                lean=0.76 * (1 - v),
                look=sin(t * 3),
            )
            for j in [-1, 1]:
                f = hands[(j + 1) // 2]
                target = M(
                    (0.699 + 1.45 * (1 - hand)) * j, 0.485 + 1.34 * v, 0.545, r=-1.06
                )
                line((f @ [0, -0.31, 0, 1])[:3], target[:3, 3], 0.348, "cd225c")
                mitt(target @ M(0, 0.52, 0))
        ball(0, 0.485 + 1.34 * v, z, 0.48, min(3.21, u * 5.37))
        if t < 33.98:
            cam((2.51, 0.45 + 0.12 * u, 2.13 + 0.48 * z), (0, 0.58 + 1.34*v, z), 2.29, 0.029)
        elif t < 35.56:
            cam(
                (-0.74 + 0.8 * (t - 34), 2.09, 6.32 - 0.76 * (t - 34)),
                (0, 2.09, 0),
                1.92,
                -0.077,
            )
        else:
            cam(
                (0.34 * sin(4 * t), 3, 3.56 - 0.41 * E(35.62, 36.75, t)),
                (0, 2.91, -0.12),
                2.31,
                0.047,
            )
    # sky lives in a separate base mesh
    B(0, 0, 0, 189, 189, 189, (-1.0, 1.0, 1.0))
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
    n = int(0.089 * W)
    while max(d.textlength(w, font(n)) for w in txt.split("|")) > W * 0.851:
        n -= 1
    for i, l in enumerate(txt.split("|")):
        d.text(
            (0.476 * W, 0.723 * H + 1.07 * n * i),
            l,
            font=font(n),
            anchor="mm",
            fill="#ffe233" if i or 11.56 < u < 14.08 or u > 35.56 else "white",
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
        im = Image.new("RGB", (900, 1920))
        for i, u in enumerate(
            [
                0.05,
                1.1,
                2.02,
                2.78,
                4,
                6,
                8,
                8.79,
                10.25,
                11.94,
                12.63,
                13.57,
                14.25,
                15.17,
                15.72,
                16.54,
                17.79,
                18.44,
                19.46,
                21.23,
                22.76,
                24.3,
                26.38,
                28.74,
                29.75,
                30.43,
                32.16,
                33.7,
                34.81,
                36.27,
            ]
        ):
            im.paste(finish(u).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        im.save("clean.jpg" if "clean" in sys.argv else "check.jpg", quality=94)
    else:
        for i in range(
            int(os.getenv("FIRST", 0)), int(os.getenv("LAST", SECONDS * 30))
        ):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if not i % 30:
                print(i, file=sys.stderr, flush=True)
