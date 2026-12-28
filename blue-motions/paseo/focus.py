from math import sin,cos
import cv2 as cv, numpy as np,sys
from pathlib import Path
cv.setNumThreads(1)
tri=np.fromfile('cache/idx',np.uint32).reshape(-1,3)
def smooth(t):t=min(1,max(t,0));return t*t*(3-2*t)
def matte(n):
 t=n/20;u=smooth((t-.38)/2.24);v=smooth((t-3.24)/1.67)
 r=3.73-.99*u+1.03*v;a=.51-.41*u-.40*v
 pos=np.array([r*sin(a),-r*cos(a),.87+.63*u-.41*v])
 axis=np.array([0,-.09,.88+.45*u-.39*v])-pos
 axis/=np.linalg.norm(axis)
 right=np.cross(axis,[0,0,1]);right/=np.linalg.norm(right)
 up=np.cross(right,axis)
 verts=np.fromfile('cache/'+str(n)+'.co','f').reshape(-1,3)
 x,y,z=((verts-pos)@np.stack((right,-up,axis)).T).T
 px=np.round(np.stack([x,y],axis=1)*(960*(43+6*u-8*v)/36/z[:,None])+[269.5,479.5]).astype(np.int32)
 m=np.zeros((960,540),np.uint8)
 for p in px[tri]:cv.fillConvexPoly(m,p,255)
 # Same world trajectory as the wing rig
 xyz=np.array([-1.86+1.61*smooth((t-1.39)/1.28)+1.63*smooth((t-2.78)/1.40),-.58,1.43+.113*sin(6*t-2)+.14*smooth((t-2)/.65)+1.4*smooth((t-3.36)/1.12)])
 x,y,z=(xyz-pos)@np.stack((right,-up,axis)).T
 f=960*(43+6*u-8*v)/36/z
 hero=m.copy()
 cv.circle(m,(round(270+x*f),round(480+y*f)),round(.153*f),255,-1)
 return m,hero
Y,X=np.mgrid[:960,:540].astype('f')
vignette=np.clip(1.05-.078*((X/270-1)**2+(Y/480-1)**2),.84,1.03)[:,:,None]
def blur(a,sigma):return cv.GaussianBlur(a,(0,0),sigma)
Path('focus').mkdir(exist_ok=True)
for i in ([int(k) for k in sys.argv[1:]] or range(1,101)):
 src=cv.imread('frames/%04d.png'%i)
 assert src is not None
 m,hero=matte(i-1)
 alpha=blur(cv.dilate(m,np.ones((5,5),'uint8')),3).astype('f')/255
 alpha=np.maximum(alpha,np.clip((Y-650)/205,0,1))[:,:,None]
 soft=blur(src,1.65).astype('f')
 sharp=blur(src,.525).astype('f')
 a=soft+(sharp-soft)*alpha
 ink=blur(hero-cv.erode(hero,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5))),.66).astype("f")[:,:,None]/335
 a=a*(1-ink)+ink*np.array([62,25,29],dtype="f")
 light=blur(cv.resize(np.maximum(a-207,0),(135,240)),3.5)
 a+=.36*cv.resize(light,(540,960))
 a=((a-85)*1.045+85)*vignette*[.991,1,1.02]
 cv.imwrite('focus/%04d.png'%i,np.clip(a,0,255).astype('uint8'),[cv.IMWRITE_PNG_COMPRESSION,1])
