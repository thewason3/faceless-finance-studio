"""BLUE-MOTIONS · $10,000,000 sobre mi cabeza v2 (52 s, 30 fps, 1080x1920, Motor PBR v2 Dinámico)."""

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
    unit,
    sat,
    draw_character_v2,
    BLUE_V2_PALETTE,
    elastic_pop,
    whip_pan_blur,
    zoom_blur,
)

SECONDS = 52
FPS = 30
VISEMAS = json.loads((BASE_DIR / "visemas.json").read_text(encoding="utf8"))


def get_viseme(t):
    for s, e, ch in VISEMAS:
        if s <= t <= e:
            return ch
    return None


# Paletas de reparto adulto (Roblox R15 joven adulto, audiencia 25-38)
PAL_BLUE = BLUE_V2_PALETTE
PAL_VALERIA = ("f0b48a", "d93855", "3a1f2b", "ffd166", "1f2433")
PAL_CARLOS = ("c9845b", "49566e", "1a1826", "5ce0c4", "242a3a")
PAL_JEFE = ("e2a47c", "1f2436", "7e8494", "d9a13b", "171b29")
PAL_COLEGA = ("8d5538", "2b9c7a", "191421", "f5ebd6", "232a3d")

black = "12101f"
white = "f8faff"
cream = "f5ebd6"
gold = "ffbe09"
brass = "d9a13b"
wood_warm = "8c5230"
wood_dark = "59301c"
asphalt = "2a3040"
red = "ff2347"
green_bill = "28c76f"
glow_warm = (1.0, -0.92, 0.62)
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


