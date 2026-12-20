"""BLUE-MOTIONS · La heladería donde pagas con tu estatura (46 s, 30 fps, 1080x1920)."""

import moderngl as m, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
from math import *
from pathlib import Path
from scipy.io.wavfile import read
from functools import lru_cache
import subprocess

W, H = (360, 640) if "check" in sys.argv else (1080, 1920)
c = m.create_standalone_context(backend="egl")
f = c.simple_framebuffer((W, H))
f.use()
c.enable(m.DEPTH_TEST)

if "check" in sys.argv or not Path("voice.wav").exists():
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(Path(__file__).with_name("voz.mp3")),
            "-ar",
            "44100",
            "-ac",
            "1",
            "voice.wav",
        ],
        check=True,
    )
rate, sound = read("voice.wav")
sound = sound.astype(float) / 32768

p = c.program(
    vertex_shader="""#version 330
in vec3 pos,nor,col;in mat4 model;
uniform mat4 vp;uniform bool shadow;
out vec3 N,C,P,Q;out vec3 light;
void main(){
 P=(model*vec4(pos,1)).xyz;
 light=vec3((P.x+.48*P.y)/18.,(P.z-.42*P.y)/18.,-P.y/30.);
 gl_Position=shadow?vec4(light,1.):vp*vec4(P,1.);
 N=mat3(normalize(model[0].xyz),normalize(model[1].xyz),normalize(model[2].xyz))*nor;
 Q=pos;C=col;
}""",
    fragment_shader="""#version 330
in vec3 N,C,P,Q,light;uniform vec3 eye;uniform sampler2DShadow depth;out vec4 o;
void main(){
vec3 v=normalize(eye-P),n=normalize(N);
vec3 L=normalize(vec3(-.48,1.,.42));
float key=max(0.,dot(n,L));
float fres=pow(1.-abs(dot(n,v)),3.);
vec3 rgb;
if(C.r<0.){
// Cielo de atardecer veraniego pastel (melocotón -> lavanda)
rgb=mix(vec3(1.,.73,.54),vec3(.31,.29,.68),smoothstep(-.18,.52,-v.y));
rgb+=vec3(.52,.34,.18)*exp(-4.5*length(v+normalize(vec3(-.35,.22,-1.))));
}else if(C.g<0.)rgb=abs(C);
else{
vec3 uv=light*.5+.5;
float vis=1.;
if(max(abs(light.x),abs(light.y))<.996&&light.z<1.&&light.z>-1.){
uv.z-=.00055+.00065*(1.-key);
vis=.25*(texture(depth,uv+vec3(.00055,.00055,0.))+texture(depth,uv+vec3(-.00055,.00055,0.))+texture(depth,uv+vec3(.00055,-.00055,0.))+texture(depth,uv-vec3(.00055,.00055,0.)));
}
vec3 d=abs(Q);
float edge=smoothstep(.467,.5,min(max(d.x,d.y),min(max(d.x,d.z),max(d.y,d.z))));
rgb=C*(vec3(.72,.68,.78)+.09*n.y+vis*(vec3(.13,.10,.07)+key*vec3(.44,.36,.26)))+fres*vec3(.19,.12,.09)+edge*.042;
rgb+=.14*pow(max(dot(n,normalize(v+L)),0.),24.)*vis;
rgb=mix(rgb,vec3(.96,.78,.72),smoothstep(14.,58.,distance(eye,P))*.62);
}
vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;o=vec4(rgb*(1.-.40*dot(a,a)),1.);}
""".replace("SIZE", f"{W}.,{H}."),
)

D = 1536 if W > 400 else 768
depth = c.depth_texture((D, D))
depth.repeat_x = depth.repeat_y = False
sm = c.framebuffer(depth_attachment=depth)


