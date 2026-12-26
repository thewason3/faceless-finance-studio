# Blue 360 · Prueba de personaje en cancha

[Full HD](Blue360.mp4) · [Móvil](movil.mp4) · [Doce fotogramas](planos.jpg)

Prueba técnica de ocho segundos en una sola toma. Blue cruza la terraza, sube cuatro peldaños, recoge el balón, lo levanta, lo suelta y remata de volea. La cámara completa una vuelta alrededor de Blue y acompaña el balón hasta la red. No se modificaron los cortos anteriores.

## Construcción

- [Modelo](blue.py). Cabeza con ojos, párpados simulados al comprimir la apertura ocular, cejas, boca deformable, pelo, gorra con cierre y visera, capucha, cordones y emblemas visibles de frente y de espalda. La ropa y los brazos tienen secciones de malla. Las manos se orientan hacia el balón. Se reutilizan las [perneras y zapatillas](../aura3d/pantalon.py) con la función lower del [rig de Aura](../aura3d/rig.py).
- [Movimiento](accion.py). El esqueleto se resuelve por código para cada instante. El apoyo se fija en el mundo y el pie pivota sobre la suela. Las rodillas y codos usan cinemática inversa. Se colocan las palmas en lados opuestos de la pelota durante el agarre. El balón sale de las manos a los 6,03 s y alcanza la punta del pie derecho a los 6,80 s, cuadro 204.
- [Cancha](cancha.py). Se construyeron una cancha elevada, escaleras, torres, focos, árboles y portería. Los paneles del balón parten de un icosaedro truncado. El motor ModernGL dibuja los elementos con la misma cámara, búfer de profundidad y mapa de sombras. No se superpone ninguna imagen del actor. La red se desplaza al recibir el balón.
- [Sonido](sonido.py). Ambiente, pisadas, impulso, golpe y roce de red generados en estéreo. Sin narración ni música para evaluar el movimiento.

## Reproducción

Desde blue-motions con las [dependencias de Aura](../aura3d/README.md) y SciPy, ejecutar `bash blue360/render.sh`. Para ver poses, entrar en blue360, ejecutar `source ./env` y luego `$py cancha.py test`. La hoja de trabajo se guarda en /tmp/can.jpg. Para verificar los archivos existentes usar `$py verificar.py`.

La [prueba](verificar.py) muestrea las suelas y longitudes de huesos a 120 Hz, comprueba el alcance de los brazos, la posición de impacto, el cruce de la meta y los archivos de salida. Cada MP4 tiene 240 cuadros a 30 fps y audio estéreo.

## Reutilización y límites

Usar blue_model(t) antes de S.draw(t) en una escena del estudio. Adaptar action(t), ball(t) y las metas de las manos al nuevo plano. La malla se compone de superficies articuladas que comparten el mismo espacio. El esqueleto es procedural y depende de Python. El agarre, la patada y la red siguen trayectorias programadas. Para nuevas acciones, comprobar dedos y oclusiones con tomas laterales. No hay simulación general de colisiones ni de tela.
