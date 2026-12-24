#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=$PWD MESA_SHADER_CACHE_DIR="$PWD/salida/cache"
mkdir -p salida/casa
cd salida/casa
python ../../casa/film.py check
python ../../casa/film.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i ../../casa/voz.mp3 -af 'loudnorm=I=-15:TP=-2:LRA=9,aresample=44100,asetpts=N/SR/TB,apad,atrim=end=34.6' -ac 2 -c:a aac -b:a 192k -c:v libx264 -pix_fmt yuv420p -crf 17 -preset veryfast -movflags +faststart final.mp4
python ../../../.agents/skills/blue-motions/scripts/verificar.py final.mp4 ../../casa/guion.srt 34.6
ffmpeg -v error -y -i final.mp4 -vf scale=540:960 -crf 23 -c:v libx264 -preset veryfast -c:a copy -movflags +faststart movil.mp4
python ../../../.agents/skills/blue-motions/scripts/verificar.py movil.mp4 ../../casa/guion.srt 34.6 --size 540x960
