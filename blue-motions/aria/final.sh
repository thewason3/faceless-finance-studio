set -eo pipefail
cd "$(dirname "$0")"
source ../aura3d/env
mkdir -p /tmp/entrega-aria
ffmpeg -v error -y -i /tmp/ariamix.wav -af "alimiter=limit=0.87:level=0:latency=1,apad=whole_dur=707.166667" -c:a aac -ar 48000 -b:a 160k /tmp/aria.m4a
for id in sm hd; do
  out=/tmp/entrega-aria/Blue_y_Aria.mp4
  fps=24
  size=1920x1080
  if [ "$id" = sm ]; then
    out=/tmp/entrega-aria/Blue_y_Aria_movil.mp4
    fps=12
    size=768x432
  fi
  step=$((12288/fps))
  printf "file '/tmp/%sinicio.mp4'\nduration 368.416667\nfile '/tmp/%sfin.mp4'\n" "$id" "$id" > /tmp/aria-lista
  ffmpeg -v error -y -f concat -safe 0 -i /tmp/aria-lista -i /tmp/aria.m4a -map 0:v -map 1:a -c:v copy -bsf:v "setts=pts=round(PTS/$step)*$step:dts=(N-2)*$step:duration=$step" -c:a copy -movflags +faststart "$out"
  $py ../../.agents/skills/blue-motions/scripts/verificar.py "$out" Aria.srt 8486/12 --fps "$fps" --size "$size"
done
ffmpeg -v error -y -i /tmp/entrega-aria/Blue_y_Aria_movil.mp4 -vf "select='eq(n,17)+eq(n,280)+eq(n,519)+eq(n,1013)+eq(n,1576)+eq(n,1963)+eq(n,2441)+eq(n,3150)+eq(n,3515)+eq(n,3900)+eq(n,4507)+eq(n,4820)+eq(n,5242)+eq(n,5936)+eq(n,6053)+eq(n,6359)+eq(n,6599)+eq(n,6751)+eq(n,7000)+eq(n,7668)+eq(n,7865)+eq(n,8152)+eq(n,8390)+eq(n,8466)',scale=384:216,tile=4x6" -frames:v 1 -q:v 2 planos.jpg
