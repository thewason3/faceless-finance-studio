"""Exporta los tiempos editoriales de los cortos sin inicializar OpenGL."""

import ast
from pathlib import Path


def marca(t):
    segundos, ms = divmod(round(t * 1000), 1000)
    minutos, seg = divmod(segundos, 60)
    return f"00:{minutos:02}:{seg:02},{ms:03}"


for proyecto, nombre, final in [("penal", "lines", 22), ("sol", "subs", 53), ("tiempo", "subs", 56), ("suenos", "subs", 69), ("isla", "subs", 61), ("escuela", "subs", 49), ("heladeria", "subs", 46), ("deuda", "subs", 52), ("insomnio", "subs", 57), ("boton", "subs", 48), ("boton2", "subs", 50), ("gravedad", "subs", 53), ("porteros", "subs", 38), ("solo", "subs", 56), ("orbita", "subs", 53.4), ("navidad/deseos", "subs", 48.4), ("navidad/santa", "subs", 43.2), ("casa", "subs", 34.6), ("navidad/atajada", "subs", 44.8), ("navidad/poderes", "subs", 53.8)]:
    ruta = Path(__file__).parent / proyecto
    arbol = ast.parse((ruta / "film.py").read_text(encoding="utf8"))
    origen = next(
        n.value
        for n in ast.walk(arbol)
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == nombre
    )
    entradas = ast.literal_eval(origen)
    if isinstance(entradas, str):
        entradas = [
            (float(f.partition(" ")[0]), f.partition(" ")[2])
            for f in entradas.splitlines()
        ]
    bloques = []
    for (inicio, texto), (fin, _) in zip(entradas, entradas[1:] + [(final, "")]):
        if not 0 <= inicio < fin <= final:
            raise ValueError(f"Tiempos incorrectos en {proyecto}")
        if texto:
            bloques.append(
                f"{len(bloques) + 1}\n{marca(inicio)} --> {marca(fin)}\n"
                + texto.replace("|", "\n")
            )
    (ruta / "guion.srt").write_text("\n\n".join(bloques) + "\n", encoding="utf8")
