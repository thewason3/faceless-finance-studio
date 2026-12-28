set -e
export PYTHONPATH="..:${PYTHONPATH:-}"
python pelicula.py check
montage cache/prueba[0-9][0-9][0-9][0-9].jpg -tile 7x -geometry 161x286+1+1 cache/muestras.jpg
