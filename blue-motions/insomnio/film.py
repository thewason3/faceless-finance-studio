"""BLUE-MOTIONS · En esta ciudad está prohibido dormir (57 s, 30 fps, 1080x1920, Motor PBR v2)."""

import json
import sys
from functools import lru_cache
from math import cos, sin, pi, sqrt, exp
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parent))
from motor_v2 import (
    StudioV2,
    M,
    sat,
    draw_character_v2,
    BLUE_V2_PALETTE,
    elastic_pop,
    whip_pan_blur,
    zoom_blur,
)

SECONDS = 57
FPS = 30
VISEMAS = json.loads((BASE_DIR / "visemas.json").read_text(encoding="utf8"))


def get_viseme(t):
    for s, e, ch in VISEMAS:
        if s <= t <= e:
            return ch
    return None


# Reparto adulto (estilo Roblox R15 joven adulto, audiencia 25-38)
PAL_BLUE = BLUE_V2_PALETTE  # Hoodie azul cobalto con 1 blanco, gorra azul atrás
PAL_VECINO = ("d6956c", "8a5a44", "2a222b", "e8b86d", "252b3b")  # Chaqueta café cálida
PAL_PEATON1 = ("ebb088", "4a5568", "1e1a29", "63b3ed", "1a202c")
PAL_PEATON2 = ("9c6244", "5a3e6b", "17131f", "f6ad55", "202433")

black = "101322"
white = "f8faff"
cream = "f5ebd6"
asphalt = "1c2233"
sidewalk = "3a445c"
steel = "2b344a"
coffee_dark = "3b2116"
grass_mid = "4ca848"
grass_hi = "74cc54"
grass_dark = "2e7a34"
trunk_col = "7a4b2a"
glow_warm = (1.0, -0.90, 0.58)
neon_cyan = (0.25, -0.95, 1.0)
neon_red = (1.0, -0.18, 0.22)
neon_gold = (1.0, -0.82, 0.30)
sky_col = (-1.0, 0.0, 0.0)

subs = """0.00 En mi ciudad
0.99 está prohibido DORMIR...
2.87 y si cierras los ojos
4.26 un segundo,
5.29 DESAPARECES.
6.61 Esta mañana vi a mi vecino
8.13 caer rendido
9.01 en plena avenida.
10.59 Un dron bajó del cielo,
12.46 lo cubrió de LUZ...
14.04 y solo quedó su taza
15.38 de café en el suelo.
16.79 Yo ya llevaba CUATRO DÍAS
18.34 despierto a punta de café,
19.96 con las manos temblando.
21.49 Cada calle tenía
22.73 reflectores GIGANTES
23.94 para que nadie encontrara
25.30 un rincón oscuro.
26.60 Pero ya no aguantaba más.
28.25 Subí corriendo
29.15 a la última azotea
30.15 para esconderme...
31.48 y sin darme cuenta,
32.71 mis ojos se CERRARON.
34.35 Escuché la sirena del dron
35.92 encima de mí...
37.04 y pensé que era mi FIN.
38.81 Pero cuando desperté,
40.38 no había drones ni edificios.
42.62 Estaba bajo un CIELO REAL...
44.86 y mi vecino me sonrió
46.10 desde el pasto:
47.43 No prohíben dormir
48.80 para castigarte...
50.39 sino porque cuando
51.48 cierras los ojos,
52.84 por fin DESPIERTAS
54.21 fuera de la ciudad.
55.70"""

destacados = {
    "está prohibido DORMIR...",
    "DESAPARECES.",
    "lo cubrió de LUZ...",
    "Yo ya llevaba CUATRO DÍAS",
    "reflectores GIGANTES",
    "mis ojos se CERRARON.",
    "y pensé que era mi FIN.",
    "Estaba bajo un CIELO REAL...",
    "por fin DESPIERTAS",
    "fuera de la ciudad.",
}


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", size
    )


def E(t, a, b):
    return 0.5 - 0.5 * cos(pi * sat((t - a) / (b - a)))


def peak(t, at, d):
    return exp(-(((t - at) / d) ** 2))


