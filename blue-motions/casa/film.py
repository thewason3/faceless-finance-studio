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
W = 360 if check else 720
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
  rgb=C*(vec3(.59,.63,.73)+n.y*.12+nl*vis*vec3(.63,.491,.30));
  float rim=1.-abs(dot(n,v));rim*=rim;
  rgb+=rim*rim*mix(vec3(.13,.39,.66),vec3(.91,.47,.15),.5-.5*n.x);
  rgb+=vec3(.92,.71,.53)*vis*(1.-MP.x)*pow(max(0.,dot(n,normalize(v+vec3(-.42,.84,.34)))),24.)*.37;
  if(MP.z>2.5 && MP.z<3.5)rgb*=.985+.026*sin(140.*Q.x)*cos(153.*Q.y);
  vec3 l=magic-P;
  rgb+=vec3(.69,.29,.041)*(.3+.7*max(0.,dot(n,normalize(l))))/(.37+dot(l,l));
  rgb*=vec3(.93,.89,.93);
  rgb=mix(rgb,fog_col,smoothstep(13.,66.,d));
 }
 if(magic.x < -50.)rgb+=max(0.,magic.y)*vec3(.42,.018,.02)+max(0.,-magic.y)*vec3(.015,.15,.47);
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


def actor(role, g, mood=0, yaw=0, arms=(-0.19, -0.24), walk=0, voice=None):
    s.hands = []
    hair = "382337"
    shirt = {
        "agent": "13234b",
        "owner": "e79424",
        "doc": "19b4ae",
        "son": "cc4338",
        "guard": "15436b",
        "worker": "ff7b11",
        "blue": "1053f4",
    }[role]
    pal = ("f7a45d", shirt, "d1deed" if role == "owner" else hair, gold, "202350")
    if role == "blue":
        pal = m.BLUE_V2_PALETTE
    draw_character_v2(
        s,
        g,
        palette=pal,
        is_blue=role == "blue",
        mood=mood,
        yaw=yaw + 0.09 * sin(3 * t),
        tilt=0.08 * cos(4 * t),
        look=0.55 * sin(t * 5),
        t=t,
        arms=arms,
        elbows=(-0.35, -0.52),
        gait=(t * 1.56, walk, 0, 1, 0),
        viseme=voice,
        shut=int(role == "owner"),
        sweat=role == "son" and t > 27,
    )
    h = s.head
    if role != "blue":
        B(0, 0.47, -0.02, 1.14, 0.26, 1.08, pal[2], g=h)
        for i in [-1, 1]:
            B(i * 0.5, 0.27, -0.07, 0.14, 0.34, 0.96, pal[2], g=h)
    if role in ["agent", "guard", "worker"]:
        B(0, 0.65, 0, 1.27, 0.38, 1.17, shirt, g=h)
        B(0, 0.5, 0.42, 1.27, 0.088, 0.99, shirt, g=h)
        B(0, 0.67, 0.595, 0.28, 0.23, 0.05, gold, g=h)
        B(-0.3, 2.14, 0.345, 0.23, 0.23, 0.07, gold, g=g)
        B(0, 1.39, 0, 1.24, 0.19, 0.74, "121929", g=g)
        B(0, 1.39, 0.4, 0.26, 0.16, 0.08, gold, g=g)
    if role in ["agent", "son"]:
        B(0, -0.187, 0.556, 0.42, 0.077, 0.064, hair, g=h)
        B(-0.38, -0.06, 0.59, 0.071, 0.066, 0.032, "932e36", g=h)
    if role == "doc":
        B(0, -0.275, 0.54, 1.06, 0.43, 0.12, ice, g=h)
        B(0, 0.56, 0, 1.21, 0.37, 1.2, green, g=h)
    if role == "owner":
        B(0, -0.19, 0.58, 0.51, 0.11, 0.088, ice, g=h)
    return (s.hands[1] @ [0, -0.52, 0.036, 1])[:3]


