from PIL import Image,ImageDraw,ImageFont
import subprocess
subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','2.32','-i','/tmp/golseg0.mp4','-frames:v','1','/tmp/golart.png'],check=True)
im=Image.open('/tmp/golart.png').convert('RGB')
d=ImageDraw.Draw(im,'RGBA')
for y in range(1050,1920):
 d.line((0,y,1080,y),(20,10,26,int(240*(y-1050)/870)))
for y,text,size,c in [(1315,'¿DE DÓNDE',86,'white'),(1415,'VENÍA',77,'#ffdc89'),(1542,'GOLIAT?',163,'#ffcd55')]:
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf',size)
 d.text((540,y),text,font=font,anchor='mm',stroke_width=9,stroke_fill='#200f1a',fill=c)
im.convert('RGB').save('portada.jpg',quality=95)