class InsomnioRenderer:
    def __init__(self, width, height):
        self.W, self.H = width, height
        self.st = StudioV2(width, height)
        self.B = self.st.box

    def coffee_cup(self, G, steam=True, t=0.0):
        B = self.B
        B(0, 0.16, 0, 0.24, 0.32, 0.24, white, 1, g=G, rough=0.25)
        B(0, 0.16, 0, 0.25, 0.12, 0.25, "b86b35", 1, g=G, rough=0.55)
        B(0, 0.33, 0, 0.27, 0.05, 0.27, black, 1, g=G, rough=0.22)
        if steam:
            for j in range(3):
                u = (t * 0.9 + j * 0.33) % 1.0
                B(0.05 * sin(t * 4 + j), 0.40 + 0.35 * u, 0.04 * cos(t * 3 + j), 0.10 * (1 - 0.5 * u), 0.10 * (1 - 0.5 * u), 0.10 * (1 - 0.5 * u), cream, 1, g=G, rough=0.8)

    def drone(self, x, y, z, t, alert=False, beam_h=0.0):
        """Dron patrullero 3D con 4 rotores girando, lente luminosa y haz volumétrico."""
        B = self.B
        G = M(x, y + 0.12 * sin(t * 4.5), z, r=0.08 * sin(t * 3), a=0.06 * cos(t * 2.5))
        # Cuerpo central metálico
        B(0, 0, 0, 1.15, 0.36, 0.85, "1c2336", 1, g=G, rough=0.20, metal=0.72, tex=4)
        B(0, -0.04, 0.38, 0.34, 0.24, 0.16, neon_red if alert else neon_cyan, 1, g=G)
        # 4 brazos y rotores girando
        for sx in [-1, 1]:
            for sz in [-1, 1]:
                B(sx * 0.72, 0.12, sz * 0.55, 0.55, 0.07, 0.08, steel, g=G, rough=0.25, metal=0.6)
                RG = G @ M(sx * 0.92, 0.20, sz * 0.65, b=t * 28 * sx)
                B(0, 0, 0, 0.62, 0.03, 0.09, "a0aec0", g=RG, rough=0.2)
                B(0, 0, 0, 0.09, 0.03, 0.62, "a0aec0", g=RG, rough=0.2)
        # Haz de luz cónico hacia abajo (simulado con discos translúcidos/emisivos escalonados)
        if beam_h > 0.2:
            col_b = neon_cyan if alert else glow_warm
            for k in range(5):
                u = (k + 0.5) / 5.0
                rad = 0.45 + 1.45 * u
                B(0, -0.35 - beam_h * u, 0, rad, 0.08, rad, col_b, 1, g=G)

    def organic_tree(self, x, y, z, s=1.0, seed=0):
        """Árbol orgánico curvo con copa frondosa (cero cajas simples)."""
        B = self.B
        # Tronco curvado en 3 segmentos
        G = M(x, y, z, s=s, b=seed * 1.1)
        B(0, 0.55, 0, 0.36, 1.15, 0.36, trunk_col, g=G @ M(0, 0, 0, a=0.08), rough=0.72, tex=2)
        B(0.12, 1.55, 0.05, 0.28, 1.05, 0.28, trunk_col, g=G @ M(0, 0, 0, a=-0.12), rough=0.72, tex=2)
        B(0.05, 2.35, 0.02, 0.22, 0.85, 0.22, trunk_col, g=G @ M(0, 0, 0, a=0.06), rough=0.72, tex=2)
        # Copa frondosa multi-esfera con 3 tonos de verde
        blobs = [
            (0.0, 2.95, 0.0, 1.65, 1.35, grass_mid),
            (-0.75, 2.65, 0.35, 1.15, 0.95, grass_dark),
            (0.78, 2.70, -0.25, 1.20, 1.00, grass_hi),
            (0.15, 3.45, 0.20, 1.15, 0.95, grass_hi),
            (-0.35, 2.55, -0.65, 1.05, 0.90, grass_dark),
        ]
        for bx, by, bz, bw, bh, col in blobs:
            B(bx, by, bz, bw, bh, bw, col, 1, g=G, rough=0.60, tex=5)

    def city_world(self, t):
        """Ciudad artificial iluminada 24/7 con reflectores, edificios altos y cafetería neón."""
        B = self.B
        self.st.set_sky((0.12, 0.22, 0.46), (0.03, 0.05, 0.14), (0.10, 0.16, 0.32))
        B(0, 18, 0, 140, 120, 140, sky_col)
        # Pavimento mojado brillante (refleja luces de neón)
        for ix in range(-6, 7):
            for iz in range(-6, 7):
                col = asphalt if abs(ix) <= 1 else sidewalk
                B(ix * 1.8, -0.1, iz * 1.8, 1.78, 0.20, 1.78, col, rough=0.18 if abs(ix) <= 1 else 0.35, tex=1)
        # Líneas amarillas de la avenida
        for iz in range(-5, 6, 2):
            B(0, 0.01, iz * 1.8, 0.22, 0.02, 1.1, "e8c547", rough=0.4)

        # Edificios altos a ambos lados con pantallas brillantes y letrero CAFÉ 24/7
        for side in [-1, 1]:
            for bz in [-6.5, -1.5, 3.5]:
                h = 11.5 + 2.5 * ((int(bz) + side) % 2)
                B(side * 6.8, h * 0.5, bz, 4.4, h, 4.2, "182238", rough=0.55)
                # Ventanas encendidas 24/7
                for wy in [2.2, 4.4, 6.6, 8.8]:
                    B(side * 4.55, wy, bz - 0.9, 0.12, 1.1, 1.2, glow_warm, 1)
                    B(side * 4.55, wy, bz + 0.9, 0.12, 1.1, 1.2, neon_cyan if (wy == 4.4 and side == 1) else glow_warm, 1)
        # Reflectores gigantes en el cielo (barriendo continuamente)
        for rx in [-5.0, 5.0]:
            ang = 0.28 * sin(t * 1.1 + rx)
            B(rx, 8.5, -9.5, 0.55, 16.0, 0.55, neon_cyan, 1, g=M(0, 0, 0, a=ang))
        # Pantalla gigante al fondo de la avenida (aviso rojo/cian)
        B(0, 6.2, -10.5, 6.8, 2.4, 0.3, black, rough=0.2)
        B(0, 6.2, -10.3, 6.4, 2.0, 0.1, neon_red if int(t * 2) % 2 == 0 else neon_cyan, 1)

    def rooftop_world(self, t):
        """Azotea oscura de rascacielos con muro, ventiladores, antena roja y ciudad brillante abajo."""
        B = self.B
        self.st.set_sky((0.08, 0.14, 0.34), (0.02, 0.03, 0.10), (0.08, 0.12, 0.26))
        B(0, 14, 0, 140, 110, 140, sky_col)
        # Suelo de concreto de azotea
        for ix in range(-4, 5):
            for iz in range(-4, 5):
                B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, "2d3548" if (ix + iz) % 2 == 0 else "353e54", rough=0.55, tex=1)
        # Muro perimetral bajo de la azotea
        B(0, 0.75, -5.2, 12.8, 1.5, 0.45, "454f66", rough=0.65)
        B(-5.2, 0.75, 0, 0.45, 1.5, 10.8, "454f66", rough=0.65)
        # Caseta de escaleras y unidad de aire acondicionado
        B(-3.2, 1.45, -2.5, 2.4, 2.9, 2.6, "273042", rough=0.60)
        B(3.4, 0.85, -3.2, 1.6, 1.7, 1.4, "3b455e", rough=0.45, metal=0.4)
        # Antena con luz roja parpadeante
        B(4.2, 3.8, -4.6, 0.12, 5.2, 0.12, steel, rough=0.3, metal=0.7)
        if int(t * 3) % 2 == 0:
            B(4.2, 6.45, -4.6, 0.28, 0.28, 0.28, neon_red, 1)
        # Torres lejanas iluminadas abajo
        for tx, tz, th in [(-9, -15, 14), (-3, -18, 18), (4, -17, 16), (10, -14, 13)]:
            B(tx, th * 0.5 - 8.0, tz, 3.4, th, 3.4, "12192e", rough=0.6)
            for wy in range(-4, 6, 2):
                B(tx, wy, tz + 1.75, 1.8, 0.65, 0.08, glow_warm, 1)

    def valley_dawn_world(self, t):
        """Valle real al amanecer dorado: cielo cálido, colinas verdes, árboles orgánicos y cúpula lejana."""
        B = self.B
        self.st.set_sky((1.0, 0.76, 0.48), (0.28, 0.56, 0.88), (0.98, 0.84, 0.68))
        B(0, 18, 0, 160, 130, 160, sky_col)
        # Sol naciente dorado gigante en el horizonte
        B(-6.5, 7.5, -38.0, 8.5, 8.5, 2.0, neon_gold, 1)
        # Pradera orgánica con colinas onduladas
        B(0, -0.35, 0, 65, 0.70, 65, grass_mid, rough=0.72, tex=5)
        for hx, hy, hz, hw, hh, col in [
            (-10, -0.2, -14, 16, 4.5, grass_dark),
            (11, -0.2, -16, 18, 5.2, grass_dark),
            (0, -0.3, -24, 24, 6.5, grass_mid),
        ]:
            B(hx, hy, hz, hw, hh, hw, col, 1, rough=0.75, tex=5)

        # Cúpula lejana que encerraba la ciudad artificial (a la derecha en el horizonte!)
        B(10.5, 0.8, -22.0, 7.5, 5.2, 7.5, "6ca8d9", 1, rough=0.14, metal=0.45, tex=4)
        B(10.5, 0.4, -22.0, 4.2, 2.2, 4.2, "1a233b", rough=0.5)

        # Árboles orgánicos frondosos en el valle
        self.organic_tree(-5.2, 0.0, -4.8, s=1.35, seed=1)
        self.organic_tree(5.6, 0.0, -5.5, s=1.45, seed=2)
        self.organic_tree(-8.5, 0.0, -10.2, s=1.6, seed=3)
        self.organic_tree(2.4, 0.0, -11.5, s=1.3, seed=4)

        # Flores cálidas y manta acogedora en el pasto
        B(0.6, 0.04, 0.0, 4.4, 0.08, 3.2, "e65c4f", rough=0.75, tex=3)
        B(0.6, 0.06, 0.0, 3.8, 0.06, 2.6, cream, rough=0.75, tex=3)
        for fx, fz, fc in [(-2.6, 1.4, "ffd166"), (-3.2, -1.2, "ff8fab"), (3.5, 1.1, "ffd166"), (4.1, -0.8, white), (-1.4, -2.5, "ff8fab")]:
            B(fx, 0.16, fz, 0.24, 0.24, 0.24, fc, 1, rough=0.4)

    def render_frame(self, t, clean=False):
        self.st.clear()
        focus_d, dof, bloom = None, 0.0, 0.28
        eyelid_close = 0.0
        white_flash = 0.0
        hx = 0.03 * sin(t * 2.4)
        hy = 0.02 * cos(t * 2.8)

        def set_cam(eye, target, zoom=1.65, roll=0.0):
            self.st.cam((eye[0] + hx, eye[1] + hy, eye[2]), target, zoom=zoom, roll=roll)

        if t < 6.55:
            # ESCENA 1 (0-6.55 s): Avenida artificial 24/7 bajo reflectores y drones patrullando
            u = E(t, 0.0, 6.55)
            self.city_world(t)
            bz = 2.8 - 2.6 * u
            draw_character_v2(self.st, M(-1.2, 0.0, bz, b=-0.12), PAL_BLUE, True, mood=-0.35, run=0.45 * sin(t * 8), arms=(0.3 * sin(t * 8), -0.95), elbows=(-0.3, -0.75), tired=0.85, t=t)
            self.coffee_cup(M(-0.45, 2.02, bz + 0.55), steam=True, t=t)
            # Vecino y peatones caminando agotados
            draw_character_v2(self.st, M(1.6, 0.0, 1.5 - 1.8 * u, b=0.15), PAL_VECINO, False, mood=-0.45, run=0.35 * sin(t * 6.5), lean=0.18, tired=1.0, t=t, phase=1.1)
            draw_character_v2(self.st, M(-3.2, 0.0, -1.5 + 1.4 * u, b=0.05), PAL_PEATON1, False, mood=-0.3, run=0.3 * sin(t * 6), lean=0.15, tired=0.9, t=t, phase=2.3)
            # Dron patrullando bajo con haz de luz
            self.drone(-2.5 + 5.2 * u, 4.9 - 0.5 * sin(t * 2), -0.5, t, alert=(t > 3.2), beam_h=4.6)
            set_cam((-0.8 + 1.8 * u, 2.55 + 0.35 * u, 7.4 - 1.6 * u), (0.0, 2.35, 0.2), zoom=1.55)
            focus_d, dof = 6.2, 0.45

        elif t < 10.55:
            # ESCENA 2 (6.55-10.55 s): El vecino cae rendido en plena avenida
            u = E(t, 6.55, 10.55)
            self.city_world(t)
            fall = E(t, 7.6, 9.2)
            draw_character_v2(
                self.st, M(0.4, -0.55 * fall, 0.4, b=0.15), PAL_VECINO, False,
                mood=-0.5, lean=0.22 + 0.55 * fall, arms=(-0.6, -0.9 * (1 - fall)), elbows=(-0.5, -0.7),
                tired=1.0, shut=E(t, 7.2, 8.6), sitting=(fall > 0.5), t=t, phase=1.1
            )
            self.coffee_cup(M(1.15, 1.95 - 0.8 * fall, 0.85), steam=True, t=t)
            # BLUE frenando atrás horrorizado
            draw_character_v2(self.st, M(-2.0, 0.0, 1.6, b=-0.75), PAL_BLUE, True, mood=-0.85, arms=(-0.9, -0.9), elbows=(-0.8, -0.8), tired=0.85, t=t)
            self.drone(0.4, 7.8 - 2.6 * E(t, 8.5, 10.5), 0.4, t, alert=True, beam_h=4.5 * E(t, 9.2, 10.4))
            set_cam((-0.4 + 0.9 * u, 2.35 - 0.35 * fall, 5.6 - 0.9 * u), (0.35, 1.95 - 0.45 * fall, 0.45), zoom=1.68)
            focus_d, dof = 4.8, 0.52

        elif t < 16.75:
            # ESCENA 3 (10.55-16.75 s): El dron lo cubre de luz -> vecino desaparece -> taza cae con física y salpica!
            self.city_world(t)
            vanish = E(t, 12.6, 13.7)
            self.drone(0.4, 5.1, 0.4, t, alert=True, beam_h=5.0 if t < 14.3 else 0.0)
            if vanish < 0.92:
                draw_character_v2(self.st, M(0.4, -0.55 + 0.8 * vanish, 0.4, s=max(0.05, 1.0 - vanish)), PAL_VECINO, False, mood=-0.6, shut=1.0, sitting=True, t=t, phase=1.1)
            # Partículas brillantes subiendo al desaparecer
            if 12.5 < t < 14.5:
                for j in range(12):
                    pu = (t - 12.5) / 2.0
                    ang = j * pi / 6 + t * 5
                    self.B(0.4 + 0.9 * cos(ang) * (1 - pu), 0.5 + 4.2 * pu + 0.4 * sin(j * 3), 0.4 + 0.9 * sin(ang) * (1 - pu), 0.16, 0.16, 0.16, neon_cyan, 1)
            # Física real de la taza de café cayendo y rebotando (y = y0 - 0.5*g*dt^2)
            dt_cup = max(0.0, t - 13.65)
            cup_y = max(0.0, 1.35 - 4.9 * dt_cup * dt_cup)
            if dt_cup > 0.52:
                # Pequeño rebote y taza volcada en el suelo con charco de café
                cup_y = 0.14 * peak(t, 14.32, 0.12)
                self.B(1.15, 0.02, 0.85, 1.15 * E(t, 14.2, 14.8), 0.03, 0.95 * E(t, 14.2, 14.8), coffee_dark, 1, rough=0.12)
                self.coffee_cup(M(1.15, cup_y + 0.12, 0.85, r=1.45), steam=True, t=t)
            else:
                self.coffee_cup(M(1.15, cup_y, 0.85, r=dt_cup * 2.2), steam=True, t=t)

            if t < 14.1:
                set_cam((0.35 + 0.5 * sin(t), 2.55, 5.4), (0.4, 2.35, 0.4), zoom=1.62)
                focus_d, dof = 5.0, 0.50
                white_flash = 0.65 * peak(t, 13.25, 0.22)
            else:
                # Plano detalle cinematográfico de la taza de café sola en el suelo mojado
                u = E(t, 14.1, 16.6)
                set_cam((0.65 + 0.45 * u, 0.95 - 0.25 * u, 2.75 - 0.55 * u), (1.15, 0.25, 0.85), zoom=1.88)
                focus_d, dof = 2.0, 0.65

        elif t < 21.45:
            # ESCENA 4 (16.75-21.45 s): Primer plano — BLUE con ojeras y manos con 4 dedos temblando con café
            u = E(t, 16.75, 21.45)
            self.city_world(t)
            tremor = 0.08 * sin(t * 38)
            sip = peak(t, 19.2, 0.85)
            draw_character_v2(
                self.st, M(0.0, 0.0, 0.4, b=0.12), PAL_BLUE, True,
                mood=-0.45, arms=(-0.35, -1.25 - 0.35 * sip + tremor), elbows=(-0.4, -0.95 - 0.25 * sip),
                tired=1.0, sweat=True, t=t
            )
            self.coffee_cup(M(0.45 + 0.04 * sin(t * 42), 2.15 + 0.38 * sip, 0.95 - 0.12 * sip), steam=True, t=t)
            set_cam((0.35 - 0.25 * u, 2.65, 3.65 - 0.55 * u), (0.05, 2.55, 0.45), zoom=1.82)
            focus_d, dof = 3.1, 0.68

        elif t < 26.55:
            # ESCENA 5 (21.45-26.55 s): PLANO CENITAL DE LA CIUDAD (como el cenital del bote en La isla!)
            u = E(t, 21.45, 26.55)
            self.city_world(t)
            # Peatones caminando en fila y BLUE escapando hacia el callejón lateral
            draw_character_v2(self.st, M(-1.2 + 3.6 * u, 0.0, 1.5 - 3.2 * u, b=-0.95), PAL_BLUE, True, mood=-0.7, run=0.72 * sin(t * 12), arms=(0.55 * sin(t * 12), -0.55 * sin(t * 12)), tired=1.0, t=t)
            draw_character_v2(self.st, M(-2.4, 0.0, -2.5 + 3.5 * u, b=0.0), PAL_PEATON1, False, run=0.35 * sin(t * 6), t=t, phase=1.0)
            draw_character_v2(self.st, M(2.4, 0.0, 3.2 - 3.2 * u, b=pi), PAL_PEATON2, False, run=0.35 * sin(t * 6), t=t, phase=2.0)
            # 3 drones barriendo con conos de luz vistos desde arriba
            self.drone(-2.5 + 4.5 * sin(t * 0.9), 5.6, -2.0 + 3.5 * u, t, alert=False, beam_h=5.4)
            self.drone(2.8 - 3.5 * cos(t * 0.8), 5.8, 2.5 - 4.0 * u, t, alert=True, beam_h=5.5)
            set_cam((0.4 * sin(u * pi), 13.5 - 1.5 * u, 4.8 - 1.2 * u), (0.0, 0.8, 0.0), zoom=1.45)
            focus_d, dof = 13.0, 0.35

        elif t < 31.45:
            # ESCENA 6 (26.55-31.45 s): BLUE corre por la última azotea para esconderse
            u = E(t, 26.55, 31.45)
            self.rooftop_world(t)
            bx = -3.8 + 4.4 * u
            bz = 1.6 - 3.8 * u
            stop = 1.0 - E(t, 30.2, 31.2)
            draw_character_v2(
                self.st, M(bx, 0.0, bz, b=-0.75 + 0.65 * (1 - stop)), PAL_BLUE, True,
                mood=-0.75, run=0.75 * sin(t * 13) * stop, arms=(0.55 * sin(t * 13) * stop, -0.55 * sin(t * 13) * stop),
                lean=0.22 * stop - 0.12 * (1 - stop), tired=1.0, sweat=True, t=t
            )
            set_cam((bx + 2.4, 2.35, bz + 4.2 - 0.8 * u), (bx, 2.15, bz), zoom=1.65)
            focus_d, dof = 4.4, 0.55

        elif t < 34.35:
            # ESCENA 7 (31.45-34.35 s): Primer plano dramático — los ojos de BLUE se cierran lentamente
            u = E(t, 31.45, 34.25)
            self.rooftop_world(t)
            shut = E(t, 32.1, 33.85)
            draw_character_v2(
                self.st, M(0.6, -0.55, -2.2, b=0.05), PAL_BLUE, True,
                mood=-0.35 * (1 - shut), arms=(-0.2, -0.2), tilt=-0.18 * shut,
                tired=1.0, shut=shut, sitting=True, t=t
            )
            set_cam((0.65, 2.25, 0.75 - 0.65 * u), (0.6, 2.15 - 0.10 * shut, -2.2), zoom=1.92)
            focus_d, dof = 2.8, 0.68
            eyelid_close = E(t, 32.85, 34.25)

        elif t < 38.80:
            # ESCENA 8 (34.35-38.80 s): Sirena del dron bajando justo encima de BLUE dormido -> luz pura
            u = E(t, 34.35, 38.80)
            self.rooftop_world(t)
            draw_character_v2(self.st, M(0.6, -0.55, -2.2, b=0.05), PAL_BLUE, True, mood=0.0, tilt=-0.22, shut=1.0, sitting=True, t=t)
            self.drone(0.6, 5.8 - 2.2 * u, -2.2, t, alert=True, beam_h=5.2)
            set_cam((1.8 - 0.6 * u, 3.65 - 0.45 * u, 2.2 - 0.8 * u), (0.6, 2.15, -2.2), zoom=1.65)
            focus_d, dof = 4.8, 0.50
            white_flash = E(t, 37.65, 38.75)

        elif t < 47.15:
            # ESCENA 9 (38.80-47.15 s): ¡EL GIRO! Valle real al amanecer dorado + cúpula lejana + BLUE despierta
            u = E(t, 38.80, 47.15)
            self.valley_dawn_world(t)
            wake = E(t, 39.2, 41.2)
            # BLUE sentado en la manta abriendo los ojos sin ojeras, maravillado mirando el cielo real!
            draw_character_v2(
                self.st, M(-0.35, -0.52, 0.25, b=-0.28), PAL_BLUE, True,
                mood=0.65 * wake, arms=(-0.3, -0.45 * wake), elbows=(-0.5, -0.6),
                tilt=0.22 * wake, yaw=0.25 * sin(t * 1.4), tired=0.0, shut=1.0 - wake, sitting=True, t=t
            )
            # El vecino descansado y sonriendo sentado a su derecha
            draw_character_v2(
                self.st, M(1.65, -0.52, -0.15, b=0.45), PAL_VECINO, False,
                mood=0.92, arms=(-0.3, -0.3), elbows=(-0.6, -0.6), tired=0.0, sitting=True, t=t, phase=1.1
            )
            if t < 42.6:
                # Gran plano épico revelando el cielo dorado, los árboles orgánicos y la cúpula de la ciudad al fondo
                set_cam((-1.4 + 2.2 * E(t, 38.8, 42.5), 3.45 - 1.15 * E(t, 38.8, 42.5), 6.8 - 1.6 * E(t, 38.8, 42.5)), (0.6, 1.85, -1.5), zoom=1.48)
                focus_d, dof = 6.8, 0.38
                white_flash = 1.0 - E(t, 38.80, 39.65)
            else:
                # Acercamiento cálido a BLUE y el vecino sonriendo en el pasto
                u2 = E(t, 42.6, 47.1)
                set_cam((0.45 + 0.65 * u2, 1.95, 4.45 - 0.75 * u2), (0.65, 1.85, 0.05), zoom=1.68)
                focus_d, dof = 4.2, 0.55

        else:
            # ESCENA 10 (47.15-57.00 s): Vecino habla con VISEMAS REALES + plano abierto final al amanecer
            self.valley_dawn_world(t)
            vis = get_viseme(t) if (47.40 <= t <= 55.52) else None
            draw_character_v2(
                self.st, M(-0.35, -0.52, 0.25, b=-0.42), PAL_BLUE, True,
                mood=0.88, arms=(-0.25, -0.25), elbows=(-0.5, -0.5),
                look=-0.35, tilt=0.08, tired=0.0, sitting=True, t=t
            )
            gest = 0.22 * sin(t * 7) if vis else 0.0
            draw_character_v2(
                self.st, M(1.65, -0.52, -0.15, b=0.42), PAL_VECINO, False,
                mood=0.90, arms=(-0.45 + gest, -0.35), elbows=(-0.75, -0.55),
                yaw=0.08 * sin(t * 3), viseme=vis, tired=0.0, sitting=True, t=t, phase=1.1
            )
            if t < 54.4:
                # Primer plano cinematográfico con DoF del vecino hablando tranquilo bajo luz dorada
                u = E(t, 47.15, 54.3)
                set_cam((0.95 + 0.25 * u, 2.10, 2.75 - 0.35 * u), (1.60, 2.02, -0.15), zoom=1.85)
                focus_d, dof = 2.9, 0.65
            else:
                # Plano abierto final elevándose suavemente sobre el valle dorado con la cúpula lejana atrás
                u = E(t, 54.4, 56.95)
                set_cam((0.55, 2.25 + 1.85 * u, 4.85 + 2.65 * u), (0.85, 1.95, -2.5), zoom=1.52 - 0.14 * u)
                focus_d, dof = 7.2, 0.35

        im = self.st.draw(focus_dist=focus_d, dof_strength=dof, bloom=bloom)

        # Transiciones dinámicas reales (whip-pan y zoom-blur)
        for wc in [6.55, 10.55, 16.75, 26.55]:
            dt = abs(t - wc)
            if dt < 0.09:
                im = whip_pan_blur(im, (1.0 - dt / 0.09) * 0.90)
        for zc in [21.45, 31.45, 47.15]:
            dt = abs(t - zc)
            if dt < 0.10:
                im = zoom_blur(im, (1.0 - dt / 0.10) * 0.85)

        # Efecto de párpados cerrándose (Escena 7)
        if eyelid_close > 0.02:
            dr_e = ImageDraw.Draw(im)
            bh = int(self.H * 0.52 * eyelid_close)
            dr_e.rectangle([0, 0, self.W, bh], fill="#060812")
            dr_e.rectangle([0, self.H - bh, self.W, self.H], fill="#060812")

        # Fundido blanco/cian en el haz del dron y el despertar
        if white_flash > 0.01:
            im = Image.blend(im, Image.new("RGB", (self.W, self.H), "#e6faff"), sat(white_flash))

        # Subtítulos sincronizados
        start, text = next(
            (float(line.split()[0]), line.partition(" ")[2])
            for line in reversed(subs.splitlines())
            if float(line.split()[0]) <= t
        )
        if text and not clean:
            pen = ImageDraw.Draw(im)
            hi = text in destacados
            pop_s = 1.0 + 0.08 * peak(t, start + 0.04, 0.05)
            y_base = 0.725 if (14.1 <= t <= 16.75) else 0.700
            for j, row in enumerate(text.split("|")):
                size = int((0.086 if hi else 0.074) * self.W * pop_s)
                f0 = font(size)
                face_font = font(int(size * min(1.0, 0.82 * self.W / max(1, f0.getlength(row)))))
                for offset in [0.0035, 0.0]:
                    pen.text(
                        (self.W * 0.49, self.H * (y_base + 0.055 * j + offset)),
                        row,
                        font=face_font,
                        anchor="mm",
                        fill="#100b1a" if offset else ("#ffda23" if hi else "white"),
                        stroke_width=round(0.0064 * self.W),
                        stroke_fill="#140e24",
                    )
        return im


