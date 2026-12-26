set -euo pipefail
cd "$(dirname "$0")"
source ./env
$py mezcla.py
ffmpeg -v error -y -i narracion.wav -c:a libmp3lame -b:a 192k Blue_huzz.mp3
$py portada.py
$py titulos.py
$py corto.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -vf ass=palabras.ass -c:v libx264 -crf 16 -preset veryfast -threads 3 -pix_fmt yuv420p /tmp/peso-silent.mp4
bash final.sh
