import film as g
from film import k, Image, actor, city, sky, text, gold, white, wind, bag, magic


def board(name):
    surf = k.Surface(1080, 1920)
    c = g.C = surf.getCanvas()
    c.scale(2, 2)
    g.t = 2.02
    sky(87)
    city(262, 412, 0.71)
    if name == "portada":
        actor("A", 405, 255, 0.55, -1, 5, arms=(-21, 98), flight=1)
        bag(275, 278, 0.62, -43)
        actor("L", 421, 501, 1.08, -1, 12, "fear", arms=(-67, 112), flight=1)
        actor("B", 169, 442, 1.32, 1, -18, "fear", arms=(-87, 31), el=(-12, 7))
        wind()
        text("MI ESCUELA", 270, 723, 60, white, 12)
        text("FLOTA", 270, 815, 101, gold, 16)
    else:
        g.R("91e0f6ff", 0, 0, 540, 960)
        g.E("62708cc3", 274, 858, 204, 32)
        actor(
            "B", 266, 159, 1.25, 1, -1, "smile", look=0.42, arms=(-13, 21), el=(11, -45)
        )
    im = Image.fromarray(
        surf.makeImageSnapshot()
        .toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
        .copy()
    )
    im.save(name + ".jpg", quality=96)


for name in ["portada", "Blue"]:
    board(name)
