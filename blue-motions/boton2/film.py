import sys, os
import motor_v2 as m
from motor_v2 import M, I, sat, StudioV2
from personaje import draw_character_v2
from math import *
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

cv2.setNumThreads(1)
from tiempos import escena, segundo, fonema

SECONDS = 50
subs = """0 Me dieron|un botón
1.07 que detiene|el tiempo.
2.91 Pero cada|segundo
3.91 que lo uso,
4.84 pierdo un año
5.84 de mi vida.
7.05 Al principio pensé
8.19 que jamás|lo usaría.
9.92 Hasta que un día,
11.4 mientras caminaba
12.48 con mi hermanita…
14.14 ¡Un camión
14.96 perdió los frenos!
16.5 Presioné el botón.
17.99
18.36 Todo se congeló.
19.82 Las personas,
20.69 los autos…
21.57 hasta las gotas|de lluvia.
23.61 Corrí hacia ella,
25.02 pero mientras|corría,
26.5 mis manos
27.21 comenzaron|a arrugarse.
29.04 Tenía 18 años
30.48 cuando presioné|el botón.
32.34 Y 64
33.73 cuando logré|salvarla.
35.8 Solté el botón.
37.31 Mi hermanita|me miró
38.52 asustada
39.21 y me preguntó…
40.8 Señor…
41.77 ¿Usted ha visto
42.52 a mi hermano?
43.92 Y tú…
45.15 ¿Cuántos años
46.02 de tu vida
46.75 darías por salvar
47.83 a alguien|que amas?
49.35"""
check = "check" in sys.argv
W = 360 if check else 1080
H = W * 16 // 9
# Wet deck and reflected amber lane markers
m.FRAG_SHADER = m.FRAG_SHADER.replace(
    "if (tid == 1)",
    """if(tid==6){
 float lane=exp(-3.*abs(abs(P.x)-4.4));
 float noise=hash21(floor(P.xz*vec2(13.,65.)));
 base+= (0.15+noise)*lane*vec3(.85,.24,.035)
       +vec3(.06,.22,.42)*pow(1.-ndv,3.)*(.4+noise);
 rough=.21+.1*noise;
 }else if (tid==1)""",
)
C = (0.02, -0.85, 1.8)
A = (2.0, -0.48, 0.04)
R = (2.0, -0.04, 0.01)
L = (1.5, -1.3, 0.88)
dark = "111a30"


