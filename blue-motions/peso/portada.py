import corto as c
import skia as k
from PIL import Image

c.g.C = (s := k.Surface(1080, 1920)).getCanvas()
c.g.C.scale(2, 2)
c.g.t = c.t = 10.07
c.g.shot = -1
c.f = 0.6
c.world("gym", (-1.5, 4.9, 7.9), (0, 2, 0), 1.96, -0.16)
c.flash(0.31, "16215d")
c.burst(269, 441, 0.67, "ffec7f")
c.crack(243, 756, 1)
c.E(c.ink, 254, 753, 215, 70)
c.speak("L", 405, 298, 0.96, "smile", tilt=12, look=-0.48, arms=(-17, 44), el=(-6, 124))
c.speak("B", 176, 364, 1.69, "fear", tilt=-9, look=0.47, arms=(-104, 53), el=(-28, 58))
c.particles(9.74, 270, 786, 25)
c.go(260, 114, 1.44, -6)
c.badge(0, 0, "99.999 KG")
c.end()
c.text("¡YO NO", 270, 745, 91, c.white, 17)
c.text("MENTÍ!", 270, 852, 115, c.gold, 18)
Image.fromarray(
    s.makeImageSnapshot().toarray(colorType=k.ColorType.kRGB_888x_ColorType)[:, :, :3]
).save("portada.jpg", quality=96)
