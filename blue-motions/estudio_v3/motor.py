from math import *
from functools import lru_cache
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import motor_v2 as m
from motor_v2 import M, I, sat

check = "check" in sys.argv
W = 360 if check else int(os.getenv("WIDTH","1080"))
H = W * 16 // 9
# Iluminación de dos colores y sombra direccional. El cielo se dibuja al final.
m.FRAG_SHADER = """#version 330
uniform bool shadow;
uniform vec3 amb,keyLight;uniform float clock;uniform vec3 leftFoot,rightFoot;
uniform vec3 sky_bot,sky_top,fog_col,eye;
uniform sampler2DShadow depth;
in vec3 N,C,P,Q,MP,light;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),rgb;
 if(C.x<0.){
  rgb=mix(sky_bot,sky_top,smoothstep(-.31,.78,-v.y));
  float sun=length(v+normalize(vec3(-.39,.21,-1.)));
  rgb+=vec3(1.,.59,.18)*(.34*exp(-5.*sun)+2.36*(1.-smoothstep(.064,.069,sun)));
 }else if(C.g<0.)rgb=abs(C)*1.52;
 else{
  vec3 uv=light*.5+.5;
  float d=distance(eye,P);
  float nl=max(dot(n,normalize(vec3(-.45,1.,.4))),0.);
  float vis=1.;
  if(max(abs(light.x),abs(light.y))<.995 && nl>0. && light.z>-.99)
    vis=texture(depth,uv-vec3(.0,.0,.00115));
  rgb=C*(amb+n.y*.117+nl*vis*keyLight*.55+.12*max(0.,dot(n,vec3(.41,.17,.86))));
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
  if(MP.z==5.){
    float w=sin(P.z*37.+sin(P.x*2.+clock*3.)*2.)*.4+sin(P.z*8.+P.x*.8+clock)*.6;
    float glint=max(0.,cos(P.x*2.+sin(P.z*8.))*w);
    rgb=mix(vec3(.02,.36,.72),vec3(.07,.90,.88),.42+.28*w)+2.6*pow(glint,10.)+vec3(.2,.19,.12)*pow(1.-abs(v.y),3.);
  }
  if(MP.z==6.) rgb+=vec3(.2,.33,.38)*pow(1.-abs(dot(n,v)),2.)+.11*max(0.,sin(P.y*3.+P.x*.68));
  rgb=mix(rgb,fog_col,.59*smoothstep(9.,96.,d));

 }
 vec2 a=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(rgb*rgb*(1.04-.46*dot(a,a)),1.);
}"""
sphere = m._sphere_mesh
m._sphere_mesh = lambda *_: sphere(10, 7)


class Set(m.StudioV2):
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
        return light.output()

from .luz import Luz
m.VERT_SHADER=m.VERT_SHADER.replace("uniform mat4 vp;", "uniform mat4 vp; uniform float origin;").replace("P.x + 0.45","P.x-origin + 0.45")
s = Set(W, H)
light=Luz(s)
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
bones=np.load('cache/bones.npy', allow_pickle=False) if Path('cache/bones.npy').exists() else None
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
uniform vec3 keyLight;uniform vec3 eye;uniform sampler2D atlas,face;uniform bool shadow;uniform sampler2DShadow depth;
out vec4 o;
void main(){
 if(shadow){o=vec4(1);return;}
 if(K.a>1.5){o=texture(face,U);if(o.a<.48)discard;o.rgb*=o.rgb;o.a=0.;return;}
 vec3 n=normalize(N),v=normalize(eye-P),c=K.a>.5?texture(atlas,U).rgb:K.rgb;
 float r=max(0.,dot(v,n)),sun=dot(n,normalize(vec3(-.45,1,.4)));
 float vis=texture(depth,light*.5+.5-vec3(0,0,.00135));
 vec3 rgb=c*(vec3(.66,.70,.84)+.07*n.y+vec3(.47,.32,.17)*vis*smoothstep(-.18,.84,sun)+.156*max(0.,dot(n,v)));
 rgb+=.56*pow(1.-r,3.)*mix(vec3(.05,.51,.91),vec3(1,.65,.22),.5-.5*n.x);
 rgb*=mix(vec3(1.),keyLight,.17);
 rgb=mix(vec3(.062,.062,.161),rgb,smoothstep(.063,.16,r));
 o=vec4(rgb*rgb,0);
}""")
if bones is not None:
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
 if bones is None:raise RuntimeError("Falta preparar el modelo. Ejecuta bake.py en la carpeta del episodio.")
 G=M(x,h,z,b=-angle)@M(0,.8,0,r=lean,a=roll)@M(0,-.8,0)
 return [(G@[*a,1])[:3] for a in bones[N]]
def begin(n):
 global N,t,G
 N=n;t=N/float(os.getenv("FPS","30"));G=None;s.clear();s.objs.append([])
 s.set_sky((.99,.91,.78),(.17,.64,.99),(.83,.87,1))
 s.prog["clock"].value=t
def ball(x,y,z,a,b,c,col,g=I):B(x,y,z,a,b,c,col,1,g)
def start(i,style,shutter=0):
 light.shutter=shutter
 begin(i);light.profile(style)
 prog['keyLight'].value=s.prog['keyLight'].value
def finish():
 origin=0 if G is None else G[0,3]
 for shader in [prog,s.prog]:shader['origin'].value=origin
 for j,k in enumerate(('leftFoot','rightFoot')):
  s.prog[k].value=(60.,45.,0.) if G is None else tuple((G@[*bones[N,j+3],1])[:3]-[0,.096,0])
 q(0,0,0,204,204,204,(-1.,1.,1.))
 return s.frame()
