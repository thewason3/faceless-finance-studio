#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$(cd .. && pwd)" MESA_SHADER_CACHE_DIR=/tmp/cache
if [[ ${1:-} != montar ]]; then python barrio.py; fi
python ambiente.py
out=../../videos/Blue_Barrio
ffmpeg -y -v error -i /tmp/calle.mp4 -i /tmp/calle.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -y -v error -i "$out.mp4" -vf 'scale=540:960:flags=lanczos' -c:v libx264 -crf 19 -c:a copy -movflags +faststart "${out}_movil.mp4"
ffmpeg -y -v error -i "$out.mp4" -vf "select='eq(n,22)+eq(n,67)+eq(n,97)+eq(n,130)+eq(n,166)+eq(n,231)',scale=432:768,tile=3x2" -frames:v 1 -q:v 2 planos.jpg
ffmpeg -y -v error -ss 3.2 -i "$out.mp4" -frames:v 1 -q:v 2 calle.jpg
for f in "$out.mp4" "${out}_movil.mp4"; do
 ffmpeg -v error -xerror -i "$f" -f null -
 ffprobe -v error -show_entries stream=width,height,codec_name,channels,duration,nb_frames "$f"
done
