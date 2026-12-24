#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH=$PWD MESA_SHADER_CACHE_DIR="$PWD/salida/cache"
mkdir -p salida/navidad/poderes
cd salida/navidad/poderes
src=../../../navidad/poderes
check=../../../../.agents/skills/blue-motions/scripts/verificar.py
python "$src/film.py" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$src/voz.mp3" -af 'loudnorm=I=-15:TP=-2:LRA=9,aresample=44100,asetpts=N/SR/TB,apad,atrim=end=53.8' -ac 2 -c:a aac -b:a 192k -c:v libx264 -pix_fmt yuv420p -crf 18 -preset veryfast -maxrate 13M -bufsize 18M -movflags +faststart final.mp4
python "$check" final.mp4 "$src/guion.srt" 53.8
ffmpeg -v error -y -i final.mp4 -vf scale=540:960 -crf 23 -c:v libx264 -preset veryfast -c:a copy -movflags +faststart movil.mp4
python "$check" movil.mp4 "$src/guion.srt" 53.8 --size 540x960
