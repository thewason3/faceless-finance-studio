set -euo pipefail
export PYTHONPATH="../..:${PYTHONPATH:-}" MESA_SHADER_CACHE_DIR=/tmp/cache OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=4 WIDTH=1080
if [ ! -e ../mix.wav ]; then (cd .. && python producir.py); fi
if [ ! -e cache/bones.npy ]; then python bake.py; fi
python grafica.py
python rodaje.py 0 1514 | ffmpeg -v error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24 -framerate 30 -i - -i ../mix.wav -vf 'gblur=sigma=0.47:steps=2,ass=carrera.ass' -c:v libx264 -pix_fmt yuv420p -threads 3 -preset veryfast -crf 17 -c:a aac -b:a 192k -movflags +faststart Blue500_V2.mp4
ffmpeg -v error -xerror -i Blue500_V2.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,nb_frames,width,height,duration,channels -of compact Blue500_V2.mp4
