set -eo pipefail
export PYTHONPATH="..:${PYTHONPATH:-}" MESA_SHADER_CACHE_DIR=/tmp/cache OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=4 WIDTH=1080 FPS=30
python historia.py | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -framerate 30 -i - -vf 'gblur=sigma=.51:steps=2' -c:v libx264 -threads 3 -crf 11 -preset ultrafast -pix_fmt yuv420p master.tmp.mp4
