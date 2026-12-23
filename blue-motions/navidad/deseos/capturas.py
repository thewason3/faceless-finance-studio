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
    (0.44, "01_susto"),
    (2.5, "02_regalo"),
    (4.55, "03_dino"),
    (7.56, "04_piscina"),
    (10.6, "05_nieve"),
    (13, "06_deseo"),
    (17.44, "07_carrera"),
    (24.73, "08_ruido"),
    (26.31, "09_lagrima"),
    (28.22, "10_lazo"),
    (31.84, "11_tarjeta"),
    (35.43, "12_blue"),
    (39.42, "13_lucas"),
    (42.45, "14_estrella"),
    (47.93, "15_mama"),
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
