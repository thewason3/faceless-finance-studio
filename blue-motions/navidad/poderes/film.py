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
uniform vec4 vortex;uniform float clockT; uniform bool shadow;uniform vec3 magic;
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
    vec3 g=Q*11.;
    float veins=abs(sin(g.x+1.3*sin(g.y))+sin(g.y+g.z)+sin(g.z-g.x*.51));
    rgb+=vec3(1.6,.305,.019)*exp(-6.*veins)+vec3(.72,.145,.025)*pow(1.-abs(dot(n,v)),2.);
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
 if(vortex.w>0.){
   vec3 dc=vortex.xyz-eye;
   float z=dot(dc,-v);
   if(z>0. && z<distance(eye,P)){
    vec3 d=(dc+v*z)/vortex.w;
    float r=length(d);
    float ax=atan(d.y,d.x);
    float y=d.y-.22*d.x;
    float dis=abs(y+.12*sin(3.*ax-clockT*4.)*exp(-r));
    float ring=exp(-abs(r-1.)*24.);
    float swirl=.64+.36*sin(38.*r+3.*ax+clockT*16.);
    rgb*=.44+.56*smoothstep(.95,3.4,r);
    rgb+=vec3(.64,.12,1.35)*(4.*ring+swirl*exp(-abs(r-1.)*2.7));
    rgb+=vec3(2.,.76,.23)*exp(-9.*dis)*exp(-.56*abs(r-1.))*swirl*1.9;
    rgb=mix(vec3(.009,.004,.04),rgb,smoothstep(.895,1.,r));
   }
 }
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


s.meshes.append(s._make_vao(sphere(34, 24)))
pink = (1, -0.14, 0.72)
flame = (1.42, -0.29, 0.024)
violet = (0.52, -0.22, 1.34)
palette = [red, green, "5c39ca", "129cea", "ff9232"]


def burst(p, age, col, n=46, scale=1):
    if age < 0 or age > 1.2:
        return
    for i in range(n):
        v = age * (2.2 + i % 8 * 0.65) * scale
        d = 0.057 * scale * (1 - age * 0.78)
        q(
            p[0] + v * cos(i * 2.4),
            p[1] + v * sin(i * 2.4) - age**2 * 2 * scale,
            p[2] + v * 0.52 * cos(3.4 * i),
            d,
            d * 2.3,
            d,
            col if i % 3 else warm,
        )


def ring(g, r, col, n=44):
    for i in range(n):
        a = i * 2 * pi / n
        q(0, r, 0, r * 6.6 / n, 0.035 * r, 0.035 * r, col, g=g @ M(a=a))


def clock(g, v):
    B(0, 0, 0, 2.01, 2.01, 0.203, navy, 3, g)
    ring(g @ M(0, 0, 0.071), 1, aqua)
    for j in range(12):
        q(0, 0.807, 0.104, 0.052, 0.171, 0.06, cream, g=g @ M(a=j * pi / 6))
    for h, k in [(0.46, 1.1), (0.69, 4.36)]:
        B(0, h * 0.5, 0.13, 0.071, h, 0.071, warm, g=g @ M(a=-k * v))
    B(0, 0, 0.18, 0.14, 0.14, 0.12, gold, 1, g)


