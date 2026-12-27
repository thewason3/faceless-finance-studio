set -eo pipefail
cd "$(dirname "$0")"
source ../aura3d/env
ffmpeg -v error -y -i voz.mp3 -ar 32000 -ac 1 /tmp/ariavoz.wav
$py sonido.py
$py titulos.py
$py portada.py
bash part.sh 0 31.5
bash part.sh 31.5 144
bash part.sh 144 368.4
bash part.sh 195.88 226
bash ensamble.sh inicio
bash part.sh 368.4 707.17
bash part.sh 640.48 642.86
bash ensamble.sh fin
bash final.sh
