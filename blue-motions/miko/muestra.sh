set -euo pipefail
python vista.py "$1"
montage /tmp/mk{0,1,2}.jpg -tile 3x1 -geometry 640x960+2+2 -background white -quality 96 comparativa.jpg
montage /tmp/mk{4,5,6,7,8,9,10,3}.jpg -tile 4x2 -geometry 420x630+2+2 -background white -quality 95 poses.jpg
python vista.py "$1" video | ffmpeg -v error -y -f mjpeg -framerate 24 -i - -an -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p -movflags +faststart Blue_Miko.mp4
