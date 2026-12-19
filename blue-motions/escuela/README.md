# BLUE-MOTIONS · Si mientes, te inflas

[Ver el corto](../../videos/Si_mientes_te_inflas.mp4) · [Portada](portada.png) · [Hoja de planos](planos.jpg) · [Narración](voz.mp3) · [Texto](voz.txt) · [Subtítulos](guion.srt)

## Publicación

**Título principal** — En mi escuela, si mientes te inflas 🎈

**Alternativas**

- Dije que había estudiado y salí volando por la ventana
- ¿Por qué nadie levanta la mano en mi escuela? 🎈

**Descripción**

En mi escuela, cada mentira te infla como un globo. Hoy llegué tarde al examen y tenía preparadas tres excusas. Debí quedarme con la primera.

#Shorts #HumorEscolar #Animacion3D #BlueMotions

**Comentario fijado** — Si en tu salón se aplicara esta regla, ¿qué frase haría volar a toda la clase? 🎈

Google Trends devolvió un error 403 al consultar las búsquedas de YouTube de los últimos siete días en México. Las etiquetas son sugerencias por temática. La portada es una ilustración promocional generada con ImageGen. Para el selector de fotogramas de Shorts, probar el segundo 35,3.

## Dirección y reparto

| Tiempo | Acción |
| --- | --- |
| 0–5 s | Nico, pelirrojo de verde, se infla a la vista de sus compañeros. El primer plano se abre para mostrar la altura que gana. |
| 5–10,6 s | Vera pregunta por la tarea. Los alumnos evitan mirarla y mantienen las manos abajo. |
| 10,6–18,7 s | Se ve al perro con el cuaderno y al conserje en la escalera. |
| 18,7–33,5 s | BLUE corre entre los casilleros. La cámara baja a los zapatos y retrocede cuando aumenta su volumen. Luz y Teo se apartan junto a sus pupitres. |
| 33,5–43,5 s | BLUE sale por la ventana. Una cámara alta muestra el patio y Vera sube detrás de él. |
| 43,5–49 s | Se retira la música para el remate de Vera. El plano abierto muestra el efecto de su propia mentira. |

El reparto humano incluye a BLUE, Vera, el conserje y seis compañeros. Además de Nico, Luz y Teo, la segunda fila reúne a Leo, Sol y Mía. El salón tiene un pizarrón, ventanas, guirnaldas y pupitres. La puesta en escena usa la altura y los cambios de volumen para narrar la regla, frente a la persecución horizontal por el mar del episodio anterior.

## Producción reproducible

Con el [entorno del estudio](../README.md) activo, ejecutar desde blue-motions.

```bash
bash producir.sh escuela check
bash producir.sh escuela
python subtitulos.py
```

[film.py](film.py) dibuja los personajes originales y los escenarios con Python, ModernGL y GLSL. La luz direccional usa un mapa de profundidad de 1536 × 1536 en el render final. La animación coordina la escala del cuerpo, la posición de los brazos, los pupitres y el paso por la ventana. Los contactos se ajustan a mano. Las expresiones varían con la escena y el personaje. La apertura de la boca sigue la intensidad de la voz durante la pregunta de Vera, el «sí» y la respuesta del examen. Es una aproximación sin reconocimiento de fonemas.

[score.py](score.py) sintetiza la música, las campanillas, los pasos, los pulsos y los sonidos de globo con NumPy y SciPy. Se conserva la grabación de BLUE aportada por el creador, sin recortes ni cambios de velocidad. La salida local es salida/escuela/escuela.mp4 en H.264 y AAC estéreo, vertical a 30 fps.

Para comprobar el arranque se revisaron los primeros cuatro segundos sin subtítulos y se escuchó la mezcla. En el montaje final conviene observar las manos levantadas o bajas, el desplazamiento de los pupitres, la ventana y el gesto de la profesora.
