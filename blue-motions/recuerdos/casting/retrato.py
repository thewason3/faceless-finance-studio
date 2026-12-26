import motor_v2 as m
from motor_v2 import I,M
from blue import blue_joven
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
S=m.StudioV2(1200,1600,(.43,.16,.51),(.028,.061,.19),(.19,.13,.39))
def shot(n):
 S.clear()
 B=S.box
 rng=random.Random(33)
 u=rng.uniform
 B(0,0,0,90,90,90,(-1,0,0))
 B(0,-.106,0,40,.2,40,'192345')
 cyan=(.056,-.81,1.68);rose=(1.44,-.135,.56)
 for i in [-1,1]:
  for k in range(12):
   x=i*u(2.8,5.9);z=-k*2.4-1.1
   B(x,4,z,2.03,13,2.21,'172045')
   B(x-i,4,z+.91,.06,15,.062,cyan if i==1 else rose)
   for j in range(27):
    B(x+u(-.83,.83),j*.36,z+1.12,.32,.15,.041,rng.choice([cyan,rose,'375081','303e67','65518c']))
  for j in range(2):B(i*(1.27+.19*j),.001,-5,.037,.01,23,cyan if i>0 else rose)
 for j in range(82):
  B(u(-5,5),u(.04,7),u(-14,-1),.039,.059,.045,rng.choice([cyan,rose,(1.2,-.61,.23)]),1)
 for j in range(4):B(0,.001,-1-j*1.5,8,.01,.023,'5262a8')
 if n==0:
  blue_joven(S,M(b=-.36),yaw=.52,look=.39,mood=.84,arms=(.32,-.08),elbows=(-.24,-.76),t=2.26,tilt=.037)
  S.cam((.21,2.03,6.18),(0,2.02,0),2.5)
  focus=5.9
 elif n==1:
  blue_joven(S,M(b=-.38),yaw=.68,look=.38,mood=.81,arms=(.12,-.23),elbows=(-.2,-.7),t=2.06,tilt=.028)
  S.cam((.18,3.12,3.14),(0,3.034,0),2.32,-.065)
  focus=2.8
 else:
  blue_joven(S,M(b=.58),yaw=-.89,look=-.64,mood=-.91,t=1.89,tilt=.105,sweat=True)
  S.cam((-.05,3.25,3.44),(0,3.06,0),2.47,.043)
  focus=3.1
 return S.draw(focus,1,.31)
a,b,c=[shot(i) for i in range(3)]
im=Image.new('RGB',(1809,1600),'#0b1127')
im.paste(a);im.paste(b.resize((597,796)),(1212,0));im.paste(c.resize((597,796)),(1212,804))
im.save('Blue.jpg',quality=96)
im.resize((790,699)).save('/tmp/bluevista.jpg',quality=94)
