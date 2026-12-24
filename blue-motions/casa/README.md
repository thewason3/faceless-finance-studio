# El policía mintió sobre una cosa. La foto lo delató

[Video Full HD](../../videos/BLUE_Casa.mp4) · [Móvil](../../videos/BLUE_Casa_movil.mp4) · [Portada](portada.png) · [20 capturas](revision.jpg) · [Fotogramas completos](capturas/)

Versión de 34,6 s para revisión del creador. 1080 × 1920, 30 fps, H.264 y AAC. Se conserva la [prueba anterior sin audio](../../videos/BLUE_Casa_previo.mp4), su [montaje](previo.py), [subtítulos](previo.srt) y [planos](revision_previo.jpg).

## Publicación sugerida

**El policía mintió sobre una cosa. La foto lo delató**

Alternativas

- La casa que un policía creyó que nadie reclamaría
- «¿Qué hace usted en la casa de mi abuelo?»

**Descripción**

Un policía aseguró que el dueño de la casa no tenía familia. Años después sonó el timbre y alguien le enseñó una foto.

Adaptación de ficción de BLUE-MOTIONS inspirada en el relato de @zackdfilms92. Animación 3D propia y narración de BLUE con ElevenLabs.

#Animacion3D #Misterio #BlueMotions

Etiquetas temáticas, sin verificación de tendencias. Categoría sugerida de Cine y animación. Para el selector de fotogramas de Shorts, [la llave a los 7,16 s](capturas/06_llave.jpg). La portada promocional está renderizada aparte.

**Comentario fijado** · ¿En qué momento sospechaste del policía?

## Montaje con voz

[Guion](voz.txt) · [Narración del creador](voz.mp3) · [Subtítulos](guion.srt) · [Animación](film.py)

La referencia aportada por el creador describe el caso de un policía. La identidad del nieto y el encuentro con la foto son invenciones de esta versión. No se comprobó un caso real. La referencia sirvió para estudiar el cambio de punto de vista. Se construyeron los planos en el motor 3D del canal. La única pista sonora es la toma BLUE del 24 de diciembre a la 01:15:05. Se normaliza el volumen y se conserva su ritmo. No se reutilizó el audio del video de referencia.

| Intervalo | Qué cambia |
| --- | --- |
| 0–1,55 s | La mano y el pomo giran unidos en detalle. Corte a la espalda del policía al soltar la puerta. |
| 1,55–5,35 s | Vista subjetiva, contraplano desde el suelo, vista superior y reacción. El interior y el umbral comparten coordenadas e iluminación. |
| 5,35–7,62 s | La expresión cambia y el encuadre sigue la llave. |
| 7,62–12,79 s | Camilla en movimiento, interlocutores y casilla del formulario al oír «familia». |
| 12,79–17,13 s | Regreso vestido de civil, identificación y mudanza. El lunar y el bigote identifican al agente. |
| 17,13–23,65 s | Paso de años, permiso, reforma de la fachada y cambio de puerta. |
| 23,65–29,21 s | Timbre, llegada de BLUE y foto del mismo hombre de la identificación. El silencio previo a la pregunta deja tiempo para la reacción. |
| 29,21–34,6 s | Boca de BLUE animada por tramos de la frase. Reacción del agente, cadena de las esposas y arresto. |

La cámara utiliza el reloj de la toma de voz. Se conservan poses de la prueba mediante una correspondencia por tramos entre el tiempo de narración y el de la animación. Se añadieron planos en los intervalos nuevos. Para otra toma habrá que volver a marcar pausas y sílabas.

Los gestos y los contactos se animan a mano. El giro de la cerradura usa un inserto de la mano. La suelta se resuelve con el corte. La cadena es una curva entre las muñecas y los labios usan tiempos aproximados. El siguiente ensayo puede incorporar dedos que se cierren individualmente sobre los objetos.

## Reproducir

Desde [blue-motions](../README.md) con el entorno activo

```bash
python subtitulos.py
bash casa/render.sh
python casa/portada.py
python casa/capturas.py salida/casa/final.mp4
cp salida/casa/final.mp4 ../videos/BLUE_Casa.mp4
cp salida/casa/movil.mp4 ../videos/BLUE_Casa_movil.mp4
```

El script verifica ambas resoluciones con el verificador del estudio. Para regenerar la prueba muda usar `bash casa/previo.sh`.

## Prueba de estilo en Blender

[El umbral · fotograma y escena editable](nivel3/README.md). Se conserva aparte del video original.
