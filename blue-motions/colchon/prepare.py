import numpy as np,json,subprocess
a=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i','voz.mp3','-f','f32le','-ar','24000','-ac','1','-']),'f')
v=[]
for n in range(973):
 t=n/24
 x=-13 if t<6 else 6.
 w=0
 for start,d in [(10,6.5),(17.85,2.8),(22.96,2.85),(31,2.95)]:
  q=np.clip(t-start,0,d);r=.23
  x+=1.20*((q*q/(2*r)) if q<r else (q-r*.5 if q<d-r else d-r-(d-q)**2/(2*r)))
  w+=min(1,q/r,(d-q)/r)
 u=a[n*1000:n*1000+1000]
 v.append([x,w,min(1,float(np.sqrt(np.mean(u*u)))*5.8) if len(u) else 0])
open('motion.json','w').write(json.dumps(v))
