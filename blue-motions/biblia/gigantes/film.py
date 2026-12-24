import reparto as R
from reparto import M,I,S,w,h,B,gold,actor,small
from math import *
import subprocess,sys,random
from PIL import Image
fps=24
def smooth(x):
 v=min(1,max(x,0))
 return v*v*(3-2*v)
def scene(t):
 if .96<=t<4.4:return R.frame(33+74*(t-.96)/3.44)
 if 4.4<=t<5.78:return R.frame((t-4.4)*23)
 if 5.78<=t<7.7:return R.frame(108+41*(t-5.78)/1.92)
 R.t=t
 S.clear()
 S.prog['t'].value=t
 rng=random.Random(121)
 u=rng.uniform
 S.box(0,0,0,108,108,108,(-1,0,0))
 if t<.96:
  v=max(0,t-.38)
  y=1.4*(1-min(1,t/.38)**2)
  B(I,0,-.15,0,40,.3,40,'bb8052')
  B(I,0,y+.38,0,1.58,.76,2.46,'462427')
  B(I,0,y+.085,0,1.65,.17,2.52,'1e1522')
  for j in range(3):B(I,0,y+.42,.22+j*.39,1.61,.71,.126,'965030')
  B(I,0,y+1.8,-.44,1.29,2.6,1.35,'4f2725')
  for j in range(5):B(I,0,y+.88+.386*j,-.44,1.34,.132,1.4,gold)
  for j in range(235):
   a=u(0,tau);r=1.4+v*u(1,7)
   B(I,r*cos(a),max(0,v*(u(.1,5)-8*v)),r*sin(a),.1,.08,.095,rng.choice(['7d3d2e','eeaf65']),a=j+v*8)
  S.cam((2.3-t,.26+.093*sin(v*63)*exp(-6*v),3.5+t),(0,.74+y*.23,0),1.53,.06)
 else:world(t,u)
 return S.draw(bloom=.28)
def render(a,b):
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',f'/tmp/parte{a}.mp4']
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
  for k in range(a,b):
   p.stdin.write(scene(k/fps).tobytes())
   if k%48==0:print(k,flush=True)
 assert p.returncode==0
def town(u,fire=False):
 B(I,0,-.22,0,60,.44,60,'cf935c')
 for i in [-1,1]:
  for j in range(11):
   x=i*u(3.6,5.6);z=7-3.6*j
   ht=u(2,5.6)
   if j%4==0:ht+=2
   c=['d48954','deb178','b26541'][j%3]
   B(I,x,ht/2,z,3.5,ht,3.47,c)
   for s in [0,ht-.32,ht]:B(I,x,s,z,3.76,.19,3.62,'774333')
   for n in range(4):
    B(I,x-1.36+n*.89,ht+.26,z+1.53,.45,.47,.45,c)
    B(I,x-1.36+n*.89,ht-.87,z+1.75,.3,.58,.07,'3a2223')
   B(I,x-1.76*i,1,z,.1,2,1,'48252a')
   B(I,x-1.95*i,2.22,z,1.32,.1,2.8,['b83e2a','177077'][j%2],a=i*.18)
   if fire:
    for n in range(9):
     a=u(0,6)
     B(I,x+u(-1,1),ht+.4,z+u(-1,1),.55,2.5+1.7*sin(10*R.t+a),.57,(1.6,-u(.24,.85),.034),a=.21*sin(a+R.t*5))
 for j in range(44):
  B(I,u(-2,2),.005,u(-15,6),u(.14,.96),.017,.33,'bf8553')
def rocks(u):
 for i in [-1,1]:
  for j in range(18):
   B(I,i*u(6,22),-1,u(-27,6),u(3,9),u(10,25),6,'764843',a=u(-.45,.45))
def palm(x,z,h):
 B(I,x,h/2,z,.255,h,.28,'68362b')
 for i in range(9):
  g=M(x,h,z,b=i*2.4)
  B(g,0,.15,.63,.42,.104,1.45,'526239',r=-.22)
  B(g,0,.12,1.56,.31,.093,.65,'878839',r=.61+.12*sin(i+3*R.t))
