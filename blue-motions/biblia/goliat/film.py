from math import *
import sys,subprocess,random
from PIL import Image
import reparto as R
from reparto import M,I,B,S,w,h,actor,gold,small
fps=24
def flag(x,z,c):
 B(I,x,1.8,z,.06,3.6,.06,'553027')
 for j in range(9):
  B(I,x+.061+j*.116,3.03+.066*sin(5*t-j*.7),z+.115*sin(j*.6-5*t),.14,.69-.024*j,.045,c,b=.26*cos(j*.6-5*t))
def hills(u,c='8f4b34'):
 for i in [-1,1]:
  for j in range(16):
   B(I,i*u(7,16),-.3,u(-26,16),u(3,8),u(3,16),u(3,7),c,a=i*u(-.85,.28),b=j)
def army(u):
 hills(u)
 B(I,0,-.14,0,57,.28,60,'cf8845')
 for i in [-1,1]:
  for j in range(6):
   z=10-j*4.2
   flag(i*4.85,z,'8c1527' if z<0 else '065168')
   for k in range(4):
    x=i*u(4,6);v=z-k*.91
    B(I,x,.54,v,.43,1.1,.52,'542734')
    B(I,x,1.29,v,.41,.42,.41,'b06c41')
    B(I,x,1.49,v,.46,.21,.46,gold)
    B(I,x-i*.32,1.04,v,.034,2.13,.035,'351e24',a=.1)
    B(I,x-i*.26,.83,v,.17,.76,.62,'914029')
 for j in range(63):
  B(I,u(-4,4),0,u(-9,9),u(.07,.4),u(.035,.123),.14,'984624',a=j)
def gol(x=0,z=-4,a=0):
 actor(M(x,0,z,1.37,b=a),True,'9b1724',False,giro=.19*sin(t*2.6),rol='goliat')
def david(x=0,z=4,a=pi):
 actor(M(x,0,z,.8,b=a),False,'1e6372',False,alzar=.33,rol='david')
def scene(time):
 global t
 t=R.t=time
 S.clear();S.prog['t'].value=t
 rng=random.Random(743);u=rng.uniform
 S.set_sky((1,.681,.32),(.045,.29,.47),(.98,.645,.33))
 S.box(0,0,0,108,108,108,(-1,0,0))
 def p(a,b):
  f=min(1,max(0,(t-a)/(b-a)))
  return f*f*(3-2*f)
 if t<13.25:
  army(u)
  if t<.84:
   david()
   S.cam((.96-.59*t,1.35,1.87+.39*t),(.374,1.22,4),1.28,-.126+.17*t)
  else:
   gol()
   if t<2.62:
    f=(t-.84)/1.78
    z=3.43-6.52*(1-(1-f)**1.65);y=1.54+1.036*(3.43-z)/6.52+.126*sin(f*pi)
    B(I,.08,y,z,.127,.105,.12,'796052',r=t*6,b=t*8,s=1)
    S.cam((.27-.29*f,y-.061,z+.45+.53*f),(.01,y+.044,z-.77),1.55+.36*f,.18-.31*f)
   elif t<6.48:
    f=p(2.55,6.6);a=-.91+1.59*f
    S.cam((sin(a)*(4.46-2.23*f),.47+1.58*f,-4+cos(a)*(4.46-2.23*f)),(0,1.49+.86*f,-4),1.74,.11-.17*f)
   elif t<10.33:
    f=p(6.39,10.38)
    actor(M(-1.26,0,-3.68,.81,b=.03),False,'563156',False,alzar=.5)
    B(I,-1.21,.87,-3.25,.86,1.24,.14,'66341d')
    B(I,-1.21,.87,-3.15,.42,.42,.063,gold,a=.785)
    S.cam((-.5+1.36*f,1.38-.96*f,2.84-2.28*f),(-.56,1.36+.28*f,-4),2.39-.73*f)
   else:
    f=p(10.31,13.28)
    S.cam((-.75+1.16*f,2.13+.31*f,-1.67-.82*f),(0,2.46,-4),1.75,.018)
 else:later(t,u,p)
 for j in range(180):
  B(I,u(-5,5)+sin(t*1.7+j),u(.1,7)+.47*sin(j+t*2),u(-8,5),.019,.012,.014,(1.39,-.77,.24),a=j+t)
 return S.draw(bloom=.235)
