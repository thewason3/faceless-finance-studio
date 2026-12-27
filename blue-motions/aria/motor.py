import motor_v2 as m
from motor_v2 import M, I
import trimesh as tr
import numpy as np
from math import *
import sys
import os

test = "test" in sys.argv
W = 384 if test else int(os.getenv("AURA_WIDTH", "1024"))
H = int(os.getenv("ALTO", W * 9 // 16))
m.VERT_SHADER = (
    m.VERT_SHADER.replace("P.x + 0.45 * P.y", "P.x - 0.88 * P.y")
    .replace("P.z - 0.40 * P.y", "P.z - 0.54 * P.y")
    .replace("/ 18.0", "/ 21.0")
    .replace(
        "    light =",
        """    if(matp.z>4.5 && matp.z<5.5)P.x+=.063*sin(clockT*2.5+P.z*1.24+P.y*.9);
    light =""",
    )
    .replace("uniform mat4 vp;", "uniform float clockT;uniform mat4 vp;")
)
m.FRAG_SHADER = """#version 330
in vec3 N,C,P,Q,MP,light;
uniform vec3 eye,sky_bot,sky_top,fog_col;
uniform vec3 foot[4];
uniform bool shadow;
uniform float clockT;
uniform sampler2DShadow depth;
out vec4 o;
float hash(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
void main(){
 if(shadow){o=vec4(1);return;}
 vec3 v=normalize(eye-P),n=normalize(N),l=normalize(vec3(.88,1.,.54));
 float d=distance(eye,P),sun=length(v+l),k=round(MP.z);
 vec3 c;
 if(C.x<0.){
  vec2 p=v.xz/(.21+abs(v.y))*1.91+clockT*.026;
  float f=noise(p)*.54+noise(2.5*p)*.31+noise(6.*p)*.15;
  c=mix(sky_bot,sky_top,smoothstep(-.15,.78,-v.y));
  c=mix(c,vec3(1.13,1.07,1.),smoothstep(.56,.69,f)*.84*smoothstep(.02,.2,abs(v.y)));
  c+=vec3(1.,.86,.5)*.11/(sun+.03); c=mix(c,vec3(.86,.92,1.),smoothstep(.0,.62,v.y)*.87);
 }else if(C.y<0.)c=abs(C);
 else{
  float vis=1.,nl=max(dot(l,n),0.);
  vec3 uv=light*.5+.5;
  if(k==7.){o=vec4(mix(vec3(.68,.79,.96),vec3(1.,.99,.95),smoothstep(-.75,.78,n.y+.31*n.x)),1);return;} if(max(abs(light.x),abs(light.y))<.997){
   vis=0.;
   uv.z-=.00204+.00079*(1.-nl);
   vis=texture(depth,uv);
  }
  float g=hash(floor((P.xz+P.y)*274.))-.5;
  float rim=pow(1.-abs(dot(v,n)),3.);
  vec3 base=C;
  if(k==1. || k==2.)base*=.96+.09*noise(P.xz*2.7)+.042*g;
  if(k==3.)base*=.984+.041*sin(Q.x*225.)*cos(Q.y*280.);
  if(k==6.)base*=.91+.13*noise(vec2(P.z+P.x,P.y*16.))+.064*g;
  c=base*(vec3(.61,.605,.738)+.095*n.y+vis*(.143+nl*.66)*vec3(1.06,.934,.71));
  if(k==4.){vec3 r=reflect(-v,n);c=mix(c,mix(vec3(.11,.28,.333),vec3(.59,.86,1.),smoothstep(-.15,.61,r.y)),.42+rim*.39);}
  c+=vec3(1.,.85,.55)*pow(max(0.,dot(n,normalize(l+v))),42.)*vis*(1.-MP.x)*.54;
  c+=rim*mix(vec3(.14,.43,.75),vec3(1.1,.67,.27),.5+.5*n.x)*.52;
  c*=.77+.23*smoothstep(.0,.52,P.y);
  if(k==8.){vec2 q=P.xz*1.6+clockT*.68;float w=noise(q+noise(q*2.))+.21*noise(q*6.);c=mix(vec3(.53,.031,.074),vec3(1.7,.44,.01),smoothstep(.24,.53,w))+smoothstep(.67,.79,w)*vec3(.7,.52,.05);}
  if(k==9.){float b=noise(P.xy*7.+P.z);c*=.89+.18*b+.06*g;}
  if(k==10.) c=base*(.83+.51*nl)+vec3(.56,.4,.13)*pow(max(0.,dot(n,normalize(l+v))),9.);
  if(fog_col.r>.96 && fog_col.b<.55) c+=vec3(.61,.114,.02)*max(-n.y,.0);
  if(abs(P.y)<.042){for(int j=0;j<4;j++){vec2 r=(P.xz-foot[j].xy)*vec2(1.18,1.34);c*=1.-.58*foot[j].z*exp(-dot(r,r)*1.77);}}
  c=mix(c,fog_col,smoothstep(5.,46.,d)*.94);
 }
 vec2 p=gl_FragCoord.xy/vec2(SIZE)-.5;
 o=vec4(c*(1.055-.47*dot(p,p)),1.);
}"""


class Studio(m.StudioV2):
    def __init__(self):
        super().__init__(W, H, (0.88, 0.95, 1.0), (0.04, 0.31, 0.8), (0.69, 0.85, 1.0))
        self.shadow_tex = self.ctx.depth_texture((768, 768))
        self.shadow_fbo = self.ctx.framebuffer(depth_attachment=self.shadow_tex)
        self.objs.extend([[] for _ in range(16)])
        self.cache = {}
        self.extra = {}
        self.add("round", tr.creation.icosphere(subdivisions=1, radius=0.5))
        self.add("tube", tr.creation.cylinder(radius=0.5, height=1, sections=9))
        self.add("cube", tr.creation.box())

    def add(self, key, geo):
        self.cache[key] = len(self.meshes)
        verts = np.concatenate(
            [
                geo.triangles.reshape(-1, 3),
                (
                    geo.vertex_normals[geo.faces].reshape(-1, 3)
                    if key == "round"
                    else geo.face_normals.repeat(3, axis=0)
                ),
            ],
            axis=1,
        )
        self.meshes.append(self._make_vao(verts.astype("f4")))

    def draw(self, t, visible=None):
        self.prog["clockT"].value = t
        self.prog["foot"].write(
            np.array((feet + [(0.0, 0.0, 0.0)] * 4)[:4], "f4").tobytes()
        )
        for shadow, fb in [(True, self.shadow_fbo), (False, self.fbo)]:
            fb.use()
            fb.clear()
            if not shadow:
                self.shadow_tex.use(0)
            self.prog["shadow"].value = shadow
            for idx, ((buf, vao), rows) in enumerate(zip(self.meshes, self.objs)):
                if rows:
                    if shadow:
                        buf.write(np.asarray(rows, "f4").tobytes())
                    count = len(rows) if shadow or visible is None else visible[idx]
                    if count:
                        vao.render(instances=count)
        return (
            np.frombuffer(self.color_tex.read(), np.uint8).reshape(H, W, 3)[::-1].copy()
        )


S = Studio()


def B(x, y, z, w, h, d, c, g=I, a=0, r=0, b=0, k=0, shape="cube"):
    if a or b or r:
        g = g @ M(x, y, z, a=a, b=b, r=r)
        x = y = z = 0
    S.box(x, y, z, w, h, d, c, S.cache[shape] if shape else 0, g, tex=k)


feet = []
