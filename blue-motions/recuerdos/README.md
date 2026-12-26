# Blue joven 01 · Mi infancia en venta

[Video](../../videos/Blue_Recuerdos.mp4) · [Móvil](../../videos/Blue_Recuerdos_movil.mp4) · [Portada](portada.jpg) · [30 planos](planos.jpg) · [Diseño aprobado](casting/Blue.jpg)

## Ficha para publicación

**Título sugerido** — Encontré mi infancia en oferta. ¿Quién la vendió?

En mi ciudad puedes vender tus recuerdos. Ayer, en el escaparate de una tienda, reconocí la bicicleta con la que aprendí a montar. Tenía que saber quién había vendido ese día.

**Pregunta para conversar** — Si pudieras devolverle sus recuerdos a tu madre, ¿cuáles estarías dispuesto a perder?

#HistoriasAnimadas #Recuerdos #Animación3D #BlueMotions

Etiquetas temáticas sin verificación de tendencias. Cine y animación. Fotograma alternativo alrededor del segundo 3. El creador decide la publicación.

## Dirección

Este episodio usa el [diseño aprobado](casting/README.md) y la grabación de BLUE OFICIAL del 26 de diciembre, 01:30:11. A diferencia del estadio y de la ciudad navideña, el conflicto se cuenta a través de objetos que reaparecen. La gorra, la bicicleta roja y los recibos conectan las distintas edades de Blue. Las escenas están creadas en 3D por código. El espacio comercial en cian y magenta contrasta con las calles soleadas de la infancia y el apartamento de la madre.

| Tiempo aproximado de la voz original | Puesta en escena |
| --- | --- |
| 0–5 s | Cápsula ante el rostro de Blue y proyección de su infancia en oferta |
| 5–26 s | Entrada al mercado, aparato de extracción, precios y contraste entre compradores |
| 26–46 s | Travelling ante la tienda, bicicleta, caída y reconocimiento |
| 46–64 s | Contraplanos del vendedor, colección, cumpleaños y colegio |
| 64–74 s | Cocina, pregunta de la madre y reacción de Blue |
| 74–98 s | Caja, recibos de clínica, operación y recuerdos vendidos |
| 98–112 s | Negociación y máquina de intercambio |
| 112–129 s | Despertar, abrazo, silencio, pregunta y reacción final |

La madre busca el contacto y Blue deja los brazos caídos. Se mantiene la pausa antes de la última pregunta. Para la siguiente iteración, afinar las manos durante el abrazo y el apoyo sobre la bicicleta. Se dramatiza una caída representativa de las tres mencionadas. La posición de boca responde a la energía del habla, sin alineación fonética exacta.

## Reproducir

Desde blue-motions con su entorno Python, EGL, DejaVu y FFmpeg con libass y rubberband, ejecutar `bash recuerdos/render.sh`. El modo `bash recuerdos/render.sh montar` reutiliza los cuatro segmentos originales de /tmp. Usar una sola ejecución a la vez.

- reparto.py adapta casting/blue.py. escena.py contiene iluminación, mercado y apertura. historia.py contiene los recuerdos, el hospital, el intercambio y el desenlace. film.py renderiza los cuatro tramos.
- El render 3D es de 720 × 1280 a 24 fps. La exportación se amplía a 1080 × 1920 antes de dibujar los subtítulos. La versión móvil mide 540 × 960.
- voz.txt contiene entradas y salidas por frase sobre el original. montaje.py calcula tiempos aproximados por palabra usando longitud y mínimos locales de amplitud. Se eliminan 105 cuadros de pausas con cortes equivalentes en el sonido. Los tiempos finales están en guion.srt y palabras.ass.
- El vendedor y la madre usan la voz original con ajustes locales de tono. Se sintetizan máquina, transiciones, ambiente, pasos e impactos. Sin música añadida.
- portada.py usa una cámara independiente y el mismo modelo. La hoja de planos se extrae del MP4.
