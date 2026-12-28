# Blue V3 en el mercado

[Prueba vertical de 5 s](Blue_Paseo.mp4) · [Cuatro fotogramas](Paseo.jpg)

Una sola toma de seguimiento. El protagonista lleva el kimono, los guantes y el peinado de Blue V3. La prueba combina su rig de Miko con una calle construida para Blender EEVEE. Es un ensayo de movimiento y puesta en escena, sin narración ni música. Los figurantes tienen animación simplificada. El enfoque se aplica en composición mediante una máscara proyectada, con desenfoque reducido en el suelo cercano. Las trayectorias están animadas a mano.

## Reproducir

Desde esta carpeta, con la carpeta hermana `velocidad` del mismo repositorio disponible. Se usaron Blender 4.3.2, Python 3 con numpy, scipy, Pillow, opencv-python-headless y playwright, Chromium en PATH, FFmpeg con libx264, ImageMagick y la fuente DejaVu Sans Bold de Linux.

```sh
python bake.py
python coords.py
bash run.sh check
bash run.sh
bash finish.sh
```

- `rig.js` utiliza el GLB de Blue, el controlador MikoReal y los guantes de velocidad. Calcula las rodillas y los tobillos por cinemática inversa. El avance de 1,2 m/s se compensa durante el apoyo. Cada paso dura 0,495 s.
- `bake.py` abre un servidor local efímero para Chromium. `coords.py` prepara las mallas, las coordenadas de Blender y el atlas de expresiones en cache.
- `run.sh` combina calle.py, set.py, extras.py y fin.py. La opción check genera cinco muestras en /tmp. La ejecución completa conserva los PNG existentes de frames para reanudar el trabajo. Si cambias la animación, mueve los fotogramas afectados fuera de frames antes de repetirla.
- `focus.py` replica la cámara y la trayectoria de la mariposa. Mantén esas fórmulas sincronizadas si cambias el encuadre. `audio.py` sintetiza pasos, ambiente, tráfico y aleteo. `finish.sh` exporta y decodifica el MP4 de 540 × 960, 20 fps, 100 fotogramas y audio AAC estéreo.

Para otra prueba revisa las oclusiones durante todo el recorrido, en particular cuando un peatón vaya en sentido contrario. Confirma el contacto de ambos zapatos con la acera y que el gesto de Blue se lea en tamaño de móvil.
