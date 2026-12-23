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
uniform bool shadow;
uniform sampler2D world;
uniform vec4 earth;
uniform float clockT;
uniform vec3 sky_bot,sky_top,fog_col,eye;
uniform sampler2DShadow depth;
in vec3 N,C,P,Q,MP,light;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),rgb;
 if(C.x<0.){
 if(earth.w>0.){
 vec2 uv=gl_FragCoord.xy/vec2(SIZE);
 vec2 xy=(uv-earth.xy)*vec2(.5625,1.)/earth.z;
 float d=length(xy); float r=abs(1.-d);
 vec2 a=uv*vec2(181.,322.)+vec2(clockT*1.92,clockT*.21);
 float h=fract(sin(dot(floor(a),vec2(17.7,3.1)))*8431.);
 rgb=vec3(.012,.023,.113)+vec3(.14,.061,.28)*exp(-6.*abs(uv.y-uv.x*.46-.43));
 rgb+=vec3(.24,.7,1.)*exp(-r*28.);
 rgb+=step(.988,h)*(1.-smoothstep(.06,.39,length(fract(a)-.5)))*(.6+.35*sin(h*1480.+clockT*3.));
 if(d<1.){
 vec3 o=vec3(xy,sqrt(1.-d*d));
 vec2 ll=vec2(.293+atan(o.x,o.z)/6.283+clockT*.0015,.5-asin(o.y)/3.14159);
 vec3 tex=texture(world,ll).rgb;
 rgb=tex*(.33+.79*max(0.,dot(o,normalize(vec3(-.7,.68,1.)))))+vec3(.23,.74,1.)*pow(1.-o.z,3.);
 }
 } else {
  rgb=mix(sky_bot,sky_top,smoothstep(-.31,.78,-v.y));
  float sun=length(v+normalize(vec3(-.25,.21,-1.)));
  rgb+=vec3(1.,.59,.18)*(.34*exp(-5.*sun)+.96*(1.-smoothstep(.064,.069,sun)));
 }}else if(C.g<0.)rgb=abs(C)*1.14;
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
  if(MP.z>6.5 && abs(n.y)<.6){
    vec2 a=fract(vec2(P.x+P.z,P.y*.66));
    rgb=mix(rgb,vec3(.076,.24,.45)+.25*max(n.x,n.z),step(.16,a.x)*step(.23,a.y));
  }
  rgb=mix(rgb,fog_col,.8*smoothstep(20.,102.,d));
 }
 vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(rgb*(1.065-.39*dot(a,a)),1.);
}"""
sphere = m._sphere_mesh
m._sphere_mesh = lambda *_: sphere(12, 9)


class Set(m.StudioV2):
    def box(self, *a, **kw):
        if getattr(self, "keeper", False):
            if a[3:6] == (0.32, 0.52, 0.34):
                self.skip = True
            if a[3:6] == (1.06, 1.04, 1.02):
                self.skip = False
            if self.skip:
                return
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


from pathlib import Path
import json

cv2.setNumThreads(1)
SECONDS = 53.4


def atlas():
    # Natural Earth 1:110m land, sea, clouds and coastal shallows.
    w, h = 2048, 1024
    land = np.zeros((h, w), np.uint8)
    for item in json.loads(Path(__file__).with_name("tierra.geojson").read_text())[
        "features"
    ]:
        poly = item["geometry"]["coordinates"]
        cv2.fillPoly(
            land,
            [np.int32((np.array(r) * [1, -1] + [180, 90]) * w / 360) for r in poly],
            255,
        )
    rng = np.random.default_rng(39)
    cloud = sum(
        cv2.resize(
            rng.standard_normal((k, 2 * k)).astype("f"),
            (w, h),
            interpolation=cv2.INTER_CUBIC,
        )
        * (12 / k) ** 0.47
        for k in [12, 24, 48, 96, 192, 384, 768]
    )
    y, x = np.indices(land.shape, dtype="f")
    cloud = cv2.remap(
        cloud,
        x + 27 * np.sin(y * 0.037 + x * 0.009),
        y + 9 * np.sin(x * 0.034 + y * 0.043),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_WRAP,
    )
    surf = np.where((land > 100)[:, :, None], [52, 179, 116], [8, 82, 214]) + np.clip(
        cloud[:, :, None] * 13, -20, 28
    )
    surf += cv2.GaussianBlur(land, (29, 29), 6)[:, :, None] * [0.15, 0.16, 0.08]
    pix = np.uint8(
        np.clip(surf + np.maximum(0, cloud[:, :, None] - 0.52) * 115, 0, 255)
    )
    tex = s.ctx.texture((w, h), 3, pix.tobytes())
    tex.build_mipmaps()
    tex.use(1)
    s.prog["world"].value = 1
    return tex


globe = atlas()


def earth(x=0.5, y=0.28, r=0.41):
    s.prog["earth"].value = (x, y, r, 1)


def blue(g=I, mood=0.7, arms=(0, 0), kick=0, tilt=0, yaw=0, suit=False):
    actor(
        g,
        mood=mood,
        arms=arms,
        kick=kick,
        tilt=tilt,
        yaw=yaw,
        look=0.44 * sin(3 * t),
        lean=0.15 * kick,
    )
    if suit:
        B(0, 1.94, -0.55, 1.24, 1.61, 0.73, "ebfaff", g=g)
        B(0, 1.91, 0.359, 1.06, 0.76, 0.117, "f9ffff", g=g)
        B(0, 2, 0.43, 0.72, 0.38, 0.09, navy, g=g)
        for j in [-1, 1]:
            B(0.21 * j, 2, 0.49, 0.17, 0.13, 0.05, aqua if j > 0 else warm, g=g)
            B(0.61 * j, 3.08, 0, 0.23, 0.68, 0.87, "f6ffff", g=g)
            B(0.72 * j, 3.08, 0, 0.08, 0.4, 0.53, aqua, g=g)
            B(0.59 * j, 1.88, -0.68, 0.26, 1.44, 0.46, "98d6f8", g=g)
        B(0, 2.51, 0.06, 1.37, 0.14, 1.12, "c7f6ff", g=g)


def keeper(x=0, cross=0, jump=0):
    g = M(x, 0.02 + jump, -4.93, a=-jump * 0.45)
    s.keeper = True
    s.skip = False
    actor(
        g,
        k=1,
        mood=-0.88 + 1.79 * cross,
        tilt=0.09 * sin(t * 6),
        yaw=0.31 * sin(5 * t),
        look=0.95,
    )
    s.keeper = False
    B(0, 1.8, 0.32, 0.98, 0.21, 0.07, "191336", g=g)
    for j in [-1, 1]:
        elbow = (j * (1.03 - 0.5 * cross), 1.59 + 0.59 * jump, 0.2 + 0.25 * cross)
        end = (
            j * (1.51 - 1.97 * cross),
            1.98 + j * 0.16 * cross + 1.47 * jump,
            0.42 + 0.39 * cross,
        )
        line((j * 0.65, 2.27, 0), elbow, 0.37, "ff631c", g)
        line(elbow, end, 0.316, navy, g)
        B(*end, 0.49, 0.43, 0.46, "f9ffff", g=g)
        B(end[0], end[1], end[2] + 0.235, 0.32, 0.16, 0.04, "fa3e41", g=g)


def clouds(y=0, z=0):
    for i in range(31):
        x = (-1) ** i * (4 + i % 8 * 2.7)
        for j in range(3):
            B(
                x + j * 2,
                y + sin(i * 7) * 5 + j % 2,
                z + (i * 11 % 39) - 29,
                6,
                2 + j % 2 * 1.6,
                5,
                "fffafa",
                1,
            )


def rocket(g, flame=0):
    def part(x, y, z, w, h, d, k, mesh=0):
        B(x, y, z, w, h, d, k, mesh, g)

    part(0, 0, 0, 2.13, 6.7, 2.13, "eef9ff")
    part(0, 3.1, 0, 2.17, 1.18, 2.17, "f02a39")
    for i in range(6):
        part(0, 3.8 + i * 0.29, 0, 2 - 0.31 * i, 0.33, 2 - 0.31 * i, "f82837")
    part(0, 1, 1.07, 1.54, 1.54, 0.2, navy, 1)
    part(0, 1, 1.17, 1.24, 1.24, 0.15, aqua, 1)
    for j in [-1, 1]:
        part(j * 1.41, -1.65, 0, 0.72, 4.36, 1.17, "ff7d12")
        part(j * 1.45, 0.54, 0, 0.72, 1, 1.11, "ffdb34", 1)
        part(j * 1.76, -3, 0, 0.77, 1.85, 0.51, "df173b")
    for i in [-1, 0, 1]:
        part(i * 1.37, -3.84, 0, 0.85, 0.73, 0.95, navy)
        if flame:
            l = (2.98 + 0.55 * cos(t * 36 + i)) * flame
            part(i * 1.37, -4.05 - l * 0.49, 0, 0.79, l, 1, (1, -0.32, 0.05), 1)
            part(
                i * 1.37,
                -4.1 - l * 0.33,
                0.32,
                0.54,
                l * 0.77,
                0.64,
                (1, -0.94, 0.48),
                1,
            )
    for i in range(3):
        part(0, -0.55 - i * 0.81, 0, 2.18, 0.23, 2.17, [navy, "e42a43", navy][i])


def jet(g):
    def part(x, y, z, w, h, d, k, msh=0):
        B(x, y, z, w, h, d, k, msh, g)

    part(0, 0, 0, 3.72, 3.91, 20, cream, 1)
    part(0, -0.4, 0, 3.81, 1.7, 19.8, "1479eb", 1)
    part(0, 0.73, 8.59, 1.92, 0.66, 1.21, navy, 1)
    part(0, 2, -7.94, 0.4, 5.2, 2.64, "ef344f")
    for j in [-1, 1]:
        part(j * 6, 0, 0, 10.8, 0.38, 4.84, "e0f4ff")
        part(j * 11.23, 0.3, 0, 0.25, 1.01, 4.82, "fb3245")
        part(j * 3, 0.3, -7.24, 4.8, 0.21, 2.1, "2080ef")
        for i in range(9):
            part(
                j * 1.77 * sqrt(1 - ((i - 4) / 8) ** 2),
                0.51,
                (i - 4) * 1.25,
                0.22,
                0.54,
                0.47,
                navy,
            )
        for d in [4, 8]:
            part(j * d, -1.21, 0.6, 2.1, 2.1, 4, "086dd8")
            part(j * d, -1.21, 2.62, 1.87, 1.87, 0.22, navy, 1)
            for i in range(4):
                B(
                    0,
                    0,
                    0,
                    0.13,
                    1.68,
                    0.1,
                    "8592bf",
                    g=g @ M(j * d, -1.21, 2.76, a=i * 0.78 + t * 11),
                )


@lru_cache
def stadium():
    old = s.objs
    s.objs = [[], [], []]
    q(0, -0.33, 8, 49, 0.62, 64, "159e65")
    for i in range(15):
        q(0, -0.016, i * 4 - 20, 36, 0.025, 3.98, ["16bb68", "1aa960"][i % 2])
    for j in [-1, 1]:
        q(j * 16, 0.01, 10, 0.16, 0.02, 48, cream)
        q(j * 10, 0.01, -2, 0.14, 0.02, 8, cream)
        q(0, 0.01, 10 + 16 * j, 32, 0.02, 0.17, cream)
    q(0, 0.01, 2, 20, 0.02, 0.15, cream)
    for i in range(48):
        a = i * pi / 24
        line(
            (5 * cos(a), 0.015, 10 + 5 * sin(a)),
            (5 * cos(a + pi / 24), 0.015, 10 + 5 * sin(a + pi / 24)),
            0.12,
            cream,
        )
    for g in [
        M(0, 0, -13),
        M(0, 0, 33, b=pi),
        M(20, 0, 10, b=pi / 2),
        M(-20, 0, 10, b=-pi / 2),
    ]:
        for i in range(7):
            q(0, i * 0.84, -i, 46, 1, 1.1, navy, g=g)
            for h in range(48):
                q(
                    h * 0.93 - 22,
                    i * 0.84 + 0.78,
                    -i,
                    0.72,
                    0.53 + 0.43 * cos(h * 67 + i),
                    0.75,
                    ["ef2656", cream, "1ccafc", "ffbf16", "2664fb"][
                        int(100 * sin(i * 8 + h * 39)) % 5
                    ],
                    g=g,
                )
        for i in range(10):
            q(i * 4.48 - 20, 6.24, -6, 4.46, 0.87, 1.5, [aqua, navy][i % 2], g=g)
        for j in [-1, 1]:
            q(j * 13, 7, -7, 0.35, 14, 0.36, navy, g=g)
            q(j * 13, 14, -7, 6, 2.45, 0.48, navy, g=g)
            for i in range(12):
                q(
                    j * 13 + i % 6 - 2.5,
                    13.48 + i // 6,
                    -6.72,
                    0.83,
                    0.82,
                    0.12,
                    (1, -0.99, 0.88),
                    g=g,
                )
    for i in range(55):
        a = i * 2.4
        r = 44 + i % 4 * 6
        h = 9 + 22 * (0.5 + 0.5 * sin(27 * i))
        x = r * cos(a)
        z = 10 + r * sin(a)
        q(x, h * 0.5, z, 7, h, 7, ["58a2bc", "d7def6", "b27991"][i % 3], tex=7)
        q(x, h + 0.77, z, 4, 1.54, 4, navy)
        q(x, h + 2.5, z, 0.25, 4, 0.25, cream)
    arr = s.objs
    s.objs = old
    return arr


def field():
    for a, b in zip(s.objs, stadium()):
        a.extend(b)
    goal()
    for i in [-1, 1]:
        B(6, 2.47 + i * 0.28, -6, 0.328, 0.086, 0.33, navy)


def speed(amount, hot=False):
    for i in range(34):
        a = i * 2.4
        r = 2.65 + (i % 8) * 0.68
        q(
            cos(a) * r,
            sin(a) * r,
            ((i * 7 + amount * 39) % 14) - 14,
            0.026,
            0.026,
            2.71,
            warm if hot else aqua,
        )


def strike(g, u, suit=False):
    k = E(-0.08, 0.22, u) * (1 - E(0.22, 0.71, u))
    windup = E(-0.65, -0.27, u) * (1 - E(-0.27, -0.03, u))
    g = g @ M(0, 0.03 * windup, 0, b=-0.27 * windup, r=-0.12 * windup)
    blue(g, 0.31, (-0.42 - k, 0.48 * k), k, 0.13, 0.13 * cos(5 * u), suit)


def shot(u):
    global t, label, hud
    t = u
    label = ""
    hud = None
    s.clear()
    s.objs.append([])
    s.set_sky((1, 0.78, 0.54), (0.13, 0.31, 0.87), (0.84, 0.78, 0.94))
    s.prog["clockT"].value = t
    s.prog["earth"].value = (0, 0, 1, 0)
    if t < 4.52:
        v = E(0.04, 1.62, t)
        earth(0.54 + 0.12 * sin(t), 0.26, 0.51 + 0.045 * t)
        rocket(M(1.61 - 0.29 * t, 3.6 + 0.74 * t, -5, 0.72, a=-0.47 + 0.08 * t), 0.72)
        blue(
            M(-0.42, 0.43 + 0.21 * sin(3 * t), 0, a=0.11 * cos(2 * t)),
            -0.8 + 1.72 * E(0.52, 2, t),
            (-1.5 + 0.66 * sin(3 * t), -2.32 + 0.41 * cos(t * 4)),
            0.71,
            0.11 * sin(t * 4),
            0.21 * cos(3 * t),
            True,
        )
        ball(
            0.34 + 0.38 * v + 0.23 * sin(2 * t),
            2.35 - 0.46 * v + 0.38 * cos(3 * t),
            3.11 - 1.78 * v,
            0.56,
            4 * t,
        )
        cam(
            (0.65 * sin(1.5 * t), 2.98, 5.42 + 1.52 * v - 0.84 * E(2.48, 4.53, t)),
            (0, 2.84, 0),
            1.7,
            0.19 * cos(1.7 * t),
        )
    elif t < 16.03:
        field()
        high = t >= 8.93
        h = 48 if high else 10
        z = 18
        key = 14.38 if high else 7.39
        end = 15.12 if high else 8.05
        a = t - key
        label = ("100 METROS" if high else "10 METROS") if a < 0 else ""
        q(0, h * 0.5, 22, 6, h, 6, "6498bc" if high else navy, tex=7 if high else 0)
        q(0, h - 0.25, 20, 6, 0.5, 6.52, "f18b27")
        for j in [-1, 1]:
            q(2.85 * j, h + 0.55, 20, 0.13, 1.21, 6.1, navy)
            q(2.86 * j, h + 1.26, 20, 0.17, 0.18, 6.3, aqua)
        strike(M(0, h, 18, b=pi), a)
        v = sat(a / (end - key))
        dst = 4.66 if high else -4.82
        pos = (
            -0.25 + (dst + 0.25) * v,
            h + 0.49 + 2.42 * v - (h - 0.4) * v * v,
            17.02 - 23.88 * v,
        )
        if t > end:
            b = t - end
            pos = (dst, 3.31 - 3 * b * b, -6.86 - 0.53 * sin(7 * b))
            sparks(pos, b, 44)
        ball(*pos, 0.47, t * 3 + v * 17)
        keeper(-dst * 0.42 * E(key, end, t), jump=sin(v * pi) * 0.61)
        if a >= (0.694 if high else 0.44):
            cam(
                (dst * 0.42, 3.85, 4.13 - 2 * v),
                (dst * 0.87, 2.89, -6),
                1.67,
                0.13 * cos(t * 7),
            )
        elif a >= 0.015:
            cam((pos[0] + 2, pos[1] + 2, pos[2] + 4), pos, 1.55, 0.22 * v)
        elif not high:
            v = E(4.43, 7.15, t)
            cam(
                (7.42 - 3.2 * v, 16 - 4.4 * v, 6.1 + 9.8 * v),
                (0, h + 1.61, 18),
                1.65,
                0.12 * sin(t * 2),
            )
        elif t < 11.83:
            v = E(8.88, 11.91, t)
            cam(
                (12 - 10 * v, 52 + 17 * v, 10 + 17 * v),
                (0, h + 1 - 8 * v, 17),
                1.6,
                -0.22 + 0.44 * v,
            )
        elif t < 13.44:
            cam((0, h + 3, 17.46), (2.52 * (t - 11.83), 0, -6), 1.31, 0.06 * sin(t * 4))
            hud = 0.5 + 0.08 * sin(t * 3)
        else:
            cam((-5.81, 50.31, 15.74 - 0.61 * sin(t * 6)), (-0.15, 49.36, 17.4), 1.61)
    elif t < 18.53 or 29.32 <= t < 31.62:
        field()
        v = t - 16 if t < 20 else t - 29.32
        blue(
            M(0, 0, 2),
            -0.54 + 1.52 * E(0.42, 1.48, v),
            (-0.2, -2.35 * E(0.31, 1.3, v)),
            tilt=-0.24 * E(1, 2, v),
            yaw=0.29 * sin(3 * v),
        )
        if t > 20:
            rocket(M(2.64, 5, -0.3, 0.88))
        push = E(30, 31.62, t)
        cam(
            (0.92 * cos(t * 2), 3.13 + push, 5.12 + 0.72 * v + 3 * push),
            (1.13 * push, 2.96 + push, 2),
            1.82,
            0.068 * sin(t * 4),
        )
    elif t < 25.86:
        v = t - 18.53
        s.set_sky((0.97, 0.89, 0.83), (0.04, 0.32, 0.87), (0.68, 0.91, 1))
        clouds(-6.4, v * 4 - 16)
        jet(M(-7, -0.2, 0))
        if t < 25.1:
            blue(
                I,
                0.56 - 1.4 * E(23, 24.1, t),
                (-0.13, -1.81 * E(22.66, 24, t)),
                tilt=0.25,
                yaw=0.28 * sin(t * 5),
            )
        else:
            strike(I, t - 25.75)
        ball(0.25, 0.47, 1 + max(0, t - 25.75) * 19, 0.46, t * 3)
        if v < 2.51:
            cam(
                (-12 + v * 5, 5 + sin(t), 23 - v * 4.1),
                (-6 + v, 0, 1),
                1.14,
                0.37 * cos(v),
            )
        elif v < 4.4:
            cam((2.56, 7.4 + v, 6 - v), (0, 0, 0), 1.81, -0.28)
            label = "10.000 METROS"
        elif t < 24.95:
            cam((0.72 * sin(t * 4), 3.11, 3.1 + 0.48 * cos(t * 3)), (0, 2.91, 0), 1.92)
        else:
            cam((3.16, 1.52, 3.8), (0, 1.51, 0), 1.51, 0.27)
    elif t < 26.67 or 46 <= t < 48.77:
        v = E(25.86, 26.68, t) if t < 27 else E(46, 48.77, t)
        field()
        clouds(52 - 67 * v, 4)
        pos = (6 * v, 68 - 62 * v, 13 - 14 * v)
        ball(*pos, 0.51, t * 18)
        cam(
            (pos[0] + 0.72, pos[1] + 3.34, pos[2] + 0.77),
            (pos[0], pos[1] - 2.1, pos[2] - 0.86),
            1.76,
            0.58 * sin(6 * v),
        )
        if t > 46:
            for i in range(20):
                a = i * 2.4
                B(
                    pos[0] + cos(a) * 0.56,
                    pos[1] + 0.48 + 0.34 * sin(i + t * 18),
                    pos[2] + 0.54 * sin(a),
                    0.055,
                    0.94,
                    0.055,
                    warm,
                    1,
                )
    elif t < 29.32 or t >= 48.77:
        field()
        last = t > 40
        hit = 50.63 if last else 27.02
        a = t - hit
        cross = E(51.48, 52.36, t)
        keeper(
            2.98 if last else 1.7,
            cross,
            jump=0.27 * E(hit - 0.7, hit, t) * (1 - E(hit, hit + 0.32, t)),
        )
        v = sat(-a / (1.86 if last else 0.36))
        pos = (6 - 1.66 * v, 2.47 + 4.76 * v, -5.37 + 10 * v)
        if a > 0:
            pos = (6 - 1.3 * a, 2.47 + 2 * a - 4.87 * a * a, -5.37 + 8 * a)
            if a < 0.65:
                sparks((6, 2.47, -5.7), a, 45)
        if a < 0.93:
            ball(*pos, 0.49, t * 3 + v * 11)
        if a < 0.38:
            cam(
                (pos[0] - 2.1, pos[1] + 0.43, pos[2] + 3.17),
                (pos[0], pos[1] - 0.14, pos[2] - 0.22),
                1.62,
                0.11 * sin(t * 6) + 0.083 * sin(a * 82) * exp(-abs(a) * 8),
            )
        elif last:
            v = E(0.39, 2.72, a)
            cam(
                (4.57 - 1.6 * v, 2.66, -0.04 - v * 1.55),
                (3.46 - 0.46 * v, 2.4, -5),
                1.74,
                0.046 * cos(7 * t),
            )
        else:
            cam((2.1, 2.51, 4.82 - 1.54 * a), (4.04, 2.46, -6), 1.62, -0.11)
    elif t < 35.51:
        v = t - 31.62
        h = 4.41 + v * v * 4.6
        if v < 2.38:
            field()
        if v > 1.87:
            clouds(h + 8 - (v - 2) * 15)
        if v > 2.95:
            earth(0.4, -0.6, 1.21 - 0.18 * (v - 3))
        rocket(M(0, h, 2, a=-0.11 * v), min(1, 0.31 + v))
        for i in range(37):
            w = (i * 0.173 + t * 1.4) % 1
            B(
                sin(i) * w * 3,
                h - 4 - 7 * w,
                2 + cos(i) * 2 * w,
                1 + 2 * w,
                1 + 2 * w,
                1 + 2 * w,
                "ffdcc1",
                1,
            )
        cam(
            (6 * cos(2 * v), h - 2 + 3 * sin(v), 16 + 2 * cos(v)),
            (0, h, 2),
            1.47,
            0.13 * sin(t * 3),
        )
        if v > 2:
            label = f"{int(100*E(2,3.48,v))} KM"
    elif t < 42.79:
        v = t - 35.51
        earth(0.47 + 0.07 * sin(t), 0.17, 0.51)
        label = "100 KM" if t < 38.04 else ""
        rocket(M(-2.8, 2, -5, 0.68, a=0.51), 0.31)
        k = E(41.43, 42.34, t)
        strike(
            M(0, 0.14 * sin(3 * v), 0, b=-0.27, a=0.13 * sin(v * 2)), t - 42.34, True
        )
        ball(
            0.65 - 0.13 * k,
            1.16 - 0.67 * k + 0.15 * sin(3 * v),
            0.98 + max(0, t - 42.34) * 9,
            0.5,
            2 * t,
        )
        if t < 38:
            cam((1.25 * cos(2 * v), 2.48, 7 - v), (0, 2.21, 0), 1.63, 0.27 * cos(2 * v))
        elif t < 40.6:
            earth(0.55, 0.47, 0.39)
            hud = 0.5 + 0.21 * (1 - E(38.1, 40.28, t))
            cam((0, 3, 6), (0, 3, 12))
        else:
            cam(
                (2.4 + 2 * k, 1.61, 4.74 - 0.92 * k),
                (0.28, 1.69, 1),
                1.44,
                0.15 * sin(t * 3),
            )
    else:
        v = t - 42.79
        earth(0.52, 0.44, 0.3 + 0.47 * v)
        speed(v, True)
        ball(0, 0, 0, 0.69, t * 10)
        for i in range(59):
            a = i * 2.4
            w = (t * 3.52 + i * 0.174) % 1
            r = 0.65 + w * 0.43
            B(
                r * cos(a),
                r * sin(a),
                w * 1.55,
                0.084 * (1 - w),
                0.082 * (1 - w),
                0.74 * w,
                [(1, -0.26, 0.03), warm, (1, -0.89, 0.19)][i % 3],
                1,
            )
        cam(
            (sin(t * 4) * 1.76, 1.1 * cos(5 * t), 4.3 - 0.37 * v),
            (0, 0, 0),
            1.78,
            0.52 * v,
        )
    B(0, 0, 0, 202, 202, 202, (-1.0, 1.0, 1.0))
    return s.frame()


subs = """0 ¿Desde qué altura
.87 puedo marcar un gol
1.62 antes de que sea
2.37 completamente
3.46 imposible?
4.65 Vamos a empezar
5.56 desde los|diez metros.
7.04 Fácil.
7.98 ¡Gol!
8.73
9.03 Ahora, desde
9.84 un edificio de
10.64 cien metros.
11.81 Un poquito más
12.73 a la derecha…
14.25 Y…
15.06 ¡Gol!
16.06 Creo que necesitamos
17.21 algo más difícil.
18.59 Así que conseguí
19.46 un avión
20.16 y subí hasta los
20.92 diez mil metros
21.86 de altura.
22.87 El único problema
23.86 es que desde aquí…
25.09 ¡Ni siquiera veo
25.92 la portería!
27.12 ¡No!
27.99 ¡Le di al poste!
29.41 Pero tengo
30.06 una última|oportunidad.
31.66 Me conseguí|un cohete
32.91 y subí hasta los
33.73 cien kilómetros
34.65 de altura.
35.48 Oficialmente,
36.49 estamos en|el espacio.
38.03 Calculamos
38.77 la trayectoria,
39.66 apuntamos
40.21 hacia la portería
41.16 y…
41.88 ¡Disparamos!
43 El balón entra
43.81 en la atmósfera,
44.63 alcanza una
45.33 velocidad brutal
46.38 y se dirige
47.01 directamente
47.87 hacia el estadio.
48.84 ¡Va a entrar!
49.73 ¡Va a entrar!
50.76 ¿En serio?
51.8 ¡Otra vez
52.46 al poste!
53.35"""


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
    if hud is not None:
        sight(d, u)
    txt = [
        r.partition(" ")[2]
        for r in subs.splitlines()
        if float(r.partition(" ")[0]) <= u
    ][-1].upper()
    onset = max(
        float(row.split()[0]) for row in subs.splitlines() if float(row.split()[0]) <= u
    )
    n = int((0.079 + 0.012 * exp(-16 * (u - onset))) * W)
    while max(d.textlength(w, font(n)) for w in txt.split("|")) > W * 0.851:
        n -= 1
    for i, l in enumerate(txt.split("|")):
        d.text(
            (0.476 * W, 0.723 * H + 1.07 * n * i),
            l,
            font=font(n),
            anchor="mm",
            fill="#ffe233" if i or txt.startswith("¡") else "white",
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


def sight(d, t):
    x = hud * W
    y = 0.5 * H
    for r in [0.09, 0.18, 0.36]:
        a = r * W
        for i in range(4):
            d.arc(
                (x - a, y - a, x + a, y + a),
                i * 90 + t * 72,
                i * 90 + t * 72 + 55,
                fill="#61ffff",
                width=max(2, W // 170),
            )
    for i in [-1, 1]:
        d.line((x + i * 0.03 * W, y, x + i * 0.14 * W, y), "white", W // 110)
        d.line((x, y + i * 0.03 * W, x, y + i * 0.14 * W), "white", W // 110)
    d.text(
        (W * 0.5, H * 0.22),
        (
            "OBJETIVO"
            if t < 20
            else "TRAYECTORIA  " + str(int(100 * E(38, 39.68, t))) + "%"
        ),
        font=font(int(0.057 * W)),
        anchor="mm",
        stroke_width=2,
        stroke_fill=navy_to_hex,
        fill="white",
    )


navy_to_hex = "#152340"
if __name__ == "__main__":
    if check:
        sheet = Image.new("RGB", (900, 2240))
        for i, tau in enumerate(
            [
                0.01,
                0.6,
                1.44,
                2.68,
                4,
                5,
                7.4,
                8.15,
                9.34,
                11,
                12.85,
                14.33,
                15.24,
                17.72,
                19,
                21.48,
                23.3,
                25.71,
                26.36,
                27,
                28.3,
                30.86,
                32.3,
                34.32,
                36.62,
                38.65,
                40.3,
                42.45,
                44.2,
                47.65,
                49.45,
                50.62,
                51.32,
                52.44,
                53.28,
            ]
        ):
            sheet.paste(finish(tau).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        sheet.save("check.jpg", quality=95)
    else:
        for i in range(round(SECONDS * 30)):
            sys.stdout.buffer.write(finish(i / 30).tobytes())
            if not i % 60:
                print(i, file=sys.stderr)
