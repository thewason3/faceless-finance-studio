from accion import *
from PIL import ImageDraw, ImageFont

world(road, 1)
actor(0, 0.63, -0.773, 0, -0.23, mood=-1, look=1, arms=(0.13, -1.18), tilt=-0.09)
actor(1, 1.41, 0.88, -0.38, 0.35, mood=0.96, look=-1, arms=(-2.6, -2.7), tilt=-0.08)
chair(M(1.01, 3.856, -0.34, s=0.74, a=-0.45, b=-0.5))
for j in range(9):
    coin(
        M(
            1.48 * cos(j * 2.4),
            1.26 + 0.65 * sin(j * 2.4),
            1.3 + sin(j),
            s=0.78,
            b=j * 2.7,
            a=j,
        )
    )
S.cam((0.36, 2.13, 5.74), (0, 2.71, 0), 1.72, -0.067)
img = Image.fromarray(S.draw(0.63))
D = ImageDraw.Draw(img)
for a, y, size, c in [("¿OTRO MÁS?", 335, 123, "#ffdd23")]:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    for dy, fill in [(13, "#0b0824"), (0, c)]:
        D.text(
            (534, y + dy),
            a,
            font=font,
            fill=fill,
            anchor="mm",
            stroke_width=14,
            stroke_fill="#100d25",
        )
img.save("portada.jpg", quality=96)
