# ¿Cómo puede ganarte tu abuelo si corres a 500 km/h?

[Vídeo V2](Blue500_V2.mp4) · [Portada](Portada.jpg) · [Planos](Planos.jpg) · [Estudio](../../estudio_v3/) · [Primera versión](../../../videos/Blue500.mp4)

[Guion](../voz.txt) · [Voz del creador](../voz.mp3) · [Subtítulos](../Blue500.srt) · [Código de sonido](../producir.py) · [Animación](rodaje.py)

## Publicación

**Título recomendado** Corro a 500 km/h y mi abuelo me apostó 100 dólares 😳

Alternativas

- Mi abuelo tiene 87 años. ¿Cómo piensa ganarme una carrera?
- ¿Qué pasaría si pudieras correr a 500 km/h?

**Descripción** Puedo adelantar a un deportivo, correr sobre el agua y alcanzar un avión. Mi abuelo camina con bastón y dice que puede ganarme. Solo pide una condición.

Animación original de BLUE-MOTIONS con Blue V3. Modelo y narración aportados por el creador. Three.js r169 [MIT](../vendor/LICENSE). Música y efectos originales de esta historia.

**Comentario fijado** Si ya sabes que tardas 35 metros en reaccionar, ¿en qué punto empezarías a frenar?

Hashtags temáticos sin comprobación en tiempo real de tendencias
#Shorts #Animación3D #Supervelocidad #BlueMotions

Categoría sugerida de Cine y animación. Como alternativa a la portada, elegir el fotograma del cruce con el deportivo alrededor del segundo 25,6.

## Dirección y montaje

La V2 mantiene la voz, los efectos, la música y el guion originales de este mismo episodio. El cambio está en la animación, la ciudad, la fotografía y el reparto. Frente a la primera versión del reto se ven toldos, palmeras, ventanas con reflejos, luces sobre la pista y un giro de cámara hacia el obstáculo. Frente al pueblo de los colchones, la cámara empieza junto al corredor, sigue la acción hacia la derecha y asciende para mostrar la escala de la carrera. La cocina da al accidente un testigo con expresión propia. El abuelo explica la regla con la mano y termina junto a la línea.

| Tiempo | Acción | Decisión de cámara |
| --- | --- | --- |
| 0–5,9 s | Velocidad y reacción | Primer plano en movimiento, apertura de campo, vuelta al rostro |
| 5,9–13,4 s | Distancia en un segundo | Ascenso cenital y bajada tras Blue |
| 13,4–18,3 s | Obstáculo | Tiempo dilatado con marcas de distancia |
| 18,3–23,84 s | Desayuno interrumpido | De los ladrillos a la reacción de la cocinera y el pago |
| 23,84–29,82 s | Deportivo, agua y avión | Se conserva la dirección y se amplía el encuadre |
| 29,82–44,93 s | La apuesta | Del corredor a las gafas, el billete, el bastón y la meta |
| 44,93–50,47 s | Carrera y giro | Cruce ante cámara fija, frenada, elipsis y guiño |

500 km/h equivalen a 138,89 m/s. En 0,25 s se recorren 34,72 m antes de comenzar la frenada en el ejemplo. La distancia física para detenerse depende de la desaceleración. El tiempo de reacción de un cuarto de segundo es una hipótesis del guion. Las rampas de tiempo, el agua y la rotura de la pared son animaciones estilizadas. El público de las gradas es decorado simplificado. La boca reacciona a la acción del personaje mientras se oye al narrador.

## Reproducir

Ejecutar en esta carpeta. Se necesitan las dependencias del [estudio](../../estudio_v3/), Chromium, Playwright y FFmpeg con libass y x264. Si se cambia el personaje o su actuación, volver a ejecutar bake.py antes de filmar. Los ficheros de cache se generan en orden. El directorio no se incluye en Git.

```sh
export PYTHONPATH="../..:${PYTHONPATH:-}"
python bake.py
bash check.sh
python cartel.py
bash filmar.sh
bash revisar.sh
```

La salida es 1080 × 1920 a 30 fps, 1.514 cuadros, H.264 SDR con AAC estéreo. La captación interna usa RGBA16F y compresión de altas luces. Para revisar la escena sin texto, abrir cache/tomas.jpg después de check.sh.