def photo(g, pair=False):
    B(0, 0, 0, 1.54, 1.12, 0.054, cream, g=g)
    B(0, 0.039, 0.036, 1.43, 0.89, 0.031, "4aadde", g=g)
    for i in range(1 + int(pair)):
        h = g @ M(-0.33 + i * 0.68, 0, 0.069, 0.84 if pair else 1)
        B(0, -0.286, 0, 0.59, 0.38, 0.04, "1455eb" if i else gold, g=h)
        B(0, 0.128, 0.05, 0.51, 0.5, 0.045, "ffa761", g=h)
        B(0, 0.352, 0.09, 0.59, 0.158, 0.049, red if i else ice, g=h)
        for j in [-1, 1]:
            B(j * 0.113, 0.105, 0.096, 0.071, 0.094, 0.04, navy, g=h)
        B(0, -0.018, 0.105, 0.199, 0.051, 0.03, navy if i else ice, g=h)
    if not pair:
        for i in range(5):
            q(
                0.357,
                0.26 - i * 0.126,
                0.077,
                0.56 if i % 2 else 0.45,
                0.044,
                0.022,
                navy,
                g=g,
            )


def home(new=False, door=0, level=0):
    q(0, -0.17, 0, 60, 0.28, 60, "629a66")
    q(0, -0.022, 6, 3, 0.057, 14, "b2b6ce")
    for j in [-1, 1]:
        q(j * 3.73, 3, -0.33, 5.13, 6, 0.62, "fff3d8" if new else "388d9c")
        q(j * 3.73, 2.95, 0.03, 3.08, 3.52, 0.16, cream)
        q(j * 3.73, 2.95, 0.15, 2.83, 3.23, 0.15, "285084")
        q(j * 3.73, 2.95, 0.284, 0.115, 3.3, 0.093, cream)
        q(j * 3.73, 2.95, 0.284, 2.97, 0.124, 0.093, cream)
        q(j * 1.22, 2.33, 0.063, 0.213, 4.66, 0.24, cream)
        for k in range(5):
            B(
                j * (2.34 + k * 0.94),
                0.44,
                1.05,
                1.44,
                1.69 + 0.37 * sin(k),
                1.43,
                "128454",
                1,
            )
        q(
            0,
            0,
            0,
            7.26,
            0.31,
            8,
            red if new else navy,
            g=M(j * 3.16, 7.12, -2.84, a=-j * 0.39),
        )
    q(0, 5.28, -0.38, 2.36, 1.46, 0.69, "fff3d8" if new else "388d9c")
    q(0, 4.61, 0.053, 2.64, 0.21, 0.25, cream)
    q(0, 5.22, 0.13, 0.58, 0.27, 0.34, warm)
    q(0, 2.34, -6, 14, 7, 0.32, "734147")
    q(0, 0, -3, 13, 0.06, 6, wood)
    h = M(-1.1, 0, 0, b=-door)
    B(1.11, 2.28, 0, 2.23, 4.56, 0.16, "ba243b" if new else wood, g=h)
    for y in [1.17, 3.33]:
        B(1.11, y, 0.096, 1.75, 1.86, 0.075, "e53c45" if new else "ad5835", g=h)
    B(1.96, 2.13, 0.194, 0.245, 0.24, 0.25, gold, 1, h)
    B(1.48, 2.3, 0.09, 0.31, 0.64, 0.16, navy)
    B(1.48, 2.23, 0.18, 0.19, 0.21, 0.057, warm if t > 21.83 else cream, 1)
    for k in range(11):
        q(
            0,
            6.09 + 0.145 * k,
            -0.44,
            12.3 - 1.09 * k,
            0.165,
            0.56,
            "fff3d8" if new else "388d9c",
        )
    for i in range(13):
        q(-22 + i * 3.6, 0, -14, 3.43, 12 + 6 * sin(i), 4, "52678e")


