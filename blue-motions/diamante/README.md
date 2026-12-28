# El ladrón que se hizo pasar por maniquí

[Short vertical](Diamante.mp4) · [Portada](Portada.jpg) · [24 planos](Planos.jpg) · [Subtítulos](Diamante.srt) · [Guion](voz.txt) · [Narración](voz.mp3)

## Para publicar

**Robó un diamante y se quedó frente a la policía 💎**

También se pueden probar «El error del ladrón que fingió ser un maniquí» y «¿Cómo supo Blue cuál de los tres era el ladrón?».

**Descripción** — Robó un diamante de diez millones de dólares. La policía lo buscó durante cuarenta minutos y pasó justo delante de él. Un detalle llamó la atención de Blue. Caso ficticio de BLUE-MOTIONS. Narración facilitada por el canal, animación 3D, música y efectos originales.

**Comentario fijado** — ¿Qué lo delató primero para ti, la gota de sudor o la mano?

Cine y animación · #Misterio #Animación3D #Shorts #BlueMotions

Son sugerencias temáticas. No se verificaron tendencias en vivo. Para una miniatura tomada del video, usar el segundo 1,9 con el ladrón y la joya. La portada aparte reúne a Blue y los sospechosos en un plano promocional.

## Dirección

Se sigue al ladrón en tercera persona. El espectador sabe a quién busca la policía y puede ver la pista antes de que Blue la descubra. La prueba de las llaves es una licencia dramática, no una técnica policial. La voz narra desde fuera de escena. Los personajes reaccionan sin doblar el texto.

| Segundos | Plano y acción |
| --- | --- |
| 0–4 | El diamante ocupa el primer plano. Una mano se lo lleva y suena la alarma. |
| 4–10,26 | El ladrón observa el expositor. El paso de una cortina oculta el cambio de vestuario. |
| 10,26–15,07 | Patrulla al atardecer, cruce del agente y gota de sudor. |
| 15,07–22 | Cámara de vigilancia, búsqueda y apertura de la rejilla. Las rayas de la ropa enlazan con el inicio. |
| 22–29,24 | Blue se detiene. Dos encuadres similares permiten comparar mano moldeada y dedos separados. |
| 29,24–35,52 | La cámara se acerca al bolsillo y acompaña el giro de las llaves. El corte a los ojos precede al reflejo. |
| 35,52–39,17 | La cámara adopta el punto de vista de Blue al poner las esposas. Plano general de cierre. |

## Estudio y mejoras

Se conserva el Blue de bloques de [Mamá](../mama/) y el motor [Estudio V3](../estudio_v3/). El reparto adaptado está en reparto.py. La boutique art déco, la patrulla, las joyas, las llaves y las esposas son geometría de este episodio. Frente al timbre y la foto de [Casa](../casa/), aquí el movimiento de la mano resuelve el misterio. El estreno anterior se apoyaba en una reacción familiar en una plaza diurna.

Se añadieron dedos separados y flexión al agarrar, un diamante con facetas, seguimiento de objetos y cámara de vigilancia. En la revisión se corrigieron una toma cenital obstruida, el contraste de las llaves contra el fondo y la llegada de las manos de Blue a las esposas. Las manos y el lanzamiento se animan mediante poses y curvas. Queda por pulir la presión individual de los dedos sobre el aro y la articulación del cierre metálico.

## Reproducción

Usar el repositorio completo desde esta carpeta, Python 3, ModernGL con EGL, NumPy, SciPy, Pillow, OpenCV, FFmpeg con libass y libx264, ImageMagick y DejaVu Sans. Los rótulos heredan la cabecera de ../colchon/titulos.ass. Los tiempos de voz de tiempos.txt se obtuvieron con Whisper local y se ajustan en rotulos.py.

```bash
bash prueba.sh
bash render.sh
PYTHONPATH=.. python portada.py
bash finalizar.sh
```

La última orden crea música y efectos en sonido.py, aplica optica.py, incrusta los rótulos, verifica la decodificación y extrae los planos. El render íntegro ya contiene la versión revisada del arresto. Para esta edición se recalcularon los fotogramas 1094 a 1148 por separado durante el render y se integraron con la variable CIERRE. Dejarla sin definir al reconstruir todo.

**Formato** — 1080 × 1920 nativos, 30 fps, 1175 cuadros, SDR, H.264 y AAC estéreo a 48 kHz. 57 grupos de subtítulos visibles. El SRT se ofrece para edición.

### Control de entrega

Se revisaron los cuatro segundos iniciales en muestras sin rótulos y la mezcla completa por tramos. El verificador decodifica el MP4 de principio a fin. La revisión visual se hizo con 24 capturas del montaje y muestras adicionales de la mano y el arresto. Los rótulos de la comparación pasan a la parte superior para dejar libres los dedos. El análisis de sonoridad de la mezcla codificada dio −14 LUFS integrados y un pico real de −4,2 dB.
