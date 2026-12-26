set -eo pipefail
cd "$(dirname "$0")"
source ../aura3d/env
export LP_NUM_THREADS=4 AURA_WIDTH=1080
$py film.py 0 1361 | ffmpeg -loglevel error -stats_period 10 -stats -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -vcodec libx264 -crf 15 -threads 3 -preset veryfast -pix_fmt yuv420p /tmp/shaolin.mp4
