# Santa, a este ritmo terminamos en julio

Especial de BLUE-MOTIONS · 43,2 segundos · 30 fps · 9:16. Preparado para revisión del creador. Sin publicar en YouTube.

[MP4 1080 × 1920](../../../videos/BLUE_Santa_julio.mp4) · [Copia móvil](../../../videos/BLUE_Santa_julio_movil.mp4) · [Portada](portada.png) · [15 fotogramas](revision.jpg) · [Capturas completas](capturas)

## Para YouTube

**Título elegido** · Santa, a este ritmo terminamos en julio

Alternativas

- Cien millones de casas y Santa pidió leche
- El secreto que Santa escondía detrás del trineo

**Descripción**

Santa tenía diez horas para visitar cien millones de casas. En la segunda parada ya estaba pidiendo leche caliente. Yo hice las cuentas y él se empezó a reír.

Animación y música de BLUE-MOTIONS. Narración con la voz BLUE de ElevenLabs. Las cifras son un supuesto de la historia.

#Navidad #SantaClaus #Animacion3D

Etiquetas temáticas. No se ha comprobado que estén en tendencia. Categoría sugerida para el corto animado · Cine y animación.

**Comentario fijado** · Tienes diez segundos en cada casa. ¿Qué te llevas para comer en el trineo?

La ilustración vertical generada para el episodio presenta una galleta mordida con manecillas sobre una mesa verde. Evita la composición de BLUE delante del dinosaurio o junto al balón en órbita. En el selector de fotogramas de Shorts, buscar [el reloj a los 22 segundos](capturas/08_reloj.jpg). La imagen independiente se puede usar para difundir el corto. La variación editorial también debe alcanzar la historia y la animación. Repetir una fórmula de título por sí solo no determina la monetización. [Políticas de YouTube](https://support.google.com/youtube/answer/1311392?hl=es).

## Dirección

BLUE quiere probar que Santa va tarde. El espectador comparte su cálculo antes de descubrir que falta una variable. Al final, lo que indigna a BLUE es que su doble sí tiene merienda.

| Tiempo | Acción | Sonido |
| --- | --- | --- |
| 0–4 s | La cámara sale del trineo y se eleva. Los regalos vuelan sobre los tejados. Incluso en silencio se ve el riesgo de perderlos. | Golpe grave, viento, pregunta del narrador |
| 4–15 s | BLUE aterriza. Vista cenital del puerto y cálculo de 100.000.000 / 36.000 ≈ 2.778 entregas por segundo. | Arpegio, pulsos y reloj |
| 15–21,45 s | Primera parada roja y segunda verde. Santa eleva una galleta y luego una taza humeante. | Crujido, pausa en la música y sorbo |
| 21,45–28,96 s | Primer plano de la galleta convertida en reloj. BLUE reclama, Santa se ríe y señala hacia atrás. | Tic acelerado, réplica en cámara y barrido |
| 28,96–36,44 s | El plano se abre hasta mostrar nueve columnas de trineos. BLUE gira la cabeza. | Escala ascendente y ráfagas estéreo |
| 36,44–43,2 s | Un trineo se empareja. El doble levanta la galleta, muerde y caen migas. Corte a la reacción de BLUE. | Segundo crujido y tres notas descendentes |

## Mejora de este episodio

En la primera prueba, el antebrazo levantaba la galleta hasta el ojo. El control opcional `arm_curl` de [personaje.py](../../porteros/personaje.py) gira el antebrazo hacia el centro. La galleta sigue la palma. El valor predeterminado mantiene intactas las poses de los episodios anteriores. Se revisan el contacto y la separación a los 41,98 y 42,3 s.

Queda por mejorar el cierre individual de los dedos y el borde de la mordida. La mordida se simula con migas y reducción de tamaño. Los trineos lejanos usan figuras simplificadas. Hay 90 posiciones en la formación para sugerir la multitud del relato. Los labios de la réplica se animan por letras y tiempo aproximado. La narración en off no requiere que BLUE hable en todos los planos.

## Fuentes y reproducción

[Texto](voz.txt) · [Toma aportada por el creador](voz.mp3) · [Subtítulos](guion.srt) · [Escenas](film.py) · [Música y efectos](score.py) · [Extracción de capturas](capturas.py)

Se usa la toma de ElevenLabs del 23 de diciembre a las 15:01:10, sin cambiar su velocidad. El creador gestiona los derechos de su voz y plan de ElevenLabs. El motor del estudio y el personaje de Porteros sirven de base. Los objetos se construyen en 3D, con sombras, luz de contorno y brillo. La ilustración de portada se generó por separado con ImageGen. Partitura y efectos sintetizados con NumPy y SciPy. Sin pistas comerciales añadidas.

Desde [blue-motions](../../README.md) con el entorno activo

```bash
python subtitulos.py
bash producir.sh navidad/santa check
bash producir.sh navidad/santa
src=salida/navidad/santa/santa.mp4
cp "$src" ../videos/BLUE_Santa_julio.mp4
ffmpeg -y -i "$src" -vf scale=540:960 -preset veryfast -crf 24 -c:v libx264 -c:a aac -b:a 128k -movflags +faststart ../videos/BLUE_Santa_julio_movil.mp4
python navidad/santa/capturas.py "$src"
python ../.agents/skills/blue-motions/scripts/verificar.py "$src" navidad/santa/guion.srt 43.2
python ../.agents/skills/blue-motions/scripts/verificar.py ../videos/BLUE_Santa_julio_movil.mp4 navidad/santa/guion.srt 43.2 --size 540x960
```

El control requiere 1.296 cuadros, 44 subtítulos en orden y decodificación completa H.264/AAC en ambas resoluciones.

Ambas copias pasaron el verificador. Revisión visual por muestras del MP4, incluidos los primeros cuatro segundos y recortes a resolución nativa de ambos mordiscos. La galleta ya llega a la boca sin cubrir los ojos.
