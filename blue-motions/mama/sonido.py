import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
import subprocess
R=48000;frames=1106
rng=np.random.default_rng(112)
voice=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','voz.mp3','-ar',str(R),'-ac','1','-f','f32le','-']),'f')
fx=np.zeros((1600*frames,2));music=fx.copy()
def time(s):return np.arange(round(R*s))/R
def tone(t,f):return np.sin(2*np.pi*np.cumsum(np.broadcast_to(f,t.shape))/R)
def band(t,a,b):
 v=sosfilt(butter(2,[a,b],fs=R,btype='bandpass',output='sos'),rng.standard_normal(len(t)));return v/v.std()
def put(at,s,p=0,track=fx):
 i=round(at*R);n=min(len(s),len(track)-i)
 if n>0:track[i:i+n]+=s[:n,None]*np.sqrt(np.array([1-p,1+p])*.5)
def ding(at,f=982,v=.088,p=0):
 t=time(.54);put(at,v*(tone(t,f)+.29*tone(t,2.71*f))*np.exp(-10*t)*(1-np.exp(-1900*t)),p)
def thud(at,f=97,v=.13,p=0):
 t=time(.262);put(at,v*(tone(t,f+69*np.exp(-43*t))+.41*band(t,130,790)+.14*band(t,870,5600))*np.exp(-29*t)*(1-np.exp(-1400*t)),p)
def air(at,d=.31,v=.04,p=0):
 t=time(d);put(at,v*band(t,170,1170)*np.sin(t*np.pi/d)**3,p)
def slide(at,f=330,up=240,v=.069):
 t=time(.26);put(at,v*tone(t,f+up*(1-np.exp(-12*t)))*np.exp(-8*t)*(1-np.exp(-900*t)))
# Pizzicato original, marimba, bajo y percusión de madera.
for bar in range(23):
 chord=[[50,57,65,69,76],[43,55,62,67,71],[48,55,64,69,74],[45,52,61,67,72],[46,53,62,65,69],[45,52,61,64,70]][bar%6]
 for n,j in enumerate(([0,3,None,2,1,None,4,2],[0,None,3,None,2,4,3,None],[0,None,1,2,None,3,2,None])[bar%3]):
  a=bar*1.664+.208*n
  if 25.53<a<29.26 or 32.81<a<33.2 or a>35.92:continue
  if 19.16<a<24.1 and n%2:continue
  if j!=None:
   f=440*2**((chord[j]-69)/12)
   if 19.16<a<25:f*=.5
   t=time(.49)
   y=tone(t,f)+.34*tone(t,2.017*f)+.19*tone(t,3.03*f)
   put(a,y*(1-np.exp(-490*t))*np.exp(-(9+3*j)*t)*(.075 if j==0 else .046),.31*(-1)**j,music)
  t=time(.215)
  if n%4==0:put(a,.092*tone(t,59+93*np.exp(-46*t))*np.exp(-20*t),0,music)
  if n%4==2:put(a,(.059*tone(t,422)+.036*band(t,861,4700))*np.exp(-41*t),.37,music)
  if n%2:put(a,.018*band(t,5700,12200)*np.exp(-50*t),-.51,music)
t=time(5.65)
put(0,.009*band(t,127,2700),-.6)
for i in range(22):thud(.035+i*.086,140+i%4*39,.062 if i%3 else .084,(-1)**i*.61)
for at in [.82,2.12,3.32,5.47,7.73,9.12,10.42,12.87,14.32,15.53,18.92,21.47,24.17,29.04,30.42,31.29,32.93,34.14,35.04]:air(at,.31,.033)
for at in [1.81,5.13,8.02,13.39,18.39,27.64,28.16,33.24,35.85]:thud(at,64,.192)
for at in [2.47,6.3,8.39,13.37,15.94,20.58,23.83,28.26]:slide(at,476,-319)
for at in [4.41,4.54,9.73,9.88,19.54,19.68,30.88,32.45,32.56,35.36,35.49]:ding(at,1257+117*int(at)%531,.062)
t=time(1.11)
put(4.241,.026*tone(t,571+212*np.sin(11*t))*np.sin(np.pi*t/1.11)**2,-.6)
for at in [5.86,33.12]:
 t=time(.57);put(at,.041*(tone(t,242+217*t+32*np.sin(t*41))+.42*band(t,145,700))*np.sin(t*np.pi/.57)**2);thud(at+.47,87,.128)
for at in [6.57,6.91,7.28,7.75,9.48,29.44,30.56,31,31.45,33.64,34.06,34.32]:thud(at,121,.08)
for j in range(6):
 at=10.702+j*.379;air(at,.341,.054,(-1)**j*.39)
 t=time(.22);put(at,.032*tone(t,499+255*np.sin(t*12))*np.sin(t*np.pi/.22)**2)
for at in [13.16,15.41,35.168]:
 t=time(.369);put(at,.048*band(t,2200,6800)*np.sin(np.pi*t/.369)**2*(.61+.39*tone(t,29)))
for i in range(3):
 at=25.984+.219*i
 t=time(.27);put(at,(.18*tone(t,145)+.12*tone(t,309)+.083*band(t,230,1560))*np.exp(-20*t)*(1-np.exp(-2800*t)),.19)
 thud(at,104,.178)
t=time(.63);put(26.89,.026*band(t,140,1250)*np.sin(np.pi*t/.63)**2)
for j in range(3):
 t=27.58+.097*(j+1);put(t,voice[int(27.58*R):int(28.59*R)]*.117/(j+1),(-1)**j*.44)
slide(29.29,225,574)
t=time(1.44);put(31.632,.022*band(t,1300,5710)*np.sin(t*np.pi/1.44)**.6,.48)
for j in range(8):ding(31.711+j*.16,2040+120*j,.036,.41)
for i,f in enumerate([146,220,293,370]):ding(33.23+i*.071,f,.131)
for i,f in enumerate([659,990,1320]):ding(35.94+i*.119,f,.099)
v=np.pad(voice,(0,len(fx)-len(voice)))
mix=np.tanh(.995*v[:,None]+fx+.77*music)*.96
mix[-1440:]*=np.linspace(1,0,1440)[:,None]
write('mezcla.wav',R,(mix*32767).astype('int16'))
