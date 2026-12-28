from pathlib import Path
import re
from PIL import ImageFont
words=[(float(t),w) for t,w in re.findall(r'(\d+\.\d+) (\S+)',Path('tiempos.txt').read_text())]
corrections={2.4:2.51,3.34:3.5,6.08:6.32,10.5:10.89,11.88:12.02,15.12:15.28,16.36:16.69,27.66:27.57,28.4:29.03,29.18:29.2}
words=[(corrections.get(t,t),w) for t,w in words]
groups='En este pueblo|todos le tienen|miedo a mi mamá,|incluido mi papá.|Y eso que|mi papá es|el jefe|de la policía.|Una vez,|un ladrón|entró a|nuestra casa.|Mi mamá|lo encontró|caminando|sobre el piso|recién trapeado|y terminó|limpiando|toda la casa.|Cuando tengo|malas|calificaciones,|mi papá|me ayuda|a esconderlas|porque sabe|que también|le van a pegar|un grito|a él.|Pero ayer|descubrí algo|que jamás|imaginé.|Existe|una persona|a la que|incluso mi mamá|le tiene miedo.|Estábamos|almorzando|cuando alguien|golpeó|la puerta|y gritó…|¡María|del Carmen!|Mi mamá|se levantó|inmediatamente,|escondió|el celular|y empezó|a lavar|los platos.|Era mi abuela.|Y mi papá|aprovechó|para contarle|todo.'.split('|')
def letters(a):return re.sub(r'\W+','',a.lower())
def stamp(t):
 n=round(100*t);return '0:00:%02d.%02d'%(n//100,n%100)
def srt(t):return stamp(t).replace('.',',').zfill(11)+'0'
ass=Path('../colchon/titulos.ass').read_text().split('Dialogue:')[0]
def emit(t,e,msg):
 global ass
 ass+=f'Dialogue: 0,{stamp(t)},{stamp(e)},Blue,,0,0,0,,{msg}\n'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',54)
index=0;sub=''
for j,g in enumerate(groups):
 n=len(g.split());part=words[index:index+n]
 assert letters(g)==letters(' '.join(w for _,w in part)),g
 t=part[0][0];end=words[index+n][0] if index+n<len(words) else 36.67
 end=min(end,part[-1][0]+.79)
 if g=='del Carmen!':end=28.87
 if g=='y gritó…':end=27.28
 sub+=f'{j+1}\n{srt(t)} --> {srt(end)}\n{g}\n\n'
 text=g.rstrip('.,').upper();size=min(82,int(54*659/font.getlength(text)))
 for i,(a,word) in enumerate(part):
  b=part[i+1][0] if i+1<n else end
  y=981 if not 9.35<t<10.6 else 935
  start=r'{\an5\pos(349,%d)\fs%d\bord5\shad4}'%(y,size)
  if 27.5<=a<28.9:start=r'{\an5\pos(352,946)\fs%d\bord6\shad5\fscx85\fscy85\t(0,85,\fscx100\fscy100)}'%min(94,size+6)
  line=' '.join((r'{\c&H3BDAFF&}' if l==i else r'{\c&HFFFFFF&}')+u for l,u in enumerate(text.split()))
  emit(a,b,start+line)
 index+=n
assert index==len(words)
Path('Mama.srt').write_text(sub.rstrip()+'\n');Path('Mama.ass').write_text(ass)
