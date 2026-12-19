import moderngl as m, numpy as np, sys, random
from PIL import Image, ImageDraw, ImageFont
from math import *

W, H = (360, 640) if "check" in sys.argv else (1080, 1920)
c = m.create_standalone_context(backend="egl")
f = c.simple_framebuffer((W, H))
f.use()
c.enable(m.DEPTH_TEST)
c.enable(m.DEPTH_TEST)
frag = """#version 330
in vec3 n,w,C;uniform vec3 eye;uniform float night,time,sunset,deep;out vec4 o;
void main(){
vec3 V=normalize(eye-w),N=normalize(n);
vec3 L=normalize(vec3(-.58,.86,.43));
vec2 uv=gl_FragCoord.xy/vec2(SIZE);
vec3 sky=mix(vec3(1,.94,.77),vec3(.04,.62,.99),smoothstep(-.08,.42,-V.y));
sky=mix(sky,mix(vec3(1.,.61,.25),vec3(.63,.25,.57),smoothstep(.02,.55,-V.y)),sunset);
sky=mix(sky,mix(vec3(.18,.33,.62),vec3(.021,.018,.16),smoothstep(-.1,.35,-V.y)),night);
float dist=length(eye-w);
vec3 rgb;
if(C.r<-.5){
float s=length(V+normalize(vec3(.105,.20,-1.)));
rgb=sky+vec3(1.,.89,.58)*(.31*exp(-6.*s)+.91*(1.-smoothstep(.066,.07,s)));
if(deep>.5)rgb=mix(vec3(.01,.04,.24),vec3(.05,.84,.94),uv.y);
}else if(C.b<-.5){
vec2 u=w.xz;
float a=sin(.95*u.y+1.9*time+1.17*sin(.89*u.x+time));
float h=sin(4.1*u.y+sin(u.x*2.-time)+a*3.+time*2.1);
float j=cos(7.*u.y+sin(3.*u.x+time)*2.+h+time);
float d=a+.31*h+.16*j;
float glint=smoothstep(1.05,1.32,d);
float fr=pow(1.-abs(V.y),4.);
rgb=mix(vec3(.015,.82,.78),vec3(.016,.35,.73),smoothstep(2.,29.,dist)+.09*d);
rgb+=vec3(.015,.058,.06)*d+vec3(.42,.59,.54)*glint;
rgb=mix(rgb,vec3(.04,.17,.36)+vec3(.01,.09,.17)*d+glint*vec3(.05,.27,.42),night);
rgb=mix(rgb,vec3(.73,.29,.47)+.1*d+.36*glint,sunset*.81);
rgb=mix(rgb,sky,.55*fr)+vec3(1.,.88,.58)*glint*exp(-6.*abs(V.x+.105));
}else{
float l=max(0.,dot(N,L));
float rim=pow(1.-max(dot(N,V),0.),3.);
rgb=C*(vec3(.66,.64,.74)+vec3(.48,.46,.34)*l+.11*N.y)+vec3(.18,.136,.06)*rim;
rgb=mix(rgb,rgb*vec3(.72,.81,1.08)+vec3(.06,.19,.32)*max(0.,-N.z+N.y*.6),night);
rgb+=sunset*vec3(.19,.05,.005)*(l+rim);
if(C.g<0.)rgb=abs(C);
rgb=mix(rgb,sky,smoothstep(10.,75.,dist)*.75);
if(deep>.5)rgb=mix(rgb*vec3(.74,1.,1.09),vec3(.0,.55,.73),.41*smoothstep(4.,34.,dist));
}
if(deep>.5){
float ray=uv.x-.29*uv.y;
rgb+=vec3(.22,.84,1.)*.18*uv.y*pow(.5+.5*sin(44.*ray+sin(17.*ray+time)),3.);
}
rgb*=1.-.46*dot(uv-.5,uv-.5);
o=vec4(rgb,1);}""".replace("SIZE", f"{W}.,{H}.")
vert = """#version 330
in vec3 pos,nor,col;in mat4 model; uniform mat4 vp;out vec3 n,w,C;
void main(){w=(model*vec4(pos,1)).xyz;gl_Position=vp*vec4(w,1);
n=mat3(normalize(model[0].xyz),normalize(model[1].xyz),normalize(model[2].xyz))*nor;C=col;}
"""
p = c.program(vertex_shader=vert, fragment_shader=frag)
land = c.program(
    vertex_shader=vert.replace("in mat4", "uniform mat4")
    .replace("gl_Position=", "w.x+=max(0.,pos.y-.6)*wind;gl_Position=")
    .replace("in vec3 pos", "uniform float wind;in vec3 pos"),
    fragment_shader=frag,
)
palm = c.vertex_array(
    land, [(c.buffer(np.load("palmas.npy")), "3f 3f 3f", "pos", "nor", "col")]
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


B = box
glow = (1, -0.96, 0.77)
navy = "141737"
aqua = "52fff4"
orange = "ff531b"


def rod(g, start, end, w, k):
    v = np.subtract(end, start)
    center = np.add(start, end) * 0.5
    A = M(*center)
    A[:3, 1] = unit(v)
    A[:3, 0] = unit(np.cross(v, [0, 0, 1] if abs(unit(v)[2]) < 0.94 else [1, 0, 0]))
    A[:3, 2] = np.cross(A[:3, 0], A[:3, 1])
    B(0, 0, 0, w, np.linalg.norm(v), w, k, g=g @ A)


demo = "gestos" in sys.argv
if demo:
    import gestos


def actor(G, girl=False, sad=0, look=0, shut=False, row=0, point=False):
    def B(*args):
        box(*args, g=G)

    shirt = orange if girl else gold
    skin = "ce7045" if girl else "ffab71"
    B(0, 1.37, 0, 1, 0.95, 0.62, shirt)
    B(0, 1.06, 0, 1.01, 0.085, 0.63, navy if girl else white)
    B(0, 1.84, 0, 1.12, 0.18, 0.74, aqua if girl else red)
    if girl:
        for i in [-1, 1]:
            B(0.29 * i, 1.43, 0.33, 0.29, 0.55, 0.09, "ffb82a")
        B(0, 1.36, 0.4, 1.01, 0.11, 0.05, navy)
    else:
        B(0, 1.46, 0.32, 0.17, 0.36, 0.03, black)
        B(-0.09, 1.6, 0.32, 0.15, 0.1, 0.04, black)
    for i in [-1, 1]:
        B(i * 0.239, 0.55, 0, 0.45, 0.74, 0.47, steel)
        B(i * 0.239, 0.15, 0.08, 0.45, 0.30, 0.65, white)
        B(i * 0.239, 0.081, 0.09, 0.46, 0.085, 0.66, shirt)
        start = np.array([i * 0.62, 1.61, 0])
        if (
            row
            and not (point and girl)
            and ((girl and i == 1) or (not girl and i == -1))
        ):
            phase = t * 6.15
            hand = np.array(
                [i * 0.92, 1.24 + 0.19 * cos(phase), 0.48 + 0.33 * sin(phase)]
            )
            end = hand + [i * 2.35, -1.77 + 0.47 * cos(phase), 0.65 * sin(phase)]
            rod(G, hand, end, 0.109, "7e3924")
            rod(G, end - 0.19 * (end - hand), end, 0.286, "ff8f20")
        elif point and i == 1:
            hand = np.array([1.06, 2.49, 0.54])
        else:
            hand = np.array([i * 0.68, 0.98, 0.29])
        mid = (start + hand) * 0.5 + [0.065 * i, -0.09, -0.12]
        rod(G, start, mid, 0.33, shirt)
        rod(G, mid, hand, 0.28, skin)
        B(*mid, 0.28, 0.28, 0.28, skin, 1)
        B(*hand, 0.32, 0.31, 0.34, skin)
        for j in [-1, 0, 1]:
            B(
                hand[0] + j * 0.095,
                hand[1] - 0.045,
                hand[2] + 0.17,
                0.086,
                0.177,
                0.085,
                skin,
            )
        if point and i == 1:
            B(hand[0], hand[1] + 0.24, hand[2], 0.115, 0.27, 0.13, skin)
    G = G @ M(
        0,
        2.43,
        0,
        r=look + 0.033 * sin(t * 5),
        b=0.08 * sin(t * 3),
        a=0.07 * sin(t * 2),
    )
    if demo:
        r, b, a = gestos.pose(t, girl, E)
        G = G @ M(r=r, b=b, a=a)
    B(0, 0, 0, 1.42, 1.24, 1.22, skin)
    B(0, 0.55, 0, 1.55, 0.38, 1.34, black)
    for i in range(5):
        B((i - 2) * 0.31, 0.4 + 0.09 * sin(i * 4), 0.6, 0.32, 0.28, 0.22, black)
    if girl:
        for i in [-1, 1]:
            for j in range(5):
                B(
                    i * (0.818 + 0.048 * sin(t * 4 + j)),
                    0.22 - j * 0.205,
                    -0.29,
                    0.29,
                    0.268,
                    0.49,
                    "46182c" if j % 2 else "622434",
                )
            B(i * 0.86, 0.5, -0.18, 0.59, 0.2, 0.7, pink)
        B(0, 0.69, 0, 1.54, 0.18, 1.37, pink)
    else:
        B(0, 0.82, 0, 1.58, 0.37, 1.41, red)
        B(-0.14, 0.68, -0.26, 1.85, 0.13, 1.87, red)
        B(0, 0.84, 0.72, 0.4, 0.17, 0.035, white)
    if demo:
        gestos.face(t, girl, G, B, box, M, E)
        return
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
                a=i * ((-0.08 if girl else 0.22) - sad * 0.32),
            ),
        )
        B(i * 0.53, -0.265, 0.616, 0.2, 0.065, 0.02, "f56b57")
    B(0, -0.365, 0.62, 0.48 - sad * 0.2, 0.18 - sad * 0.07, 0.06, black, 1)
    if sad < 0.5:
        B(0, -0.335, 0.651, 0.38, 0.064, 0.012, white)


