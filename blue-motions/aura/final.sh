set -euo pipefail
cd "$(dirname "$0")"
py=../.venv/bin/python
$py score.py
out=../../videos/Blue_Aura
ffmpeg -v error -y -i /tmp/gravedad.mp4 -i /tmp/aura.wav -af 'alimiter=limit=0.89:level=0:latency=1' -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -v error -y -i "$out.mp4" -vf scale=540:960:flags=lanczos -c:v libx264 -crf 19 -preset veryfast -c:a copy -movflags +faststart "${out}_movil.mp4"
check=../../.agents/skills/blue-motions/scripts/verificar.py
$py "$check" "$out.mp4" guion.srt 47.4
$py "$check" "${out}_movil.mp4" guion.srt 47.4 --size 540x960
ffmpeg -v error -y -i "${out}_movil.mp4" -vf "select='eq(n,19)+eq(n,160)+eq(n,247)+eq(n,387)+eq(n,548)+eq(n,596)+eq(n,756)+eq(n,897)+eq(n,1046)+eq(n,1190)+eq(n,1317)+eq(n,1395)',scale=270:480,tile=4x3" -frames:v 1 -q:v 2 planos.jpg
