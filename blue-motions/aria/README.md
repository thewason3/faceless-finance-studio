# Blue y la princesa Aria

[Película 16:9](https://github.com/thewason3/faceless-finance-studio/releases/download/blue-aria-01/Blue_y_Aria.mp4) · [Móvil](../../videos/Blue_y_Aria_movil.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Subtítulos en español](Aria.srt) · [Guion temporizado](voz.txt) · [Voz](voz.mp3)

## Para YouTube

**El rey me pagó para rescatar a la princesa… y acabé huyendo con ella**

Opciones de título

- 37 caballeros fallaron y el rey mandó a un ogro
- Fui a rescatar a una princesa que no quería volver

**Descripción**

Soy Blue, un ogro que repara muebles. Necesito 900 monedas para salvar el taller de mi padre y el rey me ofrece mil por traer de vuelta a su hija. Pensé que lo más difícil sería pasar al dragón. Hasta que Aria levantó la segunda silla.

Una aventura de BLUE-MOTIONS. Animación 3D y música originales. Narración de Blue aportada por el creador.

- 00:00 La huida
- 00:31 El taller de mi padre
- 01:22 La oferta del rey
- 02:24 El bosque encantado
- 03:07 El puente de Bruno
- 04:11 Una princesa con muy buena puntería
- 05:12 Lo que esconde la torre
- 06:08 El camino de regreso
- 07:25 El trato del rey
- 08:16 Mi segundo rescate
- 09:06 El salto
- 09:40 Las cuentas del reino
- 10:43 Seis meses después

#Animación3D #Fantasía #Comedia #BlueMotions

Categoría sugerida **Cine y animación**. Etiquetas temáticas sin verificación de tendencia. Elegir audiencia según los destinatarios reales. Comentario sugerido — Si te quedara un día para perder tu casa, ¿te irías con las monedas o volverías por Aria?

El [Short](../ogro/) sirve de entrada independiente. La oferta de dos mil monedas aparece en las dos versiones. En el largo Blue decide ayudarla gratis. Usar la miniatura horizontal y la pista de subtítulos como archivos independientes. La portada usa una frase editorial. No se oye literalmente en el relato.

## Decisiones de montaje

Se mantiene el MP3 unido por el creador a la velocidad entregada y con una sola voz. La película dura 11:47. Los títulos de situación y cantidades se integran en la imagen. Las 282 entradas SRT se basan en el guion, segmentos de reconocimiento de voz y silencios. Son una adaptación de lectura con tiempos aproximados, no una transcripción fonética.

La película parte de los modelos de bloques del Short. Los escenarios se renderizan de nuevo para formato horizontal. El salto de la apertura queda en suspenso hasta que se revela la intervención de Bruno. La reparación de la silla enlaza el oficio de Blue con la última conversación. El nuevo montaje incorpora la aldea de madera, el taller, el árbol que cobra peaje, la sala de los retratos, el precipicio, el juicio y la posada. El estudio mantiene por separado la [propuesta anterior](../ogro/largo.md).

| Tramo | Acción que guía la cámara | Audio |
|---|---|---|
| Apertura | Caballo, guardias, borde de la meseta y caída | Cascos y descenso de la música al retroceder tres días |
| Taller y castillo | La mirada baja al recibo, las cuatro monedas y el botón | Golpes de herramienta, monedas y trompeta |
| Bosque y lava | Travelling junto a Blue, contraplano del árbol y vista del puente | Madera, viento y motivo del dragón |
| Torre | La silla corta la entrada. Vista alta de los guardias y reacciones a la deuda | Golpe, pausa y pizzicato |
| Regreso | Contraplanos alrededor del fuego y montaje del viaje | Flauta y cuerdas sintetizadas |
| Fuga | Catapulta, baño equivocado y continuación del primer salto | Impactos, flechas y reaparición del tema inicial |
| Plaza y posada | Documentos, persecución invertida y silla reparada | Regreso del motivo de hogar y golpe final |

## Reproducción

Ejecutar `bash producir.sh` dentro de la carpeta, con [el entorno del estudio](../aura3d/env), Python 3.12, NumPy, SciPy, trimesh, ModernGL/EGL, OpenCV, Pillow, DejaVu Sans y FFmpeg con libx264 y libass. Los renders se guardan en /tmp y los entregables en /tmp/entrega-aria. El vídeo principal supera el límite por archivo de Git y se distribuye como adjunto de la versión blue-aria-01.

- [Lista de cortes](cuts), [motor narrativo](engine.py) y [escenas](acts.py). Los tiempos absolutos evitan acumular desfases al dividir el render. El archivo acts.py usa las variables de tiempo del motor.
- [Rig](rig.py), [reparto](reparto.py), [utilería](accion.py), [mapas](mapas.py) y [sombreado](motor.py). Las animaciones son programadas. Las multitudes representan el ejército mediante grupos de guardias. Los agarres, pisadas, contacto con objetos, saltos y diálogos son aproximados. Hay poses y encuadres reutilizados. Algunos detalles del relato se cuentan en la voz.
- [Banda sonora](sonido.py), [subtítulos y títulos](titulos.py) y [portada](portada.py). La partitura se genera localmente a partir de cinco motivos originales. Se adapta la ganancia de la voz en tramos y se aplica limitador antes de la codificación AAC.
- [Render](part.sh), [ensamblaje](ensamble.sh), [salida](final.sh) y [comprobaciones](control.py). En la primera producción se sustituyeron unos planos de la sala usando retomas.py y sala.py. Las correcciones están en las escenas fuente. No hay que aplicar esas herramientas de nuevo.
- Resolución de animación 1024 × 576 a 12 imágenes por segundo. El archivo para YouTube se escala con Lanczos a 1920 × 1080 y se codifica a 24 fps con dos cuadros por pose. La copia ligera es de 768 × 432 a 12 fps.