def person(g, k, arms, mood=0.74, pitch=0, v=None):
    s.hands = []
    pal = [
        ("b9623e", "ff4b14", "221533", gold, "37295d"),
        ("ffb171", "c80c7e", "61243d", cream, "6b2aa2"),
        ("ce7848", "8d29ce", "261534", gold, navy),
    ][k]
    draw_character_v2(
        s,
        g,
        pal,
        False,
        mood,
        arms=arms,
        elbows=(-0.46, -0.46),
        tilt=pitch,
        yaw=0.118 * sin((t if v is None else v) * 4),
        t=t if v is None else v,
    )
    h = s.head
    if k == 0:
        for j in range(-2, 3):
            for i in [-1, 1]:
                B(
                    0.246 * j,
                    0.498 + 0.09 * cos(j),
                    0.264 * i,
                    0.54,
                    0.54,
                    0.68,
                    pal[2],
                    1,
                    h,
                )
        B(0, 0.244, 0.017, 1.16, 0.136, 1.07, "46ffbf", g=h)
        for j in [-1, 1]:
            B(j * 0.594, 0.005, 0, 0.16, 0.43, 0.52, green, g=h)
    elif k == 1:
        for j in [-1, 1]:
            B(0.352 * j, 0.486, 0, 0.63, 0.28, 1.15, pal[2], g=h @ M(a=0.16 * j))
            B(0.71 * j, 0.371, -0.25, 0.536, 0.65, 0.65, pal[2], 1, h)
            B(0.538 * j, 0.248, -0.13, 0.129, 0.56, 0.56, gold, g=h)
        star(h @ M(0.427, 0.34, 0.6, 0.189))
    else:
        B(0, 0.56, -0.06, 1.23, 0.416, 1.13, gold, g=h)
        B(0, 0.41, 0.314, 1.38, 0.118, 1.03, "ff8500", g=h)
        for j in [-1, 1]:
            B(0.31 * j, 1.884, 0.348, 0.105, 1.2, 0.065, gold, g=g)
        B(0, -0.179, 0.536, 0.39, 0.081, 0.034, pal[2], g=h)
    return np.mean([(f @ [0, -0.5, 0, 1])[:3] for f in s.hands], axis=0)


def gift(g, col, opened):
    for j in [-1, 1]:
        B(0.529 * j, 0.4, 0, 0.078, 0.8, 1, col, g=g)
        B(0, 0.4, 0.469 * j, 1.13, 0.8, 0.075, col, g=g)
    B(0, 0.07, 0, 1.12, 0.14, 0.99, col, g=g)
    q(0, 0.41, 0.52, 0.15, 0.81, 0.039, gold, g=g)
    h = g @ M(1.55 * opened, 0.882 + 3.3 * opened, 0, r=0.72 * opened, a=-2.35 * opened)
    B(0, 0, 0, 1.21, 0.183, 1.081, col, g=h)
    q(0, 0, 0, 0.141, 0.197, 1.102, gold, g=h)
    q(0, 0, 0, 1.231, 0.195, 0.132, gold, g=h)
    for j in [-1, 1]:
        B(0.176 * j, 0.176, 0, 0.428, 0.231, 0.239, gold, 1, h @ M(a=j * 0.21))


def tower(g, h, i):
    col = ["215288", "4b2974", "19506b", "9e3865", "35386a"][i % 5]
    q(0, h * 0.5, 0, 3.47, h, 3.39, col, g=g)
    q(0, h, 0, 3.7, 0.214, 3.62, ice, g=g)
    q(0.63, h + 0.51, 0, 1.41, 1.03, 1.36, col, g=g)
    q(0.63, h + 1.03, 0, 1.57, 0.112, 1.55, ice, g=g)
    for j in range(1, int(h), 2):
        q(0, j, 1.71, 2.98, 0.53, 0.036, warm if (i + j) % 5 == 0 else "459acc", g=g)
        for side in [-1, 1]:
            q(
                side * 1.744,
                j,
                0,
                0.038,
                0.52,
                2.87,
                aqua if (i + j) % 7 == 0 else "427fb2",
                g=g,
            )
    for x in [-0.87, 0.87]:
        q(x, h * 0.5, 1.76, 0.16, h, 0.08, col, g=g)
    q(-1.48, h / 2, 1.75, 0.072, h, 0.066, bulbs[i % 5], g=g)


def city(v, high=False):
    q(0, -0.22, 0, 125, 0.4, 125, "a9ceff")
    for i in range(-4, 5):
        q(6 * i, -0.041, 0, 2.17, 0.085, 70, "25376a")
        q(0, -0.035, 6 * i, 69, 0.083, 2.1, "303556")
        for j in range(-4, 4):
            if not high and abs(i + 0.5) < 1.1:
                continue
            if not high and j > 0:
                continue
            h = 3 + (i * 25 + j * 17) % 10
            tower(M(i * 6 + 3, 0, j * 6 + 3), h, i * 7 + j)
    for j in range(14):
        g = M(sin(j * 6.89) * 0.61, 0.13, ((v * (1 + j % 3) * 2.6 + j * 4) % 56) - 28)
        q(0, 0, 0, 0.56, 0.27, 0.87, palette[j % 5], g=g)
        q(0, 0.19, 0, 0.48, 0.16, 0.53, navy, g=g)
        q(0, 0, 0.44, 0.46, 0.08, 0.024, warm, g=g)
    for i in range(166):
        q(
            11.4 * sin(i * 1.67) + 0.38 * cos(v + i),
            (i * 1.313 - v * 0.92) % 16,
            12 * cos(i * 23),
            0.053,
            0.067,
            0.056,
            ice,
        )