def draw():
    for (buf, vao), rows in zip(meshes, objs):
        for rr in rows:
            assert len(rr) == 19, (t, rr)
        if rows:
            buf.write(np.asarray(rows, "f"))
            vao.render(instances=len(rows))
    im = np.frombuffer(f.read(components=3), np.uint8).reshape(H, W, 3)[::-1].copy()
    return im


B = box
cream = "fff1ce"


def coast(x, z, size=6, y=0):
    global island
    island = M(x, y, z, size, b=-1.23)
    for j in range(30):
        a = j * 2.4
        h = (t + j * 0.24) % 1
        B(
            x + size * 1.59 * sin(a),
            y + 0.025 + 0.18 * sin(a * 7 + t * 3),
            z + size * 1.39 * cos(a),
            1.9,
            0.21,
            0.84,
            "b9ffff",
            1,
        )


def spray(x, y, z, s=1):
    for i in range(24):
        v = (t * 1.58 + i * 0.237) % 1
        B(
            x + sin(i * 18) * v * s,
            y + 4 * v * (1 - v) * s * (0.4 + 0.56 * cos(i * 6.55)),
            z + v * s * cos(9 * i),
            0.12 * s,
            0.19 * s,
            0.115 * s,
            "e1ffff",
            1,
        )


def boat(G, row=False, point=False, sad=1):
    def A(*args):
        B(*args, g=G)

    for j in range(11):
        A(0, 0.25, (j - 5) * 0.38, 4.25, 0.22, 0.373, "be6234" if j % 2 else "ce7038")
    for i in (-1, 1):
        for h, k in [
            (-0.10, "9b2628"),
            (0.24, red),
            (0.57, "ff7039"),
            (0.79, "ffe1a1"),
        ]:
            A(i * 2.15, h, 0, 0.19, 0.33, 4.4, k)
            A(0, h, 2.12 * i, 4.22, 0.33, 0.17, k)
        A(i * 2.17, 0.8, 0, 0.245, 0.155, 4.46, cream)
        A(i * 1.47, 0.27, 2.23, 0.149, 0.98, 0.14, cream)
    for j in [-1, 1]:
        actor(
            G @ M(j * 1.012, 0.36, 0),
            j == 1,
            sad=sad,
            look=0.18 if 11 < t < 13 else 0,
            row=row,
            point=point and j == 1,
            shut=12.42 < t < 12.77,
        )
    if row:
        for i in [-1, 1]:
            spray(i * 4.12, 0.02, 1.25 * sin(t * 6.15), 0.92)
            for j in range(12):
                v = (j + t * 5) % 12
                B(
                    i * (2 + 0.25 * v),
                    0.04,
                    -v,
                    0.26 + 0.32 * sin(j) ** 2,
                    0.13,
                    1.42,
                    "b7ffff",
                    1,
                )


