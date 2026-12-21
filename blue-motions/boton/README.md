# ¿Cuántos años darías por salvar a tu hermana?

**BLUE-MOTIONS · ¿Qué harías tú? · Montaje de prueba de 48 s**
[Video con efectos, música y subtítulos](../../videos/BLUE_Boton_46_previo.mp4) · [Portada ilustrada](portada.png) · [Hoja de planos](planos.jpg) · [Texto para grabar](voz.txt) · [Subtítulos](guion.srt)

El montaje contiene música y efectos originales. Falta el audio hablado del episodio. El gesto de la hermana y la duración son provisionales. Para el siguiente corte, medir el MP3 real, ajustar los cortes, la pregunta final, las pausas, el movimiento labial y la mezcla. Guardar el render con voz con otro nombre.

## Dirección

Cada segundo de tiempo detenido le cuesta un año a BLUE. El rescate dura 46 segundos en la historia, condensados en el montaje. El peaje se entiende por el contador, las canas, la barba y las líneas de la piel. La última pregunta de la niña le da sentido a ese cambio.

| Tiempo | Interpretación y cámara | Sonido |
| --- | --- | --- |
| 0–3,2 s | Muñeca, peligro en el cruce y cambio de edad en el rostro. El público ve el precio antes de conocer la regla. | Golpe grave y tics de anticipo |
| 3,2–11 s | En el andén BLUE levanta la muñeca, mira el botón y duda. | Motivo de teclas y resonancia grave |
| 11–19,45 s | La hermana se adelanta en el paso peatonal del puente. Camión en contrapicado, reacción y dedo sobre la pausa. | Lluvia, pisadas, bocina y frenada |
| 19,45–26,8 s | Órbita alrededor de la hermana, testigos quietos y gotas suspendidas. | Cae el ruido de la vía. Entra el reloj. |
| 26,8–38,65 s | Seguimiento de la carrera, detalle de la mano y rescate lateral por la izquierda del camión. | Cada incremento del contador dispara un tic. Suben el pulso y la respiración sintetizada. |
| 38,65–45 s | El camión pasa. La niña alza la mirada hacia un desconocido y pregunta por su hermano. | Vuelven motor y lluvia. La pregunta aparece escrita. |
| 45–48 s | Primer plano de BLUE escuchando. Lágrima y pregunta al espectador. | Regresa el motivo de teclas. |

BLUE lleva la gorra roja invertida, la capucha amarilla, el flequillo escalonado y la chaqueta azul con franjas blancas de la referencia enviada por el creador. La ilustración de portada se generó con ImageGen y se mantiene separada de la animación. El personaje animado es una adaptación geométrica más sencilla. La cámara del retrato se sustituyó por el dispositivo de muñeca. La hermana se identifica por sus dos moños y la bufanda coral.

## Publicación propuesta

**Título** · ¿Cuántos años darías por salvar a tu hermana?
**Alternativas** · ¿Pulsarías este botón si cada segundo te costara un año? / Detuve un camión con un botón… ¿a qué precio?

**Descripción**
Cada segundo que el mundo se queda quieto, yo envejezco un año. Mi hermanita está en medio de la calle y el camión ya no puede frenar. ¿Qué harías tú?

Historia animada en 3D con música y efectos originales de BLUE-MOTIONS.

**Etiquetas sugeridas** · #BlueMotions #QueHariasTu #Animacion3D #Shorts
La consulta a YouTube no permitió verificar tendencias. Categoría sugerida, Cine y animación. Fotograma alternativo alrededor de 20,5 s con el camión detenido.

**Comentario fijado** · Si solo pudieras detener el tiempo una vez, ¿qué haría que pulsaras el botón?

## Producción reproducible

Desde blue-motions con el [entorno del estudio](../README.md) activo

```bash
bash producir.sh boton check
PYTHONPATH=. python boton/medir.py
python subtitulos.py
bash producir.sh boton
python ../.agents/skills/blue-motions/scripts/verificar.py salida/boton/boton.mp4 boton/guion.srt 48 --fps 24 --size 720x1280
```

- [film.py](film.py) usa el motor PBR v2, geometría propia y dos relojes de animación. La lluvia usa posiciones en el espacio recortadas según el campo de visión. El material de asfalto aproxima reflejos húmedos. El vehículo y los cuerpos siguen trayectorias animadas.
- [personaje.py](personaje.py) adapta el esqueleto del estudio. [medir.py](medir.py) muestrea los centros de las palmas durante la retirada para detectar desviaciones. Es una comprobación aproximada, sin simulación de fuerzas ni colisión individual de dedos.
- [optica.py](optica.py) aplica color frío durante la pausa, luz horizontal y una onda de refracción al detener y reanudar el tiempo. El montaje de trabajo partió de un intermedio H.264 con reemplazos PNG en las secciones corregidas. El script completo aplica los cambios desde la fuente en una sola pasada, con pequeñas diferencias de compresión.
- [score.py](score.py) sintetiza el audio estéreo con NumPy y SciPy. Normalización de prueba con el filtro loudnorm de FFmpeg, objetivo de −16 LUFS y pico verdadero de −1,8 dBTP. Para una mezcla con narración hay que equilibrar otra vez las capas.
- La prueba está en H.264 vertical 720 × 1280 a 24 fps con AAC. Los subtítulos condensan el cierre. Conservar el texto íntegro en la grabación.

## Pauta para próximos episodios

Antes de cada producción, contrastar una mejora técnica con un plano anterior, probarla a escala de teléfono y documentar qué cambia. En esta historia se compararon Insomnio y Deuda con el puente, la aproximación al botón y el rostro envejecido. La siguiente prueba debería fijar los pies al pavimento durante cada apoyo y usar objetivos de agarre compartidos para las dos manos.

La prueba final se verificó por decodificación completa y revisión visual de muestras. Contiene 1152 cuadros y 32 bloques de subtítulos. Tras limitar los transitorios y codificar AAC a 256 kbps se midieron −16,6 LUFS y −3 dBTP.
