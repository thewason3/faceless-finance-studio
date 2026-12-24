# Los nefilim · Prueba de personajes

Ensayo visual de cinco segundos sin audio ni rótulos. La escala de ocho metros, el guerrero y el encuentro son licencias artísticas inspiradas en Génesis 6,4. El texto no especifica esa estatura.

A diferencia de la ciudad navideña de BLUE, aquí la silueta del guerrero turquesa enmarca al gigante de rojo entre columnas de arenisca. Ambos tienen cejas y pupilas animadas, barba por mechones y capas por segmentos.

- 0–1,1 s. El guerrero parpadea, levanta la mirada y cambia el ángulo de la lanza.
- 1,1–3,6 s. La cámara asciende detrás de su capa y revela la escala del gigante con el sol a contraluz.
- 3,6–5 s. El gigante se inclina hacia la cámara.

La barba se acortó para despejar la túnica. Las capas tienen movimiento procedural. Queda pendiente simular la tela con colisiones.

Desde blue-motions con el entorno Python de la guía, EGL y FFmpeg disponibles, ejecutar

```sh
export PYTHONPATH="$PWD"
cd biblia/nefilim
python prueba.py test  # muestra en /tmp/v.jpg
python prueba.py       # 150 cuadros a 30 fps en videos/Nefilim_prueba.mp4
```
