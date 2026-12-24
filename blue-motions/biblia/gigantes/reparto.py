from math import *
import random, sys
import motor_v2 as m
from motor_v2 import M,I
from PIL import Image
import subprocess
m.FRAG_SHADER="""#version 330
in vec3 N,C,P,Q,MP,light;
uniform vec3 eye,sky_bot,sky_top,fog_col;
uniform float t;
uniform bool shadow;
uniform sampler2DShadow depth;
out vec4 o;
float hash(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){
 vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
float cloud(vec2 p){return noise(p)*.52+noise(p*2.2)*.28+noise(p*5.)*.14+noise(p*12.)*.06;}
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-.45,1,.4));
 float d=length(eye-P),sun=length(v+normalize(vec3(-.31,.48,-1)));
 vec3 gold=vec3(1,.58,.19),c;
 if(C.x<0.){
 if(t>=35.8 && t<40.84)sun=5.;
 float f=cloud(v.xy*5.+vec2(t*.085,0));
 c=mix(sky_bot,sky_top,smoothstep(-.16,.95,-v.y+.64*(f-.54)))+gold*(.08/(sun+.03)+.85*exp(-7.*sun))+vec3(1,.8,.51)*(1.-smoothstep(.062,.066,sun));
 }else if(C.y<0.)c=abs(C);
 else{
 vec3 uv=light*.5+.5;
 float vis=1.;
 if(max(abs(light.x),abs(light.y))<.99)vis=texture(depth,uv-vec3(0,0,.00065));
 float diff=vis*max(0.,dot(l,n));
 float rim=pow(1.-abs(dot(n,v)),3.);
 float g=hash(floor((Q.xy+Q.z*.4)*210.))-.5;
 c=C*(vec3(.74,.72,.83)+n.y*.125+diff*vec3(.72,.58,.32)+g*.064);
 c+=vec3(1,.89,.65)*pow(max(0.,dot(n,normalize(l+v))),30.)*vis*MP.y;
 c+=rim*mix(vec3(.19,.38,.49),gold,.5-.49*n.x)*.57;
 c+=gold*max(0.,dot(n,normalize(vec3(-1,.7,-.95))))*.46;
 float f=cloud(vec2(v.x*4.+t*.22,v.y*8.-t*.09));
 float mist=smoothstep(2.,12.,d)*(.14+.56*(1.-smoothstep(0.,4.,P.y))+.21*(1.-smoothstep(1.25,3.,t)));
 c=mix(c,fog_col,clamp(mist*(.16+1.5*f)+smoothstep(11.,37.,d)*.82,0.,.97));
 c+=gold*.072/(sun+.23)*smoothstep(1.,10.,d);
 }
 vec2 p=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(c*(1.05-.51*dot(p,p)),1);
}"""
small='test' in sys.argv
w=324 if small else 1080
h=w*16//9
S=m.StudioV2(w,h,(1,.73,.43),(.08,.25,.38),(.97,.71,.47))
def e(a,b):
 u=max(0,min(1,(t-a)/(b-a)))
 return u*u*(3-2*u)
def B(g,x,y,z,w,h,d,c,a=0,r=0,b=0,s=0):
 S.box(0,0,0,w,h,d,c,s,g@M(x,y,z,a=a,r=r,b=b),metal=.88 if c in [gold,bronze] else .07)
