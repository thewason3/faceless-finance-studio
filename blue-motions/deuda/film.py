"""BLUE-MOTIONS · $10,000,000 sobre mi cabeza (52 s, 30 fps, 1080x1920, Motor PBR v2)."""

import json
import multiprocessing as mp
import sys
from functools import lru_cache
from math import cos, sin, pi, sqrt, exp
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parent))
from motor_v2 import StudioV2, M, unit, sat, viseme_from_char, draw_character_v2, BLUE_V2_PALETTE

SECONDS = 52
FPS = 30

# Alineación real carácter por carácter de ElevenLabs (voz blueoficial) para visemas
VISEMAS = json.loads((BASE_DIR / "visemas.json").read_text(encoding="utf8"))


def get_viseme(t):
    for s, e, ch in VISEMAS:
        if s <= t <= e:
            return ch
    return None


# Paletas de reparto adulto (estilo Roblox R15 joven adulto, audiencia 25-38)
# (piel, ropa_principal, cabello, acento, pantalon)
PAL_BLUE = BLUE_V2_PALETTE  # Hoodie azul cobalto, gorra azul atrás, emblema 1 blanco
PAL_VALERIA = ("f0b48a", "d93855", "3a1f2b", "ffd166", "1f2433")  # Chaqueta roja elegante
PAL_CARLOS = ("c9845b", "49566e", "1a1826", "5ce0c4", "242a3a")   # Traje gris azulado
PAL_JEFE = ("e2a47c", "1f2436", "7e8494", "d9a13b", "171b29")     # Don Esteban (traje oscuro, canas, dorado)
PAL_COLEGA = ("8d5538", "2b9c7a", "191421", "f5ebd6", "232a3d")   # Compañero de oficina

black = "12101f"
white = "f8faff"
cream = "f5ebd6"
gold = "ffbe09"
brass = "d9a13b"
wood_warm = "8c5230"
wood_dark = "59301c"
asphalt = "2a3040"
sidewalk = "c9c2b8"
glass_col = "7ab8e8"
red = "ff2347"
green_bill = "28c76f"
glow_warm = (1.0, -0.92, 0.62)
neon_green = (0.20, -1.0, 0.45)
neon_gold = (1.0, -0.84, 0.25)
sky_col = (-1.0, 0.0, 0.0)

subs = """0.00 En mi ciudad,
1.41 todos llevan un número
2.87 sobre la cabeza:
4.38 cuánto dinero te DEBEN.
6.14 La mayoría tiene cincuenta...
7.89 o CERO.
8.94 Pero esta mañana
10.07 desperté con
10.97 DIEZ MILLONES.
12.53 De pronto,
13.39 los que antes ni me saludaban
15.17 querían ser mis SOCIOS.
17.16 El problema era que yo
18.38 no sabía quién me debía tanto...
20.47 hasta que llegué al TRABAJO.
22.57 Cada vez que me acercaba
23.99 a la oficina de mi JEFE,
25.51 el número brillaba más FUERTE.
28.02 Abrí la puerta...
29.68 y vi mi PROYECTO
30.86 sobre su escritorio,
32.43 ya VENDIDO a su nombre.
34.28 Él sonrió nervioso
35.64 y me dijo:
36.52 ¡Oye, justo iba a darte
38.43 un bono de CINCUENTA DÓLARES!
40.88 En ese instante mi número subió
42.77 a DIEZ MILLONES CINCUENTA.
45.07 Solo saqué mi teléfono
46.27 y le dije:
47.17 Tranquilo jefe...
48.60 ahora todo el edificio
49.69 ya vio la FACTURA.
50.85"""

