from pathlib import Path
import numpy as np, subprocess,re
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
sr=48000
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','voz.mp3','-ar',str(sr),'-ac','1','-f','f32le','-']),np.float32)
n=3341*1600
audio=np.pad(audio,(0,n-len(audio)))
mix=np.zeros((n,2),'f')
rng=np.random.default_rng(46)
def put(a,s,pan=0):
 i=round(sr*a);m=min(len(s),n-i)
 mix[i:i+m]+=s[:m,None]*np.array([1-pan,1+pan])
def tone(a,d,hz,v,pan=0,kind='pluck'):
 x=np.arange(round(sr*d))/sr
 ph=2*np.pi*hz*x
 if kind=='drum': ph+=12*(1-np.exp(-55*x))
 if kind=='horn': ph+=.17*np.sin(31*x)
 wave=np.sin(ph)+.37*np.sin(2.002*ph)+.18*np.sin(ph*3)+.1*np.sin(4.006*ph)
 if kind in ['horn','string']:
  env=np.sin(np.pi*x/d)**.63
  wave+=.21*np.sin(ph*1.006)+.15*np.sin(ph*5)
 else:env=(1-np.exp(-900*x))*np.exp(-5*x/d)
 put(a,v*wave*env,pan)
def noise(a,d,lo,hi,v,pan=0,hit=False):
 x=np.arange(round(sr*d))/sr
 s=sosfilt(butter(2,[lo,hi],fs=sr,btype='band',output='sos'),rng.normal(size=len(x)))
 env=np.exp(-7*x/d) if hit else np.sin(np.pi*x/d)**1.7
 put(a,v*env*s/np.std(s),pan)
# Cuerdas pulsadas, bordón y percusión original.
for start,end,beat,roots in [(0,12,.315,[50,53,48,45]),(12.3,18,.46,[46,48]),(18.15,34,.265,[38,41,39,45]),(34.5,39.8,.215,[50,48]),(42,68,.467,[46,41,50,45]),(68.4,77,.294,[50,55,53,45]),(79.55,93,.253,[43,46,50,45]),(95.1,103,.236,[50,45,46]),(103.46,111.12,.31,[48,50,53,50])]:
 for j,a in enumerate(np.arange(start,end,beat)):
  root=roots[(j//8)%len(roots)]
  hz=440*2**((root-69)/12)
  if j%8==0:
   for k in [1,1.498]:tone(a,beat*8,hz*k,.013,.22 if k==1 else -.22,'string')
  if j%8 in (0,3,6) and not 40<a<68:tone(a,.55,64,.045,0,'drum')
  if j%8!=5:
   k=[0,12,7,15,12,7,19,7][j%8]
   tone(a,.83,hz*2**((12+k)/12),.020 if j%2 else .025,.25*(-1)**j)
for a in [0,18.99,29.38,32.89,41.77,68.41,79.66,88.82,92.77,95.13,109.39]:
 tone(a,1.34,51,.103,0,'drum');noise(a,.48,46,255,.046,hit=True)
for a in [0.07,1.7,6.83,7.22,10.23,26.35,54.51,63.1,73.46,106.26,107.85,108.26,110.67]:
 for j,hz in enumerate([1234,1762,2450,1570]):tone(a+j*.084,.43,hz,.031,.31*(-1)**j)
for a in [1.7,4.61,15.05,18.94,23.28,29,32.32,34,35.37,41.29,52,58.3,68,74.84,79.1,83.3,88.43,91.18,92.11,95,99.23,105.89]:
 noise(a,.53,150,1150,.024,.28*np.sin(a))
for a in [2.04,15.36,34.48,43.86,109.83]:
 for i in range(5):noise(a+i*(.21 if a==34.48 else .309),.24,120,1100,.042,.19*(-1)**i,True)
for a in [27.99,28.48]:
 tone(a,.76,146.83,.049,-.18,'horn');tone(a,.72,220,.032,.26,'horn')
for a in [32.89,80.49,92.74,109.44]:
 noise(a,.59,138,5200,.116,0,True)
 for i in range(12):
  noise(a+i*.054,.19,220,3500,.046,.4*np.sin(i),True)
  tone(a+i*.049,.37,rng.uniform(135,540),.043,.3*np.cos(i))
for a in [3,20,29,35,69,82,89,93,101]:
 noise(a,4.2,182,880,.007,-.47);noise(a,3.9,222,1230,.006,.48)
for i in range(12):tone(97.12+i*.181,.095,845 if i%2 else 1280,.027)
for i in range(8):noise(99.69+i*.19,.17,2100,4800,.017,-.35)
for i in range(9):tone(109.4+i*.074,.25,370+i*21,.031,.23)
mix[-12000:]*=np.linspace(1,0,12000)[:,None]
write('/tmp/reino.wav',sr,(audio[:,None]*.95+mix).astype('float32'))
