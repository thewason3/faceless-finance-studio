set -eu
python texto.py
python sonido.py
ffmpeg -y -loglevel error -i escena2.mp4 -i mezcla.wav -vf "gblur=sigma=0.47:steps=2,eq=saturation=1.035:contrast=1.015,ass=titulos.ass" -c:v libx264 -threads 4 -preset fast -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Blue_Colchones_V2.mp4
ffmpeg -loglevel error -xerror -i Blue_Colchones_V2.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames,channels,r_frame_rate -of compact Blue_Colchones_V2.mp4
ffmpeg -y -loglevel error -i Blue_Colchones_V2.mp4 -vf "select='eq(n,9)+eq(n,46)+eq(n,82)+eq(n,120)+eq(n,160)+eq(n,217)+eq(n,269)+eq(n,453)+eq(n,510)+eq(n,681)+eq(n,881)+eq(n,953)',scale=270:480,tile=4x3:padding=4:color=0x11172C" -frames:v 1 -q:v 2 Capturas_V2.jpg
