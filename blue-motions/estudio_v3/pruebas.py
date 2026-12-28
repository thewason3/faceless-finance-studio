"""Pruebas de luz y personaje. Ejecutar desde la carpeta blue-motions."""
from .motor import *
from .escenarios import city,actor,stadium,car
from .camara import Toma
from PIL import ImageDraw
def gallery(dest):
 sheet=Image.new('RGB',(4*W,H+71),'#11182d')
 face=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
 for i,(style,label) in enumerate(zip(('bahia','casa','mar','pista'),('01   BAHÍA','02   COCINA','03   MAR','04   ESTADIO'))):
  start(0,style)
  city(12.8);actor(1,0,0,-.23,point=.7)
  cam((0,1.13,2.37),(0,1.128,0),1.98)
  frame=finish()
  values=np.frombuffer(light.raw.read(),np.float16).reshape(H,W,4)[:,:,:3]
  assert np.isfinite(values).all() and values.max()>1
  print(style,'RGB16F peak',float(values.max()))
  sheet.paste(Image.fromarray(frame),(i*W,70))
  ImageDraw.Draw(sheet).text((22+i*W,20),label,font=face,fill='#ffe499')
 sheet.save(dest,quality=94)
def test():
 for n in (0,1,2):
  start(n,'pista')
  stadium(0);actor(2.4+n*.31,0,0,-.25,step=1)
  Toma((0,0,1,0,2.72,.34,.03,1.83),(2,0,1.32,0,1.98,.05,.13,1.97))(n)
  rgb=finish()
  assert rgb.shape==(H,W,3) and rgb.std()>15
  assert abs(cam.__self__.prog['eye'].value[2])>1
if __name__=='__main__':
 test();gallery(Path(__file__).with_name('Luces.jpg'))
