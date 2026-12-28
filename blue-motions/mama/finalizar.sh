set -eo pipefail
python rotulos.py
python sonido.py
ffmpeg -nostdin -loglevel error -y -i master.tmp.mp4 -i mezcla.wav -vf "ass=Mama.ass" -af "volume=-1.4dB" -c:v libx264 -preset veryfast -threads 4 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Mama_Abuela.mp4
python ../../.agents/skills/blue-motions/scripts/verificar.py Mama_Abuela.mp4 Mama.srt 1106/30 --fps 30 --size 1080x1920
ffmpeg -nostdin -v error -y -i Mama_Abuela.mp4 -vf "select='eq(n,15)+eq(n,49)+eq(n,82)+eq(n,137)+eq(n,205)+eq(n,252)+eq(n,297)+eq(n,355)+eq(n,414)+eq(n,451)+eq(n,543)+eq(n,606)+eq(n,675)+eq(n,761)+eq(n,799)+eq(n,853)+eq(n,924)+eq(n,969)+eq(n,1017)+eq(n,1081)',scale=270:480,tile=5x4:padding=4:color=0x0b1426" -frames:v 1 -q:v 2 Planos.jpg