def world(t,u):
 p=lambda a,b:smooth((t-a)/(b-a))
 S.set_sky((1,.75,.43),(.1,.32,.49),(.96,.69,.43))
 if t<16:
  town(u);rocks(u)
  palm(-1.77,-3,3.88);palm(1.79,-8,4.89)
  if t<9.58:
   f=p(7.5,9.95)
   S.cam((1.8-2*f,9.2-6*f,8-7*f),(0,1.3,-6),1.34,.09-.14*f)
  elif t<11.43:
   f=p(9.44,11.5)
   for j in range(3):actor(M(j*1.4-1.4,0,-abs(1-j),b=.14),False,['7b233b','23447f','5e5639'][j],False,False,.02,.59*f)
   S.cam((-1.1+1.7*f,1.05,3.5-f),(0,1.41,0),1.79,-.05)
  elif t<13.84:
   f=p(11.25,14)
   for j in range(3):actor(M(j*1.37-1.37,0,-abs(j-1),b=-.22),False,['3d576e','a52046','178175'][j],False,True,.04,-.29+.57*f)
   S.cam((1.1-1.66*f,1.76,3.7-1.63*f),(0,1.34,0),1.66)
  else:
   f=p(13.84,16)
   for i in [-1,1]:actor(M(.76*i,0,0,b=i*.95),False,'a52046' if i>0 else '23447f',False,i>0,.08,i*.24*f)
   for i in [-1,1]:B(I,1.73*i,1.62,-.8,.14,3.24,.14,gold)
   B(I,0,3.12,-.8,3.73,.3,.47,'9f182b')
   S.cam((1.58-2.8*f,1.35+f,4.3+.6*f),(0,1.42,0),1.44)
 elif t<21.6:
  f=p(16,19.93)
  S.set_sky((1,.55,.23),(.17,.09,.26),(.69,.31,.22))
  rocks(u)
  B(I,0,-.24,0,60,.48,60,'8e4f35')
  actor(M(0,0,-3,s=3.72,b=.36-.53*p(17,21.68)),True,alzar=.3)
  for i in [-1,1]:
   g=M(i*(2.32+2.35*p(16.4,19.4)),4.65,3)
   B(g,0,0,0,4.59,9.3,.45,'512426')
   for j in range(6):
    B(g,0,j*1.63-4,0,4.64,.235,.52,'a7542c')
    for s in [-1,1]:B(g,1.94*s,j*1.63-4,.29,.16,.16,.092,gold,a=.785)
   B(g,-i*2.12,0,.28,.13,9,.12,gold)
  if t<19.84:S.cam((.2,2.15-.7*f,11-6*f),(0,4.2+f,-2),1.6,-.05*f)
  else:
   f=p(19.76,21.72)
   S.cam((1.34-2.2*f,5.35+.89*f,3.77-1.88*f),(0,6.84,-2),1.83)
 else:second(t,u,p)
 for j in range(165):
  B(I,u(-6,6)+sin(t+j),u(.1,9)+sin(t*2+j),u(-7,3),.021,.031,.019,(1.4,-.74,.25),a=t+j)