def tree(g):
    for i in range(6):
        w = 3.17 - 0.432 * i
        h = g @ M(0, 0.65 + i * 0.735, 0, b=i * 0.51)
        B(0, 0, 0, w, 1.08, w, "00745d" if i % 2 else "12a761", g=h)
        B(0, 0.524, 0, w, 0.109, w, ice, g=h)
        for j in range(8):
            a = j * pi / 4
            B(
                0.53 * w * sin(a),
                0.28 * cos(j),
                0.53 * w * cos(a),
                0.213,
                0.22,
                0.22,
                bulbs[(j + i) % 5],
                1,
                h,
            )
    star(g @ M(0, 5.37, 0, 0.65, a=0.06 * sin(t * 4)))


def room(age=-1):
    q(0, -0.19, 0, 17, 0.36, 16, "a45738")
    for i in range(-8, 9):
        q(i, 0, 0, 0.035, 0.02, 16, "6c2931")
        q(i, 3, -4.7, 0.984, 7, 0.22, "20675f" if i % 2 else "195259")
        q(
            i * 0.571,
            4.08 + 0.35 * cos(i * 0.522),
            -3.51,
            0.184,
            0.164,
            0.21,
            bulbs[i % 5],
        )
    q(0, 0.011, 0, 7, 0.028, 5, "ac153d")
    for i in [-1, 1]:
        q(0, 0.035, 2.29 * i, 6.58, 0.017, 0.08, gold)
        q(3.24 * i, 0.035, 0, 0.08, 0.017, 4.6, gold)
        q(i * 6.25, 3, 0, 0.27, 7, 12, "164465")
        for j in range(3):
            q(2.37 * i, 2.65, -4.46, 3.58, 3.56, 0.187, navy)
            q(2.37 * i + (j - 1) * 1.75, 2.65, -4.29, 0.11, 3.63, 0.123, cream)
            q(2.37 * i, 2.65 + (j - 1) * 1.75, -4.29, 3.67, 0.122, 0.13, cream)
        for j in range(43):
            q(
                2.37 * i + 1.68 * sin(j * 7),
                0.98 + (j * 1.76 - t * 0.46) % 3.36,
                -4.334,
                0.062,
                0.058,
                0.056,
                ice,
            )
    tree(M(-3.41, 0, -2.15, 0.926))
    for i in range(4):
        parcel(M(-4.55 + i * 0.745, 0.043, -0.58, 0.57, b=0.39 * i), palette[i])
    B(3.34, 0.62, -2.8, 3.91, 0.99, 1.58, "147486")
    B(3.34, 1.45, -3.32, 3.91, 1.28, 0.51, "1993a7")
    for j in [-1, 1]:
        B(
            3.34 + j,
            1.41,
            -2.78,
            0.824,
            0.861,
            0.35,
            red if j == 1 else gold,
            g=M(a=0.032 * j),
        )
    for i in [-1, 1]:
        q(i * 3.83, 5.45, 0, 4.58, 0.23, 12, wood)
        q(0, 5.45, i * 3.79, 3.12, 0.23, 4.55, wood)
        q(i * 1.68, 5.26, 0, 0.22, 0.23, 12, "53242e")
    if age < 0:
        q(0, 5.45, 0, 3.11, 0.22, 3.12, wood)
    elif age < 2.1:
        for i in range(36):
            x, z = i % 6 - 2.5, i // 6 - 2.5
            u = 1 + age * (3.5 + 1.11 * abs(sin(i)))
            y = 5.45 + age * (3.96 + 4.1 * sin(i * 17)) - 5 * age**2
            if y > 0.32:
                B(
                    0,
                    0,
                    0,
                    0.51,
                    0.21,
                    0.51,
                    "ee9957" if i % 3 else wood,
                    g=M(
                        x * 0.52 * u,
                        y,
                        z * 0.52 * u,
                        a=age * 3 * sin(i),
                        r=age * 4 * cos(i),
                    ),
                )


