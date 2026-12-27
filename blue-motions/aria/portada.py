import os

os.environ.update(AURA_WIDTH="1920", ALTO="1080")
from engine import *
from PIL import ImageFont

world(road, 0.1)
actor(0, 0.24, -1.72, 0.9, -0.41, mood=-1.1, look=1, arms=(-0.36, -1.53), tilt=-0.12)
actor(1, 0.61, 1.7, 0.64, 0.32, arms=(-2.91, -2.74), mood=-0.43, look=-1, tilt=-0.11)
chair(M(1.58, 3.76, 0.87, s=0.79, a=-0.43, b=-0.5))
for j in range(8):
    coin(M(-2.94 + 0.8 * j, 0.92 + 0.34 * sin(j), 1.72, s=0.64, b=j * 0.36))
S.cam((0, 2.51, 5.86), (0, 2.82, 0), 2.42, -0.027)
o = Image.fromarray(S.draw(0.4))
p = ImageDraw.Draw(o)
for y, txt, size, col in [
    (807, "¡NO ME", 134, "white"),
    (947, "RESCATES!", 167, "#ffcf29"),
]:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    for offset, c in [(14, "#241131"), (0, col)]:
        p.text(
            (960, y + offset),
            txt,
            font=font,
            fill=c,
            anchor="mm",
            stroke_width=17,
            stroke_fill="#180f28",
        )
o.save("portada.jpg", quality=96)
