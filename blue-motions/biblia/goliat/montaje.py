from pathlib import Path
from PIL import ImageFont
lines="""0 Todos conocemos
.83 la historia
1.36 de David y Goliat.
2.79 Pero ¿alguna vez
3.54 te preguntaste
4.25 de dónde salió
5.04 aquel gigante?
6.55 La Biblia cuenta
7.39 que Goliat medía
8.31 casi tres metros
9.23 de altura.
10.51 Pero hay algo
11.21 todavía
11.72 más extraño…
13.38 Antes del diluvio,
14.56 el Génesis
15.19 menciona
15.64 la existencia
16.26 de gigantes
16.98 conocidos como
17.85 nefilim.
18.86 Generaciones después,
20.06 los exploradores
20.94 de Moisés
21.57 afirmaron haber
22.29 visto gigantes
23.15 entre los anaquitas.
24.57 Aunque la Biblia
25.23 advierte
25.68 que difundieron
26.42 falsos rumores.
27.57 Y aquí viene
28.16 lo sorprendente…
29.39 Goliat provenía
30.36 de una ciudad
30.99 llamada Gat.
32.06 Y en esa misma
32.84 ciudad,
33.31 la Biblia describe
34.24 a otro hombre
35.16 de enorme estatura
36.88 que tenía
37.39 seis dedos
38.05 en cada mano
38.89 y seis en cada pie.
40.05 Veinticuatro dedos
41.15 en total.
41.93 Entonces…
42.98 ¿existía alguna
43.76 conexión entre
44.62 Goliat
45.24 y los antiguos
45.94 nefilim?
46.55 La Biblia
47.06 no lo confirma.
47.89 Pero aquella ciudad
48.88 guardaba más
49.69 de un gigante."""
cues=[(float(l.split(' ',1)[0]),l.split(' ',1)[1]) for l in lines.splitlines()]
refs=[
(0,2.66,'1 Samuel 17,49',''),
(2.79,6.27,'1 Samuel 17,4-7','«un casco de bronce»'),
(6.48,10.37,'1 Samuel 17,4','«medía casi tres metros de altura»'),
(13.31,18.81,'Génesis 6,4','«había en la tierra gigantes»'),
(18.87,21.53,'Números 13,1-3',''),
(21.55,24.54,'Números 13,33','Según los exploradores'),
(24.55,27.51,'Números 13,32','«falsos rumores»'),
(29.38,32.1,'1 Samuel 17,4','«Goliat, de Gat»'),
(32.14,36.83,'2 Samuel 21,20','«un hombre de enorme estatura»'),
(36.88,41.88,'2 Samuel 21,20','«seis dedos en cada mano y seis en cada pie»'),
(47.92,51.5,'2 Samuel 21,20-22','Gat')]
def stamp(t,srt=False):
 return ('00:00:%06.3f'%t).replace('.',',') if srt else '0:00:%05.2f'%t
def wrap(text,maxw,size):
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
 if '\n' in text or font.getlength(text)<maxw:return text
 opts=[(max(font.getlength(text[:i]),font.getlength(text[i+1:])),i) for i,c in enumerate(text) if c==' ']
 if not opts:return text
 i=min(opts)[1]
 return text[:i]+'\n'+text[i+1:]
ass=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voz,DejaVu Sans,91,&H00FFFFFF,&H00FFFFFF,&H0018090F,&H66080000,-1,0,0,0,100,100,0,0,1,8,4,5,0,0,0,1
Style: Cap,DejaVu Serif,61,&H007ADFFF,&H00FFFFFF,&H0018090F,&H80090000,-1,0,0,0,100,100,0,0,1,3,1,5,0,0,0,1
Style: Cita,DejaVu Sans,50,&H00FFFFFF,&H00FFFFFF,&H0018090F,&H80090000,-1,0,0,0,100,100,0,0,1,3,1,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def emit(a,b,st,msg):
 global ass
 ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},{st},,0,0,0,,'+msg.replace('\n',r'\N')+'\n'
out=''
for j,(a,msg) in enumerate(cues):
 b=min(cues[j+1][0] if j+1<len(cues) else 51.5,a+1.49)
 out+=f'{j+1}\n{stamp(a,True)} --> {stamp(b,True)}\n{msg}\n\n'
 color=r'\c&H45DBFF&' if any(k in msg.lower() for k in ['diluvio','gigantes','nefilim','ángeles','humanos','violencia','extraño','posible','goliat','gat','seis','veinticuatro','confirma','tres metros','rumores']) else ''
 emit(a,b,'Voz',r'{\pos(516,1455)\fscx90\fscy90\t(0,95,\fscx100\fscy100)'+color+'}'+wrap(msg.upper(),805,78))
for a,b,title,quote in refs:
 emit(a,b,'Cap',r'{\pos(540,192)\fad(80,80)}'+title)
 if quote:emit(a,b,'Cita',r'{\pos(540,283)\fad(80,80)}'+wrap(quote,872,43))
Path('guion.srt').write_text(out.rstrip()+'\n')
Path('rotulos.ass').write_text(ass)