def sheet(times):
 strip=Image.new('RGB',(w*5,h*ceil(len(times)/5)))
 for j,z in enumerate(times):strip.paste(scene(z),(j%5*w,j//5*h))
 strip.resize((900,320*ceil(len(times)/5))).save('/tmp/story.jpg',quality=90)
def second(t,u,p):
 if t<25.73:
  f=p(21.35,25.94)
  S.set_sky((.8,.56,.5),(.055,.043,.21),(.66,.52,.77))
  g=M(0,6-3.77*f,0,b=.49-.8*f,r=.18*sin(f*pi))
  actor(g,False,'e1be72',False,False,.25)
  for i in [-1,1]:
   wing=g@M(.25*i,1.13,-.42,a=i*(.18+.44*sin(t*4)))
   for j in range(13):
    B(wing,i*(.27+j*.116),.019+j*.096,-.04*j,.208,.64+.84*sin(j*.19),.105,'fff6dc' if j%2 else 'ffc46f',a=-i*.36)
  for j in range(70):
   B(I,u(-11,11),u(-.5,2.5),u(-7,-1),4,1.8,3.4,'b594a8',s=1)
  S.cam((1.33-2.36*f,5.45-4.46*f,5-1.48*f),(0,7.27-3.88*f,0),1.44,.12-.21*f)
 elif t<28.33:
  town(u)
  f=p(25.62,28.48)
  for j,c in enumerate(['643339','2b7173','60438f']):
   actor(M((j-1)*1.44,0,-abs(j-1)*.55,b=(j-1)*.48),False,c,False,j==2,.1,.43*sin(t*2+j))
  S.cam((1.67-2.64*f,1.39,2.11+2.84*f),(0,1.51,0),1.71)
 elif t<32.88:
  town(u)
  f=p(28.1,31.15)
  actor(M(0,0,-2,s=3.12,b=.38-.69*f+.8*p(30.6,31.1)-.68*p(31.1,33)),True)
  for i in [-1,1]:
   for j in range(3):
    actor(M(i*1.52,0,1.55+j*1.83,b=pi-i*.37,s=.83),False,['702638','1b4352','4e3671'][j],False,False,.93)
  if t<30.97:S.cam((.42,1+1.05*f,8-4.25*f),(0,2.22+2.51*f,-2),1.21,-.056*f)
  else:
   f=p(30.84,33)
   S.cam((-2.44+3.2*f,4.7+.7*f,3.24),(0,5.38,-2),1.75)
 elif t<35.8:
  S.set_sky((.96,.21,.05),(.15,.054,.12),(.73,.18,.07))
  town(u,True)
  f=p(32.81,35.84)
  for i in [-1,1]:
   actor(M(i*1.19,0,0,b=i*1.39),False,'a1271c' if i<0 else '31485c',False,False,0)
  S.cam((.72-1.33*f,4.56-3.5*f,6.4-1.64*f),(0,2.17-.77*f,0),1.32,.08-.17*f)
  for j in range(210):
   B(I,u(-5,5),((t*3+u(0,6))%6),u(-5,2),.047,.075,.039,(1.35,-.35,.018),a=j+t)
 elif t<40.84:
  flood(t,u,p)
 else:valley(t,u,p)
def flood(t,u,p):
 f=p(35.7,40.92)
 bolt=sum(exp(-32*abs(t-x)) for x in [36.12,36.31,37.64,39.6])
 S.set_sky((.18+bolt,.36+bolt,.52+bolt),(.04,.04,.13),(.15,.34,.44))
 g=M(0,1+.39*sin(3*t),0,b=-.75+.66*f,a=.099*sin(3*t),r=.064*cos(4*t))
 for j in range(8):
  B(g,0,.285*j,0,4+.27*j,.28,2.55+.16*j,['5e3024','784330'][j%2])
 for z in [-1.85,1.85]:
  for i in range(-2,3):B(g,i*1.22,1.58,z,.156,1.26,.144,'3f2424')
 B(g,0,2.54,0,5,.89,2.79,'956142')
 for j in range(-4,5):
  for i in [-1,1]:B(g,.53*j,2.69,1.41*i,.264,.31,.06,(1.48,-.76,.21))
 for i in [-1,1]:
  B(g,0,3.23,.8*i,5.56,.16,1.81,'472734',r=i*.37)
 B(I,0,-.52,0,58,2,58,'16466a')
 for j in range(60):
  z=-17+.52*j
  y=.63+.39*sin(z*1.95+t*4)+.12*sin(t*5-z)
  B(I,0,y,z,42,.52,.83,'1c5478' if j%2 else '215d77',r=.32*cos(z*1.95+t*4))
  for k in range(4):B(I,u(-8,8),y+.268,z,u(.17,1.61),.06,.19,'80becc')
 for j in range(880):B(I,u(-8,8),(u(-2,15)-t*14)%15,u(-9,7),.013,.47,.013,'afdeef',a=-.27)
 if t<38.19:S.cam((4-6*f,1.54+f*6,10.77),(0,2.6,0),1.55,.09*sin(t*3))
 else:S.cam((-5+6*f,4+10*f,8.44),(0,1.85,0),1.67,.085*sin(t*2))
def valley(t,u,p):
 f=p(40.84,44.75)
 S.set_sky((1,.72,.37),(.13,.29,.52),(.88,.64,.39))
 rocks(u)
 B(I,0,-.27,0,59,.54,59,'b38a44')
 for j in range(55):
  x=u(-8,8);z=u(-17,7)
  if abs(x)<2.54:continue
  B(I,x,.16,z,1.09,.53,1.21,'6a772b',a=j)
  if j%6==0:palm(x,z,u(2.5,5))
 for i in [-1,1]:
  actor(M(i*.74,0,2,b=pi-.35*i,s=.92),False,'42657d' if i==-1 else 'a64229',False,False,.32+.61*p(43.5,45),.16*sin(t*4+i))
 if t<42.63:
  S.cam((2-3*f,5.1-5*f,8-2*f),(0,1.19,2),1.74,.08)
 elif t<44.91:
  S.cam((-.14-f,1.55-.39*f,-1.82+1.9*f),(-.68,1.41,2),1.64,-.08+.1*f)
 else:
  f=p(44.7,48.97)
  actor(M(.1,0,-5.5,4.06,b=-.81+1.12*f),True,'382338')
  S.cam((.39-.7*f,.9+1.3*f,6.76-4.31*f),(0,4.09+2.64*f,-5),1.75,.04-.07*f)
if __name__=='__main__':
 if small:sheet(list(map(float,sys.argv[2:])))
 else:render(*map(int,sys.argv[1:]))
