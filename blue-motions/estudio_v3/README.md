# Estudio 3D de BLUE-MOTIONS

[Primera producción con el estudio](../velocidad/carrera/) · [Última prueba de luz](Luces.jpg) · [Continuidad del pueblo](../colchon/)

La escena, las actuaciones, la cámara y la paleta se diseñan para cada historia. Compartimos las herramientas, el personaje y los controles. El directorio de un episodio conserva los tiempos, el movimiento de Blue, las tomas y los diálogos de esa historia. El directorio estudio_v3 contiene piezas de uso común.

![La misma pose y encuadre con cuatro iluminaciones](Luces.jpg)

## Prueba de iluminación

Ejecutar desde blue-motions con Python 3. Se necesitan NumPy, SciPy, Pillow, ModernGL, OpenCV, EGL y la fuente DejaVu Sans Bold. La prueba puede funcionar sin MP3, GLB ni caché de animación.

```sh
python -m estudio_v3.pruebas check
```

Comprueba que los valores de color sean finitos y que la luz supere 1 antes de comprimir las altas luces. Genera Luces.jpg. Para que una comparación de color sea válida, conserva el mismo personaje, pose, posición de cámara y fondo. Cambia únicamente el perfil.

| Módulo | Qué controla | Qué conviene cambiar en una historia nueva |
| --- | --- | --- |
| [Luz](luz.py) | Perfiles, color de cielo, ambiente, luz principal, exposición, halo y salida | Probar una luz fría de relleno y un borde cálido. Comprobar el blanco de los ojos, los tonos de piel y los brillos en ropa. |
| [Motor](motor.py) | ModernGL, esqueleto, texturas, sombras y materiales | Colocar la cámara y los personajes en un mismo sistema de coordenadas. Usar un proceso independiente por render. |
| [Cámara](camara.py) | Interpolación suave PCHIP | Ajustar los tiempos al movimiento de la mirada, manos, objetos y pausas de la voz. |
| [Reparto](reparto.py) | Cuerpo, vestuario, expresiones y accesorios de dos secundarios | Crear un diseño propio por historia. Modificar silueta, pelo y gesto antes de elegir colores. |
| [Rostro](rostro.js) | Dibujo sobre la textura original de Blue | Animar cejas y párpados por separado de la boca. Programar sorpresa, duda, entusiasmo y decepción con entradas suaves. |
| [Escenarios](escenarios.py) | Técnicas modulares de fachada, habitación, costa, grada, agua, vehículos y destrucción | Crear geometría, composición y rutas nuevas. Tomar como ejemplos las funciones del episodio de velocidad. |

## Un plano de prueba

Desde blue-motions, este ejemplo genera un fotograma del reparto con un objetivo y una cámara móviles.

```python
from estudio_v3.motor import start, finish, Image
from estudio_v3.escenarios import stadium
from estudio_v3.reparto import actor
from estudio_v3.camara import Toma

toma = Toma((0,0,1,0,3.5,.4,.2,1.8), (2,0,1.3,0,2.2,.06,.08,1.9))
t = 1.3
start(round(t * 30), "pista")
stadium(t)
actor(t, 0, 0, -.21, bet=.8, wink=.6)
toma(t)
Image.fromarray(finish()).save("prueba.png")
```

Cada clave de Toma contiene segundo, objetivo X/Y/Z, distancia al objetivo, ángulo horizontal, elevación y factor de distancia focal. Ángulos en radianes. Y apunta hacia arriba. Las unidades del mundo son metros. La frecuencia predeterminada es 30 fps. WIDTH=1080 y FPS=30 se leen desde el entorno. El argumento check reduce el ancho a 360 para previsualizar. El módulo usa el motor_v2.py del repositorio.

## Producir con Blue V3

1. Conservar los ficheros de los episodios anteriores. En una carpeta nueva, definir texto, audio y las marcas de acción. Consultar [bake.py](../velocidad/carrera/bake.py), [rig.js](../velocidad/carrera/rig.js) y [face.js](../velocidad/carrera/face.js). Ajustar rutas de servidor local, duración, frecuencia, poses y caché de la nueva carpeta. El personaje se carga desde [blue.glb](../velocidad/assets/blue.glb).
2. Preparar la animación en orden con Playwright y Chromium. Regenerar toda la caché cuando cambien el rig o las expresiones. El mezclador de clips conserva estado entre fotogramas. Para un render por segmentos, dividir después de preparar la animación.
3. Construir el escenario por planos de profundidad. Las fachadas tienen volumen, escaparate, cornisa y detalles a la altura de la calle. El exterior requiere líneas de fuga, referencia de escala y elementos que se muevan a distinta velocidad. Prever el hueco de una puerta y el espacio para abrirla. En [umbral.py](../colchon/umbral.py) hay una prueba de despeje real.
4. Probar primero entrada, momento de contacto y desenlace en silencio. Establecer el sentido de la acción. Cuando cambie el lugar, mantener la dirección del movimiento o la posición de la mirada. En los diálogos, dejar que el oyente responda antes de mover la cámara.
5. Preparar fotogramas con start, escenario, personajes, cámara y finish, en ese orden. El parámetro shutter controla un desenfoque horizontal de fondo para barridos rápidos. Blue queda protegido mediante el canal alfa. Para movimientos verticales o planos tranquilos, dejarlo en cero.
6. Comprobar entre dos fotogramas la posición del pie de apoyo, el espacio entre sólidos y las manos. Para alta velocidad, contrastar la cámara de seguimiento con una referencia fija. Indicar la cámara lenta al medir tiempos. Revisar que los letreros no tapen los ojos ni los objetos importantes.

El búfer de escena usa RGBA16F. El halo se calcula a resolución reducida. La curva comprime las altas luces y entrega RGB de 8 bits para H.264 SDR. La iluminación es estilizada. El motor no exporta vídeo HDR10 ni simula colisiones o dinámica de fluidos. Hay un protagonista con esqueleto y secundarios articulados por código. Para otra escena hay que animar de nuevo apoyos, agarres y contactos.