def buoy(z):
    G = M(3.02, 0.16 * sin(t * 4), z, a=0.13 * sin(t * 4))
    for y, w, h, k in [
        (0, 1.24, 0.91, red),
        (0.3, 1.13, 0.19, white),
        (0.84, 0.28, 1.38, red),
        (1.56, 0.59, 0.44, glow),
    ]:
        B(0, y, 0, w, h, w, k, 1 if w > 1 else 0, g=G)


def turtle(G, adult=False, blink=1):
    def S(*args):
        B(*args, 1, g=G)

    green = "20b68b" if adult else "74d954"
    S(0, 0.02, 0, 3, 1.21, 3.6, "ffce68")
    S(0, 0.23, -0.02, 3.12, 1.32, 3.67, "126458")
    for i in range(10):
        a = i * pi / 5
        S(
            1.15 * sin(a),
            0.54,
            1.36 * cos(a),
            0.74,
            0.47,
            0.82,
            "199369" if i % 2 else "44bf72",
        )
    S(0, 0.71, 0, 1.85, 0.46, 2.13, "3acc85")
    for i in [-1, 1]:
        for j in [-1, 1]:
            L = G @ M(
                i * 0.99,
                0.01,
                j * 0.86,
                b=-i * j * 0.49,
                a=i * (0.45 * sin(3 * t + j) - 0.24),
            )
            B(0.86 * i, 0, 0, 2.43 if j == 1 else 1.68, 0.27, 0.72, green, 1, L)
    S(0, 0.11, 1.67, 1.31, 0.85, 1.6, green)
    S(0, 0.37, 2.31, 1.86, 1.51, 1.68, green)
    S(0, 0.063, 2.515, 1.644, 0.899, 1.37, "ffe491")
    for i in [-1, 1]:
        S(i * 0.46, 0.55, 2.96, 0.61, 0.603 * blink + 0.034, 0.264, navy)
        if blink > 0.16:
            S(i * 0.46, 0.54, 3.026, 0.465, 0.532 * blink, 0.189, "ffb51b")
            S(i * 0.46, 0.55, 3.08, 0.366, 0.446 * blink, 0.135, black)
            S(i * 0.46 - 0.056, 0.635, 3.146, 0.109, 0.112 * blink, 0.042, white)
            S(i * 0.46 + 0.063, 0.47, 3.146, 0.051, 0.052 * blink, 0.03, white)
        S(i * 0.58, 0.29, 2.975, 0.226, 0.069, 0.072, "ff9770")
        S(i * 0.111, 0.34, 3.114, 0.059, 0.046, 0.06, "254546")
    for j in range(-5, 6):
        S(
            0.057 * j,
            0.138 + 0.0037 * j * j,
            3.196 - 0.004 * j * j,
            0.074,
            0.031,
            0.033,
            navy,
        )


