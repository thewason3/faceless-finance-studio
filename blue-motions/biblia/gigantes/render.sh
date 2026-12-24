#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$(cd ../.. && pwd)" MESA_SHADER_CACHE_DIR=/tmp/cache XDG_CACHE_HOME=/tmp/cache
out=../../../videos/Nefilim
if [[ ${1:-} != montar ]]; then
 python film.py 0 185
 python film.py 185 519
 python film.py 519 860
 python film.py 860 1176
fi
python montaje.py
printf 'file /tmp/parte%s.mp4\n' 0 185 519 860 >/tmp/nefilim.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i /tmp/nefilim.txt -i voz.mp3 -map 0:v -map 1:a -vf "ass=rotulos.ass" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -af 'loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000,apad' -t 49 -ac 2 -c:a aac -b:a 192k -movflags +faststart "$out.mp4"
ffmpeg -loglevel error -y -i "$out.mp4" -vf scale=540:960:flags=lanczos -c:v libx264 -preset veryfast -crf 21 -c:a copy -movflags +faststart "${out}_movil.mp4"
for size in 1080x1920 540x960;do
 suffix=''
 if [[ $size == 540x960 ]];then suffix=_movil;fi
 python ../../../.agents/skills/blue-motions/scripts/verificar.py "$out$suffix.mp4" guion.srt 49 --fps 24 --size "$size"
done
ffmpeg -loglevel error -y -i "${out}_movil.mp4" -vf "select='eq(n,10)+eq(n,43)+eq(n,117)+eq(n,158)+eq(n,202)+eq(n,260)+eq(n,313)+eq(n,343)+eq(n,405)+eq(n,492)+eq(n,568)+eq(n,647)+eq(n,707)+eq(n,765)+eq(n,834)+eq(n,888)+eq(n,956)+eq(n,1029)+eq(n,1099)+eq(n,1166)',scale=270:480,tile=5x4" -frames:v 1 -q:v 2 planos.jpg
python portada.py