if __name__ == "__main__":
    if "check" in sys.argv:
        clean_mode = "clean" in sys.argv
        r = InsomnioRenderer(360, 640)
        sheet = Image.new("RGB", (1080, 1920))
        times = [
            0.50, 2.80, 5.40, 7.80, 9.60, 11.80,
            13.10, 14.90, 16.20, 17.80, 19.30, 20.80,
            22.40, 24.50, 26.00, 27.60, 29.40, 30.80,
            32.00, 33.10, 33.90, 35.20, 36.80, 38.10,
            39.80, 41.20, 43.20, 45.20, 46.60, 48.20,
            50.20, 52.10, 53.80, 54.90, 55.90, 56.80,
        ]
        for i, moment in enumerate(times):
            sheet.paste(r.render_frame(moment, clean=clean_mode).resize((180, 320)), ((i % 6) * 180, (i // 6) * 320))
        sheet.save("clean.jpg" if clean_mode else "check.jpg", quality=95)
    elif "previews" in sys.argv:
        # Exporta fotos en alta resolución (540x960) de cada una de las 10 escenas para aprobación del creador
        r = InsomnioRenderer(540, 960)
        scenes_t = [
            ("01_avenida_dron", 2.80),
            ("02_vecino_cae", 8.80),
            ("03_dron_luz_taza", 14.90),
            ("04_manos_cafe", 19.20),
            ("05_cenital_ciudad", 24.20),
            ("06_carrera_azotea", 28.80),
            ("07_ojos_cerrandose", 33.10),
            ("08_sirena_dron", 36.20),
            ("09_valle_amanecer_cupula", 41.20),
            ("10_vecino_pasto_final", 51.80),
        ]
        out_dir = Path("previews")
        out_dir.mkdir(exist_ok=True)
        for name, ts in scenes_t:
            r.render_frame(ts, clean=False).save(out_dir / f"{name}.jpg", quality=92)
        # También una cuadrícula 5x2 grande (2160x1536) con las 10 escenas etiquetadas
        grid = Image.new("RGB", (1800, 1280))
        for idx, (name, ts) in enumerate(scenes_t):
            im = Image.open(out_dir / f"{name}.jpg").resize((360, 640), Image.Resampling.LANCZOS)
            grid.paste(im, ((idx % 5) * 360, (idx // 5) * 640))
        grid.save("escenas_aprobacion.jpg", quality=94)
        print("PREVIEWS_OK")
    else:
        start_f = int(sys.argv[1]) if len(sys.argv) > 2 else 0
        end_f = int(sys.argv[2]) if len(sys.argv) > 2 else SECONDS * FPS
        r = InsomnioRenderer(1080, 1920)
        for idx in range(start_f, end_f):
            sys.stdout.buffer.write(r.render_frame(idx / FPS, clean=False).tobytes())