def project_3d(pt, eye, target, zoom, W, H, roll=0.0, near=0.04, far=120.0):
    z = unit(np.subtract(eye, target))
    x = unit(np.cross([0.0, 1.0, 0.0], z))
    y = np.cross(z, x)
    R = np.array([x * cos(roll) + y * sin(roll), y * cos(roll) - x * sin(roll), z])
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

    def street_world(self, t):
        """Avenida urbana viva con autos en movimiento, cafetería y farolas cálidas."""
        B = self.B
        B(0, 14, 0, 120, 100, 120, sky_col)
        for ix in range(-6, 7):
            for iz in range(-3, 5):
                col = "d8d2c7" if (ix + iz) % 2 == 0 else "ccc5b8"
                B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, col, rough=0.42, tex=1)
        B(0, -0.18, 8.8, 32, 0.20, 7.0, asphalt, rough=0.72)

        # Autos moviéndose continuamente por la calle (vida en el entorno)
        for idx, (spd, zpos, col) in enumerate([(6.5, 6.8, "e63946"), (-5.8, 9.2, "3a86ff"), (7.2, 7.6, "ffbe0b")]):
            cx = ((t * spd + idx * 11.0) % 34.0) - 17.0
            B(cx, 0.62, zpos, 2.8, 0.78, 1.45, col, rough=0.25, metal=0.35, tex=4)
            B(cx - 0.15, 1.22, zpos, 1.55, 0.56, 1.32, "99d6ff", rough=0.12, metal=0.4, tex=4)
            f_dir = 1.42 if spd > 0 else -1.42
            B(cx + f_dir, 0.62, zpos - 0.45, 0.12, 0.22, 0.24, glow_warm, 1)
            B(cx + f_dir, 0.62, zpos + 0.45, 0.12, 0.22, 0.24, glow_warm, 1)

        # Fachadas urbanas y cafetería
        B(-3.5, 4.2, -4.6, 8.5, 8.4, 2.2, "2f3d59", rough=0.55)
        B(5.2, 5.2, -4.8, 8.5, 10.4, 2.4, "3b4c6b", rough=0.55)
        B(-3.5, 2.6, -3.45, 5.6, 3.4, 0.16, "f5c98a", rough=0.14, metal=0.25, tex=4)
        for wx in [-6.2, -3.5, -0.8]:
            B(wx, 2.6, -3.38, 0.22, 3.6, 0.22, "1c2336", rough=0.35, metal=0.5)
        B(-3.5, 4.55, -2.9, 6.2, 0.28, 1.4, "162647", rough=0.6)
        for wy in [2.4, 5.0, 7.6]:
            for wx in [2.8, 5.2, 7.6]:
                B(wx, wy, -3.55, 1.45, 1.55, 0.12, glow_warm if (int(wx + wy) % 2 == 0) else "6fa5d6", 1 if (int(wx + wy) % 2 == 0) else 0)
        for lx in [-4.5, 3.8]:
            B(lx, 2.5, -1.9, 0.16, 5.0, 0.16, "202636", rough=0.3, metal=0.65, tex=4)
            B(lx, 5.05, -1.75, 0.45, 0.45, 0.45, glow_warm, 1)

    def office_world(self, door_open=0.0):
        B = self.B
        B(0, 14, 0, 120, 100, 120, sky_col)
        for ix in range(-6, 7):
            for iz in range(-5, 6):
                col = "b88456" if (ix + iz) % 2 == 0 else "a8764a"
                B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, col, rough=0.30, tex=2)
        B(0, 4.5, -5.8, 22, 9.0, 0.35, "e8e4dc", rough=0.65)
        B(0, 3.4, -5.62, 16, 4.8, 0.12, "8dc7f2", rough=0.10, metal=0.25, tex=4)
        for cx in [-6.5, -2.5, 2.5, 6.5]:
            B(cx, 4.2, -5.5, 0.38, 8.4, 0.38, "242b3d", rough=0.35, metal=0.4)
        for lx in [-3.2, 0.0, 3.2]:
            B(lx, 5.4, -1.2, 2.0, 0.14, 0.26, glow_warm, 1)
        for dz in [-1.8, 1.2]:
            B(-4.2, 1.15, dz, 2.1, 0.12, 1.2, "e6dfd5", rough=0.35)
            for lx in [-0.9, 0.9]:
                B(-4.2 + lx, 0.58, dz, 0.10, 1.15, 1.0, "242b3d", rough=0.35)
            B(-4.2, 1.62, dz - 0.25, 0.95, 0.58, 0.08, black, rough=0.2)
            B(-4.2, 1.62, dz - 0.20, 0.84, 0.48, 0.04, (0.35, -0.82, 1.0), 1)
        B(1.6, 3.2, -3.5, 0.18, 6.4, 3.2, "30394f", rough=0.3, metal=0.5)
        B(1.6, 3.2, 2.4, 0.18, 6.4, 3.2, "30394f", rough=0.3, metal=0.5)
        DG = M(1.6, 0.0, -1.85, b=-1.38 * door_open)
        B(0, 2.25, 1.25, 0.16, 4.5, 2.5, wood_dark, g=DG, rough=0.45, tex=2)
        B(-0.12, 2.05, 2.15, 0.14, 0.12, 0.34, brass, g=DG, rough=0.16, metal=0.8, tex=4)
        B(4.8, 1.25, -0.6, 1.85, 0.16, 3.4, wood_dark, rough=0.32, tex=2)
        B(4.8, 0.62, -0.6, 1.65, 1.22, 3.1, wood_warm, rough=0.48, tex=2)
        B(4.45, 1.36, -0.45, 0.95, 0.04, 1.25, "1c66ff", rough=0.35)
        B(4.45, 1.39, -0.45, 0.14, 0.03, 0.45, white, rough=0.25)
        B(4.55, 1.40, -0.15, 0.56, 0.04, 0.24, red, rough=0.30)

    def draw_floating_tag(self, im, px, py, label, big=False, scale_mult=1.0, gold_mode=False):
        if px is None or py is None or scale_mult <= 0.05:
            return
        dr = ImageDraw.Draw(im)
        base_sz = (0.068 if big else 0.048) * self.W * scale_mult
        fnt = font(max(14, int(base_sz)))
        if big:
            halo_col = "#ffd93b" if gold_mode else "#3dff85"
            dr.text((px, py), label, font=fnt, anchor="mm", fill=halo_col, stroke_width=max(3, int(self.W * 0.011)), stroke_fill="#12101f")
        fill_col = "#ffe14d" if gold_mode else ("#39ff7a" if big else "#f8faff")
        dr.text(
            (px, py), label, font=fnt, anchor="mm", fill=fill_col,
            stroke_width=max(2, int(self.W * (0.007 if big else 0.0055))), stroke_fill="#12101f",
        )

    def render_frame(self, t, clean=False):
        self.st.clear()
        focus_d, dof, bloom = None, 0.0, 0.26
        roll = 0.0
        tags = []

        # Micro-movimiento orgánico handheld (nunca cámara muerta)
        hx = 0.035 * sin(t * 2.3) + 0.015 * cos(t * 5.7)
        hy = 0.025 * cos(t * 2.7) + 0.012 * sin(t * 6.1)

        def set_cam(eye, target, zoom=1.65, r=0.0):
            e2 = (eye[0] + hx, eye[1] + hy, eye[2])
            self.st.cam(e2, target, zoom=zoom, roll=r)
            return e2, target, zoom, r

        if t < 2.15:
            # PLANO 1 (0-2.15 s): Tracking shot dinámico en la avenida con peatones caminando de verdad
            u = E(t, 0.0, 2.15)
            self.street_world(t)
            cx = -3.4 + 1.5 * u
            vx = 3.2 - 1.1 * u
            bx = -0.8 + 0.8 * u
            draw_character_v2(self.st, M(cx, 0.0, 0.8, b=-1.1), PAL_CARLOS, False, mood=0.1, run=0.55 * sin(t * 9), arms=(0.45 * sin(t * 9), -0.45 * sin(t * 9)), t=t, phase=0.5)
            draw_character_v2(self.st, M(vx, 0.0, 0.6, b=1.1), PAL_VALERIA, False, mood=0.15, run=0.55 * sin(t * 9.5 + 1), arms=(0.45 * sin(t * 9.5 + 1), -0.45 * sin(t * 9.5 + 1)), t=t, phase=1.4)
            draw_character_v2(self.st, M(bx, 0.0, 0.2, b=-0.45 + 0.45 * u), PAL_BLUE, True, mood=0.25, run=0.5 * sin(t * 8.5), arms=(0.4 * sin(t * 8.5), -0.4 * sin(t * 8.5)), t=t, phase=0.0)
            eye, tgt, zm, roll = set_cam((-1.4 + 1.6 * u, 2.45 - 0.15 * u, 7.9 - 1.3 * u), (bx, 2.25, 0.4), zoom=1.48 + 0.12 * u, r=0.02 * sin(t * 2))
            focus_d, dof = 6.8, 0.45
            tags.append(((cx, 4.10, 0.8), "$50", False, 1.0, False))
            tags.append(((vx, 4.10, 0.6), "$0", False, 1.0, False))

        elif t < 4.40:
            # PLANO 2 (2.15-4.40 s): ¡POP ELÁSTICO de $10,000,000! BLUE frena y salta, vecinos saltan atrás del susto!
            u = E(t, 2.15, 4.40)
            pop = elastic_pop((t - 2.18) / 0.65)
            jump = 0.28 * peak(t, 2.45, 0.22)
            self.street_world(t)
            draw_character_v2(self.st, M(-1.9 - 0.45 * E(t, 2.3, 3.0), jump, 0.8, b=0.65), PAL_CARLOS, False, mood=-0.85, arms=(-1.35, -1.25), elbows=(-0.8, -0.8), lean=-0.18, yaw=0.25, stretch=1 + 0.1 * peak(t, 2.45, 0.15), t=t, phase=0.5)
            draw_character_v2(self.st, M(2.1 + 0.45 * E(t, 2.3, 3.0), jump, 0.6, b=-0.65), PAL_VALERIA, False, mood=-0.88, arms=(-1.35, -1.45), elbows=(-0.8, -0.8), lean=-0.18, yaw=-0.25, stretch=1 + 0.1 * peak(t, 2.45, 0.15), t=t, phase=1.4)
            draw_character_v2(self.st, M(0.0, 0.18 * peak(t, 2.3, 0.18), 0.2, b=0.0), PAL_BLUE, True, mood=-0.75, arms=(-0.95, -0.95), elbows=(-0.85, -0.85), tilt=0.24 * E(t, 2.3, 3.2), stretch=1 + 0.12 * peak(t, 2.25, 0.14), sweat=True, t=t)
            eye, tgt, zm, roll = set_cam((0.95 * sin(u * 1.4), 2.20 + 0.25 * u, 6.2 - 1.15 * u), (0.0, 2.45, 0.25), zoom=1.60 + 0.14 * E(t, 2.15, 2.6), r=-0.035 * sin(u * pi))
            focus_d, dof = 5.4, 0.52
            tags.append(((-1.9 - 0.45 * E(t, 2.3, 3.0), 4.10 + jump, 0.8), "$50", False, 1.0, False))
            tags.append(((2.1 + 0.45 * E(t, 2.3, 3.0), 4.10 + jump, 0.6), "$0", False, 1.0, False))
            tags.append(((0.0, 4.28, 0.2), "$10,000,000", True, pop, False))

        elif t < 6.10:
            # PLANO 3 (4.40-6.10 s): Órbita rápida 45° alrededor de BLUE desconcertado
            u = E(t, 4.40, 6.10)
            self.street_world(t)
            draw_character_v2(self.st, M(0.0, 0.0, 0.2, b=0.0), PAL_BLUE, True, mood=-0.45, arms=(-0.55, -0.75), elbows=(-0.7, -0.9), yaw=0.35 * sin(t * 4), tilt=0.18, sweat=True, t=t)
            draw_character_v2(self.st, M(-2.3, 0.0, 0.8, b=0.75), PAL_CARLOS, False, mood=-0.7, arms=(-0.3, -1.45), elbows=(-0.3, -0.2), t=t, phase=0.5)
            draw_character_v2(self.st, M(2.4, 0.0, 0.7, b=-0.75), PAL_VALERIA, False, mood=-0.7, arms=(-1.45, -0.3), elbows=(-0.2, -0.3), t=t, phase=1.4)
            ang = -0.45 + 0.95 * u
            eye, tgt, zm, roll = set_cam((4.8 * sin(ang), 2.35 + 0.2 * u, 0.2 + 4.8 * cos(ang)), (0.0, 2.55, 0.2), zoom=1.68, r=0.025 * sin(u * pi))
            focus_d, dof = 4.8, 0.58
            tags.append(((0.0, 4.25, 0.2), "$10,000,000", True, 1.0 + 0.06 * sin(t * 8), False))

        elif t < 7.85:
            # PLANO 4 (6.10-7.85 s): Whip-pan a Carlos ($50) caminando y encogiéndose de hombros
            u = E(t, 6.10, 7.85)
            self.street_world(t)
            cx = -0.4 + 0.9 * u
            draw_character_v2(self.st, M(cx, 0.0, 0.5, b=-0.35), PAL_CARLOS, False, mood=-0.15, run=0.4 * sin(t * 8), arms=(-0.85, -0.85), elbows=(-0.95, -0.95), tilt=0.08 * sin(t * 5), t=t, phase=0.5)
            eye, tgt, zm, roll = set_cam((cx + 0.45, 2.40, 4.45 - 0.55 * u), (cx, 2.40, 0.5), zoom=1.74)
            focus_d, dof = 4.0, 0.58
            tags.append(((cx, 4.12, 0.5), "$50", False, elastic_pop((t - 6.15) / 0.5), False))

        elif t < 8.90:
            # PLANO 5 (7.85-8.90 s): Punch-in a Valeria ($0) negando con la cabeza
            u = E(t, 7.85, 8.90)
            self.street_world(t)
            draw_character_v2(self.st, M(0.0, 0.0, 0.5, b=0.22), PAL_VALERIA, False, mood=-0.45, arms=(-0.65, -0.65), elbows=(-0.7, -0.7), yaw=0.35 * sin(t * 14), lean=0.08, t=t, phase=1.4)
            eye, tgt, zm, roll = set_cam((-0.35 + 0.45 * u, 2.45, 3.85 - 0.55 * u), (0.0, 2.45, 0.5), zoom=1.82)
            focus_d, dof = 3.5, 0.62
            tags.append(((0.0, 4.12, 0.5), "$0", False, elastic_pop((t - 7.90) / 0.45), False))

        elif t < 12.45:
            # PLANO 6 (8.90-12.45 s): Contrapicado orbital épico sobre BLUE retrocediendo asombrado bajo $10,000,000
            u = E(t, 8.90, 12.45)
            self.street_world(t)
            bz = 0.7 - 0.5 * u
            draw_character_v2(self.st, M(0.0, 0.0, bz, b=0.12 - 0.24 * u), PAL_BLUE, True, mood=-0.75, run=-0.35 * sin(t * 7) * (1 - E(t, 11.2, 11.8)), arms=(-1.55, -1.55), elbows=(-1.15, -1.15), lean=-0.14, tilt=0.26, sweat=True, t=t)
            ang = -0.35 + 0.75 * u
            eye, tgt, zm, roll = set_cam((3.9 * sin(ang), 1.95 + 0.35 * u, bz + 3.9 * cos(ang)), (0.0, 2.72, bz), zoom=1.70 + 0.16 * E(t, 10.9, 11.6), r=-0.04 * sin(u * pi))
            focus_d, dof = 3.9, 0.65
            tags.append(((0.0, 4.24, bz), "$10,000,000", True, 1.0 + 0.24 * peak(t, 11.35, 0.35), False))

        elif t < 14.80:
            # PLANO 7 (12.45-14.80 s): Carlos corre literalmente hacia BLUE extendiendo la mano con entusiasmo exagerado
            u = E(t, 12.45, 14.80)
            self.street_world(t)
            cx = -3.4 + 2.25 * u
            draw_character_v2(self.st, M(cx, 0.0, 0.55, b=-1.05 + 0.55 * u), PAL_CARLOS, False, mood=1.0, run=0.75 * sin(t * 13) * (1 - E(t, 14.1, 14.6)), arms=(-0.3, -1.45), elbows=(-0.3, -0.35), lean=0.18, t=t, phase=0.5)
            draw_character_v2(self.st, M(0.25 + 0.35 * E(t, 13.4, 14.4), 0.0, 0.35, b=0.45), PAL_BLUE, True, mood=-0.35, arms=(-0.6, -0.4), elbows=(-0.8, -0.7), lean=-0.16, yaw=0.25, t=t)
            eye, tgt, zm, roll = set_cam((0.35 - 0.55 * u, 2.35, 5.25 - 0.75 * u), (-0.35, 2.30, 0.45), zoom=1.64)
            focus_d, dof = 4.6, 0.55
            tags.append(((0.25 + 0.35 * E(t, 13.4, 14.4), 4.22, 0.35), "$10,000,000", True, 1.0, False))
            tags.append(((cx, 4.05, 0.55), "$0", False, 1.0, False))

        elif t < 17.05:
            # PLANO 8 (14.80-17.05 s): Contraplano dinámico — Valeria entra rápido por la derecha ofreciendo café
            u = E(t, 14.80, 17.05)
            self.street_world(t)
            vx = 3.2 - 1.95 * u
            draw_character_v2(self.st, M(vx, 0.0, 0.65, b=0.85 - 0.35 * u), PAL_VALERIA, False, mood=1.0, run=0.65 * sin(t * 12) * (1 - E(t, 16.3, 16.8)), arms=(-1.35, -0.3), elbows=(-0.55, -0.3), lean=0.14, t=t, phase=1.4)
            # Vaso de café en mano de Valeria
            self.B(vx - 0.55, 2.08, 0.88, 0.24, 0.34, 0.24, cream, 1, rough=0.35)
            self.B(vx - 0.55, 2.26, 0.88, 0.26, 0.06, 0.26, black, 1, rough=0.25)
            draw_character_v2(self.st, M(-0.25, 0.0, 0.35, b=-0.45), PAL_BLUE, True, mood=-0.20, arms=(-0.3, -0.3), elbows=(-0.5, -0.5), yaw=-0.25 + 0.55 * sin(t * 4), lean=-0.10, t=t)
            eye, tgt, zm, roll = set_cam((-0.45 + 0.65 * u, 2.40, 5.15 - 0.65 * u), (0.45, 2.35, 0.5), zoom=1.68)
            focus_d, dof = 4.5, 0.55
            tags.append(((-0.25, 4.22, 0.35), "$10,000,000", True, 1.0, False))
            tags.append(((vx, 4.05, 0.65), "$50", False, 1.0, False))

        elif t < 20.45:
            # PLANO 9 (17.05-20.45 s): Tracking frontal retrocediendo delante de BLUE entrando a la oficina
            u = E(t, 17.05, 20.45)
            self.office_world(door_open=0.0)
            bx = -3.8 + 2.8 * u
            draw_character_v2(self.st, M(bx, 0.0, 0.25, b=-1.15), PAL_BLUE, True, mood=-0.18, run=0.62 * sin(t * 10), arms=(0.5 * sin(t * 10), -0.5 * sin(t * 10)), elbows=(-0.45, -0.45), lean=0.10, t=t)
            # Compañeros giran bruscamente la cabeza y torso al verlo pasar
            turn = E(t, 18.0, 19.2)
            draw_character_v2(self.st, M(-4.2, 0.0, -0.65, b=-0.4 - 0.6 * turn), PAL_COLEGA, False, mood=-0.65 * turn, torso_yaw=-0.3 * turn, yaw=-0.35 * turn, arms=(-0.4, -0.6 * turn), t=t, phase=2.1)
            draw_character_v2(self.st, M(-2.8, 0.0, 2.15, b=-1.8 + 0.7 * turn), PAL_VALERIA, False, mood=-0.6 * turn, yaw=0.35 * turn, t=t, phase=1.4)
            eye, tgt, zm, roll = set_cam((bx + 2.8, 2.45 + 0.15 * sin(t * 4), 4.65 - 0.5 * u), (bx, 2.35, 0.15), zoom=1.62)
            focus_d, dof = 4.9, 0.52
            tags.append(((bx, 4.22, 0.25), "$10,000,000", True, 1.0, False))
            tags.append(((-4.2, 4.02, -0.65), "$20", False, 1.0, False))

        elif t < 22.55:
            # PLANO 10 (20.45-22.55 s): Plano lateral dinámico — BLUE frena al ver la oficina del Jefe
            u = E(t, 20.45, 22.55)
            self.office_world(door_open=0.0)
            bx = -1.0 + 0.8 * u
            draw_character_v2(self.st, M(bx, 0.0, -0.35, b=-1.25), PAL_BLUE, True, mood=-0.35, run=0.45 * sin(t * 9) * (1 - E(t, 21.8, 22.4)), arms=(-0.25, -0.55 * u), lean=0.08, t=t)
            eye, tgt, zm, roll = set_cam((bx + 0.8, 2.35, 4.35 - 0.65 * u), (bx + 0.5, 2.35, -0.45), zoom=1.68)
            focus_d, dof = 4.2, 0.55
            tags.append(((bx, 4.22, -0.35), "$10,000,000", True, 1.0 + 0.12 * u, False))

        elif t < 25.45:
            # PLANO 11 (22.55-25.45 s): Tracking tenso hacia la puerta del Jefe — $10,000,000 pulsa dorado
            u = E(t, 22.55, 25.45)
            self.office_world(door_open=0.0)
            bx = -0.2 + 1.05 * u
            draw_character_v2(self.st, M(bx, 0.0, -0.50, b=-1.10), PAL_BLUE, True, mood=-0.35, run=0.42 * sin(t * 8), arms=(-0.2, -0.45), lean=0.10, t=t)
            draw_character_v2(self.st, M(5.4, 0.0, -0.60, b=1.35), PAL_JEFE, False, mood=0.4, t=t, phase=3.1)
            eye, tgt, zm, roll = set_cam((bx + 0.55, 2.55, 4.15 - 0.65 * u), (bx + 0.25, 2.45, -0.50), zoom=1.66 + 0.08 * u, r=0.02 * sin(t * 5))
            focus_d, dof = 4.2, 0.55
            pulse = 1.0 + 0.22 * (0.5 + 0.5 * sin(t * 14))
            tags.append(((bx, 4.22, -0.50), "$10,000,000", True, pulse, u > 0.25))

        elif t < 27.95:
            # PLANO 12 (25.45-27.95 s): Dolly-in intenso sobre BLUE estirando la mano hacia la manija dorada (sin obstrucción de pared)
            u = E(t, 25.45, 27.95)
            self.office_world(door_open=0.0)
            draw_character_v2(self.st, M(0.85, 0.0, -0.50, b=-0.95), PAL_BLUE, True, mood=-0.45, arms=(-0.25, -1.25 * u), elbows=(-0.3, -0.25), lean=0.14 * u, t=t)
            eye, tgt, zm, roll = set_cam((0.35 + 0.25 * u, 2.60, 2.75 - 0.65 * u), (0.95, 2.65, -0.50), zoom=1.78 + 0.14 * u)
            focus_d, dof = 3.0, 0.65
            tags.append(((0.85, 4.20, -0.50), "$10,000,000", True, 1.15 + 0.18 * sin(t * 18), True))

        elif t < 30.15:
            # PLANO 13 (27.95-30.15 s): ¡Puerta abierta con inercia + Dolly-through! El Jefe salta asustado!
            u = E(t, 27.95, 30.15)
            dopen = elastic_pop((t - 28.0) / 0.85)
            self.office_world(door_open=min(1.05, dopen))
            j_jump = 0.25 * peak(t, 28.65, 0.22)
            draw_character_v2(self.st, M(1.65 + 0.85 * u, 0.0, -0.55, b=-1.15), PAL_BLUE, True, mood=-0.75, run=0.45 * sin(t * 10) * (1 - E(t, 29.6, 30.1)), arms=(-0.4, -0.95 * (1 - u)), lean=0.12, t=t)
            draw_character_v2(self.st, M(5.75, j_jump, -0.60, b=1.25), PAL_JEFE, False, mood=-0.92, arms=(-1.55, -1.55), elbows=(-0.9, -0.9), lean=-0.20, stretch=1 + 0.12 * peak(t, 28.65, 0.16), sweat=True, t=t, phase=3.1)
            eye, tgt, zm, roll = set_cam((1.65 + 1.35 * u, 2.55, 4.25 - 0.95 * u), (4.25, 2.15, -0.55), zoom=1.58 + 0.10 * u)
            focus_d, dof = 4.6, 0.50

        elif t < 32.45:
            # PLANO 14 (30.15-32.45 s): Órbita rápida sobre el escritorio: plano azul '1' + sello rojo VENDIDO
            u = E(t, 30.15, 32.45)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(5.75, 0.0, -0.60, b=1.15), PAL_JEFE, False, mood=-0.85, arms=(-0.9, -0.9), lean=0.12, sweat=True, t=t, phase=3.1)
            eye, tgt, zm, roll = set_cam((3.35 + 0.85 * u, 2.55 - 0.35 * u, 1.85 - 0.55 * u), (4.55, 1.48, -0.42), zoom=1.78 + 0.14 * u, r=-0.04 * sin(u * pi))
            focus_d, dof = 2.5, 0.60

        elif t < 34.25:
            # PLANO 15 (32.45-34.25 s): Tilt-up rápido desde el contrato hasta la cara sudorosa del Jefe
            u = E(t, 32.45, 34.25)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(5.55, 0.0, -0.60, b=0.90), PAL_JEFE, False, mood=-0.85, arms=(-1.15, -1.15), elbows=(-1.1, -1.1), lean=-0.10, yaw=-0.18 + 0.36 * sin(t * 7), sweat=True, t=t, phase=3.1)
            eye, tgt, zm, roll = set_cam((3.45, 1.95 + 0.75 * u, 2.15 - 0.35 * u), (5.35, 1.65 + 0.95 * u, -0.58), zoom=1.82)
            focus_d, dof = 3.0, 0.65

        elif t < 36.50:
            # PLANO 16 (34.25-36.50 s): Handheld nervioso — Jefe saca billete de $50 con sonrisa tensa
            u = E(t, 34.25, 36.50)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(5.55, 0.0, -0.60, b=0.85), PAL_JEFE, False, mood=0.85, arms=(-0.3, -1.25 * u), elbows=(-0.5, -0.55), lean=0.14 * u, tilt=0.06 * sin(t * 8), sweat=True, t=t, phase=3.1)
            if u > 0.3:
                self.B(4.70, 1.85 + 0.35 * u, 0.05, 0.42, 0.24, 0.04, green_bill, rough=0.42)
            eye, tgt, zm, roll = set_cam((3.35 + 0.15 * sin(t * 5), 2.65, 2.25 - 0.25 * u), (5.35, 2.55, -0.55), zoom=1.84)
            focus_d, dof = 3.2, 0.65

        elif t < 40.80:
            # PLANO 17 (36.50-40.80 s): Jefe hablando con VISEMAS REALES agitando el billete de $50
            u = E(t, 36.50, 40.80)
            self.office_world(door_open=1.0)
            vis = get_viseme(t) if (36.50 <= t <= 40.55) else None
            wave = sin(t * 11)
            draw_character_v2(
                self.st, M(5.55, 0.0, -0.60, b=0.85), PAL_JEFE, False,
                mood=0.92, arms=(-0.45 + 0.22 * wave, -1.35 + 0.25 * wave), elbows=(-0.65, -0.45 + 0.2 * wave),
                lean=0.16 + 0.05 * sin(t * 6), yaw=0.12 * sin(t * 5), tilt=0.06 * cos(t * 7),
                viseme=vis, sweat=True, t=t, phase=3.1
            )
            self.B(4.62 + 0.06 * wave, 2.18 + 0.08 * wave, 0.08, 0.42, 0.24, 0.04, green_bill, rough=0.42)
            eye, tgt, zm, roll = set_cam((3.25 + 0.35 * sin(u * 2.2), 2.62, 2.15 - 0.35 * u), (5.35, 2.55, -0.55), zoom=1.85 + 0.10 * u)
            focus_d, dof = 3.1, 0.65

        elif t < 42.45:
            # PLANO 18 (40.80-42.45 s): Contraplano rápido sobre BLUE mirando serio y frío
            u = E(t, 40.80, 42.45)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(2.65, 0.0, -0.55, b=-0.75), PAL_BLUE, True, mood=0.10, arms=(-0.35, -0.35), elbows=(-0.85, -0.85), tilt=-0.06 + 0.08 * u, yaw=-0.12 * u, t=t)
            eye, tgt, zm, roll = set_cam((4.65 - 0.35 * u, 2.65, 2.35 - 0.35 * u), (2.65, 2.75, -0.55), zoom=1.76 + 0.08 * u)
            focus_d, dof = 3.3, 0.62
            tags.append(((2.65, 4.18, -0.55), "$10,000,000", True, 1.0, False))

        elif t < 45.00:
            # PLANO 19 (42.45-45.00 s): ¡KA-CHING! Punch-in elástico: sube a $10,000,050 dorado + sonrisa de lado de BLUE
            u = E(t, 42.45, 45.00)
            pop = elastic_pop((t - 42.45) / 0.65)
            shake = 0.05 * sin(t * 55) * peak(t, 42.55, 0.16)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(2.65, 0.0, -0.55, b=-0.72), PAL_BLUE, True, mood=0.65 * E(t, 42.6, 43.4), arms=(-0.25, -0.45), elbows=(-0.55, -0.75), tilt=0.06, yaw=-0.08, t=t)
            eye, tgt, zm, roll = set_cam((4.35 + shake, 2.68 + shake, 2.05 - 0.35 * u), (2.65, 2.82, -0.55), zoom=1.84 + 0.12 * peak(t, 42.55, 0.25))
            focus_d, dof = 3.0, 0.65
            tags.append(((2.65, 4.18, -0.55), "$10,000,050", True, pop, True))

        elif t < 47.15:
            # PLANO 20 (45.00-47.15 s): BLUE saca su teléfono con movimiento fluido hacia el Jefe
            u = E(t, 45.00, 47.15)
            p_up = elastic_pop((t - 45.15) / 0.85)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(2.65, 0.0, -0.55, b=-0.65), PAL_BLUE, True, mood=0.72, arms=(-0.25, -1.38 * p_up), elbows=(-0.35, -0.82 * p_up), lean=0.08 * p_up, t=t)
            if p_up > 0.25:
                self.B(3.25, 1.95 + 0.45 * p_up, 0.15, 0.18, 0.34, 0.06, black, rough=0.15, metal=0.6, tex=4)
                self.B(3.25, 2.03 + 0.45 * p_up, 0.19, 0.07, 0.07, 0.03, (1.0, -0.15, 0.15), 1)
            # Compañeros empiezan a correr al fondo hacia el ventanal
            run_c = E(t, 45.5, 47.15)
            draw_character_v2(self.st, M(-1.2 + 1.5 * run_c, 0.0, 0.85, b=-0.95), PAL_CARLOS, False, mood=-0.75, run=0.6 * sin(t * 11), t=t, phase=0.5)
            eye, tgt, zm, roll = set_cam((4.65 - 0.35 * u, 2.55, 2.45 - 0.25 * u), (2.75, 2.55, -0.40), zoom=1.74 + 0.08 * u)
            focus_d, dof = 3.2, 0.62
            tags.append(((2.65, 4.18, -0.55), "$10,000,050", True, 1.0, True))

        elif t < 50.55:
            # PLANO 21 (47.15-50.55 s): BLUE hablando tranquilo con VISEMAS REALES + compañeros llegando atrás
            u = E(t, 47.15, 50.55)
            self.office_world(door_open=1.0)
            vis = get_viseme(t) if (47.15 <= t <= 50.72) else None
            gest = 0.22 * sin(t * 8)
            draw_character_v2(
                self.st, M(2.65, 0.0, -0.55, b=-0.65), PAL_BLUE, True,
                mood=0.78, arms=(-0.45 + gest, -1.38), elbows=(-0.65 + gest, -0.82),
                yaw=-0.12 + 0.14 * sin(t * 4), tilt=0.05 * cos(t * 5), viseme=vis, t=t
            )
            self.B(3.25, 2.40, 0.15, 0.18, 0.34, 0.06, black, rough=0.15, metal=0.6, tex=4)
            if int(t * 4) % 2 == 0:
                self.B(3.25, 2.48, 0.19, 0.07, 0.07, 0.03, (1.0, -0.15, 0.15), 1)
            # Compañeros agolpándose en el cristal en shock
            draw_character_v2(self.st, M(0.45, 0.0, 0.85, b=-0.95), PAL_CARLOS, False, mood=-0.88, arms=(-1.1, -1.1), elbows=(-0.9, -0.9), t=t, phase=0.5)
            draw_character_v2(self.st, M(0.55, 0.0, -1.75 + 0.4 * u, b=-1.05), PAL_VALERIA, False, mood=-0.88, arms=(-1.2, -1.2), elbows=(-0.9, -0.9), t=t, phase=1.4)
            eye, tgt, zm, roll = set_cam((4.45 - 0.25 * u, 2.60, 2.20 - 0.25 * u), (2.72, 2.60, -0.45), zoom=1.80 + 0.08 * u)
            focus_d, dof = 3.0, 0.65
            tags.append(((2.65, 4.18, -0.55), "$10,000,050", True, 1.0, True))

        else:
            # PLANO 22 (50.55-52.00 s): Pull-back rápido cinematográfico revelando todo el edificio en shock + Jefe en pánico
            u = E(t, 50.55, 51.95)
            self.office_world(door_open=1.0)
            draw_character_v2(self.st, M(2.65, 0.0, -0.55, b=-0.35 + 0.35 * u), PAL_BLUE, True, mood=0.88, arms=(-0.3, -1.35), elbows=(-0.4, -0.82), yaw=0.25 * u, t=t)
            self.B(3.20, 2.40, 0.15, 0.18, 0.34, 0.06, black, rough=0.15, metal=0.6, tex=4)
            # Jefe desplomándose/agitándose en pánico total
            draw_character_v2(self.st, M(5.55, 0.08 * abs(sin(t * 14)), -0.60, b=0.95), PAL_JEFE, False, mood=-1.0, arms=(-1.85, -1.85), elbows=(-1.25, -1.25), lean=-0.22, sweat=True, t=t, phase=3.1)
            draw_character_v2(self.st, M(0.45, 0.0, 0.85, b=-0.95), PAL_CARLOS, False, mood=-0.9, arms=(-1.2, -1.2), t=t, phase=0.5)
            draw_character_v2(self.st, M(0.55, 0.0, -1.35, b=-1.05), PAL_VALERIA, False, mood=-0.9, arms=(-1.3, -1.3), t=t, phase=1.4)
            draw_character_v2(self.st, M(-0.65, 0.0, -0.55, b=-1.15), PAL_COLEGA, False, mood=-0.85, arms=(-1.1, -1.1), t=t, phase=2.1)
            eye, tgt, zm, roll = set_cam((3.35 - 0.35 * u, 2.65 + 0.35 * u, 4.25 + 2.65 * u), (3.15, 2.15, -0.60), zoom=1.55 - 0.18 * u)
            focus_d, dof = 6.2, 0.42
            tags.append(((2.65, 4.22, -0.55), "$10,000,050", True, 1.05 + 0.08 * sin(t * 10), True))

        im = self.st.draw(focus_dist=focus_d, dof_strength=dof, bloom=bloom)

        # Transiciones reales con desenfoque de movimiento (whip-pan y zoom-blur)
        whip_cuts = [2.15, 6.10, 12.45, 14.80, 27.95, 34.25, 40.80]
        for wc in whip_cuts:
            dt = abs(t - wc)
            if dt < 0.09:
                im = whip_pan_blur(im, (1.0 - dt / 0.09) * 0.95, vertical=False)

        zoom_cuts = [17.05, 42.45, 50.55]
        for zc in zoom_cuts:
            dt = abs(t - zc)
            if dt < 0.11:
                im = zoom_blur(im, (1.0 - dt / 0.11) * 0.95)

        # Destellos breves en impactos clave
        for v, col_hex in [(2.18, "#b8ffd4"), (28.05, "#ffe4b5"), (42.48, "#fff2a8")]:
            if abs(v - t) < 0.09:
                im = Image.blend(im, Image.new("RGB", (self.W, self.H), col_hex), 0.50 * (1 - abs(v - t) / 0.09))

        # Etiquetas flotantes sobre las cabezas (con rebote elástico)
        for pos3, lbl, big, sc, gmode in tags:
            pt2 = project_3d(pos3, eye, tgt, zm, self.W, self.H, roll=roll)
            if pt2 is not None:
                self.draw_floating_tag(im, pt2[0], pt2[1], lbl, big=big, scale_mult=sc, gold_mode=gmode)

        # Subtítulos sincronizados
        start, text = next(
            (float(line.split()[0]), line.partition(" ")[2])
            for line in reversed(subs.splitlines())
            if float(line.split()[0]) <= t
        )
        if text and not clean:
            pen = ImageDraw.Draw(im)
            hi = text in destacados
            pop_s = 1.0 + 0.09 * peak(t, start + 0.04, 0.05)
            y_base = 0.725 if (28.0 <= t <= 34.2) else 0.700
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
            0.40, 1.65, 2.45, 3.65, 5.25, 6.95,
            8.35, 10.25, 11.45, 13.25, 14.35, 15.85,
            18.25, 21.45, 23.85, 26.85, 28.65, 31.15,
            33.35, 35.45, 37.85, 39.65, 41.55, 42.65,
            43.85, 45.65, 46.65, 47.95, 49.25, 50.25,
            50.65, 50.95, 51.20, 51.45, 51.70, 51.95,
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
