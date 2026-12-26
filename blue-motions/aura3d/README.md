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

## Movimiento reutilizable para próximos episodios

[Prueba muda de 8 s](marcha.mp4) · [Poses](marcha.jpg) · [Escenas de ejemplo](prueba.py)

El episodio anterior mantiene su montaje. En los nuevos planos, usar [marcha.py](marcha.py) para generar poses en coordenadas de mundo y [rig.py](rig.py) para dibujar las piernas y zapatillas en 3D con el torso vectorial de Aura. La cámara se puede mover independientemente. Ejemplo para la escalera del estudio desde aura3d con el entorno activado.

```python
from marcha import pose
from rig import render
from mundo import S, world

def subir(t):
    p = pose(t, origin=(-.04,0,0), step=.66, rise=.33, cadence=2.35)
    S.objs = [row.copy() for row in world["walk"]]
    S.cam(p.root + [1.8,1.8,5.9], p.root + [0,.15,0], 1.88)
    return render(p,t)
```

- 0–3 s. Marcha en horizontal. El talón apoya primero, el pie permanece plantado y la puntera sirve de pivote al salir. El balanceo de la pelvis y los brazos acompaña a cada zancada.
- 3–6 s. Escalones de 0,66 de fondo y 0,33 de alto. El pie sube antes de avanzar. Ajustar origin a la primera huella, yaw en radianes desde +X hacia +Z y cadence en pasos por segundo. Usar tiempo local por toma.
- 6–8 s. Con jump=True se prepara el salto, se despega a los 0,32 s y se aterriza a los 1,16 s. Las rodillas amortiguan el impacto. Ajustar spread en grados para abrir los brazos.

Ejecutar `source ./env`, `$py test_marcha.py` y `bash prueba.sh`. Se comprueban puntos de suela, estabilidad del pivote en tres orientaciones y longitud de los huesos en el salto. La demostración usa 720 × 1280 a 30 fps. El motor mantiene 1080 × 1920 por defecto.

La cinemática usa superficies conocidas, sin detección general de obstáculos. Al cambiar las medidas, adaptar las pruebas al nuevo suelo. La sombra del torso se aproxima con volúmenes. Evitar vistas traseras hasta preparar una vista dorsal del personaje.

### Pantalón continuo

[Comparación ampliada](detalle.jpg) de la marcha, la escalera y el aterrizaje. A la izquierda aparece la prueba inicial de ba7f235 y a la derecha la versión actual. [La geometría del pantalón y el calzado](pantalon.py) se genera en Python. Cada pernera se deforma con la cadera, la rodilla y el tobillo. Las franjas comparten la superficie de la tela. Comprobar el contorno en flexión y el contacto de las zapatillas con cada nueva coreografía. Las pruebas de apoyo usan la base ideal del pie. El borde redondeado del calzado puede despegarse ligeramente al pivotar.
