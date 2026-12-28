set -eo pipefail
export MESA_SHADER_CACHE_DIR=/tmp/cache OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=4 PYTHONPATH="..:${PYTHONPATH:-}"
python prepare.py
python bake.py
python umbral.py
python pelicula.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -framerate 24 -i - -threads 3 -c:v libx264 -pix_fmt yuv420p -preset ultrafast -crf 11 escena2.mp4