def render(a,b):
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',f'/tmp/golseg{a}.mp4']
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
  for k in range(a,b):
   p.stdin.write(scene(k/fps).tobytes())
   if k%48==0:print(k,flush=True)
 assert p.returncode==0
def sheet(times):
 strip=Image.new('RGB',(w*5,h*ceil(len(times)/5)))
 for j,z in enumerate(times):strip.paste(scene(z),(j%5*w,j//5*h))
 strip.resize((900,320*ceil(len(times)/5))).save('/tmp/story.jpg',quality=90)
def ancient(t,u,p):
 S.set_sky((.77,.27,.14),(.07,.061,.23),(.79,.34,.24))
 B(I,0,-.1,0,60,.2,60,'875141')
 hills(u,'462139')
 B(I,-3.3,10,-20,3.4,3.4,3.4,(1.4,-.91,.5),s=1)
 for j in range(8):
  B(I,0,j*.97,-10,15-1.53*j,1,13-1.42*j,'975137')
  B(I,0,j*.97+.49,-10,15.34-1.53*j,.15,13.15-1.42*j,gold)
  for i in range(9):
   B(I,0,j*.97+.1*i,-3.31-.71*j-.08*i,2.3,.112,.61,'d67f43')
 for i in [-1,1]:
  for j in range(6):
   x=i*3.21;z=6-j*2
   B(I,x,1,z,.41,2,.41,'362334')
   B(I,x,2,z,.64,.23,.64,gold)
   for k in range(5):
    B(I,x+u(-.14,.14),2.19,z+u(-.12,.12),.174,.79+.43*sin(j+t*12+k),.18,(1.7,-u(.31,.89),.11),a=.27*sin(k+t*7))
 for i in [-1,1]:
  actor(M(i*3.15,0,-2.1,2.06,b=i*.36),True,'292744')
 actor(M(0,0,.12,2.64,b=.46-.83*p(15,19.1)),True,'682142')
 if t<15.54:
  f=p(13.17,15.72)
  S.cam((-2.64+3*f,10.4-7.6*f,10.3-2.5*f),(0,3.47,-1),1.22,.135-.17*f)
 else:
  f=p(15.37,19.2)
  S.cam((-1.34+2*f,.26+3.23*f,6.93-2.98*f),(0,2.7+2.05*f,0),1.49,.04)
def ravine(t,u,p):
 S.set_sky((.95,.87,.65),(.063,.44,.65),(.86,.76,.5))
 B(I,0,-.2,0,60,.4,60,'b98b53')
 hills(u,'735646')
 for i in [-1,1]:
  for j in range(20):
   z=u(-16,10)
   B(I,i*u(3.8,6.4),0,z,u(2,3.5),u(4,13),u(1,4),'a76645',a=i*u(-.34,.18),b=j)
   B(I,i*u(1.53,2.38),.12,z,1,.48,.83,'69823c',a=j)
 for j in range(60):
  B(I,u(-2,2),.01,u(-13,9),.32,.069,.22,'865037',a=j)
 if t<24.52:
  for i in [-1,1]:
   actor(M(i*.74,0,0,b=i*.27),False,'307866' if i<0 else '893a22',False,alzar=p(19.8,21.6),giro=i*.48*(1-p(19.12,21.16)))
  actor(M(0,0,7,2.02,b=pi),True,'653055')
  if t<21.56:
   f=p(18.85,21.69)
   S.cam((-.63+1.38*f,4.12-2.91*f,5.86-3.62*f),(.48*f,1.05+.45*f,0),1.58,-.119+.13*f)
  else:
   f=p(21.4,24.74)
   S.cam((.18-.26*f,.81+.58*f,-3.51+2.18*f),(0,2.21+1.29*f,7),2.19+.42*f)
 else:
  f=p(24.44,27.91)
  for j in range(-2,3):
   actor(M(j*1.48,0,-abs(j)*1.13,b=.54*sin(j+t*2)),False,['1b646d','946127','183c51','713049','8c3e1e'][j],False,alzar=.46+.36*sin(j+t*4),giro=.16*sin(t*2))
  S.cam((.95-1.83*f,2.19-.77*f,5.23-3.32*f),(0,1.44,0),1.77,.063-.12*f)
def fortress(u):
 hills(u)
 B(I,0,-.11,0,60,.22,60,'af6739')
 for i in [-1,1]:
  for k in range(7):
   B(I,i*7,.46+k*.92,-5,11,.9,2,'c28555' if k%2 else 'af6239')
  for j in range(8):
   B(I,i*(2.38+j*1.46),6.71,-5,.97,.99,2,'d98e56')
  for k in range(9):
   B(I,i*3.1,k+.49,-3.59,3.2,.97,3.32,'aa5b39' if k%2 else 'bf7144')
  B(I,i*3.1,8.44,-3.59,3.65,.42,3.77,'773a2d')
  for k in range(3):
   B(I,i*3.1+(k-1)*1.29,9.21,-2.26,.89,1.15,.89,'c47947')
  B(I,3.1*i,6.25,-1.83,1.42,4.11,.072,'143554')
  B(I,3.1*i,5.84,-1.734,.84,.84,.092,gold,a=.785)
  B(I,3.1*i,5.84,-1.664,.411,.411,.085,'19475b',a=.785)
  for j in range(5):
   flag(i*3.1,j*2.79-.55,'892741')
   B(I,i*3.1,.32,j*2.79-.55,.76,.64,.78,'c98556')
 B(I,0,5.55,-4,3.61,1.37,2.13,'9c492b')
 B(I,0,5.55,-2.85,.87,.87,.15,gold,a=.785)
 for j in range(-5,6):
  B(I,j*.275,2.43,-4,.266,4.89,.18,'552c25')
 for j in range(4):B(I,0,.66+j*1.2,-3.86,3,.14,.11,'945139')
 for j in range(27):
  x=u(-8,8);y=u(4,10);z=u(-16,-9)
  B(I,x,y/2,z,2,y,2.4,'c38b5a')
  B(I,x,y,z,2.3,.25,2.7,'64312f')
def later(t,u,p):
 if t<18.91:ancient(t,u,p)
 elif t<27.66:ravine(t,u,p)
 elif t<32.16:
  fortress(u)
  if t<29.44:
   f=p(27.61,29.46)
   S.cam((3.19-2.38*f,6.1-.75*f,.61+5*f),(3.1-2.62*f,5.85,-2),1.49,.18-.15*f)
  else:
   f=p(29.36,32.24)
   S.cam((-4.8+5*f,13.3-10.1*f,14.82-5*f),(0,4.05,-3),1.34,.084-.109*f)
 else:reveal(t,u,p)
def mano(g,sign,openhand):
 skin='c06b43'
 B(g,0,-.74,0,.59,1.16,.52,'362142')
 for y in [-.36,-.54,-.95]:
  B(g,0,y,0,.62,.082,.556,gold)
 B(g,0,-.11,0,.467,.42,.356,skin)
 B(g,0,.14,0,.83,.735,.33,skin)
 B(g,sign*.32,.088,.067,.275,.442,.29,skin,a=-.33*sign)
 for j,L in enumerate([.625,.777,.683,.568,.461]):
  x=j-2
  base=g@M(sign*x*-.16,.466,0,a=x*sign*.102*openhand,r=.11+.51*(1-openhand))
  B(base,0,L*.26,0,.14,L*.55,.177,skin)
  mid=base@M(0,L*.5,0,r=.14+.83*(1-openhand))
  B(mid,0,L*.255,0,.133,L*.53,.165,skin)
 thumb=g@M(.319*sign,.022,0,a=-sign*(.47+.46*openhand))
 B(thumb,0,.151,.017,.212,.39,.255,skin)
 B(thumb,0,.416,.064,.172,.268,.195,skin,a=sign*.136)
def pie(g,i):
 skin='c06b43'
 B(g,0,.06,0,.896,.105,1.49,'301928')
 B(g,0,.242,-.116,.81,.315,1.07,skin)
 B(g,0,1.96,-.366,.63,3.51,.57,'302044')
 for j in range(3):B(g,0,.49+j*.186,-.366,.66,.057,.61,gold)
 B(g,0,.268,.22,.85,.34,.197,'442639')
 B(g,0,.45,.22,.127,.061,.15,gold,a=.785)
 for j in range(6):
  B(g,(j-2.5)*i*.138,.212,.532-.014*j,.123,.217-j*.008,.389-.027*j,skin)
  B(g,(j-2.5)*i*.138,.32-j*.0042,.625-.021*j,.09,.017,.104,'e19863')
def other(z=0):
 actor(M(0,0,z,1.58,b=-.43+.41*sin(t*2.13)),True,'136067',False,rol='otro')
def reveal(t,u,p):
 S.set_sky((.51,.58,.77),(.049,.063,.24),(.49,.39,.58))
 if t<36.91:
  fortress(u)
  other()
  if t<34.46:
   f=p(32,34.65)
   S.cam((2.77-2.5*f,1.21-.71*f,7.5-2*f),(0,2.49-.71*f,0),1.51,.12-.19*f)
  else:
   f=p(34.36,36.95)
   S.cam((1.61-2*f,1.51+1.09*f,3.83-1.42*f),(0,2.84,0),1.76,-.053)
 elif t<38.92:
  f=p(36.88,38.04)
  fortress(u)
  mano(M(0,2.1,0,b=.95-.98*f,a=.14-.22*f),-1,f)
  S.cam((-.49+.77*f,2.65-.32*f,3.46-.39*f),(-.09,2.34,0),2.08,.06-.06*f)
 elif t<40.08:
  f=p(38.78,40.21)
  B(I,0,-.05,0,21,.1,24,'ab7658')
  for i in [-1,1]:pie(M(i*.53,0,0,b=-.08*i),i)
  S.cam((-.74+.67*f,2.67+.79*f,1.35+.96*f),(-.51+.21*f,.224,.48),2.51-.51*f)
 elif t<41.98:
  f=p(40.04,41.93)
  B(I,0,-.05,0,21,.1,24,'ad7458')
  for i in [-1,1]:pie(M(i*.54,0,0,b=-.11*i),i)
  S.cam((.31-.41*f,3.22+f,1.77+.71*f),(0,.22,.28),1.59+.35*f)
 elif t<43.32:
  fortress(u)
  other()
  S.cam((1.41-p(41.92,43.4),2.6,3.18),(0,2.81,0),1.84)
 elif t<46.47:
  if t<44.94:
   army(u);gol()
   f=p(43.3,45)
   S.cam((1.32-f,2.22,-1.05-.51*f),(0,2.46,-4),1.76)
  else:
   S.set_sky((.77,.27,.14),(.07,.061,.23),(.79,.34,.24))
   hills(u)
   actor(M(0,0,0,2.16,b=.21),True,'682142')
   f=p(44.84,46.49)
   S.cam((.42-1.55*f,3.5-.75*f,3.6+.92*f),(0,3.84,0),1.78)
 elif t<47.96:
  f=p(46.42,48)
  # Pergamino sin atribuir al texto una genealogía hipotética.
  B(I,0,-.12,0,13,.22,12,'572c24')
  B(I,0,.062,0,2.32,.06,3.18,'e1ad61')
  for i in [-1,1]:
   B(I,0,.16,i*1.58,2.6,.27,.28,'d7a66a')
   for j in [-1,1]:B(I,j*1.37,.15,i*1.58,.26,.164,.166,gold)
   B(I,.98*i,.1,0,.039,.019,2.98,'7e3726')
  for j in range(16):
   for k in range(12):
    B(I,k*.135-.77,.1,j*.151-1.12,.101,.011,u(.033,.081),'74422b',b=u(-.36,.29))
  S.cam((1.03-f,4.82-f,1.75),(0,0,0),1.89,.22-.35*f)
 else:
  fortress(u)
  f=p(47.88,51.68)
  other()
  S.cam((-.62-1.78*f,2.72+4.21*f,2.26+12*f),(0,2.75+1.47*f,-1.16),1.83-.53*f,.08*f)
if __name__=='__main__':
 if small:sheet(list(map(float,sys.argv[2:])))
 else:render(*map(int,sys.argv[1:]))