destacados = {
    "cuánto dinero te DEBEN.",
    "o CERO.",
    "DIEZ MILLONES.",
    "querían ser mis SOCIOS.",
    "hasta que llegué al TRABAJO.",
    "a la oficina de mi JEFE,",
    "el número brillaba más FUERTE.",
    "y vi mi PROYECTO",
    "ya VENDIDO a su nombre.",
    "un bono de CINCUENTA DÓLARES!",
    "a DIEZ MILLONES CINCUENTA.",
    "ya vio la FACTURA.",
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


def project_3d(pt, eye, target, zoom, W, H, near=0.04, far=120.0):
    """Proyecta un punto 3D (x,y,z) a coordenadas de píxel (px, py) exactas para etiquetas flotantes."""
    z = unit(np.subtract(eye, target))
    x = unit(np.cross([0.0, 1.0, 0.0], z))
    y = np.cross(z, x)
    R = np.array([x, y, z])
    v = np.eye(4)
    v[:3, :3] = R
    v[:3, 3] = -R @ eye
    proj = np.array(
        [
            [zoom * H / W, 0, 0, 0],
            [0, zoom, 0, 0],
            [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)],
            [0, 0, -1, 0],
        ]
    )
    clip = proj @ (v @ np.array([pt[0], pt[1], pt[2], 1.0]))
    if clip[3] <= 0.05:
        return None
    ndc = clip[:3] / clip[3]
    px = (ndc[0] * 0.5 + 0.5) * W
    py = (1.0 - (ndc[1] * 0.5 + 0.5)) * H
    return (px, py)


