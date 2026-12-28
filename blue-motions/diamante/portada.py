from historia import *
start(0,'bahia');s.objs.append([])
shop(0)
for j in [-1,1]:play('figura',0,j*1.445,-.714,turn=-j*.12)
play('traje',2,0,0,look=-.33,fear=.57)
blue(0,-.478,1.682,turn=.251,look=.7,anger=.86,tilt=-.101,scale=.71,hands=[None,(.754,.52,.41)])
diamond(M(.211,1.376,1.956,b=.46),.54)
view(0,1.597,.97,4.985,0,.072)
im=Image.fromarray(finish())
d=ImageDraw.Draw(im)
for text,y,sz,c in [('¿UN',1462,132,'white'),('MANIQUÍ?',1619,165,'#ffdc29')]:
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
 for dy,w,col in [(17,22,'#151224'),(0,13,c)]:
  d.text((540,y+dy),text,font=f,fill=col,stroke_width=w,stroke_fill='#0e0e24',anchor='mm')
im.save('Portada.jpg',quality=97)
im.resize((324,576)).save('pruebas/tapa.jpg',quality=94)
