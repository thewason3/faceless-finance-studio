"""Render de prueba 100% con Motor 3D PBR v2: BLUE joven adulto (estilo Roblox, ropa azul)."""

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from motor_v2 import StudioV2, M, draw_character_v2, BLUE_V2_PALETTE


def build_stage(st):
    B = st.box
    # Cielo nocturno azul-cobalto urbano
    B(0, 12, 0, 120, 90, 120, (-1.0, 0.0, 0.0))
    # Piso urbano brillante con baldosas (tex=1)
    for ix in range(-5, 6):
        for iz in range(-4, 5):
            col = "1b2640" if (ix + iz) % 2 == 0 else "243356"
            B(ix * 1.6, -0.1, iz * 1.6, 1.58, 0.20, 1.58, col, rough=0.16, tex=1)
    # Pared de estudio urbano con columnas metálicas y neones azul/cian (Bloom)
    B(0, 4.0, -4.5, 20, 8.2, 0.4, "161f36", rough=0.65)
    for px in [-4.0, -1.8, 1.8, 4.0]:
        B(px, 3.8, -4.15, 0.45, 7.6, 0.45, "2a3552", rough=0.25, metal=0.6, tex=4)
    # Tiras de neón azul eléctrico y cálido en el fondo (se desenfocan con DoF y brillan con Bloom)
    B(0, 4.8, -4.22, 6.2, 0.14, 0.10, (0.20, -0.82, 1.0), 1)
    B(0, 0.45, -4.22, 7.5, 0.10, 0.10, (0.20, -0.82, 1.0), 1)
    for nx in [-2.8, 2.8]:
        B(nx, 2.7, -4.22, 0.12, 3.6, 0.10, (1.0, -0.86, 0.42), 1)


def main():
    st = StudioV2(
        720,
        1280,
        sky_bot=(0.14, 0.28, 0.56),
        sky_top=(0.04, 0.07, 0.18),
        fog=(0.10, 0.18, 0.36),
    )

    # Vista 1: Cuerpo entero (joven adulto, pose confiada con sonrisa)
    st.clear()
    build_stage(st)
    draw_character_v2(
        st,
        M(0.0, 0.0, 0.0, b=0.22),
        palette=BLUE_V2_PALETTE,
        is_blue=True,
        mood=0.72,
        arms=(-0.22, -1.25),
        elbows=(-0.35, -0.75),
        look=-0.15,
        tilt=0.04,
    )
    st.cam((0.35, 2.15, 6.15), (0.0, 1.88, 0.0), zoom=1.62)
    im_full = st.draw(focus_dist=6.1, dof_strength=0.65, bloom=0.30)

    # Vista 2: Primer plano expresivo (gesto de asombro/reacción con visema 'O' y sudor)
    st.clear()
    build_stage(st)
    draw_character_v2(
        st,
        M(0.0, 0.0, 0.0, b=-0.18),
        palette=BLUE_V2_PALETTE,
        is_blue=True,
        mood=-0.88,
        arms=(-1.45, -1.35),
        elbows=(-0.85, -0.85),
        look=0.25,
        tilt=0.10,
        viseme="o",
        sweat=True,
    )
    st.cam((-0.25, 2.95, 3.15), (0.0, 2.78, 0.0), zoom=1.85)
    im_close = st.draw(focus_dist=3.15, dof_strength=0.70, bloom=0.30)

    # Componer hoja limpia lado a lado (1440x1280) renderizada 100% por motor_v2.py
    sheet = Image.new("RGB", (1440, 1280))
    sheet.paste(im_full, (0, 0))
    sheet.paste(im_close, (720, 0))
    dr = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", 28)
    dr.text((360, 40), "BLUE v2 · Cuerpo entero (Roblox R15)", font=fnt, anchor="mm", fill="#ffffff", stroke_width=3, stroke_fill="#12101f")
    dr.text((1080, 40), "BLUE v2 · Expresión + Visema (Motor PBR)", font=fnt, anchor="mm", fill="#5ce8ff", stroke_width=3, stroke_fill="#12101f")

    out = Path("blue-motions/prueba_v2/blue_v2_preview.png")
    sheet.save(out)
    print(f"Imagen de prueba renderizada en {out}")


if __name__ == "__main__":
    main()
