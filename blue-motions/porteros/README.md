# ¿Cómo le meto un gol a 1.024 porteros?

[Video vertical](../../videos/BLUE_1024_porteros.mp4) · [Portada](portada.png) · [Planos](planos.jpg) · [Guion](voz.txt) · [MP3 de BLUE](voz.mp3) · [Subtítulos](guion.srt) · [Plan inicial](plan.md)

## Publicación sugerida

**¿Cómo le meto un gol a 1.024 porteros? ⚽**

Mi mejor amigo me retó a meter once goles seguidos. Se olvidó de decirme que cada gol duplicaría los porteros. Con el marcador en diez, me quedaba un tiro y una idea bastante mala.

Una comedia animada de BLUE-MOTIONS con voz de BLUE, música original y un estadio construido en 3D.

**Alternativas** · Cada gol duplica los porteros… ¿llego a once? / Me faltaba un gol y la portería desapareció ⚽

**Etiquetas sugeridas** · #Futbol #Animacion3D #BlueMotions #Shorts

YouTube bloqueó la consulta de etiquetas. No se verificó su tendencia. Categoría propuesta, Cine y animación. Fotograma alternativo para elegir miniatura dentro de Shorts, 0,6 s.

**Comentario fijado** · Te queda un tiro contra 1.024 porteros. ¿Qué les gritarías tú?

## Decisiones de montaje

| Tiempo | Actuación y plano | Sonido |
| --- | --- | --- |
| 0–3,32 | Un guante se aparta y la cámara descubre 32 filas de 32. BLUE mira de lado y abre la boca. | Golpe, grada y silbato |
| 3,32–7,49 | El amigo explica la apuesta levantando el brazo. Arranca el marcador a cero. | Pulso de percusión |
| 7,49–14,07 | Primer gol y duplicaciones con cambios de escala | Pares de notas ascendentes |
| 14,07–19,96 | Chilena lateral, seguimiento del balón, rotura del travesaño y progresión hasta 512 | Impacto, crujido y partículas |
| 19,96–24,76 | La multitud vuelve a llenar el campo. A BLUE le falta un gol. La mirada cambia al ocurrírsele una idea. | Baja el estadio, entra un latido |
| 24,76–30 | BLUE levanta el micrófono y habla. La defensa se divide en dos grupos y despeja la cancha. | Boca animada por grupos de sílabas y pasos en estéreo |
| 30–33,98 | Toque suave, rodadura y guantes rojos que frenan el balón | Notas descendentes y golpe seco |
| 33,98–38 | Plano medio de la abuela con delantal y moño. Primer plano de sus gafas. | La última frase de BLUE se deja sin música |

Se conservaron la velocidad de la narración y sus pausas. La apuesta dura once tiros. El marcador y los cortes condensan los goles intermedios. La atajada conserva la cuenta en diez. La abuela se reserva para el remate.

## Producción reproducible

Desde blue-motions con el [entorno del estudio](../README.md) activo

```bash
bash producir.sh porteros check
python subtitulos.py
bash producir.sh porteros
python ../.agents/skills/blue-motions/scripts/verificar.py salida/porteros/porteros.mp4 porteros/guion.srt 38
```

- [Escena](film.py). Cancha de arena al atardecer, gradas de madera, palmeras, focos y arcos de franjas rojas. La defensa se genera en 3D con una matriz por pieza e instancias de una malla ligera. La formación completa usa 1.024 porteros, cada uno con 18 piezas. El plano de apertura se probó sin texto. Frente al vuelo de Gravedad y al rescate de El botón, la escala de la multitud cuenta el conflicto y un personaje inesperado resuelve la historia.
- [Personajes](personaje.py). Modelo de BLUE adaptado del estudio. El disparo usa una posición objetivo para la zapatilla y el salto gira sobre la cadera. El balón, los guantes y el travesaño siguen trayectorias programadas. Los contactos son aproximados, sin simulación de colisiones de toda la multitud.
- [Audio](score.py). NumPy y SciPy generan música, público, silbato y efectos. La mezcla atenúa el acompañamiento durante la voz aportada por el creador. FFmpeg codifica el resultado. La portada se generó con ImageGen usando la ilustración del episodio anterior como referencia de BLUE. Es una ilustración independiente y tiene más detalle que la animación.
- Para evaluar esta prueba de comedia corta, comparar con otros Shorts del canal en las mismas primeras 24 y 72 horas. Separar el porcentaje que se quedó mirando del porcentaje medio visto y revisar las caídas antes de la chilena, durante el grito y al llegar a la línea.

## Control de entrega

Se verificó la decodificación del MP4 completo, 1.140 fotogramas verticales a 30 fps, 38 s, 1080 × 1920 y 29 bloques SRT. La pista AAC estéreo midió −15,7 LUFS y un pico verdadero de −3,2 dBTP. Se escuchó la mezcla y se revisaron muestras visuales de los primeros cuatro segundos, los contactos y el remate.
