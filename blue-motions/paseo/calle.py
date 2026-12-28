import bpy as b, numpy as np, random, os, sys
from math import *
from mathutils import Vector,Matrix,Euler
from pathlib import Path
from functools import lru_cache
random.seed(27)
R=random.random;pick=random.choice
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='BLENDER_EEVEE_NEXT'
s.eevee.taa_render_samples=1
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.fps=20;s.frame_end=100;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Cielo');s.world.color=(.19,.30,.47)
def lin(k):return [((int(k[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]
def obj(name,data=None,parent=None):
 o=b.data.objects.new(name,data);s.collection.objects.link(o);o.parent=parent;return o
def key(o,n,loc=None,rot=None):
 if loc!=None:o.location=loc;o.keyframe_insert('location',frame=n+1)
 if rot!=None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=n+1)
def mat(kind):
 m=b.data.materials.new(kind);m.use_nodes=True;T=m.node_tree;T.nodes.clear()
 def new(x):return T.nodes.new('ShaderNode'+x)
 def link(f,t,i=0,j=0):T.links.new(f.outputs[j],t.inputs[i])
 bg=new('VertexColor');bg.layer_name='tinta'
 out=new('OutputMaterial');em=new('Emission');link(em,out)
 if kind in ['kimono','ojos']:
  image=new('TexImage');image.image=b.data.images.load(os.path.abspath('cache/'+('face' if kind=='ojos' else 'body')+'.png'))
  if kind=='ojos':
   uv=new('TexCoord');a=new('VectorMath');a.operation='ADD';link(uv,a,0,'UV');link(a,image)
   for n in range(100):
    a.inputs[1].default_value=(n%10*.1,(9-n//10)*.1,0);a.inputs[1].keyframe_insert('default_value',frame=n+1)
   trans=new('BsdfTransparent');mix=new('MixShader');link(image,mix,0,1);link(trans,mix,1);link(em,mix,2);link(mix,out)
  bg=image
 if kind in ['luz','ojos']:
  link(bg,em);em.inputs[1].default_value=1.5 if kind=='luz' else 1
  return m
 df=new('BsdfDiffuse');rgb=new('ShaderToRGB');link(df,rgb)
 ramp=new('ValToRGB');link(rgb,ramp);cr=ramp.color_ramp;cr.interpolation='EASE'
 cr.elements[0].position=.1;cr.elements[0].color=(.64,.66,.84,1)
 cr.elements[1].position=.84;cr.elements[1].color=(1.3,1.11,.91,1)
 cr.elements.new(.39).color=(.78,.78,.94,1);cr.elements.new(.44).color=(1.0,.96,.97,1)
 mul=new('MixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;link(bg,mul,1);link(ramp,mul,2);link(mul,em)
 if kind=='tinta':
  geo=new('NewGeometry')
  bones=np.load('cache/bones.npy')
  for foot in [3,4]:
   dist=new('VectorMath');dist.operation='DISTANCE';link(geo,dist)
   for n,(x,h,y) in enumerate(bones[:,foot]):
    dist.inputs[1].default_value=(x,3-.06*n-y-.05,h-.096);dist.inputs[1].keyframe_insert('default_value',frame=n+1)
   ao=new('MapRange');ao.inputs[2].default_value=.235;ao.inputs[3].default_value=.27;link(dist,ao,0,1)
   m2=new('VectorMath');m2.operation='SCALE';link(mul,m2);link(ao,m2,3);mul=m2
  link(mul,em)
 return m
base,cloth,face,glow=map(mat,['tinta','kimono','ojos','luz'])
def make(name,p,f,cols,indices,parent=None):
 me=b.data.meshes.new(name);me.from_pydata(p,[],f);me.update()
 for q in (base,cloth,face,glow):me.materials.append(q)
 me.polygons.foreach_set('material_index',np.array(indices,'i'))
 col=me.color_attributes.new('tinta','FLOAT_COLOR','POINT')
 col.data.foreach_set('color',np.c_[cols,np.ones(len(cols))].astype('f').flatten())
 return obj(name,me,parent)
z=np.fromfile('cache/vert','f').reshape(-1,20);tris=np.fromfile('cache/idx',np.uint32).reshape(-1,3)
def frame(n):return np.fromfile('cache/'+str(n)+'.co','f').reshape(-1,3)
blue=make('Blue V3',frame(0),tris,np.power(z[:,8:11],2.2),z[tris[:,0],11])
me=blue.data
uv=z[:,6:8].copy();uv[:,1]=1-uv[:,1];uv[z[:,11]==2]*=.1
me.uv_layers.new().data.foreach_set('uv',uv[tris].flatten())
for f in me.polygons:f.use_smooth=True
blue.shape_key_add(name='Base')
for n in range(100):
 k=blue.shape_key_add(name='Paso%03d'%n,from_mix=False);k.data.foreach_set('co',frame(n).flatten())
 for i,v in [(-1,0),(0,1),(1,0)]:k.value=v;k.keyframe_insert('value',frame=n+1+i)
 key(blue,n,(0,3-.06*n,0))
sun=b.data.lights.new('Sol','SUN');sun.energy=4.2;sun.angle=.001;lamp=obj('Tarde',sun);lamp.rotation_euler=Vector((-.64,.85,-1.65)).to_track_quat('-Z','Y').to_euler()
cam=obj('Calle',b.data.cameras.new('Camara'));s.camera=cam
def smooth(t):t=min(1,max(t,0));return t*t*(3-2*t)
for n in range(100):
 t=n/20;u=smooth((t-.38)/2.24);v=smooth((t-3.24)/1.67);y=3-1.2*t
 r=3.73-.99*u+1.03*v;a=.51-.41*u-.40*v
 pos=(r*sin(a),y-r*cos(a),.87+.63*u-.41*v)
 aim=(0,y-.09,.88+.45*u-.39*v)
 cam.data.lens=43+6*u-8*v;cam.data.keyframe_insert('lens',frame=n+1)
 key(cam,n,pos,(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler())
# Procedural architecture, batched by moving part
class Part:
 def __init__(self):self.p=[];self.f=[];self.c=[];self.i=[]
 def add(self,geo,co,dims,col,rot=(0,0,0)):
  pts,fs=geo;ix=len(self.p)
  self.p.extend((pts*dims)@np.array(Euler(rot).to_matrix()).T+co)
  self.f.extend(tuple(ix+a for a in f) for f in fs)
  self.c.extend([lin(col[-6:])]*len(pts));self.i.extend([3 if col[0]=='!' else 0]*len(fs))
 def done(self,name='Mercado',parent=None):return make(name,self.p,self.f,self.c,self.i,parent)
cube=(np.array([(i,j,k) for i in [-.5,.5] for j in [-.5,.5] for k in [-.5,.5]]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)])
@lru_cache(None)
def roundgeo(n,m):
 p=[];f=[]
 for j in range(m+1):
  a=pi*(j/m-.5)
  for i in range(n):
   t=i*2*pi/n;p.append((cos(a)*cos(t)*.5,cos(a)*sin(t)*.5,sin(a)*.5))
   if j<m:
    k=j*n+i;l=j*n+(i+1)%n;f.append((k,l,l+n,k+n))
 return np.array(p),f
def box(x,y,z,l,d,h,k,*rot):P.add(cube,(x,y,z),(l,d,h),k,rot or (0,0,0))
def oval(x,y,z,l,d,h,k,*rot):P.add(roundgeo(9,6),(x,y,z),(l,d,h),k,rot or (0,0,0))
def leaf(x,y,z,l,d,h,k,*rot):P.add(roundgeo(6,3),(x,y,z),(l,d,h),k,rot or (0,0,0))
def beam(a,d,w,col):
 v=Vector(d)-Vector(a);P.add(cube,(Vector(a)+Vector(d))*.5,(w,w,v.length),col,v.to_track_quat('Z','Y').to_euler())
def txt(text,x,y,z,size,col,rot=(pi/2,0,pi/2)):
 t=b.data.curves.new('Letras','FONT');t.body=text;t.align_x='CENTER';t.align_y='CENTER';t.size=size;t.extrude=.009;t.bevel_depth=.003
 t.font=font;o=obj(text,t);o.location=x,y,z;o.rotation_euler=rot
 mt=b.data.materials.new(text);mt.diffuse_color=(*lin(col),1);t.materials.append(mt)
font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
P=Part()
nav='23243f';cream='fff1c9';gold='ffb52c';red='ef3947';wood='854130';glass='325577';green='12786b'
