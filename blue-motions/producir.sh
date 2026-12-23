#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
base=$PWD
ep=${1:-}
mode=${2:-video}
fps=24
case $ep in
  navidad/santa) size=1080x1920; seconds=43.2; crf=18; fps=30 ;;
  navidad/deseos) size=1080x1920; seconds=48.4; crf=18; fps=30 ;;
  orbita) size=1080x1920; seconds=53.4; crf=18; fps=30 ;;
  solo) size=1080x1920; seconds=56; crf=18; fps=30 ;;
  porteros) size=1080x1920; seconds=38; crf=18; fps=30 ;;
  gravedad) size=1080x1920; seconds=53; crf=19; fps=30 ;;
  boton2) exec bash boton2/render.sh "${2:-todo}" ;;
  penal) size=720x1280; seconds=22; crf=16 ;;
  sol) size=1080x1920; seconds=53; crf=17 ;;
  tiempo) size=1080x1920; seconds=56; crf=20 ;;
  suenos) size=1080x1920; seconds=69; crf=17; fps=30 ;;
  isla) size=1080x1920; seconds=61; crf=22; fps=30 ;;
  escuela) size=1080x1920; seconds=49; crf=19; fps=30 ;;
  heladeria) size=1080x1920; seconds=46; crf=19; fps=30 ;;
  deuda) size=1080x1920; seconds=52; crf=19; fps=30 ;;
  insomnio) size=1080x1920; seconds=57; crf=19; fps=30 ;;
  boton) size=720x1280; seconds=48; crf=17 ;;
  prueba) size=720x1280; seconds=6; crf=17 ;;
  *) echo "Uso: bash producir.sh {penal|sol|prueba|tiempo|suenos|isla|escuela|heladeria|deuda|insomnio|boton|boton2|gravedad|porteros|solo|orbita|navidad/deseos|navidad/santa} [check|video]" >&2; exit 2 ;;
esac
[[ $mode == check || $mode == video ]] || exit 2
mkdir -p "salida/$ep"
cd "salida/$ep"
export PYTHONPATH="$base${PYTHONPATH:+:$PYTHONPATH}"
export MESA_SHADER_CACHE_DIR="$base/salida/cache"
src="$base/$ep"
if [[ $ep == isla ]]; then blender -b --factory-startup --python-exit-code 1 -P "$src/extraer.py"; fi
if [[ $mode == check ]]; then
  python "$src/film.py" check
  exit
fi
if [[ $ep == sol || $ep == tiempo || $ep == suenos || $ep == isla || $ep == escuela || $ep == heladeria || $ep == deuda || $ep == insomnio ]]; then
  ffmpeg -v error -y -i "$src/voz.mp3" -ac 1 -ar 44100 voice.wav
fi
python "$src/score.py"
ffmpeg_opts=(-v error -y -f rawvideo -pix_fmt rgb24 -s "$size" -r "$fps" -i -)
audio_opts=(-b:a 192k)
if [[ $ep == gravedad || $ep == solo || $ep == navidad/santa || $ep == navidad/deseos || $ep == orbita || $ep == porteros ]]; then audio_opts=(-b:a 256k -maxrate 13M -bufsize 18M); fi
if [[ $ep == boton ]]; then audio_opts=(-b:a 256k -af alimiter=limit=0.48:attack=5:release=80:level=0:latency=1); fi
acabado() {
  if [[ $ep == boton ]]; then python "$src/optica.py"; else cat; fi
}
python "$src/film.py" | acabado | ffmpeg "${ffmpeg_opts[@]}" -i mix.wav -c:v libx264 -preset veryfast -pix_fmt yuv420p -crf "$crf" -c:a aac "${audio_opts[@]}" -movflags +faststart nuevo.mp4
ffmpeg -v error -xerror -i nuevo.mp4 -map 0:v -map 0:a -f null -
python - "$seconds" "$size" "$fps" <<'PY'
import json, subprocess, sys
duration=float(sys.argv[1])
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json','nuevo.mp4']))['streams']
v,a=streams
if (v['codec_name'],a['codec_name'],v['nb_frames'],f"{v['width']}x{v['height']}") != ('h264','aac',str(round(duration*int(sys.argv[3]))),sys.argv[2]) or any(abs(float(s['duration'])-duration)>.05 for s in streams):
    raise SystemExit('Revisar duración, códecs o dimensiones')
PY
mv nuevo.mp4 "${ep##*/}.mp4"
echo "$PWD/${ep##*/}.mp4"
