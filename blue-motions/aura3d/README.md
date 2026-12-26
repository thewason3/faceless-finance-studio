# Academia Aura · La escuela flotante en 3D

[Full HD](../../videos/Blue_Aura_3D.mp4) · [Móvil](../../videos/Blue_Aura_3D_movil.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Comparativa](comparacion.jpg)

La comparativa muestra la [primera versión](../aura/README.md) a la izquierda y la nueva a la derecha. Arriba se ve la escalera a los 6 s. Abajo, Blue y Axel en el patio a los 13,43 s.

## Cambios de producción

- [Escenarios](mundo.py). La escuela tiene un reloj, torres, banderas, patio y escalinata. Las plataformas de la ciudad y el tren se ven desde varios ángulos. La cámara sigue el ascenso por los escalones y gira durante la caída.
- [Iluminación](motor.py). Adaptación de [StudioV2](../motor_v2.py) con geometría instanciada, mapas de sombras, cristales con reflejo del cielo, nubes y bruma por distancia.
- [Personajes](film.py). Conservan el diseño vectorial de Aura. Las zapatillas se dibujan desde delante, con inclinación según el plano y el lado del cuerpo. El tobillo compensa la rotación de la pierna. Para subir, se proyectan los puntos de apoyo de cada pie y se calcula la flexión de las rodillas mediante cinemática inversa.
- El contacto con el suelo y las sombras de los personajes son aproximados. Revisar especialmente el cruce de las piernas al subir. Como siguiente mejora, ajustar las rotaciones de cadera y dibujar más ángulos de las manos al sujetarse.

## Reproducción

Desde blue-motions usar el entorno .venv del estudio con [dependencias](../requirements.txt), skia-python 144.1, trimesh 5.2.6, EGL con OpenGL 3.3, DejaVu Sans Bold y FFmpeg con libass. Conservar el MP4 original para reutilizar la mezcla de [voz](../aura/voz.mp3), [música y efectos](../aura/score.py) sin recodificarla. Se mantienen los tiempos de los [subtítulos](../aura/palabras.ass).

```bash
cd aura3d
source ./env
$py film.py test 0 6 13.43 29 44
$py portada.py
bash render.sh
bash entrega.sh
```

La prueba rápida produce /tmp/aura3.jpg. El render completo genera 1422 fotogramas a 1080 × 1920 y 30 fps. La entrega crea la copia móvil a 540 × 960, verifica ambos archivos y extrae capturas.

## Publicación

**Mis compañeros vuelan y yo subo 8.000 escalones**

En mi escuela, el que tiene dinero se compra alas. Axel me empujó al vacío y Lía saltó detrás de mí. Para salvarla tuve que revelar el secreto que papá me pidió guardar.

#BlueMotions #EscuelaFlotante #Animación #Shorts

Comentario sugerido — ¿Qué harías con la pulsera de Axel si pudieras decidir su castigo?

Se verificaron ambos MP4 con decodificación completa y revisión visual por muestreo. Las tres pistas AAC coinciden byte por byte con la mezcla original.