class DeudaRenderer:
    def __init__(self, width, height):
        self.W, self.H = width, height
        self.st = StudioV2(
            width,
            height,
            sky_bot=(1.0, 0.78, 0.52),
            sky_top=(0.18, 0.36, 0.72),
            fog=(0.88, 0.76, 0.68),
        )
        self.B = self.st.box

    def street_world(self):
        """Avenida urbana moderna al atardecer dorado (cafetería, edificios, farolas con Bloom)."""
        B = self.B
        B(0, 14, 0, 120, 100, 120, sky_col)
        # Acera de piedra clara y asfalto
        for ix in range(-6, 7):
            for iz in range(-3, 5):
                col = "d8d2c7" if (ix + iz) % 2 == 0 else "ccc5b8"
                B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, col, rough=0.42, tex=1)
        B(0, -0.18, 8.5, 28, 0.20, 7.0, asphalt, rough=0.72)

        # Fachada moderna de cafetería / edificio urbano detrás
        B(-3.5, 4.2, -4.6, 8.5, 8.4, 2.2, "2f3d59", rough=0.55)
        B(5.2, 5.2, -4.8, 8.5, 10.4, 2.4, "3b4c6b", rough=0.55)
        # Ventanales cálidos de la cafetería
        B(-3.5, 2.6, -3.45, 5.6, 3.4, 0.16, "f5c98a", rough=0.14, metal=0.25, tex=4)
        for wx in [-6.2, -3.5, -0.8]:
            B(wx, 2.6, -3.38, 0.22, 3.6, 0.22, "1c2336", rough=0.35, metal=0.5)
        # Toldo moderno azul marino
        B(-3.5, 4.55, -2.9, 6.2, 0.28, 1.4, "162647", rough=0.6)
        # Ventanas iluminadas del edificio derecho
        for wy in [2.4, 5.0, 7.6]:
            for wx in [2.8, 5.2, 7.6]:
                B(wx, wy, -3.55, 1.45, 1.55, 0.12, glow_warm if (int(wx + wy) % 2 == 0) else "6fa5d6", 1 if (int(wx + wy) % 2 == 0) else 0)

        # Farolas urbanas con luz cálida Bloom
        for lx in [-4.5, 3.8]:
            B(lx, 2.5, -1.9, 0.16, 5.0, 0.16, "202636", rough=0.3, metal=0.65, tex=4)
            B(lx, 5.05, -1.75, 0.45, 0.45, 0.45, glow_warm, 1)

    def office_world(self, door_open=0.0):
        """Oficina corporativa moderna con piso de madera, escritorios, ventanales y oficina del Jefe."""
        B = self.B
        B(0, 14, 0, 120, 100, 120, sky_col)
        # Piso de madera cálida pulida (tex=2)
        for ix in range(-6, 7):
            for iz in range(-5, 6):
                col = "b88456" if (ix + iz) % 2 == 0 else "a8764a"
                B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, col, rough=0.30, tex=2)

        # Pared trasera panorámica con ventanales y columnas oscuras
        B(0, 4.5, -5.8, 22, 9.0, 0.35, "e8e4dc", rough=0.65)
        B(0, 3.4, -5.62, 16, 4.8, 0.12, "8dc7f2", rough=0.10, metal=0.25, tex=4)
        for cx in [-6.5, -2.5, 2.5, 6.5]:
            B(cx, 4.2, -5.5, 0.38, 8.4, 0.38, "242b3d", rough=0.35, metal=0.4)

        # Lámparas colgantes de oficina con Bloom
        for lx in [-3.2, 0.0, 3.2]:
            B(lx, 5.4, -1.2, 2.0, 0.14, 0.26, glow_warm, 1)

        # Escritorios de empleados en la zona abierta (izquierda)
        for dz in [-1.8, 1.2]:
            B(-4.2, 1.15, dz, 2.1, 0.12, 1.2, "e6dfd5", rough=0.35)
            for lx in [-0.9, 0.9]:
                B(-4.2 + lx, 0.58, dz, 0.10, 1.15, 1.0, "242b3d", rough=0.35)
            # Monitor encendido
            B(-4.2, 1.62, dz - 0.25, 0.95, 0.58, 0.08, black, rough=0.2)
            B(-4.2, 1.62, dz - 0.20, 0.84, 0.48, 0.04, (0.35, -0.82, 1.0), 1)

        # Pared divisoria de cristal y puerta de la oficina del Jefe en x = 1.6
        B(1.6, 3.2, -3.5, 0.18, 6.4, 3.2, "30394f", rough=0.3, metal=0.5)
        B(1.6, 3.2, 2.4, 0.18, 6.4, 3.2, "30394f", rough=0.3, metal=0.5)
        # Puerta giratoria de madera oscura del Jefe en x = 1.6, z = -0.55
        DG = M(1.6, 0.0, -1.85, b=-1.35 * door_open)
        B(0, 2.25, 1.25, 0.16, 4.5, 2.5, wood_dark, g=DG, rough=0.45, tex=2)
        B(-0.12, 2.05, 2.15, 0.14, 0.12, 0.34, brass, g=DG, rough=0.16, metal=0.8, tex=4)

        # Escritorio ejecutivo del Jefe (Don Esteban) en x = 4.8, z = -0.6
        B(4.8, 1.25, -0.6, 1.85, 0.16, 3.4, wood_dark, rough=0.32, tex=2)
        B(4.8, 0.62, -0.6, 1.65, 1.22, 3.1, wood_warm, rough=0.48, tex=2)
        # Plano azul del proyecto de BLUE sobre el escritorio + sello rojo VENDIDO
        B(4.45, 1.36, -0.45, 0.95, 0.04, 1.25, "1c66ff", rough=0.35)
        B(4.45, 1.39, -0.45, 0.14, 0.03, 0.45, white, rough=0.25)  # emblema 1 de BLUE
        B(4.55, 1.40, -0.15, 0.56, 0.04, 0.24, red, rough=0.30)    # sello VENDIDO

    def draw_floating_tag(self, im, px, py, label, big=False, pulse=0.0, gold_mode=False):
        """Dibuja el número flotante estilo Custerk Blox sobre la cabeza de cada personaje."""
        if px is None or py is None:
            return
        dr = ImageDraw.Draw(im)
        base_sz = (0.068 if big else 0.048) * self.W * (1.0 + 0.14 * pulse)
        fnt = font(max(14, int(base_sz)))
        # Halo de brillo suave detrás del número grande
        if big:
            halo_col = "#ffd93b" if gold_mode else "#3dff85"
            dr.text((px, py), label, font=fnt, anchor="mm", fill=halo_col, stroke_width=max(3, int(self.W * 0.011)), stroke_fill="#12101f")
        fill_col = "#ffe14d" if gold_mode else ("#39ff7a" if big else "#f8faff")
        dr.text(
            (px, py),
            label,
            font=fnt,
            anchor="mm",
            fill=fill_col,
            stroke_width=max(2, int(self.W * (0.007 if big else 0.0055))),
            stroke_fill="#12101f",
        )

    def render_frame(self, t, clean=False):
        self.st.clear()
        focus_d, dof, bloom = None, 0.0, 0.26
        tags = []  # lista de (pos3d, label, big, pulse, gold_mode)

        def set_cam(eye, target, zoom=1.65):
            self.st.cam(eye, target, zoom=zoom)
            return eye, target, zoom

        if t < 6.05:
            # PLANO 1 (0-6.05 s): Avenida urbana. Gente con $50 y $0; BLUE aparece con $10,000,000 brillando!
            u = E(t, 0.0, 5.95)
            self.street_world()
            # Carlos ($50) y Valeria ($0) se frenan al ver a BLUE
            stop = E(t, 2.2, 2.9)
            draw_character_v2(self.st, M(-2.1 + 0.6 * (1 - stop), 0.0, 0.6, b=0.55), PAL_CARLOS, is_blue=False, mood=-0.65 * stop, arms=(-0.2, -0.5 * stop), look=0.7)
            draw_character_v2(self.st, M(2.2 - 0.4 * (1 - stop), 0.0, 0.9, b=-0.65), PAL_VALERIA, is_blue=False, mood=-0.70 * stop, arms=(-0.6 * stop, -0.2), look=-0.7)
            # BLUE v2 en el centro con hoodie azul
            draw_character_v2(self.st, M(0.0, 0.0, 0.2, b=0.08), PAL_BLUE, is_blue=True, mood=-0.35 * stop + 0.2, arms=(-0.2, -0.35), look=0.2)

            eye, tgt, zm = set_cam((0.35 * sin(u * 1.2), 2.35, 7.6 - 1.4 * E(t, 1.8, 4.8)), (0.0, 2.35, 0.3), zoom=1.52)
            focus_d, dof = 6.5, 0.45
            tags.append(((-2.1 + 0.6 * (1 - stop), 4.05, 0.6), "$50", False, 0.0, False))
            tags.append(((2.2 - 0.4 * (1 - stop), 4.05, 0.9), "$0", False, 0.0, False))
            if t > 1.45:
                tags.append(((0.0, 4.25, 0.2), "$10,000,000", True, peak(t, 2.1, 0.35), False))

        elif t < 8.85:
            # PLANO 2 (6.05-8.85 s): La mayoría tiene $50 o $0
            self.street_world()
            draw_character_v2(self.st, M(-1.15, 0.0, 0.6, b=0.22), PAL_CARLOS, is_blue=False, mood=-0.1, arms=(-0.25, -0.25), look=0.3)
            draw_character_v2(self.st, M(1.05, 0.0, 0.6, b=-0.22), PAL_VALERIA, is_blue=False, mood=-0.2, arms=(-0.2, -0.45), look=-0.3)
            eye, tgt, zm = set_cam((0.0, 2.45, 5.55), (0.0, 2.35, 0.6), zoom=1.65)
            focus_d, dof = 5.0, 0.55
            tags.append(((-1.15, 4.08, 0.6), "$50", False, peak(t, 7.2, 0.25), False))
            tags.append(((1.05, 4.08, 0.6), "$0", False, peak(t, 8.15, 0.25), False))

        elif t < 12.45:
            # PLANO 3 (8.85-12.45 s): BLUE despertó con $10,000,000 (contrapicado épico)
            u = E(t, 8.85, 12.2)
            self.street_world()
            draw_character_v2(self.st, M(0.0, 0.0, 0.4, b=0.14), PAL_BLUE, is_blue=True, mood=-0.55, arms=(-0.65, -0.55), elbows=(-0.85, -0.85), look=0.0, tilt=0.22, sweat=True)
            eye, tgt, zm = set_cam((0.45 - 0.35 * u, 2.25, 4.55 - 0.45 * u), (0.0, 2.75, 0.4), zoom=1.72)
            focus_d, dof = 4.2, 0.62
            tags.append(((0.0, 4.22, 0.4), "$10,000,000", True, peak(t, 11.2, 0.35), False))

        elif t < 17.05:
            # PLANO 4 (12.45-17.05 s): Todos quieren ser sus socios
            u = E(t, 12.45, 16.8)
            self.street_world()
            draw_character_v2(self.st, M(0.0, 0.0, 0.3, b=0.0), PAL_BLUE, is_blue=True, mood=-0.15, arms=(-0.2, -0.2), look=0.5 * sin(t * 2.5))
            draw_character_v2(self.st, M(-1.35, 0.0, 0.75, b=0.55), PAL_CARLOS, is_blue=False, mood=1.0, arms=(-0.3, -1.25), elbows=(-0.3, -0.6), look=0.6)
            draw_character_v2(self.st, M(1.35, 0.0, 0.75, b=-0.55), PAL_VALERIA, is_blue=False, mood=1.0, arms=(-1.25, -0.3), elbows=(-0.6, -0.3), look=-0.6)
            eye, tgt, zm = set_cam((0.0, 2.45, 5.85 - 0.45 * u), (0.0, 2.35, 0.5), zoom=1.62)
            focus_d, dof = 5.3, 0.55
            tags.append(((0.0, 4.22, 0.3), "$10,000,000", True, 0.0, False))
            tags.append(((-1.35, 4.05, 0.75), "$0", False, 0.0, False))
            tags.append(((1.35, 4.05, 0.75), "$50", False, 0.0, False))

        elif t < 22.45:
            # PLANO 5 (17.05-22.45 s): Llegada a la oficina corporativa (BLUE caminando hacia +X)
            u = E(t, 17.05, 22.3)
            self.office_world(door_open=0.0)
            bx = -2.6 + 2.4 * u
            draw_character_v2(self.st, M(bx, 0.0, 0.2, b=-1.05), PAL_BLUE, is_blue=True, mood=-0.1, run=0.45 * sin(t * 9), arms=(0.3 * sin(t * 9), -0.3 * sin(t * 9)), look=0.2)
            draw_character_v2(self.st, M(-4.2, 0.0, -0.6, b=-0.75), PAL_COLEGA, is_blue=False, mood=-0.45, look=0.6)
            draw_character_v2(self.st, M(-3.6, 0.0, 2.1, b=-0.95), PAL_VALERIA, is_blue=False, mood=-0.4, look=0.5)
            eye, tgt, zm = set_cam((bx + 2.6, 2.65, 5.4), (bx + 0.2, 2.35, 0.1), zoom=1.55)
            focus_d, dof = 5.6, 0.50
            tags.append(((bx, 4.20, 0.2), "$10,000,000", True, 0.0, False))
            tags.append(((-4.2, 4.02, -0.6), "$20", False, 0.0, False))

        elif t < 27.95:
            # PLANO 6 (22.45-27.95 s): Acercándose a la oficina del Jefe, el número brilla más fuerte (dorado!)
            u = E(t, 22.45, 27.8)
            self.office_world(door_open=0.0)
            bx = -0.6 + 1.45 * u
            draw_character_v2(self.st, M(bx, 0.0, -0.5, b=-1.05), PAL_BLUE, is_blue=True, mood=-0.25, run=0.35 * sin(t * 8), arms=(-0.2, -0.7 * E(t, 26.5, 27.8)), look=0.2)
            draw_character_v2(self.st, M(5.4, 0.0, -0.6, b=1.35), PAL_JEFE, is_blue=False, mood=0.45)
            eye, tgt, zm = set_cam((bx + 0.5, 2.55, 4.45 - 0.55 * u), (bx + 0.35, 2.45, -0.55), zoom=1.58)
            focus_d, dof = 4.7, 0.52
            pulse = 0.25 + 0.55 * u * (0.5 + 0.5 * sin(t * 12))
            tags.append(((bx, 4.22, -0.5), "$10,000,000", True, pulse, u > 0.35))

        elif t < 34.20:
            # PLANO 7 (27.95-34.20 s): Abre la puerta y descubre su proyecto vendido sobre el escritorio del Jefe
            dopen = E(t, 28.05, 29.15)
            self.office_world(door_open=dopen)
            draw_character_v2(self.st, M(2.45, 0.0, -0.55, b=-1.25), PAL_BLUE, is_blue=True, mood=-0.75, arms=(-0.5, -0.5), look=0.1)
            draw_character_v2(self.st, M(5.85, 0.0, -0.60, b=1.35), PAL_JEFE, is_blue=False, mood=-0.80, arms=(-0.9, -0.9), elbows=(-0.8, -0.8), sweat=True)
            if t < 30.1:
                eye, tgt, zm = set_cam((2.2, 2.55, 3.85), (4.1, 2.15, -0.55), zoom=1.60)
                focus_d, dof = 4.8, 0.50
            else:
                # Acercamiento al escritorio con el plano azul '1' + sello rojo VENDIDO y el Jefe asustado detrás
                u = E(t, 30.1, 33.8)
                eye, tgt, zm = set_cam((3.55, 2.65 - 0.20 * u, 2.05 - 0.40 * u), (4.75, 1.80, -0.55), zoom=1.72)
                focus_d, dof = 3.0, 0.52

        elif t < 40.80:
            # PLANO 8 (34.20-40.80 s): El Jefe sonríe nervioso de frente en 3/4 y ofrece bono de $50 (VISEMAS REALES 36.50-40.55 s)
            self.office_world(door_open=1.0)
            vis = get_viseme(t) if (36.50 <= t <= 40.55) else None
            draw_character_v2(
                self.st, M(5.55, 0.0, -0.60, b=0.85), PAL_JEFE, is_blue=False,
                mood=0.88, arms=(-0.35, -1.30), elbows=(-0.55, -0.45), look=0.25, viseme=vis, sweat=True
            )
            # Billete verde de $50 en la mano extendida del Jefe
            self.B(4.62, 2.18, 0.08, 0.42, 0.24, 0.04, green_bill, rough=0.42)
            eye, tgt, zm = set_cam((3.35, 2.65, 2.15), (5.35, 2.55, -0.55), zoom=1.82)
            focus_d, dof = 3.3, 0.62

        elif t < 44.95:
            # PLANO 9 (40.80-44.95 s): BLUE de frente en 3/4 mientras su número sube en vivo a $10,000,050!
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(2.65, 0.0, -0.55, b=-0.75), PAL_BLUE, is_blue=True, mood=0.25, arms=(-0.2, -0.2), look=-0.15)
            eye, tgt, zm = set_cam((4.65, 2.65, 2.25), (2.65, 2.78, -0.55), zoom=1.75)
            focus_d, dof = 3.4, 0.60
            upgraded = t >= 42.35
            label = "$10,000,050" if upgraded else "$10,000,000"
            tags.append(((2.65, 4.18, -0.55), label, True, peak(t, 42.55, 0.35), upgraded))

        else:
            # PLANO 10 (44.95-52.00 s): BLUE de frente en 3/4 saca el teléfono, habla con VISEMAS REALES y todo el edificio mira!
            self.office_world(door_open=1.0)
            vis = get_viseme(t) if (47.15 <= t <= 50.72) else None
            phone_up = E(t, 45.2, 46.1)
            draw_character_v2(
                self.st, M(2.65, 0.0, -0.55, b=-0.65), PAL_BLUE, is_blue=True,
                mood=0.72, arms=(-0.25, -1.35 * phone_up), elbows=(-0.3, -0.85 * phone_up),
                look=-0.15, viseme=vis
            )
            # Smartphone negro con punto rojo REC sostenido por BLUE
            if phone_up > 0.3:
                self.B(3.25, 2.38, 0.15, 0.18, 0.34, 0.06, black, rough=0.15, metal=0.6, tex=4)
                self.B(3.25, 2.46, 0.19, 0.07, 0.07, 0.03, (1.0, -0.15, 0.15), 1)
            # Don Esteban en pánico total mirando hacia BLUE
            draw_character_v2(self.st, M(5.55, 0.0, -0.60, b=0.95), PAL_JEFE, is_blue=False, mood=-0.98, arms=(-1.65, -1.65), elbows=(-1.1, -1.1), sweat=True)
            # Compañeros mirando en shock desde la oficina abierta hacia la oficina del Jefe
            draw_character_v2(self.st, M(0.45, 0.0, 0.85, b=-0.95), PAL_CARLOS, is_blue=False, mood=-0.85, look=-0.3)
            draw_character_v2(self.st, M(0.55, 0.0, -1.85, b=-1.05), PAL_VALERIA, is_blue=False, mood=-0.85, look=-0.3)
            draw_character_v2(self.st, M(-0.65, 0.0, -0.55, b=-1.15), PAL_COLEGA, is_blue=False, mood=-0.80, look=-0.2)

            if t < 50.45:
                eye, tgt, zm = set_cam((4.55, 2.60, 2.25), (2.75, 2.60, -0.45), zoom=1.78)
                focus_d, dof = 3.2, 0.62
                tags.append(((2.65, 4.18, -0.55), "$10,000,050", True, 0.0, True))
            else:
                # Remate final abierto: compañeros en shock + BLUE tranquilo con $10,000,050 + Jefe en pánico
                eye, tgt, zm = set_cam((3.05, 2.85, 6.45), (3.15, 2.15, -0.60), zoom=1.38)
                focus_d, dof = 7.0, 0.42
                tags.append(((2.65, 4.22, -0.55), "$10,000,050", True, 0.15, True))

        im = self.st.draw(focus_dist=focus_d, dof_strength=dof, bloom=bloom)

        # Destellos breves en revelaciones clave
        for v, col_hex in [(2.05, "#b8ffd4"), (28.15, "#ffe4b5"), (42.38, "#fff2a8")]:
            if abs(v - t) < 0.10:
                im = Image.blend(im, Image.new("RGB", (self.W, self.H), col_hex), 0.55 * (1 - abs(v - t) / 0.10))

        # Etiquetas flotantes sobre las cabezas (siempre visibles porque son parte diegética de la historia!)
        for pos3, lbl, big, pulse, gmode in tags:
            pt2 = project_3d(pos3, eye, tgt, zm, self.W, self.H)
            if pt2 is not None:
                self.draw_floating_tag(im, pt2[0], pt2[1], lbl, big=big, pulse=pulse, gold_mode=gmode)

        # Subtítulos sincronizados
        start, text = next(
            (float(line.split()[0]), line.partition(" ")[2])
            for line in reversed(subs.splitlines())
            if float(line.split()[0]) <= t
        )
        if text and not clean:
            pen = ImageDraw.Draw(im)
            hi = text in destacados
            pop = 1.0 + 0.08 * peak(t, start + 0.04, 0.05)
            y_base = 0.725 if (28.0 <= t <= 34.2) else 0.700
            for j, row in enumerate(text.split("|")):
                size = int((0.086 if hi else 0.074) * self.W * pop)
                f0 = font(size)
                face_font = font(int(size * min(1.0, 0.82 * self.W / max(1, f0.getlength(row)))))
                for offset in [0.0035, 0.0]:
                    pen.text(
                        (self.W * 0.49, self.H * (y_base + 0.055 * j + offset)),
                        row,
                        font=face_font,
                        anchor="mm",
                        fill="#120d1d" if offset else ("#ffda23" if hi else "white"),
                        stroke_width=round(0.0064 * self.W),
                        stroke_fill="#161024",
                    )
        return im