def button(g, pressed):
    B(0, 0, 0, 1.53, 0.34, 1.12, navy, g=g)
    B(0, 0.196, 0, 1.28, 0.12, 0.952, gold, g=g)
    B(0, 0.268, 0, 1.12, 0.15, 0.88, "412431", g=g)
    B(0, 0.41 - 0.121 * pressed, 0, 0.963, 0.43, 0.776, "fe0921", 3, g)
    for x in [-1, 1]:
        B(0.668 * x, 0.17, 0.446, 0.085, 0.087, 0.084, ice, 1, g)
    for j in [-1, 0, 1]:
        B(0.22 * j, 0.03, 0.565, 0.13, 0.11, 0.024, [aqua, pink, warm][j + 1], g=g)


def press(u):
    room(3)
    g = M(0, 1.69, 0)
    a = E(0.03, 0.69, u) - E(0.77, 1.01, u)
    b = E(0.57, 0.7, u) - E(0.79, 0.89, u)
    button(g, b)
    h = g @ M(0.06, 1.61 - 1.018 * a, 0, r=0.13)
    B(0, 0.256, 0, 0.197, 0.534, 0.214, "ffb86e", g=h)
    B(0.134, 0.657, 0, 0.611, 0.43, 0.376, "ffac61", g=h)
    B(0.527, 0.828, 0, 0.39, 0.44, 0.461, "173cf1", g=h)
    B(1.27, 0.99, 0, 1.27, 0.391, 0.422, "0b42e1", g=h @ M(a=0.051))
    if u > 0.69:
        ring(g @ M(0, 0.19, 0, r=pi / 2), (u - 0.69) * 6, aqua)
    cam(
        (0.74 - 0.86 * u, 3.76, 3.27 - 0.84 * a), (0, 2.16, 0), 1.69, 0.071 * sin(6 * u)
    )


def meteor(g, u, split=0):
    if not split:
        B(0, 0, 0, 3.83, 3.83, 3.83, "382035", 3, g, tex=9)
    for i in range(65):
        a = i * 2.4
        v = 1 - 2 * i / 65
        h = g @ M(b=a, r=acos(v))
        d = 1.85 + split * (5 + 4 * sin(i * 6.52))
        B(0, d, 0, 0.71, 0.58, 0.79, "531e33" if i % 3 else flame, 0, h, tex=9)
    if split == 0:
        for i in range(31):
            a = 2.41 * i
            d = (u * 3 + i * 0.47) % 3.6
            q(
                1.62 * sin(a),
                1.54 + d,
                1.62 * cos(a),
                0.163,
                0.86 + 0.276 * sin(i),
                0.168,
                flame if i % 3 else warm,
                g=g,
            )


def charge(g, u):
    for j, col in enumerate([pink, aqua, warm]):
        for i in range(12):
            a = u * 5 + 2.09 * j - i * 0.117
            d = 1.41 - 0.028 * i
            q(
                d * cos(a),
                2.15 + 0.97 * sin(a * 2 + j),
                d * sin(a),
                0.096,
                0.113,
                0.127,
                col,
                g=g,
            )


