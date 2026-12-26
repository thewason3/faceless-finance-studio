import motor_v2 as m
from motor_v2 import I,M
from reparto import blue_joven
from PIL import Image
import random
m.FRAG_SHADER="""#version 330
in vec3 N,C,P,Q,MP,light;
uniform vec3 eye,sky_bot,sky_top,fog_col;
uniform bool shadow;
uniform sampler2DShadow depth;
out vec4 o;
float grain(vec2 p){return fract(sin(dot(p,vec2(11.135,77.735)))*28371.32);}
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),l=normalize(vec3(-.45,1.,.4));
 float d=length(eye-P);
 vec3 c;
 if(C.x<0.) c=mix(sky_bot,sky_top,smoothstep(-.25,.6,-v.y));
 else if(C.y<0.) c=abs(C);
 else{
 vec3 uv=light*.5+.5;
 float vis=texture(depth,uv-vec3(0,0,.00064));
 float f=vis*max(dot(n,l),0.);
 float g=grain(floor((Q.xy+Q.z*.6)*380.))-.5;
 c=C*(vec3(.71,.69,.83)+n.y*.16+f*vec3(.75,.63,.42)+.11*max(0.,n.z)+g*.063);
 c+=vec3(.98,.67,.36)*pow(max(0.,dot(n,normalize(l+v))),39.)*vis*.27;
 float rim=pow(1.-abs(dot(n,v)),3.);
 vec3 side=mix(vec3(.08,.69,1.),vec3(1.,.29,.078),.5-.5*n.x);
 c+=side*(rim*.61+max(0.,abs(n.x)*.85-n.z*.71-.23)*.54);
 if(MP.z>2.)c*=.982+.039*sin(Q.x*320.)*sin(317.*Q.y);
 if(P.y<.01)c*=.4+.54*smoothstep(.24,1.3,length(P.xz));
 }
 c=mix(c,fog_col,.4*smoothstep(9.,32.,d));
 vec2 p=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(c*(1.06-.56*dot(p,p)),1);
}"""
from math import *
import sys,subprocess, numpy as np
from functools import lru_cache
from PIL import ImageDraw,ImageFont
preview='test' in sys.argv
W=270 if preview else 720
H=16*W//9
S=m.StudioV2(W,H)
B=S.box
cyan=(.091,-.86,1.33);pink=(1.47,-.126,.54);lemon=(1.44,-.81,.22);mint=(.15,-1.31,.78)
ink='151933';steel='343f68'
def box(g,x,y,z,w,h,d,c,a=0,r=0,b=0,s=0):
 B(0,0,0,w,h,d,c,s,g@M(x,y,z,a=a,r=r,b=b))
@lru_cache(None)
def glyph(txt):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
 im=Image.new('L',(ceil(f.getlength(txt))+1,15))
 ImageDraw.Draw(im).text((0,0),txt,fill=255,font=f)
 pts=[]
 for j,row in enumerate(np.asarray(im)>95):
  changes=np.flatnonzero(np.diff(np.r_[0,row,0]))
  for a,b in changes.reshape(-1,2):pts.append(((a+b-im.width)/2,7-j,b-a))
 return pts,im.width
def sign(g,txt,w,col=cyan):
 pts,n=glyph(txt);d=w/n
 B(0,0,-.07,w+.21,12*d,.085,ink,g=g)
 for x,y,k in pts:B(x*d,y*d,0,k*d*1.025,d*1.022,.017,col,g=g)
def ring(g,r,c,d=.035,num=32):
 for i in range(num):
  a=i*tau/num
  box(g,r*cos(a),r*sin(a),0,d,6.45*r/num,d,c,a=a)
def e(a,b):
 f=min(1,max(0,(t-a)/(b-a)))
 return f*f*(3-2*f)
def shot(a,b,start,end,target,zoom=1.68,roll=0):
 f=(e(a,b)+min(1,max(0,(t-a)/(b-a))))*.5
 S.cam(tuple(x+(y-x)*f for x,y in zip(start,end)),target,zoom,roll*(.5-f))
