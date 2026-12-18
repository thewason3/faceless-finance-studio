# En mi mundo · El sueño del cachorro

[Video vertical](../../videos/El_sueno_del_cachorro.mp4) · [Portada](portada.png) · [36 planos](planos.jpg) · [Narración](voz.mp3) · [Texto grabado](voz.txt) · [Subtítulos](guion.srt)

## Publicación

**Título recomendado** — Apareció un cachorro en mi cama… ¿por qué desaparezco yo? 🐶

**Alternativas**

- En mi mundo, todo lo que sueñas aparece al despertar
- Intenté salvar a este perrito y empecé a desaparecer

**Descripción** — Si olvidas un sueño, lo que apareció al despertar se esfuma. Esta mañana encontré un cachorro en mi almohada. Solo había un problema… no recuerdo haber soñado con él.

**Etiquetas temáticas** — #Shorts #Animacion3D #Perritos #Sueños #BlueMotions

Google Trends devolvió un error 403. Las etiquetas se eligieron por su relación con la historia. Su popularidad actual queda sin verificar.

**Comentario fijado** — ¿En qué momento te diste cuenta de quién estaba soñando? 👀

## Dirección y montaje

| Tiempo | Decisión |
| --- | --- |
| 0–19 s | Abrir con el cachorro en primer plano. El auto que se esfuma y el vecino que camina explican la regla con un chiste visual. |
| 19–32 s | El dormitorio menta, las miradas y la carrera del niño llevan al cuaderno. |
| 32–41 s | El velero coral se desarma cuando aparece el teléfono. Una distracción al despertar puede dificultar recordar un sueño. El velero es una metáfora y las desapariciones son ficción. |
| 41–48 s | Plano cenital con cinco dedos modelados, texto arriba y partículas de bordes definidos. La música se interrumpe y el lápiz cae. |
| 48–59 s | El cachorro se mantiene visible mientras el niño se desvanece. La misma partitura vuelve más lenta. |
| 59–69 s | El perro despierta en el refugio. Se abren las puertas y vuelve la luz cálida. Tras la última palabra grabada, «familia», la pregunta sobre la adopción aparece solo en pantalla. |

El dormitorio, el pueblo, la escuela, el mar y el refugio se construyeron para esta historia. Frente a la cancha espacial, la ciudad helada y el desfiladero del reloj, el giro depende de un gesto pequeño en un cuaderno. El protagonista conserva la gorra roja y la camiseta amarilla. La portada es una ilustración promocional generada con ImageGen.

## Reproducción

Preparar las [dependencias del estudio](../README.md) y ejecutar desde blue-motions con el entorno activo.

```bash
bash producir.sh suenos check
bash producir.sh suenos
python subtitulos.py
```

[film.py](film.py) usa Python, ModernGL, GLSL y Pillow para generar los modelos, las cámaras y los subtítulos. Se eliminó el barrido global en este episodio. Revisar de 43 a 48 s cuadro a cuadro, incluida la separación entre dedos y lápiz.

[score.py](score.py) mezcla la narración de Mario aportada por el creador con arpegios, cuerdas, pulsos y efectos sintetizados con NumPy y SciPy. FFmpeg genera salida/suenos/suenos.mp4 en H.264 y AAC estéreo a 30 fps, 1080 × 1920. El guion anterior se conserva en [borrador.md](borrador.md).
