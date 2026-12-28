from .reparto import *
import random
ice=(.25,-1.23,1.88);gold=(1.9,-1.11,.29);hot=(2.1,-.28,.14);leaf='198976'
@lru_cache(None)
def block(j):
 # Store local transforms once for each reusable block.
 old=s.objs;s.objs=[[],[],[]]
 rng=random.Random(j+70);c=rng.choice
 h=c([6,9,12,15]);paint=c(['f48667','ffd377','54aba8','e46059','6287ba','ffd29d']);trim=c([navy,leaf,red,'ed732d'])
 q(0,h/2,-9,7.96,h,5.77,paint)
 for y in range(3,h,3):
  q(0,y,-6,7.99,.22,.55,cream)
  for k in [-2.7,-.9,.9,2.7]:
   q(k,y+1.47,-6.03,1.46,2.13,.18,cream);q(k,y+1.47,-5.905,1.29,1.93,.1,'265577',tex=6)
   q(k,y+1.81,-5.82,1.31,.061,.07,cream)
   q(k,y+.36,-5.65,1.55,.21,.65,trim)
   if y<7:
    for i in range(3):ball(k-.46+.46*i,y+.6,-5.54,.53,.41,.43,c(['619d32','e74469',leaf]))
 q(0,h,-9,8,.28,6.38,cream);q(0,h+.51,-9,2,.81,1.84,navy)
 q(0,1.28,-5.9,7.71,2.56,.24,navy)
 for i in range(8):
  x=-3.22+.92*i
  q(x,1.35,-5.762,.826,2.32,.11,'2b5062',tex=6)
  q(x,2.1,-5.69,.69,.045,.03,warm)
  for k in range(3):q(x-.28+.28*k,.51,-5.65,.19,.64*rng.random()+.28,.08,c([trim,red,leaf,honey]))
 for i in range(16):
  g=M(i*.5-3.75,2.64,-5.376,r=.25)
  q(0,0,0,.504,.11,1.28,trim if i%2 else cream,g=g)
  q(0,-.11,.595,.504,.24,.11,trim if i%2 else cream,g=g)
 q(0,.062,-4.6,8,.12,2.83,'f0c098',tex=1)
 q(0,.14,-3.22,8,.14,.21,cream)
 q(-3.3,2.22,-3.63,.096,4.42,.13,navy)
 q(-3.3,4.42,-3.16,.12,.112,1.05,navy)
 q(-3.3,4.39,-2.51,.32,.121,.571,warm)
 q(2.14,.41,-4.2,1.91,.53,.86,'843d33')
 for i in [-1,0,1]:ball(2.14+.54*i,.84,-4.2,.71,.49,.79,leaf)
 palm(-1.64,-4.1,.56)
 data=[np.array(a,'f') for a in s.objs];s.objs=old;return data
def sky(x=0):
 for i in range(-6,7):
  a=i*10-x*.036%10
  ball(a,1.88,-48,21,13+5*cos(i*12),18,'6e91ad')
  for j in range(3):ball(a+2*j,9+sin(i*87)*3+sin(j*3.8),-36,6+j*2,2+j%2,5,cream)
