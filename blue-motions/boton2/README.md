# El botón de los 46 años · BLUE-MOTIONS

[Ver el corto](../../videos/BLUE_El_boton_de_los_46_anos.mp4) · [Portada ilustrada](../boton/portada.png) · [Planos](planos.jpg) · [Montaje previo](../boton/README.md)

[MP3 original de BLUE](voz.mp3) · [Texto](voz.txt) · [Subtítulos](guion.srt) · [Marcas de montaje y boca](tiempos.py)

## Edición con voz

El creador aportó la narración de ElevenLabs del 21 de diciembre. La misma toma interpreta a los dos hermanos. Se mantiene el tono y la velocidad de la grabación. La edición dura 50 segundos, con una breve cola para que se asiente la última pregunta. Se conservaron la historia, el puente y la portada del montaje previo de este episodio.

| Tiempo de audio | Puesta en escena | Mezcla |
| --- | --- | --- |
| 0–2,84 | Detalle del dispositivo, camión y cambio de edad en el rostro | Pulsos y motivo de piano |
| 2,84–9,90 | BLUE contempla su muñeca en el andén | Resonancia grave de la estación |
| 9,90–14,12 | Travelling de los dos hermanos en el puente. La hermana se adelanta. | Lluvia y dos cadencias de pisadas |
| 14,12–17,95 | Camión, reacción y pulsación en primer plano | Frenos, bocina y corte del motor |
| 17,95–23,58 | Órbita sobre el cruce y gotas suspendidas | Tics ligados al contador |
| 23,58–29 | Carrera y detalle del envejecimiento de la mano | Pasos, respiración y latido |
| 29–36,73 | BLUE, cada vez más inclinado, saca a su hermana de la trayectoria | Ascenso del piano y vuelta al tráfico |
| 36,73–43,43 | Cruce de miradas. Ella busca a su hermano. | La mezcla se retira durante las dos frases de la niña |
| 43,43–50 | Reacción, lágrima y pregunta al público | Regreso del motivo y caída a silencio |

## Qué cambió

- [Personaje](personaje.py). La fase del paso se calcula con el desplazamiento. El pie de apoyo compensa el avance de la cadera y el pie libre se levanta. La flexión de dos segmentos, la rotación del pecho y los brazos opuestos cambian entre caminar, correr y salir de lado. Un cambio de postura y la respiración acompañan las canas. Las transiciones de apoyo son aproximadas, sobre todo en giros y desplazamientos laterales.
- [Cámara y materiales](film.py). Detalles de iris, capucha, cordones, gorra, tejido y contraluz frío y cálido. La cámara del plano de la mano sigue la transformación del antebrazo. Las marcas de la piel aparecen por etapas. [Óptica](optica.py) añade color, destellos y refracción en los dos cambios de tiempo.
- [Sonido](score.py). La partitura original del episodio sigue las marcas del MP3. La voz reduce el nivel instrumental automáticamente y la pregunta de la hermana tiene un ajuste manual adicional. Se calculan las formas de boca de la niña a partir de vocales y pausas marcadas a mano. BLUE narra fuera de campo. Se trata de una animación de bloques estilizada con trayectorias programadas.
- [Control de manos](medir.py). El ensayo muestrea la separación entre las dos palmas durante el rescate en 102 cuadros. No comprueba todos los contactos de la escena. Para siguientes producciones conviene ensayar un objetivo de muñeca compartido y comprobar el deslizamiento lateral de cada pie en los giros.

## Reproducción

Desde blue-motions, con el entorno del estudio activo y los requisitos del [catálogo](../README.md) instalados

```bash
bash producir.sh boton2 check
PYTHONPATH=. python boton2/medir.py
python subtitulos.py
bash producir.sh boton2
```

[render.sh](render.sh) genera 1500 fotogramas verticales de 1080 × 1920 a 30 fps, mezcla estéreo y comprueba la exportación. Para una nueva mezcla sin tocar el montaje se puede usar `bash boton2/render.sh mezcla` una vez generada imagen.mp4. El plano de la mano se produjo por separado en la entrega y ya está integrado en el código. Puede variar ligeramente la compresión.

## Publicación sugerida

**¿Pulsarías el botón si cada segundo te costara un año?**

Otras opciones de título

- Detuve el tiempo para salvar a mi hermana
- ¿Cuántos años darías por alguien que amas?

**Descripción**

El camión perdió los frenos y mi hermanita estaba en medio del puente. Podía detener el tiempo, pero cada segundo me costaría un año de vida. ¿Qué habrías hecho tú?

Un corto animado de BLUE-MOTIONS con voz de BLUE y música original.

**Etiquetas propuestas** · #BlueMotions #Animacion3D #QueHariasTu #Shorts

Sin verificación de tendencia en tiempo real. Categoría sugerida, Cine y animación. Para elegir miniatura en el video, probar el cruce cerca de 18,9 s.

**Comentario fijado** · Si lo hubieras pulsado, ¿cómo le demostrarías a tu hermana que eres tú?

## Control de la entrega

Decodificación completa del MP4 verificada a 30 fps. Imagen y audio comienzan en cero y duran 50 s. Hay 38 bloques de subtítulos. La pista AAC estéreo midió −14,5 LUFS integrados con pico verdadero de −3,2 dBTP. Revisión visual por muestras del inicio, caminata, manos, rescate y diálogo. La ilustración de portada es una pieza independiente con más detalle que el modelo animado.
