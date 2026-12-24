#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=$PWD
export MESA_SHADER_CACHE_DIR="$PWD/salida/cache"
mkdir -p salida/casa
cd salida/casa
python ../../casa/previo.py check
python ../../casa/previo.py | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 30 -i - -an -c:v libx264 -pix_fmt yuv420p -crf 18 -preset veryfast -movflags +faststart casa.mp4
