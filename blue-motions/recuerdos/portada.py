from escena import *
import escena as sc
from PIL import ImageDraw,ImageFont
sc.t=1.84
sc.S=S=m.StudioV2(1080,1920,(.44,.11,.4),(.018,.08,.26),(.14,.16,.36))
sc.B=B=S.box
S.clear()
street()
who(x=.268,mood=-.81,turn=.43,tilt=.11,tears=True,arms=(-.64,.12),elbows=(-1.01,-.13))
g=M(-.38,2.04,1.12,s=.42)
holo(g)
who('Mini',pose=g@M(0,.196,0,.418,b=-.19),mood=.92,arms=(-2,.16))
B(0,0,0,114,114,114,(-1,0,0))
S.cam((-.35,3.02,3.93),(.04,2.94,.45),2.08,-.055)
im=S.draw(3.3,1,.35)
d=ImageDraw.Draw(im,'RGBA')
for y in range(1170,1920):d.line((0,y,1080,y),(6,5,30,min(251,int(306*(y-1170)/750))))
for y,s,size,c in [(1500,'MI INFANCIA',115,'white'),(1649,'EN VENTA',161,'#ffe444')]:
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',size)
 d.text((540,y),s,anchor='mm',font=font,fill=c,stroke_width=9,stroke_fill='#0d1026')
im.save('portada.jpg',quality=97)
im.resize((324,576)).save('/tmp/miniatura.jpg',quality=94)
