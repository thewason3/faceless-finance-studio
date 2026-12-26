set -euo pipefail
cd "$(dirname "$0")"
source ./env
$py sonido.py
out=../../videos/Blue_Mentira
ffmpeg -v error -y -i /tmp/peso-silent.mp4 -i /tmp/peso-mix.wav -c:v copy -af 'alimiter=limit=0.89:level=0:latency=1' -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -v error -y -i "$out.mp4" -vf scale=540:960:flags=lanczos -c:v libx264 -crf 19 -preset veryfast -c:a copy -movflags +faststart "${out}_movil.mp4"
check=../../.agents/skills/blue-motions/scripts/verificar.py
$py "$check" "$out.mp4" guion.srt 35.3
$py "$check" "${out}_movil.mp4" guion.srt 35.3 --size 540x960
ffmpeg -v error -y -i "${out}_movil.mp4" -vf "select='eq(n,3)+eq(n,12)+eq(n,28)+eq(n,154)+eq(n,243)+eq(n,313)+eq(n,442)+eq(n,552)+eq(n,616)+eq(n,721)+eq(n,839)+eq(n,894)+eq(n,916)+eq(n,945)+eq(n,984)+eq(n,1043)',scale=270:480,tile=4x4" -frames:v 1 -q:v 2 planos.jpg
