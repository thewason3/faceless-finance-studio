# Mi hermanito le pidió a Santa que yo fallara

[Full HD](../../../videos/BLUE_Penal_Navidad.mp4) · [Móvil](../../../videos/BLUE_Penal_Navidad_movil.mp4) · [Portada](portada.png) · [20 planos](revision.jpg) · [Capturas originales](capturas/)

Tercer corto de Navidad con BLUE. Historia original de ficción, 44,8 segundos, 30 fps, 9:16. Sin publicar en YouTube.

## Para publicar

**Mi hermanito le pidió a Santa que yo fallara**

Alternativas

- La carta que encontré después de la final
- Empate a cinco y un portero de seis años

**Descripción**

Quedaba un solo penal para ganar la final de Navidad. Cuando levanté la vista, mi hermanito estaba en la portería. Hasta esa noche no entendí qué le había pedido a Santa.

Animación 3D de BLUE-MOTIONS. Narración de BLUE con ElevenLabs.

#Fútbol #Navidad #Animación3D

Etiquetas sugeridas por tema, sin verificación de tendencia. Categoría sugerida de Cine y animación. Para elegir un fotograma en Shorts, buscar [el vuelo de Lucas a los 0,31 s](capturas/01_vuelo.jpg). La portada promocional usa otro ángulo del portero con el marcador 5 a 5.

**Comentario fijado** · ¿Le habrías pegado con todas tus fuerzas o le habrías dejado ganar?

## Qué se prueba

El espectador ve el balón y una estirada antes de saber que el portero es el hermano pequeño. El acercamiento tapa el encuadre y da paso al sello redondo de la carta. La estrella del sello también aparece en el uniforme de Lucas. La velocidad del montaje baja al final para dar espacio a la lectura.

| Tiempo en segundos | Dirección |
| --- | --- |
| 0–1,78 | Anticipo de la estirada. El balón pasa al primer plano. El corte oculta el resultado. |
| 1,78–7,60 | Sello, carta, mirada de Santa y estrella que se acerca a cámara. |
| 7,60–13,96 | Vista aérea del campo, empate a cinco y balón a ras de césped. |
| 13,96–21,98 | Contraplano de BLUE, cámara hacia el arco, detalle de Lucas y plano abierto para comparar su tamaño con la portería. |
| 21,98–25,60 | Lucas reta a BLUE. Cambios de altura de la cámara y movimiento de los guantes. |
| 25,60–28,55 | Carrera, contacto con el pie y seguimiento del vuelo en cámara lenta. |
| 28,55–32,70 | Las manos reciben el balón. Caída, confeti y reacción de BLUE. |
| 32,70–37,58 | Chimenea y carta, ahora en manos de BLUE. Pausa antes de leerla. |
| 37,58–44,80 | Texto proyectado en la hoja, gesto de BLUE y los hermanos juntos. |

La puesta en escena recupera el montaje rápido de la historia del policía. Se modeló una cancha de Navidad con gradas en cuatro lados, luces, nieve y abetos. Cambian el escenario y la acción respecto a los 1.024 porteros. La portada anterior de Santa se centraba en un objeto de cocina. Aquí manda el pequeño arquero en verde y rojo.

**Control de calidad.** Se ajustó la cámara para despejar la cara de Lucas y se corrigió el seguimiento tras el golpe para evitar que la manga de BLUE ocultara el balón. La pelota se interpola hasta el punto medio de los guantes y queda anclada a ellos. La trayectoria, la estirada y la caída están animadas a mano. Los guantes y la red no usan simulación de presión ni de tela. Los espectadores lejanos tienen geometría y gestos simplificados.

**Seguimiento editorial.** Comparar en Studio el porcentaje que se quedó mirando, la curva en 0–2 s y el porcentaje medio visto por separado. Vigilar la transición al hogar en 32,7 s y la carta en 37,58 s. Un objetivo del 90 % requiere especificar cuál de estas métricas se está comparando. No se garantiza rendimiento.

## Fuentes y reproducción

[Guion](voz.txt) · [MP3 del creador](voz.mp3) · [Subtítulos](guion.srt) · [Motor de escenas](film.py) · [Portada en 3D](portada.py)

Toma oficial de BLUE del 24 de diciembre a las 11:07:15. La pista conserva la velocidad original e incluye solo la narración, con nivel normalizado y una cola de silencio hasta el último fotograma. El hermano firma Lucas para mantener continuidad con el episodio de los deseos. Se utiliza el personaje del estudio y la geometría de Santa. El público, las cámaras, el balón, los documentos y los escenarios se generan por código.

Con el [entorno del estudio](../../README.md) activo en blue-motions

```bash
python subtitulos.py
bash navidad/atajada/render.sh
PYTHONPATH=. python navidad/atajada/portada.py
python navidad/atajada/capturas.py salida/navidad/atajada/final.mp4
cp salida/navidad/atajada/final.mp4 ../videos/BLUE_Penal_Navidad.mp4
cp salida/navidad/atajada/movil.mp4 ../videos/BLUE_Penal_Navidad_movil.mp4
```

El script valida las dos resoluciones y decodifica las pistas completas. Cada versión debe tener 1.344 cuadros y 39 bloques SRT.
