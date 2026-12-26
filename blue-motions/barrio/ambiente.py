"""Paisaje sonoro original. Todos los eventos se generan localmente."""
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
sr=48000
rng=np.random.default_rng(141)
mix=np.zeros((8*sr,2))
def noise(x,a,b):
 y=sosfilt(butter(3,[a,b],fs=sr,btype='band',output='sos'),rng.normal(size=len(x)))
 return y/np.std(y)
def place(t,y,p):
 n=int(t*sr)
 p=np.asarray(p)
 mix[n:n+len(y)]+=np.stack([np.sqrt(1-p)*y,np.sqrt(1+p)*y],axis=1)
t=np.arange(len(mix))/sr
for i in [-1,1]:
 place(0,.009*noise(t,460,3750)+.012*noise(t,92,297),i*.77)
for j in range(20):
 x=np.arange(int(.207*sr))/sr
 env=(1-np.exp(-x*650))*np.exp(-32*x)
 y=env*(.081*noise(x,82,249)+.019*noise(x,880,3900))+.026*noise(x,1100,2500)*np.exp(-((x-.091)/.034)**2)
 place(.02+j*.4,y*(.48 if 2.49<j*.4<4.55 else .93)*rng.uniform(.79,1.04),(-1)**j*.13)
for start in [.28,1.44,4.99,6.53]:
 for j in range(3):
  x=np.arange(int(.19*sr))/sr
  hz=rng.uniform(2250,3900)+650*np.sin(x*21+j)+380*x
  y=np.sin(np.cumsum(hz)*2*np.pi/sr)*np.sin(np.pi*x/.19)**3
  place(start+j*.227,y*rng.uniform(.008,.034),.66*np.sin(start))
for when in [2.61,3.34]:
 f=np.tanh((t-when)*1.4)
 phase=np.cumsum(111-16*f)*2*np.pi/sr
 y=(.038*np.sin(phase)+.024*np.sin(phase*2)+.021*noise(t,100,470)+.017*noise(t,640,2600))/(1+((t-when)/.74)**2)
 place(0,y,.8*f*(1 if when>3 else -1))
mix*=np.minimum(1,np.minimum(t,8-t)*18)[:,None]
write('/tmp/calle.wav',sr,(mix*(.39/np.max(abs(mix)))).astype('float32'))
