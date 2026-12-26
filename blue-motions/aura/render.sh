set -euo pipefail
cd "$(dirname "$0")"
py=../.venv/bin/python
export XDG_CACHE_HOME=/tmp/cache OPENBLAS_NUM_THREADS=1
$py titulos.py
$py film.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -vf ass=palabras.ass -c:v libx264 -crf 16 -preset veryfast -threads 4 -pix_fmt yuv420p /tmp/gravedad.mp4
bash final.sh
$py portada.py
