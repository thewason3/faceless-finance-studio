import numpy as np,subprocess as sp
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
sr=48000
n=1514*1600
def at(s):return int(sr*s)
def time(s):return np.arange(at(s))/sr
def stamp(t,m=100):
 t=round(t*m)
 return f'{t//(3600*m)}:{t//(60*m)%60:02}:{t//m%60:02}.'+str(t%m).zfill(len(str(m))-1)
lines=[a.split(' ',1) for a in open('voz.txt').read().splitlines()]
ass=open('titulos.ass','w')
srt=open('Blue500.srt','w')
print('''[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Blue,DejaVu Sans,58,&H00FFFFFF,&H00FFFFFF,&H0022130D,&HA0000011,-1,0,0,0,100,100,0,0,1,5,4,2,45,45,203,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text''',file=ass)
for i,(a,phrase) in enumerate(lines):
 a=float(a);b=float(lines[i+1][0]) if i+1<len(lines) else 50.46
 print(i+1,'0'+stamp(a,1000).replace('.',',')+' --> 0'+stamp(b,1000).replace('.',','),phrase,'',sep='\n',file=srt)
 txt=phrase.upper().split()
 txt[-1]=r'{\c&H47DDFF&}'+txt[-1]
 sz=min(65,round(942/len(phrase)))
 print('Dialogue: 0,'+stamp(a)+','+stamp(b)+r',Blue,,0,0,0,,{\fs%d\fscx92\fscy92\t(0,85,\fscx100\fscy100)\fad(30,38)}'%sz+' '.join(txt),file=ass)
ass.close();srt.close()
from pathlib import Path
p=Path('Blue500.srt');p.write_text(p.read_text().rstrip()+chr(10))
v=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','voz.mp3','-ar','48000','-ac','1','-f','f32le','-']),'f')
v=np.pad(v[:n],(0,max(n-len(v),0)))
print('voice',v.max(),v.std(),len(v))
M=np.zeros((n,2));rng=np.random.default_rng(521)
def sound(t,y,vol,pan=0):
 a=at(t);l=min(len(y),n-a)
 if l<1:return
 p=np.array(pan)+np.zeros(len(y))
 M[a:a+l]+=vol*y[:l,None]*np.stack([1-p[:l],1+p[:l]],1)
def noise(x,lo,hi):
 q=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=sr,output='sos'),rng.normal(size=len(x)))
 return q/q.std()
def whoosh(a,d,vol):
 t=time(d);u=t/d
 sound(a,(noise(t,70,460)+.21*noise(t,950,5200)+.45*np.sin(6.283*(238*t-68*t*u)))*np.sin(np.pi*u)**4,vol,(u-.5)*1.87)
def hit(a,vol,hz=72):
 t=time(.57)
 sound(a,(np.sin(6.283*(hz*t-1.8*np.exp(-49*t)))+.41*noise(t,185,887)*np.exp(-37*t)+.47*noise(t,2100,7840)*np.exp(-134*t))*np.exp(-11*t),vol)
def ping(a,hz,vol):
 t=time(.56);sound(a,np.sin(6.283*hz*t)*np.exp(-8*t),vol)
for a in [.267,2.15,5.98,7.37,9.13,11.55,13.39,18.26,24.57,25.75,26.51,27.61,29.91,32.3,34.11,39.1,42.22,44.9,45.7,48.17]:
 whoosh(a-.19,.38,.103 if a in [.267,9.13,24.57,45.7] else .037)
for a in [.267,9.13,24.57,45.7]:hit(a+.018,.18,55)
for a,b in [(.6,2.15),(6,8.97),(13.45,18.3),(25,29.8)]:
 for h in np.arange(a,b,.248 if a!=13.45 else .52):hit(h,.069,123)
for i in range(5):ping(3.94+i*.358,676-i*82,.048)
for i in range(8):ping(13.53+.586*i,1090,.026)
hit(18.3,.31,44)
t=time(1.7);sound(18.29,noise(t,88,2320)*np.exp(-4*t),.147)
for i in range(47):hit(18.3+rng.random()**2*1.21,.034,rng.uniform(90,540))
for h in [22.04,22.76,33.29,39.11,49.07]:
 for j in range(2):ping(h+.091*j,1180+446*j,.064)
t=time(1.38);sound(25.1,np.sin(6.28*(294*t-54*t*t))*.52+noise(t,75,430),.032,.3)
t=time(1.24);sound(26.48,noise(t,1250,6400)*np.sin(2.54*t),.041)
whoosh(27.21,2.92,.051)
for h in [37.53,38.32,48.39,48.97]:
 hit(h,.099,194);ping(h,765,.029)
t=time(1.19);sound(46.06,(noise(t,600,1930)+np.sin(6.28*(980*t-261*t*t)))*np.sin(np.pi*t/1.19),.036)
for j in range(2):
 t=time(18.04);sound(32.4,noise(t,300,1600)*(.42+.58*np.sin(t*.88)**2),.009,-.6+j*1.2)
# Original syncopated bass, percussion and bells
for j,a in enumerate(np.arange(.04,50,.24)):
 if 17.86<a<19.8 or 40.2<a<42.24 or 47.6<a<49:continue
 if j%2==0:
  t=time(.36);f=[73.42,98,65.41,87.31][j//8%4]*(1 if j%8!=6 else 1.5)
  sound(a,np.tanh(1.34*np.sin(f*6.283*t))*np.exp(-7*t),.058)
  if j%4==0:hit(a,.071,53)
  else:sound(a,noise(t,420,6100)*np.exp(-28*t),.031)
 else:
  t=time(.13);sound(a,noise(t,6200,11900)*np.exp(-54*t),.023)
 if j%16 in [0,3,6,9,10,14] and (a<17 or 23.8<a<32 or a>42):
  ping(a,[440,554.37,659.26,587.33,440,329.63][[0,3,6,9,10,14].index(j%16)],.022)
M+=v[:,None]*.147/max(.04,v.std())
M[-2400:]*=np.linspace(1,0,2400)[:,None]
write('mix.wav',sr,(np.tanh(M)*31500).astype('int16'))
