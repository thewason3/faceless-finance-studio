"""Extrae capturas a resolución nativa del MP4 ya codificado."""

from pathlib import Path
import cv2
from PIL import Image
import sys

src = Path(__file__).parent
folder = src / "capturas"
folder.mkdir(exist_ok=True)
video = cv2.VideoCapture(sys.argv[1])
shots = [
    (0.56, "01_gancho"),
    (1.55, "02_tierra"),
    (5.45, "03_plataforma"),
    (8.1, "04_gol"),
    (10.7, "05_edificio"),
    (12.66, "06_mira"),
    (19.45, "07_avion"),
    (27.06, "08_poste"),
    (33.12, "09_despegue"),
    (36.45, "10_orbita"),
    (42.36, "11_disparo"),
    (44.2, "12_atmosfera"),
    (47.53, "13_caida"),
    (50.69, "14_segundo_poste"),
    (52.93, "15_portero"),
]
sheet = Image.new("RGB", (1350, 1440))
for i, (time, name) in enumerate(shots):
    video.set(cv2.CAP_PROP_POS_FRAMES, round(time * 30))
    ok, frame = video.read()
    assert ok and frame.shape == (1920, 1080, 3)
    pic = Image.fromarray(frame[:, :, ::-1])
    pic.save(folder / (name + ".jpg"), quality=96, subsampling=0)
    sheet.paste(
        pic.resize((270, 480), Image.Resampling.LANCZOS), (i % 5 * 270, i // 5 * 480)
    )
video.release()
sheet.save(src / "revision.jpg", quality=94)
