set -eo pipefail
cd "$(dirname "$0")"
source ../aura3d/env
ffmpeg -loglevel error -y -i voz.mp3 -ar 48000 -ac 1 /tmp/shaovoz.wav
$py sonido.py
$py titulos.py
$py portada.py
out=../../videos/Blue_Shaolin
$py post.py "$@" | ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -i /tmp/shaomix.wav -filter_complex '[0:v]ass=palabras.ass,split[hd][aux];[aux]scale=540:960:flags=lanczos[small];[1:a]alimiter=limit=0.86:level=0:latency=1,asplit[a][b]' -map '[hd]' -map '[a]' -c:v libx264 -crf 19 -preset veryfast -threads 3 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$out.mp4" -map '[small]' -map '[b]' -c:v libx264 -crf 22 -preset veryfast -threads 2 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "${out}_movil.mp4"
check=../../.agents/skills/blue-motions/scripts/verificar.py
$py "$check" "$out.mp4" guion.srt 1361/24 --fps 24
$py "$check" "${out}_movil.mp4" guion.srt 1361/24 --fps 24 --size 540x960
ffmpeg -loglevel error -y -i "${out}_movil.mp4" -vf "select='eq(n,12)+eq(n,66)+eq(n,130)+eq(n,181)+eq(n,305)+eq(n,352)+eq(n,442)+eq(n,505)+eq(n,534)+eq(n,584)+eq(n,699)+eq(n,951)+eq(n,1069)+eq(n,1131)+eq(n,1173)+eq(n,1317)',scale=270:480,tile=4x4" -frames:v 1 -q:v 2 planos.jpg
