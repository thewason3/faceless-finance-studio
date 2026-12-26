from sets import *
from PIL import ImageDraw, ImageFont

world(pitch, 0)
net()
for j in range(-5, 6):
    actor(
        j * 0.69,
        -6.8,
        0,
        1 if not j else 3 + j % 4,
        "React_Shock",
        0.13 + 0.041 * abs(j),
        1,
        size=0.97,
    )
actor(-0.32, 1.55, -0.44, 0, "Kick", 1.05, 1)
ball(0.26, 0.32, 1.92, 0.35)
S.cam((0.05, 2.36, 4.53), (-0.03, 1.36, 1.55), 1.66, -0.027)
poster = Image.fromarray(S.draw(0))
d = ImageDraw.Draw(poster)
for y, text, sz, color in [
    (263, "¿1 CONTRA 11?", 119, "#ffdb24"),
    (1768, "FÚTBOL SHAOLIN", 93, "white"),
]:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", sz)
    for h, c in [(11, "#080d33"), (0, color)]:
        d.text(
            (538, y + h),
            text,
            font=font,
            fill=c,
            stroke_width=13,
            stroke_fill="#090f2c",
            anchor="mm",
        )
poster.save("portada.jpg", quality=96)
