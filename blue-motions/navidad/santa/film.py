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
  rgb=mix(rgb,fog_col,smoothstep(13.,66.,d));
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


def cookie(g, bite=0, clock=False):
    B(0, 0, 0, 1, 1, 0.22, "af5020", 1, g)
    B(0, 0.015, 0.032, 0.97, 0.97, 0.21, "f99b40", 1, g)
    for i in range(12):
        a = i * 2 * pi / 12
        B(
            0.363 * sin(a),
            0.363 * cos(a),
            0.11,
            0.083,
            0.09,
            0.066,
            "49191d",
            0,
            g @ M(a=0.14),
        )
    for i in range(5):
        B(
            0.195 * cos(4 * i),
            0.19 * sin(4 * i),
            0.13,
            0.073,
            0.085,
            0.05,
            "723222",
            0,
            g,
        )
    if clock:
        for l, a in [(0.31, -t * 6), (0.21, -t * 0.6)]:
            B(0, l / 2, 0.173, 0.043, l, 0.04, red, g=g @ M(a=a))
        B(0, 0, 0.194, 0.086, 0.086, 0.04, cream, 1, g)
    if 0 < bite < 0.65:
        for i in range(15):
            q(
                0.32 * cos(i * 5) * bite,
                0.31 + bite * (i % 4) - 5 * bite * bite,
                0.1 + bite * sin(i),
                0.05,
                0.045,
                0.04,
                "ffc357" if i % 3 else wood,
                g=g @ M(a=0.07 * sin(i)),
            )


def blue(g, mood, yaw, food=False):
    f = E(41, 41.88, t) - E(42.07, 42.74, t) if food else 0
    s.hands = []
    v = "santaaesteritmoter minamosenjulio"
    draw_character_v2(
        s,
        g,
        mood=mood,
        arms=(
            -0.69 + 0.35 * sin(5 * t),
            -1.44 - 0.16 * f if food else -1.45 + 0.59 * sin(4 * t),
        ),
        elbows=(-0.5, -0.84 if food else -0.55),
        arm_curl=0.06 + 1.25 * f if food else 0,
        yaw=yaw + 0.075 * sin(t * 5),
        look=-yaw * 0.56,
        tilt=0.05 * sin(6 * t) + 0.14 * f,
        blink=1 - 0.97 * (max(0, cos(3 * t + 1.1)) ** 95),
        t=t,
        viseme=(
            v[int((t - 22.88) * len(v) / 2.74)]
            if 22.88 < t < 25.62
            else ("a" if f > 0.76 else None)
        ),
    )
    if food:
        p = (s.hands[1] @ [0, -0.51, 0.06, 1])[:3]
        cookie(
            M(*p) @ M(-0.154, 0.161, 0.079, 0.57 - 0.13 * E(42, 42.09, t), a=t * 0.5),
            t - 42,
        )


