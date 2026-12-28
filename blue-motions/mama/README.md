# ¿A quién le tiene miedo mi mamá?

[Descargar el Short](Mama_Abuela.mp4) · [20 capturas](Planos.jpg) · [Portada](Portada.jpg) · [Subtítulos](Mama.srt)

**Título recomendado** — En mi pueblo todos le temen a mi mamá… hasta el jefe de policía 😂

- ¿Quién puede asustar a mi mamá con solo decir su nombre?
- ¿Por qué mi papá me ayuda a esconder las malas notas?

**Descripción** — Mi papá es el jefe de policía y me ayuda a esconder las notas. Ayer tocaron la puerta y descubrí de quién aprendió mamá a dar órdenes. Una comedia de BLUE-MOTIONS con narración aportada por el canal, animación 3D, música y efectos originales.

**Comentario fijado** — Cuando llegabas con una mala nota, ¿tu papá te cubría o te delataba? 😂

Cine y animación · #Shorts #HumorFamiliar #Animación3D #BlueMotions
Etiquetas temáticas sin comprobación de tendencias en vivo. Prueba el segundo 1,6 como miniatura dentro del Short.

## Producción

| Momento | Decisión de puesta en escena |
| --- | --- |
| Inicio | En lugar del recorrido aéreo de Colchones, mamá ya tiene la chancla en alto y el pueblo corre. Blue y su papá comparten la reacción. |
| Visita | La puerta gira y las huellas explican por qué el ladrón termina trapeando. El boletín conecta el escondite con la escena final. |
| Grito | La música se interrumpe al oír el nombre completo. Mamá cambia de actitud y corre a lavar los platos. |
| Remate | La abuela repite el gesto de mamá. Papá recupera el boletín y lo muestra antes del corte. |

El reparto de bloques de `reparto.py` usa el [motor del estudio](../estudio_v3/) con sombras, materiales e iluminación en punto flotante convertida a SDR. Para otro episodio, reutilizar `play` y las posiciones de las manos que devuelve para sujetar objetos. La boca sigue la energía de la voz y las ventanas de diálogo, con sincronización aproximada. El pueblo y la casa están en `decorado.py`. Las trayectorias, poses y cortes se editan en `historia.py`.

## Reconstrucción

Ejecutar desde esta carpeta con el repositorio completo. Se usan Python 3, numpy, scipy, Pillow, moderngl, glcontext, OpenCV, OpenGL con EGL, FFmpeg con libass y libx264, DejaVu Sans e ImageMagick. El estilo base de los rótulos viene de `../colchon/titulos.ass`.

```bash
bash prueba.sh
bash render.sh
PYTHONPATH=.. python portada.py
bash finalizar.sh
```

El montaje está ajustado a `voz.mp3` y a los tiempos de `tiempos.txt`. La última orden genera rótulos, mezcla y MP4, ejecuta la verificación y extrae las capturas. La portada es una composición aparte con el mismo reparto. El MP4 ya incluye subtítulos visibles.
