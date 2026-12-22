from math import *
from functools import lru_cache
import sys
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
uniform bool shadow;uniform float night,clockT;uniform vec3 fire;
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
  rgb+=(1.-night)*vec3(1.,.59,.18)*(.34*exp(-5.*sun)+.96*(1.-smoothstep(.064,.069,sun)));
  if(night>.1){vec2 tile=v.xy*320.;float star=fract(sin(dot(floor(tile),vec2(15.1,71.3)))*3911.);rgb+=night*step(.993,star)*(1.-smoothstep(.06,.29,length(fract(tile)-.5)));}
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
  if(abs(MP.z-1.)<.1)rgb*=1.-.19*smoothstep(.47,.496,max(abs(fract(P.x*.65)-.5),abs(fract(P.z*.65)-.5)));
  rgb*=mix(vec3(1.),vec3(.39,.51,.79),night);
  if(MP.z>6.5 && abs(n.y)<.5){float slide=(clockT>=17.5 && clockT<19.02)?(clockT-17.5)*20.:0.;vec2 cell=vec2((P.x+P.z-slide)*.85,P.y*.67);float h=fract(sin(dot(floor(cell),vec2(7.32,81.6)))*578.);vec2 w=abs(fract(cell)-.5);float lit=step(.38,h)*step(clockT>50.96?22.:clockT,25.65-P.z*.023+h*.66)*night;rgb=mix(rgb,mix(vec3(.13,.34,.53)*(1.-.72*night)+.12*h,vec3(1.,.69,.28),lit),step(w.x,.37)*step(w.y,.32));}
  rgb+=vec3(2.6,.11,.045)*max(.25,dot(n,normalize(fire-P)))/(.45+dot(fire-P,fire-P));
  rgb=mix(rgb,fog_col,(clockT>50.96?.38:.83)*smoothstep(17.,108.,d));
 }
 vec3 delta=fire-eye; float hot=length(normalize(delta)+v); if(length(delta)<150. && distance(eye,P)>length(delta)-.54) rgb+=vec3(1.,.048,.019)*1.58*exp(-hot*length(delta)*2.2);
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
SECONDS = 56
subs = """0 Esta mañana|desperté
1.33 y descubrí que era
2.12 el único|habitante
2.98 de mi ciudad.
4.61 Las calles
5.18 estaban vacías.
6.51 Los carros|abandonados.
8.02 Y hasta el desayuno
8.92 de mi mamá
9.48 seguía caliente.
10.52
11 Al principio pensé
11.96 que era lo mejor
12.77 que me había pasado.
14.14 Entré al|supermercado
15.23 y me llevé
15.81 todos los dulces
16.7 que quise.
17.53 ¡Conduje un|Lamborghini!
19.04 ¡Y hasta tuve
19.62 un parque de|diversiones
20.71 para mí solo!
21.74
22.23 Pero cuando|llegó la noche
24.13 dejó de ser|divertido.
25.86 Las luces comenzaron
27 a apagarse.
28 Mi teléfono
28.81 perdió la señal.
30.08 Y por primera vez
31.44 tuve miedo
32.23 de estar
32.77 completamente|solo.
34.46
34.75 Subí al edificio
35.62 más alto
36.12 de la ciudad
36.75 y encendí|una bengala.
38.51 Esperé unos segundos…
40.04 Y justo cuando
40.83 estaba a punto
41.61 de rendirme…
42.58 ¡Otra bengala
43.36 apareció
43.87 en el horizonte!
44.83 Después otra…
45.98 ¡Y otra!
46.84
47.12 Entonces entendí
48.06 lo que había pasado.
49.36 No era el último
50.29 humano del planeta.
51.65 Habían dejado
52.34 a una sola persona
53.72 en cada ciudad.
55"""


def blue(g=I, mood=-0.6, arms=(0, 0), tilt=0, yaw=0, speed=0):
    s.hands = []
    draw_character_v2(
        s,
        g,
        mood=mood,
        arms=arms,
        elbows=(-0.43, -0.43),
        yaw=yaw,
        tilt=tilt,
        look=0.34 * sin(t * 3),
        t=t,
        gait=(t * speed / 1.44, min(1, speed), 0, 1, 0),
    )


