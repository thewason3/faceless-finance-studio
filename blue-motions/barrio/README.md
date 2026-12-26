# El barrio de Blue · Prueba técnica de ocho segundos

[Ver a 1080 × 1920](../../videos/Blue_Barrio.mp4) · [Móvil](../../videos/Blue_Barrio_movil.mp4) · [Seis fotogramas](planos.jpg) · [Vista del barrio](calle.jpg)

Ensayo de ambientación de BLUE-MOTIONS. Se mantiene el personaje aprobado en [Mi infancia en venta](../recuerdos/). Se sustituye el corredor de fachadas de neón de aquel episodio por una calle residencial de día. La profundidad se aprecia en el desplazamiento relativo del tráfico, los postes, los jardines, las viviendas y las colinas.

## Planos

- 0–2,47 s. Seguimiento desde la acera. El paso recorre 1,8 unidades por segundo con ciclos de 1,44 unidades.
- 2,47–4,57 s. Cámara alta sobre el tráfico con la fachada de la casa al fondo.
- 4,57–8 s. Saludo y apertura lateral hacia la siguiente parcela. Se separaron las rutas de los vecinos y se cambió de sitio una farola para mantener visible al personaje.

## Producir

En el entorno Python del estudio con Mesa EGL, FFmpeg y las dependencias de blue-motions, instalar `python -m pip install trimesh==5.2.6`. Desde blue-motions ejecutar `bash barrio/render.sh`. El modo `montar` reutiliza /tmp/calle.mp4. Para revisar posiciones sin codificar el video, ejecutar desde blue-motions `PYTHONPATH="$PWD" python barrio/barrio.py test 0 2 3.2 5.6 7.9` y abrir /tmp/qa.jpg.

- motor.py amplía motor_v2 con materiales de suelo, reflejos simulados en ventanas, sombras filtradas, niebla, follaje animado y carga de GLB con colores de vértice.
- barrio.py construye fachadas, cubiertas, persianas, maceteros, buzones, farolas, vallas, arbolado, aceras y calzada. Usa el reparto de recuerdos para Blue y los vecinos. El diseño actual cubre exteriores, con variantes de una misma estructura de casa. Para otra historia, cambiar la disposición y la arquitectura. Los peatones y autos siguen trayectorias programadas.
- ambiente.py sintetiza pasos, brisa, pájaros y motores en estéreo. Sin música ni locución.

## Recursos

Vehículos sedan.glb, suv.glb y taxi.glb de **Kenney, Car Kit 3.1**, [CC0](assets/License.txt). [Distribución consultada y versión exacta](https://github.com/Arslan12216775/kenney_car-kit/tree/153591d606970058a4d0e44aeadf435c2d3f89ed/Models/GLB%20format). [Autor](https://kenney.nl/assets/car-kit). El resto de la escena se genera mediante código del estudio.