def mesh(s):
    a = []
    for i in range(16 if s else 6):
        for j in range(12 if s else 1):
            for h, k in [(0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0)]:
                if s:
                    u = (i + h) * pi / 8
                    v = (j + k - 6) * pi / 12
                    b = [cos(u) * cos(v), sin(v), sin(u) * cos(v)]
                else:
                    b = np.roll([h * 2 - 1, k * 2 - 1, 1 - i // 3 * 2], i % 3)
                a.append(
                    [
                        *(np.array(b) * 0.5),
                        *(b if s else np.roll([0, 0, b[(2 + i % 3) % 3]], i % 3)),
                    ]
                )
    buf = c.buffer(reserve=76 * 32000)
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


@lru_cache(None)
def color(k):
    return [int(k[i : i + 2], 16) / 255 for i in (0, 2, 4)] if type(k) == str else k


def box(x, y, z, l, h, d, k, s=0, g=I):
    A = g.copy()
    A[:, 3] = g @ [x, y, z, 1]
    A[:3, :3] *= [float(l), h, d]
    objs[s].append((*A.T.flat, *color(k)))


B = box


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


def sat(x):
    return min(1.0, max(x, 0.0))


def E(a, b):
    return 0.5 - 0.5 * cos(pi * sat((t - a) / (b - a)))


def peak(at, d):
    return exp(-(((t - at) / d) ** 2))


def talk():
    i = int((t + 0.014) * rate)
    return sat(np.std(sound[max(0, i - 987) : i + 987]) * 5.8) if i < len(sound) else 0.0


def draw():
    sm.use()
    sm.clear()
    p["shadow"].value = True
    for (buf, vao), rows in zip(meshes, objs):
        if rows:
            buf.write(np.asarray(rows, "f"))
            vao.render(instances=len(rows))
    f.use()
    f.clear()
    depth.use(0)
    p["shadow"].value = False
    for (buf, vao), rows in zip(meshes, objs):
        if rows:
            vao.render(instances=len(rows))
    return Image.frombytes("RGB", (W, H), f.read(components=3)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )


# Paleta de la heladería retro al atardecer
black = "170f2b"
white = "fffaff"
cream = "fff2d8"
red = "ff2347"
cherry = "e83862"
gold = "ffbe09"
mint = "5ce0c4"
teal = "1fb4ad"
coral = "ff7052"
plum = "5b2c82"
navy = "1a2042"
steel = "2a2d4c"
wood = "d69258"
waffle = "e3a354"
broc_dark = "2b7a2b"
broc_mid = "3ea83b"
broc_hi = "6bd452"
glow = (1, -0.96, 0.72)
neon_gold = (1, -0.84, 0.28)
neon_pink = (1, -0.35, 0.62)
neon_cyan = (0.35, -0.96, 0.96)
sky_col = (-1, 0, 0)

# Reparto: 0 BLUE, 1 Doña Clara, 2 Mateo (#23), 3 Sofi, 4 Don Tito
cast = [
    ("ffa767", gold, black, red),
    ("f2b285", cherry, "d8dde8", teal),
    ("7c452b", "6b35d9", "1c1426", "ffcf25"),
    ("c97a4f", teal, "3b1f2b", coral),
    ("e39c68", coral, "6e6a7c", "2d5fa8"),
]


def face(G, k, mood, voice, look, shut, sweat=False):
    skin, shirt, hair, trim = cast[k]

    def A(*a):
        B(*a, g=G)

    A(0, 0, 0, 1.41, 1.25, 1.25, skin)
    A(0, 0.54, -0.07, 1.52, 0.33, 1.39, hair)
    A(0, 0.06, -0.52, 1.49, 0.96, 0.31, hair)
    for i in [-1, 1]:
        A(0.72 * i, -0.13, -0.03, 0.17, 0.29, 0.33, skin)
        A(0.702 * i, 0.2, -0.06, 0.11, 0.54, 1.16, hair)
    # Accesorios de cabeza propios de cada personaje
    if k == 0:
        # Gorra roja hacia atrás de BLUE
        A(0, 0.81, 0, 1.57, 0.345, 1.36, trim)
        A(-0.11, 0.691, -0.31, 1.79, 0.137, 1.94, trim)
        A(0, 0.83, 0.692, 0.44, 0.142, 0.041, white)
    elif k == 1:
        # Doña Clara: moño plateado alto con cinta turquesa y aretes de perla
        A(0, 0.92, -0.22, 0.88, 0.78, 0.88, hair, 1)
        A(0, 0.72, -0.12, 0.92, 0.13, 0.92, trim)
        for i in [-1, 1]:
            A(i * 0.72, -0.34, 0.18, 0.14, 0.14, 0.14, cream, 1)
    elif k == 2:
        # Mateo #23: cinta deportiva blanca y rizos cortos
        A(0, 0.46, 0.02, 1.54, 0.16, 1.42, white)
        for j in range(8):
            A(0.48 * sin(2.4 * j), 0.72, 0.44 * cos(2.4 * j), 0.52, 0.42, 0.52, hair, 1)
    elif k == 3:
        # Sofi: dos coletas/moños laterales con ligas coral
        for i in [-1, 1]:
            A(i * 0.86, 0.48, -0.18, 0.74, 0.74, 0.74, hair, 1)
            A(i * 0.78, 0.48, -0.10, 0.32, 0.28, 0.78, trim)
            A(i * 0.86, 0.05, -0.22, 0.34, 0.62, 0.34, hair)
    elif k == 4:
        # Don Tito: sombrero de paja veraniego y bigote
        A(0, 0.74, 0, 2.08, 0.12, 2.08, "f5dfa6")
        A(0, 0.98, 0, 1.42, 0.42, 1.42, "f5dfa6")
        A(0, 0.84, 0, 1.46, 0.12, 1.46, trim)
        A(0, -0.26, 0.66, 0.58, 0.13, 0.12, hair)

    # Flequillo
    if k != 2:
        for i in range(5):
            A((i - 2) * 0.287, 0.461 + 0.055 * sin(i * 8 + k), 0.594, 0.296, 0.22, 0.202, hair)

    # Ojos y parpadeo desfasado por personaje
    blink = 1 - max(
        peak(1.15 + k * 0.37 + 3.25 * round((t - 1.15 - k * 0.37) / 3.25), 0.065),
        shut,
    )
    lift = max(0, -mood)
    for i in [-1, 1]:
        if blink > 0.15:
            A(i * 0.33, -0.041, 0.629, 0.373, 0.407 * blink * (1 + 0.15 * lift), 0.133, white, 1)
            x = i * 0.316 + 0.065 * look
            A(x, -0.041, 0.69, 0.207, 0.317 * blink, 0.106, black, 1)
            A(x - 0.033, 0.035 * blink, 0.739, 0.078, 0.085 * blink, 0.034, white, 1)
        else:
            A(i * 0.329, -0.064, 0.646, 0.381, 0.052, 0.057, black)
        # Cejas expresivas
        B(
            0, 0, 0, 0.383, 0.068, 0.058, hair,
            g=G @ M(0.33 * i, 0.21 + 0.08 * lift, 0.707, a=i * (-0.16 * mood + 0.14 * lift)),
        )
        # Mejillas
        A(0.51 * i, -0.265, 0.631, 0.208, 0.067, 0.022, "ff7862")
        # Lentes dorados de Doña Clara
        if k == 1:
            rim = gold
            for side in [-1, 1]:
                A(0.33 * i + side * 0.244, -0.05, 0.78, 0.044, 0.475, 0.047, rim)
                A(0.33 * i, -0.05 + side * 0.216, 0.78, 0.49, 0.046, 0.047, rim)
    if k == 1:
        A(0, -0.009, 0.78, 0.18, 0.039, 0.04, gold)

    # Boca con sincronía por amplitud en parlamentos visibles
    h = 0.032 + 0.19 * lift + 0.05 * max(mood, 0)
    w = 0.38 + 0.13 * mood
    if voice:
        amp = talk()
        h = 0.03 + 0.22 * amp
        w = 0.39 + 0.12 * sin(26 * t) * amp
    for j in range(-10, 11):
        u = j / 10.3
        x = w * u / 2
        y = -0.342 + 0.072 * mood * u * u - 0.26 * h
        d = h * sqrt(max(0.0, 1 - u * u))
        A(x, y, 0.645, w / 20, d + 0.006, 0.024, "350e28")
        if h > 0.088 and abs(u) < 0.8:
            A(x, y + 0.289 * d, 0.665, w / 20, 0.235 * d, 0.012, white)
        if h > 0.14 and abs(u) < 0.63:
            A(x, y - 0.29 * d, 0.664, w / 20, 0.246 * d, 0.012, "ff5f80")

    if sweat:
        A(0.60, 0.16 - 0.45 * ((t * 1.5) % 1), 0.70, 0.11, 0.20, 0.10, neon_cyan, 1)


def kid(G, k, mood=0, run=0, arms=0, voice=False, look=0, tilt=0, yaw=0, shut=0, sweat=False):
    skin, shirt, hair, trim = cast[k]

    def A(*a):
        B(*a, g=G)

    hip = 0.96
    chest = 1.42
    neck = 1.93
    # Piernas y tenis
    for i in [-1, 1]:
        L = G @ M(i * 0.25, hip, 0, r=run * i)
        B(0, -0.36, 0, 0.46, 0.75, 0.54, steel if k != 2 else "482499", g=L)
        B(0, -hip + 0.144, 0.065, 0.47, 0.282, 0.733, trim, g=L)
        B(0, -hip + 0.045, 0.07, 0.478, 0.09, 0.74, white, g=L)

    # Torso
    A(0, chest, 0, 1.0, 0.95, 0.66, shirt)
    A(0, chest - 0.32, 0, 1.02, 0.095, 0.68, trim)

    if k == 0:
        # Número 1 negro y pañuelo rojo de BLUE
        A(0, chest, 0.355, 0.171, 0.399, 0.065, black)
        A(-0.083, chest + 0.145, 0.355, 0.157, 0.122, 0.065, black)
        A(0, chest - 0.163, 0.355, 0.33, 0.095, 0.065, black)
        A(0, neck - 0.08, 0.03, 1.12, 0.20, 0.80, red)
        A(0.28, neck - 0.34, 0.38, 0.24, 0.50, 0.12, red)
    elif k == 1:
        # Delantal blanco de heladera de Doña Clara
        A(0, chest - 0.08, 0.34, 0.76, 0.76, 0.06, cream)
        A(0, chest + 0.35, 0.34, 0.66, 0.16, 0.07, white)
    elif k == 2:
        # Franja deportiva y número en camiseta de Mateo
        A(0, chest + 0.10, 0.34, 0.62, 0.16, 0.05, trim)
        A(0, chest - 0.12, 0.34, 0.42, 0.12, 0.05, white)
    elif k == 3:
        # Chaqueta abierta de Sofi con camiseta blanca dentro
        A(0, chest, 0.34, 0.36, 0.86, 0.05, white)

    # Brazos articulados independientes
    la, ra = arms if isinstance(arms, (tuple, list)) else (arms, arms)
    for i, ang in [(-1, la), (1, ra)]:
        arm_g = G @ M(i * 0.68, chest + 0.32, 0, r=ang, a=i * 0.12)
        B(0, -0.18, 0, 0.33, 0.44, 0.35, shirt, g=arm_g)
        B(0, -0.54, 0, 0.29, 0.44, 0.30, skin, g=arm_g)

    # Cabeza
    face(G @ M(0, neck + 0.56, 0, r=tilt, b=yaw), k, mood, voice, look, shut, sweat=sweat)


# Props originales de la heladería
def cone_prop(G, scoop_col="ff6e9c"):
    B(0, 0.25, 0, 0.30, 0.52, 0.30, waffle, g=G)
    B(0, 0.02, 0, 0.18, 0.22, 0.18, waffle, g=G)
    B(0, 0.64, 0, 0.50, 0.48, 0.50, scoop_col, 1, g=G)
    B(0.10, 0.84, 0.10, 0.13, 0.13, 0.13, red, 1, g=G)


def copa_galaxia(G, spin=0.0):
    R = G @ M(0, 0, 0, b=spin)
    # Base dorada y copa de vidrio claro
    B(0, 0.08, 0, 0.90, 0.14, 0.90, gold, 1, g=R)
    B(0, 0.38, 0, 0.26, 0.56, 0.26, cream, g=R)
    B(0, 0.78, 0, 1.15, 0.44, 1.15, "c8f4ff", 1, g=R)
    # 5 bolas de helado Galaxia (morado, azul cósmico, fucsia, menta, dorado)
    scoops = [
        (-0.34, 1.16, 0.18, "7b3ff2"),
        (0.34, 1.16, 0.16, "2e8cff"),
        (0.0, 1.18, -0.28, "ff4794"),
        (-0.22, 1.58, -0.02, "42f5c5"),
        (0.22, 1.60, 0.04, "ffcf2e"),
    ]
    for sx, sy, sz, col in scoops:
        B(sx, sy, sz, 0.68, 0.66, 0.68, col, 1, g=R)
    # Crema batida, barquillo y estrella brillante arriba
    B(0, 1.98, 0, 0.52, 0.34, 0.52, white, 1, g=R)
    B(0.34, 1.96, 0, 0.16, 0.72, 0.16, waffle, g=R @ M(0, 0, 0, a=-0.42))
    B(0, 2.34, 0, 0.34, 0.34, 0.16, neon_gold, 1, g=R)
    # Chispas brillantes
    for j in range(8):
        ang = j * pi / 4
        B(0.46 * cos(ang), 1.38 + 0.18 * sin(j * 3), 0.46 * sin(ang), 0.09, 0.09, 0.09, glow, 1, g=R)


def broccoli_mountain(G):
    # Plato blanco colosal
    B(0, 0.10, 0, 3.6, 0.20, 3.6, white, 1, g=G)
    B(0, 0.22, 0, 3.0, 0.10, 3.0, cream, 1, g=G)
    # Montaña de brócoli gigante (tallos + copas verdes)
    florets = [
        (0.0, 0.55, 0.0, 1.15),
        (-0.85, 0.45, 0.42, 0.85),
        (0.82, 0.45, 0.38, 0.88),
        (-0.55, 0.48, -0.72, 0.82),
        (0.60, 0.46, -0.68, 0.84),
        (-0.35, 1.15, 0.22, 0.80),
        (0.38, 1.12, 0.18, 0.78),
        (0.0, 1.20, -0.35, 0.82),
        (0.0, 1.75, 0.0, 0.76),
    ]
    for fx, fy, fz, fs in florets:
        B(fx, fy - 0.18 * fs, fz, 0.36 * fs, 0.52 * fs, 0.36 * fs, "87c963", g=G)
        B(fx, fy + 0.22 * fs, fz, 0.92 * fs, 0.74 * fs, 0.92 * fs, broc_mid, 1, g=G)
        B(fx + 0.22 * fs, fy + 0.34 * fs, fz + 0.18 * fs, 0.55 * fs, 0.48 * fs, 0.55 * fs, broc_hi, 1, g=G)
        B(fx - 0.22 * fs, fy + 0.14 * fs, fz - 0.16 * fs, 0.52 * fs, 0.46 * fs, 0.52 * fs, broc_dark, 1, g=G)
    # Vapor sutil subiendo
    for j in range(4):
        u = (t * 0.7 + j * 0.25) % 1.0
        B(-0.4 + 0.28 * j, 2.2 + 1.1 * u, 0.15 * sin(t * 2 + j), 0.26 * (1 - 0.5 * u), 0.26 * (1 - 0.5 * u), 0.26 * (1 - 0.5 * u), cream, 1, g=G)


def spoon_prop(G):
    # Cuchara metálica de helado parada para referencia de escala
    B(0, 0.34, 0, 0.09, 0.68, 0.04, "d2dce8", g=G)
    B(0, 0.08, 0.03, 0.24, 0.28, 0.10, "e8f0fa", 1, g=G)
    B(0, 0.68, 0, 0.12, 0.10, 0.05, cherry, g=G)


def shrink_fx(x, y, z, start, dur=0.85):
    u = (t - start) / dur
    if 0.0 <= u <= 1.0:
        rad = 0.65 + 1.1 * sin(pi * u)
        for j in range(8):
            ang = j * pi / 4 + t * 6
            B(x + rad * cos(ang), y + 1.2 * (1 - u) + 0.3 * sin(j + t * 8), z + rad * sin(ang), 0.16, 0.16, 0.16, neon_gold, 1)
        B(x, y + 1.5 * (1 - u), z, 1.4 * (1 - u) + 0.2, 0.10, 1.4 * (1 - u) + 0.2, neon_cyan, 1)


def height_ruler(x, y, z, mark_h):
    # Regla vertical graduada de 0 a 4.4 unidades (0 a 200 cm)
    B(x, y + 2.3, z, 0.55, 4.6, 0.16, cream)
    B(x, y + 2.3, z - 0.06, 0.66, 4.72, 0.12, cherry)
    for i in range(10):
        yy = y + 0.25 + i * 0.44
        col = cherry if i % 2 == 0 else teal
        B(x - 0.08, yy, z + 0.09, 0.36 if i % 2 == 0 else 0.22, 0.07, 0.04, col)
    # Aguja luminosa que baja con la estatura
    B(x - 0.42, y + mark_h, z + 0.12, 0.55, 0.14, 0.14, neon_gold)
    B(x - 0.72, y + mark_h, z + 0.12, 0.18, 0.26, 0.16, red)


def shop_world(ruler_h=3.9, btn_press=0.0, show_copa_vitrina=True):
    # Cielo envolvente de atardecer
    B(0, 12, 0, 120, 90, 120, sky_col)

    # Piso de damero retro crema y menta
    for ix in range(-6, 7):
        for iz in range(-4, 6):
            col = cream if (ix + iz) % 2 == 0 else mint
            B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, col)

    # Pared trasera de la heladería con franjas pastel
    B(0, 3.8, -5.2, 22, 7.6, 0.4, "ffe3cf")
    B(0, 1.1, -4.95, 22, 2.2, 0.12, "ffd0b8")
    # Ventana grande hacia el atardecer
    B(-5.2, 4.0, -4.95, 4.6, 3.6, 0.18, "7cd9ff")
    for wx in [-7.4, -5.2, -3.0]:
        B(wx, 4.0, -4.85, 0.18, 3.7, 0.24, cream)
    B(-5.2, 5.8, -4.85, 4.7, 0.22, 0.24, cream)
    B(-5.2, 2.2, -4.85, 4.7, 0.22, 0.24, cream)

    # Toldo a rayas cereza y crema
    for i in range(-8, 9):
        B(i * 1.05, 6.1, -1.8, 1.02, 0.28, 3.2, cherry if i % 2 == 0 else cream, g=M(0, 0, 0, r=0.22))
    # Guirnalda de bombillas cálidas
    for i in range(-6, 7):
        bx = i * 1.35
        by = 5.35 - 0.18 * cos(i * 0.5)
        B(bx, by, -0.45, 0.22, 0.22, 0.22, glow, 1)

    # Letrero decorativo de helado en la pared trasera
    B(0.8, 5.3, -4.85, 5.4, 1.15, 0.22, plum)
    B(0.8, 5.3, -4.72, 5.1, 0.92, 0.12, neon_pink)
    cone_prop(M(-1.1, 4.85, -4.55, s=0.95), "42f5c5")
    cone_prop(M(2.7, 4.85, -4.55, s=0.95), "ffcf2e")

    # Mostrador principal en Z = -1.35
    B(0, 1.05, -1.45, 8.6, 2.10, 1.55, cream)
    B(0, 2.15, -1.40, 8.85, 0.18, 1.72, cherry)
    for i in range(-4, 5):
        B(i * 0.95, 1.05, -0.66, 0.42, 1.92, 0.08, teal if i % 2 == 0 else "ffd8b5")

    # Vitrina de sabores (izquierda del mostrador)
    B(-2.1, 2.68, -1.35, 3.4, 0.95, 1.25, "e3faff")
    for idx, scol in enumerate(["ff6e9c", "6ee0c8", "ffcf2e", "9466ff"]):
        B(-3.2 + idx * 0.72, 2.48, -1.35, 0.52, 0.36, 0.65, scol, 1)

    # Pedestal especial de la Copa Galaxia (centro-izquierda del mostrador)
    B(-0.55, 2.34, -1.25, 1.15, 0.22, 1.15, plum)
    if show_copa_vitrina:
        copa_galaxia(M(-0.55, 2.46, -1.25, s=0.68), spin=t * 0.9)

    # Caja registradora retro dorada con botón rojo grande (derecha del mostrador)
    B(1.85, 2.55, -1.25, 1.25, 0.68, 0.96, gold)
    B(1.85, 3.05, -1.45, 0.96, 0.42, 0.40, navy)
    B(1.85, 3.05, -1.23, 0.76, 0.24, 0.06, neon_cyan)
    # Botón rojo interactivo
    B(1.48, 2.94 - 0.11 * btn_press, -0.95, 0.34, 0.18, 0.34, red, 1)

    # Regla de altura junto al mostrador (visible al lado del cliente)
    height_ruler(2.45, 0.0, -0.25, ruler_h)

    # Mesas y sillas de bistró (izquierda: Don Tito; derecha: mesa del brócoli)
    # Silla de referencia cerca de BLUE en x = -2.4, z = 1.65
    B(-2.4, 0.92, 1.65, 1.05, 0.12, 1.05, white)
    B(-2.4, 1.52, 1.18, 1.05, 1.15, 0.12, teal)
    for lx in [-0.42, 0.42]:
        for lz in [-0.42, 0.42]:
            B(-2.4 + lx, 0.46, 1.65 + lz, 0.10, 0.92, 0.10, steel)

    # Mesa de Don Tito a la izquierda
    B(-4.8, 1.35, 2.2, 1.65, 0.12, 1.65, white, 1)
    B(-4.8, 0.68, 2.2, 0.22, 1.35, 0.22, steel)
    cone_prop(M(-4.35, 1.42, 2.1, s=0.65), "ffcf2e")

    # Mesa de al lado (DERECHA: la mesa del brócoli en x = 4.6, z = 1.7)
    B(4.6, 1.25, 1.7, 2.6, 0.16, 2.4, white)
    B(4.6, 1.12, 1.7, 2.68, 0.14, 2.48, broc_mid)
    for lx in [-1.05, 1.05]:
        for lz in [-0.95, 0.95]:
            B(4.6 + lx, 0.62, 1.7 + lz, 0.16, 1.25, 0.16, wood)
    broccoli_mountain(M(4.6, 1.33, 1.7, s=0.62))
    # Cartel verde sobre la mesa de brócoli
    B(4.6, 3.05, 0.65, 1.75, 0.68, 0.12, broc_dark)
    B(4.6, 3.05, 0.72, 1.55, 0.50, 0.06, cream)
    # Símbolo "+" y "10" estilizados en el cartel
    B(4.12, 3.05, 0.77, 0.28, 0.08, 0.04, broc_dark)
    B(4.12, 3.05, 0.77, 0.08, 0.28, 0.04, broc_dark)
    B(4.52, 3.05, 0.77, 0.08, 0.30, 0.04, broc_dark)
    B(4.85, 3.05, 0.77, 0.26, 0.30, 0.04, broc_dark)
    B(4.85, 3.05, 0.79, 0.12, 0.16, 0.04, cream)


def scene():
    # Cálculo de escala de Mateo y BLUE según el momento de la historia
    mateo_s = 1.38 - 0.66 * E(1.35, 2.55)
    blue_s = (
        1.0
        - 0.38 * E(22.15, 23.05)
        - 0.26 * E(25.15, 25.95)
        - 0.21 * E(28.25, 29.10)
    )

    if t < 4.05:
        # PLANO 1 (0-4.05 s): Gancho inmediato. Mateo gigante toca la caja y se encoge junto a la regla.
        btn = peak(1.20, 0.18)
        ruler_h = 3.95 - 1.90 * E(1.35, 2.55)
        shop_world(ruler_h=ruler_h, btn_press=btn)

        # Doña Clara detrás del mostrador presionando el botón y entregando el cono
        clara_arm = -1.25 * peak(1.20, 0.35) - 0.85 * E(2.65, 3.35)
        kid(M(0.85, 0.78, -2.55, s=1.02), 1, mood=0.85, arms=(clara_arm, -0.3), look=0.3)

        # Mateo (#23) frente a la regla, encogiéndose en vivo
        m_mood = 0.7 if t < 1.3 else (-0.85 if t < 2.65 else 0.9)
        kid(M(1.15, 0.0, 0.45, s=mateo_s, b=-0.22), 2, mood=m_mood, arms=(-0.6 * peak(1.9, 0.45), -0.9 * E(2.7, 3.3)), look=-0.2)
        if t > 2.55:
            cone_prop(M(0.88, 0.95, 0.72, s=0.95), "ff6e9c")
        shrink_fx(1.15, 0.0, 0.45, 1.32, 1.15)

        # BLUE y Sofi en la fila a la izquierda mirando impactados
        shock = E(1.35, 2.0)
        kid(M(-1.25, 0.0, 1.15, s=1.0, b=0.45), 0, mood=-0.85 * shock, arms=(-0.4 * shock, -0.4 * shock), look=0.8)
        kid(M(-2.65, 0.0, 1.75, s=0.98, b=0.45), 3, mood=-0.65 * shock, arms=(0.2, -0.5 * shock), look=0.7)
        kid(M(-4.8, 0.0, 0.95, s=0.98, b=0.4), 4, mood=0.35, look=0.6)

        cam((0.45 + 0.35 * E(0, 4.0), 2.55 - 0.25 * E(1.4, 3.2), 7.35 - 0.45 * E(0, 4.0)), (0.65, 1.95 - 0.30 * E(1.4, 3.2), 0.1), zoom=1.48)

    elif t < 7.90:
        # PLANO 2 (4.05-7.90 s): Mateo encogido sale feliz cargando un cono gigante junto a BLUE y Don Tito
        u = E(4.05, 7.85)
        shop_world(ruler_h=2.05)
        kid(M(0.85, 0.78, -2.55, s=1.02), 1, mood=0.75, look=-0.4)

        mx = 1.45 - 4.2 * u
        mz = 0.85 + 2.2 * u
        walk = 0.55 * sin(t * 10)
        kid(M(mx, 0.0, mz, s=0.72, b=-0.95), 2, mood=0.95, run=walk, arms=(-0.95, -0.95), look=0.2)
        cone_prop(M(mx - 0.52, 0.78, mz + 0.22, s=1.05, r=0.18), "ff6e9c")

        kid(M(-0.85, 0.0, 1.05, s=1.0, b=0.25 - 0.65 * u), 0, mood=-0.45 + 0.6 * u, look=-0.7 + 1.2 * u)
        kid(M(-2.35, 0.0, 1.45, s=0.98, b=0.35), 3, mood=-0.25, look=0.3 - 0.8 * u)
        kid(M(-4.8, 0.0, 0.95, s=0.98, b=0.55), 4, mood=-0.55, arms=(-0.7, 0.1), look=0.8)

        cam((mx + 2.1, 2.05, mz + 4.5), (mx - 0.2, 1.25, mz - 0.3), zoom=1.65)

    elif t < 11.80:
        # PLANO 3 (7.90-11.80 s): Plano limpio y épico de la Copa Galaxia de 5 bolas girando sobre su pedestal
        u = E(7.90, 11.6)
        shop_world(ruler_h=2.05, show_copa_vitrina=True)
        kid(M(1.55, 0.78, -2.55, s=1.02), 1, mood=0.6, look=-0.6)
        kid(M(-2.15, 0.0, 0.75, s=1.0, b=0.85), 0, mood=0.95, arms=(-1.1, -1.1), tilt=0.22)

        cam((-0.55 + 0.95 * sin(u * 1.6), 3.72 + 0.18 * u, 1.65 - 0.55 * u), (-0.55, 3.25, -1.25), zoom=1.88)

    elif t < 15.75:
        # PLANO 4 (11.80-15.75 s): Sofi advierte a BLUE (dos rostros claros en 3/4, sin solapamiento)
        shop_world(ruler_h=2.05)
        kid(M(1.25, 0.78, -2.55, s=1.02), 1, mood=0.5, look=-0.5)

        sofi_speaks = 12.88 <= t <= 15.55
        wag = -1.35 + 0.25 * sin(t * 14) if sofi_speaks else -0.4
        kid(
            M(-1.25, 0.0, 1.25, s=0.98, b=0.35), 3,
            mood=-0.55, arms=(0.15, wag), voice=sofi_speaks, look=0.75, tilt=-0.05
        )
        kid(
            M(0.55, 0.0, 1.15, s=1.0, b=-0.35), 0,
            mood=0.72, arms=(0.1, -0.35), voice=False, look=-0.65 + 0.25 * sin(t * 2), tilt=0.05
        )

        cam((-0.35, 2.25, 5.75 - 0.35 * E(12.8, 14.5)), (-0.35, 1.98, 1.15), zoom=1.68)

    elif t < 19.75:
        # PLANO 5 (15.75-19.75 s): BLUE se para de puntitas y grita "¡Una Copa Galaxia!" (18.28-19.60 s)
        shop_world(ruler_h=2.95)
        tiptoe = 0.24 * E(16.0, 16.95)
        blue_speaks = 18.28 <= t <= 19.60

        kid(M(1.15, 0.78, -2.55, s=1.02, b=-0.3), 1, mood=0.8, look=-0.3)
        kid(
            M(-0.15, tiptoe, 0.35, s=1.0, b=0.22), 0,
            mood=0.88 if not blue_speaks else 0.65,
            arms=(-1.45 * E(17.5, 18.4), -1.85 * E(16.2, 18.3)),
            voice=blue_speaks, look=0.2, tilt=0.14
        )
        kid(M(-1.95, 0.0, 1.35, s=0.98, b=0.45), 3, mood=-0.78, arms=(-1.5, -1.5), look=0.6)

        cam((-0.45, 1.68 + 0.32 * E(16.0, 18.5), 4.35 - 0.35 * E(18.0, 19.5)), (-0.15, 2.15 + tiptoe, 0.2), zoom=1.74)

    elif t < 21.70:
        # PLANO 6 (19.75-21.70 s): Doña Clara sonríe pícara y aprieta el botón rojo
        press = E(20.62, 20.95) * (1 - 0.4 * E(21.2, 21.6))
        shop_world(ruler_h=2.95, btn_press=press)

        kid(
            M(0.95, 0.78, -2.45, s=1.02, b=0.12), 1,
            mood=0.95, arms=(-0.2, -1.45 * E(20.4, 20.95)), look=0.25, tilt=-0.05
        )
        if press > 0.35:
            B(1.48, 3.02, -0.95, 0.65 * press, 0.65 * press, 0.65 * press, neon_gold, 1)

        cam((1.15, 3.55, 2.15 - 0.45 * E(20.4, 21.4)), (1.18, 2.95, -1.55), zoom=1.82)

    elif t < 24.80:
        # PLANO 7 (21.70-24.80 s): Primer cobro — BLUE ya no alcanza el mostrador
        ruler_h = 2.95 - 1.15 * E(22.15, 23.05)
        shop_world(ruler_h=ruler_h)
        kid(M(1.05, 0.78, -2.45, s=1.02), 1, mood=0.8, look=-0.2)

        hop = 0.22 * abs(sin(t * 7)) * E(23.1, 23.5)
        kid(
            M(0.45, hop, 0.38, s=blue_s, b=0.12), 0,
            mood=-0.75, arms=(-2.1 * E(22.9, 23.4), -2.1 * E(22.9, 23.4)),
            look=0.2, tilt=0.18, sweat=True
        )
        shrink_fx(0.45, 0.0, 0.38, 22.10, 0.95)
        kid(M(-1.75, 0.0, 1.25, s=0.98, b=0.55), 3, mood=-0.75, arms=(-1.2, -1.2), look=0.7)

        cam((0.65, 2.05 - 0.35 * E(22.2, 23.6), 4.85), (0.65, 1.55 - 0.35 * E(22.2, 23.6), 0.1), zoom=1.68)

    elif t < 27.55:
        # PLANO 8 (24.80-27.55 s): Segundo cobro — BLUE queda a la altura de una silla
        ruler_h = 1.80 - 0.85 * E(25.15, 25.95)
        shop_world(ruler_h=ruler_h)
        kid(M(1.05, 0.78, -2.45, s=1.02), 1, mood=0.85, look=-0.4)

        kid(
            M(-1.25, 0.0, 1.65, s=blue_s, b=-0.15), 0,
            mood=-0.85, arms=(-0.9, -0.9), look=-0.5, tilt=0.12, sweat=True
        )
        shrink_fx(-1.25, 0.0, 1.65, 25.10, 0.90)
        kid(M(-0.15, 0.0, 1.95, s=0.98, b=-0.85), 3, mood=-0.85, arms=(-1.1, -1.1), look=-0.6, tilt=-0.25)
        kid(M(-4.8, 0.0, 0.95, s=0.98, b=0.65), 4, mood=-0.7, arms=(-1.3, -0.5), look=0.7)

        cam((-1.55, 1.25 - 0.25 * E(25.2, 26.5), 4.85), (-1.65, 0.95 - 0.2 * E(25.2, 26.5), 1.65), zoom=1.80)

    elif t < 30.90:
        # PLANO 9 (27.55-30.90 s): Tercer cobro — BLUE termina del tamaño exacto de una cuchara
        ruler_h = 0.95 - 0.55 * E(28.25, 29.10)
        shop_world(ruler_h=ruler_h)
        kid(M(1.05, 0.78, -2.45, s=1.02), 1, mood=0.8)

        spoon_prop(M(0.42, 0.0, 2.25, s=0.64, b=-0.25))
        kid(
            M(-0.08, 0.0, 2.25, s=blue_s, b=0.22), 0,
            mood=-0.92, arms=(-0.7, -0.7), look=0.75, tilt=0.1, sweat=True
        )
        shrink_fx(-0.08, 0.0, 2.25, 28.20, 0.90)

        cam((0.18, 0.62 - 0.22 * E(28.3, 29.5), 4.45 - 0.95 * E(28.3, 29.5)), (0.17, 0.30, 2.25), zoom=1.78)

    elif t < 34.00:
        # PLANO 10 (30.90-34.00 s): La Copa Galaxia baja frente a BLUE como un edificio entero
        shop_world(ruler_h=0.40, show_copa_vitrina=False)
        drop = 1.0 - E(31.05, 31.65)
        copa_y = 2.8 * drop
        shake = 0.06 * sin(t * 55) * peak(31.68, 0.14)

        copa_galaxia(M(0.15, copa_y, 0.85, s=1.35), spin=0.2 * t)
        spoon_prop(M(1.45, 0.0, 2.15, s=0.62))
        kid(
            M(0.15, 0.0, 2.55, s=0.15, b=pi), 0,
            mood=-0.85, arms=(-1.6, -1.6), tilt=0.35
        )
        kid(M(-2.35, 0.0, 1.95, s=0.98, b=0.7), 3, mood=-0.6, look=0.6)

        u = E(31.7, 33.7)
        cam((0.35 + shake, 0.34 + 0.15 * u + shake, 3.65), (0.15, 0.55 + 2.15 * u, 1.05), zoom=1.65)

    elif t < 37.80:
        # PLANO 11 (34.00-37.80 s): BLUE diminuto grita desde el piso (diálogo visible 35.50-37.68 s)
        shop_world(ruler_h=0.40, show_copa_vitrina=False)
        copa_galaxia(M(0.15, 0.0, 0.65, s=1.35), spin=0.2 * t)
        spoon_prop(M(0.85, 0.0, 2.25, s=0.62))

        blue_speaks = 35.50 <= t <= 37.68
        wave = -2.2 + 0.35 * sin(t * 16) if blue_speaks else -1.4
        kid(
            M(0.15, 0.0, 2.35, s=0.15, b=0.08), 0,
            mood=-0.88, arms=(wave, -wave - 3.6 if blue_speaks else -1.4),
            voice=blue_speaks, look=0.0, tilt=0.30, sweat=True
        )

        cam((0.22, 0.52, 3.22 - 0.18 * E(35.5, 37.0)), (0.15, 0.24, 2.35), zoom=2.15)

    elif t < 40.90:
        # PLANO 12 (37.80-40.90 s): Doña Clara despejada de la caja señala la mesa de al lado ("Fácil.")
        shop_world(ruler_h=0.40, show_copa_vitrina=False)
        clara_speaks = 39.78 <= t <= 40.42
        point = -1.45 * E(38.1, 38.9)
        kid(
            M(0.35, 0.78, -2.35, s=1.02, b=0.28), 1,
            mood=0.95, arms=(point, -0.35), voice=clara_speaks, look=0.65, tilt=-0.08
        )
        cam((0.25 + 0.35 * E(38.0, 40.5), 3.65, 2.05), (0.45 + 0.35 * E(38.0, 40.5), 3.05, -2.25), zoom=1.82)

    else:
        # PLANO 13 (40.90-46.00 s): Revelación de la montaña de brócoli y remate final con rostro de terror de BLUE
        shop_world(ruler_h=0.40, show_copa_vitrina=False)
        copa_galaxia(M(0.15, 0.0, 0.65, s=1.35), spin=0.2 * t)
        kid(M(0.55, 0.78, -2.35, s=1.02, b=0.45), 1, mood=0.95, look=0.5)

        # BLUE diminuto en el borde frontal de la mesa, mirando en 3/4 hacia cámara/brócoli con horror absoluto
        kid(
            M(3.82, 1.33, 2.55, s=0.18, b=-0.42), 0,
            mood=-0.98, arms=(-1.65, -1.65), look=0.85, tilt=0.22, sweat=True
        )
        # Sofi atrás a la izquierda muriéndose de risa
        laugh_hop = 0.14 * abs(sin(t * 11))
        kid(
            M(2.65, laugh_hop, 1.25, s=0.98, b=0.55), 3,
            mood=1.0, arms=(-0.85, -0.85), look=0.6, tilt=-0.06 + 0.08 * sin(t * 11)
        )

        if t < 43.25:
            # Revelación de la mesa de brócoli gigante + cartel +10
            u = E(40.90, 43.15)
            cam((4.65 - 0.45 * u, 2.65 - 0.35 * u, 5.45 - 0.55 * u), (4.55, 2.15, 1.55), zoom=1.72)
        else:
            # Remate cómico: cara de terror de BLUE diminuto en primer término, montaña colosal de brócoli detrás y Sofi riéndose
            u = E(43.25, 45.6)
            cam((3.62 - 0.10 * u, 1.82 + 0.06 * u, 3.85 - 0.32 * u), (4.15, 1.82, 1.85), zoom=1.80)


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
    )


