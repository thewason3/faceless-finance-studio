#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$(cd ../.. && pwd)" MESA_SHADER_CACHE_DIR=/tmp/cache XDG_CACHE_HOME=/tmp/cache
out=../../../videos/Goliat
if [[ ${1:-} != montar ]]; then
 python film.py 0 318
 python film.py 318 772
 python film.py 772 1236
fi
python montaje.py
python ambiente.py
ffmpeg -v error -y -i voz.mp3 -i /tmp/aire.wav -filter_complex "[0:a]aformat=channel_layouts=stereo,volume=1.22[v];[v][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.86:level=0:latency=1" -ar 48000 /tmp/relato.wav
printf 'file /tmp/golseg%s.mp4\n' 0 318 772 >/tmp/goliat.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/goliat.txt -i /tmp/relato.wav -map 0:v -map 1:a -vf "ass=rotulos.ass" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -af 'loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000,apad' -t 51.5 -ac 2 -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -loglevel error -y -i "$out.mp4" -vf scale=540:960:flags=lanczos -c:v libx264 -preset veryfast -crf 21 -c:a copy -movflags +faststart "${out}_movil.mp4"
for size in 1080x1920 540x960;do
 suffix=''
 if [[ $size == 540x960 ]];then suffix=_movil;fi
 python ../../../.agents/skills/blue-motions/scripts/verificar.py "$out$suffix.mp4" guion.srt 103/2 --fps 24 --size "$size"
done
ffmpeg -loglevel error -y -i "${out}_movil.mp4" -vf "select='eq(n,10)+eq(n,43)+eq(n,117)+eq(n,158)+eq(n,202)+eq(n,260)+eq(n,313)+eq(n,343)+eq(n,405)+eq(n,492)+eq(n,568)+eq(n,647)+eq(n,707)+eq(n,765)+eq(n,834)+eq(n,918)+eq(n,944)+eq(n,978)+eq(n,1102)+eq(n,1205)',scale=270:480,tile=5x4" -frames:v 1 -q:v 2 planos.jpg
python portada.py
