set -euo pipefail
cd "$(dirname "$0")"
source ./env
export AURA_WIDTH=1080
$py cancha.py | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -pix_fmt yuv420p -crf 15 -c:v libx264 -preset veryfast -threads 3 /tmp/blue360.mp4
bash final.sh
$py verificar.py