SECONDS = 46
FPS = 30

subs = """0.00 En esta heladería
0.94 no pagas con dinero,
2.17 pagas con tu
3.16 ESTATURA.
4.08 Un tipo de dos metros
5.11 pidió un cono simple...
6.32 y salió midiendo UNO.
7.99 Pero yo solo
8.63 tenía ojos para
9.53 la COPA GALAXIA,
10.45 de cinco bolas.
11.87 Mi amiga me dijo:
12.89 ¡Ni se te ocurra,
14.28 no te va a alcanzar!
15.82 Me paré de puntitas
17.04 y le grité a la dueña:
18.31 ¡Una COPA GALAXIA!
19.82 Ella sonrió
20.62 y apretó el BOTÓN.
21.76 Con el primer cobro,
23.01 ya no alcanzaba
23.84 el mostrador.
24.86 Con el segundo,
25.83 quedé a la altura
26.69 de una SILLA.
27.61 Y con el tercero...
28.90 terminé del tamaño
29.93 de una CUCHARA.
30.98 Cuando bajó mi copa,
32.15 parecía un EDIFICIO
33.31 entero.
34.08 Le grité desde el piso:
35.53 ¡Oiga! ¿Cómo recupero
36.99 mi ALTURA?!
37.88 Y ella señaló
38.73 la mesa de al lado:
39.80 Fácil.
40.53 Cada plato de
41.24 BRÓCOLI
41.83 te devuelve
42.54 DIEZ CENTÍMETROS.
44.45"""