def E(a, b, t):
    u = sat((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def mix(a, b, u):
    return tuple((1 - u) * np.array(m.color(a)) + u * np.array(m.color(b)))


class Rig(StudioV2):
    def box(self, *args, **kw):
        if args[3:6] == (1.06, 1.04, 1.02):
            self.head = kw["g"]
        if args[3:6] == (0.25, 0.17, 0.18):
            self.palms.append(kw["g"])
        super().box(*args, **kw)


# Luminarias opuestas en el contorno de la ropa y de la cara.
m.FRAG_SHADER = (
    m.FRAG_SHADER.replace(
        "void main() {",
        "uniform bool shadow; void main() { if(shadow){o=vec4(1);return;}",
    )
    .replace(
        "vec3(0.32, 0.22, 0.16)",
        "mix(vec3(.06,.42,1.35),vec3(1.7,.59,.10),smoothstep(-.4,.45,-n.x))",
    )
    .replace("pow(1.0 - ndv, 3.0)", "pow(1.0 - ndv, 2.15)")
    .replace(
        "base *= 0.94 + 0.09 * weave;",
        "base *= .91+.14*weave+.05*hash21(floor(Q.xy*180.));",
    )
)
sphere = m._sphere_mesh
m._sphere_mesh = lambda *_: sphere(12, 8)
s = Rig(W, H)
B = s.box


def actor(
    x,
    z,
    k=0,
    scale=1,
    yaw=0,
    run=0,
    mood=0.65,
    turn=0,
    tilt=0,
    look=0,
    arms=None,
    vis=None,
    clock=None,
):
    a = age if k == 0 else 0
    gait = None
    if k < 2 and 11 <= t < 15.8:
        dist = (x + (6 if k else 10.4)) / scale
        gait = (dist / 1.44, E(11, 11.47, t) * (1 - E(14.8, 15.8, t)), 0, 1, 0)
    elif k == 0 and 26.4 < t < 35 and not 30 <= t < 33:
        gait = ((x + 7.5) / 1.84, E(26.4, 27, t) * (1 - E(34, 35, t)), 0, 1, 1)
    elif k < 2 and 35 <= t <= 38.5:
        gait = (
            5.8 * E(35, 38.5, t) / scale / 0.74,
            sin(pi * E(35, 38.5, t)) ** 0.45,
            1,
            -1,
            0,
        )
    hair = mix("171129", "e8ecfa", a)
    p = [
        (mix("f7a16b", "c98665", a), "1156ee", hair, "54ffff", "182340"),
        ("ffc590", "ffae08", "4b1722", "ff4885", "af2847"),
        ("b4643a", "00b6af", "221428", "ffbe06", dark),
        ("f7b67d", "9b42bc", "da6835", "48f9ee", dark),
    ][k]
    s.palms = []
    draw_character_v2(
        s,
        M(x, 0.025 * scale, z, scale, b=-yaw),
        p,
        k == 0,
        mood,
        run,
        arms or (run * 0.8, -run * 0.8),
        (-0.42, -0.43),
        look,
        tilt,
        -turn,
        viseme=vis,
        t=t if clock is None else clock,
        gait=gait,
        lean=0.135 * a + 0.028 * a * sin(t * 5),
        phase=k * 0.39,
    )
    h = s.head
    if k == 1:
        for j in [-1, 1]:
            B(j * 0.59, 0.22, -0.27, 0.54, 0.67, 0.58, p[2], 1, h)
            B(j * 0.52, 0.4, 0.08, 0.28, 0.23, 0.29, "ff4282", 1, h)
            B(j * 0.24, 0.35, 0.48, 0.5, 0.21, 0.13, p[2], g=h @ M(a=j * 0.11))
        B(0, -0.58, 0, 1.03, 0.19, 0.87, "ff3866", g=h)
    if not k:
        if a > 0.08:
            for j in [-1, 1]:
                for u in range(3):
                    B(
                        j * 0.42,
                        -0.07 - u * 0.039,
                        0.518,
                        0.145 * a,
                        0.015,
                        0.016,
                        "884433",
                        g=h @ M(a=j * -0.075),
                    )
                B(j * 0.22, -0.405, 0.494, 0.39 * a, 0.19 * a, 0.085, hair, g=h)
                B(j * 0.332, -0.31, 0.51, 0.11 * a, 0.25 * a, 0.07, hair, g=h)
            for f in s.palms:
                for i in range(3):
                    B(
                        0,
                        -0.470 - i * 0.021 if 30 <= t < 33 else -0.402 - i * 0.041,
                        0.101 if 30 <= t < 33 else 0.102,
                        (0.133 - 0.016 * i) * E(30.06 + i * 0.56, 31.3 + i * 0.52, t)
                        if 30 <= t < 33
                        else 0.18 * a,
                        0.005 if 30 <= t < 33 else 0.009,
                        0.005 if 30 <= t < 33 else 0.009,
                        "9a492a" if 30 <= t < 33 else "804026",
                        g=f,
                    )
        if 44.3 <= t < 46.8:
            B(
                -0.29,
                -0.15 - 0.32 * E(44.3, 46, t),
                0.576,
                0.079,
                0.128,
                0.056,
                "81eaff",
                1,
                h,
            )
        f = s.palms[0] @ M(0, -0.214, 0.162, r=pi / 2)
        button(f, 0.59)
        return f, h
    return s.head


def button(f, r):
    g = f @ M(s=r)
    B(0, 0, 0, 0.68, 0.19, 0.67, dark, g=g)
    B(0, 0.104, 0, 0.56, 0.048, 0.56, C, g=g)
    B(0, 0.146, 0, 0.51, 0.074, 0.51, "362c46", g=g)
    B(0, 0.198 - 0.07 * pressed, 0, 0.43, 0.16, 0.44, R, 1, g)
    for i in [-1, 1]:
        B(i * 0.043, 0.27 - 0.07 * pressed, 0, 0.044, 0.027, 0.145, L, g=g)
    if 18 < t < 19.46 or 38.41 < t < 38.82:
        reach = E(18.7, 19.42, t) * (1 - E(38.65, 38.79, t))
        g = g @ M(
            2.8 * (1 - reach), 0.368 - 0.067 * pressed + 0.7 * (1 - reach), 0, a=0.22
        )
        B(0.45, 0, 0, 1.04, 0.18, 0.21, "ffad6b", g=g)
        B(0.075, 0.09, 0, 0.168, 0.027, 0.136, "ffcfac", g=g)


def truck(z):
    g = M(0, 0, z, b=0.025 * sin(world * 5))

    def d(*args):
        B(*args, g=g)

    d(0, 2.8, -2, 4.65, 4.55, 3.95, "cb2319")
    d(0, 3.62, 0, 4.32, 1.92, 0.16, "142744")
    d(0, 3.62, 0.1, 0.13, 1.94, 0.1, dark)
    d(0, 4.72, 0.12, 4.61, 0.19, 0.55, "eb4221")
    d(0, 1.91, 0.05, 3.35, 1.07, 0.17, dark)
    for i in range(5):
        d(0, 1.48 + i * 0.2, 0.15, 3.15, 0.06, 0.12, "8499b3")
        d((i - 2) * 0.75, 5.11, -0.19, 0.28, 0.16, 0.21, A)
    d(0, 0.89, 0.13, 4.78, 0.44, 0.38, "8591a6")
    d(0, 3.45, -9, 4.75, 5.26, 10, "566d85")
    for j in [-1, 1]:
        for u in range(10):
            d(2.39 * j, 3.5, -4.4 - u, 0.13, 5, 0.12, "b4c2cf")
        for u in (-1.5, -10, -12):
            d(j * 2, 0.83, u, 1.25, 1.75, 1.77, "0b1120", 1)
            d(j * 2.47, 0.83, u, 0.41, 0.95, 0.96, "586371", 1)
        d(j * 2.52, 3.66, -0.32, 0.45, 0.9, 0.33, dark)
        d(j * 1.98, 1.87, 0.124, 0.58, 0.62, 0.24, L)
        d(j * 1.98, 1.42, 0.124, 0.58, 0.14, 0.2, A)
        for i in range(17):
            u = (world * 2.7 + i * 0.371) % 1
            d(
                j * (2.25 + u * 0.48),
                0.06 + u * (1 - u) * (i % 4),
                -1 - 3 * u,
                0.035,
                0.05,
                0.29,
                A,
            )


def street():
    B(0, -0.19, 0, 31, 0.38, 88, "172440", tex=6)
    for i in range(-10, 11):
        B(i * 1.23, 0.013, 0, 0.56, 0.022, 4.6, "b1c4c9")
    for j in [-1, 1]:
        x = j * 12
        for u in [1, 2.5]:
            B(x, 1 * u, 0, 0.26, 0.16, 82, "303c58")
        for i in range(-5, 6):
            z = i * 7
            B(x, 6, z, 0.74, 12, 0.75, "a1352b")
            B(x * 0.97, 4, z, 0.15, 7, 0.23, A)
            B(0, 0, 0, 0.6, 13, 0.52, "962e23", g=M(x, 6, z + 3.5, r=j * 0.56))
            B(x * 1.67, 1, z, 8, 10 + (i % 3) * 6, 6.4, "234467")
            for n in range(5):
                B(x * 1.32, n * 2, z, 0.14, 0.24, 5, C if n % 3 else A)
            B(j * 4.4, 0.025, z, 0.12, 0.024, 6.45, "ffe595")
            B(j * 4.4, 0.04, z, 0.18, 0.06, 0.39, A)
    for i in range(-5, 6):
        B(0, 11.6, 7 * i, 24, 0.62, 0.65, "6c2b32")
        B(0, 11.24, 7 * i, 12, 0.055, 0.23, L)
    for j in [-1, 1]:
        x, z = j * 7, j * 9
        B(x, 0.88, z, 3, 1.23, 5.6, "1f89cd")
        B(x, 1.74, z, 2.77, 1, 3.6, dark)
        for i in [-1, 1]:
            B(x + i, 0.92, z + 2.8, 0.68, 0.26, 0.19, L)
            for u in [-1, 1]:
                B(x + i * 1.32, 0.53, z + u * 1.68, 0.7, 1.08, 1.09, dark, 1)


def metro():
    B(0, -0.16, 0, 22, 0.32, 51, "233953", tex=1)
    for j in [-1, 1]:
        for i in range(-6, 7):
            z = i * 4
            B(5 * j, 3.4, z, 0.77, 7, 0.83, "147078")
            B(4.6 * j, 3.9, z, 0.1, 4, 0.14, C)
            B(7 * j, 2, z, 2.6, 4, 3.93, "bd5933")
            B(5.65 * j, 2.72, z, 0.1, 1.7, 3.36, dark)
            B(5.63 * j, 1.2, z, 0.12, 0.14, 3.95, A)
            B(1.4 * j, 6.49, z, 0.24, 0.12, 3.4, L)
    B(0, 6.81, 0, 17, 0.48, 52, dark)


drops = np.random.default_rng(71).uniform([-15, 0, -19], [15, 10, 19], (6900, 3))


def shot(t0):
    global t, age, pressed, world
    t = t0
    s.clear()
    flashback = 3.2 <= t < 11
    frozen = t < 3.2 or 19.45 <= t < 38.65
    world = 19.45 if frozen else t if t < 19.45 else t - 19.2
    age = E(0, 4.1, t) if t < 3.2 else sat((t - 19.45) / 19.2)
    pressed = float(frozen)
    s.set_sky(
        (0.28, 0.58, 0.81),
        (0.025, 0.07, 0.22),
        (0.16, 0.55, 0.79) if frozen else (0.49, 0.39, 0.53),
    )
    B(0, 0, 0, 106, 106, 106, (-1.0, 1.0, 1.0))
    if flashback:
        metro()
    else:
        street()

    def cam(eye, tgt, zoom=2.05, roll=0):
        nonlocal focus
        focus = np.linalg.norm(np.subtract(eye, tgt))
        s.cam(eye, tgt, zoom, roll)

    focus = 4
    if flashback:
        f, h = actor(
            0,
            0,
            arms=(-0.91, -0.1),
            tilt=0.37 + 0.1 * sin(t * 3),
            turn=-0.35,
            mood=-0.23,
        )
        if t < 6:
            v = f[:3, 3]
            cam(v + [-0.24, 0.98, 1.23 - 0.11 * (t - 3.2)], v, 2.15, 0.17 * sin(t))
        elif t < 8:
            cam((1.2, 1.1, 5.5 - 1.1 * (t - 6)), (-0.25, 2.55, 0), 1.85, -0.14)
        else:
            cam((-1.5 + 0.55 * (t - 8), 3.3, 3.55), (-0.21, 2.88, 0.34), 2.18)
    else:
        tz = -1.89 + min(0, world - 19.45) * 7 + max(0, world - 19.45) * 16
        if -45 < tz < 37:
            truck(tz)
        move = E(11, 15.8, world)
        gx = -6 * (1 - move) - 5.8 * E(35, 38.5, t)
        x = -10.4 + 2.9 * move + 6 * E(26.4, 35, t) - 5.8 * E(35, 38.5, t)
        if t < 3.2:
            x = -1.66
        walk = 0
        rescue = E(34.5, 35, t) * (1 - E(38.4, 39, t))
        run = 0.69 * 0 * E(26.3, 27, t) * (1 - E(34, 35, t)) - 0.59 * sin(8 * t) * sin(
            pi * E(35, 38.5, t)
        )
        v = None
        if 42.25 <= t < 45:
            v = fonema(segundo(t))
        hgirl = actor(
            gx + 0.121 * rescue,
            -0.298 * rescue,
            1,
            0.7,
            yaw=1.43 * (1 - E(14, 16, world)) - 0.57 * E(38.6, 41, t),
            run=walk - 0.67 * rescue * sin(8 * t),
            turn=-0.34 * (1 - E(14, 16, world)) - 0.27 * E(38.7, 40, t),
            tilt=-0.37 * E(38.6, 40, t),
            mood=0.8 - 1.55 * E(14.9, 16, world),
            look=-0.9 * E(38.5, 40, t),
            vis=v,
            clock=world,
            arms=(-0.98 * rescue, -walk),
        )
        for i in range(2):
            actor(
                8.5 + i * 1.84,
                -4 + i * 2,
                2 + i,
                0.84,
                yaw=-1.2,
                run=0.3 * sin(world * 5 + i),
                clock=world,
            )
        raised = t < 3.2 or 17.9 < t < 26.5 or 29.8 < t < 33 or 38.5 < t < 40
        heading = 1.52 * (1 - E(14, 16, t)) if t >= 11 else 0
        if 26.5 < t < 35:
            heading = (
                1.2 * (1 - E(29.5, 30, t) + E(32.65, 33.3, t)) * (1 - E(34, 35, t))
            )
        f, h = actor(
            x,
            0,
            yaw=heading,
            run=run + walk,
            mood=0.67
            - 1.52 * E(14, 16, t)
            + 0.64 * E(38.64, 40, t)
            - 0.55 * E(42.25, 45, t)
            if t >= 11
            else -0.9,
            arms=(-1.11, -0.1)
            if raised
            else (
                run * 0.83 + walk,
                (-run * 0.83 - walk) * (1 - rescue) - 0.15 * rescue,
            ),
            turn=(
                -0.39
                if raised
                else -0.33 * (1 - E(14, 16, t))
                + 0.65 * E(38.5, 40, t)
                + 0.1 * sin(t * 3)
            ),
            look=-0.7 if raised else sin(t * 3),
            tilt=0.28 if raised else 0.26 * E(38.5, 40, t) - 0.1 * sin(t * 2),
        )
        if t < 0.69:
            v = f[:3, 3]
            cam(v + [-0.19, 0.81 + t * 0.8, 0.87 + t * 0.61], v, 1.98, 0.15 - t * 0.32)
        elif t < 1.65:
            cam(
                (1.3 - t * 1.0, 1.14, 5.65 - t),
                (-0.84, 2.43, -0.4),
                1.34,
                0.11 - 0.1 * t,
            )
        elif t < 3.2:
            cam(
                (x - 1.68 + 0.66 * (t - 1.65), 3.6, 3.19),
                (x - 0.24, 2.96, 0.29),
                1.96,
                -0.13,
            )
        elif t < 13.4:
            cam(
                (
                    gx + 1.8 - 0.95 * (t - 11),
                    2.66 - 0.36 * (t - 11),
                    8.5 + 0.42 * (t - 11),
                ),
                ((gx + x) * 0.5, 1.96, 0),
                1.34,
            )
        elif t < 15.4:
            cam((gx + 1.62, 2.46, 3.84 - (t - 13.4) * 0.73), (gx, 2, 0), 2.22, 0.06)
        elif t < 17.1:
            cam(
                (2.9 - (t - 15.4), 0.45, tz + 7.8),
                (0, 2.42, tz),
                1.49,
                0.14 + 0.015 * sin(t * 58),
            )
        elif t < 18:
            cam((x + 0.84, 2.99, 2.73 - 0.62 * (t - 17.1)), (x, 3.1, 0.4), 2.13)
        elif 30 <= t < 33:
            # Inserto de muñeca. La cámara sigue el antebrazo.
            hand = s.palms[0]
            q = E(30, 32.6, t)

            def local(dx, dy, dz):
                return (hand @ [dx, dy, dz, 1])[:3]

            cam(
                local(-0.21 + 0.26 * q, -0.793, 1.025 - 0.295 * q),
                local(0, -0.426 - 0.044 * q, 0.102),
                2.28,
                0.15 - 0.26 * q,
            )
        elif t < 19.45 or 38.42 <= t < 38.81:
            v = f[:3, 3]
            cam(
                v + [-0.21, 1.07, 1.29 + 0.14 * sin(t * 3)],
                v + [0, 0, 0.11],
                2.13,
                0.16 * sin(t),
            )
        elif t < 22:
            u = (t - 19.45) * 0.86 - 0.84
            cam((sin(u) * 7.9, 1.3 + u, cos(u) * 7.9), (0, 2.35, -0.8), 1.69, u * 0.18)
        elif t < 23.45:
            cam((5.75, 2.24, 2.68 - (t - 22)), (9, 2.2, -3.6), 2, 0.1)
        elif t < 24.65:
            cam((4.31, 1.4, 15 - (t - 23.45) * 1.88), (7, 1.44, 9), 1.43, -0.13)
        elif t < 26.8:
            cam((1.88 - 1.53 * (t - 24.65), 2.11, 3.48), (0, 2.05, 0), 2.36)
        elif t < 30:
            cam(
                (x + 3.3, 1.04 + 0.06 * sin(t * 20), 4.74),
                (x + 0.35, 2, 0),
                1.88,
                -0.09,
            )
        elif t < 35:
            cam((x + 2.87, 3.01, 3.65), (x + 0.39, 2.82, 0.28), 2.18)
        elif t < 38.5:
            cam(
                (gx + 1.78, 6.95 - 1.1 * (t - 35), 7.52),
                (gx - 0.59, 1.8, 0),
                1.64,
                -0.1,
            )
        elif t < 40.55:
            cam((-10, 2.39, 9.77), (-5.5, 2, -0.68), 1.4, 0.1)
        elif t < 42.25:
            cam((-7.8, 2.39, 4.17), (-6.51, 2.36, 0), 1.75)
        elif t < 45:
            cam((-6.96 + 0.19 * (t - 42.25), 3.18, 2.12), (-6.08, 2.15, 0.19), 2.18)
        else:
            cam(
                (-5.9 - 0.24 * (t - 45), 2.72, 2.64 + 0.14 * (t - 45)),
                (-7.11, 2.94, 0.36),
                2.29,
                -0.04,
            )
        # Depth-correct raindrops, culled against camera frustum
        pts = drops.copy()
        pts[:, 1] = (pts[:, 1] - world * 12) % 10
        vp = np.array(s.prog["vp"].value).reshape(4, 4).T
        q = pts @ vp[:, :3].T + vp[:, 3]
        for x1, y1, z1 in pts[
            (q[:, 3] > 1.4)
            & (q[:, 3] < 21)
            & (abs(q[:, 0]) < q[:, 3])
            & (abs(q[:, 1]) < q[:, 3])
        ]:
            if frozen:
                B(x1, y1, z1, 0.037, 0.068, 0.037, "a9faff", 1, rough=0.09, metal=0.31)
            else:
                B(x1, y1, z1, 0.009, 0.22, 0.01, "85bed1")
    im = s.draw(focus, 0.77, 0.38)
    flash = max(exp(-abs(t - u) * 12) for u in (3.2, 19.45, 38.65))
    if flash > 0.01:
        im = Image.blend(im, Image.new("RGB", im.size, "#d9ffff"), flash * 0.87)
    return im


@lru_cache(None)
def font(n):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", n
    )


def title(im, txt, y, size, color):
    d = ImageDraw.Draw(im)
    n = int(size * W)
    while max(d.textlength(l, font(n)) for l in txt.split("|")) > W * 0.85:
        n -= 1
    for i, line in enumerate(txt.split("|")):
        d.text(
            (W * 0.48, H * y + n * 1.11 * i),
            line,
            font=font(n),
            fill=color if i or "|" not in txt else "white",
            stroke_width=max(2, n // 12),
            stroke_fill="#091129",
            anchor="mm",
        )


def overlay(im, t):
    txt = [
        r.partition(" ")[2]
        for r in subs.splitlines()
        if float(r.partition(" ")[0]) <= segundo(t) + 1e-6
    ][-1]
    if txt:
        title(
            im,
            txt.upper(),
            0.66 if t < 0.69 else 0.738,
            0.09,
            "#ffdf49" if "|" in txt or 36 <= t < 38 else "white",
        )
    if t < 3.2 or 19.55 < t < 38.6:
        title(
            im,
            str(18 + round(min(1, age * (1.115 + 0.12 * E(30, 35, t))) * 46)) + " AÑOS",
            0.146,
            0.095,
            "#79ffff",
        )
    return im


if __name__ == "__main__":
    if check:
        sheet = Image.new("RGB", (900, 1600))
        for i, u in enumerate(
            [
                0.3,
                2.6,
                4.8,
                7,
                9,
                12,
                14,
                16,
                17.7,
                18.7,
                20,
                22.5,
                24,
                26,
                28,
                31,
                34,
                35.2,
                37,
                39,
                40,
                41,
                43.5,
                45.3,
                47,
            ]
        ):
            im = shot(u)
            if "clean" not in sys.argv:
                overlay(im, u)
            sheet.paste(im.resize((180, 320)), (180 * (i % 5), 320 * (i // 5)))
        sheet.save("clean.jpg" if "clean" in sys.argv else "check.jpg", quality=91)
    else:
        from optica import lens

        for i in range(
            int(os.getenv("FIRST", 0)), int(os.getenv("LAST", SECONDS * 30))
        ):
            u = escena(i / 30)
            im = Image.fromarray(lens(np.asarray(shot(u)), u))
            sys.stdout.buffer.write(overlay(im, u).tobytes())
            if i % 30 == 0:
                print(i, file=sys.stderr, flush=True)