def under():
    for i in range(52):
        h = (i + t * 0.51) % 6
        B(sin(23 * i) * 15, h * 3 - 8, cos(7 * i) * 7, 0.086, 0.116, 0.086, "8bfaff", 1)
    for j in range(14):
        x = (t * 2 + 2 * j) % 40 - 20
        y = sin(j * 7) * 3 - 4
        B(x, y, -4, 1, 0.36, 0.23, gold if j % 2 else pink, 1)
        B(x - 0.48, y, -4, 0.24, 0.46, 0.1, orange)


def pack(y):
    G = M(0, y, 0, a=0.12 * sin(26 * t) if t < 33 else -0.24 * E(33, 34))
    for x, h, z, w, d, l, k in [
        (0, 0, 0, 2, 1.53, 1.46, "3865fc"),
        (0, -0.24, 0.76, 1.41, 0.67, 0.22, "1444b2"),
        (0, 0.07, 0.884, 1.46, 0.09, 0.046, gold),
        (0, 0.38, 0.744, 0.52, 0.29, 0.041, cream),
        (0, 0.82, 0, 0.63, 0.28, 0.25, navy),
    ]:
        B(x, h, z, w, d, l, k, g=G)


def chain(d):
    for i in range(23):
        if d - i * 0.25 > 0:
            B(0, 3.4 - i * 0.25, 0, 0.11 if i % 2 else 0.21, 0.32, 0.133, "8799af")
    G = M(0, 3.38 - d, 0, a=0.14 * sin(4 * t))
    B(0, -0.68, 0, 0.192, 1.55, 0.18, steel, g=G)
    B(0, -0.28, 0, 1.012, 0.159, 0.21, steel, g=G)
    for i in [-1, 1]:
        rod(G, [0, -1.43, 0], [i * 0.81, -1, 0], 0.19, steel)
        B(i * 0.78, -0.91, 0, 0.27, 0.29, 0.29, "577097", g=G)


