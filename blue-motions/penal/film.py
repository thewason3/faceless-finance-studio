import moderngl as m, numpy as np, sys, random
from PIL import Image, ImageDraw, ImageFont
from math import *

W, H = 720, 1280
c = m.create_standalone_context(backend="egl")
f = c.simple_framebuffer((W, H))
f.use()
c.enable(m.DEPTH_TEST)
p = c.program(
    vertex_shader="""#version 330
in vec3 pos,nor,col;in mat4 model; uniform mat4 vp;out vec3 n,q,w,C;
void main(){w=(model*vec4(pos,1)).xyz;gl_Position=vp*vec4(w,1);n=mat3(model)*nor;q=pos;C=col;}""",
    fragment_shader="""#version 330
in vec3 n,q,w,C;uniform vec3 eye;uniform float t,space;out vec4 o;
void main(){
vec3 a=C,N=normalize(n),V=normalize(eye-w);float rim=pow(1.-abs(dot(N,V)),3.);
if(a.r<0.){
vec3 d=normalize(q);float u=atan(d.z,d.x)+t*.6,v=d.y;
float k=sin(4.*u+5.*v)+cos(9.*v-u)+sin(8.*u-13.*v)*.55+sin(23.*u+21.*v)*.22;
a=k>.46?vec3(.22,.87,.39):vec3(.03,.4,.98);
if(abs(v)>.91||sin(26.*v+sin(u*5.)*2.)+cos(6.*u+v*9.)>1.42)a=vec3(1);a+=rim*vec3(.2,.9,1.);
}
float l=dot(N,normalize(vec3(-.55,.83,.55)));
vec3 rgb=a*(vec3(.62,.64,.78)+max(l,0.)*vec3(.52,.47,.38)+N.y*.1)+rim*vec3(.08,.16,.24);
if(C.g<0.)rgb=vec3(C.x,abs(C.y),C.z);
if(C.b<0.){rgb=mix(vec3(.97,.9,.73),vec3(.04,.58,1.),smoothstep(-.16,.52,-V.y));rgb=mix(rgb,vec3(.025,.014,.11)+vec3(.21,.04,.33)*pow(.5+.5*sin(V.y*6.+V.x*4.+t*.35),5.),space);}
o=vec4(rgb,1);}""",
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


def cam(e, target, zoom=1.55):
    z = unit(np.subtract(e, target))
    x = unit(np.cross([0, 1, 0], z))
    y = np.cross(z, x)
    R = np.array([x, y, z])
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


def dude(G, keeper=False, kick=0, wow=0, arms=0):
    def B(*args):
        box(*args, g=G)

    shirt = "04e7bf" if keeper else gold
    B(0, 1.37, 0, 1.05, 0.95, 0.62, shirt)
    B(0, 1.02, 0, 1.06, 0.12, 0.63, black)
    B(0, 1.8, 0, 1.15, 0.2, 0.71, red)
    B(0, 1.47, 0.32, 0.18, 0.36, 0.03, black)
    B(-0.09, 1.6, 0.32, 0.15, 0.1, 0.04, black)
    for i in (-1, 1):
        L = G @ M(i * 0.275, 0.95, 0, r=-kick * i)
        box(0, -0.23, 0, 0.51, 0.52, 0.56, black, g=L)
        box(0, -0.59, 0, 0.43, 0.35, 0.43, white, g=L)
        box(0, -0.8, 0.07, 0.52, 0.28, 0.75, red, g=L)
        box(0, -0.906, 0.07, 0.53, 0.07, 0.76, white, g=L)
        L = G @ M(
            i * 0.73,
            1.69,
            0,
            r=-1.17 * (1 - ease((t - 18) * 2))
            if keeper and t >= 16
            else i * kick * 0.7,
            a=i * (0.17 + arms + 0.13 * sin(t * 6)),
        )
        for y, h, k in [
            (-0.17, 0.55, shirt),
            (-0.55, 0.32, skin),
            (-0.8, 0.29, white if keeper else black),
        ]:
            box(0, y, 0, 0.42, h, 0.53, k, g=L)
    G = G @ M(0, 2.43, 0, r=0.08 * sin(t * 5), b=0.14 * sin(t * 4))
    B(0, 0, 0, 1.42, 1.24, 1.22, skin)
    B(0, 0.55, 0, 1.55, 0.38, 1.34, black)
    for i in range(5):
        B((i - 2) * 0.31, 0.4 + 0.09 * sin(i * 4), 0.6, 0.32, 0.28, 0.22, black)
    B(0, 0.82, 0, 1.58, 0.37, 1.41, blue if keeper else red)
    B(-0.16, 0.68, -0.27, 1.9, 0.13, 1.87, blue if keeper else red)
    B(0, 0.84, 0.72, 0.4, 0.17, 0.035, white)
    for i in (-1, 1):
        B(i * 0.34, -0.045, 0.62, 0.39, 0.41, 0.14, white, 1)
        B(i * 0.31, -0.045, 0.674, 0.21, 0.29, 0.1, black, 1)
        B(i * 0.31 - 0.04, 0.02, 0.723, 0.065, 0.07, 0.025, white, 1)
        box(
            0,
            0,
            0,
            0.42,
            0.075,
            0.075,
            black,
            g=G @ M(i * 0.34, 0.18, 0.72, a=i * (0.24 - wow * 0.52)),
        )
        B(i * 0.53, -0.265, 0.616, 0.2, 0.065, 0.02, "f56b57")
    B(0, -0.365, 0.62, 0.56 - wow * 0.24, 0.19 + 0.21 * wow, 0.06, black, 1)
    if wow < 0.5:
        B(0, -0.33, 0.651, 0.41, 0.08, 0.012, white)
    else:
        B(0, -0.46, 0.649, 0.21, 0.12, 0.015, red, 1)


def ball(x, y, z, r, earth=False):
    G = M(x, y, z, r, r=t * 5, b=t * 3)
    if earth:
        box(x, y, z, r, r, r, (-1, 0, 0), 1)
        return
    box(0, 0, 0, 1, 1, 1, white, 1, G)
    for i in range(12):
        v = (i + 0.5) / 6 - 1
        u = i * 2.4
        box(
            0.398 * cos(u) * sqrt(1 - v * v),
            0.398 * v,
            0.398 * sin(u) * sqrt(1 - v * v),
            0.34,
            0.34,
            0.34,
            black,
            1,
            G,
        )


def field():
    random.seed(44)
    box(0, -0.16, 0, 110, 0.25, 110, "158c75")
    for i in range(-8, 9):
        box(0, -0.05, i * 3, 32, 0.1, 3, "19cd80" if i % 2 else "14b979")
    for i in [-1, 1]:
        box(i * 6, 0.01, -5, 0.12, 0.02, 14, white)
        box(i * 4, 2, -11, 0.2, 4, 0.22, white)
    box(0, 0.01, 2, 12, 0.02, 0.12, white)
    box(0, 4, -11, 8.2, 0.2, 0.22, white)
    for i in range(21):
        box(i * 0.4 - 4, 2, -11.3, 0.035, 4, 0.035, white)
    for i in range(11):
        box(0, i * 0.4, -11.3, 8, 0.035, 0.035, white)
    for i in range(50):
        a = i * 2.4
        d = 25 + i * 0.66
        x, z = d * sin(a), d * cos(a)
        h = random.uniform(9, 38)
        if z > 0 and abs(x) < z * 0.65 + 4:
            continue
        box(
            x,
            h / 2,
            z,
            6,
            h,
            6,
            random.choice(["5357b3", "35559b", "415fa1", "9a67bd"]),
        )
        box(x, h, z, 6.3, 0.62, 6.3, "c7daff")
        for j in range(1, int(h / 2)):
            box(x, j * 2, z, 6.05, 0.76, 6.05, "72dfff" if j % 4 else "ffe08b")
    for i in range(22):
        x = (-1) ** i * 14
        z = i * 2 - 21
        box(x, 1, z, 0.4, 2, 0.4, "6e3740")
        box(x, 2.8, z, 2.7, 2.6, 2.6, "95ef34")


objs = [[], []]
field()
static = objs


def sat(x):
    return min(1, max(x, 0))


def ease(x):
    return 0.5 - 0.5 * cos(pi * sat(x))


def render(T):
    global t, objs
    t = T
    space = t < 2 or t >= 11
    objs = [[], []] if space else [static[0].copy(), []]
    f.clear()
    p["space"].value = float(space)
    p["t"].value = t
    box(0, 0, 0, 1500, 1500, 1500, (0, 0, -1))
    if space:
        random.seed(6)
        for i in range(900):
            x = random.uniform(-100, 100)
            y = random.uniform(-120, 120)
            r = random.uniform(0.045, 0.48)
            box(x, y, -85, r, r, 0.1, (0.7, -0.92, 1))
    if t < 2 or 11 <= t < 16:
        u = t if t < 2 else t - 14
        k = ease((u - 0.24) * 3) - ease((u - 0.67) * 2)
        dude(
            M(0, 0.09 * sin(t * 4), 0, b=0.1),
            kick=1.65 * k,
            wow=float(u < 0.2),
            arms=0.7,
        )
        v = sat((u - 0.44) / 1.55)
        ball(
            0.47 * (1 - v),
            0.62 + 1.13 * v + 0.39 * sin(v * pi),
            1.23 + v * 4.8,
            1.21,
            True,
        )
        if u < -1.4:
            cam((0.5, 2.4, 2.95 + (u + 3) * 0.82), (0, 2.25, 0))
        elif u < 0:
            cam((2.35 + u, 1.25, 4.4), (0, 1.37, 0.5))
        else:
            cam((0.24 * sin(u * 3), 1.55, 5.92 - 0.1 * u), (0, 1.54, 0.5))
    elif t < 5:
        u = t - 2
        v = sat((u - 1.35) / 1.4)
        k = ease((u - 1.05) * 3) - ease((u - 1.5) * 2)
        dude(M(0, 0, 1 + max(0, 1.3 - u) * 2, b=pi), kick=1.4 * k, arms=0.37)
        dude(
            M(-2 * sin(v * pi * 0.6), sin(v * pi), -10, a=0.8 * v),
            True,
            arms=1 + v,
            wow=1,
        )
        ball(-0.31 + 3.3 * v, 0.5 + 1.8 * v + sin(v * pi), -0.26 - 11.6 * v, 1)
        if u < 1.42:
            cam((-2.05 + u * 0.37, 2, 6.8 - u * 0.88), (0, 1.55, -1))
        else:
            cam((1 + v * 1.95, 1.22 + v, 3 - 10.4 * v), (2.65 * v, 1.85, -10))
    elif t < 11:
        j = 0 if t < 7 else int((t - 7) / 0.8) + 1
        u = t - 5 if not j else (t - 7) % 0.8
        s = 2**j * (1 + ease(u * 2.6))
        dude(
            M(0, 0, 0, s), kick=0.3 * sin(t * 9), arms=1.9 * ease(u * 3), wow=int(j > 2)
        )
        box(0, 0.04, 0, 2.1 * s, 0.03, 1.06 * s, "106755", 1)
        ball(-1.55, 0.52, 1, 1)
        cam(
            (
                s * 1.06 * sin(t * 3),
                s * (1.5 + 0.44 * sin(t * 4)),
                s * (4.2 - 0.5 * ease(u)),
            ),
            (0, s * 1.59, 0),
        )
        for i in range(34):
            a = i * 2.4
            v = (u + i * 0.038) % 1
            box(
                s * sin(a) * (1 + v),
                s * 3 * v,
                -abs(s * cos(a) * (1 + v)),
                0.055 * s,
                0.21 * s,
                0.055 * s,
                (1, -0.92, 0.22),
            )
    else:
        u = t - 16
        v = ease(u / 1.1)
        s = 100 ** ease((u - 2.15) / 2.15)
        for i in range(23):
            box(i * 0.4 - 4.4, 2, -1, 0.018, 4, 0.03, blue)
            box(0, i * 0.18, -1, 9, 0.017, 0.03, blue)
        box(0, 4, -1, 9, 0.15, 0.2, white)
        dude(M(0, 0, 0, s), True, arms=0.5 + 0.88 * ease((u - 2) * 2), wow=int(u < 2))
        ball(0, 1.36, 4 - 2.84 * v, 1.05, True)
        cam((0.7 * sin(u * 3), 1.54 * s, 5.15 * s), (0, 1.62 * s, 0))
    for (buf, vao), rows in zip(meshes, objs):
        if rows:
            buf.write(np.asarray(rows, "f"))
            vao.render(instances=len(rows))
    im = Image.frombytes("RGB", (W, H), f.read(components=3)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    D = ImageDraw.Draw(im)
    lines = [
        (0, "¡LE DI UNA|PATADA A LA TIERRA!"),
        (2, "EN MI CIUDAD|CADA GOL..."),
        (4.66, "¡DUPLICA|TU TAMAÑO!"),
        (7, "¡METÍ OTRO!"),
        (7.8, "Y OTRO..."),
        (8.6, "Y OTRO..."),
        (9.4, "PERDÍ LA CUENTA"),
        (11, "HASTA QUE MIRÉ|HACIA ABAJO..."),
        (12.6, "¿ESA ES|LA TIERRA?"),
        (14, "¡ÚLTIMO PENAL!"),
        (16, "¡LA ATAJÓ!"),
        (17.33, "SE ME OLVIDÓ|UN DETALLE..."),
        (19, "CADA PARADA|LO HACE 100 VECES"),
        (20.55, "¡MÁS GRANDE!"),
    ]
    start, msg = [r for r in lines if t >= r[0]][-1]

    def label(s, y, size, col):
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size
        )
        if font.getlength(s) > 642:
            font = font.font_variant(size=int(size * 642 / font.getlength(s)))
        for off in [6, 0]:
            D.text(
                (360, y + off),
                s,
                font=font,
                fill=col if not off else "#140e26",
                stroke_width=7,
                stroke_fill="#140e26",
                anchor="mm",
            )

    a = msg.split("|")
    for i, l in enumerate(a):
        label(
            l,
            978 + i * 78,
            int(
                (72 if i == len(a) - 1 else 55)
                * (1 + 0.13 * sin(pi * sat((t - start) * 4)))
            ),
            "#ffe324" if i == len(a) - 1 else "white",
        )
    if 5 <= t < 11:
        label("×" + str(2 ** (j + 1)), 127, 85, "#24ffed")
    if 18.25 < t < 22:
        label("×100", 124, 94, "#ff415d")
    return im


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sheet = Image.new("RGB", (900, 1280))
        for i, T in enumerate(
            [0, 1.6, 2, 3, 4, 4.6, 5, 6, 7, 8, 9, 10.8, 11, 13, 16, 19.6]
        ):
            sheet.paste(render(T).resize((225, 320)), (225 * (i % 4), 320 * (i // 4)))
        sheet.save("check.jpg", quality=92)
    else:
        for i in range(528):
            sys.stdout.buffer.write(render(i / 24).tobytes())
