# Blue · El peso de una mentira

[Full HD](../../videos/Blue_Mentira.mp4) · [Móvil](../../videos/Blue_Mentira_movil.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Voz con el gesto](Blue_huzz.mp3) · [Gesto solo](huzz.wav)

## Publicación

**Mentí sobre quién me gusta y atravesé mi escuela 😳**

En mi ciudad, cada mentira te hace más pesado. Axel me preguntó delante de todos si me gustaba Lía. Dije una sola palabra y terminé en el metro.

#Shorts #BlueMotions #Animación #Humor

Categoría sugerida de cine y animación. Etiquetas temáticas sin verificación de tendencias.

**Comentario fijado** — ¿Tú se lo habrías dicho delante de todos o habrías preferido el viaje al metro? 👀

## Montaje

| Tiempo | Acción |
| --- | --- |
| 0–0,61 s | Blue lanza un puño hacia la cámara en cada «huzz». Máximos en los cuadros 3 y 12. |
| 0,61–4,41 s | Caída y confesión en primer plano |
| 4,41–7,59 s | Paseo por la ciudad y contador de peso |
| 7,59–11,45 s | La mentira de Axel y tres impactos |
| 11,45–19,15 s | Pregunta, reacción de la escuela y respuesta de Blue |
| 19,15–24,95 s | Grietas, caída por la escuela, calles y metro |
| 24,95–30,97 s | Salida del cráter, respuesta de Lía y segunda mentira |
| 30,97–35,30 s | Reacción de Blue, corte de la Tierra y rescate |

La [toma original](voz.mp3) de Mentira_Peso_VozClonada.mp3 se conserva completa. [mezcla.py](mezcla.py) recorta la jota de «dijo» y la vocal y la ese de «gustas». Dos combinaciones a velocidades distintas producen una aproximación vocal a «huzz huzz». La toma empieza 400 ms más tarde aprovechando el silencio inicial. En [corto.py](corto.py) los puños sustituyen a los brazos habituales durante el gesto. La apertura de la boca en las intervenciones frontales sigue el volumen suavizado. Los [subtítulos](guion.srt) se dividen a partir de [frases medidas](voz.txt) y se aproximan dentro de cada frase.

[ciudad.py](ciudad.py) construye un gimnasio con cancha de madera, taquillas, una calle comercial, un andén y el núcleo de la Tierra. El motor de Aura combina fondos 3D con actuación vectorial. El paseo de Blue usa el pantalón 3D continuo. En las caídas se usan poses dibujadas, partículas y cortes de cámara. Los impactos y las cuerdas están animados por código y el contacto es aproximado. Para próximos episodios, mejorar el seguimiento de las manos al agarrar objetos. [sonido.py](sonido.py) sintetiza la música original y los efectos a 48 kHz.

## Reproducir

Con el [entorno de Aura](../aura3d/README.md), FFmpeg con libass y libmp3lame, ejecutar `bash peso/render.sh` desde blue-motions. Para generar solo voz y muestras, entrar en peso y ejecutar `source ./env`, `$py mezcla.py` y `$py corto.py test`. La hoja de prueba se escribe en /tmp/pesos.jpg. La pista intermedia narracion.wav se regenera localmente. El modo de producción usa 1080 × 1920 y 30 fps.
