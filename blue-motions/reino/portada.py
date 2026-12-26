import film as F
from film import S,M,actor,hammer,field,Image
from PIL import ImageDraw, ImageFont
F.t=30.65
S.objs=[l.copy() for l in field]
h=actor('G',.84,-2,s=3.06,mood=-.88,tilt=.24,arm=-1.6,right=-.31,b=.18)
hammer(M(*h[-1][:3,3],s=1.45,a=.26,r=.15))
actor('B',-.39,4,s=1.22,mood=-.85,tilt=-.17,yaw=-.32,b=.28,arm=-1.07,right=-.54)
S.cam((.35,3.44,10.82),(.06,5.49,0),1.72,-.047)
im=S.draw(F.t)
draw=ImageDraw.Draw(im)
for y,word,col,sz in [(1329,'¿POR CUÁNTO','white',119),(1464,'PELEARÍAS?', '#ffce26',153)]:
 font=ImageFont.truetype('DejaVuSansCondensed-Bold.ttf',sz)
 draw.text((540,y+11),word,anchor='mt',fill='#141027',stroke_width=16,stroke_fill='#141027',font=font)
 draw.text((540,y),word,anchor='mt',fill=col,stroke_width=10,stroke_fill='#141027',font=font)
im.save('portada.jpg',quality=96)
