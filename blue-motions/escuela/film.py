import moderngl as m, numpy as np, sys, random
from PIL import Image, ImageDraw, ImageFont
from math import *

W, H = (360, 640) if "check" in sys.argv else (1080, 1920)
c = m.create_standalone_context(backend="egl")
f = c.simple_framebuffer((W, H))
f.use()
c.enable(m.DEPTH_TEST)
from pathlib import Path
from scipy.io.wavfile import read
import subprocess

if not Path("voice.wav").exists():
    subprocess.run(
        [
            "ffmpeg",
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
 light=vec3((P.x+.58*P.y)/16.,(P.z-.47*P.y)/16.,-P.y/30.);
 gl_Position=shadow?vec4(light,1.):vp*vec4(P,1.);
 N=mat3(normalize(model[0].xyz),normalize(model[1].xyz),normalize(model[2].xyz))*nor;
 Q=pos;C=col;
}""",
    fragment_shader="""#version 330
in vec3 N,C,P,Q,light;uniform vec3 eye;uniform sampler2DShadow depth;out vec4 o;
void main(){
vec3 v=normalize(eye-P),n=normalize(N);
vec3 L=normalize(vec3(-.58,1.,.47));
float key=max(0.,dot(n,L));
float fres=pow(1.-abs(dot(n,v)),3.);
vec3 rgb;
if(C.r<0.){
rgb=mix(vec3(1.,.9,.69),vec3(.045,.54,1.),smoothstep(-.25,.43,-v.y));
rgb+=vec3(.45,.37,.19)*exp(-5.*length(v+normalize(vec3(-.31,.32,-1.))));
}else if (C.g<0.)rgb=abs(C);
else{
vec3 uv=light*.5+.5;
float vis=1.;
if(max(abs(light.x),abs(light.y))<.996&&light.z<1.&&light.z> -1.){
uv.z-=.00057+.00068*(1.-key);
vis=.25*(texture(depth,uv+vec3(.00055,.00055,0.))+texture(depth,uv+vec3(-.00055,.00055,0.))+texture(depth,uv+vec3(.00055,-.00055,0.))+texture(depth,uv-vec3(.00055,.00055,0.)));
}
vec3 d=abs(Q);
float edge=smoothstep(.467,.5,min(max(d.x,d.y),min(max(d.x,d.z),max(d.y,d.z))));
rgb=C*(vec3(.698,.702,.81)+.092*n.y+vis*(vec3(.117,.109,.064)+key*vec3(.42,.38,.273)))+fres*vec3(.17,.122,.079)+edge*.047;
rgb+=.13*pow(max(dot(n,normalize(v+L)),0.),24.)*vis;
rgb=mix(rgb,vec3(.72,.86,1.),smoothstep(11.,55.,distance(eye,P))*.78);
}
vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;o=vec4(rgb*(1.-.44*dot(a,a)),1.);}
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


# BLUE, profesora Vera, Nico, Luz, Teo, Sol, Leo, Mía y conserje.
cast = [
    ("ffa767", gold, black, red),
    ("b76544", "9141d4", "452039", "14dbc6"),
    ("f18b4c", "00bc94", "ad3a18", "ffe322"),
    ("995337", "ff5387", "361e31", "ffbb17"),
    ("ffcb95", "416bf9", "e58817", "fff4ec"),
    ("fda568", "f65927", "412838", "6be1ff"),
    ("844530", "23a4eb", "1a1a31", "fff633"),
    ("f5b778", "be57f5", "8a311d", "ff8fac"),
    ("e29459", "156087", "545575", "ff9514"),
]


def peak(at, d):
    return exp(-(((t - at) / d) ** 2))


def talk():
    i = int((t + 0.014) * rate)
    return sat(np.std(sound[max(0, i - 987) : i + 987]) * 5.9) if i < len(sound) else 0


def face(G, k, mood, voice, look, shut):
    skin, shirt, hair, trim = cast[k]

    def A(*a):
        B(*a, g=G)

    A(0, 0, 0, 1.41, 1.25, 1.25, skin)
    A(0, 0.54, -0.07, 1.52, 0.33, 1.39, hair)
    A(0, 0.06, -0.52, 1.49, 0.96, 0.31, hair)
    for i in [-1, 1]:
        A(0.72 * i, -0.13, -0.03, 0.17, 0.29, 0.33, skin)
        A(0.702 * i, 0.2, -0.06, 0.11, 0.54, 1.16, hair)
    if k in (0, 8):
        A(0, 0.81, 0, 1.57, 0.345, 1.36, trim)
        A(-0.11, 0.691, -0.31 if k == 0 else 0.29, 1.79, 0.137, 1.94, trim)
        A(0, 0.83, 0.692, 0.44, 0.142, 0.041, white)
        if k == 8:
            A(0, -0.272, 0.658, 0.47, 0.12, 0.12, hair)
    if k in (1, 3, 7):
        for i in [0] if k == 1 else [-1, 1]:
            A(i * 0.78, 0.77, -0.37, 0.89, 0.85, 0.94, hair, 1)
            A(i * 0.72, 0.59, -0.14, 0.81, 0.129, 0.81, trim)
        if k == 1:
            for j in [-1, 1]:
                A(j * 0.706, -0.37, 0.23, 0.127, 0.206, 0.121, gold, 1)
    if k in (4, 7):
        for i in [-1, 1]:
            A(i * 0.79, -0.017, -0.23, 0.29, 1.26, 0.98, hair)
    if k in (2, 6, 3):
        for j in range(9):
            A(
                0.52 * sin(2.4 * j),
                0.626 + 0.093 * cos(9 * j),
                0.49 * cos(2.4 * j),
                0.65,
                0.66,
                0.61,
                hair,
                1,
            )
    for i in range(5):
        A(
            (i - 2) * 0.287,
            0.461 + 0.066 * sin(i * 8 + k),
            0.594,
            0.296,
            0.23,
            0.202,
            hair,
        )
    blink = 1 - max(
        peak(1.27 + k * 0.119 + 3.49 * round((t - 1.27 - k * 0.119) / 3.49), 0.067),
        shut,
    )
    lift = max(0, -mood)
    for i in [-1, 1]:
        if blink > 0.15:
            A(i * 0.33, -0.041, 0.629, 0.373, 0.407 * blink, 0.133, white, 1)
            x = i * 0.316 + 0.054 * look
            A(x, -0.041, 0.69, 0.207, 0.317 * blink, 0.106, black, 1)
            A(x - 0.033, 0.033 * blink, 0.739, 0.074, 0.08 * blink, 0.034, white, 1)
        else:
            A(i * 0.329, -0.064, 0.646, 0.381, 0.052, 0.057, black)
        B(
            0,
            0,
            0,
            0.383,
            0.066,
            0.058,
            hair,
            g=G
            @ M(
                0.33 * i,
                0.203 + 0.059 * lift + 0.044 * i * sin(t * 3 + k),
                0.707,
                a=i * (-0.15 * mood + 0.12 * lift),
            ),
        )
        A(0.51 * i, -0.265, 0.631, 0.208, 0.067, 0.022, "ff7862")
        if k in (1, 4):
            rim = navy if k == 1 else "2547ae"
            for side in [-1, 1]:
                A(0.33 * i + side * 0.244, -0.05, 0.78, 0.044, 0.475, 0.047, rim)
                A(0.33 * i, -0.05 + side * 0.216, 0.78, 0.49, 0.046, 0.047, rim)
    if k in (1, 4):
        A(0, -0.009, 0.78, 0.18, 0.039, 0.04, navy)
    h = 0.032 + 0.176 * lift + 0.045 * max(mood, 0)
    w = 0.38 + 0.12 * mood
    if voice:
        amp = talk()
        h = 0.031 + 0.21 * amp
        w = 0.395 + 0.115 * sin(25 * t) * amp
    for j in range(-10, 11):
        u = j / 10.3
        x = w * u / 2
        y = -0.339 + 0.065 * mood * u * u - 0.26 * h
        d = h * sqrt(1 - u * u)
        A(x, y, 0.645, w / 20, d + 0.006, 0.024, "350e28")
        if h > 0.09 and abs(u) < 0.8:
            A(x, y + 0.289 * d, 0.665, w / 20, 0.235 * d, 0.012, white)
        if h > 0.142 and abs(u) < 0.63:
            A(x, y - 0.29 * d, 0.664, w / 20, 0.246 * d, 0.012, "ff5f80")
    if k == 0 and 20.4 < t < 33.47:
        A(0.592, 0.12 - 0.42 * ((t * 1.61) % 1), 0.68, 0.098, 0.184, 0.091, aqua, 1)


def kid(
    G, k, mood=0, belly=0, legs=0, run=0, arms=0, voice=False, look=0, tilt=0, shut=0
):
    skin, shirt, hair, trim = cast[k]

    def A(*a):
        B(*a, g=G)

    hip = 0.96 + 0.38 * legs
    chest = hip + 0.46 + 0.54 * belly
    neck = chest + 0.51 + 0.83 * belly
    for i in [-1, 1]:
        L = G @ M(i * (0.25 + 0.24 * legs), hip, 0, r=run * i, a=0.11 * i * legs)
        B(
            0,
            -0.36 - 0.15 * legs,
            0,
            0.462 + 0.52 * legs,
            0.75 + 0.32 * legs,
            0.54 + 0.6 * legs,
            steel,
            int(legs > 0.02),
            L,
        )
        B(0, -hip + 0.144, 0.065, 0.47, 0.282, 0.733, trim, g=L)
        B(0, -hip + 0.045, 0.07, 0.478, 0.09, 0.74, white, g=L)
    A(0, chest, 0, 1, 0.948, 0.66, shirt)
    if belly > 0.01:
        A(
            0,
            chest,
            0.02,
            1.16 + 2.36 * belly,
            1.0 + 1.77 * belly,
            0.801 + 2.4 * belly,
            shirt,
            1,
        )
        A(
            -0.63 * belly,
            chest + 0.63 * belly,
            0.39 + 0.95 * belly,
            0.32 * belly,
            0.15 * belly,
            0.102,
            glow,
            1,
        )
    else:
        A(0, chest - 0.32, 0, 1.019, 0.094, 0.68, trim)
    if k == 0:
        A(
            0,
            chest,
            0.355 + (0.074 if belly > 0.01 else 0) + 1.21 * belly,
            0.171,
            0.399,
            0.065,
            black,
        )
        A(
            -0.083,
            chest + 0.145,
            0.355 + (0.074 if belly > 0.01 else 0) + 1.21 * belly,
            0.157,
            0.122,
            0.069,
            black,
        )
    if k == 1 and belly < 0.03:
        A(0, chest, 0.345, 0.32, 0.88, 0.053, white)
        for j in range(3):
            A(0, chest - 0.18 + j * 0.21, 0.391, 0.084, 0.087, 0.052, gold, 1)
    A(0, neck - 0.088, 0, 1.1, 0.185, 0.758, trim)
    for i in [-1, 1]:
        wave = arms if isinstance(arms, (float, int)) else arms[(i + 1) // 2]
        L = G @ M(
            i * (0.65 + 0.955 * belly),
            chest + 0.225 + 0.28 * belly,
            0,
            r=-0.23 - run * i * 0.74,
            a=i * (0.14 + 0.41 * belly + wave + 0.053 * sin(6 * t + k)),
        )
        B(0, -0.168, 0, 0.335, 0.605, 0.418, shirt, g=L)
        B(0, -0.549, 0.02, 0.294, 0.34, 0.35, skin, g=L)
        B(0, -0.807, 0.021, 0.331, 0.247, 0.362, skin, g=L)
        for j in [-1, 0, 1]:
            B(j * 0.104, -0.981, 0.055, 0.093, 0.173, 0.265, skin, g=L)
        B(-i * 0.151, -0.855, 0.199, 0.119, 0.207, 0.132, skin, g=L)
    H = G @ M(
        0,
        neck + 0.566 + 0.026 * sin(6 * t + k),
        0,
        r=tilt + 0.04 * sin(4 * t + k) + 0.061 * voice * sin(18 * t),
        b=-0.27 * look + 0.066 * sin(3 * t + k),
        a=0.081 * sin(4 * t + 2 * k),
    )
    face(H, k, mood, voice, look, shut)


mint = "24c9af"
cream = "fff0ca"
wood = "ca6b36"
wall = "ffcf87"
chalk = "116763"


def sky():
    B(0, 0, 0, 160, 160, 160, (-1.0, 0.0, 0.0))
    for j in range(21):
        x = 27 * sin(17 * j) + 0.5 * t % 6
        y = 6 + 11 * cos(23 * j)
        for a in [-1, 0, 1]:
            B(x + 2 * a, y, -31, 5, 2.2 - abs(a), 2.7, (1, -0.957, 0.91), 1)


def floor():
    B(0, 6, -16, 80, 53, 0.18, "ffd3a6")
    B(0, 11.01, -6.97, 33, 8.81, 0.23, "ffcf87")
    for j in range(5):
        B(0, 7.72 + j * 1.42, -6.813, 34, 0.099, 0.051, cream)
        B(0, 8 + j * 1.49, -5.94, 37, 0.38, 1.61, "ffd299")
    for i in [-1, 1]:
        B(i * 21, 12, 0, 0.2, 21, 21, "ffc995")

    B(0, -0.21, 0, 27, 0.39, 29, "ffc483")
    for i in range(-6, 7):
        B(i * 2, -0.007, 0, 0.023, 0.01, 26, "ce895f")
        B(0, -0.008, i * 2, 26, 0.01, 0.024, "ce895f")


def classroom(board=False):
    floor()
    B(0, 4, -6.82, 23, 10, 0.31, wall)
    B(0, 0.94, -6.61, 22, 1.9, 0.2, "40b6ad")
    B(0, 2, -6.51, 22, 0.127, 0.23, cream)
    for i in [-1, 1]:
        B(i * 9, 4, 0, 0.22, 9, 16, "ffad6f")
        for j in range(4):
            B(i * 8.82, 4.55, j * 3 - 5, 0.234, 4.51, 2.82, white)
            B(i * 8.67, 4.55, j * 3 - 5, 0.15, 4.19, 2.52, (0.54, -0.89, 1.0))
            B(i * 8.51, 4.4, j * 3 - 5, 0.24, 0.133, 2.76, white)
    if board:
        B(0, 3.68, -6.23, 11, 4.93, 0.42, wood)
        B(0, 3.68, -5.99, 10.62, 4.58, 0.11, chalk)
        B(0, 1.49, -5.78, 10.72, 0.148, 0.49, cream)
        for i in range(6):
            B(-4.71 + i * 0.77, 4.41, -5.9, 0.595, 0.076, 0.051, white)
            B(-4.71 + i * 0.77, 4.8, -5.9, 0.075, 0.75, 0.06, white)
        for i in range(3):
            B(2.81, 3.76 + 0.56 * i, -5.91, 2.06 + i * 0.41, 0.087, 0.078, "ffde52")
        B(3, 1.61, -5.71, 0.73, 0.17, 0.28, red)
    else:
        for j in range(-2, 3):
            x = j * 3.12
            B(x, 4.56, -6.56, 3.02, 4.35, 0.25, cream)
            B(x, 4.56, -6.394, 2.73, 4, 0.133, (0.4, -0.818, 0.995))
            for i in [-1, 1]:
                B(
                    x + i * 0.74,
                    3.11,
                    -6.24,
                    1.26,
                    1 + 0.28 * cos(i + j),
                    0.11,
                    (0.43, -0.836, 0.67),
                )
            B(x, 4.56, -6.12, 0.092, 4.28, 0.14, white)
            B(x, 4.26, -6.11, 2.92, 0.102, 0.12, white)
            B(x, 6.41, -6.02, 3.02, 0.451, 0.44, "ff7640")
    for j in range(-5, 6):
        B(
            j * 1.57,
            6.93 + 0.22 * cos(j * 2),
            -5.69,
            0.431,
            0.7,
            0.12,
            [aqua, pink, gold, red][j % 4],
            g=I,
        )


def desk(x, z, k):
    for i in [-1, 1]:
        for h in [-1, 1]:
            B(x + 0.866 * i, 0.622, z + 0.45 * h, 0.092, 1.24, 0.109, steel)
    B(x, 1.21, z, 2.12, 0.179, 1.33, "9b4830")
    B(x, 1.35, z, 2.21, 0.137, 1.43, "ffb652")
    B(x - 0.18, 1.441, z, 0.859, 0.06, 0.66, white)
    B(x + 0.31, 1.501, z, 0.13, 0.114, 0.72, cast[k][1])
    B(x - 0.66, 1.51, z, 0.069, 0.066, 0.643, red)


def group(exclude=0, watch=False):
    for i, (x, z) in enumerate(
        [
            (-3.01, -0.19),
            (0, -0.19),
            (3.01, -0.19),
            (-3.01, -3.36),
            (0, -3.36),
            (3.01, -3.36),
        ]
    ):
        k = [3, 2, 4, 6, 5, 7][i]
        if k == exclude:
            continue
        desk(x, z + 1.24, k)
        jump = peak(9.05 + 0.172 * i, 0.27)
        kid(
            M(x, 0, z, 0.891 + 0.045 * sin(k)),
            k,
            mood=-0.78 if watch else -0.25 + 0.34 * sin(k + 4 * t),
            look=-x * 0.31 if watch else sin(k + t * 3),
            tilt=-0.354 if watch else 0.26 * jump,
            arms=0.05 if not watch else (0.23, 0.55 + 0.26 * sin(8 * t + k)),
        )


def hall():
    floor()
    for j in range(-6, 7):
        x = j * 1.52
        B(x, 3, -4.97, 1.499, 6, 0.62, navy)
        B(x, 3, -4.599, 1.418, 5.94, 0.231, [mint, "2297ed", red, "ff8d19"][j % 4])
        for i in range(3):
            B(x, 5.29 - 0.19 * i, -4.452, 0.69, 0.067, 0.06, navy)
        B(x + 0.43, 2.96, -4.42, 0.182, 0.529, 0.13, cream)
        B(x - 0.26, 3.71, -4.43, 0.477, 0.235, 0.153, white)
    B(0, 7, -5, 26, 2.16, 0.6, cream)


def pup():
    G = M(0, 0.16, 0.17, b=0.26 * cos(t * 7), a=0.056 * sin(12 * t))

    def A(*a):
        B(*a, g=G)

    A(0, 0.62, -0.22, 1.47, 1.14, 1.91, "e8a344")
    A(0, 1.426, 0.49, 1.87, 1.56, 1.33, "fca948")
    for i in [-1, 1]:
        A(i * 0.99, 1.58, 0.52, 0.38, 1.14, 0.77, "7e3821")
        A(i * 0.448, 1.58, 1.18, 0.355, 0.404, 0.134, navy, 1)
        A(i * 0.41, 1.67, 1.253, 0.094, 0.098, 0.047, white, 1)
        A(i * 0.43, 0.091, 0.34, 0.48, 0.426, 0.48, cream)
    A(0, 1.16, 1.16, 1.077, 0.58, 0.652, cream)
    A(0, 1.33, 1.491, 0.432, 0.26, 0.16, navy, 1)
    A(0, 0.86, 1.63, 1.64, 0.111, 1.098, red)
    A(0, 0.943, 1.68, 1.496, 0.094, 0.99, white)
    for j in range(6):
        A(-0.614 + j * 0.24, 0.982, 2.12, 0.082, 0.155, 0.13, navy)


def campus():
    sky()
    B(0, -0.31, 0, 91, 0.59, 68, "51c965")
    B(0, 0, 5, 8, 0.05, 18, "ffc484")
    for i in [-1, 1]:
        B(8 * i, 5, -5, 10.22, 10, 6, "ff8c4e")
        for j in range(4):
            for h in [2, 5, 8]:
                x = i * (4.1 + 2.42 * j)
                B(x, h, -1.87, 2.19, 2.2, 0.41, cream)
                B(x, h, -1.62, 1.967, 1.91, 0.144, "279aed")
                B(x, h, -1.43, 0.131, 2, 0.11, white)
        B(8 * i, 10, -5, 10.55, 0.62, 6.57, red)
        for j in range(5):
            x = i * (6 + 3 * j)
            z = 4.1 + 1.7 * sin(j * 6)
            B(x, 1.19, z, 0.48, 2.42, 0.52, wood)
            B(x, 3.32, z, 3.16, 3.88, 3.16, "2bb663", 1)
            B(x - 0.33, 4.23, z + 0.54, 2.32, 2.47, 2.56, "74db43", 1)
    B(0, 1.47, -4, 6.26, 2.97, 8, "ffad34")
    for i in [-1, 1]:
        B(i * 2.76, 6.55, -3, 0.61, 7.18, 4, cream)
    B(0, 10.79, -3, 6.55, 1.08, 4, red)
    B(0, 2.99, -1, 6.02, 0.29, 4, white)
    B(0, 6.69, -7.88, 5.7, 7.12, 0.31, chalk)
    B(0, 11.86, -1.03, 3.26, 3.26, 1, navy, 1)
    B(0, 11.86, -0.81, 3, 3, 0.63, cream, 1)
    B(0, 12.36, -0.43, 0.124, 1, 0.113, black)
    B(0.46, 11.86, -0.43, 0.92, 0.129, 0.15, black)


def papers(x, y, z, d):
    for j in range(21):
        a = j * 2.4 + t * 3
        g = M(
            x + sin(a) * (1 + j % 6) * d,
            y + (j % 7 - 3) * d,
            z + d * 3 * cos(a),
            a=t * 5 + j,
            r=a,
        )
        B(0, 0, 0, 0.522, 0.69, 0.027, white, g=g)
        for i in range(3):
            B(0, 0.176 - 0.118 * i, 0.024, 0.35, 0.03, 0.02, blue, g=g)


def teacher(mood, voice=False):
    kid(
        M(0, 0, -2, 1.21),
        1,
        mood,
        arms=(0.29, 1.72 + 0.51 * sin(t * 5)),
        voice=voice,
        look=0.6 * sin(t * 3),
    )


def scene():
    if t < 5.12:
        classroom()
        v = 0.16 + 0.84 * E(0.48, 2.06)
        y = E(1.3, 4.51) * 3.79
        group(2, True)
        kid(
            M(0, y, 0.19, a=0.174 * sin(4 * t)),
            2,
            -1,
            v,
            0.69 * v,
            arms=0.58 + v * 0.88,
        )
        if t > 1.23:
            papers(0, y + 2, 0, E(1.22, 2.94))
        if t < 2.04:
            cam(
                (0.36 * sin(3 * t), 2.47, 5.03 + 2.6 * v),
                (0, 2.23 + 0.75 * v + y, 0),
                1.38,
                -0.07 * cos(5 * t),
            )
        else:
            cam(
                (1.41 * cos(t * 2), 2.32 + 1.1 * y, 9.79 + 0.54 * y),
                (0, 2.28 + 0.66 * y, 0),
                1.53,
                0.081 * sin(t * 3),
            )
    elif t < 8.91:
        classroom(True)
        teacher(0.32, 7.31 < t < 8.77)
        cam((1.81 * cos(t), 3.41, 5.99 - 3.51 * E(6, 8.64)), (0, 2.84, -2), 1.67)
    elif t < 10.61:
        classroom()
        group()
        cam((2.78 * sin(2.4 * (t - 9.78)), 5.83, 11.11), (0, 1.8, -1.46), 1.376)
    elif t < 13.13:
        classroom()
        group()
        cam((0.6 * sin(t * 2), 3.11, 4.89 - 1.23 * E(10.6, 12.72)), (0, 2.32, 0), 1.57)
    elif t < 15.74:
        hall()
        pup()
        cam((0.36 * sin(t * 4), 2.75, 6.21 - 1.21 * E(13, 15.6)), (0, 1.46, 1), 1.52)
    elif t < 18.67:
        classroom()
        for i in [-1, 1]:
            B(-1.18 + i * 0.59, 3.26, 1.23, 0.18, 6.52, 0.189, red)
        for j in range(10):
            B(-1.18, 0.442 + 0.63 * j, 1.23, 1.23, 0.121, 0.184, "ffaa34")
        y = 3.98 - 2.2 * E(16.16, 18.71)
        kid(M(0.72, y, -0.12, 0.886, a=-0.1), 2, -0.95, 0.84, 0.42, arms=1.03)
        kid(
            M(-1.18, 1.72 - 0.63 * E(16.32, 18.1), 1.59, 0.94, b=2.52),
            8,
            -0.23,
            arms=(2.57, 0.53),
        )
        kid(M(2.53, 0, 0.3, 0.88), 3, 0.93, tilt=-0.32)
        cam((2.74 * sin(t * 2), 4.44, 10.41), (0, 4.11 - 0.88 * E(16, 18.38), 0), 1.58)
    elif t < 20.43:
        hall()
        v = E(18.69, 20.43)
        kid(
            M(-3 + 6 * v, abs(sin(13 * t)) * 0.278, 0, b=-0.902),
            0,
            -0.79,
            run=sin(t * 13),
        )
        cam(
            (-2.8 + 6 * v, 1.48, 5.79 - 1.21 * v),
            (-3 + 6 * v, 2, 0),
            1.48,
            0.11 * sin(t * 6),
        )
    elif t < 29.58:
        classroom()
        a = E(22.88, 24.56)
        b = E(27.51, 29.08)
        for i, k in [(-1, 3), (1, 4)]:
            x = i * (2.39 + 0.78 * b)
            desk(x, 0.45, k)
            kid(M(x, 0, -0.78, 0.9), k, -0.32 - 0.67 * b, look=-i, arms=0.55 * b)
        kid(
            M(0, 0, 0),
            0,
            -0.28 - 0.64 * max(a, b),
            b,
            a,
            look=sin(t * 4),
            tilt=0.27 * a * (1 - b),
        )
        if t < 23.07:
            cam((0.6 * cos(t * 4), 2.83, 4.88), (0, 2.44, 0), 1.53)
        elif t < 25.29:
            cam(
                (1.1 * sin(t * 3), 1.07, 3.35 + a),
                (0, 0.84, 0),
                1.47,
                0.051 * sin(26 * t),
            )
        elif t < 27.63:
            cam((-0.23, 3.33, 4.21), (0, 2.98, 0), 1.51)
        else:
            cam(
                (1.32 * sin(t * 2), 2.27, 5.71 + b * 3.14),
                (0, 2.31, 0),
                1.46,
                0.052 * sin(16 * t),
            )
    elif t < 31.99:
        classroom(True)
        teacher(-0.31)
        cam((0.55 * sin(3 * t), 2.71, 2.99 - E(30, 32)), (0, 3.01, -2), 1.56)
    elif t < 33.49:
        classroom()
        kid(
            M(),
            0,
            0.23 if t < 33.12 else -0.98,
            1,
            1,
            voice=32.89 < t < 33.17,
            tilt=0.135 * peak(33.12, 0.092),
        )
        cam((0.31 * cos(3 * t), 4.49, 4.31 - 0.56 * E(32, 33)), (0, 4.25, 0), 1.59)
    elif t < 38.31:
        campus()
        v = E(33.51, 35.46)
        w = E(34.52, 38.3)
        y = 3.37 + 0.71 * v + 12.52 * w
        z = -3.42 + 8.8 * v
        kid(
            M(0, y, z, a=0.29 * sin(t * 6) * v, b=0.35 * cos(t * 4)),
            0,
            -0.91,
            1.07,
            1,
            arms=0.1 + 1.19 * E(34.71, 35.32),
        )
        if t < 36.51:
            papers(0, y + 2, z, v * 1.45)
        if t < 36.04:
            cam(
                (1.51 * sin(t * 2), 5.63 + w * 14, 8.89 + v * 6.76),
                (0, y + 2.8, z),
                1.59,
                0.117 * sin(8 * t),
            )
        else:
            cam(
                (6 * sin(t * 2), y + 12.11, z + 9.66),
                (0, y + 1.61, z),
                1.46,
                0.171 * cos(4 * t),
            )
    else:
        campus()
        y = 17 + 0.43 * sin(t * 3)
        v = E(38.28, 41.18)
        lift = E(47.31, 48.92)
        kid(
            M(-2.26, y, 5.71, b=-0.22, a=0.12 * sin(4 * t)),
            0,
            -0.64 if t < 44.32 or t > 47.25 else 0.48,
            1,
            1,
            arms=1.07,
            look=1,
            shut=peak(47.23, 0.075),
        )
        kid(
            M(
                2.22,
                4.18 + v * 12.87 + 0.29 * sin(t * 3 + 1) + 6 * lift,
                5.12,
                1.07,
                b=0.18,
                a=0.115 * cos(4 * t),
            ),
            1,
            0.72,
            1 + 0.47 * lift,
            0.72,
            arms=(0.91 * v, 1.23 * v),
            voice=44.83 < t < 47.56,
            look=-0.96,
        )
        if t < 41.38:
            cam((3.71, 9 + 12 * v, 15.02), (1.37, 7 + 12 * v, 5.12), 1.35)
        elif t < 43.43:
            cam((-0.93, 21.4, 10.48), (-2.26, y + 4.16, 5.71), 1.49)
        elif t < 47.57:
            cam(
                (1.07 + 0.52 * sin(3 * t), 21.68, 12.93 - 2.94 * E(43.6, 45.47)),
                (2.23, 21.48 + 0.27 * sin(t * 3 + 1) + 5.6 * lift, 5.12),
                1.6,
            )
        else:
            cam((0, 20, 22.32), (0, 20.13 + 2.55 * lift, 5), 1.34, 0.063 * sin(t * 5))


subs = """0 En mi escuela,
1.13 cada vez
1.8 que dices
2.32 una mentira,
3.25 te inflas
4.08 como un globo.
5.15 Por eso,
5.82 cuando la profesora
6.79 pregunta
7.36 ¿QUIÉN hizo
8.12 la tarea?
8.96 NADIE
9.44 levanta la mano.
10.67 La semana pasada,
11.82 un compañero
12.68 dijo que
13.18 su perro
13.85 se había comido
14.7 el cuaderno.
15.81 Tuvieron que
16.41 bajarlo del techo
17.41 con una escalera.
18.74 Hoy llegué
19.35 tarde al examen.
20.49 Le dije
20.93 a la profesora
21.71 que había
22.04 mucho tráfico.
23.14 Mis piernas
23.84 empezaron
24.47 a inflarse.
25.37 Le dije que
25.96 el autobús
26.58 se había averiado.
27.75 Mi barriga
28.34 duplicó
28.89 su tamaño.
29.67 Y cuando
30.14 me preguntó
30.86 si había estudiado…
32.34 le dije que
32.92 SÍ.
33.56 ¡Salí disparado
34.53 por la ventana!
35.79
36.13 Mientras flotaba
37.09 sobre la escuela,
38.36 vi que
38.68 la profesora
39.53 también
40.03 estaba subiendo.
41.43 Le pregunté
42.31 qué había dicho.
43.47 Y me respondió…
44.65
44.91 Tranquilo,
45.8 el examen
46.34 va a estar
46.8 FACILITO.
48.22"""


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
    )


def render(T):
    global t, objs
    t = T
    objs = [[], []]
    scene()
    im = draw()
    for v in [5.09, 13.11, 15.72, 18.67, 33.51, 36.04]:
        if abs(v - t) < 0.106:
            im = Image.blend(
                im, Image.new("RGB", (W, H), "#ffefc1"), 0.76 * (1 - abs(v - t) / 0.106)
            )
    start, msg = next(
        (float(l.split()[0]), l.partition(" ")[2])
        for l in reversed(subs.splitlines())
        if float(l.split()[0]) <= t
    )
    if msg and "clean" not in sys.argv:
        dr = ImageDraw.Draw(im)
        hi = msg in [
            "una mentira,",
            "te inflas",
            "NADIE",
            "su perro",
            "tarde al examen.",
            "mucho tráfico.",
            "a inflarse.",
            "duplicó",
            "SÍ.",
            "¡Salí disparado",
            "también",
            "FACILITO.",
            "¿QUIÉN hizo",
        ]
        size = int(W * (0.09 if hi else 0.077) * (1 + 0.08 * peak(start + 0.041, 0.05)))
        F = font(size)
        F = font(int(size * min(1, 0.811 * W / F.getlength(msg))))
        y = 0.756 if 23.07 < t < 25.29 else 0.692
        for offset in [0.0035, 0]:
            dr.text(
                (W * 0.488, H * (y + offset)),
                msg,
                font=F,
                anchor="mm",
                fill="#23132a" if offset else "#ffda23" if hi else "white",
                stroke_width=int(W * 0.0064),
                stroke_fill="#241832",
            )
    return im


if __name__ == "__main__":
    if "check" in sys.argv:
        sheet = Image.new("RGB", (1080, 2560))
        for i, v in enumerate(
            [
                0,
                1.04,
                1.84,
                2.34,
                3.46,
                4.79,
                5.46,
                7.51,
                8.43,
                9.12,
                9.84,
                10.45,
                11.6,
                12.68,
                13.68,
                14.61,
                16.35,
                17.98,
                18.88,
                19.7,
                20.88,
                22.5,
                23.51,
                24.91,
                26.38,
                27.92,
                28.55,
                29.34,
                30.52,
                31.62,
                32.43,
                33.1,
                33.71,
                34.44,
                35.29,
                36.54,
                37.58,
                38.64,
                39.81,
                40.97,
                41.76,
                43.1,
                44.35,
                45.14,
                46.21,
                47.14,
                47.91,
                48.88,
            ]
        ):
            sheet.paste(render(v).resize((180, 320)), (180 * (i % 6), 320 * (i // 6)))
        sheet.save("check.jpg", quality=94)
    else:
        for i in range(49 * 30):
            sys.stdout.buffer.write(render(i / 30).tobytes())