gold='ecad46'; bronze='a25b29'; hair='291922'; dark='160f1a'
def actor(g,G,capa=None,arma=True,mujer=False,alzar=None,giro=0):
 skin='bc6036' if G else 'ec9554'
 cape='942120' if G else '097879'
 cloth='38303a' if G else 'f8d197'
 cape=capa or cape
 lift=e(.12,.92) if alzar is None else alzar
 breath=.013*sin(t*4)
 lean=e(3.28,4.98) if G else 0
 body=g@M(0,.77,0,r=lean*.17+breath)
 for i in [-1,1]:
  x=i*.158
  B(g,x,.41,0,.246,.68,.25,skin)
  B(g,x,.24,0,.27,.34,.28,'542925')
  for y in [.13,.33,.41]:B(g,x,y,0,.28,.044,.294,bronze)
  B(g,x,.075,.045,.285,.15,.418,'341e20')
 B(body,0,.31,0,.657,.65,.38,cloth)
 for i in range(-3,4):
  B(body,i*.106,-.038,.011,.115,.345,.45,cloth,a=i*.03)
  B(body,i*.106,-.16,.24,.107,.028,.022,gold)
 B(body,0,.412,.21,.149,.78,.062,'683120',a=-.81)
 B(body,0,.12,0,.71,.137,.47,'4f2422')
 B(body,0,.12,.248,.145,.145,.05,gold,a=.785)
 B(body,0,.12,.28,.084,.084,.03,cape,a=.785)
 for j in range(-4,5):
  B(body,j*.094,.046,-.34,.113,1.17+.04*cos(j),.066,cape,r=.23+.088*sin(j*1.2+t*5),a=.038*j)
 B(body,0,.582,0,.74,.165,.49,cape,a=.065)
 B(body,0,.512,.17,.56,.092,.219,cape,a=-.13)
 for i in [-1,1]:
  arm=body@M(.425*i,.526,0,a=i*(.14+.045*sin(3*t+i)),r=-.14+.1*sin(t*3+i))
  B(arm,0,-.174,0,.248,.47,.277,skin)
  B(arm,0,0,0,.347,.206,.435,bronze,a=-i*.14)
  B(arm,0,-.064,0,.362,.048,.45,gold,a=-i*.14)
  for j in range(-1,2):B(arm,.093*j,.02,.22,.038,.038,.026,gold,s=1)
  fore=arm@M(0,-.353,0,r=-.35 if G or i==-1 or not arma else -1.22-.28*lift)
  B(fore,0,-.166,0,.226,.344,.235,'59302b')
  for y in [-.04,-.265]:B(fore,0,y,0,.24,.053,.25,gold)
  B(fore,0,-.398,0,.212,.208,.217,skin)
  for j in range(4):B(fore,-i*.047,-.47+j*.048,.089,.166,.046,.091,skin)
  B(fore,-i*.11,-.365,.056,.088,.102,.145,skin,r=.4)
  if 32.88<=t<35.8 and ((i==1 and capa=="a1271c") or (i==-1 and capa=="31485c")):
   espada=fore@M(0,-.396,0,r=1.53-1.18*e(34,34.73)+.27*e(34.8,35.63))
   B(espada,0,.71,0,.09,1.04,.05,"e6e6e6")
   B(espada,0,.192,0,.35,.07,.08,gold)
   B(espada,0,0,0,.076,.396,.078,"613323")
  if i==1 and not G and arma:
   pole=fore@M(0,-.399,0,r=1.53+.19*lift,a=-.1)
   B(pole,0,0,0,.047,2.66,.047,'603021')
   B(pole,0,1.23,0,.069,.17,.069,gold)
   B(pole,0,1.425,0,.146,.146,.063,'eecb93',a=.785)
   for k in range(6):B(pole,.065+k*.061,1.181+.035*sin(t*6-k),0,.07,.115-.011*k,.026,'b52316')
 B(body,0,.696,0,.344,.289,.31,skin)
 head=body@M(0,(1.027 if G else .948)+breath,0,r=(.16+.10*lean if G else .09-.42*lift),b=giro+(.12-.18*lean if G else -.25+.33*lift),a=.064*sin(4*t))
 if mujer:
  B(body,0,-.23,0,.72,.94,.49,"e9c58b")
  for side in [-1,1]:
   B(head,.368*side,-.047,-.018,.133,.79,.42,cape)
   B(head,.36*side,-.197,.177,.072,.51,.10,hair)
  B(head,0,.392,0,.86,.132,.692,cape)
 B(head,0,0,0,.667,.607,.557,skin)
 B(head,0,.118,-.092,.742,.586,.527,hair)
 B(head,0,.302,0,.735,.179,.64,hair)
 blink=1-.96*(e(.18,.24)-e(.24,.327))
 if G:blink=1
 for i in [-1,1]:
  B(head,i*.349,-.025,0,.105,.17,.133,skin)
  B(head,i*.367,-.02,.066,.05,.093,.019,'a34f33')
  B(head,i*.357,.104,.162,.079,.273,.157,hair)
  for j in range(4):
   B(head,i*(.05+j*.09),.314-.019*j,.282,.105,.185+.037*cos(j),.119,hair,a=.22*i)
  x=i*.146
  eh=(.092 if G else .129+.039*lift)*blink
  B(head,x,.011,.28,.173,eh+.017,.02,dark)
  B(head,x,.009,.292,.155,eh,.014,'fff5cc')
  y=-.004 if G else .013+.021*lift
  B(head,x-i*.016,y,.302,.094,eh*.91,.012,'6a2d15')
  B(head,x-i*.016,y+.004,.309,.069,eh*.77,.009,dark)
  B(head,x-i*.016-.016,y+.024,.316,.024,.024*blink,.009,(1.25,-1.14,1))
  B(head,x,(.091 if G else .12+.046*lift),.309,.224,.053,.062,dark,a=i*(.32 if G else -.27*lift+.11))
  for j in range(4):
   if not mujer:B(head,i*(.295-j*.056),-.142-.039*j,.228,.092,.222+.027*j if G else .144,.143,hair,a=i*.18)
  if G:
   for j in range(3):B(head,i*(.05+.085*j),-.318+.034*j,.269,.104,.205-.033*j,.154,hair,a=i*.09)
   B(head,i*.105,-.119,.338,.221,.073,.068,dark,a=-i*.25)
 B(head,0,-.055,.313,.078,.086,.079,skin)
 B(head,0,-.178,.286,.16,.028 if G else .026+.073*lift,.027,dark)
 B(head,0,-.157,.302,.135,.013,.012,'ffebc1')
 if not mujer:B(head,0,-.31,.266,.263,.102,.108,hair)
 B(head,0,.225,0,.78,.087,.69,bronze if G else cape)
 B(head,0,.254,0,.79,.019,.7,gold)
 B(head,0,.218,.36,.115,.115,.046,gold,a=.785)
 B(head,0,.218,.386,.063,.063,.02,cape,a=.785)
