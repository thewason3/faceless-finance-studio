set -e
export MESA_SHADER_CACHE_DIR=/tmp/cache OPENBLAS_NUM_THREADS=1
cat calle.py set.py extras.py fin.py >scene.py
blender -b -t 4 -noaudio -P scene.py -- "$@"
