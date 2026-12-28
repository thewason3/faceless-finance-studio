set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python rotulos.py
python sonido.py
python optica.py | ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -framerate 30 -i - -i mezcla.wav -vf "ass=Diamante.ass" -af "volume=-0.9dB" -c:v libx264 -preset veryfast -threads 4 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Diamante.mp4
python ../../.agents/skills/blue-motions/scripts/verificar.py Diamante.mp4 Diamante.srt 1175/30 --fps 30 --size 1080x1920
ffmpeg -nostdin -v error -y -i Diamante.mp4 -vf "select='eq(n,4)+eq(n,52)+eq(n,94)+eq(n,146)+eq(n,227)+eq(n,285)+eq(n,331)+eq(n,387)+eq(n,431)+eq(n,467)+eq(n,519)+eq(n,566)+eq(n,636)+eq(n,739)+eq(n,814)+eq(n,858)+eq(n,898)+eq(n,932)+eq(n,962)+eq(n,1003)+eq(n,1022)+eq(n,1045)+eq(n,1139)+eq(n,1162)',scale=270:480,tile=6x4:padding=4:color=0x0b1426" -frames:v 1 -q:v 2 Planos.jpg
