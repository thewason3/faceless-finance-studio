# Altura · La vuelta del avión

[Prueba de 5 segundos](../../videos/Blue_Altura.mp4) · [Ocho momentos](planos.jpg)

Ensayo 2.5D de actuación para la academia flotante. Sin narración. Axel dirige un avión amarillo hacia Blue, que cambia su trayectoria con la mirada. El avión regresa a la frente de Axel. El último gesto permite evaluar sorpresa y parpadeo.

| Tiempo | Encuadre y actuación |
| --- | --- |
| 0–0,96 | Axel sonríe. La cámara se abre mientras eleva el brazo. |
| 0,96–1,86 | La trayectoria cruza la terraza de la academia. |
| 1,86–3 | Blue parpadea, cambia la mirada y gira el avión. |
| 3–3,84 | Regreso hacia Axel. |
| 3,84–5 | Impacto, retroceso y caída del papel. |

El fondo se modela en Blender 4.3.2 con Python y se renderiza en Cycles. La cámara simula profundidad al componer esa capa con las nubes, la barandilla, los banderines y los pétalos. Los estudiantes son dibujos vectoriales originales por capas, animados con Skia. El acabado plano utiliza sombras recortadas y contornos de grosor variable. Los cambios de expresión, las rotaciones y los efectos de sonido se programaron para esta prueba. No se incorporó material audiovisual de la referencia.

La prueba evalúa silueta, color y legibilidad. Las piernas permanecen en posición de apoyo y los personajes tienen una sola vista de tres cuartos. Para tomas orbitales se necesitarían nuevas vistas o mallas 3D. Conservar aparte el Blue de la serie anterior.

## Reconstrucción

Desde blue-motions, con FFmpeg, Blender, el entorno Python del estudio y skia-python 144.1, ejecutar

```bash
.venv/bin/python -m pip install skia-python==144.1
bash altura/render.sh
```

El guion genera el campus temporal en /tmp, sintetiza el sonido estéreo y codifica 150 fotogramas verticales. Para revisar poses con el fondo ya creado ejecutar desde altura la orden `../.venv/bin/python ani.py test` y consultar /tmp/a.jpg.
