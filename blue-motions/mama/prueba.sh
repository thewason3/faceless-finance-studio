set -e
export PYTHONPATH="..:${PYTHONPATH:-}"
python historia.py check
montage pruebas/??.jpg -tile 8x -geometry 144x256+1+1 pruebas/plan.jpg
