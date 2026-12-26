# Academia Aura 01 · La escuela flotante

[Ver Full HD](../../videos/Blue_Aura.mp4) · [Versión móvil](../../videos/Blue_Aura_movil.mp4) · [Blue de cuerpo entero](Blue.jpg) · [Portada](portada.jpg) · [Planos](planos.jpg)

## Publicación

**En mi escuela, cuanto más rico eres, más alto vuelas**

Otros títulos
- Mis compañeros vuelan y yo subo 8.000 escalones
- Axel me empujó de una escuela flotante

**Descripción**

En la Academia Aura, hasta las alas dependen del dinero. Yo subía ocho mil escalones al día para llegar a clase. El día que Axel me empujó, Lía fue la única que saltó detrás de mí.

#Shorts #Animación2D #EscuelaFlotante #BlueMotions

Son etiquetas temáticas. Categoría sugerida de cine y animación. Para elegir una miniatura dentro del Short, probar la caída en 00:29.

**Comentario fijado** — ¿Hizo bien Blue al mover toda la ciudad para salvar a Lía o puso en peligro a los demás?

## Diseño y dirección

La versión B conserva la cabeza redonda y los ojos ovalados de Nube. El nuevo cuerpo tiene piernas más largas, cintura estrecha, hombros y brazos definidos y sudadera sin mangas. Un ala geométrica une gorra, mochila y uniforme. Axel lleva alas doradas y Lía usa alas turquesas. La ciudad aérea combina torres residenciales sobre plataformas con una academia que se distingue por su reloj. Al cerrarse los ojos de Blue comienza el descenso. El borde claro del tejado permite seguir el aterrizaje.

| Segundos | Acción |
| --- | --- |
| 0–9,56 | Alas, monedas y ascenso a pie |
| 9,56–18,96 | Axel, la mochila y el empujón |
| 18,96–31,05 | Salto de Lía, pulsera y caída |
| 31,05–38,67 | Recuerdo del padre al atardecer |
| 38,67–47,4 | Abrazo, gravedad, tejado y regreso de la mochila |

La animación es vectorial en capas con trayectorias programadas. Los escalones, las manos y la caída tienen contactos aproximados. El diálogo del padre usa una apertura de boca simplificada. Para una siguiente entrega, ajustar cada apoyo mediante cinemática inversa y preparar vistas de perfil para el abrazo.

## Reproducción

Desde blue-motions con el entorno del estudio, skia-python, Pillow, NumPy, SciPy, DejaVu Sans Bold y FFmpeg con libass, ejecutar `bash aura/render.sh`. Para comprobar las poses por separado, entrar en aura y ejecutar `../.venv/bin/python film.py test`. La hoja de trabajo se guarda en /tmp/testG.jpg.

- [Dibujo y movimiento](film.py) y [portada](portada.py) por código. Funciones de trazado de Nube y diseños nuevos para esta serie.
- [Narración aportada](voz.mp3) de Escuela_Gravedad_VozClonada.mp3. [Transcripción](voz.txt) por frases, con pausas y reconocimiento local. [Subtítulos](guion.srt) agrupados con tiempos aproximados dentro de cada frase por [titulos.py](titulos.py).
- [Música y efectos](score.py) compuestos y sintetizados para el episodio con funciones del estudio. [Mezcla y comprobación](final.sh).

Se verificaron ambos MP4 con decodificación completa, 1422 fotogramas a 30 fps, 68 subtítulos y AAC estéreo. Revisión visual por muestreo.