def car(g, k="ffb502", hero=False):
    B(0, 0.64, 0, 2.65, 0.72, 5, k, g=g)
    if not hero:
        B(0, 1.15, -0.36, 2.29, 0.77, 2.72, "152644", g=g)
    if not hero:
        B(0, 1.55, -0.52, 2.3, 0.13, 2.4, k, g=g)
    B(0, 0.43, 2.49, 2.57, 0.2, 0.15, navy, g=g)
    for j in [-1, 1]:
        B(j * 0.94, 0.83, 2.48, 0.62, 0.15, 0.08, warm, g=g)
        if not hero:
            B(j * 1.13, 1.3, -0.55, 0.1, 0.6, 0.16, k, g=g)
        for l in [-1, 1]:
            B(j * 1.23, 0.46, l * 1.57, 0.47, 0.96, 0.96, "101629", 1, g)
            B(j * 1.45, 0.46, l * 1.57, 0.07, 0.54, 0.54, "b6def1", 1, g)
    if hero:
        blue(g @ M(0, 0.08, 0.28, 0.55), 1, (-0.88, -0.88), yaw=0.17 * sin(7 * t))

        B(0, 1.2, -1.22, 2.52, 0.77, 1.52, k, g=g)
        B(0, 1.07, 1.72, 2.58, 0.21, 1.6, k, g=g)
        B(0, 1.31, 0.94, 1.21, 0.14, 0.14, navy, g=g)
        B(0, 1.3, -2.19, 2.87, 0.13, 0.56, k, g=g)


def city(offset=0, low=0):
    for j in [-1, 1]:
        for i in range(-11 if offset else -8, 4):
            z = i * 10 + offset
            h = 10 + 19 * (0.5 + 0.5 * sin(i * 25.54 + 3 * j + 1))
            for l in range(2):
                x = j * (14 + 11 * l)
                y = -low + 3 * l
                q(
                    x,
                    y + h / 2,
                    z,
                    8,
                    h,
                    8,
                    ["658bb8", "ffc891", "408497", "a7b1ce"][(i + j + l) % 4],
                    tex=7,
                )
                q(x, y + h + 0.6, z, 5, 1.2, 5, "517198")
                q(x, y + h + 2, z, 0.19, 3, 0.19, navy)
                if t > 21:
                    q(x, y + h + 3.6, z, 0.21, 0.22, 0.21, (1, -0.08, 0.12))
            if low:
                continue
            q(j * 9, 0.15, z, 3, 0.3, 10, "afbccc")
            q(j * 8, 3, z, 0.12, 6, 0.12, navy)
            q(j * 7.39, 6, z, 1.44, 0.14, 0.39, cream)
            q(j * 3.65, 0.015, z, 0.15, 0.02, 3.8, cream)
            q(j * 0.15, 0.015, z, 0.1, 0.02, 10, "ffc200")
            q(j * 9, 1.3, z + 3, 0.3, 2, 0.32, wood)
            B(j * 9, 3, z + 3, 1.8, 2.6, 1.86, "218569", 1)
    q(0, -0.22 - low, -19, 84, 0.44, 120, "3c516d")


def flare(x, y, z, size, age):
    if age < 0:
        return
    g = M(x, y, z, size)
    B(0, 0, 0, 0.24, 0.35, 0.24, (1, -0.89, 0.6), 1, g)
    for j in range(48):
        u = (j * 0.193 + age * 1.44) % 1
        w = (1 - u) * 0.077 + 0.018
        B(
            sin(j * 26) * u * 0.58 + u * u * 0.58,
            2 * u - u * u * 0.48,
            u * 0.31 * cos(j * 11),
            w,
            w * 2,
            w,
            (1, -0.04 - 0.57 * (1 - u) ** 4, 0.05),
            1,
            g,
        )
    for j in range(11):
        u = (j * 0.1 + age * 0.51) % 1
        w = 0.16 + 0.64 * u
        B(
            0.13 + 1.54 * u * u + 0.14 * sin(j * 7 + age * 3),
            u * 2.62 + 0.15,
            0,
            w,
            w,
            w,
            (0.82 - 0.65 * u, -0.075, 0.155),
            1,
            g,
        )