def launch(v, hook):
    age = v - 0.48
    room(age)
    y = 0.039 + 7.26 * max(0, v - 0.19) ** 1.43
    g = M(0, y, 0, a=0.157 * sin(v * 6))
    person(g, 0, (-2.41, -2.85), -0.93, -0.27)
    gift(M(0.16, 0.05, 1.23, 0.868), green, E(0, 0.21, v))
    blue(
        M(1.88, 0.038, 0.12, b=0.69),
        -0.76,
        (-1.36, -1.63),
        -0.16 - 0.47 * E(0.3, 0.99, v),
    )
    burst((0, 5.32, 0), age, warm)
    for i in range(16):
        j = i * 2.4
        q(
            0.53 * sin(j),
            y - 0.13 - (v * 5 + i / 4) % 2,
            0.55 * cos(j),
            0.062,
            0.71,
            0.067,
            aqua,
        )
    if v > 0.545:
        for i in range(-4, 5):
            tower(M(i * 5, 0, -10.8), 6 + (i * 7) % 7, i)
        for j in [-1, 1]:
            q(j * 3.85, 5.61, 0, 4.45, 0.125, 12, ice)
            q(0, 5.61, 3.84 * j, 3.15, 0.125, 4.52, ice)
        if hook:
            cam((2.83 - 2.11 * v, y + 6.3, 4.12), (0, y + 2.38, 0), 1.49, -0.21)
        else:
            cam((-4.78 + 3 * v, 7.91, 6.49), (0, 6.5 + 0.53 * (y - 3), 0), 1.49, 0.12)
    elif hook:
        cam(
            (1.42 - 1.31 * v, 1.68 + y * 0.66, 5.32),
            (0, y + 2.68, 0),
            1.34,
            -0.17 + 0.25 * v,
        )
    else:
        cam((-2.19 + 2.42 * v, 2.91, 5.56), (0.12, 2.68 + y * 0.68, 0), 1.35, -0.13)


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.extend([[], []])
    s.prog["magic"].value = (100, 100, 100)
    s.prog["vortex"].value = (0, 0, 0, 0)
    s.prog["clockT"].value = t
    s.set_sky((0.49, 0.24, 0.54), (0.013, 0.038, 0.18), (0.26, 0.33, 0.63))
    a = sin(t * 3)
    c = cos(t * 4)
    if t < 1.11:
        launch(0.225 + t * 0.691, True)
    elif t < 2.5 or 7.05 <= t < 8.18:
        f = (t - 1.11) / 1.39 if t < 2.5 else (t - 7.05) / 1.13
        city(t, True)
        y = 8 + 9 * f
        person(M(0, y, 0, b=0.36 * c, a=0.211 * a), 0, (-2.93, -1.6), 0.85, -0.11)
        for i in range(19):
            q(
                0.55 * sin(i * 3.4),
                y - (i * 0.84 + t * 9) % 4,
                0.62 * cos(i),
                0.051,
                1.1,
                0.066,
                aqua,
            )
        if t < 2.5:
            cam((5.63 - 7 * f, y + 7.12, 5.68), (0, y + 1, 0), 1.52, 0.24 * a)
        else:
            cam((-1.67 + 4 * f, y + 2, 5.41), (0, y + 2.98, 0), 1.5, -0.214 * c)
    elif t < 4.19:
        room()
        f = E(2.51, 3.33, t)
        gift(M(0, 0.04, 0, 1.75), red, f)
        for i in range(3):
            h = M(
                0.88 * sin(2 * i + t * 2),
                1.51 + f * (1.31 + 0.61 * cos(i * 2 + t * 2)),
                0.74 * cos(2 * i + t * 2),
                0.45,
            )
            if i == 0:
                clock(h, t)
            elif i == 1:
                star(h)
            else:
                ring(h, 0.75, pink)
        burst((0, 1.62, 0), t - 2.89, aqua)
        s.prog["magic"].value = (0, 1.69, 0)
        cam((2.27 * a, 3.91, 5.32 - f), (0, 1.4 + f * 0.86, 0), 1.43, 0.06 * c)
    elif t < 6.09:
        room()
        f = E(4.66, 5.56, t)
        person(M(0, 0, 0), 0, (-0.69 - f, -0.69 - f), 0.76 - 0.98 * f, 0.19)
        gift(M(0, 0.76, 1.07, 1.34), green, f)
        burst((0, 1.89, 1), t - 5.07, aqua)
        cam((0.74 * a, 2.34 + f, 5.89 - 1.82 * f), (0, 2.11 + 0.76 * f, 0.35), 1.58)
    elif t < 7.05:
        launch(t - 6.09, False)
    elif t < 10.38:
        v = min(t, 9.11)
        city(v)
        f = E(8.18, 9.26, t)
        person(M(), 1, (-0.27, -0.6 - 1.24 * f), 0.66)
        clock(M(1.16, 2.97, 0.53, 0.82), v)
        for i in range(8):
            g = M(
                3.5 * sin(i * 4),
                0.78 + (v * 2 + i * 0.84) % 4.61,
                -1.88 - 0.72 * cos(i),
                0.495,
                a=v + i,
            )
            parcel(g, palette[i % 5])
        if t > 9.11:
            ring(M(0, 1.69, 0, r=pi * 0.5), 0.1 + 7 * (t - 9.11), aqua)
        if t < 9.2:
            cam((1.43 * a, 2.39, 6.41), (0.54, 2.41, 0), 1.58)
        else:
            cam((1.89 * cos(t - 9.2), 3.94, 4.46), (0.66, 2.74, 0.46), 1.64, -0.164 * a)
    elif t < 13.77:
        city(t)
        f = E(10.41, 12.11, t)
        lift = E(11.86, 13.54, t)
        l = 1 + 3.12 * f
        p = person(M(0, 0.02, 0, l), 2, (-0.84 - lift * 1.13,) * 2, 0.8)
        hand = (s.hands[0] @ [0, -0.51, 0.11, 1])[:3]
        tower(M(-3.17, 0.09 + lift * (hand[1] - 0.01), 3.52, 0.83), 5, 3)
        if t < 12.15:
            cam((5.46, 1.37 + 2 * f, 11 + 5 * f), (0, l * 2.66, 0), 1.24, -0.13)
        else:
            cam(
                (3.43 + 1.21 * a, 10.68 + 5 * lift, 16.91),
                (-1.2, 10.47, 1.74),
                1.23,
                0.035 * c,
            )
    elif t < 17.99:
        room(4)
        f = E(13.98, 15.21, t)
        v = E(15.27, 16.67, t)
        blue(M(), 0.63 - 1.5 * f, (-1.09, -1.26), 0.24)
        gift(M(0, 0.48, 1.2, 1.47), "7a2de0", f)
        button(M(0, 1.29 + v * 0.86, 1.27, 0.81, b=0.16 * a), 0)
        if t < 15.29:
            cam((-1.7 + f, 3.56, 6.31 - f), (0, 2.14, 0.61), 1.57)
        elif t < 16.68:
            cam((0.53 * c, 2.64, 3.54), (0.02, 2.94, 0.46), 1.7)
        else:
            cam((0.916 * a, 4.36, 4.42 - 0.51 * E(16.7, 18, t)), (0, 2.24, 1.27), 1.89)
    elif t < 19.13:
        press((t - 17.99) / 1.09)
    elif t < 21.19:
        city(t)
        f = E(19.13, 20.67, t)
        person(M(-1.85, 3.61 * (1 - f), 0, 0.89), 0, (-1.74 + f, -1.32), -0.84)
        person(M(0, 0, 0), 1, (-0.54, -1.56 + f), -0.63)
        person(M(2.13, 0, -0.42, 1 + 1.19 * (1 - f)), 2, (-1.06, -1.11), -0.67)
        for j in [-1, 0, 1]:
            h = M(1.94 * j, 2.11, 0, 1 - f + 0.001)
            ring(h, 1.51, [pink, aqua, warm][j + 1])
        cam(
            (2.76 * a, 4.93 - 2.5 * f, 11.63 - 2.24 * f),
            (0, 2.84 - 0.97 * f, 0),
            1.58,
            0.034 * c,
        )
    elif t < 24.39:
        room(4)
        p = blue(M(), -0.76, (-0.98, -0.98), 0.24, 0.132 * a)
        button(M(*p, 0.94), 0)
        if t < 22.95:
            cam((-1.92 + 0.68 * (t - 21), 3.58, 5.58), (0, 2.32, 0.73), 1.69)
        else:
            cam(
                (0.49 * a, 3.21, 4.12 - 0.62 * E(22.95, 24.39, t)),
                (0, 2.85, 0.37),
                1.68,
            )
    elif t < 26.24 or 30.44 <= t < 31.45:
        city(t)
        f = E(24.46, 25.86, t)
        blue(M(), -0.96, (-0.8, -1.24), 0.14 - 0.78 * f)
        s.prog["magic"].value = (0.43, 4.71, 1.11)
        cam((1.54 - 1.83 * f, 4.89 - 3.58 * f, 4.66), (0, 2.79, 0), 1.63, 0.065 * a)
    elif t < 30.44:
        city(t)
        f = (t - 26.24) / 4.2
        g = M(-3 + 5 * f, 24 - 11 * f, -5, 2.21 + f * 0.58, b=t * 0.73, a=0.51)
        meteor(g, t)
        if t < 27.72:
            cam((-4 + 9 * f, 13, 12), (-1.12, 23 - 11 * f, -5), 1.58, 0.168 * a)
        elif t < 29.15:
            cam((1.04, 1.04, 9.62), (0, 14, -3.42), 1.17, 0.079 * a)
            blue(M(0, 0, 3.32, b=pi), -0.9, pitch=-0.69)
        else:
            cam((15.8 * a, 25, 15), (0, 9, -3), 1.4, 0.06 * a)
    elif t < 33.19:
        press((t - 31.45) / 1.7)
    elif t < 36.51:
        room(4)
        f = E(33.2, 35.7, t)
        p = blue(M(), -0.72 + 1.54 * f, (-0.99, -0.99), 0.21 - 0.33 * f)
        button(M(*p, 1.01), 1)
        charge(M(), t)
        burst(p, t - 33.3, warm)
        cam(
            (-1.85 + 2.66 * f, 2.78, 5.91 - 2.45 * f),
            (0, 2.44 + 0.42 * f, 0.46),
            1.49,
            0.056 * a,
        )
    elif t < 39.98:
        city(t)
        f = E(36.52, 39.56, t)
        blue(M(), 0.69, (-1.55 - 0.72 * f, -1.55 - 0.72 * f), -0.25)
        charge(M(), t)
        for j in range(3):
            v = t * 3 + j * 2.09
            g = M(1.85 * cos(v), 2.02 + 0.77 * sin(2 * v), 1.72 * sin(v), 0.45)
            if j == 1:
                clock(g, t)
            if j == 2:
                star(g)
            if j == 0:
                ring(g, 0.87, pink)
        if t < 38.54:
            cam((3.71 * sin(t - 37), 2.52, 6.34), (0, 2.29, 0), 1.68, 0.064 * c)
        else:
            cam((0.86 * a, 1.84, 3.43), (0, 2.96, 0.05), 1.57)
    elif t < 42.52:
        f = E(41.29, 42.51, t)
        city(min(t, 40.37))
        l = 1 + 3.14 * f
        g = M(0, 0, 0, l)
        blue(g, 0.42, (-2.16, -1.4), -0.19)
        charge(g, min(t, 40.39))
        if t < 41.31:
            clock(M(1.33, 2.85, 0.92, 0.79), min(t, 40.39))
            ring(M(0, 1.94, 0, r=1.57), 0.33 + 8 * (t - 39.98), aqua)
            cam((1.91 * a, 2.54, 5.67), (0.45, 2.44, 0), 1.42, 0.05 * a)
        else:
            cam((6.42, 1.1 + f * 6, 6.33 + 12 * f), (0, l * 2.6, 0), 1.31, 0.072 * a)
    elif t < 46.06:
        city(40.37 if t < 44.6 else t)
        f = E(42.52, 44.41, t)
        split = max(0, t - 44.36)
        y = 15 * f - 5 * E(44.51, 46.06, t)
        g = M(0.32, y, 0.06, 3.46, r=-0.13, a=0.09)
        blue(g, 0.34, (-0.64, -2.95), -0.49)
        charge(g, t)
        for j in range(22):
            q(
                1.58 * sin(j * 4),
                y - 0.95 - (t * 18 + j * 0.88) % 6,
                1.58 * cos(j * 4),
                0.15,
                2,
                0.13,
                aqua if j % 3 else warm,
            )
        if t < 44.36:
            for j in range(16):
                q(
                    0.91 * sin(j * 2.4),
                    y + 12.31 + 0.61 * cos(j * 2.4),
                    0.31,
                    0.099,
                    0.18,
                    0.155,
                    warm,
                )

        meteor(M(-0.21, 32.1, -0.2, 2.16, b=t, a=0.28), t, split)
        burst((0, 27, 0), split, flame, 74, 3.6)
        if t < 43.84:
            cam((11.24, 3 + y, 16), (0, 11 + y, 0), 1.26, -0.202)
        elif t < 44.61:
            cam((12 + 4 * a, 25, 23), (0, 26.26, 0), 1.4, 0.12 * a)
        else:
            cam((9.54 * a, 25, 24.76), (0, y + 7.21, 0), 1.14, 0.105 * c)
    else:
        room(4)
        if t < 47.97:
            f = E(46.06, 47.91, t)
            blue(
                M(0.31, 0, -1.51 + 2.86 * f),
                0.86 - 1.7 * f,
                (-0.56, -0.43),
                0.078,
                0.41 * f,
                1 - f,
            )
            cam((1.31 * a, 2.72, 4.78), (0, 2.85, -1.25 + 2.42 * f), 1.52)
        else:
            f = E(49.23, 50.26, t)
            hole = E(51.58, 52.91, t)
            kid(M(0, 0.031, -0.36, 0.71), 0.94 - 1.84 * hole, -1.26 - 0.66 * f)
            gift(M(0, 0.041, 0.67, 1.25), red, f)
            for i in range(11):
                theta = i * 2.4 + max(t - 50.23, 0) ** 2
                r = 2.96 - (max(0, t - 50.29) + i * 0.47) % 2.71 if t > 50.29 else 2.95
                y = 0.42 if t < 50.29 else 1.99 + sin(theta) * r * 0.73
                parcel(
                    M(
                        r * cos(theta),
                        y,
                        1.51 + 0.53 * sin(theta),
                        max(0.04, 0.49 * r / 3),
                        a=theta,
                        b=t,
                    ),
                    palette[i % 5],
                )
            if t > 50.34:
                s.prog["vortex"].value = (
                    0,
                    1.46 + 0.39 * hole,
                    1.32,
                    0.056 + 0.87 * hole + 0.62 * E(53.19, 53.8, t),
                )
            if t < 49.31:
                cam((1.64 * a, 1.29, 4.71), (0, 1.47, 0), 1.54)
            elif t < 50.34:
                cam((0.27, 3.87, 3.62), (0, 1.17, 0.61), 1.57)
            elif t < 52.09:
                cam((0.82 * a, 1.78, 3.67), (0, 1.98, 0.28), 1.51, 0.079 * a)
            else:
                cam(
                    (0.89 * a, 2.22, 6.25 - 2.52 * E(53.03, 53.8, t)),
                    (0, 1.83, 1.32),
                    1.47,
                    0.29 * c,
                )
    B(0, 0, 0, 190, 190, 190, (-1, 1, 1))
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
            fill="#ffe233" if i or 26.24 <= u < 27.72 or u > 52.09 else "white",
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


