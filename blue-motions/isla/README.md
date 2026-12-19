# La isla que nos seguía

[Corto](../../videos/La_isla_que_nos_seguia.mp4) · [Portada](portada.png) · [48 vistas](planos.jpg) · [Subtítulos](guion.srt)

Producción con [narración de BLUE](voz.mp3) y [guion](voz.txt). Toma completa de ElevenLabs aportada por el creador, 59,44 s de audio decodificado. Duración del montaje de 61 s.

## Notas para el montaje de voz

- 0,00–2,96 s. Dejar libre el acento en «TRES». Usar el paso de la isla junto a la boya para reforzar «persiguiéndonos». La siguiente frase empieza a los 3,24 s.
- 21,81 s. En «A las tres de la mañana» la voz baja. Reducir el oleaje para conservar el susurro.
- 30,23–30,55 s. Aprovechar el hueco tras «Entonces» para el primer golpe fuerte bajo la mochila.
- 40,99–43,14 s. «La playa abrió un ojo». La pausa previa dura unos 0,20 s. Probar un corte de música desde «la playa» y sincronizar el párpado con «ojo».
- 47,21 s. Al repetir «tres días», enlazar con el plano de la persecución desde el punto de vista de la madre.
- 56,97 s. «¿Ves?». Mantener la pausa de la toma antes de «Ella sí sabe llegar» y cortar a la reacción del hermano.

## Publicación

**Título** — ¡Una isla nos persiguió durante 3 días! 🏝️

Dos alternativas

- Soltamos el ancla… y la playa se acercó sola
- Mi hermana decía que yo remaba en círculos. Hasta las 3 de la mañana.

**Descripción para copiar**

Cada mañana despertábamos en la misma playa. Mi hermana le echaba la culpa a mi forma de remar. Esa noche echamos el ancla y esperamos a ver qué pasaba. Una aventura de BLUE-MOTIONS.

Modelo 3D «Low Poly Island» de EdwinRC (https://sketchfab.com/Edwin3D), bajo CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Original en https://sketchfab.com/3d-models/low-poly-island-5942986ea47e42a2a6e1586d5e795280. Adaptamos la arena y las palmeras, cambiamos escala, materiales y movimiento y sustituimos el agua.

#Shorts #Animacion3D #Aventura #BlueMotions

**Comentario fijado** — ¿Qué creías que había debajo de la isla antes de que se abriera el ojo? 👀

Etiquetas temáticas. No se pudo verificar su popularidad en YouTube México mediante Google Trends por un error de acceso 403. La portada es una ilustración promocional de ImageGen. El fotograma de 2,6 s sirve como alternativa dentro del selector de Shorts.

## Producción

Desde blue-motions con el [entorno del estudio](../README.md) activo y Blender 4.3.2 en PATH, ejecutar lo siguiente.

```bash
bash producir.sh isla check
bash producir.sh isla
python subtitulos.py
```

- [extraer.py](extraer.py) lee el [GLB original](low_poly_island.glb) en Blender y genera la malla temporal de la playa y la vegetación en salida/isla/palmas.npy.
- [film.py](film.py) usa ModernGL y GLSL para el mar, las luces, los personajes y la animación a 30 fps. Las palmeras se mueven con la isla. La boya marca la distancia que recorre. Tras la persecución, la cámara gira sobre el bote, sigue el ancla bajo el agua y vuelve a sumergirse al abrirse el ojo.
- La hermana lleva trenzas y un chaleco naranja. La cubierta, los pies y los dos cuerpos comparten la inclinación del bote. Los remos parten de la posición de las manos. El agarre del brazo se representa en un plano detalle. Los contactos están coreografiados. No hay un motor general de colisiones ni simulación hidrodinámica.
- [score.py](score.py) genera música y efectos en estéreo con NumPy y SciPy. Motivo de tres notas al principio, pulsos graves en la noche y cuerdas tras la revelación. Se conservó la toma de BLUE completa a su velocidad original. FFmpeg codifica H.264 y AAC en salida/isla/isla.mp4.

## Prueba independiente de actuación facial

[Ver la prueba de 5,4 s](Prueba_gestos.mp4). El montaje original permanece intacto. Ejecutar `bash isla/prueba.sh` desde blue-motions con el entorno del estudio activo. El resultado se genera en salida/isla/gestos.mp4.

[gestos.py](gestos.py) define manualmente las aperturas y la forma de la boca según las sílabas de la hermana. Incluye dientes, lengua, mirada lateral, parpadeos, movimiento de cejas e inclinación de la cabeza. Se usa el audio del montaje original y se prolonga el plano del hermano para mostrar su reacción. Las marcas de tiempo corresponden solo a este diálogo.