def port():
    for i in [-1, 1]:
        for j in range(7):
            x = i * (6 + j * 2.57)
            B(x, 1.48, -6, 2.54, 3 + j % 2, 3, [pink, orange, cream, aqua][j % 4])
            B(x, 3.22 + j % 2 * 0.54, -6, 2.63, 0.48, 3.43, red)
            for l in [-1, 1]:
                B(x + l * 0.59, 1.76, -4.46, 0.69, 1.1, 0.12, glow)
        for j in range(9):
            B(i * 4.6, 0.12, j * 2 - 4, 0.47, 2.46, 0.47, "713530")
            B(i * 4.6, 1.37, j * 2 - 4, 0.51, 0.32, 0.51, cream)
        B(i * 6.31, 0.63, 4, 4, 0.48, 18, "b85c39")
    for j in range(6):
        B(
            5.51,
            0.81 + j * 1.075,
            -2,
            2.29 - 0.144 * j,
            1.08,
            2.29 - 0.144 * j,
            red if j % 2 else white,
        )
    B(5.51, 7.14, -2, 1.38, 1, 1.39, glow)
    B(5.51, 7.9, -2, 1.89, 0.51, 1.93, red)


def scene():
    global island
    island = None
    night = E(15.8, 18.74) * (1 - E(42.55, 45))
    sunset = max(E(5, 7) * (1 - E(9, 11)), E(51.6, 53.5))
    deep = (
        19.59 < t < 20.79 or 39.09 < t < 40.94 or 43.12 < t < 46.97 or 49.97 < t < 51.83
    )
    for prog in [p, land]:
        for k, v in zip(
            ["night", "time", "sunset", "deep"], [night, t, sunset, float(deep)]
        ):
            prog[k].value = v
    B(0, 0, 0, 360, 360, 360, (-1.0, 0.0, 0.0))
    if not deep:
        B(0, -0.54, 0, 300, 1, 300, (0.0, 0.0, -1.0))
        for i in range(20):
            x = sin(3.7 * i) * 46
            y = 4 + sin(i) * 4 + 4
            B(x, y, -41, 8 + 4 * sin(i), 1 + cos(i * 7), 3, "fff6e8", 1)
        if night > 0.6:
            for i in range(90):
                B(46 * sin(18 * i), 13 + 12 * sin(i), -33, 0.137, 0.137, 0.14, glow)
    else:
        under()
    G = M(0, 0.075 * sin(3 * t), 0, a=0.036 * sin(t * 4), r=0.023 * cos(t * 4))
    if t < 3.24:
        z = -30 + 17 * E(0.16, 3.13)
        coast(0, z)
        boat(G, True, t < 1.13)
        buoy(4 - 5 * t)
        if t < 1.13:
            cam(
                (0.54 * sin(4 * t), 4.79, 6.9 - 1.41 * t),
                (0, 3.19, 0),
                1.44,
                0.064 * cos(5 * t),
            )
        else:
            cam(
                (1.4 * sin(t * 2), 8.71, 10.96 - 2.7 * E(2.35, 3.24)),
                (0, 2.35, -3.3),
                1.49,
                0.061 * sin(t * 5),
            )
        for i in [-1, 1]:
            spray(i * 2.12, 0.15, 1.98, 1.22)
        if t > 2.73:
            spray(0, 0.36, 4, 3)
    elif t < 6.52:
        boat(G, True)
        coast(0, -15 - 12 * (t - 3))
        v = (t - 3.24) * 0.71
        cam(
            (sin(v) * 13, 6 + 8 * sin(v), cos(v) * 13),
            (0, 1, 0),
            1.51,
            0.11 * sin(3 * t),
        )
    elif t < 10.96:
        v = E(6.53, 10.9)
        coast(0, -16)
        boat(G)
        cam((7 * sin(3 * v), 5 + 12 * v, 9 - 18 * v), (0, 2, -6 - 10 * v), 1.44)
    elif t < 13.52:
        boat(G)
        coast(0, -12)
        dt = t - 12.42
        y = 4.03 + (9 * dt**2 if dt < 0 else max(-3.8, 4 * dt - 10 * dt * dt))
        B(
            -1 + max(dt, 0) * 0.33,
            y,
            0.27 + max(dt, 0) * 2.91,
            0.67,
            0.68,
            0.62,
            "723215",
            1,
        )
        cam(
            (-1.31, 3.29, 3.72),
            (-1, 3.21, 0),
            1.7,
            0.113 * sin(32 * t) * exp(-abs(dt) * 8),
        )
    elif t < 16.3:
        boat(G, True)
        for j in range(52):
            a = j * 0.121 + t
            B(5 * sin(a), 0.026, 5 * cos(a), 0.53, 0.1, 0.57, "a7faff", 1)
        cam((cos(t * 2) * 4, 17, 3 + sin(t)), (0, 0, 0), 1.53, t * 1.72)
    elif t < 18.6:
        boat(G, False, True, 0)
        cam((2.45 - 0.5 * (t - 16), 3.47, 4.22), (0.99, 2.89, 0), 1.68)
    elif t < 20.79:
        chain(4.71 * E(18.64, 20.5))
        if t < 19.59:
            spray(0, 0, 0, E(19.25, 19.59) * 1.8 + 0.01)
        cam(
            (sin(4 * t), 1.61 - 3.7 * E(18.6, 20.27), 4.76),
            (0, 2.5 - 4.36 * E(18.61, 20.42), 0),
            1.64,
        )
    elif t < 24.84:
        coast(0, -37)
        boat(G, False, False)
        if t < 23.1:
            cam((0.33 * cos(t), 1.72, 8.47 - 1.73 * (t - 20.8)), (0, 2.66, 0), 1.35)
        else:
            # Contacto de las mangas en un plano detalle.
            H = M(0, 1.49, 3.56, a=-0.4)
            B(0, 0, 0, 0.74, 3, 0.63, gold, g=H)
            B(0.727, 0, 0, 0.69, 0.63, 0.59, "ce7045", g=H)
            B(1.45, 0, 0, 0.86, 0.67, 0.62, orange, g=H)
            for j in range(4):
                B(
                    0.25,
                    0.243 - 0.161 * j,
                    0.408,
                    0.56 + 0.08 * E(23.14, 23.7),
                    0.147,
                    0.17,
                    "ce7045",
                    g=H,
                )
            cam((0, 1.7, 6.6 - E(23.1, 24.83)), (0, 1.56, 3.6), 1.5)
    elif t < 29.65:
        v = E(25.18, 29.36)
        coast(0, -27 + 14.7 * v)
        boat(G)
        buoy(-3)
        for i in range(8):
            B(0.05, 0.78 - i * 0.19, 2.29, 0.133, 0.23, 0.132, steel)
        cam(
            (2.3 * sin(t * 1.51), 15 - 11.6 * v, 11 - 2 * v),
            (0, 1.91, -6 + 4 * v),
            1.63,
            0.037 * cos(4 * t),
        )
    elif t < 32.99:
        boat(G)
        cam(
            (-0.71 * sin(3 * t), 3.62, 4.84 - 2 * E(29.7, 32.9)),
            (-1, 2.86, 0),
            1.59,
            0.035 * sin(t * 32),
        )
    elif t < 37.81:
        v = E(33, 34.51)
        for j in range(11):
            B(0, 0.09, j * 0.43 - 2, 6, 0.18, 0.42, "a65346" if j % 2 else "c16843")
        B(0, 0.193, 0, 1.78, 0.021, 1.91, navy, 1)
        pack(1.70 + 3.1 * v)
        B(1.16, 1.70 + 3.1 * v, 0, 0.36, 0.53, 0.54, skin)
        B(1.19, 2.89 + 3.1 * v, 0, 0.35, 1.92, 0.48, gold)
        turtle(
            M(0, 0.43, 0.02, 0.47, b=0.22 * sin(t * 4), r=-0.21),
            blink=1 - 0.98 * E(35.4, 35.57) * (1 - E(35.57, 35.69)),
        )
        cam(
            (0.45 * sin(t * 2), 2.56 - v, 4.61 - v * 1.42),
            (0, 1.29 - 0.58 * v, 0.65),
            1.56,
        )
    elif t < 39.09:
        v = E(37.88, 38.78)
        for i in [-1, 1]:
            B(i * (0.863 + 0.82 * v), 1.98 - v, 0, 0.62, 0.41, 1.37, skin)
            for j in range(4):
                B(
                    i * (0.49 + 0.82 * v),
                    1.84 - v,
                    j * 0.31 - 0.46,
                    0.69,
                    0.23,
                    0.28,
                    skin,
                )
        turtle(M(0, 2.23 - 2.16 * v, 0, 0.356, b=0.31))
        spray(0, 0, 0, 0.01 + v * 0.73)
        cam((0.67, 3.14, 3.91), (0, 1.93 - 1.6 * v, 0.13))
    elif t < 40.94:
        turtle(M(0, 0, -1, 0.38, b=pi + 0.31 * sin(5 * t)))
        B(0, 1, -11 + 3 * E(39.1, 40.94), 13, 12, 7, "14786a", 1)
        cam((1.29 * sin(t * 3), 1.56, 3.8 - E(39, 41)), (0, 0.28, -1))
    elif t < 43.12:
        a = E(42.09, 42.83)
        turtle(M(0, -0.66, 0, 2.4), True, a)
        coast(0, -5, 4.8, 1.52)
        cam(
            (1.11 + 0.27 * sin(3 * t), 0.82, 11.4 - 1.87 * E(41, 43.1)),
            (1.11, 0.666, 7.46),
            1.77,
        )
    elif t < 46.97:
        v = E(43.12, 46.98)
        A = M(0, -2.41, 0, 3.67, b=1.01)
        turtle(A, True)
        coast(0, 0, 3.6, 0.62)
        turtle(M(-10, 0.15, 8, 0.45, b=-0.49))
        cam(
            (-12 + 5 * v, 1.23 + 1.48 * v, 14 + 17 * v),
            (-9 + 6 * v, 0.59, 3.4),
            1.31,
            -0.12 + 0.25 * v,
        )
    elif t < 49.97:
        turtle(M(0, 0.061, -4.35, 2.06), True, 1 - 0.94 * E(48.7, 49.36))
        coast(0, -6.21, 4.8, 1.73)
        turtle(M(0, 0.14, 3.43, 0.326, b=pi + 0.25 * cos(t * 4)))
        cam((1.3 * cos(t * 1.3), 2.14, 9.54 - E(47, 49.92)), (0, 0.87, 1.64), 1.58)
    elif t < 51.83:
        chain(4.65 * (1 - E(50, 51.7)))
        cam((1, 0, 5.76), (0, -1.55 + 4 * E(50, 51.7), 0))
    elif t < 55.23:
        coast(0, -10.11, 4.42, 1.61)
        turtle(M(0, 0.05, -8.58, 2), True)
        boat(G, False, True, 0)
        for i in [-1, 1]:
            spray(i * 2.31, 0.27, 1, 1.31)
        if t < 53.37:
            cam((10.2, 4.56, 6.7), (0, 1.87, -2.7), 1.28)
        else:
            port()
            cam((-3, 7, 17 - 2 * (t - 53.37)), (0, 2, 0), 1.48)
    elif t < 59.41 or demo:
        port()
        boat(G, False, False, 0)
        if demo:
            x = 1 if t < 59.19 else -1
            cam(
                (x * 0.68, 2.89, 4.36 - 0.94 * E(55.41, 56.96)),
                (x * 0.96, 2.72, 0),
                1.58,
            )
            return
        x = 1 - 2 * E(58.61, 59.21)
        cam(
            (x * 0.48, 2.86, 4.8 - 1.02 * E(56.14, 57.6)),
            (x, 2.78, 0),
            1.62,
            0.05 * sin(t * 3),
        )
    else:
        coast(0, -9 - 3 * (t - 59.4), 4.38, 1.08)
        turtle(M(0, -0.46, -8 - 3 * (t - 59.4), 1.94, b=pi), True)
        turtle(M(0, 0.18, -2 - 4 * (t - 59.4), 0.51, b=pi))
        cam((2, 3.89, 7), (0, 1.96, -7), 1.54)
    if island is not None:
        land["vp"].write(p["vp"].read())
        land["eye"].value = p["eye"].value
        land["wind"].value = 0.36 * sin(4 * t)
        land["model"].write(island.T.astype("f").copy())
        palm.render()


