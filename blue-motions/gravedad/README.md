# En este pueblo, si no te amarras a las seis… ¡te caes al cielo!

[Video](../../videos/BLUE_Te_caes_al_cielo.mp4) · [Portada](portada.png) · [Hoja de planos](planos.jpg) · [Guion](voz.txt) · [Toma de BLUE](voz.mp3) · [Subtítulos](guion.srt)

## Ficha para YouTube Shorts

**Título recomendado** · En este pueblo, si no te amarras a las seis… ¡te caes al cielo! 😱

Otras opciones

- ¿Por qué hasta las vacas usan cinturón en mi pueblo?
- Sonó la última campanada y empecé a caer hacia arriba

**Descripción**

En mi pueblo los árboles llevan cadenas y hasta las vacas usan cinturón. Ayer estaba tan pendiente del balón que se me olvidó la única regla de las seis. Cuando miré hacia abajo, la cancha ya era del tamaño de una estampilla.

Una aventura original de BLUE-MOTIONS con animación 3D, narración de BLUE y música creada para el episodio.

**Etiquetas sugeridas** · #Animacion3D #Gravedad #BlueMotions #Shorts

La consulta a YouTube devolvió un bloqueo de acceso. Tendencias sin verificar. Categoría propuesta, Cine y animación.

**Comentario fijado** · Si pudieras mandarles un solo objeto a través de las nubes, ¿qué les enviarías?

La portada de ImageGen usa como referencia visual al personaje de [El botón](../boton/portada.png). Es una ilustración aparte. Para seleccionar un momento del Short, probar 0,4 s, cuando el balón y la vaca acompañan a BLUE.

## Montaje y actuación

El primer plano ya muestra una caída hacia arriba. Se deja en suspenso dónde termina. En el último, las dos torres opuestas enseñan qué ve cada pueblo al mirar el cielo.

| Tiempo | Acción y cámara | Banda sonora |
| --- | --- | --- |
| 0–5,39 | BLUE agita los brazos mientras la cancha se aleja bajo sus pies. Una vaca gira a su lado. | Motivo ascendente, golpe y viento |
| 5,39–9,78 | Vuelo sobre la aldea, campana y media vuelta de cámara al invertirse la gravedad | Campanadas con armónicos y pulso grave |
| 9,78–16,55 | Detalles de eslabones, anclajes del auto y hebilla de la vaca | Metal, percusión y mugido sintetizado |
| 16,55–20,8 | BLUE lleva arnés. Al recordar el día anterior cambia la expresión. | Pausa en la música |
| 20,8–24,13 | Travelling frente a tres jugadores. El balón sube, BLUE mira hacia arriba y la cámara corta al campanario. | Botes y última campanada |
| 24,13–27,13 | La mano y la tabla quedan juntas. El travesaño se desprende y salen astillas. | Madera y ráfaga |
| 27,13–32,98 | Giro entre nubes, reacción de miedo y cambio de orientación | Aire en estéreo y cuerdas sintetizadas |
| 32,98–39,98 | Descenso a la plaza turquesa, flexión de rodillas y ocho vecinos que se acercan en arco | Motivo descendente, aterrizaje y pasos |
| 39,98–46,92 | El anciano mira a BLUE y apunta hacia el cielo. BLUE escucha. | El narrador interpreta al anciano y la música baja para dejarle espacio |
| 46,92–53 | BLUE levanta la vista. La cámara se aleja hasta ver los dos mundos separados por nubes. | Breve caída de volumen y acorde final |

## Archivos y reproducción

Desde blue-motions, con el [entorno del estudio](../README.md) activo

```bash
bash producir.sh gravedad check
python subtitulos.py
bash producir.sh gravedad
python ../.agents/skills/blue-motions/scripts/verificar.py salida/gravedad/gravedad.mp4 gravedad/guion.srt 53
```

- [film.py](film.py) construye los dos pueblos, el reparto, los objetos y la cámara con ModernGL. Modifica el sombreado del motor solo en este proceso. La escena usa estructuras escalonadas, sombras direccionales, color de contorno, geometría de nubes y una capa de vapor con ruido multiescala. La toma espacial resume la geografía en dos pequeñas islas.
- [personaje.py](personaje.py) adapta el modelo articulado de BLUE de la entrega anterior. Los brazos, los pies, el flequillo y los cordones reaccionan al ascenso. Las expresiones del anciano usan una secuencia de formas de boca marcada a mano sobre el MP3. Los dos compañeros de fútbol comparten modelos con dos de los ocho vecinos. Hay diez diseños humanos contando a BLUE y al anciano.
- [score.py](score.py) genera el tema Seis arriba, campanas, golpes, aire y efectos con NumPy y SciPy. El nivel de la música sigue la envolvente de la narración aportada por el creador. El MP3 original de ElevenLabs se conserva sin cambios. El montaje usa su velocidad original y una breve cola musical.
- El paso del balón, el agarre, las astillas y la caída tienen trayectorias programadas. No se calculan todas las colisiones ni se simula un volumen atmosférico físico. La próxima prueba de movimiento puede unir la trayectoria del balón al punto de contacto de la zapatilla durante el toque.
- La cancha y el campanario sustituyen la carretera mojada de El botón y el entorno nocturno de Insomnio. La revelación ocurre en un plano general. La apertura, la rotura y el cierre se ensayaron también sin texto.

## Control de entrega

Decodificación completa del MP4 verificada. Imagen H.264 vertical 1080 × 1920, 30 fps, 1590 cuadros y 45 bloques SRT. El audio AAC estéreo y la imagen empiezan en cero y duran 53 segundos. La mezcla codificada midió −14,8 LUFS integrados y −3,2 dBTP. Revisión visual por muestras de la apertura, el agarre, el ascenso, el aterrizaje y el diálogo. El montaje de entrega se codificó por separado y luego se unieron audio y video sin recomprimir.
