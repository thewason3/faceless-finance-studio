set -euo pipefail
cd "$(dirname "$0")"
p=../.venv/bin/python
blender -b -t 4 -P campus.py
$p sonido.py
$p ani.py test
cp /tmp/a.jpg planos.jpg
$p ani.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i /tmp/papel.wav -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../../videos/Blue_Altura.mp4
ffmpeg -v error -xerror -i ../../videos/Blue_Altura.mp4 -f null -
