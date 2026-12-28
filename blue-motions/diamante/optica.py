"""Acabado por fotograma, antes de rotular. Coordenadas relativas al cuadro."""
import cv2 as cv
import numpy as np
import sys, os
from math import sin,cos,exp
cv.setNumThreads(1)
y,x=np.mgrid[0:1:320j,0:1:180j].astype('f')
def grade(im,t):
 h,w=im.shape[:2]
 def light(cx,cy,sx,sy,c):
  v=np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
  a=(v[:,:,None]*np.array(c,'f')).clip(0,255).astype('uint8')
  cv.add(im,cv.resize(a,(w,h)),dst=im)
 def glint(cx,cy,intensity):
  if intensity<.035:return
  for a,b,k in [(.47,.003,136),(.011,.074,134),(.148,.086,75)]:
   light(cx,cy,a,b,np.array([k*.69,k*.93,k*1.37])*intensity)
 if t<2.62:
  glint(.401,.523,exp(-((t-.107)/.102)**2))
  glint(.545,.531,exp(-((t-1.517)/.12)**2))
 if 2.62<=t<4.02 or 10.27<=t<15.07 or 35.52<=t:
  f=.5+.5*sin(13*t)
  light(0,.3,.39,.46,[76*f,4,9])
  light(1,.48,.44,.55,[3,21*(1-f),94*(1-f)])
 if 10.27<=t<11.64:
  glint(.52,.379+.07*(t-10.27),.58+.49*cos(18*t))
 if 12.16<t<13.61:
  light(t-12.428,.37,.243,.147,[54,47,26])
 if 15.07<=t<16.47:
  gray=cv.cvtColor(im,cv.COLOR_RGB2GRAY)
  im=cv.addWeighted(im,.35,cv.cvtColor(gray,cv.COLOR_GRAY2RGB),.67,0)
  cv.add(im,(0,13,19),dst=im)
  im[::5]=im[::5]*.82
  for i in [-1,1]:
   for j in [-1,1]:
    u,v=int(w*(.5+i*.439)),int(h*(.5+j*.411))
    cv.polylines(im,[np.array([[u-i*w//13,v],[u,v],[u,v-j*w//13]],'i')],False,(235,255,255),max(1,w//323))
 if 18.48<=t<21.99:
  light(.5+.29*cos(3*t),.537+.145*sin(t*3),.37,.203,[49,42,22])
 if 31.57<t<32.94:
  # Keep the centre of the key ring sharp while the surroundings streak.
  small=cv.GaussianBlur(cv.resize(im,(w//4,h//4)),(0,0),w/295)
  a=cv.addWeighted(cv.resize(small,(w,h)),.47,cv.resize(small[5:-5,3:-3],(w,h)),.53,0)
  alpha=cv.resize(np.clip(((x-.5)**2+(y-.5)**2)*26-.46,0,.86),(w,h))
  im=cv.blendLinear(im,a,1-alpha,alpha)
  glint(.49,.445,exp(-((t-32.14)/.088)**2))
 if 37.7<t<38.3:glint(.345,.548,exp(-((t-37.987)/.104)**2))
 return im
if __name__=='__main__':
 cap=cv.VideoCapture('master.tmp.mp4')
 patch=cv.VideoCapture(os.environ['CIERRE']) if 'CIERRE' in os.environ else None
 for n in range(1175):
  ok,f=cap.read()
  if patch and 1094<=n<1149:ok,f=patch.read()
  if not ok:raise RuntimeError(n)
  sys.stdout.buffer.write(grade(cv.cvtColor(f,cv.COLOR_BGR2RGB),n/30).tobytes())
