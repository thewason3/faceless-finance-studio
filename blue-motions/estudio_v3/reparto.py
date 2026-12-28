from .motor import *
from math import *
ink='202035';white='fff8e3';gray='cec9ed';honey='ffbf36';red='c43041';dark='23172a'
def limb(a,b,w,k,g):
 v=np.subtract(b,a);x,y,z=v
 f=g@M(*np.mean([a,b],axis=0),a=atan2(-x,y))@M(r=atan2(z,hypot(x,y)))
 ball(0,0,0,w,np.linalg.norm(v)+w*.7,w,k,f)
def note(g):
 B(0,0,0,.51,.233,.023,'0c6446',g=g)
 for j in [-1,1]:
  q(0,0,.014*j,.476,.20,.006,'9bea91',g=g)
  ball(.051,0,.022*j,.116,.166,.018,'1a8050',g)
  ball(.168,0,.022*j,.096,.15,.018,'1a8050',g)
  for d in [-1,1]:ball(.051 if d<0 else .168,0,.034*j,.045,.094,.014,'8bde89',g)
  q(-.048,0,.022*j,.034,.147,.015,'13734c',g=g)
  q(-.164,0,.026*j,.018,.148,.012,'13734c',g=g)
  for d in [-1,1]:q(-.164,.031*d,.029*j,.072,.037,.012,'13734c',g=g)
