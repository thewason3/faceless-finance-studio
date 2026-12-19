# Producción técnica reproducible

Ejecutar los comandos desde la raíz del repositorio, en Bash. El flujo del canal usa Python, NumPy, ModernGL sobre EGL, Pillow, SciPy y FFmpeg. La aplicación de la raíz usa otra pila.

## Preparar el entorno y medir la voz

Consultar [los requisitos del estudio](../../../../blue-motions/README.md). Linux, Python 3.12, FFmpeg con libx264 y AAC, ffprobe, Mesa EGL/OpenGL 3.3 y fuentes DejaVu Sans Bold y Condensed Bold. Para GLB se ha probado Blender 4.3.2 con importador glTF. No instalar Blender para un episodio que no lo utilice.

```bash
git status -sb
skill=.agents/skills/blue-motions
if [ ! -x blue-motions/.venv/bin/python ]; then
  python3.12 -m venv blue-motions/.venv
fi
source blue-motions/.venv/bin/activate
python -m pip install -r blue-motions/requirements.txt
python -m pip check
command -v ffmpeg ffprobe
```

Si falla EGL, comprobar Mesa y probar `export LIBGL_ALWAYS_SOFTWARE=1`. Sustituir los valores de ejemplo de las variables. Si la voz llega en otro formato, conservar el original autorizado y crear una copia MP3 de trabajo o adaptar la decodificación sin alterar la interpretación.

```bash
ep=lavanderia
voz=/ruta/a/narracion.mp3
ffprobe -v error -show_entries format=duration -of default=nw=1 "$voz"
ffmpeg -hide_banner -i "$voz" -af silencedetect=n=-34dB:d=0.13 -f null -
python "$skill/scripts/nuevo.py" "$ep" "$voz" --cola 0.8
```

Escuchar la toma completa por tramos. Las pausas del detector ayudan a ubicar cortes, pero no sustituyen la escucha. Registrar frases reales, acentos, pausas y remate. El generador redondea hacia arriba la duración de la voz más la cola en segundos enteros. Rechaza destinos existentes y duraciones superiores a 180 s. Si hay borradores anteriores, conservarlos y adaptar el trabajo manualmente. No acelerar ni cortar una toma para forzar una duración arbitraria.

## Integrar el episodio en el estudio

El script crea archivos locales en `blue-motions/<episodio>/`. No edita los registros ni hace commit. El agente debe realizar estos cambios. Usar los valores impresos por el generador en lugar de los números de ejemplo.

1. En [producir.sh](../../../../blue-motions/producir.sh), agregar al bloque case antes del comodín una línea como `lavanderia) size=1080x1920; seconds=46; crf=19; fps=30 ;;`. Incluir el nombre en el mensaje de uso y añadir `|| $ep == lavanderia` a la condición que convierte la voz en voice.wav. Si hay preparación de modelos, ejecutarla antes del bloque check.
2. En [subtitulos.py](../../../../blue-motions/subtitulos.py), añadir `("lavanderia", "subs", 46)` a la lista de proyectos. La variable subs de film.py debe ser un literal de texto multilínea. El exportador usa AST sin abrir EGL. Cada línea empieza por segundos desde cero y un espacio antes del texto. Una marca sin texto apaga el subtítulo. Usar | para dos líneas y mantener todas las marcas estrictamente crecientes y anteriores al final.
3. Si cambia el audio, alinear duración en producir.sh, subtitulos.py, SECONDS en film.py, tamaño de track en score.py, voz.txt, tiempos de escena, música y ficha. El render debe emitir exactamente segundos × fps cuadros. La carpeta de trabajo es salida del episodio. Resolver recursos fuente respecto de `Path(__file__).parent`.
4. Editar los archivos generados. Reemplazar por completo el plano de calibración, la cartela de prueba y el texto provisional. Completar la música. No entregar el borrador como episodio.

## Crear en 3D

