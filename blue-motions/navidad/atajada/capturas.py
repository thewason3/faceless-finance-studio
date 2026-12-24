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
    (0.31, "01_vuelo"),
    (1.49, "02_transicion"),
    (3.92, "03_santa"),
    (6.55, "04_magia"),
    (8.51, "05_estadio"),
    (11.18, "06_marcador"),
    (13.25, "07_balon"),
    (14.66, "08_blue"),
    (17.52, "09_lucas"),
    (19.41, "10_seis"),
    (22.76, "11_reto"),
    (25.91, "12_carrera"),
    (26.83, "13_golpe"),
    (27.46, "14_trayectoria"),
    (28.67, "15_atajada"),
    (31.96, "16_festejo"),
    (33.48, "17_noche"),
    (38.16, "18_carta"),
    (41.85, "19_sonrisa"),
    (44.26, "20_hermanos"),
]
sheet = Image.new("RGB", (1350, 1920))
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
