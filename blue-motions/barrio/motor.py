import motor_v2 as m
from motor_v2 import M,I
import trimesh as tr
import numpy as np
from math import *
import random,sys
from PIL import Image
test='test' in sys.argv
W=360 if test else 1080
H=W*16//9
m.VERT_SHADER=m.VERT_SHADER.replace('P.x + 0.45 * P.y','P.x - 0.88 * P.y').replace('P.z - 0.40 * P.y','P.z - 0.54 * P.y').replace('/ 18.0','/ 21.0').replace('    light =','''    if(matp.z>4.5 && matp.z<5.5)P.x+=.063*sin(clockT*2.5+P.z*1.24+P.y*.9);
    light =''').replace('uniform mat4 vp;', 'uniform float clockT;uniform mat4 vp;')
m.FRAG_SHADER="""#version 330
in vec3 N,C,P,Q,MP,light;
uniform vec3 eye,sky_bot,sky_top,fog_col;
uniform bool shadow;
uniform float clockT;
uniform sampler2DShadow depth;
out vec4 o;
float hash(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),l=normalize(vec3(.88,1.,.54));
 float d=distance(eye,P),sun=length(v+l),k=MP.z;
 vec3 c;
 if(C.x<0.){
  vec2 p=v.xz/max(.12,-v.y)*1.65+clockT*.022;
  float f=noise(p)*.54+noise(2.5*p)*.31+noise(6.*p)*.15;
  c=mix(sky_bot,sky_top,smoothstep(-.15,.78,-v.y));
  c=mix(c,vec3(1.13,1.07,1.),smoothstep(.56,.69,f)*.84*smoothstep(.125,.28,-v.y));
  c+=vec3(1.,.86,.5)*.15/(sun+.03);
 }else if(C.y<0.)c=abs(C);
 else{
  float vis=1.,nl=max(dot(l,n),0.);
  vec3 uv=light*.5+.5;
  if(max(abs(light.x),abs(light.y))<.997){
   vis=0.;
   uv.z-=.00104+.00079*(1.-nl);
   for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)vis+=texture(depth,uv+vec3(vec2(x,y)*.00071,0.))/9.;
  }
  float g=hash(floor((P.xz+P.y)*274.))-.5;
  float rim=pow(1.-abs(dot(v,n)),3.);
  vec3 base=C;
  if(k==1. || k==2.)base*=.96+.09*noise(P.xz*2.7)+.13*g;
  if(k==3.)base*=.984+.041*sin(Q.x*225.)*cos(Q.y*280.);
  if(k==6.)base*=.91+.13*noise(vec2(P.z+P.x,P.y*16.))+.064*g;
  c=base*(vec3(.498,.58,.731)+.095*n.y+vis*(.142+nl*.585)*vec3(1.06,.934,.71));
  if(k==4.){vec3 r=reflect(-v,n);c=mix(c,mix(vec3(.11,.28,.333),vec3(.59,.86,1.),smoothstep(-.15,.61,r.y)),.42+rim*.39);}
  c+=vec3(1.,.85,.55)*pow(max(0.,dot(n,normalize(l+v))),42.)*vis*(1.-MP.x)*.54;
  c+=rim*mix(vec3(.096,.232,.34),vec3(.88,.44,.17),.5+.5*n.x)*.52;
  c*=.88+.12*smoothstep(.0,.52,P.y);
  if(k==2.)c*=1.-.44*exp(-.65*length((P.xz-vec2(5.66,16.-5.2*clockT))*vec2(1.4,.65)));
  if(k==1.)c*=.99-.59*exp(-2.10*length(vec2(P.x,P.z-1.8*(clockT-4.))));
  c=mix(c,fog_col,smoothstep(8.,64.,d)*.94);
 }
 vec2 p=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(c*(1.025-.327*dot(p,p)),1.);
}"""
class Studio(m.StudioV2):
 def __init__(self):
  super().__init__(W,H,(.76,.91,1.),(.032,.46,.91),(.749,.844,.927))
  self.objs.extend([[] for _ in range(10)])
  self.cache={}
  self.extra={}
  self.add('round',tr.creation.icosphere(subdivisions=1,radius=.5))
  self.add('tube',tr.creation.cylinder(radius=.5,height=1,sections=12))
  self.add('cube',tr.creation.box())
 def add(self,key,geo):
  self.cache[key]=len(self.meshes)
  verts=np.concatenate([geo.triangles.reshape(-1,3),geo.face_normals.repeat(3,axis=0)],axis=1)
  self.meshes.append(self._make_vao(verts.astype('f4')))
 def asset(self,key,geo,colors):
  self.cache[key]=len(self.meshes)
  verts=np.concatenate([geo.triangles.reshape(-1,3),geo.face_normals.repeat(3,axis=0),colors[geo.faces].reshape(-1,3)],axis=1)
  if not self.extra:
   self.extra=self.ctx.program(vertex_shader=m.VERT_SHADER.replace('in vec3 pos','in vec3 tint;in vec3 pos').replace('C = col;', 'C = col*tint;'),fragment_shader=m.FRAG_SHADER.replace('SIZE',f'{W}.,{H}.'))
  buf=self.ctx.buffer(reserve=88*100)
  self.meshes.append((buf,self.ctx.vertex_array(self.extra,[(self.ctx.buffer(verts.astype('f4').tobytes()),'3f 3f 3f','pos','nor','tint'),(buf,'16f 3f 3f /i','model','col','matp')])))
  self.objs.append([])
 def draw(self,t):
  for p in (self.prog,self.extra):
   p['clockT'].value=t
   if p!=self.prog:
    for key in ('vp','eye','sky_bot','sky_top','fog_col'):p[key].write(self.prog[key].read())
  for shadow,fb in [(True,self.shadow_fbo),(False,self.fbo)]:
   fb.use();fb.clear()
   if not shadow:self.shadow_tex.use(0)
   for p in (self.prog,self.extra):p['shadow'].value=shadow
   for (buf,vao),rows in zip(self.meshes,self.objs):
    if rows:
     if shadow:buf.write(np.asarray(rows,'f4').tobytes())
     vao.render(instances=len(rows))
  return Image.fromarray(np.frombuffer(self.color_tex.read(),np.uint8).reshape(H,W,3)[::-1])
S=Studio()
def B(x,y,z,w,h,d,c,g=I,a=0,r=0,b=0,k=0,shape='cube'):
 if a or b or r:g=g@M(x,y,z,a=a,b=b,r=r);x=y=z=0
 S.box(x,y,z,w,h,d,c,S.cache[shape] if shape else 0,g,tex=k)
cars={}
for car in ('taxi','suv','sedan'):
 src=tr.load('assets/'+car+'.glb')
 cars[car]=[]
 for key in src.graph.nodes_geometry:
  A,n=src.graph[key];geo=src.geometry[n]
  S.asset(car+key,geo,geo.visual.to_color().vertex_colors[:,:3]/255.)
  cars[car].append((A,car+key,key!='body'))
def auto(car,x,z,speed,dir=1):
 g=M(x,-.155,z,s=1.74,b=pi if dir==-1 else 0)
 for A,n,wheel in cars[car]:
  B(0,0,0,1,1,1,'ffffff',g@A@M(r=speed/.52 if wheel else 0),shape=n)
