# Blue y la princesa · Short animado

[Full HD](../../videos/Blue_Ogro.mp4) · [Móvil](../../videos/Blue_Ogro_movil.mp4) · [Portada](portada.jpg) · [16 planos](planos.jpg) · [Narración](voz.mp3) · [Texto](voz.txt) · [SRT](guion.srt) · [Pruebas horizontales y argumento](largo.md)

## Publicación

**Me pagaron por rescatar a la princesa… ¡y me lanzó una silla! 🪑**

Alternativas

- El rey eligió a un ogro para rescatar a su princesa
- ¿Por qué rechazó a 37 caballeros y se fue conmigo?

El rey me ofreció mil monedas de oro. Crucé un puente de lava, me enfrenté a un dragón y llegué a la torre. Nadie me avisó de que el auténtico peligro estaba dentro.

Animación y música original de BLUE-MOTIONS. Voz de Blue aportada por el creador.

#Animación3D #Comedia #Fantasía #Shorts

Hashtags temáticos sin comprobación de tendencias. Categoría sugerida **Cine y animación**. Portada alternativa dentro del Short en el segundo 6,1. Comentario fijado sugerido — ¿Le devolverías al rey las mil monedas o ya cumpliste al llevarla al castillo?

## Dirección

Blue cumple el encargo. Al aceptar la contraoferta de la princesa puede ayudarla a escapar, pero queda perseguido por los mismos soldados que lo contrataron. Las dos bolsas y la diferencia entre los importes explican el giro. La primera moneda enlaza visualmente con la recompensa final.

| Tiempo | Acción | Continuidad y sonido |
| --- | --- | --- |
| 0–3,79 | Una moneda gira delante del rey, aparece la princesa | Retroceso desde el oro, tintineo y cuerdas |
| 3,79–6,83 | Revelación del ogro | Cámara de las botas a los colmillos y golpe grave |
| 6,83–11,81 | Bosque, puente y combate | Seguimiento lateral, cámara a la espalda y contraplano del golpe |
| 11,81–18,70 | Entrada a la torre, silla y 37 caballeros | Corte en el vuelo de la silla, caída de la música y ascenso de cámara |
| 18,70–26,88 | Paseo, comida, baño y ronquidos | El recorrido pasa de la espalda de la pareja a sus miradas. Espacio para cada chiste |
| 26,88–31,47 | Enamoramiento, castillo y paga | Corazones, regreso al patio y motivo musical del rey |
| 31,47–36,10 | La princesa dobla la oferta | Acercamiento de la bolsa a los ojos. Se retira la música |
| 36,10–38,63 | Fuga | Órbita del caballo, flechas, cascos y percusión |

## Producción

Se recupera el rig cúbico de 1.024 porteros. Se ajustaron las proporciones de los brazos, la longitud de los segmentos de pierna, el apoyo y la pose de jinete. Hay cejas, ojos con destellos, parpadeo, manos articuladas, vestuario y accesorios propios. El diálogo visible de la princesa usa ventanas fonéticas y volumen. El resto es narración. Frente al escenario deportivo de Fútbol Shaolin, esta aventura combina patios cálidos, hongos luminosos, lava, vitrales y un camino exterior. El cambio de escala sigue al personaje o al objeto en movimiento.

El proyecto depende del entorno de Python del estudio, ModernGL con EGL, NumPy, SciPy, trimesh, Pillow, FFmpeg, libass y DejaVu Sans. Ejecutar desde esta carpeta con espacio disponible en /tmp.

```bash
bash render.sh
bash final.sh
source ../aura3d/env
$py panorama.py
```

- [Motor](motor.py) y [mapas](mapas.py) para geometría, iluminación, sombras, niebla y lava. [Rig](rig.py), [personajes](reparto.py) y [acción](accion.py) para animación, vestuario y utilería.
- [Montaje](film.py) contiene los 25 planos a 24 fps. El primer render recibió una sustitución de 48 cuadros del puente para alinear las garras. El código actual ya incluye la corrección. Para sustituir ese tramo se puede pasar el MP4 de esos cuadros como argumento opcional de final.sh.
- [Partitura y efectos](sonido.py), [rótulos](titulos.py), [portada](portada.py) y [pruebas panorámicas](panorama.py) se crean con código. Se conserva la toma completa sin alterar su velocidad.
- Los gestos y trayectorias se animaron por código. Los agarres, el galope, la sincronía de labios y algunos apoyos son aproximados. Los guardias son instancias simplificadas. El largo queda en desarrollo.
