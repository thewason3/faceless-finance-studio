from math import *
from functools import lru_cache
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import motor_v2 as m
from umbral import walk, opening
from motor_v2 import M, I, sat

check = "check" in sys.argv
W = 360 if check else 1080
H = W * 16 // 9
# Iluminación de dos colores y sombra direccional. El cielo se dibuja al final.
m.FRAG_SHADER = """#version 330
uniform bool shadow;
uniform vec3 leftFoot,rightFoot;
uniform vec3 sky_bot,sky_top,fog_col,eye;
uniform sampler2DShadow depth;
in vec3 N,C,P,Q,MP,light;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),rgb;
 if(C.x<0.){
  rgb=mix(sky_bot,sky_top,smoothstep(-.31,.78,-v.y));
  float sun=length(v+normalize(vec3(-.25,.21,-1.)));
  rgb+=vec3(1.,.59,.18)*(.34*exp(-5.*sun)+.96*(1.-smoothstep(.064,.069,sun)));
 }else if(C.g<0.)rgb=abs(C)*1.14;
 else{
  vec3 uv=light*.5+.5;
  float d=distance(eye,P);
  float nl=max(dot(n,normalize(vec3(-.45,1.,.4))),0.);
  float vis=1.;
  if(max(abs(light.x),abs(light.y))<.995 && nl>0. && light.z>-.99)
    vis=texture(depth,uv-vec3(.0,.0,.00115));
  rgb=C*(vec3(.52,.57,.71)+n.y*.117+nl*vis*vec3(.58,.435,.27)+.12*max(0.,dot(n,vec3(.41,.17,.86))));
  float rim=1.-abs(dot(n,v));rim*=rim;
  rgb+=.49*rim*rim*mix(vec3(.13,.39,.66),vec3(.91,.47,.15),.5-.5*n.x);
  rgb+=vec3(.92,.71,.53)*vis*(1.-MP.x)*pow(max(0.,dot(n,normalize(v+vec3(-.42,.84,.34)))),24.)*.37;
  if(MP.z>2.5 && MP.z<3.5)rgb*=.985+.026*sin(140.*Q.x)*cos(153.*Q.y);
  if(C.r>.98 && C.g>.74 && C.g<.78 && n.y>.95){
    float grain=fract(sin(dot(floor(P.xz*56.),vec2(12.981,78.233)))*45471.2);
    rgb=vec3(.94,.68,.41)*(.945+.057*grain+.026*sin(P.x*3.+sin(P.z*4.)))*(.66+.34*vis);
  }
  if(MP.z==1.)rgb*=1.-.19*smoothstep(.47,.496,max(abs(fract(P.x*.65)-.5),abs(fract(P.z*.65)-.5)));
  if(P.y<.055 && n.y>.9){
   vec3 d1=P-leftFoot,d2=P-rightFoot;
   float ds=min(dot(d1,d1),dot(d2,d2));
   rgb*=1.-.42*exp(-ds*39.)-.15*exp(-ds*5.5);
  }
  rgb=mix(rgb,fog_col,.59*smoothstep(9.,96.,d));
  rgb = min(rgb,vec3(.78))+.22*(1.-exp(-max(rgb-.78,vec3(0.))/.22));
 }
 vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(rgb*(1.04-.46*dot(a,a)),1.);
}"""
sphere = m._sphere_mesh
m._sphere_mesh = lambda *_: sphere(10, 7)


class Set(m.StudioV2):
    def box(self, *a, **kw):
        if a[3:6] == (1.06, 1.04, 1.02):
            self.head = kw["g"]
        if a[3:6] == (0.25, 0.17, 0.18):
            self.hands.append(kw["g"])
        super().box(*a, **kw)

    def frame(self):
        for fbo, sh in ((self.shadow_fbo, True), (self.fbo, False)):
            fbo.use()
            fbo.clear()
            self.prog["shadow"].value = sh
            if not sh:
                self.shadow_tex.use(0)
            for (buf, vao), arr in zip(self.meshes, self.objs):
                if len(arr) == 0:
                    continue
                if sh:
                    buf.write(np.asarray(arr, "f4").tobytes())
                vao.render(instances=len(arr))
            skin(sh)
        return (
            np.frombuffer(self.color_tex.read(), np.uint8).reshape(H, W, 3)[::-1].copy()
        )


m.VERT_SHADER=m.VERT_SHADER.replace("uniform mat4 vp;", "uniform mat4 vp; uniform float origin;").replace("P.x + 0.45","P.x-origin + 0.45")
s = Set(W, H)
B = s.box
cam = s.cam
warm = (1.35, -0.88, 0.39)
aqua = (0.32, -1.0, 1.25)
navy = "172248"
cream = "fff2cf"
wood = "873e24"


def E(a, b, t):
    v = sat((t - a) / (b - a))
    return v * v * (3 - 2 * v)


def line(a, b, w, k, g=I):
    u = np.array(a)
    v = np.array(b)
    x, y, z = v - u
    B(
        0,
        0,
        0,
        w,
        np.linalg.norm(v - u) + 0.01,
        w,
        k,
        g=g @ M(*((u + v) / 2), a=atan2(-x, y)) @ M(r=atan2(z, hypot(x, y))),
    )
