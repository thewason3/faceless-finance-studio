set -euo pipefail
cd "$(dirname "$0")"
source ./env
$py film.py 0 1422 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i ../../videos/Blue_Aura.mp4 -map 0:v:0 -map 1:a:0 -vf ass=../aura/palabras.ass -c:v libx264 -crf 16 -preset veryfast -threads 3 -pix_fmt yuv420p -c:a copy -movflags +faststart ../../videos/Blue_Aura_3D.mp4
