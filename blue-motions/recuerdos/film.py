import escena as sc
from escena import *
def frame(t):
 sc.t=t;S.clear()
 S.set_sky((.43,.16,.51),(.028,.061,.19),(.19,.13,.39))
 if t<32.09:sc.intro()
 else:
  from historia import relato
  relato(t)
 B(0,0,0,113,113,113,(-1,0,0))
 return S.draw(bloom=.21)
if preview:
 times=list(map(float,sys.argv[2:]))
 strip=Image.new('RGB',(W*5,H*ceil(len(times)/5)))
 for j,x in enumerate(times):strip.paste(frame(x),(j%5*W,j//5*H))
 strip.resize((900,320*ceil(len(times)/5))).save('/tmp/muestra.jpg',quality=93)
else:
 a,b=map(int,sys.argv[1:])
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p',f'/tmp/mem{a}.mp4'],stdin=subprocess.PIPE) as proc:
  for k in range(a,b):
   proc.stdin.write(frame(k/24).tobytes())
   if k%100==0:print(k,flush=True)
 assert proc.returncode==0
