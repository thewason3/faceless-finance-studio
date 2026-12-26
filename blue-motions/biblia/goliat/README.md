# ¿Era Goliat descendiente de los nefilim?

Historias bíblicas · Episodio 02 · 51,5 s · 24 fps

[Full HD](../../../videos/Goliat.mp4) · [Móvil](../../../videos/Goliat_movil.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Voz y tiempos](guion.srt)

## Para YouTube

**Título sugerido** — ¿Era Goliat descendiente de los nefilim?

La ciudad de Gat aparece en dos relatos sorprendentes. Uno cuenta la historia de David y Goliat. El otro describe a un guerrero con veinticuatro dedos. ¿Qué dice la Biblia sobre el origen de estos hombres?

#DavidYGoliat #BibliaCatólica #Nefilim #Animación3D

Etiquetas temáticas. Categoría sugerida Cine y animación. Fotograma alternativo en el segundo 5. La producción queda archivada para que el creador decida su publicación.

## Fuentes y criterio editorial

Se cotejó la narración con una [transcripción de El Libro del Pueblo de Dios](https://github.com/matonga/biblia/tree/eccfad3ee4de5083aadcf04220e189d358620261), traducción católica de Armando Levoratti y Alfredo Trusso. La voz parafrasea el relato. Los fragmentos entre comillas en el rótulo superior proceden de esa traducción.

- **1 Samuel 17,4-7.40.49**. Goliat viene de Gat, lleva casco y coraza de bronce. La altura de casi tres metros corresponde a esta traducción. Hay variantes textuales. La cámara corta antes del impacto de la piedra.
- **Génesis 6,4**. La edición dice «gigantes». La voz emplea también el término nefilim. Las estaturas del recuerdo son una representación artística.
- **Números 13,1-3.32-33**. El relato sobre los anaquitas se atribuye a los exploradores y se incluye la advertencia de los falsos rumores.
- **2 Samuel 21,20-22**. El hombre con seis dedos en cada mano y en cada pie es otro guerrero de Gat. Las referencias a Rafá no demuestran un vínculo genealógico de Goliat con los nefilim de Génesis. El pergamino es un recurso visual sin texto legible.

## Puesta en escena y reproducción

Frente al episodio 01, se abre con el brazo de David y el recorrido de la piedra. El casco y la cresta roja de Goliat lo diferencian del guerrero de tocado turquesa. La mejora de detalle se aprecia en la mano que se abre y las sandalias con seis dedos visibles. Los planos de detalle usan modelos articulados separados. La honda, el vuelo y el vestuario se animan por código. Queda por refinar la continuidad física entre la salida de la honda y el seguimiento de la piedra.

| Tiempo | Acción y cámara |
| --- | --- |
| 0–6,48 | Giro de honda, seguimiento de piedra y órbita frente al ejército |
| 6,48–13,25 | Contrapicado con escudero y primer plano del casco |
| 13,25–18,91 | Vista de terrazas al crepúsculo y ascenso entre antorchas |
| 18,91–27,66 | Los exploradores alzan la mirada en el desfiladero. Contraplano y regreso al grupo |
| 27,66–32,16 | Del emblema a la vista aérea de la ciudad fortificada |
| 32,16–41,98 | Otro guerrero de Gat, apertura de la mano y detalle de los pies |
| 41,98–51,50 | Comparación de personajes, pregunta, pergamino y retirada de cámara |

Con el entorno de blue-motions activo, Mesa EGL, FFmpeg con libass y las fuentes DejaVu, ejecutar `bash biblia/goliat/render.sh` desde blue-motions. El modo `bash biblia/goliat/render.sh montar` reutiliza los tres clips temporales ya renderizados en /tmp. Ejecutar una sola producción de este episodio a la vez.

- film.py y reparto.py contienen el entorno, iluminación, personajes y cámaras. La base del reparto procede de la primera entrega.
- montaje.py genera el archivo SRT y los rótulos ASS a partir de la grabación autorizada de Respira y Cree de las 23:09:29. Se conserva la velocidad de la voz.
- ambiente.py genera viento, roces, golpes y transiciones mediante síntesis. Sin música añadida.
- portada.py compone la portada sobre un fotograma 3D. El script de render verifica ambos archivos y crea la hoja de revisión.
