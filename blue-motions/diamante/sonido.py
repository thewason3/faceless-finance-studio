import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
import subprocess
R=48000;frames=1175
rng=np.random.default_rng(2631)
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
# Original score. Short low pulses, detuned glass and a narrowing clock.
def pluck(at,f,d,v,pan=0):
 t=time(d)
 put(at,v*np.sin(np.pi*t/d)**.33*np.exp(-3.5*t/d)*(tone(t,f)+.35*tone(t,2*f)+.17*tone(t,3.006*f)),pan,music)
for a,b,step,root in [(0,5.55,.29,73.42),(5.78,10.2,.29,65.406),(10.28,14.82,.286,55),(15.07,22,.25,73.42),(22,25.37,.34,87.3),(25.45,27.7,.26,55),(29.39,31.56,.218,65.406),(35.5,38.55,.26,73.42)]:
 for j,at in enumerate(np.arange(a,b-.09,step)):
  if j%2==0:pluck(at,root*(1 if j%8!=6 else 1.05946),step*2,.126)
  pluck(at,root*[4,6,8,4,4,6,8.475,6][j%8],step*.86,.047,(-1)**j*.43)
  t=time(.05);put(at,.014*band(t,2500,7800)*np.exp(-95*t),.35*(-1)**j,music)
 t=time(b-a)
 put(a,.025*(tone(t,2.004*root)+tone(t,3*root)+tone(t,4.23*root))*np.sin(t*np.pi/(b-a))**.65,-.26,music)
def clink(at,v=.08):
 for i,f in enumerate([2351,3850,1498,2970]):
  ding(at+i*.023,f,v*(.74**i),.24)
def hit(at):
 t=time(.69);put(at,.24*tone(t,46+102*np.exp(-22*t))*np.exp(-6*t))
 thud(at)
hit(.02);ding(.04,1620,.094);air(.37,.43);clink(.614);ding(1.54,1220)
for j in range(3):
 t=time(.183);put(2.65+j*.343,.047*tone(t,838+81*np.sin(31*t))*np.sin(np.pi*t/.183)**.4,-.34)
air(3.79,.39);thud(4.1);air(5.56,.54,.03);air(6.17,1,.072);thud(7.15)
for j in [7.5,7.87,8.2]:thud(j,108,.059)
hit(8.28)
t=time(1.9)
put(10.02,.069*tone(t,684+194*np.sin(9*t)-53*t)*np.sin(np.pi*t/1.9)**1.6,.37)
put(10.17,.093*band(t,46,192)*np.sin(np.pi*t/1.9)**1.5,-.37)
thud(11.56,74,.18)
for j in range(8):thud(11.72+j*.26,87,.073,-.68+.17*j)
for a in [13.77,14.47,27.79,32.98,33.69]:
 thud(a,62,.161);thud(a+.151,57,.096)
slide(15.043,1200,-470,.052)
for j in range(6):thud(15.08+j*.252,750,.045)
for j in range(4):air(16.482+j*.49,.46,.028,(-1)**j*.33)
t=time(3.37);put(18.46,.023*band(t,140,352)*np.sin(np.pi*t/3.37),-.29)
clink(18.871);slide(19.04,379,240,.035);thud(19.91)
air(20.24,.87);hit(20.72)
for i in range(5):thud(22.12+i*.354,100,.062)
air(23.66,.32,.05);ding(24.23,793,.087)
for a in [25.38,26.24,27.95]:air(a-.122,.231,.052);thud(a)
hit(28.14)
air(29.52,.36,.05);clink(29.92);clink(30.49,.047);air(31.07,.56,.087);clink(31.54)
t=time(2.89);put(31.63,.057*(tone(t,191+130*t)+.51*tone(t,237+138*t)+band(t,273,1490))*np.sin(.5*np.pi*t/2.89)**3)
air(34.03,.571,.064);hit(34.59);clink(34.621,.14)
air(35.29,.41);ding(36.443,1152,.059)
for i in range(5):thud(37.558+i*.067,443,.089)
clink(37.94,.108);hit(37.978)
for i,f in enumerate([293.66,440,587.33]):ding(38.29+i*.052,f,.087)
v=np.pad(voice,(0,len(fx)-len(voice)))
mix=np.tanh(.953*v[:,None]+fx+.88*music)*.96
mix[-2400:]*=np.linspace(1,0,2400)[:,None]
write('mezcla.wav',R,(mix*32767).astype('int16'))
