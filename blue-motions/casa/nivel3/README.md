# El umbral · prueba 3D de nivel 3

[Fotograma 1080 × 1920](policia.png) · [Salida directa de Cycles](umbral.png) · [Escena editable](umbral.blend) · [Código](escena.py)

![El policía mira hacia el suelo al abrir la puerta](policia.png)

## Qué se está evaluando

Una pose del policía desde la perspectiva del abuelo. Se conservan el uniforme azul, la placa, el lunar y el bigote del [corto](../README.md). Para leer la emoción en vertical, los ojos apuntan por debajo de la cámara, las cejas suben hacia el centro y los hombros quedan inclinados. El pomo y la mano comparten un origen para ajustar su posición.

La escena se construye por código. El perfil del rostro y el uniforme se forman mediante secciones transversales y subdivisión. Los dedos y el cable de la radio usan curvas. Los tejidos reciben relieve procedural. Hay cuatro luces de área, cielo, geometría exterior y profundidad de campo óptica. La escena guardada contiene 287 objetos de malla, 63 curvas, 14 objetos auxiliares, 4 luces, una cámara y cero imágenes importadas.

Esta prueba define una dirección visual para el personaje. La mano está posada sobre el pomo y la anatomía se ha ajustado a esta cámara. Los grupos permiten mover partes rígidas. Queda construir un esqueleto para la deformación de codos y dedos, controles faciales y una prueba de continuidad del agarre en movimiento. El tiempo por cuadro de Cycles también se debe medir antes de planificar un corto.

## Reproducir

Se utilizó Blender 4.3.2 en CPU, 22 muestras y gestión de color AgX. Abrir el archivo en Blender y pulsar 0 del teclado numérico para ver la cámara, o F12 para renderizar. Para reconstruir desde cero, ejecutar en esta carpeta con Bash y Blender en la ruta de búsqueda.

```bash
blender -b --factory-startup -t 4 --python-exit-code 1 -P escena.py
```

El comando guarda la escena y la imagen sin filtrar. Para una prueba rápida a 396 × 704, añadir `-- preview` al final. La prueba escribe en `/tmp/boceto.png`.

El acabado aplica únicamente reducción de ruido al render. Esta instalación de Blender carecía del filtro integrado, así que se ejecutó [Intel Open Image Denoise 2.3.3](https://github.com/RenderKit/oidn/releases/tag/v2.3.3) aparte. FFmpeg convierte el formato a PFM y de vuelta a PNG. Para reproducir ambos pasos con FFmpeg y oidnDenoise en la ruta de búsqueda

```bash
bash render.sh
```

También se puede indicar la ruta del ejecutable con la variable `OIDN`. La semilla de distribución de las hojas y partículas es fija. El ruido de Cycles puede variar entre equipos.

Medición local de la prueba con cuatro hilos de CPU en Blender 4.3.2 · 106,98 s para el cuadro de Cycles y 1,98 s para el filtro. No incluye la construcción de la escena.
