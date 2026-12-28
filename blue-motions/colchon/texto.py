import re
from pathlib import Path
from PIL import ImageFont
words=[(float(t),w) for t,w in re.findall(r'(\d+\.\d+) (\S+)',Path('timing.txt').read_text())]
groups='En este pueblo,|todos trabajan|menos yo.|Mi padre|es albañil,|mi madre tiene|una panadería.|Mi hermano|trabaja en un|supermercado.|Hasta mi perro|trabaja|detectando|sustancias|ilegales|en el aeropuerto.|Y yo tengo|23 años|y sigo buscando|mi verdadera|pasión.|No es que|sea flojo,|es que todavía|no encuentro|un trabajo|que no me quite|tiempo libre.|Fui mesero|durante|40 minutos.|Trabajé en|construcción|hasta que|descubrí|que había que|construir.|Incluso intenté|ser creador|de contenido.|Pero después|de subir|tres videos|y conseguir|siete visitas,|decidí que|YouTube|estaba|en mi contra.|Afortunadamente,|ayer encontré|un trabajo|que se adapta|perfectamente|a mis habilidades.|Soy modelo|de colchones.|Y empiezo|el lunes.|Si me despierto.'.split('|')
assert ' '.join(groups)==' '.join(w for _,w in words)
def tm(t):
 n=round(100*t);return '0:00:%02d.%02d'%(n//100,n%100)
def srt(t):return tm(t).replace('.',',').rjust(11,'0')+'0'
a=Path('../velocidad/titulos.ass').read_text().split('[Events]')[0]+'''[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def emit(start,end,string):
 global a
 a+=f'Dialogue: 0,{tm(start)},{tm(end)},Blue,,0,0,0,,{string}\n'
idx=0;sub=''
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',60)
for j,g in enumerate(groups):
 n=len(g.split());start=words[idx][0];end=min(words[idx+n][0] if idx+n<len(words) else 40.47,words[idx+n-1][0]+(1.18 if j==len(groups)-1 else .84))
 sub+=f'{j+1}\n{srt(start)} --> {srt(end)}\n{g}\n\n'
 text=g.strip('.,').upper();size=min(77,int(60*655/font.getlength(text)))
 y=982 if start<35 else 963
 for l in range(n):
  t=words[idx+l][0];e=words[idx+l+1][0] if l<n-1 else end
  prefix=r'{\an5\pos(351,%d)\fs%d\bord5\shad4}'%(y,size)
  line=' '.join((r'{\c&H41E8FF&}' if i==l else r'{\c&HFFFFFF&}')+w for i,w in enumerate(text.split()))
  emit(t,e,prefix+line)
 idx+=n
def tag(t,end,label,y,col='42F6FF',size=60,x=358):
 emit(t,end,r'{\an5\pos(%d,%d)\fs%d\c&H%s&\bord5\shad4\fscx72\fscy72\t(0,105,\fscx107\fscy107)\t(105,165,\fscx100\fscy100)\fad(45,80)}'%(x,y,size,col)+label)
tag(1.72,2.47,'¿YO?',222)
tag(7.94,9.49,'K-9',290,'F8FFFF',52,244)
tag(9.34,9.88,'!',331,'4364FF',113,485)
tag(11.63,12.42,"23",161,"41F6FF",88,463)
tag(19.13,19.94,'00:40:00',241)
tag(25.15,25.95,'● REC',259,'6161FF',48,233)
for k,t in enumerate([26.61,26.81,27.01]):
 tag(t,[26.81,27.01,28.96][k],str(k+1)+(' VIDEO' if not k else ' VIDEOS'),161,'FFFFFF',57)
for k in range(8):
 t=27.50+k*.093
 emit(t,t+.093 if k<7 else 28.98,r'{\an5\pos(358,239)\fs74\bord6\c&H41EAFF&}'+str(k)+' VISITAS')
tag(29.66,30.77,'¿?',218,'546BFF',90,532)
tag(32.83,34.04,'¡CONTRATADO!',202,'9CFF64',57)
tag(37.98,38.82,'LUNES',223,'FFFFFF',59)
for i in range(3):
 emit(38.78+i*.39,39.65+i*.39,r'{\an5\move(465,435,535,260)\fs60\bord4\frz-14\fad(100,170)\c&HFFFFFF&}Z')
Path('Blue.srt').write_text(sub);Path('titulos.ass').write_text(a)