En film.py, `scene()` usa el tiempo global t en segundos. El eje Y apunta hacia arriba y los rostros miran hacia +Z. `M(x,y,z,s,r,b,a)` compone posición, escala y ángulos en radianes. Encadenar matrices con @ para fijar articulaciones y objetos. `B(x,y,z,ancho,alto,fondo,color,g=G)` agrega una caja local y el argumento s=1 selecciona una esfera. Los colores hexadecimales se escriben sin #. `cam(ojo,objetivo,zoom,roll)` debe ejecutarse en cada rama. `E(inicio,fin)` interpola de 0 a 1 suavemente. Para un contacto rápido conviene calcular trayectoria física y detenerla al tocar el suelo.

El generador extrae el motor y los gestos de [escuela](../../../../blue-motions/escuela/film.py), y solo la paleta de BLUE. Mantener el índice 0. Ampliar cast con tuplas de piel, ropa, cabello y accesorio. Rediseñar los condicionales de face y kid por personaje, pues algunos índices traen rasgos del ejemplo escolar. Aplicar `voice=True` únicamente durante parlamentos visibles. Añadir poses por sílaba según el plano y la toma. Los brazos admiten un ángulo común o dos ángulos independientes. Las sombras provienen de un mapa de profundidad local. Si la escena se aleja, ajustar el volumen de luz y comprobar apoyos.

Para un modelo suministrado, revisar licencia, autor, materiales, escala, pivotes y ejes. Separar piezas móviles del entorno. [El extractor de la isla](../../../../blue-motions/isla/extraer.py) ilustra la conversión a triángulos con Blender. Sus nombres y filtros solo sirven para ese modelo. Crear los apoyos y colisiones necesarios. Archivar modelo y modificaciones si su licencia lo permite. No reutilizar el mundo de la isla.

En score.py, `tone(t,nota_midi,duración,ganancia,panorama)`, `noise(t,duración,Hz_bajo,Hz_alto,ganancia)` y `bend(t,Hz_inicial,Hz_final,duración,ganancia)` son instrumentos. Componer antes de sumar voz. Mantener eventos dentro del montaje. El resultado es mix.wav estéreo a 44,1 kHz. Medir el nivel y escuchar para evitar distorsión o diálogo tapado. Como referencia de trabajo, probar alrededor de −14 LUFS integrados y pico verdadero por debajo de −1 dBTP. Ajustar según la mezcla.

## Previsualizar y renderizar

```bash
bash -n blue-motions/producir.sh
bash blue-motions/producir.sh "$ep" check
out="blue-motions/salida/$ep"
(cd "$out" && python "../../$ep/film.py" check clean)
python blue-motions/subtitulos.py
git status --short
```

Abrir check.jpg y clean.jpg de esa salida. El modo clean corresponde a la plantilla nueva. Elegir en times los momentos que importan, en especial justo antes, durante y después de los contactos. Revisar texto y planos anteriores. El exportador regenera también los SRT históricos. Revisar cambios y preservar ediciones ajenas.

```bash
bash blue-motions/producir.sh "$ep"
mp4="$out/$ep.mp4"
segundos=$(awk '/^SECONDS = / {print $3}' "blue-motions/$ep/film.py")
python "$skill/scripts/verificar.py" "$mp4" "blue-motions/$ep/guion.srt" "$segundos"
ffmpeg -hide_banner -i "$mp4" -af ebur128=peak=true -f null - 2>&1 | tail -14
ffmpeg -v error -y -i "$mp4" -t 4 -vf 'fps=3,scale=180:320,tile=6x2' -frames:v 1 "$out/inicio.jpg"
```

La extracción de SECONDS se aplica a la plantilla nueva. Para un episodio histórico pasar su duración directamente. Por ejemplo, desde la raíz se puede probar el verificador sin renderizar de nuevo.

```bash
python .agents/skills/blue-motions/scripts/verificar.py videos/Si_mientes_te_inflas.mp4 blue-motions/escuela/guion.srt 49
```

El render escribe RGB24 por stdout. Enviar diagnósticos a stderr para no corromper los cuadros. Ejecutar un único proceso por episodio. Si hay cambios de voz o geometría después de validar, volver a exportar y repetir la prueba.
