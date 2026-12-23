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
    (0.11, "01_salida"),
    (1.76, "02_vuelo"),
    (4.73, "03_salto"),
    (8.38, "04_casas"),
    (13.21, "05_cuenta"),
    (16.82, "06_galleta"),
    (20.51, "07_leche"),
    (22, "08_reloj"),
    (25.24, "09_julio"),
    (26.35, "10_risa"),
    (30.84, "11_flota"),
    (35.73, "12_mirada"),
    (37.46, "13_doble"),
    (41.98, "14_mordisco"),
    (42.91, "15_reaccion"),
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
