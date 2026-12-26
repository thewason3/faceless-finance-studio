import film as g
from film import k, Image, actor, text, gold, white, wind, bag


def board(name):
    surf = k.Surface(1080, 1920)
    c = g.C = surf.getCanvas()
    c.scale(2, 2)
    g.t = 2.02
    g.shot = 0
    g.frac = 0.2
    raw = g.mundo.draw(0, 0.25, 0.1)
    bg = k.Image.fromarray(
        g.np.dstack([raw, g.np.full(raw.shape[:2], 255, g.np.uint8)]),
        colorType=k.ColorType.kRGBA_8888_ColorType,
    )
    c.drawImageRect(bg, k.Rect.MakeWH(540, 960))
    actor("A", 405, 255, 0.55, -1, 5, arms=(-21, 98), flight=1)
    bag(275, 278, 0.62, -43)
    actor("L", 421, 501, 1.08, -1, 12, "fear", arms=(-67, 112), flight=1)
    actor("B", 169, 442, 1.32, 1, -18, "fear", arms=(-87, 31), el=(-12, 7))
    wind()
    text("MI ESCUELA", 270, 723, 60, white, 12)
    text("FLOTA", 270, 815, 101, gold, 16)
    im = Image.fromarray(
        surf.makeImageSnapshot()
        .toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
        .copy()
    )
    im.save(name + ".jpg", quality=96)


board("portada")
