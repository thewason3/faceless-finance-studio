from pathlib import Path
import numpy as np, subprocess,re
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
sr=48000
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','voz.mp3','-ar',str(sr),'-ac','1','-f','f32le','-']),np.float32)
n=3108
audio=np.pad(audio,(0,n*2000-len(audio)))
# Modulación local del diálogo, con transiciones cortas y duración idéntica.
for a,b,ratio in [(48.26,52.79,.927),(70.26,71.62,1.065),(102.29,105.07,.927),(109.59,111.71,.927),(118.47,122.43,1.045)]:
 y=audio[int(a*sr):int(b*sr)]
 data=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'rubberband=pitch={ratio}:pitchq=quality','-f','f32le','-'],input=y.tobytes())
 z=np.frombuffer(data,np.float32)[:len(y)]
 f=np.minimum(1,np.minimum(np.arange(len(z)),np.arange(len(z))[::-1])/1600)
 y[:len(z)]+=f*(z-y[:len(z)])
rng=np.random.default_rng(46)
fx=np.zeros((len(audio),2))
def sound(t,d,amp,low=80,high=520,kind='sweep',pan=0):
 a=int(t*sr);x=np.arange(round(d*sr))/sr
 env=np.sin(np.pi*x/d)**2
 tone=sosfilt(butter(2,[low,high],fs=sr,btype='band',output='sos'),rng.normal(size=len(x)))
 tone/=np.std(tone)
 if kind=='hit':
  env=np.exp(-x*7/d)*(1-np.exp(-850*x))
  tone+=1.53*np.sin(6.283*(47*x+3*(1-np.exp(-44*x))))
 if kind=='scan':
  tone=np.sin(6.283*(low*x+(high-low)*x*x/(2*d)))
 fx[a:a+len(x)]+=amp*(tone*env)[:,None]*[1-pan,1+pan]
for i in range(0,111,6):sound(i,8,.002,91,406)
for a in [.03,2.28,5.26,8.93,12.02,14.31,17.72,20.54,23.02,26.39,31.8,33.83,41.61,44.63,48.19,52.61,54.85,56.75,58.33,60.39,62.24,67.03,71.47,74.03,78.69,82.46,86.44,89.99,91.84,94.04,97.32,99.14,102.24,107.14,109.55,111.61]:
 sound(a,.51,.012,150,1180,pan=.25*np.sin(a))
for a in [2.56,16.19,31.97,37.64,44,49.66,60.73,69.99,72.06,81.1,94.27,102.54,109.8,111.85,122.74]:
 sound(a,1.07,.038,44,118,'hit')
for a in [.07,3.26,6.9,9.39,12.52,18.08,20.05,33.33,53.39,53.73,54.04,87.12,88.36,94.57,110.11]:
 sound(a,.37,.039,521,1106,'scan')
for a in [83.09,83.91,84.73,85.55,86.37]:sound(a,.109,.028,1210,1211,'scan')
for a in [27,45,62.56,97.63,114.89]:
 for i in range(5):sound(a+i*.259,.139,.029,167,837,'hit',.32*(-1)**i)
for a in [34.56,35.12,35.65,36.29,37.42,37.7,38.11,75.93,76.3,77.42,78.18,79.31,80.1]:
 sound(a,.24,.013,1050,4000,'hit')
mix=audio[:,None]+fx
# Cortar solo dentro de pausas al cambiar de plano, preservando el desenlace.
cuts=[]
for end in [2.63,5.59,9.19,14.63,18.12,20.90,23.35,26.74,32.14,34.13,36.90,38.34,41,44.95,46.08,48.48,52.98,60.75,62.53,63.94,67.41,74.4,82.86,90.30,94.32,97.57,99.54,102.59,105.38,107.42]:
 b=round((end-.094)*24)
 a=b-(6 if end in [62.53,63.94,99.54,102.59,105.38] else 3)
 cuts.append((a,b))
mask=np.ones(n,dtype=bool)
for a,b in cuts:
 mask[a:b]=False
 for pos in (a,b):
  k=pos*2000;mix[k-230:k+230]*=np.abs(np.arange(-230,230))[:,None]/230
write('/tmp/mercado.wav',sr,mix.reshape(n,2000,2)[mask].reshape(-1,2).astype('float32'))
Path('/tmp/selectmem').write_text("select='not("+'+'.join(f'between(n,{a},{b-1})' for a,b in cuts)+")',setpts=N/(24*TB),scale=1080:1920:flags=lanczos,ass=palabras.ass")
Path('/tmp/nframes').write_text(str(mask.sum()))
def timeline(t):
 return t-sum(max(0,min(b,t*24)-a) for a,b in cuts)/24
def timecode(t,srt=False):
 s=round(t*1000 if srt else t*100)
 m,r=divmod(s,60000 if srt else 6000)
 return f'00:{m:02}:{r//1000:02},{r%1000:03}' if srt else f'0:{m:02}:{r//100:02}.{r%100:02}'
ass=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voz,DejaVu Sans,93,&H00FFFFFF,&H00FFFFFF,&H0014090F,&H76050000,-1,0,0,0,103,100,0,0,1,8,4,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
out='';idx=0
for line in Path('voz.txt').read_text().splitlines():
 a,b,txt=line.split(' ',2)
 a,b=float(a),float(b)
 words=txt.split()
 wt=np.array([len(re.sub(r'[^a-záéíóúñ]','',word.lower()))**.72+.34 for word in words])
 starts=a+(b-a)*np.cumsum(np.r_[0,wt])/wt.sum()
 for j in range(1,len(starts)-1):
  mid=starts[j]
  span=min(.058,(starts[j+1]-mid)*.27,(mid-starts[j-1])*.28)
  samples=np.linspace(mid-span,mid+span,13)
  starts[j]=min(samples,key=lambda x:np.mean(abs(audio[int(sr*x)-480:int(sr*x)+480]))+.35*abs(x-mid))
 for word,left,right in zip(words,starts,starts[1:]):
  idx+=1
  l=timeline(left);r=timeline(right)
  out+=f'{idx}\n{timecode(l,True)} --> {timecode(r,True)}\n{word}\n\n'
  color=r'\c&H45E5FF&' if re.sub(r'\W','',word.lower()) in 'recuerdos recuerdo infancia oferta bicicleta mamá madre hospital olvidas jamás mía intercambios hijo usted ochocientos dólares recordarte hijo siempre felices'.split() else ''
  tag=r'{\pos(516,1376)\fscx94\fscy94\t(0,58,\fscx103\fscy100)'+color+'}'
  ass+=f'Dialogue: 0,{timecode(l)},{timecode(r)},Voz,,0,0,0,,{tag}{word}\n'
Path('guion.srt').write_text(out.rstrip()+'\n')
Path('palabras.ass').write_text(ass)
print(mask.sum(),idx)
