#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export XDG_CACHE_HOME=/tmp/reinoCache
py=../.venv/bin/python
if [[ ${1:-} != montar ]]; then
 bash go 0 881
 bash go 881 3341
fi
$py titulos.py
printf 'file /tmp/reino0.mp4\nfile /tmp/reino881.mp4\n' > /tmp/reino.list
ffmpeg -y -v error -f concat -safe 0 -i /tmp/reino.list -filter_complex '[0:v]ass=palabras.ass,split[hd][src];[src]scale=540:960:flags=lanczos[mob]' -map '[hd]' -c:v libx264 -threads 4 -preset veryfast -crf 19 -maxrate 6300k -bufsize 9M /tmp/hd.mp4 -map '[mob]' -c:v libx264 -threads 2 -crf 20 -preset veryfast /tmp/mob.mp4
bash salida.sh
PYTHONPATH=.. MESA_SHADER_CACHE_DIR=/tmp/cache $py portada.py
