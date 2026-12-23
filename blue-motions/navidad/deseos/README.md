# En mi mundo todos los deseos de Navidad se cumplen 🎄🦖

[Full HD](../../../videos/BLUE_Navidad_deseos.mp4) · [Teléfono](../../../videos/BLUE_Navidad_deseos_movil.mp4) · [Capturas](revision.jpg) · [Portada ilustrada](portada.png) · [Guion](voz.txt) · [Toma de BLUE](voz.mp3) · [SRT](guion.srt)

## Publicación

**Título sugerido** · En mi mundo todos los deseos de Navidad se cumplen 🎄🦖

Alternativas · ¿Quién pidió un dinosaurio para Navidad? / Guardé mi deseo de Navidad hasta que escuché este ruido

**Descripción** · Mi vecino pidió una piscina de chocolate y mi hermana quería nieve en casa. Yo guardé mi deseo. Menos mal, porque algo acaba de atravesar el techo.

Especial de ficción de BLUE-MOTIONS con narración de BLUE, música original y animación 3D.

#Navidad #Dinosaurios #Animacion3D #BlueMotions #Shorts

Etiquetas temáticas. La consulta de tendencias en YouTube México devolvió un error 403. Categoría sugerida, Cine y animación. Fotograma para elegir en Shorts, 2,5 s. La portada independiente se ilustró con ImageGen a partir de una prueba de la escena. Tiene más detalle que la animación.

**Pregunta** · ¿Qué habrías pedido tú con el último deseo?

## Producción

El [plan navideño](../README.md) se adapta a la toma de ElevenLabs sin acelerar la voz. La casa de madera abierta, la piscina de chocolate y el paisaje nevado se construyeron para este episodio. Frente al estadio de Órbita, la escala se descubre al alejar la cámara de la familia. Se conserva el personaje articulado de Porteros. Los dos dinosaurios tienen mandíbulas móviles, patas, cola, cejas y lazos. Las partículas y contactos están coreografiados. La piscina y el techo usan animación simplificada. La hermana corre junto a BLUE y la lágrima recorre la mejilla en primer plano.

| Tiempo | Acción | Sonido |
| --- | --- | --- |
| 0–5,72 | El techo se abre. La cámara sube de BLUE al hocico del tiranosaurio | Madera, cascabeles y rugido |
| 5,72–11,78 | Órbita en el patio y salto de la hermana bajo los copos | Salpicaduras, campanillas |
| 11,78–15,31 | La estrella se enciende junto a la mano | Arpegio |
| 15,31–21,66 | Persecución y corte a los hermanos junto al árbol | Pisadas y percusión |
| 21,66–27,42 | BLUE frena el deseo. Cambian las cejas del dinosaurio y cae la lágrima | Latido y sollozo |
| 27,42–32,69 | La cámara baja desde los ojos hasta la tarjeta | Caja de música |
| 32,69–40,27 | Miradas, pregunta y respuesta con bocas animadas por sílabas | BLUE interpreta a ambos hermanos |
| 40,27–48,4 | Sube la estrella. La cámara se aleja y aparecen las dos generaciones | Campanas, grave de la madre y respuesta del bebé |

Desde blue-motions con el [entorno habitual](../../README.md) activo

```bash
bash producir.sh navidad/deseos check
python subtitulos.py
bash producir.sh navidad/deseos
src=salida/navidad/deseos/deseos.mp4
python ../.agents/skills/blue-motions/scripts/verificar.py "$src" navidad/deseos/guion.srt 48.4
python navidad/deseos/capturas.py "$src"
ffmpeg -i "$src" -vf scale=540:960 -preset veryfast -crf 24 -c:v libx264 -c:a aac -b:a 128k -movflags +faststart salida/navidad/deseos/movil.mp4
```

[Animación y montaje](film.py) · [Partitura, efectos y mezcla](score.py) · [Fotogramas originales del MP4](capturas/)

Se verificaron ambas versiones de 1.452 fotogramas y 49 bloques SRT. Se escuchó la mezcla y se revisaron muestras con y sin texto, incluidas 15 capturas del MP4. El original mide −15,7 LUFS y −3,2 dBTP.
