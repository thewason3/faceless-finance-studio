from math import sin,cos
import numpy as np
from scipy.interpolate import PchipInterpolator
from .motor import cam
class Toma:
 """Segundo y objetivo XYZ, distancia, azimut, elevación y focal relativa."""
 def __init__(self,*keys):
  a=np.array(keys);self.f=PchipInterpolator(a[:,0],a[:,1:]);self.start,self.end=a[0,0],a[-1,0]
 def __call__(self,t):
  x,y,z,r,a,b,l=self.f(min(self.end,max(self.start,t)))
  cam((x+r*sin(a)*cos(b),y+r*sin(b),z+r*cos(a)*cos(b)),(x,y,z),l)