verts = []
for axis in range(3):
    for sign in (-1, 1):
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)]:
            verts.append(
                [
                    *np.roll([sign * 0.5, a * 0.5, b * 0.5], axis),
                    *np.roll([sign, 0, 0], axis),
                ]
            )
s.meshes.append(s._make_vao(np.array(verts, "f4")))
s.far = 220


def q(*args, **kw):
    B(*args, s=2, **kw)


def palm(x, z, k):
    f = M(x, 0, z, k, a=0.13 * sin(x))
    B(0, 5, 0, 0.59, 10, 0.59, "a85925", g=f)
    for j in range(8):
        r = f @ M(0, 10, 0, b=j * pi / 4)
        B(0, 0.39, 1.64, 1.41, 0.23, 3.48, "168b59", g=r @ M(r=-0.24))
        B(0, 0.43, 4.35, 1.05, 0.24, 2.56, "60c843", g=r @ M(0, 1.89, 0, r=0.54))
    for j in [-1, 1]:
        B(j * 0.44, 9.75, 0.36, 0.8, 0.86, 0.79, "794029", 1, f)


from pathlib import Path
def read(x):return Path('cache',x).read_bytes()
bones=np.load('cache/bones.npy')
ctx=s.ctx
prog=ctx.program(vertex_shader="""#version 330
uniform mat4 vp,model;uniform float origin;
uniform sampler2D joints;
uniform bool shadow;
in vec3 pos,nor;in vec2 uv;in vec4 col,ids,wei;
out vec2 U;out vec4 K;out vec3 N,P,light;
mat4 bone(float n){int i=int(n);return mat4(texelFetch(joints,ivec2(0,i),0),texelFetch(joints,ivec2(1,i),0),texelFetch(joints,ivec2(2,i),0),texelFetch(joints,ivec2(3,i),0));}
void main(){
 mat4 A=model*(wei.x*bone(ids.x)+wei.y*bone(ids.y)+wei.z*bone(ids.z)+wei.w*bone(ids.w));
 P=(A*vec4(pos,1)).xyz;
 N=mat3(A)*nor;U=uv;K=col;
 light=vec3((P.x-origin+.45*P.y)/18.,(P.z-.40*P.y)/18.,-P.y/30.);
 gl_Position=shadow?vec4(light,1):vp*vec4(P,1);
 if(col.a>1.5)gl_Position.z-=.00048;
}""",fragment_shader="""#version 330
in vec3 N,P,light;in vec4 K;in vec2 U;
uniform vec3 eye;uniform sampler2D atlas,face;uniform bool shadow;uniform sampler2DShadow depth;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 if(K.a>1.5){o=texture(face,U);if(o.a<.48)discard;return;}
 vec3 n=normalize(N),v=normalize(eye-P),c=K.a>.5?texture(atlas,U).rgb:K.rgb;
 float r=max(0.,dot(v,n)),sun=dot(n,normalize(vec3(-.45,1,.4)));
 float vis=texture(depth,light*.5+.5-vec3(0,0,.00135));
 vec3 rgb=c*(vec3(.66,.70,.84)+.07*n.y+vec3(.47,.32,.17)*vis*smoothstep(-.18,.84,sun)+.156*max(0.,dot(n,v)));
 rgb+=.56*pow(1.-r,3.)*mix(vec3(.05,.51,.91),vec3(1,.65,.22),.5-.5*n.x);
 rgb=min(rgb,vec3(.84))+.16*(1.-exp(-max(rgb-.84,vec3(0.))/.16));
 rgb=mix(vec3(.062,.062,.161),rgb,smoothstep(.063,.16,r));
 o=vec4(rgb,1);
}""")
vao=ctx.vertex_array(prog,[(ctx.buffer(read('vert')),'3f 3f 2f 4f 4f 4f','pos','nor','uv','col','ids','wei')],ctx.buffer(read('idx')))
atlas=Image.open('cache/body.png').convert('RGB')
tex=ctx.texture(atlas.size,3,atlas.tobytes());tex.build_mipmaps()
face=ctx.texture((256,256),4)
joints=ctx.texture((4,len(read('0'))//64),4,dtype='f4')
for i,name in enumerate(['depth','atlas','face','joints']):prog[name].value=i
def skin(sh):
 if G is None:return
 prog['shadow'].value=sh
 if sh:
  prog['vp'].write(s.prog['vp'].read());prog['eye'].value=s.prog['eye'].value
  prog['model'].write(G.T.astype('f4').tobytes())
  joints.write(read(str(N)));face.write(Image.open(f'cache/{N}.png').convert('RGBA').tobytes())
  joints.use(3);tex.use(1);face.use(2)
 vao.render()
def blue(x,z=0,angle=pi/2,h=0,lean=0,roll=0):
 global G
 G=M(x,h,z,b=-angle)@M(0,.8,0,r=lean,a=roll)@M(0,-.8,0)
 return [(G@[*a,1])[:3] for a in bones[N]]
def begin(n):
 global N,t,G
 N=n;t=N/24;G=None;s.clear();s.objs.append([])
 s.set_sky((.99,.91,.78),(.17,.64,.99),(.83,.87,1))
 q(0,0,0,183,183,183,(-1.,1.,1.))
def ball(x,y,z,a,b,c,col,g=I):B(x,y,z,a,b,c,col,1,g)
import json,random
from scipy.interpolate import PchipInterpolator
motion=json.load(open('motion.json'))
red='ed4243';sun='ffb533';sky='27bddd';teal='008887';leaf='50ae59';ink='19253a';white='fff9ec';brown='924031';pink='fe6a88'
# Smooth camera. Position of subject, height, depth, distance, elevation, yaw, lens
path=np.array([
[0,-12,1,-3,42,1.07,-.32,1.62],[.49,-12,1,-1,19,.86,-.25,1.57],[1.05,-13,.95,0,5.1,.42,-.19,1.72],[1.63,-13,1.19,0,2.13,.12,-.11,1.87],[2.24,-12.94,1.35,0,1.62,.03,.025,2],
[2.59,-11,1.39,0,4.12,.27,.17,1.74],[2.92,-9.35,1.03,0,3.44,.33,.21,1.72],[3.57,-9,1,0,2.54,.17,.12,1.86],[4,-7,1.28,0,4.31,.31,-.01,1.75],[4.41,-5.29,1.18,0,3.19,.19,-.13,1.76],[5.12,-5,1.19,.23,2.03,.08,-.18,1.9],[5.59,-3,1.15,0,4.34,.25,-.19,1.77],[6,-1.21,1,.16,3.5,.29,-.12,1.76],[6.83,-.86,1.03,.1,2.66,.18,.14,1.81],
[7.25,.6,1.02,0,4.1,.34,.24,1.71],[7.69,2.08,.53,0,2.34,.23,.22,1.72],[8.66,3.58,.41,.17,2.23,.13,.14,1.78],[9.48,3.94,.46,.12,2.14,.29,.13,1.79],[9.81,4.34,1.06,-.51,4.6,.31,.1,1.56],[10.49,7.51,1.14,-1.43,3.58,.11,.06,1.74],
[11.18,7.69,1,-1.21,3.11,.09,.16,1.84],[11.96,8.1,1.25,-.24,2.21,.052,.43,1.94],[12.61,9,1.24,0,2.57,.1,.62,1.87],[13.56,10.13,.97,0,3.69,.22,.74,1.85],[14.63,11.42,1.28,0,1.86,.05,.54,1.92],[15.8,12.79,1.06,0,3.53,.12,.43,1.8],[16.65,13.52,1.18,0,2.5,.01,.1,1.93],[17.5,13.52,1.33,0,1.79,.035,-.13,2.03],
[18.42,13.84,1.07,.19,3.32,.24,-.38,1.86],[19.37,14.77,1.06,.22,3.11,.15,.05,1.93],[19.92,15.57,.85,.29,3.56,.28,-.18,1.88],[20.84,16.61,1.02,0,3.19,.21,.18,1.72],[21.76,16.61,1.24,.12,2.16,.15,.3,1.87],[22.98,16.59,1.32,0,1.73,.08,.27,2],
[23.96,17.69,1.11,0,3.76,.24,.21,1.71],[24.98,18.91,1.16,.05,2.88,.13,.05,1.87],[25.76,19.75,1.32,.02,2.41,.05,-.23,1.8],[26.92,19.87,1.36,.16,2.98,.12,-.19,1.89],[28.45,19.79,1.36,0,1.87,.01,-.05,1.99],[30.5,19.77,1.31,0,1.61,.05,.18,2.03],
[31.68,20.46,1.02,0,3.32,.18,.46,1.87],[33.17,22.24,1.27,0,2.35,.09,.62,1.98],[34.21,23.04,1.38,0,1.75,.015,.2,2.04],[35.3,23.04,1.42,0,1.48,.0,0,1.93],[35.9,23.04,1.27,-.47,2.18,.63,0,1.89],[36.55,23.04,.79,-.85,4.32,1.44,0,1.9],[37.54,23.04,.84,-1.01,3.17,1.49,0,1.83],[38.57,23.04,.93,-1.26,2.52,1.45,.15,1.89],[39.6,23.04,.97,-1.45,1.64,1.42,.19,2.02],[40.55,23.04,.94,-1.44,1.52,1.4,.2,2.05]])
camera=PchipInterpolator(path[:,0],path[:,1:])
def lobby():
 # Recessed entrance with two independent glass sliders and clear passage.
 q(7,3.86,-3.68,3.98,2.55,3.38,'fea858')
 q(7,1.28,-4.93,3.96,2.56,.15,'784854')
 q(7,-.05,-3.02,4,.1,3.45,'b48a74',tex=1)
 for a in [5.08,8.92]:
  q(a,1.3,-3.24,.16,2.6,3.36,'a85637')
 for a,wid in [(5.94,1.88),(8.716,.546)]:
  q(a,1.29,-1.74,wid,2.58,.31,'ca5937')
  for i in range(11):q(a,i*.226,-1.569,wid,.021,.017,'f8aa61')
 q(7,2.66,-1.64,3.97,.48,.49,teal)
 q(7,2.47,-1.32,4.07,.114,.89,'173954')
 q(7,2.412,-1.13,3.79,.026,.18,warm)
 q(7.66,2.32,-1.54,1.92,.165,.26,cream)
 for d in [-1,1]:
  q(7.66+d*.858,1.14,-1.54,.149,2.28,.21,cream)
  q(7.66+d*.708,1.19,-3.69,.038,1.94,.038,warm)
  q(7.66+d*.673,1.23,-1.55,.048,2.29,.059,navy)
 q(7.66,.014,-1.39,1.59,.028,.61,teal)
 for i in range(8):q(7.01+.18*i,.029,-1.29,.045,.01,.32,'45aea1')
 q(5.97,1.37,-1.553,1.29,1.64,.156,cream)
 q(5.97,1.37,-1.454,1.12,1.43,.077,'28476a')
 for i in range(3):q(5.56+.408*i,1.37,-1.403,.039,1.435,.069,cream)
 q(5.97,1.26,-1.39,1.16,.045,.052,cream)
 for i in range(7):ball(5.37+.192*i,.63,-1.265,.31,.33,.309,leaf if i%2 else pink)
 B(5.94,.429,-1.27,1.44,.24,.34,wood)
 q(7.62,1.48,-4.79,.92,.88,.11,sun)
 q(7.62,1.48,-4.72,.75,.71,.06,teal)
 ball(7.62,1.48,-4.67,.41,.41,.033,warm)
def doors():
 slide=opening(t)
 for d in [-1,1]:
  a=7.66+d*(.386+slide)
  q(a,1.13,-1.457,.767,2.26,.056,'165366')
  q(a,1.46,-1.423,.643,1.417,.025,'5396a5')
  q(a,1.828,-1.402,.645,.571,.014,'75bac0')
  q(a,.455,-1.417,.631,.452,.021,'267280')
  q(a-d*.315,1.12,-1.361,.048,.473,.072,sun)
  q(a,1.48,-1.394,.67,.058,.042,cream)

def road():
 lobby()
 rng=random.Random(128);pick=rng.choice
 q(0,-.27,-8,170,.22,160,'79b969')
 q(0,-.159,4.63,135,.19,5,'536075')
 q(0,-.12,0,130,.24,4.54,'e6c4a4',tex=1)
 for j in range(-30,39):
  q(j,.011,2.22,.99,.08,.21,cream);q(j*2,-.052,4.6,.87,.012,.065,sun)
  if j%6==0:
   for i in range(8):q(j,-.05,2.71+i*.52,1.63,.012,.24,cream)
 for j in range(-8,11):
  for k in range(1,6):
   x=j*5.3+2*k%4;z=-6-k*5.3
   if 0<x<8 and k<4:continue
   h=pick([3,4,5.1,6.5])
   q(x,h*.5,z,4.34,h,4,pick(['ed9981','ffc34a','79a4db','ffe1a8','ec7883']))
   for d in (-1,1):
    q(0,0,0,2.64,.29,4.66,pick([brown,'cc4935','b64836']),g=M(x+d*1.18,h+.39,z,a=-d*.4))
    for i in range(int(h/1.66)):q(x+d*.91,i*1.5+.96,z+2.01,1.12,.95,.07,'375777')
 for j in range(-13,17):
  x=j*2.95;z=-6.4-rng.random()
  q(x,1,z,.29,2.4,.3,wood)
  for i in range(3):ball(x+sin(i*4),2.7+i*.53,z,2.58,2.67,2.43,pick([leaf,'2c8349','90c644']))
  if j%2==0:ball(x,1,-28,19,18,15,'659f95')
 for j in range(-5,12):
  x=-13+j*4
  if j in [4,5,9]:continue
  c=pick([teal,'d84645','e79a29','5877b4','a6567b'])
  if j in [1,7]:c='df753a'
  q(x,2.5,-3.66,3.98,5,3.36,pick(['ffb064','ffdb9e','95c2cf','ffa58c']))
  q(x,5,-3.6,4.06,.19,3.69,c)
  for d in (-1,1):
   q(x+d*.92,3.98,-1.92,1.39,1.42,.15,cream)
   q(x+d*.92,3.98,-1.82,1.21,1.25,.08,'406181')
   q(x+d*.92,3.98,-1.75,.08,1.25,.07,white)
   q(x+d*.92,3.44,-1.68,1.65,.19,.39,c)
   for l in range(6):ball(x+d*.92+.23*l-.6,3.64,-1.55,.34,.29,.35,pick([leaf,'ff5257','fcab38','299558']))
  q(x,1.23,-1.96,3.77,2.52,.15,'314662')
  for i in range(5):
   q(x-1.43+i*.71,1.39,-1.84,.64,1.84,.08,'4c8397')
   q(x-1.43+i*.71,1.96,-1.78,.64,.63,.053,'88b7bd')
   q(x-1.43+i*.71,2.18,-1.67,.45,.07,.13,warm)
  q(x,2.8,-1.83,3.86,.79,.32,c)
  for i in range(12):
   a=x-1.83+i*.332;co=c if i%2 else cream
   q(0,0,0,.334,.092,1.08,co,g=M(a,2.41,-1.35,r=.26))
   B(a,2.21,-.83,.331,.24,.081,co)
  q(x-1.91,1.15,-1.76,.15,2.3,.31,wood)
  for d in (-1,1):
   a=x+1.79*d;B(a,.3,-1.32,.36,.59,.36,wood)
   for i in range(3):ball(a+sin(3*i)*.15,.74,-1.32,.35,.68,.33,pick(['94cf4c','1ca37a','2c8644']))
 for x in [-14.6,-7,-3,5.27,9.24,11.5,17.65,21.38,25.3]:
  q(x,1.81,-.91,.097,3.61,.1,ink);B(x,3.42,-.91,.35,.52,.33,warm);q(x,3.71,-.91,.46,.12,.46,ink)
 for x in [-11,-7,0,5.14,11,18,21]:
  q(x,1.3,-2,.26,2.62,.22,wood)
  for i in range(5):ball(x+sin(i*5)*.71,3.03+.6*cos(i*3),-1.62+cos(i*5)*.61,1.47,1.45,1.36,pick([leaf,'84c836','218353']))
 for i in range(27):
  x=i*.67-14
  q(0,0,0,.69,.024,.021,ink,g=M(x,4.46+.38*cos(i*.45),-.38,a=-.24*sin(i*.45)))
  ball(x,4.27+.38*cos(i*.45),-.38,.26,.35,.26,pick([red,sun,sky,cream]))
def worker(x,k,z=0):
 g=M(x,0,z,b=.14*sin(5*t),r=.07+.08*sin(t*6))
 col=[sun,pink,teal,sky][k];skin=['d58f5e','ffbd89','f8b080','bc7751'][k];hair=['432535','7c342b','432333','201d37'][k]
 for d in [-1,1]:
  ball(d*.117,.406,0,.21,.78,.25,navy,g);B(d*.12,.073,.072,.214,.145,.36,ink,g=g)
 ball(0,.978,0,.57,.81,.415,col,g);B(0,.966,.183,.38,.56,.091,cream if k==1 else navy,g=g)
 for d in [-1,1]:
  B(.148*d,1.21,.171,.057,.31,.087,cream if k==1 else navy,g=g)
  ball(d*.157,1.115,.236,.045,.045,.028,sun,g)
 h=g@M(0,1.52,.04,a=.08*sin(4*t))
 ball(0,0,0,.56,.579,.52,skin,h);ball(0,.105,-.065,.595,.526,.504,hair,h)
 for d in [-1,1]:
  ball(.257*d,0,0,.09,.135,.126,skin,h)
  ball(.097*d,-.019,.246,.064,.108 if sin(6*t)<.97 else .014,.037,ink,h)
  ball(.107*d,.002,.265,.018,.025,.011,white,h)
  B(d*.1,.067,.245,.103,.023,.022,hair,g=h)
  if k==1:ball(.26*d,-.04,-.07,.162,.52,.28,hair,h)
  if k==0:ball(.054*d,-.122,.218,.126,.072,.066,hair,h)
 ball(0,-.144,.207,.11,.037,.041,ink,h)
 ball(0,.21,0,.644,.362,.612,[sun,white,teal,navy][k],h)
 B(0,.144,.217,.69,.057,.43,[sun,white,teal,navy][k],g=h)
 if k==1:
  for i in range(3):ball(.17*(i-1),.32,.02,.28,.31,.37,white,h)
 for d in [-1,1]:
  lift=.18+.19*cos(t*6+d) if k==0 else .087*sin(t*5+d)
  hand=(d*(.18+.13*sin(t*5) if k==2 else .194),1.02+lift,.46)
  elbow=(d*.345,.94+lift*.3,.179)
  for a,b,c in [((d*.226,1.24,.028),elbow,col),(elbow,hand,skin)]:
   v=np.subtract(b,a);X,Y,Z=v
   ball(0,0,0,.157,np.linalg.norm(v)+.113,.156,c,g@M(*np.mean([a,b],axis=0),a=atan2(-X,Y))@M(r=atan2(Z,hypot(X,Y))))
  ball(*hand,.167,.159,.153,skin,g)
 if k==0:
  B(0,1.143+.131*cos(t*6),.54,.45,.202,.238,'d55129',g=g)
  for j in range(4):
   for i in range(4-j//2):q(x-1.08+i*.56+j%2*.24,.12+j*.226,.76,.541,.212,.28,'ce5439' if i%2 else 'ec7950')
  for d in [-1,1]:q(x+d*1.42,1.64,-.65,.095,3.28,.095,navy)
  for i in range(5):q(x,2.4+i*.17,-.66,2.93,.083,.2,wood)
 if k in [1,2]:
  B(x,.406,.81,2.92,.825,.64,wood);B(x,.851,.81,3.08,.112,.71,cream)
  for i in range(7):q(x-1.32+i*.44,.39,1.134,.39,.68,.025,'c78343')
  if k==1:
   for i in range(5):
    X=x-1.21+i*.6;ball(X,1,.79,.557,.241,.491,'ed9930')
    for j in [-1,0,1]:ball(X+.12*j,1.105,.79,.053,.033,.21,cream)
   B(0,1.054,.51,.72,.041,.41,navy,g=g);ball(0,1.154,.51,.6,.183,.3,sun,g)
  else:
   B(x+.92,1.14,.88,.57,.51,.29,navy);q(x+.92,1.16,1.031,.51,.33,.02,aqua)
   for j in range(4):B(x-1.36+((t*.79+j*.56)%1.92),1.071,.835,.22,.319,.224,[red,sun,sky,leaf][j])
   B(0,1.084,.54,.36,.271,.29,sun,g=g)
def airport():
 q(3,.01,-6,5.3,.03,12,'96a3ac')
 for i in range(6):q(3,.04,-2-i*1.2,.125,.02,.72,cream)
 q(1.44,1.56,-1.86,.48,3.14,.53,navy);q(4.67,1.56,-1.86,.48,3.14,.53,navy)
 B(3,2.95,-1.84,3.74,.65,.58,'1755a4')
 for i in range(4):B(1.15,.15,-.64-i*1.1,.61,.31,.71,sky)
 plane=M(3.6+4*(t-10.06),1.56+1.49*(t-10),-7,1.17,a=.21)
 ball(0,0,0,5.7,.81,.81,white,plane);B(0,0,0,1.04,.13,5.22,white,g=plane)
 B(-2.17,.49,0,.71,1.11,.155,red,g=plane);B(0,-.043,.39,4.04,.083,.034,red,g=plane)
 for i in range(9):ball(-1.42+i*.39,.084,.392,.144,.13,.043,navy,plane)
 for d in [-1,1]:ball(.19,-.28,d*1.43,1.27,.49,.51,navy,plane)
 X=1.16+2.28*E(7,9.07,t);sniff=E(8.17,8.88,t)-E(9.49,9.93,t)
 g=M(X,.017*sin(t*18),.1,b=.05+.28*E(9.37,9.94,t))
 ball(0,.37,0,.82,.41,.396,'bc6327',g);B(0,.44,0,.517,.34,.41,navy,g=g)
 B(0,.46,.211,.37,.09,.026,sun,g=g)
 for d in [-1,1]:
  for h in [-1,1]:
   foot=g@M(.246*d,.34,.12*h,a=d*h*.57*sin(18*t)*(1-E(8.66,9,t)))
   ball(0,-.119,0,.115,.35,.127,brown,foot);ball(.023,-.274,0,.17,.115,.149,cream,foot)
 ball(0,.19,0,.087,.51,.096,brown,g@M(-.325,.386,0,a=.86+.41*sin(16*t)))
 h=g@M(.36,.58-.22*sniff+.028*sin(18*t),0,a=-.63*sniff+.13*sin(10*t))
 ball(0,0,0,.416,.427,.443,'d28239',h)
 for d in [-1,1]:
  ball(-.054,.105,.18*d,.203,.36,.118,brown,h);ball(.136,.055,.151*d,.071,.083,.067,ink,h)
 ball(.173,-.062,0,.282,.186,.266,cream,h);ball(.313,-.035,0,.087,.101,.133,ink,h)
 B(4.4,.321,.16,.7,.64,.49,red);B(4.4,.67,.16,.29,.085,.11,navy)
 for d in [-1,1]:q(4.4+d*.217,.327,.16,.063,.66,.506,navy)
 if 9.12<t<10.8:
  for i in range(3):
   q(0,0,0,.054,.24+.07*sin(23*t),.045,sun,g=M(4.41+(i-1)*.24,1.013,.21,a=(1-i)*.54))
def bed():
 x=23.02
 B(x,.245,-.97,1.97,.36,2.37,navy);B(x,.529,-.97,1.91,.32,2.33,white)
 B(x,.49,-.97,1.937,.095,2.35,teal)
 for i in range(6):
  for j in range(8):B(x+.303*(i-2.5),.684,-.97+.279*(j-3.5),.319,.075,.299,'d5efff')
 B(x,.74,-2.21,2.14,1.14,.155,teal);B(x,.749,-1.57,1.23,.195,.768,'8cbcdf')
 B(x+1.32,.396,-1.6,.57,.8,.67,wood);ball(x+1.32,1.085,-1.57,.43,.44,.234,red)
 for j in [-1,1]:ball(x+1.32+.127*j,1.315,-1.57,.185,.119,.132,sun)
 ball(x+1.32,1.093,-1.454,.362,.37,.068,cream)
def effects():
 x,w,_=motion[N];fall=E(35.41,36.35,t);bounce=sin((t-36.35)*17)*exp(-5*(t-36.35))*.136 if t>36.35 else 0
 if t<3 or t>9.87:
  global G
  a=.98*w+.39*E(2.12,2.89,t)
  if t>4:a=.73*w-.79*(E(17.7,18.41,t)-E(19.7,20.49,t))
  zexit=0
  if 9.87<t<12.5:
   x,zexit,a=walk(t)
  G=M(x,.017+fall*.979+bounce,zexit+.28*(E(33.29,34.2,t)-fall),r=-pi/2*fall,b=-a)
  head,l,h,fl,fr=[(G@[*v,1])[:3] for v in bones[N]]
  if 18.04<t<20.23:
   u=E(19.52,20.14,t);f=M(*l,s=max(.001,E(18.04,18.37,t)-E(19.98,20.23,t)))@M(0,.074-u*.81,0,a=-u*1.4)
   B(0,0,0,.72,.044,.51,ink,g=f)
   for i in [-1,1]:
    v=f@M(i*.149,.15+u*(1-u)*1.3,0,a=u*i)
    B(0,0,0,.154,.27,.175,red if i<0 else sky,g=v);B(0,.137,0,.172,.04,.187,cream,g=v)
    B(.02,.215,0,.018,.167,.018,white,g=v)
  if 20.38<t<23.26:
   u=E(22.44,22.98,t);f=M(*((h+l)*.5),s=max(.001,E(20.38,20.68,t)-E(23,23.26,t)))@M(.56*u,.04,.043,a=-.48*u)
   for i in range(3):
    B(0,.116*i,0,.49,.11,.249,'c15332' if i%2 else 'eb743c',g=f)
    for d in [-1,1]:B(.135*d,.116*i,.126,.083,.083,.009,brown,g=f)
   hat=M(*head)@M(0,1.35*(1-E(20.38,20.76,t)+E(22.9,23.26,t)),0)@M(0,.27,.046)
   ball(0,0,0,.61,.243,.591,sun,hat);B(0,-.052,.064,.636,.049,.591,sun,g=hat)
 if 22<t<33:
  # Cámara de estudio colocada a un lado del recorrido
  x=19.09
  for j in [-1,0,1]:line((x,1,.84),(x+.295*j,0,.85+.25*(1-abs(j))),.039,ink)
  B(x,1.11,.84,.25,.48,.046,ink);q(x,1.12,.87,.202,.414,.012,sky)
  for i in range(24):ball(x+.36*cos(i*pi/12),1.13+.31*sin(i*pi/12),.835,.106,.106,.074,warm)
 if t>35.03:
  sizes=list(map(len,s.objs));bed()
  lift=1.44*(1-E(35.03,35.72,t))
  for group,start in zip(s.objs,sizes):
   for j in range(start,len(group)):
    v=list(group[j]);v[13]-=lift;group[j]=tuple(v)
 if t>36.67:
  u=E(36.67,37.44,t);st=list(map(len,s.objs))
  B(23.02,1.11,-.66+.78*(1-u),1.87,.397,1.4,'24a5bb')
  for j in range(6):B(23.02+.303*(j-2.5),1.214,-.66+.78*(1-u),.31,.21,1.36,'29bfc1')
  B(23.02,1.285,-1.15+.78*(1-u),1.89,.13,.205,cream)
  for group,start in zip(s.objs,st):
   for j in range(start,len(group)):
    v=list(group[j]);v[13]-=1.53*(1-E(36.67,36.96,t));group[j]=tuple(v)
def detail():
 rng=random.Random(16)
 for j in range(-5,9):
  x=j*4-12
  q(x,-.01,8.53,4,.14,3.23,'a8cc81')
  q(x,-.04,10.8,4,.18,1.31,'dfcfac')
  q(x,1.8,14.15,3.74,3.74,4.18,rng.choice(['ec865d','9ddcda','fff4af']))
  q(x,3.75,14.15,4,.18,4.38,red)
  for d in [-1,1]:
   q(x+d*.95,1.99,12.01,1.01,1.18,.08,navy)
   q(x+d*.95,1.99,11.94,.065,1.22,.08,cream)
  q(x,.05,7.33,4,.18,.23,cream)
  ball(x,.89,8.64,2.37,2.59,2.08,leaf)
  q(x,1.8,8.64,.26,3.56,.26,brown)
  ball(x,3.46,8.64,2.11,2.06,2.21,'328856')
 for x in [-18,-10.75,-6,1,7]:
  g=M(x,0,5.85,b=pi/2)
  B(0,.49,0,1.61,.59,3.42,rng.choice([red,sun,teal,sky]),g=g)
  B(0,.926,0,1.44,.594,1.95,navy,g=g);B(0,1.24,0,1.53,.141,2,white,g=g)
  for d in [-1,1]:
   for a in [-1,1]:ball(d*.736,.3,a*1.078,.263,.596,.59,ink,g);ball(d*.831,.31,a*1.078,.121,.349,.349,white,g)
   B(d*.55,.55,1.712,.32,.14,.048,warm,g=g)
 for x in [-13,-9,-5,-1,11,15,19,23]:
  for i in range(4):
   for d in [-1,1]:
    a=x+1.5*d
    q(a,.24+i*.364,-1.67,.48,.056,.23,wood)
    for j in [-1,1]:q(a+j*.099,.398+i*.364,-1.64,.15,.26,.134,rng.choice([red,sun,cream,sky]))
  for d in [-1,1]:q(x+d*1.21,1.11,-1.61,.068,2.17,.12,cream)
 for x in [10.17,12.11,15.44,21.36]:
  for j in range(6):q(x-.48+j*.19,.502,-.94,.17,1.02,.06,'f5e4be')
  for j in [0,1]:q(x,.26+j*.48,-.978,1.18,.071,.07,brown)
 for j in range(4):
  for i in range(4-j//2):q(17.44+.39*i+j%2*.16,.107+j*.201,-.66,.375,.191,.31,'cb5631')
 for x in (15.59,17.52):
  q(x,1.8,-1.21,.097,3.6,.09,navy)
  for i in range(8):q(x,i*.39,-1.22,.14,.14,.155,sun)
 for i in range(2):q(16.55,1.83+i*.98,-1.23,2.36,.16,.25,wood)
 for x in [12.76,15.48]:
  B(x,.74,-.69,.75,.106,.68,cream);q(x,.35,-.69,.065,.72,.066,navy)
  B(x,.83,-.61,.18,.145,.18,pink)
  for j in range(3):ball(x+.076*(j-1),.956,-.61,.136,.198,.08,leaf)
 for j in range(8):
  x=6.55+j*1.14
  if j in [1,2]:continue
  q(x,2.28,-1.39,.03,.39,.031,navy)
  ball(x,2.136,-1.39,.224,.299,.219,warm)
def life(x):
 for j in range(32):
  a=x//10*10-10+(j*.917+t*.63)%28
  h=.08+(j*3.47-t*.54)%4.9
  z=-.49+.42*sin(2.97*j)+.23*cos(t+j)
  if abs(a-x)<3.9 and (abs(a-x)>.52 or h>1.95):q(0,0,0,.079,.041,.023,sun if j%2 else pink,g=M(a,h,z,a=t*2+j,r=t*5))
 for j in range(5):
  u=11.49+.98*j-.94*(t-13)
  if abs(u-x)>4 or u<9.5 or u>14.3:continue
  g=M(u,0,-.49,.83,b=1.29)
  c=[red,teal,pink,sun,brown][j];skin=['f7bd9e','d58b5b','fac199','935436','ffb26e'][j]
  for d in [-1,1]:
   k=g@M(d*.119,.74,0,r=d*.33*sin(t*6+j))
   ball(0,-.29,0,.19,.75,.194,navy,k);B(0,-.665,.036,.155,.124,.244,cream,g=k)
   ball(0,-.227,0,.141,.593,.149,c,g@M(d*.23,1.25,0,r=-d*.4*sin(t*6+j)))
  ball(0,1,0,.479,.719,.337,c,g);ball(0,1.485,0,.464,.504,.451,skin,g)
  ball(0,1.6,-.051,.49,.36,.476,brown if j%2 else ink,g)
  B(0,.981,-.233,.354,.432,.176,wood,g=g)
  for d in [-1,1]:ball(.09*d,1.477,.209,.044,.059,.021,ink,g)
begin(0);s.clear();s.objs.append([]);road();detail()
static=[np.asarray(gr,'f') for gr in s.objs]
def draw(i):
 begin(i)
 x,y,z,r,v,a,lens=camera(t)
 for p in [s.prog,prog]:p['origin'].value=x
 cam((x+sin(a)*r*cos(v),y+r*sin(v),z+r*cos(a)*cos(v)),(x,y,z),lens)
 for ar,arr in zip(s.objs,static):
  pick=(abs(arr[:,12]-x)<6+.93*r+.53*abs(arr[:,14])+abs(arr[:,0])*.6)
  ar.extend(arr[pick])
 for k,X in enumerate([-9,-5,-1]):
  if abs(x-X)<6:worker(X,k)
 if -3<x<11:airport()
 if x<16:doors()
 life(x);effects()
 for idx,key in enumerate(['leftFoot','rightFoot']):
  s.prog[key].value=tuple((G@[*bones[N,idx+3],1])[:3]-[0,.092,0]) if G is not None else (50.,50.,50.)
 return s.frame()
if check:
 for t0 in [0,1.95,3.31,4.72,8.46,9.97,10.24,10.46,10.63,10.8,10.96,11.21,11.5,11.8,12.1,12.45,13,14.6,17.36,19.9,22.42,25.2,28.22,29.77,32.9,35.21,36.68,39.57]:
  cv2.imwrite('cache/nueva%04d.jpg'%round(t0*24),draw(round(t0*24))[:,:,::-1])
else:
 for i in range(973):
  sys.stdout.buffer.write(draw(i).tobytes())
  if i%50==0:print(i,file=sys.stderr,flush=True)
