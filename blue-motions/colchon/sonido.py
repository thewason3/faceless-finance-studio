import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
import subprocess,json
fs=48000;total=973/24
rng=np.random.default_rng(19)
voice=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i','voz.mp3','-f','f32le','-ar',str(fs),'-ac','1','-']),'f')
a=np.zeros((round(fs*total),2));tune=a.copy()
def time(d):return np.arange(round(fs*d))/fs
def noise(t,l,h):
 v=sosfilt(butter(2,[l,h],btype='bandpass',fs=fs,output='sos'),rng.normal(size=len(t)));return v/v.std()
def osc(t,f):return np.sin(np.cumsum(np.broadcast_to(f,t.shape))*2*np.pi/fs)
def put(start,v,pan=0,track=a):
 n=int(start*fs)
 if n>=len(a):return
 end=min(n+len(v),len(a))
 track[max(n,0):end]+=v[max(-n,0):end-n,None]*np.sqrt(np.array([1-pan,1+pan])*.5)
def chime(start,f,g=.05,d=.34,p=0):
 t=time(d);put(start,g*(osc(t,f)+.24*osc(t,f*2.42)+.083*osc(t,f*3.17))*np.exp(-6*t/d)*(1-np.exp(-1040*t)),p)
def swish(start,d,g=.04,p=0):
 t=time(d);put(start,g*(noise(t,300,2100)*.5+noise(t,124,575))*(np.sin(np.pi*t/d)**3),p)
def knock(start,f=167,g=.08,p=0):
 t=time(.18);put(start,(noise(t,140,640)*.56+noise(t,700,3450)*.21+osc(t,f*(1+.9*np.exp(-90*t))))*g*np.exp(-34*t)*(1-np.exp(-2800*t)),p)
def plop(start,f,g=.07):
 t=time(.18);put(start,g*osc(t,f*(1.8-np.exp(-26*t)))*np.exp(-24*t)*np.sin(np.minimum(1,t*240)*np.pi/2))
# Original pizzicato and muted percussion
for i in range(19):
 beat=.466;start=i*beat*4
 chord=[[50,57,60,65,69],[43,55,59,62,69],[48,55,59,64,67],[45,52,55,60,64],[46,53,57,62,65],[45,52,55,61,64]][i%6]
 for k,m in enumerate([0,None,2,4,None,1,3,None] if i%2==0 else [0,3,None,1,0,None,4,2]):
  at=start+k*beat/2
  if 27.97<at<29.06 or 34.86<at:continue
  if m!=None:
   t=time(.45);f=440*2**((chord[m]-69)/12);tone=osc(t,f)+.47*osc(t,2*f)+.21*osc(t,3*f)
   put(at,(.066 if m==0 else .041)*tone*np.exp(-(9+2*m)*t)*(1-np.exp(-700*t)),.3*(-1)**k,tune)
  t=time(.17)
  if k in [0,4]:put(at,.061*osc(t,65+81*np.exp(-37*t))*np.exp(-24*t),0,tune)
  if k in [2,6]:put(at,.024*noise(t,990,6800)*np.exp(-46*t),.2,tune)
  if k%2:put(at,.012*noise(t,6000,11000)*np.exp(-66*t),-.46,tune)
t=time(total)
for p in [-.9,.9]:put(0,noise(t,118,860)*.0055*(1-np.clip((t-34)/2,0,1)),p)
for at in [.26,.43,.72,13.46,13.78,31.92,32.16]:
 t=time(.16);put(at,.022*osc(t,2380+640*np.sin(28*t))*np.sin(19.63*t)**3,-.58)
for at in [.08,2.34,3.74,5.31,6.98,10.29,17.8,20,23.3,31.12,35.33]:
 swish(at,1.32 if at<1 else .54,.032 if at<1 else .022)
for at in [3.21,3.81,20.52,21,22.68,23.14]:knock(at,130,.124)
for at in [4.51,4.63,6.28,6.82,9.31,9.45,18.67,19.2,25.28,26.68,26.87,27.04,32.84,33.01,33.19]:
 chime(at,1200 if at<7 else 816+400*(at%1),.081)
for at in [8.43,8.64,8.89,9.04]:
 t=time(.11);put(at,noise(t,1400,4210)*.028*np.sin(28.56*t)**2)
t=time(1.32);put(9.46,(.023*noise(t,110,750)+.036*osc(t,218-102*t))*np.sin(t*np.pi/1.32)**2,.55)
for i,(x,w,_) in enumerate(json.load(open('motion.json'))):
 if i and w>.56 and int((x+14)/.6)!=int((prev+14)/.6):knock(i/24,139,.048,.2*(-1)**int((x+14)/.6))
 prev=x
for at in [1.81,7.65,11.72,14.82,17.35,24.76]:plop(at,344)
for j in range(8):chime(27.5+.093*j,515+j*60,.044,.124)
t=time(.36);put(28.58,.073*osc(t,406-309*t/.36)*np.sin(t*np.pi/.36)**1.4)
for i in range(5):chime(19.91+.054*i,1150+i*575,.085,.32)
knock(36.29,85,.167);swish(36.1,.64,.038)
t=time(.58);put(36.31,.088*osc(t,194+96*np.sin(39*t)*np.exp(-3*t))*np.exp(-6*t))
swish(36.69,.7,.017)
for i in range(4):chime(37.99+i*.102,1984,.044,.28)
t=time(.54);put(39.94,(.049*osc(t,125-42*t)+.016*noise(t,240,940))*np.sin(t*np.pi/.54)**2*(.6+.4*osc(t,23)))
swish(10.30,.61,.022,-.25);swish(11.89,.65,.016,.25)
chime(10.41,1244,.056,.58,-.21);chime(10.61,932,.041,.59,.21)
v=np.pad(voice,(0,len(a)-len(voice)))
mix=.92*v[:,None]+a+tune*.77
mix=np.tanh(mix*1.14)*.945
write('mezcla.wav',fs,(mix*32760).astype('int16'))
