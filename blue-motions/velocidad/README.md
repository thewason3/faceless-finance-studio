# Blue V3 · 500 km/h

[Versión 2 de este episodio, en Full HD](carrera/)

[Short](../../videos/Blue500.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Guion temporizado](voz.txt) · [Subtítulos](Blue500.srt)

## Publicación

**¿Cómo puede ganarte tu abuelo si corres a 500 km/h?**

Alternativas

- ¿Qué pasaría si pudieras correr a 500 km/h?
- ¿Apostarías 100 dólares contra un velocista de 87 años?

Descripción sugerida

Adelantas a un deportivo, corres sobre el agua y alcanzas un avión. Entonces tu abuelo aparece con un bastón, cien dólares y una sola condición. ¿Aceptarías la apuesta?

Animación 3D de BLUE-MOTIONS con el modelo Blue V3 y la narración aportados por el creador. Música y efectos originales del episodio. Three.js r169 bajo [licencia MIT](vendor/LICENSE).

#Shorts #Animación3D #Supervelocidad #BlueMotions

Categoría sugerida de Cine y animación. Etiquetas temáticas, sin verificación de tendencias. Fotograma alternativo en 0,77 s.

Comentario fijado sugerido

**¿En qué metro empezarías a frenar para ganarle al abuelo?**

## Dirección

Un plano corto de Blue da paso a una cámara fija. El paso fugaz contrasta con los travellings, la cámara lenta del muro y las pausas cómicas. La distancia de reacción vuelve al final, con un plano a la altura del bastón. Frente al estadio de porteros y al reino de Aria se estrenaron una avenida de fachadas de colores, una cocina con suelo de cuadros, mar abierto, pista de despegue y estadio de atletismo. La carrera mantiene el sentido hacia la derecha y la toma cenital avanza hacia arriba.

- 0–5,92 s · velocidad, zapatillas y cerebro
- 5,92–13,37 s · medición aérea y reacción
- 13,37–23,83 s · muro, cocina y desayuno
- 23,83–32,34 s · deportivo, mar y avión
- 32,34–45,28 s · apuesta y condición
- 45,28–50,47 s · llegada, reacción y ganador

En cámara fija se usan 500/3,6 m/s, unos 4,63 m por cuadro. En la vista ortográfica los cuadros 221 y 251 marcan los extremos de 138,89 m. En 0,25 s a esa velocidad se recorren 34,72 m antes de empezar a frenar. El cuarto de segundo es un supuesto del ejemplo. La frenada real requeriría más distancia. Las zancadas del ciclo Run, los seguimientos, el vuelo de escombros y correr sobre el agua son animación de fantasía. Los contactos del bastón y el billete son aproximados. Como mejora futura, separar el agarre de cada dedo y resolver el apoyo del bastón durante cada paso.

## Reproducción

En Linux con Python, Playwright, Chromium, NumPy, SciPy, FFmpeg con libass y libx264, ffprobe y DejaVu Sans, ejecutar `bash hacer.sh` en esta carpeta. El proyecto usa Chromium local con SwiftShader. El proceso reproduce la secuencia por intervalos y reemplaza el arranque, el tramo cenital y el despegue. El montaje permite corregir esos planos sin volver a calcular el resto. El código actualizado puede producir pequeñas diferencias de estelas respecto a las primeras tomas.

`episode.js` controla el reparto, escenas y cámaras. `aerea.js` calcula el plano cenital, `effects.js` las estelas y medidores y `portada.js` la cubierta. `producir.py` mezcla la voz sin variar su velocidad con percusión, bajo, viento y efectos sintetizados a 48 kHz. `finalizar.sh` incorpora subtítulos y comprueba los 1514 cuadros a 30 fps, 720 × 1280 nativos, H.264 y AAC estéreo. La narración va en off. El SRT se entrega como referencia y ya hay subtítulos visibles en el vídeo.