destacados = {
    "ESTATURA.",
    "y salió midiendo UNO.",
    "la COPA GALAXIA,",
    "¡Una COPA GALAXIA!",
    "y apretó el BOTÓN.",
    "de una SILLA.",
    "de una CUCHARA.",
    "parecía un EDIFICIO",
    "mi ALTURA?!",
    "BRÓCOLI",
    "DIEZ CENTÍMETROS.",
}


def render(T):
    global objs, t
    t = T
    objs = [[], []]
    scene()
    im = draw()

    # Destellos breves en cada cobro de estatura y transición clave
    for v in [1.35, 22.15, 25.15, 28.25, 31.65]:
        if abs(v - t) < 0.11:
            im = Image.blend(
                im, Image.new("RGB", (W, H), "#fff0be"), 0.65 * (1 - abs(v - t) / 0.11)
            )

    start, text = next(
        (float(line.split()[0]), line.partition(" ")[2])
        for line in reversed(subs.splitlines())
        if float(line.split()[0]) <= t
    )
    if text and "clean" not in sys.argv:
        pen = ImageDraw.Draw(im)
        hi = text in destacados
        pop = 1 + 0.08 * peak(start + 0.04, 0.05)
        y_base = 0.745 if (27.55 <= t <= 37.80 or t >= 43.25) else 0.695
        for j, row in enumerate(text.split("|")):
            size = int((0.088 if hi else 0.076) * W * pop)
            f0 = font(size)
            face_font = font(int(size * min(1.0, 0.82 * W / max(1, f0.getlength(row)))))
            for offset in [0.0035, 0.0]:
                pen.text(
                    (W * 0.49, H * (y_base + 0.055 * j + offset)),
                    row,
                    font=face_font,
                    anchor="mm",
                    fill="#211229" if offset else ("#ffda23" if hi else "white"),
                    stroke_width=round(0.0064 * W),
                    stroke_fill="#22152f",
                )
    return im


if __name__ == "__main__":
    if "check" in sys.argv:
        sheet = Image.new("RGB", (1080, 1920))
        times = [
            0.25, 1.35, 2.15, 3.25, 4.85, 6.85,
            8.40, 10.20, 12.40, 13.60, 15.00, 16.60,
            18.60, 19.35, 20.80, 22.45, 23.85, 25.45,
            26.85, 28.55, 30.25, 31.65, 32.85, 33.75,
            35.85, 37.15, 38.65, 40.05, 41.35, 42.35,
            43.45, 44.10, 44.65, 45.10, 45.55, 45.90,
        ]
        for i, moment in enumerate(times):
            sheet.paste(render(moment).resize((180, 320)), ((i % 6) * 180, (i // 6) * 320))
        sheet.save("clean.jpg" if "clean" in sys.argv else "check.jpg", quality=95)
    else:
        for i in range(SECONDS * FPS):
            sys.stdout.buffer.write(render(i / FPS).tobytes())
