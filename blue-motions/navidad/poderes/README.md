# En mi ciudad, cada regalo de Navidad te da un superpoder 🎁

Especial del 25 de diciembre · BLUE-MOTIONS · 53,8 s · 1080 × 1920 · 30 fps. Para revisión, sin publicar en YouTube.

[MP4 Full HD](../../../videos/BLUE_Regalos_superpoderes.mp4) · [MP4 móvil](../../../videos/BLUE_Regalos_superpoderes_movil.mp4) · [Portada](portada.png) · [30 planos](revision.jpg) · [Capturas individuales](capturas/)

## Para YouTube

**Título elegido** · En mi ciudad, cada regalo de Navidad te da un superpoder 🎁

Alternativas

- A todos les tocó un superpoder. A mí, un botón rojo.
- Presioné mi regalo y toda la ciudad perdió sus poderes

**Descripción**

Mi mejor amigo salió volando por el techo y mi hermana detuvo el tiempo. A mí me tocó un botón rojo. Lo presioné justo antes de que apareciera un meteorito.

Historia y animación de BLUE-MOTIONS. Narración con la voz BLUE de ElevenLabs.

#Navidad #Superpoderes #Animación3D

Etiquetas temáticas sin verificación de tendencia. Categoría sugerida de Cine y animación. Para el selector de fotogramas de Shorts, buscar [el despegue a los 0,89 s](capturas/02_techo.jpg) o [el botón a los 17,4 s](capturas/10_boton.jpg). El [retrato promocional](portada.png) está compuesto en 3D por separado.

**Comentario fijado** · Si pudieras abrir un solo regalo, ¿elegirías volar, parar el tiempo o hacerte gigante?

## Dirección y montaje

El narrador es BLUE. La interpretación es voz en off. Participan su amigo de naranja con auriculares, la hermana de rosa, el vecino con casco y Lucas con gorro de Navidad.

| Tiempo | Plano y movimiento |
| --- | --- |
| 0–2,50 | El amigo despega. Corte al exterior del tejado y ascenso por encima de las torres. |
| 2,50–8,18 | Regalo rojo y símbolos de poder. Retroceso al origen del vuelo con el paquete verde y repetición de la rotura desde otro ángulo. |
| 8,18–13,77 | La hermana frena las agujas y los paquetes en el aire. La escala del vecino crece junto al edificio que levanta. |
| 13,77–21,19 | BLUE abre la caja violeta. Primer plano del botón, inserto del dedo y pérdida de poderes. |
| 21,19–30,44 | BLUE se decepciona, mira al cielo y descubre el meteorito. Vista desde el suelo y desde el aire. |
| 30,44–39,98 | Segundo toque. Tres estelas de color rodean al protagonista y vuelven los símbolos de los regalos. |
| 39,98–46,06 | Se congela el tráfico. BLUE crece, despega y el meteorito se separa en fragmentos. |
| 46,06–53,80 | Regreso al salón con el agujero en el techo. Lucas abre la segunda caja y los regalos giran hacia el centro del encuadre. |

### Qué se mejoró

El estadio y las gradas del corto anterior dejan paso a torres de cristal y azoteas nevadas. Se mantiene el montaje con cambios de punto de vista de la historia del policía. En la primera prueba una viga ocultaba la salida del personaje. La nueva cámara cambia de lado al romperse las tablas. También se desplazó el edificio hacia una mano para despejar la cara del vecino. Revisar el inicio sin audio, luego la frase «por el techo» y el segundo toque con voz.

La rotura emplea 36 piezas con trayectoria programada. El reloj, el tráfico y los paquetes comparten el tiempo congelado. Las grietas del meteorito y el borde luminoso del agujero negro se calculan en GLSL. Son efectos estilizados. Los contactos, la gravedad y el cambio de escala se animan a mano. Queda por afinar el apoyo del edificio en la mano y la transición de los fragmentos al desaparecer. No hay simulación orbital.

En Studio, comparar el porcentaje de espectadores que se quedaron mirando y la retención a los dos segundos por separado. Revisar también la segunda vista del vuelo a los seis segundos y la pausa previa al último regalo. El 90 % es una meta, sin garantía de alcance.

## Reproducir

[Texto](voz.txt) · [Toma original](voz.mp3) · [Subtítulos](guion.srt) · [Animación y shaders](film.py) · [Portada en código](portada.py)

MP3 del creador del 24 de diciembre a las 11:43:44. La toma conserva su velocidad. El audio incluye la voz normalizada y un breve relleno silencioso al final. Sin música ni efectos de sonido añadidos. Se conserva el personaje de BLUE y el diseño de Lucas, con un nuevo escenario hecho en el motor del estudio.

Desde [blue-motions](../../README.md) con el entorno activo

```bash
python subtitulos.py
bash navidad/poderes/render.sh
PYTHONPATH=. python navidad/poderes/portada.py
python navidad/poderes/capturas.py salida/navidad/poderes/final.mp4
cp salida/navidad/poderes/final.mp4 ../videos/BLUE_Regalos_superpoderes.mp4
cp salida/navidad/poderes/movil.mp4 ../videos/BLUE_Regalos_superpoderes_movil.mp4
```

El control técnico comprueba H.264, AAC estéreo, resolución, 1.614 cuadros, 57 bloques SRT y decodificación completa en ambas copias.