def city(d,wide=False):
 q(0,-.124,0,180,.24,7.8,'37405a')
 for i in range(-8,10):
  x=i*4-d%4
  q(x,.005,1.49,2.1,.01,.093,cream)
  for a in [-1,1]:q(x,.007,-2.83+a*.11,4.01,.01,.073,honey)
 for i in range(-4 if wide else -2,6 if wide else 6):
  x=i*8-d%8
  for ar,cache in zip(s.objs,block((int(d//8)+i)%9)):
   if len(cache):
    row=cache.copy();row[:,12]+=x;ar.extend(row)
  if wide:
   q(x,.08,4.38,8,.16,2.56,'f8c7a6')
   q(x,3,9,7.92,6,6,'e78a56');q(x,6,9,7.99,.21,6.19,cream)
   palm(x,4.39,.52)
 sky(d)
def wall(x,t):
 # Rows of masonry release outwards from the impact point.
 age=max(0,t-18.29)
 for i in range(11):
  for j in range(-5,6):
   z=.47*j+.228*(i%2);y=.12+.249*i
   b=age*max(0,1.29-.87*hypot(z-.07,y-1.03))
   dx=5.02*b;Y=max(.123,y+4.96*b-age*age*8.5) if b else y
   q(0,0,0,.227,.238,.454,['e75e38','bc4231','e89755'][(i+j*3+j//2)%3],g=M(x+dx,Y,z*(1+4*b)+sin(i*7)*b,r=b*7,a=b*(7+j)))
 if 0<age<.91:
  for i in range(38):
   k=.042*(1.06-age);ball(x+age*i%3,1+sin(i)*age*2,cos(i)*age*3,k,k,k,cream)
def kitchen(x,t):
 g=M(x,0,0)
 for i in range(10):
  for j in range(11):q(.28+.56*i,-.063,2.8-.56*j,.56,.12,.56,cream if (i+j)%2 else '369e9e',g=g)
 q(2.8,1.83,-2.22,5.56,3.66,.19,'ffd277',g=g)
 q(5.61,1.8,-.63,.13,3.62,4,'f2a771',g=g)
 q(2.64,.47,-1.71,5.22,.94,.81,'237f83',g=g)
 q(2.64,.968,-1.71,5.27,.096,.97,cream,g=g)
 for j in range(7):
  a=.47+j*.73
  B(a,.47,-1.275,.688,.829,.059,'51bfa9',g=g)
  q(a,.74,-1.22,.23,.047,.063,honey,g=g)
  if j not in [2,3,4]:
   B(a,2.4,-1.81,.72,1.03,.61,'fff4d2',g=g)
   q(a+.17,2.11,-1.462,.054,.22,.061,wood,g=g)
   q(a,1.862,-1.689,.68,.046,.313,gold,g=g)
  B(a,1.13,-1.72,.199,.231,.188,[red,honey,white][j%3],g=g)
 q(2.65,2.2,-2,2.25,1.99,.11,'79cbee',g=g)
 for a in [1.54,2.65,3.76]:q(a,2.19,-1.893,.094,1.97,.141,white,g=g)
 for a in [1.26,2.34,3.16]:q(2.65,a,-1.89,2.36,.093,.144,white,g=g)
 for i in range(6):ball(1.64+i*.406,3.01,-1.76,.454,.464,.214,red if i%2 else cream,g)
 for a in [1,4.12]:
  q(a,3.19,-.46,.026,.91,.026,ink,g=g);ball(a,2.722,-.46,.44,.415,.456,honey,g);ball(a,2.628,-.46,.36,.346,.368,gold,g)
 B(3.43,.397,.994,2.19,.796,.62,'195665',g=g)
 B(3.43,.825,.994,2.34,.118,.71,'ad6333',g=g)
 ball(3.27,.908,.986,.68,.083,.532,ink,g)
 for i in range(4):ball(3.27,.935+i*.046,.986,.431,.066,.345,'e89436',g)
 B(3.24,1.121,1,.156,.049,.112,honey,g=g)
 B(4,.996,.93,.213,.223,.22,red,g=g)
 for j in range(3):
  u=(t*1.32+j/3)%1
  ball(3.26+.074*sin(j+t*3),1.17+u*.36,1,.07*(1-u),.115*(1-u),.066,cream,g)
def car(x):
 g=M(x,0,-1.51)
 B(0,.378,0,4.31,.461,1.81,'c70823',g=g);B(-.32,.659,0,3.26,.29,1.76,'ff2434',g=g)
 B(-.29,.854,0,1.99,.573,1.62,'0e2042',g=g)
 B(-.36,1.14,0,1.9,.09,1.57,red,g=g)
 for d in [-1,1]:
  B(0,0,0,.86,.069,1.56,'245377',g=g@M(-.31+1.071*d,.859,0,a=-.659*d))
  B(0,.196,.911*d,3.63,.104,.079,ink,g=g)
  for h in [-1,1]:
   ball(1.36*h,.363,.836*d,.779,.779,.29,ink,g)
   ball(1.36*h,.363,.981*d,.515,.515,.051,gray,g)
   ball(1.36*h,.363,1.011*d,.212,.211,.028,navy,g)
  B(1.985,.565,.631*d,.37,.087,.286,ice,g=g)
  q(-2.115,.452,.615*d,.12,.093,.425,hot,g=g)
  q(-.38,.764,d*.824,1.87,.052,.038,red,g=g)
 B(-1.94,.833,0,.344,.064,1.87,ink,g=g)
def coastal(d):
 sky(d);q(0,-.166,0,198,.32,160,'087ea2',tex=5)
 for i in range(-9,10):
  x=i*6-d%6
  q(x,0,-6,5.91,.015,.11,ice)
  if i%3==0:
   q(x,1.51,-15,.21,3,.21,navy);B(x,3,-15,3.21,.091,.094,warm)
def jet(x,y):
 f=M(x,y,-5)
 ball(0,1.56,0,15.31,2.29,2.291,white,f)
 B(-1.16,1.44,0,10.67,.256,2.29,'2054a8',g=f)
 B(0,0,0,1.89,2.88,.23,'163e92',g=f@M(-6.27,2.76,0,a=.47))
 for i in range(17):ball(i*.581-4.61,1.903,1.094*sqrt(1-((i*.581-4.61)/7.69)**2),.279,.246,.148,navy,f)
 for d in [-1,1]:
  B(0,0,0,1.84,.154,6.35,'b1cce4',g=f@M(-1.62,1.331,3.38*d,b=.399*d))
  ball(.42,.892,2.92*d,2.65,1.21,1.21,'2959ad',f)
  ball(1.44,.892,2.92*d,.36,1,.99,ink,f)
  B(5.945,1.98,d*.46,1.3,.39,.719,navy,g=f)
  ball(-1,.296,d*.83,.59,.59,.26,ink,f)
 ball(4.77,.29,0,.58,.58,.218,ink,f)
@lru_cache(None)
def stand():
 old=s.objs;s.objs=[[],[],[]];rng=random.Random(12)
 q(0,.466,-6,12.01,.94,.16,'142953');q(0,.94,-5.89,12,.058,.053,ice)
 for k in range(5):
  u=1+k*.66;z=-7-k*.66
  q(0,u,z,12,.64,.85,'292557')
  for i in range(19):
   x=-5.68+.637*i
   c=rng.choice([red,'37b4e4','ffee93',white,leaf,'995ae5'])
   q(x,u+.575,z,.413,.634,.329,c)
   ball(x,u+.985,z,.379,.43,.37,rng.choice(['ffba72','da8859','9e5332']))
   ball(x,u+1.123,z,.406,.23,.406,rng.choice([navy,wood,'3a2939']))
   if i%3==0:
    for d in [-1,1]:q(0,0,0,.115,.61,.147,c,g=M(x+d*.289,u+.842,z,a=-.39*d))
 for d in [-1,1]:
  q(d*5.76,4.11,-11,.23,8.29,.23,navy)
  line((d*5.76,6.47,-11),(d*5.76,7.72,-7),.152,cream)
 q(0,7.96,-9,12.04,.34,5.95,'292854')
 q(0,7.87,-5.951,12.04,.18,.139,hot)
 for j in range(7):
  B(j*1.74-5.26,7.57,-6.14,1.14,.322,.334,warm)
 data=[np.array(a,'f') for a in s.objs];s.objs=old;return data
def stadium(t,d=0,finishLine=None):
 sky(d)
 q(0,-.111,0,175,.214,36,'b7353a')
 for i in range(-3,4):q(0,.005,.94+i*1.86,164,.012,.072,white)
 for i in range(-2,3):
  for ar,cache in zip(s.objs,stand()):
   row=cache.copy();row[:,12]+=12*i-d%12;ar.extend(row)
 for i in range(-8,9):
  x=i*4-d%4
  for k in [0,1]:q(x+k*1.79,.523,-5.88,1.44,.112,.026,ice if k else gold)
  if i%3==0:
   q(x,8.5,-13,.269,17,.26,navy)
   for j in range(6):
    for k in [0,1]:B(x+j*.58-1.47,16.35+k*.57,-13,.47,.47,.32,gold)
 if finishLine!=None and abs(finishLine)<42:
  x=finishLine
  q(x,.015,0,.32,.024,10,white)
  for j in range(-24,25):q(x+(.08 if j%2 else -.08),.033,j*.19,.16,.014,.192,ink)
  for d in [-1,1]:q(x,2.44,d*4.75,.156,4.86,.156,honey)
  q(x,4.79,0,.43,.63,9.51,navy)
  for j in range(-14,15):q(x,.0+4.8,j*.31,.452,.412,.234,white if j%2 else hot)
def trails(t,k=1):
 for i in range(14):
  p=(t*4+i*.618)%1
  q(-.82-p*1.72,.25+i*.096,.18*sin(i*4),(.75+p)*k,.013+.025*(i%3==1),.024,ice if i%4 else gold)
def splash(t):
 for i in range(58):
  age=(i*.618+t*2.8)%1
  r=.063*(1-age)+.008
  ball(-.16-age*(1.46+i%7*.45),age*(1-age)*(1+i%6),.11*sin(i)+.54*age*cos(i),r*2.4,r,r,white if i%3 else ice)
