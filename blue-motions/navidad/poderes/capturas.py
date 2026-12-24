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
    (0.11, "01_despegue"),
    (0.89, "02_techo"),
    (1.58, "03_ciudad"),
    (3.35, "04_magia"),
    (5.22, "05_regalo"),
    (7.58, "06_vuelo"),
    (9.38, "07_reloj"),
    (13.57, "08_gigante"),
    (14.98, "09_paquete"),
    (17.4, "10_boton"),
    (18.72, "11_primero"),
    (20.45, "12_sin_poderes"),
    (23.75, "13_decepcion"),
    (25.6, "14_mirada"),
    (26.97, "15_meteorito"),
    (29.79, "16_amenaza"),
    (32.62, "17_segundo"),
    (35.83, "18_idea"),
    (37.75, "19_fusion"),
    (40.8, "20_congelado"),
    (42.5, "21_crecimiento"),
    (44.04, "22_choque"),
    (44.66, "23_fragmentos"),
    (45.67, "24_regreso"),
    (47.58, "25_casa"),
    (48.88, "26_lucas"),
    (49.98, "27_sorpresa"),
    (51.43, "28_orbita"),
    (52.66, "29_horizonte"),
    (53.22, "30_agujero"),
]
sheet = Image.new("RGB", (1350, 2880))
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
