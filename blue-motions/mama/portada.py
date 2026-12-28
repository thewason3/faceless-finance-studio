from decorado import *
from estudio_v3.motor import start,finish,cam
from PIL import Image,ImageDraw,ImageFont
start(0,'bahia');pueblo()
h=play('mama',1,0,-.84,scale=1.48,anger=1,tilt=-.069,hands=[(-.647,.953,.34),(.593,.33,.366)])
chancla(h[0])
play('blue',1,-.613,1.12,fear=1,look=.615,tilt=.121,hands=[(-.47,.849,.45),(.398,.68,.457)])
play('papa',4.3,.601,1.182,scale=.813,fear=1,look=-.737,tilt=-.113,hands=[(-.57,.161,.273),(.438,.766,.426)])
cam((0,2.09,5.72),(0,2.345,.115),1.86)
im=Image.fromarray(finish())
layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer)
for txt,y,sz,col in [('¡MI MAMÁ!',1500,164,'#ffde23')]:
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
 for dy,cl,w in [(15,'#311331',19),(0,col,11)]:
  d.text((540,y+dy),txt,fill=cl,stroke_width=w,stroke_fill='#171430',font=f,anchor='mm')
im.paste(layer,(0,0),layer);im.save('Portada.jpg',quality=97)
