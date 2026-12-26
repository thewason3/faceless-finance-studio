set -euo pipefail
cd "$(dirname "$0")"
p=../.venv/bin/python
out=../../videos/Blue_Nube.mp4
$p sonido.py
$p prueba.py test
$p prueba.py | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i /tmp/nube.wav -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$out"
ffmpeg -v error -xerror -i "$out" -f null -
ffprobe -v error -show_entries stream=width,height,duration,nb_frames,codec_name "$out"
