from pathlib import Path
a=Path('../titulos.ass').read_text()
def ts(t):
 n=round(t*100);return '0:00:%02d.%02d'%(n//100,n%100)
def tag(t,end,caption,y=165,size=59,color='44E6FF'):
 global a
 a+=f'Dialogue: 1,{ts(t)},{ts(end)},Blue,,0,0,0,,{{\\an5\\pos(359,{y})\\fs{size}\\bord5\\shad4\\c&H{color}&}}{caption}\n'
tag(0,2.15,'500 KM/H',139,76)
tag(3.91,5.66,'CEREBRO',135,45,'FFFFFF')
for i in range(6):tag(3.91+i*.29,3.91+(i+1)*.29,f'{i} %',203,64)
for i in range(30):tag(6.8+i/30,6.8+(i+1)/30,f'{round(i*138.89/30)} m',182,65)
tag(7.8,9.16,'139 m  /  1 s')
tag(11.72,13.32,'0,25 s',136,69)
tag(13.42,18.21,'CÁMARA LENTA',113,36,'FFFFFF')
for i in range(35):
 tag(13.42+i*.136,13.42+(i+1)*.136,f'{i+1} m',186,66)
tag(33.09,34.22,'$100',158,68,'9FFF89')
tag(34.75,35.74,'100 m')
tag(36.23,37.18,'87 AÑOS',148,55,'FFFFFF')
tag(42.73,44.86,'META',203,57)
tag(45.96,47.84,'+35 m',144,74,'5660FF')
tag(49.09,50.43,'+$100',150,64,'89FF92')
Path('carrera.ass').write_text(a)
