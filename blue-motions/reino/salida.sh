set -euo pipefail
cd "$(dirname "$0")"
py=../.venv/bin/python
$py score.py
out=../../videos/Blue_Reino
for ver in hd mob; do
 suffix=''; size=1080x1920
 if [[ $ver == mob ]]; then suffix=_movil; size=540x960; fi
 file="$out$suffix.mp4"
 ffmpeg -y -v error -i /tmp/$ver.mp4 -i /tmp/reino.wav -af 'alimiter=limit=0.90:level=0:latency=1' -c:v copy -c:a aac -b:a 192k -movflags +faststart "$file"
 $py ../../.agents/skills/blue-motions/scripts/verificar.py "$file" guion.srt 3341/30 --size "$size"
done
ffmpeg -v error -y -i "$out"_movil.mp4 -vf "select='eq(n,17)+eq(n,78)+eq(n,394)+eq(n,605)+eq(n,972)+eq(n,991)+eq(n,1282)+eq(n,1521)+eq(n,2140)+eq(n,2697)+eq(n,3021)+eq(n,3307)',scale=288:512,tile=4x3" -frames:v 1 -q:v 2 planos.jpg
