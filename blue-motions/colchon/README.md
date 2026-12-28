# En este pueblo todos trabajan… menos yo

[Ver el Short](Blue_Colchones.mp4) · [Fotogramas](Capturas.jpg) · [Subtítulos](Blue.srt)

**Título sugerido** En mi pueblo hasta mi perro tiene trabajo… y yo no 😂

También se puede probar «Todos trabajan menos yo» o «Duré 40 minutos de mesero. Mi perro lleva más tiempo trabajando».

**Descripción** Mi familia entera tiene trabajo. Hasta mi perro trabaja en el aeropuerto. Yo solo buscaba algo que se me diera bien sin quitarme el tiempo libre.

**Comentario fijado** ¿Cuál fue el trabajo en el que menos duraste y qué pasó?

Hashtags temáticos sin verificación de tendencias en tiempo real
#Shorts #Humor #Animación3D #BlueMotions

## Producción

40,54 s, 973 cuadros a 24 fps, 720 × 1280 nativos. Voz proporcionada por el creador. Sonido y música originales. La referencia aportada orientó el movimiento de cámara y la continuidad. El pueblo, la familia, el perro, la utilería y la animación se construyeron en código. Se usa el GLB de Blue V3 y su controlador de expresiones MikoReal desde velocidad. El render utiliza el motor ModernGL del canal con sombras y un shader para el personaje.

El recorrido de cámara interpola altura, objetivo, ángulo y distancia sin cortes de plano. La calle condensa distancias y tiempos. Blue vuelve a aparecer al otro lado del aeropuerto. Las poses, el movimiento de los objetos y la caída son coreografía manual. La apertura de boca responde a la intensidad de voz, sin identificación de fonemas. Los extras usan rig simplificado.

Desde esta carpeta con Python 3, NumPy, SciPy, Pillow, Playwright, Chromium en PATH, ModernGL con EGL, OpenCV, DejaVu Sans Bold y FFmpeg con libass y libx264

```sh
bash render.sh
bash finish.sh
```

prepare.py analiza la voz y calcula la marcha. bake.py ejecuta rig.js en Chromium local y guarda matrices y expresiones en cache. pelicula.py prepara la geometría y la cámara. timing.txt contiene tiempos de inicio aproximados por palabra obtenidos con Whisper y puntuación revisada. texto.py los agrupa en 60 subtítulos y resalta palabras en ASS. sonido.py mezcla la voz con percusión, pizzicato sintetizado, ambiente y efectos de acciones. finish.sh genera el MP4 y verifica la decodificación completa.
