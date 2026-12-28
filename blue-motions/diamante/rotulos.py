from pathlib import Path
import re
from PIL import ImageFont
words=[(float(t),w) for t,w in re.findall(r'(\d+\.\d+) (\S+)',Path('tiempos.txt').read_text())]
corrections={0.0:0.12,2.58:2.72,5.72:5.77,10.30:10.32,15.12:15.09,21.92:22.08,25.42:25.47,27.64:28.19,29.30:29.42,30.94:31.18,33.18:33.22,36.58:36.64}
words=[(31.81 if w=='directamente' else corrections.get(t,t),w) for t,w in words]
groups='Este hombre|robó un diamante|de 10 millones|de dólares|y para evitar|que lo arrestaran,|decidió|convertirse|en un maniquí.|Se quitó la ropa,|se puso un traje|de exhibición|y permaneció|completamente|inmóvil.|Cuando llegó|la policía,|uno de los agentes|pasó justo|frente a él|sin darse cuenta.|Durante|40 minutos,|los policías|registraron|toda la tienda.|Incluso revisaron|el conducto|de ventilación|donde había|escondido su ropa.|Pero cuando|estaban a punto|de marcharse,|Blue notó|algo extraño.|Todos los|maniquíes tenían|los dedos|de las manos|unidos.|Excepto uno.|Así que sacó|las llaves|de su bolsillo|y se las lanzó|directamente|a la cara.|Por puro reflejo,|el hombre|las atrapó.|Y segundos|después,|esas mismas|manos|terminaron|esposadas.'.split('|')
def letters(a):return re.sub(r'\W+','',a.lower())
def stamp(t):
 n=round(100*t);return '0:00:%02d.%02d'%(n//100,n%100)
def srt(t):return stamp(t).replace('.',',').zfill(11)+'0'
ass=Path('../colchon/titulos.ass').read_text().split('Dialogue:')[0]
def emit(t,e,msg):
 global ass
 ass+=f'Dialogue: 0,{stamp(t)},{stamp(e)},Blue,,0,0,0,,{msg}\n'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',54)
emit(15.07,16.47,r'{\an7\pos(48,146)\fs38\bord3\shad2\c&HFFFFFF&}CAM 03    •    21:40')
emit(15.07,16.47,r'{\an7\pos(48,194)\fs32\bord2\shad1\c&H3434FF&}● REC')
index=0;sub=''
for j,g in enumerate(groups):
 n=len(g.split());part=words[index:index+n]
 assert letters(g)==letters(' '.join(w for _,w in part)),g
 t=part[0][0];end=words[index+n][0] if index+n<len(words) else 38.71
 end=min(end,part[-1][0]+.79)
 if g=='unidos.':end=27.82
 sub+=f'{j+1}\n{srt(t)} --> {srt(end)}\n{g}\n\n'
 text=g.rstrip('.,').upper();size=min(82,int(54*659/font.getlength(text)))
 for i,(a,word) in enumerate(part):
  b=part[i+1][0] if i+1<n else end
  y=270 if 26.3<t<29 else 981
  start=r'{\an5\pos(349,%d)\fs%d\bord5\shad4}'%(y,size)
  if 28.1<=a<29:start=r'{\an5\pos(352,270)\fs%d\bord6\shad5\fscx85\fscy85\t(0,85,\fscx100\fscy100)}'%min(94,size+6)
  line=' '.join((r'{\c&H3BDAFF&}' if l==i else r'{\c&HFFFFFF&}')+u for l,u in enumerate(text.split()))
  emit(a,b,start+line)
 index+=n
assert index==len(words)
Path('Diamante.srt').write_text(sub.rstrip()+'\n');Path('Diamante.ass').write_text(ass)