subs = """0 ¡Esa isla
.82 lleva TRES días
1.86 persiguiéndonos!
3.24 Mi hermana y yo
4.54 remábamos hasta|perderla de vista.
6.55 Y cada mañana…
8.11 ¡La misma playa!
9.44 ¡Las mismas|palmeras!
11.03 Hasta el mismo coco
12.04 que me cayó|en la cabeza.
13.61 Mi hermana decía
14.67 que yo remaba|en círculos.
16.35 Así que esa noche
17.32 hicimos una prueba.
18.65 Dejamos caer el ancla
20.11 y nos quedamos|despiertos.
21.81 A las tres|de la mañana,
23.11 mi hermana|me apretó el brazo.
24.88 El bote seguía|en el mismo sitio.
26.91 Pero la playa
27.87 ya estaba a dos|metros del bote.
29.68 Entonces…
30.55 algo empezó a golpear
31.85 el fondo del bote.
33.05 Levanté la mochila
34.21 y encontré|una tortuguita
35.98 que se había quedado|atrapada debajo.
37.85 La solté en el agua.
39.1 Y justo cuando|llegó a la playa…
40.99 La playa
41.92 abrió UN OJO.
43.14 Las palmeras|estaban creciendo
45 sobre el caparazón|de su mamá.
47.2 Llevaba TRES días
48.27 buscando a su bebé.
50.13 ¿Y saben qué fue
51.08 lo primero que hizo
51.92 cuando la recuperó?
53.41 ¡Nos empujó|hasta el puerto!
55.26 Y ahí mi hermana|me dijo…
56.97 ¿Ves?
57.73 Ella SÍ sabe llegar.
59.41"""


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
    )


