set -e
export PYTHONPATH="../..:${PYTHONPATH:-}"
python rodaje.py check
montage cache/shot??.jpg -tile 8x -geometry 152x270+1+1 cache/tomas.jpg