def street():
 B(0,-.11,0,36,.21,60,'192042')
 for i in [-1,1]:
  c=pink if i<0 else cyan
  for j in range(6):
   x=i*(4.8+sin(j)*.5);z=5-3.7*j
   B(x,5,z,3.65,11,3.57,ink if j%2 else '25254b')
   B(x-1.83*i,5,z+1.5,.062,12,.09,c)
   for k in range(12):
    B(x-1.829*i,k*.76+.29,z,.09,.196,1.52,c if k%4==0 else '485498')
    B(x+.52*cos(k),k*.77+.28,z+1.795,.82,.214,.054,steel if k%3 else c)
  for j in range(2):B(i*(1.67+.23*j),.004,-6,.033,.016,28,c)
 for j in range(17):B(0,0,7-j*1.43,7,.018,.014,'526289')
 for j in range(3):
  B(0,6.9,-5-j*6.1,8,1.1,1.35,steel)
  B(0,6.5,-4.29-j*6.1,8,.047,.061,cyan)
def capsule(g,col):
 B(0,0,0,.252,.346,.252,col,1,g)
 for i in [-1,1]:B(0,i*.164,0,.233,.057,.232,'c5d4fa',g=g)
def shop():
 B(0,-.055,0,24,.11,28,'1e1e3d')
 B(0,4,-3,22,9,.46,ink)
 for j in range(6):
  B(0,.64+j*.93,-2.48,18,.124,.65,steel)
  B(0,.63+j*.93,-2.14,18,.031,.058,cyan if j%2 else pink)
  for k in range(-4,5):
   capsule(M(.965*k,1.06+j*.93+.076*sin(t*2+k+j),-2.42,s=1.28,b=t+k),[pink,cyan,mint,lemon][(j*29+k)%4])
def holo(g,r=.84):
 B(0,-.79,0,r*1.22,1.11,r*1.21,steel,g=g)
 B(0,-.18,0,r*2,.27,r*2,ink,g=g)
 for j in range(3):ring(g@M(0,.072*j,0,r=pi/2),r-.048*j,cyan,.027)
 for j in range(52):
  a=t+j*1.41
  B(.86*r*cos(a),(j*.79+t*.67)%1.73,.86*r*sin(a),.014,.072,.013,cyan,g=g)
def who(name='Blue',x=0,z=0,y=0,s=1,b=0,mood=.12,turn=0,tilt=0,walk=0,arms=(.12,.06),elbows=(-.32,-.32),tears=False,pose=None,vis=None):
 g=pose if pose is not None else M(x,y,z,s,b=b)
 blue_joven(S,g,rol=name,mood=mood,look=.4*sin(2.06*t)+.14,yaw=turn+.072*sin(2.6*t),tilt=tilt+.026*sin(t*3.1),arms=arms,elbows=elbows,sweat=tears,viseme=vis,t=t,gait=(t*abs(walk)/1.44,.86,0,1,0) if walk else None)
 return S.head
def machine(name):
 shop()
 f=e(9.16,10.75) if t<20 else 1
 who(name,mood=-.71,tilt=.211*f,tears=t>100)
 B(0,2,-1.37,2.17,4.26,.45,steel)
 B(0,4.42,-.58,2.23,.27,2,ink)
 for i in [-1,1]:
  B(.79*i,3.98-.5*f,0,.151,1.13,.31,steel)
  B(.79*i,3.98-.5*f,.164,.074,1,.042,pink)
  B(.715*i,3.88-.58*f,0,.209,.661,.704,ink)
  B(.715*i,3.88-.58*f,.35,.19,.478,.04,cyan)
 v=(t*1.2)%1
 ring(M(0,2.6+v*1.44,0,r=pi/2),1.02,cyan,.037)
 for j in range(18):B(.64*sin(j*4+t),3+((t+j*.2)%1)*1.51,.64*cos(j*4+t),.022,.063,.023,cyan)