def frame(k):
 global t
 t=k/30
 S.clear()
 S.prog['t'].value=t
 rng=random.Random(44)
 u=rng.uniform
 S.box(0,0,0,108,108,108,(-1,0,0))
 B(I,0,-.15,0,50,.3,50,'a2694d')
 for i in [-1,1]:
  for j in range(16):
   x=i*u(5.8,12)
   B(I,x,0,u(-18,14),u(3,7),u(8,24),5,'784539',a=u(-.46,.46))
  for j in range(6):
   x=i*(3.78+j*.23); z=4-j*3.7
   for l in range(6-j%3):
    B(I,x,l+.5,z,1,.99,1,'d49255',b=.025*l)
   B(I,x,.26,z,1.5,.52,1.5,'b57747')
   B(I,x,6-j%3,z,1.38,.33,1.38,'d39866')
 for j in range(200):
  B(I,u(-6,6),0,u(-9,6),u(.06,.31),u(.04,.21),.2,'83513b',a=j)
 for j in range(450):
  B(I,u(-7,7)+t*.54,u(-1,11)+.3*sin(t*3+j)+t*.28,u(-6,4),.016,.025,.014,(1.49,-.87,.34),a=j+t)
 actor(M(-.55,0,3,b=pi+.09),False)
 if k>=33:
  actor(M(.33,.0,-3.22,s=3.85,b=.1),True)
 if k<33:
  S.cam((-.92+.34*t,1.61-.04*t,1.47+.18*t),(-.55,1.61+.115*t,3),1.52,-.074+.08*t)
 elif k<108:
  p=e(1.1,3.83)
  S.cam((.32-.64*p,.51+.64*p,6.12-.62*p),(0,1.96+3.34*p,-2),1.37+.16*p,.045-.08*p)
 else:
  p=e(3.55,5.2)
  S.cam((-1.06+.86*p,4.18+.78*p,3.64-1.13*p),(.31,6.83,-2.45),1.93,-.027)
 return S.draw(bloom=.26)
