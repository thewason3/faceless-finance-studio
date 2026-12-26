set -euo pipefail
cd "$(dirname "$0")"
source ./env
$py sonido.py
ffmpeg -v error -y -i /tmp/blue360.mp4 -i /tmp/pista360.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart Blue360.mp4
ffmpeg -v error -y -i Blue360.mp4 -vf scale=540:960:flags=lanczos -c:v libx264 -crf 18 -preset veryfast -c:a copy -movflags +faststart movil.mp4
ffmpeg -v error -y -i Blue360.mp4 -vf "select='eq(n,7)+eq(n,55)+eq(n,75)+eq(n,99)+eq(n,122)+eq(n,150)+eq(n,174)+eq(n,192)+eq(n,204)+eq(n,209)+eq(n,222)+eq(n,238)',scale=300:534,tile=4x3" -frames:v 1 -q:v 2 planos.jpg