def render(T):
    global objs, t
    t = T
    objs = [[], []]
    f.clear()
    scene()
    im = Image.fromarray(draw())
    for v in [3.22, 6.5, 19.59, 39.09, 43.12, 53.37]:
        u = abs(t - v)
        if u < 0.123:
            im = Image.blend(
                im,
                Image.new("RGB", (W, H), "#150f25" if v == 63.6 else "#baffff"),
                1 - u / 0.123,
            )
    D = ImageDraw.Draw(im)
    start, msg = next(
        (float(x.partition(" ")[0]), x.partition(" ")[2])
        for x in reversed(subs.splitlines())
        if float(x.partition(" ")[0]) <= t
    )
    if msg:
        for j, l in enumerate(msg.split("|")):
            hi = j or "|" not in msg
            size = int(W * (0.083 if hi else 0.07))
            F = font(size)
            F = font(int(size * min(1, 0.827 * W / F.getlength(l))))
            for off in [0.003, 0]:
                D.text(
                    (
                        W * 0.484,
                        H * ((0.135 if 33 < t < 37.81 else 0.712) + j * 0.052 + off),
                    ),
                    l,
                    font=F,
                    anchor="mm",
                    fill="#20152c" if off else "#ffe463" if hi else "white",
                    stroke_width=int(0.0066 * W),
                    stroke_fill="#20152c",
                )
    return im


if __name__ == "__main__":
    if "check" in sys.argv:
        sheet = Image.new("RGB", (1080, 2560))
        for i, v in enumerate(
            [
                0,
                0.67,
                1.26,
                1.88,
                2.59,
                3.05,
                3.75,
                5.21,
                6.78,
                8.15,
                9.9,
                12.37,
                14.71,
                16.98,
                18.92,
                20.44,
                21.01,
                22.57,
                23.47,
                25,
                27.44,
                28.99,
                30.44,
                31.88,
                33.17,
                33.97,
                34.91,
                36.46,
                38,
                38.73,
                39.6,
                41.49,
                42.79,
                43.53,
                44.92,
                46.45,
                47.55,
                49.21,
                51,
                52.89,
                53.65,
                54.8,
                55.44,
                57.25,
                58.36,
                59.33,
                59.88,
                60.8,
            ]
        ):
            sheet.paste(render(v).resize((180, 320)), (180 * (i % 6), 320 * (i // 6)))
        sheet.save("check.jpg", quality=94)
    else:
        for i in range(1657, 1819) if demo else range(61 * 30):
            sys.stdout.buffer.write(render(i / 30).tobytes())
