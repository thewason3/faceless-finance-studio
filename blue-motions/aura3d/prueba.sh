set -euo pipefail
cd "$(dirname "$0")"
source ./env
export AURA_WIDTH=720
$py prueba.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 30 -i - -c:v libx264 -preset veryfast -pix_fmt yuv420p -crf 16 -movflags +faststart marcha.mp4
ffmpeg -v error -y -i marcha.mp4 -vf "select='eq(n,3)+eq(n,27)+eq(n,73)+eq(n,103)+eq(n,119)+eq(n,156)+eq(n,202)+eq(n,218)+eq(n,233)',scale=270:480,tile=3x3" -frames:v 1 -q:v 2 marcha.jpg
