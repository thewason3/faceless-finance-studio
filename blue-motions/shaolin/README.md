# Fútbol Shaolin · Capítulo 1

[Ver en móvil](../../videos/Blue_Shaolin_movil.mp4) · [Máster Full HD](../../videos/Blue_Shaolin.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Voz](voz.mp3) · [Guion por tiempos](voz.txt) · [Subtítulos](guion.srt)

## Publicación

**Fallé un penal sin portero… y ahora me toca contra 11 ⚽**

Otras opciones

- ¿Puedo marcar contra 11 después de entrenar en China?
- Me fui a entrenar con un maestro Shaolin por un penal

**Descripción**

En mi ciudad todos son cracks menos yo. Después de fallar frente a una portería vacía, viajé a China. Tres meses después, Axel me esperaba con una sorpresa. ¿Vale usar todo lo que aprendí en un partido de escuela?

Ficción animada de BLUE-MOTIONS. Personaje basado en Miko Studio 3.1 y narración aportados por el creador. Música original. El templo y el entrenamiento son fantasía.

#Fútbol #Shaolin #Animación3D #Shorts

Etiquetas temáticas sin verificación de tendencia. Categoría sugerida **Cine y animación**. El fotograma de 0,25 s sirve como alternativa de portada en Shorts.

**Comentario fijado** · Si Axel puede poner a once en la portería, ¿Blue puede usar el 100 % o sería demasiado peligroso?

## Dirección

Blue quiere dejar de ser el peor futbolista de su ciudad. Axel, con cinta y chaqueta roja, se burla de su fallo. El maestro de barba blanca le quita el balón. Blue descubre lo que puede hacer tras tres meses de equilibrio y reflejos. Enseñar la fuerza que ha ganado tiene un coste. Hasta con el 10 % rompe la red.

| Tiempo | Puesta en escena | Sonido |
| --- | --- | --- |
| 0–4,23 | Avance del desafío con rótulo, descenso hacia el pie de Blue y carrera de Axel | Entrada directa y pulso corto |
| 4,23–14,12 | Fallo a la izquierda del arco vacío, plano y contraplano de la burla | Patada, silbido descendente y frase de Axel |
| 14,12–20,4 | Llegada por encima del patio. El maestro despeja el balón | Cambio armónico y golpe de pie |
| 20,4–27,16 | Carrera por el estanque, esquiva y órbita alrededor del poste | Salpicaduras, pasos, piedras y resonancias |
| 27,16–33,15 | Pregunta de Blue y respuesta del maestro | Pausa en la percusión |
| 33,15–40,54 | Vuelta al campo. Barrido y plano general de los once | Regresa la grada |
| 40,54–47,94 | Respiración, impulso, contacto, seguimiento y contraplano desde la red | Aceleración y rotura |
| 47,94–56,71 | Axel sorprendido, llegada del maestro y revelación | Corte de ambiente y acento final |

Son 40 planos, con una media de 1,42 s. Frente al recorrido de la academia y el descenso al metro del capítulo de la mentira, aquí se contraponen el estadio urbano y un patio de piedra entre montañas con estanque y postes. El desenlace se cuenta desde dentro de la portería y con la reacción del maestro. A diferencia del reto de los 1.042 porteros, la clave es el cambio de Blue tras el entrenamiento.

## Producción reproducible

Desde esta carpeta, con el entorno de Python del estudio, FFmpeg con libass, DejaVu Sans y Mesa EGL, ejecutar en orden. Se usan NumPy, SciPy, trimesh, ModernGL, OpenCV y Pillow. El montaje escribe intermedios en /tmp y sustituye las dos exportaciones del episodio.

```bash
bash render.sh
bash final.sh
```

- [Rig](rig.py) lee el [GLB de Blue](../miko/Blue_Miko.glb), interpola el esqueleto de 53 huesos y aplica los pesos a las mallas. Usa ocho caras y variaciones de pelo, vestuario y proporciones. El habla visible responde a ventanas y amplitud de la grabación. La narración interna no mueve siempre los labios.
- [Motor](motor.py) adapta el motor de Aura al muestreo de materiales de Miko. [Mapas](sets.py) construye la cancha, graderíos, árboles, edificios, pagodas, agua y postes con geometría en el mismo espacio que los actores. Se reutiliza el cálculo de paneles del balón de Blue 360.
- [Cámaras](film.py) contiene el reloj de los planos y los movimientos. La altura se ajusta a la suela inferior. Las trayectorias, salpicaduras y red rota son animaciones programadas. Puede haber deslizamiento o contactos aproximados. Los once comparten el rig. La actuación facial no distingue todos los fonemas.
- [Sonido](sonido.py) sintetiza música y efectos originales sobre la toma completa. [Títulos](titulos.py) genera SRT y ASS. El primer montaje se refinó renderizando de nuevo la apertura y planos de diálogo. Las mejoras están en film.py. [Post](post.py) también admite una carpeta opcional de sustituciones JPEG numeradas desde 0000.
- [Final](final.sh) compone textos y líneas de velocidad, exporta H.264 y AAC estéreo a 24 fps, verifica ambos archivos con decodificación completa y extrae la hoja de planos. [Portada](portada.py) prepara un encuadre 3D aparte.