def intro():
 if t<2.55:
  street()
  who(mood=.34-e(.37,2.5),turn=-.35+.53*e(0,2),tilt=.165,arms=(-.51,.15),elbows=(-.99,-.28))
  g=M(-.49,2.72+.064*sin(t*3),1.02,s=.54,b=t*1.88)
  capsule(g@M(s=2.31),mint);ring(g,.44,cyan,.023)
  ring(g@M(r=1.06),.53,lemon,.029)
  shot(0,2.55,(-.92,2.72,3.43),(.45,3.03,2.82),(-.119,3.04,.43),1.92,.18)
 elif t<5.48:
  shop();holo(M(0,1.09,0))
  who('Mini',y=1.28+.058*sin(t*4),s=.435,b=.48*sin(t*1.9),mood=.96,arms=(-1.87,.14))
  sign(M(0,3.49,.01),'OFERTA',2.15,pink)
  shot(2.55,5.6,(1.6,2.57,4.96),(-.5,1.92,3.89),(0,2.24,0),1.73,.09)
 elif t<9.13:
  street()
  B(0,3.18,-4.6,6.48,6.49,.44,ink)
  sign(M(0,5.25,-4.27),'RECUERDOS',5.2)
  for i in [-1,1]:
   B(1.61*i,2.18,-4.1,.084,4.33,.08,pink)
   who('Cliente' if i==1 else 'Rico',i*2.36,-2.2,s=.93,b=i*.78)
  who(z=3.25-(t-5.48)*1.44,b=pi,walk=1.44)
  shot(5.5,9.13,(1.24,5.17,10.49),(-.94,2.15,4.74),(0,3.08,-3.06),1.44,.16)
 elif t<12.36 or 14.58<=t<18.07:
  machine('Cliente')
  if t<12.36:shot(9.13,12.36,(-1.28,3.12,5.57),(.46,3.34,2.9),(0,3.19,0),1.89)
  else:shot(14.58,18.07,(1.2,2.76,3.8),(-.16,3.29,2.06),(0,3.16,0),1.77)
 elif t<14.58:
  shop()
  B(0,.54,0,2.38,1.13,1.52,ink)
  for j in range(5):
   g=M(0,1.22+j*.21+e(12.3+.16*j,13.2+.16*j)*.48,0,b=.16*sin(j+t*2))
   B(0,0,0,1.81,.181,.9,'48bb77',g=g);B(0,0,0,.41,.202,.937,'fed06b',g=g)
  sign(M(0,3.11,0),'+ $500',1.93,mint)
  shot(12.36,14.58,(1,3.51,5.15),(-.87,2.24,3.53),(0,2.29,0),1.76)
 elif t<20.8:
  shop();holo(M(0,1.42,0))
  capsule(M(0,2.23+.082*sin(t*4),0,2.92,b=t*2),lemon)
  sign(M(0,3.4,.06),'$ 98 000',2.51,lemon)
  shot(18.07,20.8,(-1,2.29,5.04),(.86,2.69,3.93),(0,2.43,0),1.62)
 else:
  street()
  if t<26.66:
   rich=t<23.29
   who('Rico' if rich else 'Cliente',mood=.99 if rich else -.88,tilt=-.072 if rich else .2,arms=(-.47,-.5) if rich else (.17,.12),elbows=(-1.12,-1) if rich else (-.29,-.2))
   if rich:
    for j in range(22):box(I,1.31*sin(j*5.2),((j*.39-t*2)%5),cos(j*2)*.71,.45,.24,.038,'75c771',a=j+t*2)
   shot(20.8,26.66,(-1.33,2.43,5.72),(1.17,3.2,2.87),(0,2.89,0),1.94)
  else:
   z=1.53*(t-29.25)
   who(z=z,walk=1.53,turn=-.91*e(29.67,32.1),mood=.48-.99*e(29.2,32.1))
   S.cam((.94*sin(t*1.1),2.61,z+4.6-.85*e(28,32)),(0,2.67,z),1.83)
