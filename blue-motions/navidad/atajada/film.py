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
  if(MP.z>8.5){
    vec3 g=abs(normalize(Q));vec3 dirs=(g+1.618034*g.yzx)/1.902113;
    float f=max(dirs.x,max(dirs.y,dirs.z));
    rgb*=mix(vec3(1.),vec3(.028,.067,.15),smoothstep(.926,.934,f));
    rgb*=.84+.16*smoothstep(.0,.018,abs(f-.93));
  }
  float rim=1.-abs(dot(n,v));rim*=rim;
  rgb+=rim*rim*mix(vec3(.13,.39,.66),vec3(.91,.47,.15),.5-.5*n.x);
  rgb+=vec3(.92,.71,.53)*vis*(1.-MP.x)*pow(max(0.,dot(n,normalize(v+vec3(-.42,.84,.34)))),24.)*.37;
  if(MP.z>2.5 && MP.z<3.5)rgb*=.985+.026*sin(140.*Q.x)*cos(153.*Q.y);
  vec3 l=magic-P;
  rgb+=vec3(.69,.29,.041)*(.3+.7*max(0.,dot(n,normalize(l))))/(.37+dot(l,l));
  rgb*=vec3(.93,.89,.93);
  rgb=mix(rgb,fog_col,smoothstep(14.,72.,d));
 }
 vec3 glow=magic-eye;
 if(length(glow)<80. && distance(eye,P)>length(glow)-.3)rgb+=vec3(.72,.42,.035)*exp(-length(normalize(glow)+v)*length(glow)*2.4);
 vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(rgb*(1.065-.39*dot(a,a)),1.);
}"""
sphere = m._sphere_mesh
m._sphere_mesh = lambda *_: sphere(16, 11)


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


def parcel(g, col):
    B(0, 0.39, 0, 1.13, 0.78, 0.99, col, g=g)
    B(0, 0.84, 0, 1.2, 0.17, 1.03, col, g=g)
    q(0, 0.48, 0, 0.15, 0.98, 1.05, gold, g=g)
    q(0, 0.48, 0, 1.22, 0.98, 0.14, gold, g=g)
    for j in [-1, 1]:
        B(j * 0.17, 1.06, 0, 0.43, 0.21, 0.24, gold, 1, g @ M(a=j * 0.13))


def santa(g, prop=""):
    laugh = 0.66 * E(5.58, 6.54, t)
    bite = 0
    drink = E(20.17, 21.15, t) - E(21.2, 21.6, t)
    p = 0
    h = g @ M(
        0,
        2.97 + 0.045 * sin(5 * t) + laugh * 0.1 * sin(19 * t),
        0,
        r=0.13 * bite - 0.18 * laugh + 0.16 + 0.16 * sin(6 * t),
        b=-0.23 + 0.18 * sin(t * 3) + p * 0.9,
    )
    for j in (-1, 1):
        B(j * 0.41, 0.69, 0, 0.64, 1.31, 0.69, red, g=g)
        B(j * 0.41, 0.24, 0.13, 0.72, 0.48, 0.98, navy, g=g)
    B(0, 1.7, 0, 1.99, 1.93, 1.46, "d71027", 1, g)
    B(0, 1.14, 0, 1.89, 0.29, 1.34, cream, g=g)
    B(0, 1.55, 0, 2, 0.29, 1.49, "21142c", g=g)
    B(0, 1.55, 0.76, 0.46, 0.33, 0.065, gold, g=g)
    B(0, 1.55, 0.81, 0.28, 0.18, 0.03, navy, g=g)
    B(0, 0, 0, 1.39, 1.19, 1.17, "ffa766", g=h)
    B(0, 0.61, 0, 1.64, 0.29, 1.39, cream, g=h)
    for i in range(5):
        B(
            -0.038 * i * i,
            0.84 + 0.145 * i,
            0,
            1.49 - 0.24 * i,
            0.34,
            1.32 - 0.215 * i,
            red,
            g=h @ M(a=0.09 * i),
        )
    B(-1.05, 1.01 + 0.11 * cos(7 * t), 0.04, 0.51, 0.51, 0.51, ice, 1, h)
    for j in (-1, 1):
        B(0.64 * j, -0.21, 0.22, 0.26, 0.81, 0.88, ice, g=h)
        B(0.46 * j, -0.112, 0.588, 0.26, 0.145, 0.047, "ff6257", 1, h)
        eye = 1 - 0.91 * max(laugh, max(cos(3.92 * t + 1), 0) ** 71, bite * 0.9)
        B(j * 0.289, 0.132, 0.593, 0.216, 0.27 * eye, 0.054, "29172a", 1, h)
        B(
            j * 0.289 - 0.025,
            0.13 + eye * 0.065,
            0.627,
            0.07,
            0.07 * eye,
            0.02,
            cream,
            1,
            h,
        )
        B(
            0,
            0,
            0,
            0.395,
            0.107,
            0.088,
            cream,
            g=h @ M(j * 0.302, 0.366 + 0.04 * sin(t * 8 + j), 0.604, a=j * 0.184),
        )
        B(
            0,
            0,
            0,
            0.6,
            0.26,
            0.229,
            cream,
            1,
            h @ M(j * 0.234, -0.169, 0.76, a=-j * 0.245),
        )
        for k in range(3):
            B(
                j * (0.53 - 0.207 * k),
                -0.46 - 0.13 * k,
                0.464,
                0.49,
                0.69,
                0.54,
                ice,
                1,
                h,
            )
        hand = [j * 1.11, 1.99 + 0.13 * sin(4 * t + j), 0.91]
        elbow = (j * 1.14, (hand[1] + 1.6) / 2, 0.37 - 0.55 * p * (j > 0))
        line((j * 0.68, 2.24, 0), elbow, 0.53, red, g)
        line(elbow, hand, 0.454, red, g)
        B(*hand, 0.52, 0.5, 0.52, cream, 1, g)
    B(
        0,
        -0.357,
        0.744,
        0.414,
        0.118 + 0.213 * max(bite, laugh * abs(sin(17 * t))),
        0.082,
        "68122a",
        1,
        h,
    )
    B(0, -0.058, 0.771, 0.343, 0.272, 0.258, "fc7157", 1, h)


s.meshes.append(s._make_vao(sphere(40, 28)))


def ball(p, rot=0, rad=0.39):
    B(
        0,
        0,
        0,
        2 * rad,
        2 * rad,
        2 * rad,
        "fff9e3",
        3,
        M(*p, r=0.5 * rot, b=rot, a=0.29 * rot),
        tex=9,
    )


def fir(x, z, h):
    g = M(x, 0, z, h / 5)
    B(0, 0.61, 0, 0.44, 1.22, 0.44, wood, g=g)
    for j in range(5):
        d = 3.06 - 0.47 * j
        B(
            0,
            1 + j * 0.75,
            0,
            d,
            1.24,
            d,
            "05785e" if j % 2 else "044c51",
            g=g @ M(b=0.42 * j),
        )
        B(0, 1.61 + j * 0.75, 0, d, 0.16, d, ice, g=g @ M(b=0.42 * j))
        for i in range(7):
            a = i * 0.9 + t * 0.084 + j
            B(
                0.52 * d * sin(a),
                1.24 + j * 0.75 + 0.16 * sin(2 * a),
                0.52 * d * cos(a),
                0.157,
                0.157,
                0.157,
                bulbs[(i + j) % 5],
                1,
                g,
            )
    star(g @ M(0, 5.08, 0, 0.68, b=0.43 * sin(t * 2)))


def paper(g, seal=True):
    B(0, 0, 0, 1.68, 1.08, 0.065, cream, g=g)
    for j in [-1, 1]:
        line((0.82 * j, 0.509, 0.036), (0, -0.08, 0.036), 0.02, "ce8c4d", g)
    if seal:
        B(0, -0.082, 0.06, 0.41, 0.41, 0.08, red, 1, g)
        star(g @ M(0, -0.082, 0.108, 0.174))


def house():
    q(0, -0.14, 0, 26, 0.26, 24, "a9532a")
    q(0, 3, -4, 22, 9, 0.42, "17405b")
    for j in range(-7, 8):
        q(j, 0.01, 0, 0.024, 0.017, 19, wood)
        q(j, 3, -3.77, 0.043, 8, 0.12, "337066")
        q(0.59 * j, 4.77 + 0.4 * cos(0.62 * j), -2.63, 0.21, 0.22, 0.19, bulbs[j % 5])
    for x in [-3, 3]:
        q(x, 2.55, -3.59, 3.3, 4, 0.22, navy)
        for i in [-1, 0, 1]:
            q(x + 1.58 * i, 2.55, -3.42, 0.109, 4.05, 0.13, cream)
            q(x, 2.55 + 1.95 * i, -3.42, 3.29, 0.119, 0.13, cream)
        for i in range(44):
            q(
                x + 1.44 * sin(6.7 * i),
                0.66 + (4.78 * i - t * 0.48) % 3.75,
                -3.46,
                0.058,
                0.06,
                0.06,
                ice,
            )
    if not 37.58 <= t <= 40.33:
        fir(-2.36, -1.3, 5.42)
    for j in range(4):
        parcel(
            M(-3.28 + j * 0.816, 0.03, -0.11, 0.68, b=0.54 * j),
            [red, green, navy, gold][j],
        )
    B(2.59, 1.19, -1.75, 2.73, 2.37, 1, "822636")
    B(2.59, 1.22, -1.22, 1.97, 1.87, 0.11, "2c1827")
    B(2.59, 2.48, -1.75, 2.98, 0.26, 1.42, cream)
    for j in range(13):
        B(
            2.64 + 0.69 * sin(j * 3.6),
            0.57,
            -1.04,
            0.29,
            0.71 + 0.45 * cos(t * 9 + j),
            0.26,
            bulbs[4] if j % 2 else warm,
            1,
        )
    s.prog["magic"].value = (1.92, 1.39, -0.82)


def stadium():
    for i in range(-8, 9):
        q(0, -0.088, i * 2, 34, 0.17, 2.001, "139477" if i % 2 else "128568")
    for j in [-1, 1]:
        q(j * 6.51, 0.011, -5, 0.086, 0.025, 9, ice)
        q(j * 3.82, 1.965, -9.32, 0.177, 3.96, 0.19, ice)
        q(j * 3.82, 0.042, -10.29, 0.119, 0.09, 2, ice)
        for k in range(7):
            q(j * 3.82, 1.9, -9.43 - 0.276 * k, 0.028, 3.81, 0.028, "a6aaba")
    q(0, 0.011, -0.5, 13.11, 0.025, 0.089, ice)
    q(0, 0.011, -9.31, 29, 0.025, 0.116, ice)
    q(0, 3.93, -9.32, 7.81, 0.187, 0.187, ice)
    q(0, 0.01, 1.41, 0.43, 0.021, 0.43, cream)
    for k in range(23):
        q(-3.78 + 0.344 * k, 1.95, -11.29, 0.027, 3.88, 0.027, "9eb7cf")
    for k in range(13):
        q(0, 0.32 * k, -11.29, 7.62, 0.023, 0.026, "9eb7cf")
        for j in [-1, 1]:
            q(j * 3.81, 0.32 * k, -10.3, 0.026, 0.023, 1.96, "a6aaba")
    for k in range(4):
        g = M(b=k * pi / 2)
        for row in range(4):
            z = -14.7 - row * 1.46
            y = 1.06 + row * 1.12
            q(0, y * 0.5, z, 42, y, 1.57, navy, g=g)
            q(0, y - 0.12, z + 0.8, 42, 0.086, 0.101, bulbs[(row + k) % 5], g=g)
            for i in range(-11, 12):
                n = i * 9.3 + row * 5 + k
                jump = (0.112 if t < 28.6 else 0.41) * (
                    0.5 + 0.5 * sin(n + t * (6 + i * 0.07))
                )
                h = y + 0.83 + jump
                x = i * 1.67 + 0.19 * sin(n + t * 3)
                col = [red, green, "2760fa", gold, "bb42ce", ice][(i + row * 3 + k) % 6]
                q(x, h - 0.63, z, 0.92, 0.89, 0.59, col, g=g)
                q(
                    x,
                    h,
                    z,
                    0.76,
                    0.68,
                    0.66,
                    ["f9a961", "9e462b", "ffc284"][(i + row) % 3],
                    g=g,
                )
                q(x, h + 0.344, z, 0.86, 0.22, 0.75, col, g=g)
                if row == 0 or t > 28.5:
                    for j in (-1, 1):
                        q(
                            x + 0.602 * j,
                            h - 0.14 + 0.28 * sin(n + t * 6 + j),
                            z,
                            0.23,
                            0.84,
                            0.26,
                            col,
                            g=g,
                        )
                        if not row:
                            q(
                                x + 0.158 * j,
                                h,
                                z + 0.338,
                                0.079,
                                0.115,
                                0.031,
                                navy,
                                g=g,
                            )
        q(0, 6.6, -19, 41, 0.41, 1.2, ice, g=g)
        for i in range(29):
            q(
                (i - 14) * 1.32,
                6.31 + 0.19 * cos(i * 0.9),
                -18.2,
                0.24,
                0.24,
                0.24,
                bulbs[i % 5],
                g=g,
            )
        for j in [-1, 1]:
            q(j * 8, 8, -18.91, 0.18, 6, 0.19, navy, g=g)
            for i in range(5):
                for l in range(2):
                    q(
                        j * 8 + i * 0.57 - 1,
                        10.56 + l * 0.55,
                        -18.64,
                        0.495,
                        0.48,
                        0.23,
                        ice if i % 2 else aqua,
                        g=g,
                    )
    for j in [-1, 1]:
        fir(j * 7.76, -12.15, 7.6)
    # Marcador de siete segmentos
    q(0, 8.05, -17.34, 8.64, 3.27, 0.39, navy)
    for j in [-1, 1]:
        for i in range(3):
            q(1.52 * j, 7.03 + i * 1.02, -17.11, 1.43, 0.18, 0.097, warm)
        for i in [-1, 1]:
            q(1.52 * j - 0.625 * i, 8.05 + 0.498 * i, -17.11, 0.18, 1.07, 0.097, warm)
        q(0, 8.05 + j * 0.37, -17.11, 0.195, 0.23, 0.08, ice)
        star(M(j * 3.33, 8.05, -17.06, 0.72, a=t * 0.26))
    for i in range(205):
        z = 14.1 * sin(832 * i)
        q(
            14 * cos(i * 6.791) + 0.82 * sin(i + t),
            (0.69 * i - t * (0.95 + 0.14 * (i % 5))) % 12,
            z,
            0.049,
            0.052,
            0.054,
            cream,
        )


def blue(g, mood, arms=(-0.34, -0.37), pitch=0.04, yaw=0, run=0, kick=0):
    s.hands = []
    s.kick = kick
    draw_character_v2(
        s,
        g,
        mood=mood,
        arms=arms,
        elbows=(-0.49, -0.54),
        tilt=pitch + 0.028 * cos(t * 5),
        yaw=yaw + 0.055 * sin(4 * t),
        look=0.29 * sin(t * 3),
        t=t,
        gait=(t * 2.38, run, 0, 1, 0.94),
        lean=0.17 * run,
    )
    s.kick = 0
    return np.mean([(f @ [0, -0.53, 0.03, 1])[:3] for f in s.hands], axis=0)


def kid(g, mood, arm=-1.1, shout=False):
    s.hands = []
    draw_character_v2(
        s,
        g,
        ("ffab64", "00b895", "371632", gold, "163051"),
        False,
        mood,
        arms=(arm - 0.042 * cos(t * 5), arm + 0.04 * cos(t * 5)),
        elbows=(-0.42, -0.42),
        tilt=-0.057 + 0.046 * sin(5 * t),
        yaw=0.076 * sin(t * 4),
        look=0.28 * cos(t * 3),
        t=t,
        viseme="aeamoi"[int(11 * t) % 6] if shout else None,
    )
    h = s.head
    for i in range(-2, 3):
        B(
            0.211 * i,
            0.348,
            0.458,
            0.242,
            0.219 + 0.096 * cos(i * 3.3),
            0.196,
            "371632",
            g=h @ M(a=0.05 * i),
        )
    B(0, 0.54, -0.027, 1.26, 0.24, 1.2, cream, g=h)
    B(0, 0.747, -0.06, 1.19, 0.31, 1.12, red, g=h)
    B(0.09, 0.939, -0.09, 0.88, 0.239, 0.86, red, g=h)
    B(0.324, 1.056, -0.078, 0.412, 0.422, 0.41, cream, 1, h)
    star(h @ M(0, 0.68, 0.574, 0.18))
    for j, f in zip([-1, 1], s.hands):
        B(0, -0.5, 0.022, 0.45, 0.58, 0.446, cream, g=f)
        B(0, -0.326, 0.022, 0.47, 0.136, 0.461, red, g=f)
        for i in range(3):
            B(0.145 * (i - 1), -0.719, 0.053, 0.126, 0.249, 0.424, ice, g=f)
        B(-0.218 * j, -0.486, 0.086, 0.154, 0.24, 0.231, cream, g=f)
    for j in [-1, 1]:
        B(0.328 * j, 1.942, 0.33, 0.081, 1.11, 0.048, "18eccc", g=g)
    star(g @ M(0, 1.99, 0.391, 0.282))
    return np.mean([(f @ [0, -0.56, 0.077, 1])[:3] for f in s.hands], axis=0)


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.extend([[], []])
    s.prog["magic"].value = (100, 100, 100)
    s.set_sky((0.38, 0.255, 0.55), (0.014, 0.033, 0.179), (0.218, 0.285, 0.59))
    a = sin(3 * t)
    c = cos(5 * t)
    if 1.78 <= t < 7.6 or t >= 32.7:
        house()
        if t < 7.6:
            santa(M())
            h = M(0, 1.86 + 0.07 * a, 1.126, 1.242, a=0.084 * c, r=-0.087)
            paper(h)
            if t < 3.08:
                f = E(1.78, 3.08, t)
                cam(
                    (0.11 + a * 0.16, 2.14, 1.65 + 3.47 * f),
                    (0, 2.11 + 0.38 * f, 1.03),
                    1.42,
                    0.125 * c,
                )
            elif t < 4.86:
                cam(
                    (-2.94 + 1.37 * (t - 3.08), 3.96, 5.64),
                    (0, 2.61, 0.32),
                    1.58,
                    0.055 * c,
                )
            elif t < 6.04:
                cam(
                    (0.31 * a, 3.13, 3.4 - 0.59 * E(4.86, 6.04, t)),
                    (0, 3.12, 0.64),
                    1.59,
                )
            else:
                f = sat((t - 6.04) / 1.56)
                star(
                    M(
                        0.11,
                        2.15 + 1.44 * f,
                        1.37 + 1.31 * f,
                        0.27 + f**24 * 0.42,
                        a=5 * f,
                    )
                )
                s.prog["magic"].value = (0.11, 2.15 + 1.44 * f, 1.37 + 1.31 * f)
                cam(
                    (0.92 * (1 - f), 2.38 + 1.1 * f, 5.77 - 2.11 * f),
                    (0, 2.73 + 0.8 * f, 0.4),
                    1.43,
                )
        elif t < 34.16:
            paper(M(-1, 0.42, 0.86, 0.74, a=-0.25, r=-1.12))
            blue(M(0.82, 0, 0.22, b=0.41), -0.21, pitch=0.43)
            cam(
                (-3.49 + 1.92 * (t - 32.7), 1.04, 5.64),
                (-0.44, 1.5, 0),
                1.58,
                0.106 * a,
            )
        elif t < 37.58 or 40.33 < t < 42.45:
            f = E(34.16, 35.76, t)
            p = blue(
                M(),
                -0.31 + 0.88 * E(40.33, 42.45, t),
                (-0.87 - 0.12 * f,) * 2,
                pitch=0.298 - 0.193 * E(40.33, 42.45, t),
            )
            paper(M(*p, 0.96, r=-0.21, a=0.027 * a))
            if t < 35.9:
                cam((0.82 - 0.47 * f, 2.99, 4.53 - 0.75 * f), (0, 2.69, 0.6), 1.45)
            elif t < 37.58:
                cam(
                    (-1.45 + 0.54 * (t - 35.9), 3.31, 3.32 - 0.62 * E(36.17, 37.58, t)),
                    (0, 3.03, 0.53),
                    1.68,
                )
            else:
                cam(
                    (0.88 * a, 2.96, 3.15 + 0.64 * E(40.33, 42.45, t)),
                    (0, 2.92, 0.46),
                    1.57,
                    0.047 * c,
                )
        elif t < 40.34:
            # Papel y lápiz en primer plano
            B(0, 1.15, 0, 7, 0.32, 5, wood)
            h = M(0, 1.349, 0, a=0, b=0.035 * a, r=-pi / 2)
            s.paper = h
            s.prog["magic"].value = (100, 100, 100)
            B(0, 0, 0, 2.16, 3.09, 0.043, cream, g=h)
            for i in range(10):
                q(0, 0.914 - 0.19 * i, 0.025, 1.78, 0.008, 0.002, "c9ccbd", g=h)
            for i in [-1, 1]:
                star(h @ M(0.81 * i, 1.26, 0.057, 0.152))
            B(1.34, 1.44, 0, 0.124, 0.122, 2.57, red, g=M(b=0.13))
            B(1.34, 1.44, 1.21, 0.137, 0.136, 0.25, gold, g=M(b=0.13))
            cam((0, 4.92 - 0.56 * E(37.58, 40.34, t), 0.33), (0, 1, 0), 1.58)
        else:
            f = E(42.45, 44.52, t)
            blue(M(-0.748, 0, 0, b=-0.33), 0.95, (-0.32, -0.21), 0.24, 0.22)
            g = M(0.862, 0.025, 0.39, 0.723, b=0.26, a=0.057 * sin(7 * t))
            p = kid(g, 1, -1.06 - 0.18 * f)
            ball(p, 0.27 * a)
            cam(
                (1.18 - 1.38 * f, 2.47 + 0.62 * f, 6.79 - 0.94 * f),
                (0.11, 2.21, 0.28),
                1.57,
                0.06 * a,
            )
    else:
        stadium()
        hook = t < 1.78
        v = E(27.55, 28.63, t)
        if hook:
            v = 0.74 + 0.235 * E(0, 1.78, t)
        leap = sin(pi / 2 * v) if t < 28.62 else 1 - E(28.75, 30.13, t)
        g = M(
            1.96 * v, 0.87 + 1.41 * leap, -8.82 + 0.49 * leap, 0.69, a=-0.978 * leap
        ) @ M(0, -1.236, 0)
        shout = 21.98 < t < 24.99
        arms = -1.28 if hook or 27.51 < t < 30.14 else -1.11 + 0.28 * a
        if 30.14 <= t:
            arms = -1.28 + 0.19 * E(30.14, 31.22, t)
        if shout:
            arms = -1.24 + 0.38 * c
        if not hook and t < 27.51:
            g = M(0.144 * a, 0.026, -8.82, 0.69, a=0.034 * c)
        hands = kid(g, 0.9 if t > 28.65 else (-0.14 if shout else -0.45), arms, shout)
        z = 7.08 - 4.45 * sat((t - 25.53) / 1.29)
        run = E(25.51, 25.78, t) - E(26.55, 26.83, t)
        kick = (
            -0.63 * E(26.37, 26.59, t)
            + 1.63 * E(26.59, 26.96, t)
            - 0.95 * E(26.96, 27.41, t)
        )
        blue(
            M(0.25, 0, z, b=pi),
            -0.68 if t < 28.6 else 0.94,
            (-0.51 + 0.36 * a, -0.41 - 0.31 * a) if t < 30 else (-2.56, -2.56),
            pitch=0.122 if t < 13.96 else 0.018,
            yaw=0.32 * sin(4 * t) if t < 14 else 0.029,
            run=run,
            kick=kick,
        )
        if hook:
            offset = 0.71 + 0.89 * (1 - E(0, 0.77, t))
            p = hands + [-0.33, 0.07, offset]
            ball(p, 2.3 * E(0, 1.43, t))
            if t < 1.13:
                f = E(0, 1.13, t)
                cam(
                    tuple(hands + [0.014 + 1.23 * f, 0.79, 3.22 - 0.38 * f]),
                    tuple(hands + [0.16, 0.28, 0.48]),
                    1.29,
                    -0.32 + 0.26 * f,
                )
            else:
                f = E(1.13, 1.78, t)
                cam(
                    tuple(p + [1.37 - 1.3 * f, 0.53 - 0.49 * f, 2.36 - 1.74 * f]),
                    tuple(p + [0.41 * (1 - f), 0.17 * (1 - f), 0]),
                    1.49,
                    0.12 * a,
                )
        else:
            start = np.array([0, 0.394, 1.41])
            if t < 26.83:
                p = start
            elif t < 28.58:
                r = sat((t - 26.83) / 1.75)
                r = 1 - (1 - r) ** 1.38
                fixed = np.array([2.57, 2.756, -7.56])
                p = start * (1 - r) + r * (fixed * (1 - v) + hands * v)
                p[1] += 0.98 * 4 * r * (1 - r)
            else:
                p = hands
            ball(p, 0.22 if t < 26.83 else 14 * min(1.76, t - 26.83))
            if 26.93 < t < 28.51:
                for j in range(16):
                    h = j * 0.49
                    d = (t * 8 + j * 0.281) % 1
                    q(
                        p[0] + 0.78 * sin(h) + 0.41 * (d + 0.61),
                        p[1] + 0.76 * cos(h) + 0.16 * (d + 0.61),
                        p[2] + 0.47 * d + 0.47,
                        0.029,
                        0.028,
                        0.68,
                        bulbs[1 + j % 2],
                    )
            if t > 28.57:
                for i in range(73):
                    h = 2.4 * i
                    r = (t - 28.57) * (2 + 0.47 * (i % 9))
                    y = 2.96 + r * sin(h) - 2.44 * (t - 28.57) ** 2
                    if y > 0.046 and r > 0.69:
                        q(
                            2.54 + r * cos(h),
                            y,
                            -7.54 + 0.4 * sin(i) * r,
                            0.086,
                            0.145,
                            0.052,
                            bulbs[i % 5],
                        )
                    if t > 29.78:
                        q(
                            6 * sin(37 * i),
                            9 - ((t - 29.8) * 3 + i * 0.631) % 9,
                            -9 + 5 * sin(i),
                            0.103,
                            0.19,
                            0.043,
                            bulbs[i % 5],
                        )
            if t < 10.09:
                f = E(7.6, 10.09, t)
                cam(
                    (7.24 - 11.1 * f, 13.26 - 8.1 * f, 14.3 - 3.62 * f),
                    (0, 1.21, -4.56),
                    1.19,
                    0.18 - 0.3 * f,
                )
            elif t < 12.11:
                f = E(10.09, 12.11, t)
                cam(
                    (-2.41 + 3.11 * f, 5.66 + 2.22 * f, -1.2 - 2.11 * f),
                    (0, 7.61, -17.3),
                    1.57,
                    0.053 * c,
                )
            elif t < 13.96:
                cam(
                    (1.27 * a, 0.56 + 0.33 * E(12.11, 13.96, t), -1.47),
                    (0, 0.81, 1.87),
                    1.61,
                    0.054 * a,
                )
            elif t < 15.12:
                cam(
                    (1.14 - 0.87 * E(13.96, 15.12, t), 2.52, 3.62),
                    (0.25, 3, 6.75),
                    1.82,
                )
            elif t < 16.34:
                f = E(15.12, 16.34, t)
                cam(
                    (1.22 - f, 3.22 - 1.51 * f, 6.39 - 9.62 * f),
                    (0, 1.39, -8.86),
                    1.68,
                    -0.07 * a,
                )
            elif t < 18.23:
                cam(
                    (0.88 * a, 1.24, -4.25 - 1.43 * E(16.34, 18.23, t)),
                    (0, 1.99, -8.77),
                    1.57,
                    0.072 * a,
                )
            elif t < 20.29:
                f = E(18.23, 20.29, t)
                cam(
                    (-2.84 + 4.86 * f, 0.74 + 1.77 * f, 3.11),
                    (0, 1.94, -8.8),
                    1.55,
                    0.042 * c,
                )
                label = "6 AÑOS"
            elif t < 21.98:
                cam(
                    (0.47 + 1.13 * a, 3.53, 3.05 + 0.72 * E(20.29, 21.98, t)),
                    (0.25, 2.97, 6.87),
                    1.7,
                    0.052 * c,
                )
            elif t < 23.65:
                cam(
                    (
                        -0.84 + 0.72 * E(21.98, 23.65, t),
                        1.77,
                        -6.05 - 0.55 * E(21.98, 23.65, t),
                    ),
                    (0, 2.04, -8.62),
                    1.58,
                )
            elif t < 25.6:
                f = E(23.65, 25.6, t)
                cam(
                    (1.23 - 0.97 * f, 0.32 + 2.61 * f, -5.53 - 0.62 * f),
                    (0, 1.61 + 0.48 * f, -8.68),
                    1.32,
                    0.09 * c,
                )
            elif t < 26.47:
                cam((1.74, 0.46, z - 3.58), (0.14, 1.34, z), 1.43, 0.074 * sin(t * 16))
            elif t < 26.88:
                cam(
                    (2.35, 0.53, 1.69 - 0.39 * E(26.47, 27.09, t)),
                    (0, 0.53, 1.81),
                    1.63,
                    0.07 * a,
                )
            elif t < 27.87:
                cam(
                    tuple(p + [2.16 - 1.17 * E(26.88, 27.42, t), 0.48, 2.46]),
                    tuple(p),
                    1.59,
                    0.23 * a,
                )
            elif t < 28.58:
                cam(
                    tuple(p + [2.04, 0.79, 1.78]),
                    tuple(p + [0.24, 0.04, -0.36]),
                    1.33,
                    0.168 * a,
                )
            elif t < 30.13:
                cam(
                    tuple(p + [1.61 + 0.56 * a, 1.14, 3.34]),
                    tuple(p + [0.25, 0.33, -0.31]),
                    1.43,
                    -0.21 * leap,
                )
            elif t < 31.3:
                f = E(30.13, 31.3, t)
                cam(
                    (3.36 * a, 2.7 + 5 * f, -3.6 + 6 * f),
                    (2, 1.52, -8.56),
                    1.39,
                    0.109 * c,
                )
            else:
                cam(
                    (1.83 * a, 1.65, -2.97 + 1.03 * E(31.3, 32.69, t)),
                    (0.22, 2.69, 2.64 + 0.01),
                    1.42,
                )
    B(0, 0, 0, 195, 195, 195, (-1, 1, 1))
    return s.frame()


subs = """0 Mi hermanito
.84 le pidió|a Santa
1.78 que yo fallara
2.64 el penal más
3.4 importante|de mi vida.
4.86 Y lo peor…
6.04 es que Santa|aceptó.
7.6 Era la final
8.42 del campeonato
9.11 de Navidad.
10.09 El marcador
10.91 estaba|empatado
12.11 y solo quedaba
13 un disparo.
13.96 Pero cuando miré
15.12 hacia la portería…
16.34 ¡Mi hermanito
17.2 estaba allí!
18.23 ¡Tenía apenas
19.06 seis años!
20.29 Pensé en|dejarlo ganar.
21.98 Hasta que|me gritó
22.94 que disparara
23.86 con todas|mis fuerzas.
25.6 Corrí,
26.47 golpeé el balón
27.83 y…
28.55 ¡Lo atajó!
30.13 Todo el estadio
31.24 explotó|de emoción.
32.7 Esa noche
33.61 encontré su|verdadera
34.85 carta de Navidad.
36.18 Y decía…
37.58 Querido Santa,
39.52 Quiero que|mi hermano
40.42 deje de|dejarme ganar.
42.45 Quiero|demostrarle
43.49 que ya soy bueno."""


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
    if 37.58 <= u <= 40.33:
        # Texto impreso en el plano de la carta con la proyección de la cámara.
        page = Image.new("RGBA", (640, 920))
        pen = ImageDraw.Draw(page)
        face = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
        for i, w in enumerate(
            [
                "Querido Santa,",
                "Quiero que mi",
                "hermano deje",
                "de dejarme",
                "ganar.",
                "",
                "Quiero demostrarle",
                "que ya soy bueno.",
                "Lucas",
            ]
        ):
            pen.text(
                (320, 85 + 87 * i),
                w,
                anchor="mm",
                fill="#a22532" if i in (0, 8) else "#132758",
                font=ImageFont.truetype(face, 48 if i != 6 else 46),
            )
        mvp = (
            np.frombuffer(s.prog["vp"].read(), dtype=np.float32).reshape(4, 4).T
            @ s.paper
        )

        def proj(x, y):
            a, b, _, d = mvp @ [x, y, 0.026, 1]
            return [W * (1 + a / d) / 2, H * (1 - b / d) / 2]

        corners = [
            proj(x, y)
            for x, y in [(-1.08, 1.545), (1.08, 1.545), (1.08, -1.545), (-1.08, -1.545)]
        ]
        warp = cv2.getPerspectiveTransform(
            np.float32([[0, 0], [640, 0], [640, 920], [0, 920]]), np.float32(corners)
        )
        ink = Image.fromarray(cv2.warpPerspective(np.asarray(page), warp, (W, H)))
        im.paste(ink, (0, 0), ink)
        return im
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
            fill="#ffe233" if i or 28.55 <= u < 30.13 or u > 43.48 else "white",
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
            "#40fff9",
            max(2, W // 180),
        )
        d.text((x, y - 0.003 * W), label, font=f, anchor="mm", fill="white")
    return im


if __name__ == "__main__":
    if check:
        sheet = Image.new("RGB", (900, 2560))
        for i, v in enumerate(
            [
                0,
                0.54,
                1.09,
                1.39,
                2.42,
                3.8,
                5.42,
                6.96,
                8.51,
                11.61,
                12.3,
                14.68,
                15.75,
                17.45,
                18.58,
                20.82,
                22.66,
                24.53,
                25.94,
                26.7,
                26.83,
                27.44,
                27.92,
                28.42,
                28.66,
                29.46,
                30.46,
                31.87,
                33.6,
                34.82,
                36.34,
                38.6,
                40.91,
                42.52,
                44.49,
                1.72,
                7.45,
                26.99,
                30.12,
                32.6,
            ]
        ):
            sheet.paste(finish(v).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        sheet.save("check.jpg", quality=91)
    else:
        for i in range(1344):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if i % 100 == 0:
                print(i, file=sys.stderr)