def shot(u):
    global t, label
    t = u
    label = ""
    s.clear()
    s.objs.append([])
    night = E(21.34, 24.95, t)

    def blend(a, b):
        return tuple(np.array(a) * (1 - night) + np.array(b) * night)

    s.set_sky(
        blend((1, 0.84, 0.65), (0.27, 0.14, 0.34)),
        blend((0.05, 0.46, 0.94), (0.008, 0.018, 0.096)),
        blend((0.72, 0.85, 1), (0.072, 0.135, 0.29)),
    )
    s.prog["night"].value = night
    s.prog["clockT"].value = t
    s.prog["fire"].value = (300, 300, 300)
    if t < 8.01 or 11 <= t < 14.1 or 17.5 <= t < 19.02 or 24 <= t < 34.67:
        drive = 17.5 <= t < 19.02
        city((t - 17.5) * 20 if drive else 0)
        if drive:
            v = (t - 17.5) / 1.52
            car(M(0, 0, 0, b=0.17 * sin(5 * v)), hero=True)
            cam(
                (4 * cos(v * 2), 1.1 + 1.4 * v, 7.1 - 0.45 * v),
                (0, 1.2, 0.7),
                1.83,
                0.095 * sin(6 * v),
            )
        else:
            for i in range(8):
                car(
                    M((-1) ** i * 5, 0, 4 - i * 6, b=i * 0.79),
                    ["e44540", "42bfa9", cream][i % 3],
                )
            for i in range(-7, 8):
                q(i, 0.02, 2, 0.57, 0.02, 3, cream)
            for j in [-1, 1]:
                q(j * 7, 5, -6, 0.23, 10, 0.24, navy)
                q(j * 5, 10, -6, 4.3, 0.22, 0.21, navy)
                q(j * 3, 9, -6, 0.98, 2.65, 0.82, navy)
                for i in [-1, 0, 1]:
                    B(
                        j * 3,
                        9 + i * 0.79,
                        -5.57,
                        0.63,
                        0.63,
                        0.19,
                        (1, -0.05, 0.03) if i == 1 and t < 26 else "221f39",
                        1,
                    )
            if t < 6.46:
                v = E(0.48, 4.48, t) + 0.17 * E(3.8, 6.55, t)
                blue(yaw=0.54 * sin(t * 2.61), tilt=-0.3 * v)
                cam(
                    (0.53 + 5 * v, 3.17 + 29 * v, 3.06 + 19 * v),
                    (0, 2.81 - 3 * v, -7 * v),
                    1.78,
                )
            elif t < 11:
                blue(yaw=-0.59)
                cam(
                    (-6.9 + t * 0.46, 1.22, 6.5 - (t - 6.46) * 2),
                    (-4, 0.91, -2),
                    1.55,
                    0.06,
                )
            elif t < 14.1:
                v = t - 11
                blue(
                    M(0, 0, 1.44 * v),
                    E(11, 13, t),
                    (-0.4, -0.2),
                    yaw=0.36 * cos(t * 3),
                    speed=1.44,
                )
                cam(
                    (2.1 * cos(v), 2.4 + 0.33 * v, 5.2 + v * 0.83),
                    (0, 2.46, 1.44 * v),
                    1.97,
                )
            elif t < 28:
                blue(M(b=pi), tilt=-0.43)
                v = E(24, 28.55, t)
                cam((1 + v * 3, 2 + 17 * v, 5 + 16 * v), (0, 4, -11 * v), 1.38)
            elif t < 30.1:
                g = M(0, 2, 0, b=0.18 * sin(4 * t), a=0.12 * cos(t * 4))
                B(0, 0, 0, 1.3, 2.31, 0.17, navy, g=g)
                B(0, 0, 0.09, 1.19, 2.13, 0.05, (0.08, -0.22, 0.43), g=g)
                for i in range(4):
                    B(
                        (i - 1.5) * 0.21,
                        i * 0.093 - 0.26,
                        0.13,
                        0.15,
                        0.23 + i * 0.186,
                        0.05,
                        cream,
                        g=g,
                    )
                for i in [-1, 1]:
                    B(
                        0,
                        0,
                        0,
                        0.12,
                        1.26,
                        0.05,
                        (1, -0.07, 0.03),
                        g=g @ M(0, 0, 0.19, a=i * 0.76),
                    )
                for i in range(4):
                    B(0.66, -0.3 + 0.19 * i, 0.08, 0.36, 0.16, 0.28, "fc954a", g=g)
                cam((0, 2.1, 3.1 - 0.38 * (t - 28)), (0, 2, 0))
            else:
                v = E(31.66, 34.77, t)
                blue(mood=-0.98, tilt=0.18 - 0.37 * v, yaw=0.26 * sin(2 * t))
                cam(
                    (0.55 - 2 * v, 3.19 + 19 * v, 2.53 + 5 * v),
                    (0, 2.91 - 2 * v, 0),
                    1.91,
                )
    elif t < 11:
        city()
        q(0, 0, 0, 9, 0.07, 9, wood)
        q(0, 4, -4.4, 9, 8, 0.16, "ffca8c")
        q(0, 3, -4.25, 4, 4, 0.14, "4cbbdf")
        for x in [-2, 0, 2]:
            q(x, 3, -4.12, 0.16, 4, 0.16, cream)
        q(0, 3, -4.12, 4, 0.16, 0.16, cream)
        q(0, 0.66, 0, 6, 1.3, 4, "a85833")
        q(0, 1.35, 0, 6, 0.13, 4, "ffcd87")
        blue(M(0, 0.02, -2.65), yaw=0.2 * sin(t * 2), tilt=0.3)
        B(0, 1.47, 0, 2.4, 0.14, 2.4, cream, 1)
        for i in range(4):
            B(
                -0.22,
                1.59 + 0.12 * i,
                0,
                1.39,
                0.14,
                1.33,
                "c56523" if i < 3 else "ffa638",
                1,
            )
        B(-0.22, 2.05, 0, 0.42, 0.09, 0.37, "ffec58")
        B(0.95, 1.86, -0.5, 0.61, 0.92, 0.6, "e33638")
        B(0.95, 2.33, -0.5, 0.53, 0.05, 0.53, "401429")
        for i in range(14):
            v = (t * 0.84 + i / 14) % 1
            B(
                0.95 + 0.11 * sin(9 * v + t * 4),
                2.35 + v,
                -0.5,
                0.06 + 0.09 * v,
                0.095,
                0.09,
                (0.96, -0.91, 0.89),
                1,
            )
        for j in [-1, 1]:
            q(j * 2.7, 3, -4, 0.55, 9, 0.71, "238e9a")
        v = E(8.29, 11, t)
        cam(
            (1.9 - 2.86 * v, 3.51 - 0.41 * v, 2.29 + 0.88 * v),
            (0.38 - 0.41 * v, 1.97 + v * 0.51, -v * 1.1),
            2,
        )
    elif t < 17.5:
        v = t - 14.1
        q(0, -0.11, 0, 16, 0.2, 48, "ffeecb", tex=1)
        candy = ["ff2960", "633cf8", "ffa00a", "35dcb1", "fdf538"]
        for j in [-1, 1]:
            q(j * 3.6, 2, 0, 1, 5, 19, "123b62")
            for h in range(5):
                q(j * 2.95, h + 0.3, 0, 0.8, 0.12, 18, cream)
                for i in range(28):
                    q(
                        j * 2.9,
                        h + 0.72,
                        i * 0.62 - 8,
                        0.57,
                        0.73,
                        0.54,
                        candy[(i * 3 + h) % 5],
                    )
            for i in range(-3, 4):
                q(j * 1.55, 5.5, i * 3, 0.37, 0.07, 2.3, warm)
        q(0, 5.78, 0, 10, 0.19, 21, "c4ecf0")
        q(0, 3, -9, 9, 7, 0.2, "fb365c")
        z = v * 1.44
        swing = 0.47 * cos(2 * pi * t)
        blue(
            M(0, 0, z),
            1,
            (-0.76 - swing, -0.76 + swing),
            speed=1.44,
            yaw=0.37 * sin(t * 3),
        )
        for hand in s.hands:
            line(
                (hand @ [0, -0.48, 0.04, 1])[:3],
                (hand[0, 3], 1.56, z + 1.26),
                0.085,
                navy,
            )
        g = M(0, 0, z + 1.98)
        for j in [-1, 1]:
            for i in [-1, 1]:
                B(j * 0.81, 0.22, i * 0.75, 0.22, 0.44, 0.44, navy, 1, g)
            q(j * 0.9, 1, 0, 0.08, 1.2, 2, "20bdce", g=g)
        q(0, 0.47, 0, 1.86, 0.19, 2, "1358b7", g=g)
        for i in range(6):
            q(0, 0.62 + i * 0.19, 1, 1.82, 0.057, 0.06, "20bdce", g=g)
        for i in range(44):
            B(
                0.64 * sin(i * 16),
                0.74 + i * 0.025 + 0.055 * cos(t * 9 + i),
                0.75 * cos(i * 8),
                0.48,
                0.44,
                0.49,
                candy[i % 5],
                1,
                g,
            )
        cam(
            (1.2 * sin(v * 2), 2.51 + 0.84 * cos(v * 1.6), z + 6.22 - v * 0.44),
            (0, 2.21, z + 1),
            1.91,
        )
    elif t < 24:
        v = t - 19.02
        q(0, -5, 0, 110, 0.3, 110, "398e80")
        for i in range(29):
            a = i * pi / 14 + v * 0.24
            x, y = 8 * sin(a) - 6, 5 + 8 * cos(a)
            line(
                (x, y, -13),
                (8 * sin(a + 0.226) - 6, 5 + 8 * cos(a + 0.226), -13),
                0.31,
                "f53766",
            )
            if i % 2 == 0:
                line((-6, 5, -13), (x, y, -13), 0.09, cream)
                B(x, y - 0.62, -13, 1.53, 1.32, 1.47, "ff9134")
        for j in [-1, 1]:
            line((-6, 5, -13), (-6 + j * 4, -5, -13), 0.63, navy)
            for i in range(-16, 16):
                a = i + (min(t, 22) * 7) % 2
                y = lambda f: 1.1 * (cos(f * 0.29) - 1) - 0.36
                line((j * 1.34, y(a), a), (j * 1.34, y(a + 1), a + 1), 0.22, "ff3435")
                if i % 2 == 0:
                    q(0, y(a) - 0.14, a, 2.9, 0.16, 0.19, warm)
                    q(j * 1.34, (y(a) - 5) / 2, a, 0.17, y(a) + 5, 0.19, "ffb530")
        for i in range(9):
            q(6, 0, i * 3 - 12, 4, 8 + 4 * sin(i), 2.4, "5e7ac9", tex=7)
        blue(
            I,
            1 - 1.9 * E(21.4, 23, t),
            tuple([-2.68 + 2.5 * E(21.25, 22.5, t)] * 2),
            tilt=0.1 * cos(t * 5),
        )
        B(0, 0.6, 0, 2.66, 2, 2.86, "e9244c")
        B(0, 1.61, 1.09, 2.66, 0.42, 0.76, "ffbd1a")
        B(0, 1.22, -0.59, 2.34, 2.66, 0.37, navy)
        v = E(20.62, 24.55, t)
        cam(
            (0.8 * sin(t * 4) + 5 * v, 2.68 + sin(t * 5) * 0.34 + 7 * v, 4.19 + 14 * v),
            (-v * 3, 2.57, -v * 4),
            1.67,
            0.17 * sin(t * 4) * (1 - v),
        )
    elif t < 36.72:
        city(low=22)
        for i in range(-13, 14):
            q(0, i * 1.8 - 0.14, -2, 4, 0.28, 0.22, "566991")
            for j in [-1, 1]:
                q(j * 1.94, i * 1.8 + 0.67, -2, 0.1, 1.5, 0.09, "ff9932")
                line(
                    (j * 1.94, i * 1.8 + 1.4, -2),
                    (j * 1.94, i * 1.8 + 3.2, -2),
                    0.083,
                    warm,
                )
        y = (t - 35.65) * 6
        B(0, y, 0, 3.68, 0.16, 2.69, navy)
        for j in [-1, 1]:
            q(j * 1.77, y, 0, 0.12, 35, 0.14, "d0c3a4")
            q(j * 1.52, y + 0.72, 0, 0.07, 1.48, 2.5, "1056ac")
            q(j * 1.52, y + 1.5, 0, 0.09, 0.1, 2.6, aqua)
        blue(M(0, y + 0.09, 0), tilt=-0.37)
        cam((6 - 2 * (t - 34.67), y + 1, 7), (0, y + 2.4, 0), 1.65, -0.21)
    else:
        if t < 50.97:
            city(low=31)
        else:
            q(0, -14, -20, 150, 1, 160, "0c2d55")
            for i in range(52):
                q(
                    9 * sin(i * 2.7),
                    -10,
                    7 * cos(i),
                    1.48,
                    10 + 6 * sin(i),
                    1.5,
                    "3da6c8",
                    tex=7,
                )
        q(0, -17, 0, 13, 34, 10, "164870", tex=7)
        for j in [-1, 1]:
            q(0, 0.24, j * 5, 13, 0.5, 0.35, "4e6586")
            q(j * 6, 0.24, 0, 0.33, 0.52, 10, "4e6586")
        v = E(36.75, 38, t)
        back = 38.52 <= t < 40.13 or 42.55 <= t < 47 or t >= 50.97
        blue(
            M(b=pi if back else 0),
            -0.84 + 1.73 * E(47, 49, t),
            (0, -1.17 - 1.49 * v + 0.57 * E(39, 42.55, t) - 0.51 * E(43, 44, t)),
            tilt=0.2 * sin(2 * t),
            yaw=0.21 * sin(3 * t),
        )
        x, y, z = (s.hands[1] @ [0, -0.48, 0.08, 1])[:3]
        B(x, y + 0.24, z, 0.145, 0.92, 0.146, "dc1419")
        if t > 37.23:
            s.prog["fire"].value = (x, y + 0.72, z)
            flare(x, y + 0.72, z, 0.84, t - 37.23)
        for j, (xx, zz, start) in enumerate(
            [
                (2, -47, 42.56),
                (16, -63, 44.84),
                (-19, -71, 45.94),
                (22, -39, 51.7),
                (-28, -36, 52.3),
            ]
        ):
            if not back:
                continue
            B(xx, -13, zz, 15, 1, 14, "235078", 1)
            for i in range(18):
                h = 4 + 6 * sin(i * 16 + j) ** 2
                q(
                    xx + 4 * sin(i * 3.4),
                    -13 + h / 2,
                    zz + 3 * cos(i * 7),
                    1.39,
                    h,
                    1.64,
                    "60b8db",
                    tex=7,
                )
            if t > start:
                ht = -3 + 16 * E(start, start + 0.72, t)
                line((xx, -3, zz), (xx, ht, zz), 0.15, (1, -0.14, 0.08))
                flare(xx, ht, zz, 3, t - start)
                B(xx, ht, zz, 1.62, 1.62, 1.62, (1, -0.88, 0.58), 1)
        if t < 38.52:
            cam((1.8 - v * 2, 3.2, 4.26 + v * 0.98), (0.2, 3.08, 0), 1.66)
        elif t < 40.13:
            cam((1.7, 4.2, 7 + t - 39), (0, 2.55, -1))
        elif t < 42.55:
            cam((-0.39, 3.22, 3.17 - 0.33 * (t - 40)), (0, 3, 0), 1.72)
        elif t < 47:
            v = E(42.56, 47.55, t)
            cam((0.62 + v * 2, 5.35 + v * 9, 3.7 + 7 * v), (0, 3.87, -8 - 17 * v), 1.49)
        elif t < 50.97:
            cam(
                (1.44 * cos(t * 1.31), 3.54, 3.56 + 0.55 * sin(t * 2)),
                (0.13, 3.03, 0),
                1.93,
            )
        else:
            v = E(50.62, 56.75, t)
            cam((3 + 5 * v, 8 + 68 * v, 11 + 33 * v), (0, 1, -12 - 23 * v), 1.39)
    B(0, 0, 0, 201, 201, 201, (-1.0, 1.0, 1.0))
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
            fill="#ffe233" if i or u > 52 else "white",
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
        for i, u in enumerate(
            [
                0.1,
                1,
                2,
                3.5,
                5,
                6,
                7.23,
                10,
                12,
                14,
                16,
                17.75,
                19,
                21,
                23,
                25,
                27,
                29,
                30.5,
                34,
                35,
                37,
                38,
                39,
                41,
                43.45,
                46.75,
                48,
                52,
                55,
            ]
        ):
            sheet.paste(finish(u).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        sheet.save("check.jpg", quality=95)
    else:
        for i in range(SECONDS * 30):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if i % 60 == 0:
                print(i, file=sys.stderr)
