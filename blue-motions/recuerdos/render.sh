#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$(cd .. && pwd)" MESA_SHADER_CACHE_DIR=/tmp/cache XDG_CACHE_HOME=/tmp/cache
if [[ ${1:-} != montar ]];then
 python film.py 0 771
 python film.py 771 1534
 python film.py 1534 2342
 python film.py 2342 3108
fi
python montaje.py
printf 'file /tmp/mem%s.mp4\n' 0 771 1534 2342 >/tmp/mercado.txt
out=../../videos/Blue_Recuerdos
ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/mercado.txt -i /tmp/mercado.wav -map 0:v -map 1:a -vf "$(cat /tmp/selectmem)" -r 24 -c:v libx264 -pix_fmt yuv420p -preset veryfast -crf 20 -maxrate 5300k -bufsize 8500k -af 'loudnorm=I=-15:TP=-1.6:LRA=8,aresample=48000,atrim=end_sample=6006000,asetpts=N/SR/TB' -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -loglevel error -y -i "$out.mp4" -vf scale=540:960 -c:v libx264 -preset veryfast -crf 22 -c:a copy -movflags +faststart "${out}_movil.mp4"
for sz in 1080x1920 540x960; do
 suffix=''
 if [[ $sz == 540x960 ]];then suffix=_movil;fi
 python ../../.agents/skills/blue-motions/scripts/verificar.py "$out$suffix.mp4" guion.srt "$(cat /tmp/nframes)/24" --fps 24 --size "$sz"
done
ffmpeg -v error -y -i "${out}_movil.mp4" -vf "fps=1/4.17,scale=270:480,tile=6x5" -frames:v 1 -q:v 2 planos.jpg
python portada.py