def room(lab=False):
    q(0, -0.11, 0, 23, 0.214, 24, "425e79" if lab else "82452f")
    q(0, 3, -3.52, 20, 8, 0.32, "367288" if lab else "24455c")
    for i in range(-8, 9):
        q(i, 0, 0, 0.029, 0.026, 20, navy)
        q(i, 3, -3.33, 0.039, 7, 0.06, "618ea3")
    for j in [-1, 1]:
        if lab:
            for k in range(3):
                B(j * 2.41, 0.92 + k * 1.72, -3.14, 4.69, 1.62, 0.42, "8ba8bd")
                B(j * 2.41, 0.92 + k * 1.72, -2.86, 0.78, 0.11, 0.21, navy)
            B(j * 2, 5.9, -2.91, 3.4, 0.17, 0.26, aqua)
        else:
            B(j * 2.49, 2.81, -3.25, 2.5, 3.53, 0.31, cream)
            B(j * 2.49, 2.81, -3, 2.25, 3.28, 0.28, "4382aa")
            B(j * 2.49, 2.81, -2.81, 0.12, 3.33, 0.12, cream)
            B(j * 2.49, 2.81, -2.81, 2.35, 0.12, 0.12, cream)
            B(j * 2.12, 0.57, -1.67, 1.31, 1.18, 1.24, wood)
            B(j * 2.12, 1.76, -1.67, 0.085, 1.3, 0.085, gold)
            B(j * 2.12, 2.34, -1.67, 0.77, 0.61, 0.77, warm)


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.append([])
    s.set_sky((0.94, 0.59, 0.37), (0.085, 0.31, 0.68), (0.53, 0.52, 0.77))
    s.prog["magic"].value = (1.9, 2.9, 1.46) if t < 6.4 else (100, 100, 100)
    a = sin(t * 3)
    c = cos(4 * t)
    if t < 1.43:
        home(door=1.42 * E(0.05, 1.23, t))
        actor(
            "agent",
            M(-0.24, 0, 1.84 - 0.95 * t, b=pi),
            -0.15,
            arms=(-0.3, -1.21),
            walk=0.66,
        )
        cam((1.26 - 0.45 * t, 3.94, 6.82 - 1.77 * t), (0.12, 2.45, 0), 1.47, 0.08 * a)
    elif t < 4.38:
        room()
        actor("owner", M(-1.78, 0.535, 1.36, r=-pi / 2, b=pi / 2), 0)
        actor(
            "agent",
            M(0.2, 0, -1.06 + 0.6 * min(1, t - 1.43)),
            -0.76,
            walk=float(t < 2.4),
        )
        f = E(1.43, 3.63, t)
        cam(
            (1.44 - 0.79 * f, 1.17 + 4.76 * f, 6.02 - 2.22 * f),
            (0.73 * f, 1.59 - 0.96 * f, 1.32 * f),
            1.58,
            -0.14 * f,
        )
    elif t < 6.4:
        room()
        p = actor(
            "agent",
            M(),
            -0.28 + 1.24 * E(4.61, 5.57, t),
            0.19 * c,
            arms=(-0.33, -0.81 - 0.97 * E(4.38, 5.53, t)),
        )
        h = M(*p, a=0.37 * a)
        for i in range(10):
            B(0, 0.13, 0, 0.082, 0.11, 0.062, gold, g=h @ M(a=i * pi / 5))
        B(0, -0.25, 0, 0.087, 0.35, 0.06, gold, g=h)
        B(0.06, -0.36, 0, 0.17, 0.08, 0.06, gold, g=h)
        cam(
            (1.45 - 0.57 * (t - 4.38), 2.57, 4.81 - 0.97 * E(4.38, 6.4, t)),
            (0.28, 2.83, 0.38),
            1.67,
        )
    elif t < 11.76:
        room(True)
        label = "MORGUE" if t < 7.54 else ""
        B(0, 1.49, 0.65, 6, 0.19, 1.31, ice)
        B(0, 0.73, 0.65, 5.73, 1.47, 1.2, navy)
        B(0, 1.62, 0.65, 1.16, 0.036, 0.94, cream)
        actor("doc", M(-1.16, 0, -0.18, b=-0.45), -0.45, -0.24, arms=(-0.34, -1.1))
        actor(
            "agent",
            M(0.97, 0, -0.1, b=0.45),
            0.22,
            -0.12,
            arms=(-1.34 + 0.43 * a, -0.6),
            voice="amaei"[int(t * 11) % 5] if t < 9.54 else None,
        )
        if t < 9.51:
            f = E(6.4, 9.51, t)
            cam(
                (-1.88 + 3 * f, 3.7 - 0.86 * f, 7.25 - 3.94 * f),
                (f, 2.55 + 0.47 * f, 0),
                1.57,
            )
        else:
            cam(
                (0.23 + 0.5 * c, 3.18, 4.27 - 0.42 * (t - 9.51)),
                (-1.1, 2.95, 0.1),
                1.71,
            )
    elif t < 15.56:
        room()
        if t < 14.33:
            B(0, 1.29, 1.46, 5, 0.23, 1.55, wood)
        if t < 14.33:
            f = E(12, 13.75, t)
            p = actor("son", M(), 0.72, 0.07, arms=(-0.18, -0.87 - 1.02 * f))
            photo(M(*p) @ M(-0.265, 0.13, 0.115, 0.67, a=0.16 * c, r=-0.87 * (1 - f)))
            cam(
                (1.33 - 0.62 * f, 3.96 - 1.41 * f, 5.32 - 2.02 * f),
                (0.58, 2.35 + 0.21 * f, 0.97),
                1.61,
                0.06 * a,
            )
        else:
            actor("son", M(0, 0, 0.68 * (t - 14.33)), 0.83, 0.14, walk=0.42)
            for j in [-1, 1]:
                for i in range(2):
                    B(1.57 * j, 0.63 + i * 1.22, 1, 1.31, 1.19, 1.32, "e79551")
                    q(j * 1.57, 0.63 + i * 1.22, 1.68, 0.23, 1.19, 0.04, cream)
            cam((1.63 * a, 3.91, 7.34), (0, 2.24, 0), 1.64)
    elif t < 18.54:
        room(True)
        label = "PERMISO DE OBRA"
        p = actor("son", M(), 0.62, -0.15, arms=(-0.83, -1.36 + 0.26 * c))
        h = M(*p) @ M(-0.54, 0.12, 0.1, a=0.08 * a)
        B(0, 0, 0, 1.32, 1.64, 0.04, cream, g=h)
        for i in range(6):
            q(0, 0.59 - 0.15 * i, 0.04, 1.04, 0.044, 0.04, navy, g=h)
        if t > 17.1:
            line((-0.37, -0.41, 0.12), (-0.11, -0.61, 0.12), 0.088, green, h)
            line((-0.11, -0.61, 0.12), (0.39, -0.19, 0.12), 0.088, green, h)
        cam(
            (0.43 * c, 2.76, 5.82 - 2.27 * E(15.56, 17.37, t)), (0.15, 2.39, 0.91), 1.63
        )
    elif t < 21.15:
        f = E(18.54, 21.15, t)
        home(f > 0.51)
        for i in [-1, 1]:
            g = M(i * 2.51, 0, 1.92, 0.84, b=pi)
            actor("worker", g, arms=(-0.88, -1.91 + 0.67 * sin(12 * t + i)))
            for j in [-1, 1]:
                line((i * 4 + j * 0.52, 0, 2), (i * 4 + j * 0.52, 6, 0.57), 0.116, gold)
            for k in range(10):
                q(i * 4, k * 0.59, 2 - k * 0.14, 1.12, 0.08, 0.12, gold)
        for i in range(55):
            v = (t + i * 0.037) % 1
            q(sin(i * 132) * 4, 5 * v, 1.31 + cos(i), 0.077, 0.068, 0.074, warm)
        cam((5 - 10 * f, 4 + 4 * f, 13 + 3 * f), (0, 3, 0), 1.49, 0.064 * a)
    elif t < 22.84:
        home(True)
        f = E(21.15, 21.86, t) - E(22, 22.71, t)
        h = M(1.51, 2.23, 1.42 - 1.01 * f, r=pi / 2)
        B(0, 0, 0, 0.31, 0.41, 0.31, "ffac56", g=h)
        B(0, 0.99, 0, 0.35, 1.62, 0.35, "0c52ed", g=h)
        cam((2.82 - 0.23 * f, 2.65, 2.72), (1.47, 2.32, 0.13), 1.83)
    elif t < 29.66:
        home(True, 1.37)
        f = E(23.11, 24.91, t) - E(26, 27.35, t)
        v = "quehaceustedenlacasademiabuelo"
        p = actor(
            "blue",
            M(0, 0, 1.18),
            -0.53,
            0.15 * a,
            arms=(-0.7 + 0.37 * c, -0.61 - 1.25 * f),
            voice=v[int((t - 26.35) * len(v) / 3.31)] if t >= 26.35 else None,
        )
        h = M(*p) @ M(-0.46, -0.24, 0.12, 0.82, a=0.082 * a)
        photo(h, True)
        if t < 26.09:
            cam(
                (1.55 - 1.19 * f, 3.67 - 1.16 * f, 7.42 - 3.07 * f),
                (0.25, 2.85, 1.32 + 0.86 * f),
                1.49,
                0.05 * c,
            )
        else:
            cam(
                (0.42 * a, 2.73, 5.74 - 1.77 * E(26.09, 29.66, t)),
                (0, 3, 1.4),
                1.64,
                0.04 * a,
            )
    else:
        home(True, 1.4)
        s.prog["magic"].value = (-100, sin(t * 13), 100)
        f = E(29.66, 32, t)
        for j in [-1, 1]:
            actor("guard", M(1.31 * j, 0, 1.06 + f, b=0.13 * j), -0.14, walk=0.39)
        actor("son", M(0, 0, 1.78 + f), -0.99, 0.22 * a, arms=(-0.73, -0.73), walk=0.43)
        for p in s.hands:
            B(0, -0.35, 0, 0.36, 0.14, 0.36, "a5baca", g=p)
        line(
            (s.hands[0] @ [0, -0.35, 0, 1])[:3],
            (s.hands[1] @ [0, -0.35, 0, 1])[:3],
            0.067,
            "c5d3ee",
        )
        cam(
            (1.21 - 1.33 * f, 3.23, 10.77 - 4.26 * f),
            (0, 2.39 + 0.53 * f, 1.7 + f),
            1.64,
            0.05 * c,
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
            fill="#ffe233" if i or 28.4 <= u < 29.66 or u > 31.51 else "white",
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


subs = """0 Este policía
.78 entró a una casa
1.61 para ver si|el dueño
2.56 seguía vivo.
3.41 Lo encontró|muerto…
4.5 y decidió
5.16 quedarse|con la casa.
6.4 En la morgue
7.34 se hizo pasar
8.13 por su|mejor amigo.
9.51 Dijo que|el señor
10.43 no tenía|familia.
11.76 Después volvió,
12.67 robó su|identificación
14.33 y se mudó.
15.56 Durante años,
16.38 hasta consiguió|permisos
17.54 a nombre|del muerto
18.54 para remodelar|la casa.
20.12 Pero cuando|cambiaron
21.15 la puerta,
21.82 alguien tocó|el timbre.
22.84 Era Blue.
23.86 Traía una foto
25.19 y una pregunta.
26.35 ¿Qué hace usted
27.38 en la casa
28.41 de mi abuelo?
29.66 Esta vez,
30.36 el que salió|esposado
31.51 fue el policía."""
if __name__ == "__main__":
    if check:
        im = Image.new("RGB", (900, 1280))
        for i, t0 in enumerate(
            [
                0.54,
                1.97,
                3.75,
                5.68,
                6.64,
                8.91,
                10.61,
                12.19,
                13.89,
                15,
                17.6,
                19.1,
                20.4,
                21.87,
                23,
                25.36,
                27.18,
                29.31,
                30.04,
                32.2,
            ]
        ):
            im.paste(finish(t0).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        im.save("check.jpg", quality=93)
    else:
        for i in range(978):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
