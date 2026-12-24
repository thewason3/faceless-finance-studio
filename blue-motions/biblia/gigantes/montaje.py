from pathlib import Path
from PIL import ImageFont
lines="""0 Antes del diluvio,
1.04 la Biblia menciona
1.95 que existieron
2.65 gigantes
3.25 en la Tierra.
4.64 Pero…
5.85 ¿de dónde salieron?
7.73 En el capítulo seis
8.82 del Génesis
9.56 se cuenta que
10.15 los hijos de Dios
11.12 vieron que las hijas
12.05 de los hombres
12.76 eran hermosas
13.75 y tomaron esposas
14.78 entre ellas.
16.06 Y entonces aparece
17.26 uno de los mayores
18.23 misterios
18.84 de la Biblia…
19.91 Los nefilim.
21.64 Algunos interpretan
22.75 que aquellos
23.35 hijos de Dios
24.04 eran ángeles caídos.
25.84 Otros creen
26.62 que eran
27.16 seres humanos.
28.35 La Biblia describe
29.4 a los poderosos
30.17 de aquella época
30.99 como hombres
31.65 de gran renombre.
32.92 Pero mientras tanto,
33.87 la Tierra se llenaba
34.95 de violencia.
35.77 Y Dios decidió
36.49 enviar un diluvio.
37.42 Sin embargo,
38.06 hay algo todavía
39.17 más extraño…
40.91 Generaciones
41.59 después del diluvio,
42.66 los exploradores
43.57 enviados por Moisés
44.96 aseguraron haber
45.72 visto nefilim
46.61 otra vez.
47.64 ¿Cómo era posible?"""
cues=[(float(l.split(' ',1)[0]),l.split(' ',1)[1]) for l in lines.splitlines()]
refs=[
(0,4.37,'Génesis 6,4',''),
(7.69,15.67,'Génesis 6,1-2','«los hijos de Dios vieron que estas eran hermosas»'),
(16.04,21.42,'Génesis 6,4','«había en la tierra gigantes»'),
(21.6,28.21,'Interpretaciones','¿Quiénes eran los hijos de Dios?'),
(28.32,32.83,'Génesis 6,4','«los héroes famosos de la antigüedad»'),
(32.9,35.75,'Génesis 6,11-13',''),
(35.77,38.15,'Génesis 6,17-18',''),
(38.17,40.75,'Génesis 7,17-18','«el arca flotaba en la superficie»'),
(40.86,43.54,'Números 13,1-3',''),
(43.55,46.18,'Números 13,32','El texto habla de «falsos rumores».'),
(46.18,49,'Números 13,33','Los exploradores dijeron\n«Vimos a los gigantes»')]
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
 b=min(cues[j+1][0] if j+1<len(cues) else 49,a+1.49)
 out+=f'{j+1}\n{stamp(a,True)} --> {stamp(b,True)}\n{msg}\n\n'
 color=r'\c&H45DBFF&' if any(k in msg.lower() for k in ['diluvio','gigantes','nefilim','ángeles','humanos','violencia','extraño','posible','misterios']) else ''
 emit(a,b,'Voz',r'{\pos(516,1395)\fscx90\fscy90\t(0,95,\fscx100\fscy100)'+color+'}'+wrap(msg.upper(),805,78))
for a,b,title,quote in refs:
 emit(a,b,'Cap',r'{\pos(540,192)\fad(80,80)}'+title)
 if quote:emit(a,b,'Cita',r'{\pos(540,283)\fad(80,80)}'+wrap(quote,872,43))
Path('guion.srt').write_text(out.rstrip()+'\n')
Path('rotulos.ass').write_text(ass)
