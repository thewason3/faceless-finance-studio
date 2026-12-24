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
    (0.37, "01_pomo"),
    (1.26, "02_entrada"),
    (2.48, "03_suelo"),
    (3.57, "04_mirada"),
    (5.12, "05_sorpresa"),
    (7.16, "06_llave"),
    (8.41, "07_camilla"),
    (12.06, "08_formulario"),
    (15.24, "09_documento"),
    (16.44, "10_mudanza"),
    (17.57, "11_tiempo"),
    (19.89, "12_permiso"),
    (21.86, "13_obra"),
    (24.52, "14_timbre"),
    (26.34, "15_blue"),
    (27.61, "16_foto"),
    (29.68, "17_pregunta"),
    (31.3, "18_culpa"),
    (32.69, "19_esposas"),
    (34.15, "20_arresto"),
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
