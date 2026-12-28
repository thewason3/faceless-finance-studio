"""Pasada RGB16F, halo de altas luces y compresión de luminancia para salida SDR."""
import numpy as np
import moderngl
PERFILES={
 'bahia': ((1.35,.92,.66),(.095,.51,1.02),(1,.79,.66),(.57,.60,.76),(1.20,.92,.60),1.02),
 'casa': ((1.4,1,.64),(.34,.67,.97),(.91,.73,.61),(.70,.63,.62),(.97,.82,.61),1.06),
 'mar': ((.9,1.11,1.3),(.021,.42,.97),(.65,.92,1.07),(.52,.66,.84),(1.08,.99,.83),1.03),
 'pista': ((1.58,.73,.32),(.34,.18,.61),(1.13,.57,.43),(.57,.51,.71),(1.31,.79,.43),1.04)
}
VS="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
"""
class Luz:
 def __init__(self,s):
  self.s=s;c=s.ctx;size=(s.W,s.H)
  self.raw=c.texture(size,4,dtype='f2');s.fbo=c.framebuffer([self.raw],s.z_tex)
  self.glow=c.texture((s.W//6,s.H//6),4,dtype='f2')
  self.small=c.framebuffer([self.glow]);self.final=c.framebuffer([s.color_tex])
  self.passes=[]
  for fs in ['''
  vec2 d=2./textureSize(src,0);
  vec3 c=texture(src,uv+d).rgb+texture(src,uv-d).rgb+texture(src,uv+vec2(d.x,-d.y)).rgb+texture(src,uv+vec2(-d.x,d.y)).rgb;
  o=vec4(max(vec3(0.),.25*c-.84),1);
  ''','''
  vec4 raw=texture(src,uv);vec3 c=raw.rgb;
  if(raw.a>.5 && speed>.1){
   vec2 d=vec2(speed*.0031,0.);
   c=c*.22+.195*(texture(src,uv+d).rgb+texture(src,uv-d).rgb+texture(src,uv+2.*d).rgb+texture(src,uv-2.*d).rgb);
  }
  vec2 d=1.53/textureSize(halo,0);
  vec3 g=texture(halo,uv).rgb*2.+texture(halo,uv+d).rgb+texture(halo,uv-d).rgb+texture(halo,uv+vec2(d.x,-d.y)).rgb+texture(halo,uv+vec2(-d.x,d.y)).rgb;
  c=max(vec3(0.),exposure*c+.052*g);
  c=sqrt(min(c,vec3(.62))+.38*(1.-exp(-max(c-.62,vec3(0.))/.38)));
  o=vec4(c,1.);
  ''']:
   p=c.program(vertex_shader=VS,fragment_shader='#version 330\nin vec2 uv;out vec4 o;uniform sampler2D src,halo;uniform float exposure,speed;void main(){'+fs+'}')
   p['src'].value=5
   if 'halo' in p:p['halo'].value=6
   self.passes.append(c.vertex_array(p,[]))
 def profile(self,name):
  lo,hi,fog,amb,key,self.ev=PERFILES[name]
  self.s.set_sky(lo,hi,fog)
  self.s.prog['amb'].value=amb;self.s.prog['keyLight'].value=key
 def output(self):
  self.passes[1].program['speed'].value=self.shutter
  c=self.s.ctx;c.disable(moderngl.DEPTH_TEST);self.raw.use(5)
  self.small.use();self.passes[0].render(vertices=3)
  self.final.use();self.glow.use(6);self.passes[1].program['exposure'].value=self.ev;self.passes[1].render(vertices=3)
  c.enable(moderngl.DEPTH_TEST)
  return np.frombuffer(self.s.color_tex.read(),np.uint8).reshape(self.s.H,self.s.W,3)[::-1].copy()
