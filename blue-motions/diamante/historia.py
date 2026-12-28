from tienda import *
import sys,cv2
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
shots=[0,.49,1.18,1.88,2.53,3.11,4.27,5.17,6.12,6.69,7.33,8.13,9.59,10.84,11.47,12.09,12.78,13.51,14.37,15.63,16.96,17.9,18.99,19.84,20.81,21.81,22.7,23.51,24.62,25.61,26.43,27.32,28.37,29.64,30.55,31.16,31.53,31.89,32.63,33.45,34.23,34.77,35.24,35.96,36.74,37.64,38.19,39.1]
def view(x,y,z,r,a=0,b=0,l=1.8):
 cam((x+r*sin(a)*cos(b),y+r*sin(b),z+r*cos(a)*cos(b)),(x,y,z),l)
def blue(t,x,z,**kw):return play('blue',t,x,z,**kw)
def scene(i):
 t=i/30
 start(i,'pista' if 10.26<=t<11.64 else 'bahia')
 s.objs.append([])
 def p(a,b):return E(a,b,t)
 if 10.26<=t<11.64:
  street(t);u=p(10.26,11.8)
  view(-3.12+3*u,1,0,8.31-1.03*u,1.31-.365*u,.32-.3*u)
  return finish()
 shop(t)
 if t<5.69:
  table()
  v=p(.018,.633);u=p(.64,1.76);w=p(2.61,3.34)
  hand=(-.496+.413*v-.193*u,.592-.278*v+.513*u,.365+.459*v-.233*u)
  h=play('ladron',t,0,0,hands=[hand,(.596,.194,.354)],nod=.27*(1-u),smile=u-w,fear=w,look=.85*w-.4*p(3.34,4),crouch=.21*(1-u))
  g=h[0]@M(.064,.092,.263,b=t*1.92)
  g[:3,3]=lerp(np.array([0,1.418,1]),g[:3,3],p(.51,.68))
  diamond(g,.497)
  if t<2.62:
   x,y,z=g[:3,3];view(x,y+.045+.15*u,z,1.34+1.54*p(.06,2.46),-.415+.62*p(0,2.62),.167-.19*u)
  elif t<4.02:
   s.prog['amb'].value=(.87+.21*cos(14*t),.45,.71-.27*cos(14*t))
   view(0,2.31,.28,2.38-.54*w,.19-.28*w)
  else:
   for j in [1,2]:play('figura',0,1.83*j,0)
   u=p(4,5.8);view(.32+1.93*u,1.68,0,6.37-1.16*u,.47-.28*u,.14)
 elif t<10.26:
  lineup(t,False)
  u=p(6.02,6.77);v=p(6.67,8.24)
  # Change costume behind a moving velvet fitting curtain.
  play('ladron' if t<6.7 else 'traje',t if t<8.27 else 8.27,0,0,look=.67*(1-v),hands=[(-.604,.02+.84*u*(1-v),.154+.43*u*(1-v)),(.604,.03+.669*u*(1-v),.16+.29*u*(1-v))])
  if 6.02<t<7.35:
   for j in range(14):B(-5.5+9.2*p(6.03,7.34)+j*.189,2,1.53+.072*cos(j*pi),.204,5,.22,rose if j%2 else '811033',tex=3)
  if t<8.23:view(0,1.73,0,4.12-.95*v,-.245+.44*p(5.67,8.23),.079)
  else:view(0,1.44,0,6.55+2.45*p(8.21,10.53),.057-.09*p(8.21,10.26))
 elif t<15.07:
  v=p(11.62,14.31)
  lineup(8.27,look=-.125+.283*v,fear=.145)
  h=play('agente',t,-2.66+2.246*(t-11.64),1.44,turn=pi/2,walk=1,cycle=t*2,look=-.15,hands=[(-.518,.513,.643),None])
  lamp(h[0]@M(b=-pi/2))
  if t<13.67:view(-.426+.68*v,1.51,0,6.6-1.24*v,-.21+.21*v,.076)
  else:
   u=p(13.61,15.08);ball(.392,2.466-.309*u,.512,.052,.092,.047,'69d6ff')
   view(.077,2.33,.41,2.24-.578*u,.14-.136*u)
 elif t<18.48:
  lineup(8.27)
  v=p(15,18.55)
  for j in [-1,1]:
   h=play('agente' if j<0 else 'papa',t,j*(1.91-.867*v),2.24+.814*v,turn=-j*.74,nod=.44*sin(t*3),hands=[(-.549,.439+.25*sin(t*4+j),.693),None],walk=.61,cycle=t*.98)
   lamp(h[0])
  if t<16.47:blue(t,0,4.24,turn=3.14,look=sin(t*4))
  if t<16.47:view(0,1.05,1.87,9.16-.92*v,.21-.26*v,.854-.29*v)
  else:view(1.604-.42*v,2.08,2.78,4.412-.54*v,.43-.56*v,.217-.36*v)
 elif t<22:
  u=p(18.72,20.42)
  B(0,2,-1,7,6,.21,'384769')
  for d in [-1,1]:
   B(1.22*d,1.67,-.68,.187,1.85,.54,'18263f')
   B(0,1.67+d*.847,-.68,2.58,.154,.54,'a9badd')
  B(0,1.67,-.864,2.33,1.599,.102,'040519')
  # striped shirt inside the duct
  for j in range(5):B(.29,1.077+.102*j,-.67,.974-.049*j,.118,.534,ink if j%2==0 else milk)
  B(.28,1.59,-.67,.79,.078,.451,red)
  g=M(-1.15,1.68,-.31,b=-1.79*u)
  for j in range(10):B(1.142,.732-.163*j,0,2.28,.104,.112,'7f95ae',g=g)
  for j in [0,2.26]:B(j,0,0,.094,1.67,.166,'bbcce4',g=g)
  if t<19.69:
   play('agente',t,1.37,1.49,turn=-2.67,look=-.234,hands=[None,(.67,.71,.76)])
   view(.41,1.75,.04,4.93-.93*u,-.215,.156)
  else:view(.29,1.47,-.448,3.43-1.68*p(19.69,22),.255-.202*u,.22)
 elif t<25.42:
  u=p(22.94,24.29)
  play('agente',t,-1.33,1.71+1.37*(t-22),walk=1,cycle=t*1.26)
  blue(t,.29,1.068+.77*p(22,23.79),walk=1-u,cycle=t,turn=.39-.76*u,look=-.84*u,tilt=.108*u,nod=.31*u,anger=u)
  if t<23.82:view(-.193+.45*u,1.574,1.6,5.16-1.31*u,.41-.27*u,.079)
  else:view(.195,2.093,2.109,2.57-.747*p(23.82,25.49),-.42-.18*u,.11)
 elif t<29.24:
  lineup(8.27)
  if t<26.27:view(-.76,1.42,.04,6.57-.71*p(25.4,26.32),-.23,.11)
  elif t<27.97:view(-1.309,.962,.165,1.53-.61*p(26.26,28),.193,.09)
  else:view(.604,.962,.165,1.31-.51*p(27.98,29.22),.173,.11)
 elif t<31.57:
  v=p(29.58,30.33);w=p(30.44,31.16);u=p(31.14,31.566)
  hand=(.51+.124*w-.42*u,-.046+.611*v+.19*u,.16+.436*v-.739*w+.907*u)
  h=blue(t,0,0,hands=[None,hand],anger=.71,smile=.42,tilt=.068-.12*u,crouch=.17*w*(1-u))
  keys(h[1]@M(.068,.016,.152,a=.48*sin(t*10)))
  if t<30.49:
   x,y,z=h[1][:3,3];view(x,y-.103,z,1.43+.68*v,.46-.094*v,.12)
  else:view(.12,1.726,.176,3.67-.952*u,.518-.697*u,.024)
 elif t<35.52:
  u=p(31.57,34.646);w=p(33.83,34.65);v=p(34.65,35.46)
  h=lineup(t,fear=.22+.73*p(32.67,33.67),look=-.65+.51*u,crouch=.14*v,hands=[(-.61+.48*w,-.04+1.225*w-.43*v,.156+.657*w),None],grip=p(34.41,34.74))
  end=h[0]@M(.052,.014,.176)
  a=np.array([-.146,2.131,1.002])+np.array([-.65*(1-u),.263*sin(u*pi),4.89*(1-u)])
  g=M(*a,b=2*pi*(1-u),a=4*pi*(1-u));g[:3,3]=lerp(a,end[:3,3],p(34,34.65))
  keys(g)
  if t<32.94:
   x,y,z=g[:3,3];view(x,y-.131,z,1.847+.594*u,1.17-.781*u,.108)
  elif t<33.93:view(-.061,2.351,.502,1.514-.36*p(32.94,33.91),-.085,.03)
  else:view(-.093,2.17-.16*v,.691,2.83-.483*w+.712*v,.226-.35*v,.152)
 else:
  u=p(35.55,36.58);v=p(36.63,37.97)
  h=play('traje',t,0,0,nod=.34*u,fear=.67,tilt=-.07,hands=[(d*(.598-.344*u),.063+.403*u,.34+.388*u) for d in [-1,1]])
  if not 36.45<=t<38.29:blue(t,-1.46,.104,turn=.68,smile=.79,look=.46,hands=[None,(.591,.48,.615)])
  play('agente',t,1.47,-.21,turn=-.43)
  if t>=36.45:
   approach=p(36.76,37.86);release=p(37.89,38.26)
   links=[m@M(0,.044*(1-approach),1.112*(1-approach)) for m in h]
   cuffs(links,p(37.5,38.04))
   if t<38.26:
    for d,m in zip([-1,1],links):
     a=m@M(d*(.226+.83*release),.098,.023+.53*release,b=-d*.335)
     piece(a,(.042*d,0,.116),(.56*d,-.363,1.03),.295,'235acb')
     B(0,0,.014,.166,.175,.307,'141e31',g=a)
     for j in range(3): B(-.048*d,.081,.083*j-.106,.154,.078,.071,'202b42',g=a)
     B(-.096*d,-.005,.137,.169,.101,.083,'101832',g=a)
  if t<36.45:view(-.25,1.53,0,6.69-.881*u,-.24+.13*u,.136)
  elif t<38.29:view(0,1.65,.79,2.67-.582*v,-.218+.31*v,.42)
  else:view(-.503,1.78,.33,4.33+.36*p(38.28,39.17),-.135,.174)
 return finish()
if __name__=='__main__':
 if 'check' in sys.argv:
  Path('pruebas').mkdir(exist_ok=True)
  for j in (map(int,sys.argv[2:]) if len(sys.argv)>2 else range(len(shots))):
   cv2.imwrite('pruebas/%02d.jpg'%j,scene(round(shots[j]*30))[:,:,::-1])
 else:
  for i in range(*map(int,sys.argv[1:])) if len(sys.argv)>1 else range(1175):
   sys.stdout.buffer.write(scene(i).tobytes())
   if i%50==0:print(i,file=sys.stderr,flush=True)
