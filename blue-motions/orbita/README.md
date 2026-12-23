# ¿Puedo marcar un gol desde el espacio? ⚽🚀

[MP4 Full HD](../../videos/BLUE_Gol_desde_el_espacio.mp4) · [Versión móvil](../../videos/BLUE_Gol_desde_el_espacio_movil.mp4) · [Capturas reales](capturas/) · [Vista conjunta](revision.jpg) · [Portada ilustrada](portada.png) · [Texto](voz.txt) · [Voz](voz.mp3) · [Subtítulos](guion.srt)

## Ficha para YouTube Shorts

**Título recomendado** · ¿Puedo marcar un gol desde el espacio? ⚽🚀

Otros títulos posibles

- Intenté meter un gol desde 100 kilómetros de altura
- ¿Desde qué altura se vuelve imposible marcar un gol?

**Descripción**

Empecé a diez metros. Después subí a un edificio y terminé en el ala de un avión. Para el último tiro conseguí un cohete. ¿Cómo se apunta a una portería que ya ni se ve?

Animación 3D de BLUE-MOTIONS. Voz de BLUE y música original. Cartografía de Natural Earth.

**Comentario fijado** · Si te prestara el cohete para un solo tiro, ¿a qué parte de la portería apuntarías?

**Hashtags sugeridos** · #Futbol #Animacion3D #Shorts #BlueMotions

No se verificó tendencia. Google Trends para búsquedas de YouTube en México devolvió un bloqueo HTTP 403. Categoría sugerida, Cine y animación. Como fotograma de miniatura en Shorts probar 1,55 s. La ilustración independiente de ImageGen se basó en una prueba del primer plano espacial y muestra a BLUE en dos escalas. Las imágenes de capturas/ provienen del MP4.

## Montaje basado en la toma definitiva

| Segundos | Acción y cámara | Sonido |
| --- | --- | --- |
| 0–4,52 | El balón pasa en primer plano y muestra a BLUE flotando con la Tierra y el cohete detrás. Del susto a la sonrisa. | Pulso bajo, entrada de acordes, transición al estadio |
| 4,52–8,93 | Plataforma, acercamiento al pie, salida del balón y primer gol por la izquierda | Silbato, patada a 7,39 y grada a 8,04 |
| 8,93–16,03 | Cámara sobre el edificio, vista en primera persona, corrección a la derecha y tiro hacia el otro lado | Segundo disparo a 14,38 y celebración a 15,14 |
| 16,03–25,86 | BLUE levanta la mano, aparece el avión. Giro sobre el ala y gesto de búsqueda. | Turbinas, aire y patada a 25,75 |
| 25,86–29,32 | Caída al estadio y rebote en el poste derecho entre dos anillos oscuros | Primer golpe metálico a 27,02 |
| 29,32–35,51 | Encuadre que se abre hacia el cohete, seguimiento del ascenso y contador de altura | Encendido, pulsos sucesivos y motor |
| 35,51–42,79 | Equipo espacial sobre el modelo original, mira de trayectoria y patada en suspensión | Tonos de cálculo y golpe a 42,34 |
| 42,79–48,77 | Balón en rotación con estelas, aproximación a la Tierra, nubes y estadio | Aire, percusión y aceleración |
| 48,77–53,40 | Cámara lenta hacia la misma marca, rebote, guantes cruzados y sonrisa del portero | Baja la música. El metal suena a 50,63 antes de «¿En serio?». Cierre con la frase de BLUE |

La voz de ElevenLabs de 53,394 segundos se conserva sin variar su velocidad. Se interpreta como narración en primera persona. La cara reacciona a lo que ocurre. Los rótulos y los subtítulos son capas independientes. Sin créditos ni pausa después del remate.

## Producción

El [motor](../motor_v2.py), la [articulación original de BLUE](../porteros/personaje.py), el balón y el esquema de iluminación de Porteros se conservan. [film.py](film.py) construye una cancha verde entre torres de cristal, con gradas de colores y focos. Frente al campo de playa y la multitud de porteros del reto anterior, aquí se reconoce a un guardameta por sus guantes y su cambio de actitud. La ciudad se modeló para mirar hacia abajo desde las plataformas. Se añadieron el avión, el cohete, la Tierra y un portero con brazos específicos para el remate.

Las distancias y las velocidades están comprimidas para contar el reto. Los contactos y la suspensión en el ala están coreografiados. Las alturas son parte de la ficción. El globo usa una proyección en el shader del fondo y nubes procedurales sobre [Natural Earth, 1:110m land](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson), datos de dominio público incluidos en tierra.geojson. El resto del escenario y los actores usan geometría 3D. [score.py](score.py) sintetiza la música, el público, los motores y el impacto metálico con NumPy y SciPy.

Desde blue-motions con el [entorno del estudio](../README.md) activo

```bash
bash producir.sh orbita check
python subtitulos.py
bash producir.sh orbita
python ../.agents/skills/blue-motions/scripts/verificar.py salida/orbita/orbita.mp4 orbita/guion.srt 53.4
python orbita/capturas.py salida/orbita/orbita.mp4
ffmpeg -i salida/orbita/orbita.mp4 -vf scale=540:960 -preset veryfast -crf 24 -c:v libx264 -c:a aac -b:a 128k -movflags +faststart salida/orbita/movil.mp4
```

## Seguimiento editorial

Comparar con el reto de los porteros a igual tiempo desde publicación. Separar el porcentaje que se quedó mirando de la duración media y el porcentaje medio visto, porque este episodio dura más. Revisar la curva a los tres segundos, en la pausa tras el primer poste y justo antes del impacto final.

## Control de entrega

Los dos MP4 pasaron la decodificación completa y la verificación de 1.602 cuadros y 55 bloques SRT. Se escuchó la mezcla completa y se revisaron muestras visuales con y sin texto, además de las 15 capturas del archivo exportado. La pista AAC estéreo del original midió −14,7 LUFS y −3,1 dBTP. La versión de teléfono conserva la duración y reduce la resolución a 540 × 960.
