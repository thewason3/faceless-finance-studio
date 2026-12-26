"""Permite sustituir planos vueltos a renderizar sin cambiar el reloj del capítulo."""

import cv2, sys
from pathlib import Path

cv2.setNumThreads(1)
src = cv2.VideoCapture("/tmp/shaolin.mp4")
for j in range(1361):
    ok, im = src.read()
    if not ok:
        raise RuntimeError(j)
    if len(sys.argv) > 1:
        alt = Path(sys.argv[1]) / f"{j:04d}.jpg"
        if alt.is_file():
            im = cv2.imread(str(alt))
    sys.stdout.buffer.write(im.tobytes())
