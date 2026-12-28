from reparto import *
from estudio_v3.motor import start,finish,cam,palm,warm,aqua
from estudio_v3.camara import Toma
dark='080e21';brass='e58b24';ocean='083753';ivory='ffd99a';neon=(.06,-.89,1.85)
# Brilliant cut, three rings of triangular facets
def gem():
 pts=[]
 def tri(a,b,c):
  n=np.cross(b-a,c-a);n/=np.linalg.norm(n)
  if n@((a+b+c)/3)<0:n=-n
  for p in [a,b,c]:pts.append([*p,*n])
 def pt(i,y,r,off=0):
  a=i*pi/5+off;return np.array([sin(a)*r,y,cos(a)*r])
 for i in range(10):
  a,b=pt(i,.1,.5),pt(i+1,.1,.5)
  c,d=pt(i,.32,.277,.29),pt(i+1,.32,.277,.29)
  tri(a,b,np.array([0,-.46,0]));tri(a,c,b);tri(b,c,d);tri(c,d,np.array([0,.32,0]))
 return np.array(pts,'f')
s.meshes.append(s._make_vao(gem()))
def diamond(g,k=.48):
 B(0,0,0,k,k,k,'0353f9',3,g,.02,1,6)
 for j in [0,1]:
  g1=g@M(-.22*k,.18*k,.39*k,a=j*pi/2)
  B(0,0,0,.018*k,.239*k,.018*k,(1.39,-1.37,1.49),g=g1)
def ring(g,r,w,col,n=16):
 for i in range(n):
  B(0,r,0,2.07*r*tan(pi/n),w,w,col,g=g@M(a=i*2*pi/n),rough=.1)
def keys(g):
 ring(g,.102,.027,'d2ecff')
 for j in [-1,1]:
  m=g@M(0,-.092,.029*j,a=j*.368)
  color=gold if j<0 else 'b5e6ff'
  ring(m@M(0,-.057,0),.061,.041,color,9)
  B(0,-.238,0,.052,.275,.042,color,g=m)
  for i in range(2):B(.037*j,-.355+.066*i,0,.095-.019*i,.042,.04,color,g=m)
def cuffs(h,k):
 for m in h:
  ring(m@M(0,.117,0,r=pi/2),.175,.056,'8eb7df')
  B(0,.112,.194,.186,.111,.07,'456080',g=m)
  B(0,.114,.239,.031,.051,.018,dark,g=m)
 for i in range(7):
  p=lerp(h[0][:3,3],h[1][:3,3],i/6)+[0,.11-k*.19*sin(i*pi/6),.238]
  ring(M(*p,r=i%2*1.12),.054,.032,'bbdaff',8)
def lamp(m):
 B(0,.08,0,.162,.172,.48,ink,g=m)
 B(0,.08,.238,.222,.221,.161,'273452',g=m)
 B(0,.08,.329,.181,.18,.032,(2,-1.5,.81),g=m)
def shop(t):
 B(0,-.127,1,19,.25,19,'6b8997',tex=1)
 B(0,.001,2,3.74,.021,13,'66132b',tex=3)
 for d in [-1,1]:B(d*1.77,.014,2,.041,.01,13,brass)
 B(0,3,-4.2,18,7,.25,dark)
 for i in range(-4,5):
  x=i*1.93
  B(x,2.68,-4,1.85,5.3,.21,ocean)
  B(x-.886,2.68,-3.88,.054,5.3,.073,brass)
  B(x-.764,2.68,-3.87,.021,5.3,.038,warm)
  for j in [0,1]:B(0,0,0,.59+j*.205,.59+j*.205,.062,brass if not j else dark,g=M(x,3.72,-3.73-j*.07,a=pi/4))
  if i:
   B(x,1.71,-3.79,1.275,2.799,.25,'091833')
   for y in [.6,1.55,2.5]:
    B(x,y,-3.46,1.38,.109,.71,brass)
    B(x,y+.044,-3.1,1.32,.031,.033,warm)
    for j in [-1,1]:
     B(x+.317*j,y+.227,-3.46,.415,.37,.303,'cb2a47' if (i+j+y)%2>1 else '1c95ad')
     ring(M(x+.317*j,y+.46,-3.46),.104,.025,gold,8)
 for y in [.146,3.25,4.32,4.47]:
  B(0,y,-3.82,18,.076,.18,brass if y!=4.32 else warm)
 for d in [-1,1]:
  B(6*d,2.91,.87,.287,6,11,ocean)
  for z in [-2.96,-.55,1.86,4.27]:
   B(5.76*d,2.41,z,.4,4.8,.31,brass)
   B(5.55*d,2.41,z,.051,4.4,.07,neon)
   for y in [.45,2.93]:B(5.36*d,y,z+1,.812,.116,2,brass)
   for j in range(6):
    B(5.26*d,1.952,z+.3+.281*j,.624,1.53,.244,[rose,blue,cream,navy][j%4])
 if 15.06<t<16.47:return
 B(0,4.92,1,13,.16,12,dark)
 for z in [-2,1,4]:
  for d in [-1,1]:
   B(d*1.7,4.8,z,2.82,.061,.169,warm)
   B(d*1.7,4.81,z+.19,2.82,.024,.049,neon)
 # Emergency light reflected by the gilded panels
 if 10.16<t<24 or t>35:
  w=sin(t*9)
  s.prog['amb'].value=(.64+.18*w,.54,.78-.27*w)
def lineup(t,action=True,**kwargs):
 for j in [-1,1]:
  play('figura',0,1.91*j,0)
 if action:return play('traje',t,0,0,**kwargs)
def table():
 B(0,.499,.87,2.38,1,.975,ocean)
 for y in [.1,.92,1]:
  B(0,y,.87,2.5,.07,1.065,brass if y!=.92 else neon)
 B(0,1.093,.87,1.16,.17,.744,rose)
 B(0,1.18,.87,.726,.054,.54,ink)
def street(t):
 B(0,-.1,0,45,.2,39,'192538')
 for j in range(-5,6):
  B(j*2,0,2.45,1,.019,.101,ivory)
  x=3.9*j
  B(x,3,-9,3.73,9+3*sin(j),3,'395477')
  for k in range(4):
   for i in range(4):B(x+i*.82-1.24,1+k*1.22,-7.45,.629,.71,.104,warm if (i+j+k)%3 else neon)
 for j in [-1,1]:palm(j*3.2,-3,.49)
 m=M(-5*(1-E(10.0,11.52,t)),0,0,b=-.48)
 for y,l,h,w,c in [(.57,4.4,.71,1.98,milk),(.93,4.51,.28,2,dark),(1.29,2.68,.7,1.88,'0d2141'),(1.67,2.74,.136,1.924,milk)]:
  B(0,y,0,l,h,w,c,g=m)
 for j in [-1,1]:
  for d in [-1,1]:
   ball(j*1.388,.464,d,.891,.891,.325,ink,m);ball(j*1.388,.464,d*1.13,.51,.51,.11,'888ea1',m)
  B(2.225,.807,j*.636,.14,.225,.507,warm,g=m)
  B(j*.309,1.836,0,.58,.245,.55,((3,-.04,.05) if j==1 else (.02,-.37,3)) if j*sin(t*22)>0 else (red if j==1 else blue),g=m)
 B(0,.691,1.032,.392,.392,.081,gold,g=m@M(0,.0,0))
