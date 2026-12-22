#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD:$PWD/boton2" MESA_SHADER_CACHE_DIR="$PWD/salida/cache" LP_NUM_THREADS=3
mkdir -p salida/boton2
cd salida/boton2
case ${1:-todo} in
check) python ../../boton2/film.py check; exit;;
todo|video|imagen)
python ../../boton2/film.py | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -threads 3 -c:v libx264 -preset veryfast -crf 18 -maxrate 14M -bufsize 19M -pix_fmt yuv420p imagen.mp4
if [[ "${1:-}" == imagen ]]; then exit; fi;;
mezcla) ;;
*) exit 2;;
esac
python ../../boton2/score.py
ffmpeg -y -v error -i imagen.mp4 -i master.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart boton2.mp4
python ../../../.agents/skills/blue-motions/scripts/verificar.py boton2.mp4 ../../boton2/guion.srt 50
