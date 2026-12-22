# Desperté y era el único habitante de mi ciudad

[Video vertical](../../videos/BLUE_Ciudad_vacia.mp4) · [Portada](portada.png) · [Planos](planos.jpg) · [Narración](voz.mp3) · [Texto de la toma](voz.txt) · [Subtítulos](guion.srt)

## Publicación sugerida

**Desperté y era el único habitante de mi ciudad 😨**

Otras opciones

- ¿Qué harías si mañana desapareciera toda tu ciudad menos tú?
- El desayuno seguía caliente… pero todos habían desaparecido

**Descripción**

La comida de mamá todavía estaba caliente. Afuera, los semáforos seguían cambiando de color, pero nadie cruzaba la calle. Por unas horas tuve la ciudad de mis sueños. Hasta que se hizo de noche.

Una historia de ficción de BLUE-MOTIONS con narración de BLUE, animación 3D y música original.

**Etiquetas sugeridas** · #QuePasariaSi #Animacion3D #Misterio #BlueMotions #Shorts

El acceso a Google Trends para YouTube en México devolvió un error 403. No se verificaron tendencias. Categoría sugerida, Cine y animación.

**Pregunta para fijar** · Si vieras esa primera bengala, ¿saldrías esa noche a buscar a quien la encendió o esperarías al amanecer?

**Selección dentro de Shorts** · Probar el fotograma alrededor de 38,2 s por la luz roja en la cara. Para una miniatura de día, 2,1 s. La portada externa es una ilustración de ImageGen con la referencia de BLUE de [Porteros](../porteros/portada.png). Es más detallada que el video y solo muestra la primera señal.

## Dirección y montaje

| Tiempo aproximado | Movimiento y actuación | Sonido |
| --- | --- | --- |
| 0–4 s | BLUE busca a alguien con la mirada. La cámara se eleva y abre el encuadre hasta que vemos los coches detenidos en distintos ángulos. | Pulso grave y pitidos sin tráfico |
| 4–11 s | Cruce, cámara a la altura del auto, desayuno. El vapor de la taza es la pista del tiempo transcurrido. | Viento y notas espaciadas |
| 11–17,5 s | Se relajan las cejas. BLUE camina y empuja el carrito de dulces por un pasillo de colores. | Entran el bajo y la melodía punteada |
| 17,5–22 s | Seguimiento del descapotable, corte al vagón y retirada hacia la rueda de la fortuna. BLUE baja los brazos. | Aceleración y traqueteo |
| 22–30 s | El cielo se oscurece. Se apagan las ventanas, desaparece la cobertura del teléfono. | Se retira la percusión y se oye el corte eléctrico |
| 30–37 s | El plano se aparta de la cara asustada. Un elevador exterior lleva a BLUE hasta la azotea. | Latidos y motor del elevador |
| 37–42,6 s | La bengala tiñe el rostro y la gorra. BLUE baja el brazo mientras espera. | Encendido y silencio relativo |
| 42,6–51 s | Tres respuestas sucesivas. Corte a la reacción de BLUE al entender la señal. | Campanas afinadas con cada respuesta y acordes en ascenso |
| 51–56 s | Una vista aérea estilizada separa los núcleos urbanos. Cada uno tiene una señal. | Cola musical tras la última palabra |

La voz es narración interior de principio a fin. Se conservan su velocidad y sus pausas. Los ojos, la boca y los brazos expresan el ánimo. La bengala sigue el hueso de la mano. Los agarres, la conducción, la caída de la luz y los recorridos del parque están coreografiados. La física de colisiones es aproximada. El deportivo amarillo es un diseño cúbico genérico. El ascenso en elevador sustituye las escaleras del boceto. El último plano condensa la geografía para representar la deducción de BLUE.

En Insomnio, la luz perseguía a los habitantes. Aquí la ausencia de luz conduce al encuentro. Se construyeron nuevas fachadas con ventanas programadas, el cruce con vehículos abandonados, el comedor, la tienda, el parque y la azotea. Frente a la multitud de Porteros, la escala se aprecia por el vacío. La apertura de Gravedad seguía a BLUE en el aire. Aquí él se queda en el suelo.

## Reproducción

En la carpeta blue-motions y con el [entorno del estudio](../README.md) activo

```bash
bash producir.sh solo check
python subtitulos.py
bash producir.sh solo
python ../.agents/skills/blue-motions/scripts/verificar.py salida/solo/solo.mp4 solo/guion.srt 56
```

[film.py](film.py) usa ModernGL, el [motor](../motor_v2.py) y el [personaje articulado](../porteros/personaje.py). [score.py](score.py) usa NumPy, SciPy y FFmpeg. La escena, el guion de tiempos y la partitura están en estas fuentes. La edición completa dura 56 segundos. Archivo de voz aportado por el creador, ElevenLabs blueoficial v4. No se necesitan credenciales para reproducir el montaje.

## Qué observar después del estreno

Revisar la curva a los cuatro segundos, el cambio de emoción a los 22 y la espera de la respuesta entre 38 y 43. Comparar las visualizaciones interesadas y el porcentaje medio visto en ventanas equivalentes. Para una continuación, distinguir las peticiones espontáneas de seguir la historia de las respuestas a la pregunta fijada.

## Control de entrega

Se verificó la decodificación de los dos MP4 con 1.680 cuadros a 30 fps y 51 bloques de subtítulos. Se escuchó la mezcla y se revisaron muestras visuales con y sin texto, incluido un fotograma por segundo del MP4 final. La pista estéreo Full HD midió −15,2 LUFS y −3,1 dBTP. La [copia ligera para teléfono](../../videos/BLUE_Ciudad_vacia_movil.mp4) mantiene la duración completa. Para recrearla desde blue-motions

```bash
ffmpeg -i salida/solo/solo.mp4 -vf scale=540:960 -preset veryfast -crf 24 -c:v libx264 -c:a aac -b:a 128k -movflags +faststart salida/solo/movil.mp4
```