def santa(g, prop=""):
    laugh = E(25.8, 26.1, t) - E(26.81, 27.15, t)
    bite = E(16, 16.91, t) - E(17.18, 17.9, t)
    drink = E(20.17, 21.15, t) - E(21.2, 21.6, t)
    p = E(26.55, 27.48, t)
    h = g @ M(
        0,
        2.97 + 0.045 * sin(5 * t) + laugh * 0.1 * sin(19 * t),
        0,
        r=0.13 * bite - 0.18 * laugh + 0.045 * cos(6 * t),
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
        if j < 0 and prop == "eat":
            hand = [-0.73 + 0.534 * bite, 1.97 + 0.49 * bite, 1.11 + 0.04 * bite]
        if j < 0 and prop == "milk":
            hand = [-0.81 + 0.39 * drink, 2 + 0.48 * drink, 1.24]
        if j > 0 and p:
            hand = [1.11 + 0.31 * p, 2 + 1.26 * p, 0.91 - 1.64 * p]
        elbow = (j * 1.14, (hand[1] + 1.6) / 2, 0.37 - 0.55 * p * (j > 0))
        line((j * 0.68, 2.24, 0), elbow, 0.53, red, g)
        line(elbow, hand, 0.454, red, g)
        B(*hand, 0.52, 0.5, 0.52, cream, 1, g)
        if j < 0 and prop == "eat":
            cookie(
                g @ M(*hand) @ M(0.166, 0.217, 0.074, 0.73 - 0.19 * E(17, 17.12, t)),
                t - 17,
            )
        if j < 0 and prop == "milk":
            cup = g @ M(*hand, r=-0.43 * drink) @ M(0.36, 0.077, 0)
            B(0, 0, 0, 0.749, 0.68, 0.74, "069b9b", g=cup)
            B(0, 0.34, 0, 0.756, 0.054, 0.75, cream, g=cup)
            star(cup @ M(0, 0, 0.38, 0.284))
            for i in range(10):
                v = (t + i * 0.1) % 1
                B(
                    0.09 * sin(10 * v) + 0.08 * cos(i),
                    0.41 + 0.94 * v,
                    0,
                    0.063,
                    0.17,
                    0.064,
                    ice,
                    1,
                    cup,
                )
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


def sled(g, crew=True):
    for j in [-1, 1]:
        B(1.64 * j, 0.55, 0, 0.175, 1.2, 3.58, red, g=g)
        B(1.64 * j, 1.15, 0, 0.216, 0.13, 3.67, gold, g=g)
        B(1.32 * j, -0.59, 0.13, 0.163, 0.157, 4.36, gold, g=g)
        for k in [-1, 1]:
            line((1.32 * j, -0.56, k * 1.13), (1.32 * j, 0, k * 1.13), 0.17, gold, g)
        line((1.32 * j, -0.59, 2.26), (j * 1.32, -0.031, 2.67), 0.17, gold, g)
        B(j * 1.32, 0, 2.67, 0.34, 0.34, 0.34, warm, 1, g)
        for i in range(5):
            q(j * 1.736, 0.8, 1.34 - i * 0.65, 0.07, 0.107, 0.107, bulbs[i], g=g)
    B(0, 0, 0, 3.31, 0.255, 3.6, wood, g=g)
    B(0, 0.77, 1.69, 3.35, 1.55, 0.23, "bb082a", g=g)
    for y in [0.18, 1.53]:
        B(0, y, 1.69, 3.44, 0.093, 0.29, gold, g=g)
    star(g @ M(0, 0.86, 1.886, 0.82, a=t))
    for i in range(6):
        parcel(
            g @ M((i % 3 - 1) * 1.05, 0.13 + 0.9 * (i // 3), -1.32, 0.895, b=0.09 * i),
            [green, "7341dc", red][i % 3],
        )
    if crew:
        santa(g @ M(-0.68, 0.125, 0.21, 0.88))


def fleet(g):
    for x, y, z, w, h, d, k in [
        (0, 0, 0, 3.52, 1.38, 3.86, red),
        (0, 0.73, 0, 3.63, 0.18, 4, gold),
        (0, 0, 2, 0.57, 0.57, 0.1, warm),
        (-0.74, 1.21, 0, 1.47, 1.64, 1.17, red),
        (-0.74, 2.25, 0, 1.21, 1.12, 1, "ffb171"),
        (-0.74, 1.98, 0.57, 1.17, 0.56, 0.25, cream),
        (-0.74, 2.97, 0, 1.36, 0.57, 1.21, red),
        (-0.74, 2.74, 0, 1.4, 0.18, 1.24, ice),
        (0.74, 1.4, 0, 1.2, 1.38, 1, "1047ff"),
        (0.74, 2.19, 0, 1, 1, 0.95, "ffb862"),
        (0.74, 2.75, 0, 1.23, 0.49, 1.17, red),
    ]:
        q(x, y, z, w, h, d, k, g=g)
    for j in [-1, 1]:
        q(1.32 * j, -0.97, 0, 0.14, 0.14, 4.66, gold, g=g)
        q(j * 1.32, -0.78, -5, 0.075, 0.06, 6, aqua, g=g)
        for x in [-0.74, 0.74]:
            q(x + j * 0.22, 2.34, 0.531, 0.14, 0.18, 0.055, navy, g=g)


def sky():
    for i in range(237):
        z = (i * 17.124 + 14 * t) % 42 - 38
        q(
            14 * sin(i * 784),
            12 * cos(368 * i) - z * 0.16,
            z,
            0.044,
            0.053,
            0.22 if i % 4 else 0.046,
            ice if i % 4 else warm,
        )
    q(0, -13, 0, 192, 0.5, 192, "1153a5")
    for i in range(-3, 4):
        for j in range(8):
            z = 10 - (j * 7 + t * 14) % 56
            h = 3 + 2 * cos(235 * i + 16 * j)
            g = M(6 * i, -12.6 + h, z)
            q(
                0,
                -h / 2,
                0,
                4.9,
                h,
                5,
                ["644baf", "22477c", "a33751", "125484"][(i + j) % 4],
                g=g,
            )
            for side in [-1, 1]:
                q(
                    0,
                    0,
                    0,
                    3.36,
                    0.37,
                    5.57,
                    ice,
                    g=g @ M(1.38 * side, 0.88, 0, a=-0.55 * side),
                )
                q(1.21 * side, -1.35, 2.51, 0.88, 1.1, 0.09, warm, g=g)
            q(1.39, 1.47, -1, 0.73, 2, 0.71, wood, g=g)
            q(1.39, 2.47, -1, 0.89, 0.28, 0.89, cream, g=g)


def room(second):
    col = "087774" if second else "8d2435"
    q(0, 3, -4, 18, 13, 0.31, col)
    for i in range(-8, 9):
        q(i, 3, -3.8, 0.055, 12, 0.07, "119884" if second else "be3751")
        q(
            i * 0.58,
            4.76 + 0.39 * cos(i * 0.495 + t * 0.6),
            -2.9,
            0.225,
            0.237,
            0.199,
            bulbs[i % 5],
        )
    x = 2.3 if second else -2.27
    q(x, 3, -3.59, 3.7, 4, 0.215, navy)
    for i in [-1, 0, 1]:
        q(x + i * 1.83, 3, -3.41, 0.133, 4.15, 0.13, cream)
        q(x, 3 + i * 2, -3.41, 3.75, 0.133, 0.13, cream)
    for i in range(40):
        q(
            x + 1.67 * sin(i * 7),
            1.12 + (i * 1.42 - t * 0.54) % 3.8,
            -3.45,
            0.076,
            0.083,
            0.06,
            ice,
        )
    for i in range(6):
        B(
            -x,
            0.87 + i * 0.57,
            -2,
            3 - i * 0.39,
            1.45,
            2.2 - i * 0.27,
            green if i % 2 else "00834b",
            1,
        )
        for j in range(4):
            a = j * 1.24 + i
            B(
                -x + (1.46 - i * 0.188) * cos(a),
                1 + i * 0.57,
                -2 + (1.12 - i * 0.13) * sin(a),
                0.22,
                0.22,
                0.22,
                bulbs[(i + j) % 5],
                1,
            )
    star(M(-x, 4.56, -2, 0.65, a=0.07 * sin(t * 4)))
    B(0, 1.39, 2.58, 9, 0.28, 3.15, "ae5827" if second else "19775f")
    for j in [-1, 1]:
        B(j * 0.99, 1.56, 2, 1.44, 0.095, 1.42, ice, 1)
        for i in range(3):
            cookie(M(j * 0.99 + 0.08 * sin(i), 1.63 + 0.096 * i, 2, 0.72, r=-1.57, b=i))


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.append([])
    s.prog["magic"].value = (100, 100, 100)
    s.set_sky((0.38, 0.27, 0.63), (0.008, 0.035, 0.16), (0.38, 0.27, 0.63))
    a = sin(t * 2.8)
    c = cos(t * 2.1)
    if 15.24 <= t < 25.84:
        room(t >= 18.14)
        if t < 21.45:
            santa(I, "eat" if t < 18.14 else "milk")
            if t < 16:
                cam((1.7 - 2 * E(15.24, 16, t), 3.8, 6.42), (0, 2.53, 0.32))
            elif t < 18.14:
                cam(
                    (-0.96 + 0.63 * (t - 16), 3.04, 4.02 - 0.63 * E(16.38, 17, t)),
                    (-0.139, 2.94, 0.56),
                    1.49,
                    a * 0.043,
                )
            else:
                cam(
                    (
                        -0.88 + 0.42 * (t - 18),
                        2.25 + 0.71 * E(18.14, 20, t),
                        6.38 - 2.54 * E(18.3, 20, t),
                    ),
                    (-0.13, 2.69, 0.62),
                    1.53,
                    a * 0.06,
                )
        elif t < 22.88:
            g = M(0, 2.57, 2, 1.57, a=0.3 * c)
            cookie(g, clock=True)
            B(0.71, -0.18, 2, 0.54, 0.69, 0.36, cream, 1)
            cam((0.33 * a, 2.76, 5.44 - 0.93 * E(21.45, 22.88, t)), (0, 2.57, 2))
        else:
            blue(M(0, 0, 0, 1.032), -0.68, 0.23)
            p = (s.hands[1] @ [0, -0.51, 0.06, 1])[:3]
            cookie(M(*p) @ M(-0.1, 0.18, 0.05, 0.76), clock=True)
            cam(
                (-0.51 + 0.33 * (t - 23), 2.81, 5.1 - 1.99 * E(24.61, 25.4, t)),
                (0.1, 2.88, 0.15),
                1.67,
                0.047 * a,
            )
    else:
        sky()
        if 28.96 <= t < 34.41:
            for i in range(10):
                for j in range(-4, 5):
                    g = M(
                        j * 6.82 + 1.3 * sin(i + 2 * t),
                        i * 1.25 + 1.18 * sin(j * 54 + t * 3 + i),
                        -i * 6.9 - 1.54 * abs(j),
                        a=0.14 * sin(i + t * 2 + j),
                    )
                    if i == 0 and abs(j) < 2:
                        sled(g)
                        blue(g @ M(0.88, 0.13, 0.31, 0.84), 1, 0.12)
                    else:
                        fleet(g)
            if t < 31.99:
                f = E(28.96, 31.78, t)
                cam(
                    (-2 + 5 * f, 3 + 16 * f, 9 + 19 * f),
                    (0, 2, -14 * f),
                    1.28,
                    0.23 - 0.39 * f,
                )
            else:
                f = E(31.99, 34.41, t)
                cam(
                    (7.6 - 8.18 * f, 3.32, 7 - 2.5 * f),
                    (6.6 - 7.17 * f, 2.14, 0),
                    1.66,
                    -a * 0.1,
                )
        else:
            g = M(0, 0.18 * a, 0, a=0.092 * c, r=0.044 * a)
            sled(g)
            b = g @ M(
                0.94,
                0.13 + (0.92 * (1 - E(3.63, 4.32, t)) if 3.63 <= t < 4.32 else 0),
                0.28,
                0.86,
            )
            blue(
                b,
                -0.91 if t < 3.63 or t > 34 or 10 < t < 15 else 0.8,
                0.26 if t < 27 else 0.85 * E(27, 28.8, t) - 1.56 * E(34.41, 35.8, t),
            )
            if t < 1.26:
                f = E(0, 1.32, t)
                cam(
                    (0.32 - 2.42 * f, 2.75 + 2.5 * f, 5.64 + 4.36 * f),
                    (0.24, 2.37, 0),
                    1.42,
                    0.21 - 0.42 * f,
                )
            elif t < 3.63:
                f = E(1.26, 3.63, t)
                cam((-6.8 + 6 * f, 8.32 - 6.66 * f, 7.83), (0, 1.27, 0), 1.51, 0.18 * a)
                for i in range(6):
                    v = (i * 0.38 + t - 1.26) % 2.31
                    parcel(
                        M(
                            (i % 2 * 2 - 1) * (1.31 + v),
                            3.35 + 3 * v - 3 * v * v,
                            -1 - v * 3,
                            0.77,
                            a=3 * v,
                            b=v,
                        ),
                        [red, green, "4067f9"][i % 3],
                    )
            elif t < 6.52:
                cam(
                    (
                        2.29 - 0.5 * (t - 4),
                        3.43 + 0.41 * c,
                        6.79 - 2.5 * E(4.28, 6.5, t),
                    ),
                    (0.74, 2.8, 0.33),
                    1.58,
                    0.09 * a,
                )
            elif t < 10.64:
                f = E(6.52, 10.64, t)
                cam((3.69 - 7 * f, 10.79 + 4 * f, 4.38), (0, -0.86, -1), 1.35, 0.16 * a)
                label = "100.000.000 CASAS" if t < 9.58 else "10 h = 36.000 s"
            elif t < 15.24:
                cam(
                    (1.8 + 1.6 * c, 2.32 + 0.51 * a, 4.21 + 3.4 * E(11.72, 14.63, t)),
                    (0.71, 2.64, 0.32),
                    1.52,
                    0.061 * a,
                )
                label = "100.000.000 ÷ 36.000" if t < 12.35 else "≈ 2.778 CASAS/s"
            elif t < 28.96:
                f = E(26.44, 28.96, t)
                cam(
                    (-1.12 + 3.4 * f, 2.76 + 1.2 * f, 4.46 + 1.92 * f),
                    (-0.6 + 1.23 * f, 2.36, 0.27),
                    1.47,
                    0.12 * a,
                )
            elif t < 36.44:
                cam(
                    (0.34 + 0.77 * (t - 34.41), 2.62, 4.13 - 0.87 * E(34.41, 36.44, t)),
                    (0.89, 2.56, 0.31),
                    1.74,
                    0.087 * a,
                )
            else:
                x = 5.07
                h = M(x, 0.32 * c, -4.1 + 4.11 * E(36.44, 38.27, t), a=-0.085 * c)
                sled(h, False)
                santa(h @ M(1.09, 0.13, -0.23, 0.65, b=0.33))
                blue(
                    h @ M(-0.31, 0.13, 0.33, 0.96),
                    0.92,
                    0.58 - 0.58 * E(38, 39.42, t),
                    True,
                )
                if t < 38.06:
                    f = E(36.44, 38.06, t)
                    cam(
                        (1.32 + 2.36 * f, 4.21, 8.14),
                        (1.42 + 3.03 * f, 1.86, -0.98),
                        1.45,
                        0.143 * a,
                    )
                elif t < 42.68:
                    f = E(38.06, 39.52, t)
                    cam(
                        (
                            3.5 + 1.67 * f,
                            2.68 + 0.5 * f,
                            6.57 - 1.72 * f - 1.22 * E(41.23, 41.96, t),
                        ),
                        (4.91, 2.77, 0.5),
                        1.69,
                        0.07 * c,
                    )
                else:
                    cam(
                        (1.51, 2.72, 3.16 - 0.44 * E(42.68, 43.2, t)),
                        (0.98, 2.62, 0.52),
                        1.48,
                        -0.15,
                    )
    B(0, 0, 0, 195, 195, 195, (-1, 1, 1))
    return s.frame()


SECONDS = 43.2
subs = """0 ¿Puede Santa
0.88 repartir todos
1.77 los regalos
2.49 en una noche?
3.63 Este año
4.19 me subí|a su trineo
5.31 para|comprobarlo.
6.52 Supongamos
7.19 que tiene|que visitar
8.04 cien millones|de casas
9.57 en diez horas.
10.64 Hice las cuentas.
11.75 ¡Son casi
12.35 dos mil|ochocientas
13.62 casas|por segundo!
15.24 En la primera,
16 Santa se sentó
16.85 a comer|galletas.
18.14 En la segunda…
19.22 ¡Hasta pidió
20.08 leche caliente!
21.45 Le enseñé|el reloj.
22.88 «Santa,
23.56 a este ritmo
24.35 terminamos
25.04 en julio».
25.9 Se rio
26.44 y me dijo
27.06 que mirara
27.64 por encima|del hombro.
28.96 Detrás|de nosotros
30.05 venían miles
31 de trineos.
31.99 ¡Cada uno
32.8 tenía su|propio Santa!
34.41 Entonces miré
35.45 hacia la derecha.
36.44 En el trineo
37.34 de al lado…
38.06 había|otro yo.
39.51 Y el muy|descarado…
40.99 ¡Sí estaba
41.76 comiendo
42.43 galletas!"""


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
            fill="#ffe233" if i or 25.04 <= u < 25.9 or u > 42.43 else "white",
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
        sheet = Image.new("RGB", (900, 1920))
        for i, v in enumerate(
            [
                0,
                0.77,
                1.41,
                2.74,
                3.76,
                5.85,
                7.22,
                9.91,
                11.43,
                14,
                15.4,
                16.45,
                17.08,
                18.8,
                21,
                22,
                23.5,
                25.29,
                26.14,
                28.25,
                29.41,
                31.34,
                33.9,
                35.76,
                37.5,
                38.41,
                40.1,
                41.93,
                42.46,
                43,
            ]
        ):
            sheet.paste(finish(v).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        sheet.save("check.jpg", quality=93)
    else:
        for i in range(round(30 * SECONDS)):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if i % 120 == 0:
                print(i, file=sys.stderr)