if __name__ == "__main__":
    if "check" in sys.argv:
        clean_mode = "clean" in sys.argv
        r = DeudaRenderer(360, 640)
        sheet = Image.new("RGB", (1080, 1920))
        times = [
            0.35, 2.25, 4.65, 6.85, 8.15, 10.65,
            11.55, 13.85, 15.65, 18.25, 21.15, 23.45,
            25.85, 27.35, 28.85, 30.85, 32.85, 34.85,
            36.95, 38.65, 39.85, 41.35, 42.65, 43.85,
            45.65, 46.75, 47.65, 48.95, 49.95, 50.40,
            50.75, 51.00, 51.25, 51.50, 51.75, 51.95,
        ]
        for i, moment in enumerate(times):
            sheet.paste(r.render_frame(moment, clean=clean_mode).resize((180, 320)), ((i % 6) * 180, (i // 6) * 320))
        sheet.save("clean.jpg" if clean_mode else "check.jpg", quality=95)
    else:
        start_f = int(sys.argv[1]) if len(sys.argv) > 2 else 0
        end_f = int(sys.argv[2]) if len(sys.argv) > 2 else SECONDS * FPS
        r = DeudaRenderer(1080, 1920)
        for idx in range(start_f, end_f):
            sys.stdout.buffer.write(r.render_frame(idx / FPS, clean=False).tobytes())
