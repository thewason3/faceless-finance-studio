set -e
python ../../../.agents/skills/blue-motions/scripts/verificar.py Blue500_V2.mp4 ../Blue500.srt 1514/30 --fps 30 --size 1080x1920
ffmpeg -v error -y -i Blue500_V2.mp4 -vf "select='eq(n,0)+eq(n,44)+eq(n,131)+eq(n,211)+eq(n,429)+eq(n,531)+eq(n,587)+eq(n,628)+eq(n,694)+eq(n,769)+eq(n,808)+eq(n,857)+eq(n,975)+eq(n,1004)+eq(n,1105)+eq(n,1144)+eq(n,1370)+eq(n,1412)+eq(n,1453)+eq(n,1493)',scale=270:480,tile=5x4:padding=3:color=0x0C1831" -frames:v 1 -q:v 2 Planos.jpg
