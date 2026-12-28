import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
rng=np.random.default_rng(147)
fs=48000
out=np.zeros((5*fs,2))
def time(d): return np.arange(round(d*fs))/fs
def band(t,lo,hi):
 a=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=fs,output='sos'),rng.standard_normal(t.size))
 return a/a.std()
def put(t0,a,pan=0):
 i=int(t0*fs);j=i+len(a)
 if i>=len(out) or j<=0:return
 mix=a[:,None]*np.sqrt(np.array([1-pan,1+pan]).T*.5)
 out[max(0,i):min(j,len(out))]+=mix[max(0,-i):min(len(a),len(out)-i)]
def tone(t,f):
 return np.sin(2*np.pi*np.cumsum(np.broadcast_to(f,t.shape))/fs)
t=time(5)
for p in [-.91,.91]:
 put(0,band(t,140,1900)*.018+band(t,100,440)*.029+band(t,1800,9000)*.003,p)
for at,pan in [(1.21,-.7),(4.26,.72)]:
 u=t-at;env=1/(1+u*u*3.5)
 f=93-18*np.tanh(u*4)
 put(0,env*(.035*band(t,280,1470)+.041*tone(t,f)+.013*tone(t,2.01*f)+.013*band(t,1110,4400)),pan)
# Talón, punta, fricción de la suela
t=time(.32)
for i in range(11):
 at=i*.495+.009;pan=(-1)**(i+1)*.16
 f=rng.uniform(112,139)
 hit=(1-np.exp(-t*2400))*np.exp(-t*34)
 a=(tone(t,f+92*np.exp(-t*67))*.4+band(t,140,440)*.23+band(t,800,3200)*.12)*hit
 b=.103*band(t,730,6200)*np.exp(-t*43)+.045*band(t,500,1800)*np.exp(-t*22)
 put(at,a,pan);put(at+.053,b,pan);put(at+.044,a*.097,-pan)
 put(at-.137,band(t,700,4750)*.025*np.exp(-((t-.063)/.05)**2),pan)
for at in [.18,.31,.54,3.95,4.11]:
 t=time(.143);put(at,.042*tone(t,2600+830*np.sin(t*29)+rng.uniform(-240,140))*np.sin(22*t)**3,-.69)
t=time(2.28)
put(1.65,band(t,1200,7200)*(.017+.028*np.sin(18.2*t)**4)*np.sin(np.pi*t/2.28)**2,np.tanh((t-1.1)*2)*.84)
# Reacción y tintineo
t=time(.64)
put(2.53,.104*tone(t,360+600*np.tanh(11*t))*np.exp(-((t-.084)/.052)**2))
for f,g in [(1583,.114),(3965,.05),(6125,.023)]:
 put(2.76,g*tone(t,f)*np.exp(-7*t)*(1-np.exp(-1200*t)),-.24)
out*=np.minimum(1,np.minimum(time(5)*100,(5-time(5))*19))[:,None]
write('audio.wav',fs,(out/abs(out).max()*28000).astype('int16'))
