#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p salida/isla
export MESA_SHADER_CACHE_DIR="$PWD/salida/cache"
cd salida/isla
if [[ ! -f palmas.npy ]]; then
    blender -b --factory-startup --python-exit-code 1 -P ../../isla/extraer.py
fi
python ../../isla/film.py gestos | ffmpeg -v error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24 -r 30 -i - -ss 55.233333 -t 5.4 -i ../../../videos/La_isla_que_nos_seguia.mp4 -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart gestos.mp4
ffmpeg -v error -xerror -i gestos.mp4 -f null -
