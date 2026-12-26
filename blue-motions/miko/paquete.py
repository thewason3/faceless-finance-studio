"""Visor editable. Solo el subconjunto de ejecución del estudio aportado."""

from personalizar import zipfile_in, source, Path, zipfile

with zipfile.ZipFile(
    "Blue_Miko_Studio.zip", "w", compression=zipfile.ZIP_DEFLATED
) as out:
    for path in zipfile_in.namelist():
        key = path.split("/", 1)[-1]
        if key in [
            "demo.js",
            "landscape.js",
            "courtyard.js",
            "index.html",
            "assets/ball.json",
            "references/MikoReal.js",
            "references/ComicFX.js",
        ] or key.startswith("vendor/"):
            out.writestr("Blue_Miko/" + key, source(key))
    out.write("Blue_Miko.glb", "Blue_Miko/assets/miko_real.glb")
    out.write("Blue_Studio.html", "Blue_Miko/Blue_Studio.html")
    out.writestr(
        "Blue_Miko/LEEME.txt",
        "Abre Blue_Studio.html para probar el modelo sin conexión. El GLB está en assets/miko_real.glb. Para editar el visor usa un servidor HTTP local con index.html. Mantén aparte los scripts del ZIP original, que pueden sobrescribir el vestuario. Se conserva la licencia Three.js en vendor/LICENSE.",
    )
