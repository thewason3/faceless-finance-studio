set -euo pipefail
cd "$(dirname "$0")"
py=../.venv/bin/python
out=../../videos/Blue_Aura_3D
ffmpeg -v error -y -i "$out.mp4" -vf scale=540:960:flags=lanczos -c:v libx264 -crf 19 -preset veryfast -c:a copy -movflags +faststart "${out}_movil.mp4"
check=../../.agents/skills/blue-motions/scripts/verificar.py
$py "$check" "$out.mp4" ../aura/guion.srt 47.4
$py "$check" "${out}_movil.mp4" ../aura/guion.srt 47.4 --size 540x960
ffmpeg -v error -y -i "${out}_movil.mp4" -vf "select='eq(n,19)+eq(n,160)+eq(n,247)+eq(n,403)+eq(n,548)+eq(n,596)+eq(n,756)+eq(n,897)+eq(n,1046)+eq(n,1190)+eq(n,1317)+eq(n,1395)',scale=270:480,tile=4x3" -frames:v 1 -q:v 2 planos.jpg
ffmpeg -v error -y -i ../../videos/Blue_Aura.mp4 -i "$out.mp4" -filter_complex "[0:v]select='eq(n,180)+eq(n,403)',scale=432:768,tile=1x2[a];[1:v]select='eq(n,180)+eq(n,403)',scale=432:768,tile=1x2[b];[a][b]hstack" -frames:v 1 -q:v 2 comparacion.jpg
