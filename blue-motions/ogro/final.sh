set -eo pipefail
cd "$(dirname "$0")"
source ../aura3d/env
ffmpeg -loglevel error -y -i voz.mp3 -ar 48000 -ac 1 /tmp/reinovoz.wav
$py sonido.py
$py titulos.py
$py portada.py
out=../../videos/Blue_Ogro
extras=()
base='[0:v]'
if [ -n "${1:-}" ]; then
 extras=(-i "$1")
 base='[2:v]setpts=PTS+236/24/TB[new];[0:v][new]overlay=eof_action=pass:enable=between(n\,236\,283)[fixed];[fixed]'
fi
ffmpeg -loglevel error -y -i /tmp/reino.mp4 -i /tmp/reinomix.wav "${extras[@]}" -filter_complex "$base"'ass=palabras.ass,split[hd][aux];[aux]scale=540:960:flags=lanczos[small];[1:a]alimiter=limit=0.86:level=0:latency=1,asplit[a][b]' -map '[hd]' -map '[a]' -c:v libx264 -crf 19 -preset veryfast -threads 3 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$out.mp4" -map '[small]' -map '[b]' -c:v libx264 -crf 22 -preset veryfast -threads 2 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "${out}_movil.mp4"
check=../../.agents/skills/blue-motions/scripts/verificar.py
$py "$check" "$out.mp4" guion.srt 927/24 --fps 24
$py "$check" "${out}_movil.mp4" guion.srt 927/24 --fps 24 --size 540x960
ffmpeg -loglevel error -y -i "${out}_movil.mp4" -vf "select='eq(n,25)+eq(n,78)+eq(n,146)+eq(n,183)+eq(n,220)+eq(n,250)+eq(n,329)+eq(n,366)+eq(n,424)+eq(n,518)+eq(n,554)+eq(n,612)+eq(n,664)+eq(n,732)+eq(n,826)+eq(n,903)',scale=270:480,tile=4x4" -frames:v 1 -q:v 2 planos.jpg
