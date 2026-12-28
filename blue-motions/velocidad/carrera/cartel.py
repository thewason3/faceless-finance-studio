from estudio_v3.escenarios import *
from PIL import Image,ImageDraw,ImageFont
start(33,'pista')
stadium(0)
blue(-.36,.012,.54)
actor(34,.465,-.38,-.31,bet=.84,wink=.84,prop=False)
note(M(.055,1.133,.318,a=-.14,s=1.12))
cam((.035,1.29,2.42),(.026,1.24,0),2.11)
im=Image.fromarray(finish())
d=ImageDraw.Draw(im)
def label(txt,y,size,col,tilt):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
 tile=Image.new('RGBA',(W,420));dr=ImageDraw.Draw(tile)
 for dy,color,sw in [(14,'#121734',15),(4,'#18315c',14),(0,col,9)]:
  dr.text((W//2,190+dy),txt,fill=color,stroke_fill='#11162e',stroke_width=sw,font=f,anchor='mm')
 tile=tile.rotate(tilt,resample=Image.Resampling.BICUBIC)
 im.paste(tile,(0,y-190),tile)
label('500 KM/H',230,172,'#ffdf32',4)
label('VS. ABUELO',1505,130,'#f8fbff',3)
im.save('Portada.jpg',quality=96)