def actor(t,x,z,yaw,grand=True,step=0,bet=0,wink=0,shock=0,look=0,point=0,prop=True):
 # Gafas, pelo, mangas y dedos heredan los movimientos del cuerpo
 g=M(x,0,z,b=-yaw);skin='da8755' if grand else 'ab583b';lightSkin='f0a572' if grand else 'd78457'
 coat='176f6a' if grand else 'c33756';pants='25324b' if grand else '542740'
 curl='fbf1df' if grand else '502533';trim=honey if grand else 'ffeabe'
 bob=.018*sin(t*4)+step*.022*cos(9*t)
 body=g@M(0,.68+bob,0,r=(.102 if grand else .035)-shock*.11,a=.032*sin(3*t))
 for d in [-1,1]:
  m=d*step*sin((t-36)*4.32)
  knee=(.127*d,.349,.084+.103*m)
  ankle=(.135*d,.108+.091*max(0,d*cos((t-36)*4.32))*step,.178*m)
  limb((.116*d,.73+bob,0),knee,.211,pants,g);limb(knee,ankle,.197,pants,g)
  f=g@M(*ankle);ball(0,0,.061,.226,.17,.374,'4a2730',f);B(0,-.067,.059,.221,.066,.363,ink,g=f)
  B(0,.056,.126,.138,.039,.053,'b76832',g=f)
 ball(0,.225,0,.594,.761,.466,coat,body)
 ball(0,.092,0,.621,.489,.513,coat if grand else pants,body)
 ball(0,.597,0,.18,.231,.187,skin,body)
 if not grand:
  ball(0,.04,.067,.61,.59,.483,cream,body)
  B(0,.366,.207,.305,.341,.058,white,g=body)
  for d in [-1,1]:B(.154*d,.474,.167,.048,.195,.084,white,g=body)
 else:
  ball(0,.29,.136,.356,.531,.252,'ffe7b2',body)
  for d in [-1,1]:
   B(0,0,0,.137,.351,.083,'184146',g=body@M(.14*d,.397,.207,a=-d*.33))
   ball(.055*d,.474,.253,.13,.085,.068,red,body)
  for j in range(3):ball(0,.118+j*.109,.265,.035,.036,.027,ink,body)
  ball(0,.464,.287,.058,.056,.044,'7f2738',body)
  B(-.19,.263,.213,.117,.039,.044,honey,g=body)
 face=body@M(0,.773,.046,b=-look,a=.038*sin(t*4)-.13*wink,r=-.065-.14*shock+.07*sin(t*3.6))
 ball(0,0,0,.626,.663,.60,lightSkin,face)
 ball(0,.075,-.095,.668,.563,.502,curl,face)
 if not grand:
  ball(.102,.339,-.107,.399,.346,.374,curl,face)
  ball(.102,.253,-.093,.417,.085,.399,honey,face)
  for j in range(7):ball(.294*cos(j*pi/6),.166+.087*sin(j*pi/6),.111,.202,.218,.22,curl,face)
 else:
  for i in range(3):ball(-.16+.097*i,.26+.031*i,.093,.192,.113,.188,curl,face)
  for j in [0,1]:ball(0,.167+.028*j,.254-j*.016,.132,.008,.013,'b46749',face)
 blink=max(0,1-abs((t+.32)%2.84-1.42)*10)
 for d in [-1,1]:
  ball(d*.303,-.027,0,.114,.17,.132,skin,face)
  ball(d*.289,.089,-.014,.112,.23,.235,curl,face)
  if not grand:ball(d*.317,-.125,.061,.066,.079,.059,honey,face)
  k=face@M(.126*d,.009,.261,b=-d*.34)
  if grand:
   ball(0,0,0,.222,.202,.072,ink,k);ball(0,0,.019,.193,.178,.065,'e5f7ff',k)
  else:ball(0,0,.004,.158,.151,.064,cream,k)
  shut=max(blink,wink if d==1 else 0)
  if shut<.7:
   ball(look*.035,.001,.055,.079,.112*(1-shut)+.014*shock,.028,dark,k)
   ball(.012+look*.035,.022,.069,.023,.028,.01,white,k)
  else:limb((-.052,.013,.06),(.047,-.003,.06),.018,dark,k)
  ball(0,0,0,.163,.039 if not grand else .048,.036,curl,k@M(0,.121+.035*shock+.013*d*sin(t*5),-.014,a=d*(.16-.44*shock+.15*wink)))
  ball(.177*d,-.107,.233,.073,.037,.026,'dc775a',face)
  if grand:ball(0,0,0,.176,.077,.089,white,face@M(.067*d,-.112,.265,a=-d*.27))
 if grand:B(0,.006,.308,.072,.021,.021,ink,g=face)
 ball(0,-.056,.319,.112,.093,.09,skin,face)
 ball(0,-.163,.259,.129-.056*shock,.046+.071*shock+.026*wink,.027,dark,face)
 if shock<.32:ball(0,-.151,.274,.098,.021,.014,white,face)
 for d in [-1,1]:
  if grand and d==1:
   cane=g@M(.413,0,.241+.127*step*cos(t*4.32),a=-.028*sin(3*t))
   q(0,.406,0,.049,.812,.049,'673d33',g=cane)
   B(0,.799,0,.188,.069,.092,honey,g=cane);B(0,.043,0,.077,.089,.077,ink,g=cane)
   hand=np.array([.413,.854,.241+.127*step*cos(t*4.32)])
  elif grand:hand=np.array([-.366-.134*point,.805+.226*bet+.355*point+.045*sin(t*4),.244+.218*bet+.197*point])
  else:hand=np.array([d*(.322+.076*shock),.943+.31*shock+.069*sin(t*6+d),.33+.094*cos(t*5)])
  elbow=(.374*d,.886+.105*shock+.058*bet+.039*sin(3*t),.054)
  limb((.213*d,1.159+bob,.045),elbow,.199,coat,g);limb(elbow,hand,.151,coat,g)
  limb(np.array(elbow)*.18+hand*.82,hand,.147,trim,g)
  ball(*hand,.159,.149,.152,lightSkin,g)
  for i in range(3):ball(*(hand+[.042*(i-1),-.019,.051]),.045,.093,.071,lightSkin,g)
  if grand and d<0:
   if bet>.015 and prop:note(g@M(*(hand+[0,.145,.035]),s=bet,a=.09*sin(t*7)))
   if point>.1:limb(hand,hand+[-.08,.172*point,.024],.057,lightSkin,g)
  if not grand and d>0:
   f=g@M(*hand,a=-.39-.52*shock)
   B(0,.15,0,.036,.374,.036,wood,g=f);B(0,.413,0,.145,.189,.037,ink,g=f)
   for i in [-1,0,1]:q(.039*i,.432,.024,.015,.113,.012,gray,g=f)
