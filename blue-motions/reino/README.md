# Blue joven 02 · El duelo de los príncipes

[Full HD](../../videos/Blue_Reino.mp4) · [Móvil](../../videos/Blue_Reino_movil.mp4) · [Portada](portada.jpg) · [Planos](planos.jpg) · [Subtítulos](guion.srt)

## Ficha de publicación

**Título recomendado** — El príncipe me ofreció 10.000 monedas por pelear contra un gigante

Alternativas
- ¿Cuánto cobrarías por pelear en lugar del príncipe?
- En mi reino, los ricos pagan para que otros vayan a la guerra

**Descripción**

Acepté pelear por el príncipe para pagar la operación de mamá. Cuando vi lo que le pasaba al gigante, entendí por qué él tampoco podía perder. Una historia original de BLUE-MOTIONS. Escenarios con Castle Kit de Kenney, CC0.

#Shorts #Animación3D #HistoriasAnimadas #BlueMotions

Etiquetas temáticas sin verificación de tendencias. Categoría sugerida de cine y animación. Fotograma alternativo en 00:20.

**Comentario fijado** — ¿Cobrarles a los príncipes fue justo o ya se habían pasado al impedirles salir?

## Dirección

El oro en primer plano y el corte a Blue caminando entre soldados conectan el dinero con la guerra. La cama de mamá y los platos vacíos explican por qué ninguno puede ceder. Al ver a los príncipes apostando, los dos luchadores cambian de estrategia. El doble cobro puede verse como compensación o abuso. La reja se levanta para mostrar qué compraron.

En lugar de la calle residencial del ensayo, construimos una fortaleza con arboledas, torres, máquinas de asedio, salón del trono y campo de duelo. El motor de barrio se adaptó a tonos cálidos. El rig de recuerdos conserva la gorra y añade hombreras. El martillo sigue la mano hasta el impacto. Se animaron por código las lágrimas, los fragmentos, los vuelos y la reja. La escala del gigante varía por encuadre. Los contactos son aproximados, los soldados de fondo permanecen en formación y la boca sigue estimaciones por letras en los diálogos.

## Reproducción

Desde blue-motions con el entorno del estudio, trimesh 5.2.6, FFmpeg con libass y DejaVu Sans, ejecutar `bash reino/render.sh`. Para montar desde /tmp/reino0.mp4 y /tmp/reino881.mp4, añadir el argumento `montar`. Los tramos cubren [0,881) y [881,3341) a 30 fps. El montaje usa la voz completa.

- [Voz](voz.mp3) de ElevenLabs aportada para este episodio. [Texto por frase](voz.txt) contrastado con reconocimiento local y pausas. [Títulos](titulos.py) reparte los tiempos dentro de cada frase.
- [Escenas](film.py) · [Motor](motor.py) · [Música y efectos originales](score.py) · [Portada](portada.py) · [Mezcla y verificación](salida.sh).
- [Kenney Castle Kit 2.0](https://kenney.nl/assets/castle-kit), [licencia CC0](assets/License.txt), [distribución](https://github.com/Evolis-Work/kenney-castle-kit/tree/83e2f3c1cb8e88cac430f7098006d8c5ae36f126/Models/GLB%20format). Doce GLB y textura. Escala, tintes y composición en tiempo de ejecución.

## Verificación

Ambos archivos pasaron la decodificación completa con verificar.py, 3341 fotogramas, AAC estéreo y 162 entradas SRT. Se revisaron capturas del montaje y se midió un pico real de −0,5 dBFS. Para la próxima entrega, mantener una escala única del gigante con poses de rodillas y ajustar el contacto de las manos con las coronas y el vestuario.
