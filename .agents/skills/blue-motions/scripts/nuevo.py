"""Crea un borrador local desde la raíz del repositorio. No toca el catálogo."""

import argparse
import ast
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

ASSETS = Path(__file__).resolve().parents[1] / "assets"
STUDIO = Path("blue-motions")


def base_motor():
    # Usar la infraestructura visual del estudio sin copiar su puesta en escena.
    src = (STUDIO / "escuela/film.py").read_text(encoding="utf8")
    motor = src[: src.index("# BLUE, profesora")]
    motor = motor.replace(
        'if not Path("voice.wav").exists():',
        'if "check" in sys.argv or not Path("voice.wav").exists():',
    )
    motor = motor.replace('"ffmpeg",', '"ffmpeg", "-y",')
    nodes = ast.parse(src).body
    cast = next(
        n
        for n in nodes
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "cast"
    )
    motor += "\n# Piel, camiseta, cabello y accesorio de BLUE. Añadir reparto propio.\n"
    motor += f"cast = [{ast.unparse(cast.value.elts[0])}]\n"
    for name in ("peak", "talk", "face", "kid", "font"):
        fun = next(
            n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == name
        )
        if name == "face":
            # El sudor programado para el examen pertenece a aquel episodio.
            if "20.4 < t < 33.47" not in ast.unparse(fun.body[-1]):
                raise ValueError("Revisar el último gesto de escuela/film.py")
            fun.body.pop()
        motor += "\n\n" + ast.unparse(fun) + "\n"
    return motor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episodio")
    parser.add_argument("voz", type=Path)
    parser.add_argument(
        "--cola",
        type=float,
        default=0.8,
        help="Segundos mínimos para la reacción final",
    )
    args = parser.parse_args()
    ep = args.episodio
    if not re.fullmatch("[a-z][a-z0-9_]{0,47}", ep) or ep in {"salida", "marca"}:
        parser.error("Usa un nombre nuevo en minúsculas ASCII, dígitos y guion bajo")
    if not math.isfinite(args.cola) or args.cola < 0:
        parser.error("La cola debe ser finita y positiva o cero")
    dest = STUDIO / ep
    if dest.exists() or dest.is_symlink() or (STUDIO / "salida" / ep).exists():
        parser.error("Ya existe el episodio o su salida. No se sobrescribe.")
    if not args.voz.is_file() or args.voz.suffix.lower() != ".mp3":
        parser.error("Se requiere la narración MP3 autorizada")
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_entries",
                "stream=codec_name,duration",
                "-of",
                "json",
                str(args.voz.resolve()),
            ]
        )
    )
    if not info["streams"] or info["streams"][0]["codec_name"] != "mp3":
        parser.error("El archivo no contiene una pista MP3")
    length = float(info["streams"][0]["duration"])
    seconds = math.ceil(length + args.cola)
    if not 0 < length or seconds > 180:
        parser.error("Revisar duración y cola del Short")
    helpers = (STUDIO / "escuela/score.py").read_text(encoding="utf8")
    helpers = helpers[: helpers.index("def tap(")]
    helpers = re.sub(
        r"track = np.zeros\(\(49 \* R, 2\)\)",
        f"track = np.zeros(({seconds} * R, 2))",
        helpers,
    )
    if f"track = np.zeros(({seconds} * R, 2))" not in helpers:
        raise ValueError("Actualizar la duración en el generador de sonido")
    files = {
        "film.py": base_motor() + (ASSETS / "escena.py.in").read_text(),
        "score.py": helpers + (ASSETS / "mezcla.py.in").read_text(),
        "README.md": (ASSETS / "episodio.md").read_text(),
        "voz.txt": "[Transcribir lo que realmente se oye en voz.mp3]\n",
    }
    for name, content in files.items():
        files[name] = content.replace("@SEGUNDOS@", str(seconds)).replace("@EP@", ep)
        if name.endswith(".py"):
            compile(files[name], name, "exec")
    dest.mkdir()
    shutil.copyfile(args.voz, dest / "voz.mp3")
    for name, content in files.items():
        (dest / name).write_text(content, encoding="utf8")
    print(
        f"Borrador técnico de {seconds} s. Faltan historia, escenarios, reparto, sonido y ficha."
    )
    print(
        "Registro manual en producir.sh y subtitulos.py según references/produccion.md"
    )
    print(f"  {ep}) size=1080x1920; seconds={seconds}; crf=19; fps=30 ;;")
    print(f'("{ep}", "subs", {seconds})')


if __name__ == "__main__":
    main()
