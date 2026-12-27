set -eo pipefail
source ../aura3d/env
export LP_NUM_THREADS=4
$py engine.py "$1" "$2" | ffmpeg -v error -stats_period 12 -stats -y -f rawvideo -pix_fmt rgb24 -s 1024x576 -r 12 -i - -c:v libx264 -preset veryfast -threads 2 -crf 16 -pix_fmt yuv420p /tmp/aria$1.mp4
