set -eo pipefail
python scripts/film.py 720 movie "$1" "$2" | ffmpeg -v error -y -f mjpeg -framerate 30 -i - -c:v libx264 -threads 2 -preset veryfast -crf 16 -pix_fmt yuv420p "take$1.mp4"
