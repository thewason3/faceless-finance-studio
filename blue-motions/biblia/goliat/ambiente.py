import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
sr=48000
rng=np.random.default_rng(119)
mix=np.zeros((int(sr*51.5),2))
def add(t,len_,lo,hi,level,pan=0,impact=False):
 a=int(sr*t);n=int(sr*len_)
 x=np.arange(n)/sr
 sig=sosfilt(butter(3,[lo,hi],fs=sr,btype='band',output='sos'),rng.normal(size=n))
 sig/=np.std(sig)
 env=np.sin(np.pi*x/len_)**2
 if impact:
  env=(1-np.exp(-800*x))*np.exp(-7*x/len_)
  sig+=1.45*np.sin(6.283*(48*x+2*(1-np.exp(-32*x))))
 sig*=env*level
 mix[a:a+n,0]+=sig*(1-pan)
 mix[a:a+n,1]+=sig*(1+pan)
for t in range(0,48,4):
 add(t,min(7,51.5-t),96,390,.005,(-1)**t*.1)
for t in [0,.45,.73]:
 add(t,.29,410,3800,.025,-.22)
add(.71,1.79,120,1650,.033,.18)
for t in [2.57,13.29,18.91,29.47,36.91,40.1,47.93]:
 add(t,1.37,38,136,.046,0,True)
for t in [6.44,10.36,15.5,21.45,24.51,27.63,32.2,34.52,38.9,43.24,44.9,46.46,49.54]:
 add(t-.36,.65,170,1280,.015,.23*np.sin(t))
for t in [3.06,3.14,7.54,7.66,34.63]:
 add(t,.29,3100,5100,.009,-.13,True)
for j in range(93):add(13.37+rng.random()*5,.068,1200,3600,.006,rng.uniform(-.5,.5),True)
write('/tmp/aire.wav',sr,mix.astype('float32'))