subs = """0 En mi ciudad,
1.1 cada regalo
1.81 de Navidad
2.59 te da un|superpoder.
4.19 Mi mejor amigo
5.06 abrió el suyo…
6.09 ¡Y salió|volando
7.05 por el techo!
8.18 Mi hermana
8.91 consiguió|detener
9.66 el tiempo.
10.38 Y mi vecino
11.08 se hizo|tan grande
12.06 que podía
12.57 levantar|edificios.
13.77 Pero cuando
14.34 abrí el mío…
15.29 solamente
16.19 apareció
17.01 un botón rojo.
17.99 Lo presioné.
19.13 Y todos
19.72 perdieron|sus poderes.
21.19 Pensé que me
22.03 había tocado
22.71 el peor regalo
23.61 de Navidad.
24.39 Hasta que miré
25.37 hacia el cielo.
26.24 ¡Un meteorito
27.1 gigantesco
27.94 venía|directamente
29.15 hacia nuestra|ciudad!
30.44 Desesperado,
31.45 volví a presionar
32.49 el botón.
33.19 Y entonces
34.16 entendí cuál
35.02 era mi|verdadero poder.
36.51 ¡Podía utilizar
37.51 los poderes
38.54 de todos
39.15 al mismo tiempo!
40.08 Detuve el tiempo,
41.31 me hice gigante
42.52 y salí volando
43.59 hacia el|meteorito.
44.61 Logré salvar|la ciudad.
46.06 Pero cuando
46.67 regresé a casa…
47.97 mi hermanito
48.61 estaba abriendo
49.3 su segundo|regalo.
50.34 Y acababa
51.02 de crear…
52.09 ¡Un agujero
53 negro!"""
if __name__ == "__main__":
    if check:
        im = Image.new("RGB", (900, 2560))
        for i, v in enumerate(
            [
                0,
                0.49,
                0.95,
                1.65,
                3.52,
                4.64,
                5.89,
                6.73,
                7.53,
                9.47,
                11.67,
                13.33,
                14.53,
                15.86,
                17.45,
                18.72,
                19.94,
                21.86,
                23.56,
                25.52,
                26.64,
                28.51,
                29.96,
                30.68,
                32.61,
                34.66,
                37.54,
                39.1,
                40.73,
                42.35,
                43.38,
                44.22,
                44.57,
                45.78,
                47.45,
                48.85,
                49.98,
                51.28,
                52.62,
                53.33,
            ]
        ):
            im.paste(finish(v).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        im.save("check.jpg", quality=94)
    else:
        for i in range(1614):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if i % 120 == 0:
                print(i, file=sys.stderr)
