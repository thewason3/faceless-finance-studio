---
name: blue-motions
description: Crea y revisa Shorts originales de animación 3D para BLUE-MOTIONS en este repositorio. Usar para ideas, guiones de BLUE, narraciones de ElevenLabs, episodios con personajes cúbicos, modelos GLB, animación facial, sonido, portadas, publicación y archivo en GitHub.
---

# Producir un corto de BLUE-MOTIONS

Trabaja en español. Lee primero [las reglas del canal](../../../blue-motions/AGENTS.md), [el catálogo y el entorno](../../../blue-motions/README.md) y las instrucciones aplicables del repositorio. Usa el estudio Python de `blue-motions/`. El proyecto Remotion de finanzas es independiente. Un agente sin soporte de skills puede abrir este archivo y seguirlo desde la raíz.

## Blue V3 y continuidad

Para el Blue de kimono, consulta el [estudio 3D](../../../blue-motions/estudio_v3/README.md). La actuación se prepara en orden. Haz la prueba de luz con el reparto y revisa el gesto del oyente. Toma la salida por la puerta de Colchones como ejemplo de despeje y de continuidad. Cambia de escenario cuando avance la acción, conserva la dirección de carrera y evita la oscilación lateral. Diseña el mundo de cada episodio desde cero. El render interno usa coma flotante y la entrega habitual es SDR. El Blue de bloques conserva su recorrido de producción propio.

## Antes de proponer una historia de Blue joven

Aplica [la prueba de claridad y debate](references/direccion.md#claridad-y-debate). Hazla incluso si solo piden una idea. Antes de entregar la voz, comprueba que se entiende el resultado sin explicaciones extra y que hay motivos para discrepar sobre lo que hizo Blue. Si falla, reescribe el guion.

## Identificar el encargo

- **Ideas o revisión**. Explica el conflicto, qué se ve en los primeros cuatro segundos y cómo se resuelve. Si algo resulta confuso, aclara quién hace qué, qué cambia y por qué. Entrega texto para grabar separado de las indicaciones técnicas. Conserva el alcance pedido.
- **Guion aceptado y voz nueva**. Comprueba si el archivo es una prueba de voz o la narración del episodio. Si el creador encargó el video y mandó la toma completa, continúa con la producción. Si falta una frase, señala la diferencia. Se puede proponer un cierre visual. Identifica siempre qué se oye y qué solo aparece escrito.
- **Prueba o corrección**. Guarda el ensayo aparte. Si piden una mejora para el próximo episodio, conserva el anterior. Si piden solo diagnóstico de audiencia, utiliza los datos que compartan y distingue alcance de retención.
- **Episodio completo**. Sigue todas las fases siguientes. Si falta audio, avanza con guion, tiempos provisionales, reparto y planificación. Explica qué falta para cerrar la sincronía. No inventes que has generado una voz, grabado una escena o publicado un Short.

## Del encargo a la entrega

1. Lee [dirección y guion](references/direccion.md). Define una premisa que se pueda demostrar visualmente, una prueba que le cueste algo a BLUE y una consecuencia. Decide qué pregunta quedará abierta al segundo cuatro. Protege la sorpresa en el título y la portada.
2. Elige mundo, paleta, época del día, acción y secundarios. Compara con el catálogo. Conserva a BLUE y las herramientas. Diseña de nuevo los escenarios, la secuencia de planos, las acciones, la música y el desenlace. Evita encadenar entregas casi idénticas de una serie.
3. Sigue [producción técnica](references/produccion.md). Escucha el audio completo, mide pausas, transcribe y anota las entradas. Con un MP3 autorizado, inicia una carpeta nueva con [nuevo.py](scripts/nuevo.py). Si ya existe preproducción, trabaja sobre ella conservando sus borradores. El generador proporciona un plano de calibración y mezcla de voz, jamás un episodio terminado.
4. Construye la acción en 3D. Ensaya primero el inicio, el contacto más difícil y el giro. Revisa apoyos, agarres, mirada, habla y reacciones. Corrige cualquier cruce accidental antes del render completo.
5. Prepara subtítulos, ambientes, efectos y música originales. Comprueba las imágenes sin texto y después con texto. Compara apertura, clímax y final con al menos las producciones recientes. Documenta qué los diferencia.
6. Renderiza, escucha y mira el MP4. Ejecuta [verificar.py](scripts/verificar.py). Un resultado técnico correcto aún requiere revisar el ritmo y la imagen a tamaño de teléfono.
7. Completa la [ficha editorial](assets/episodio.md), prepara portada vertical independiente y un fotograma alternativo, actualiza el catálogo y conserva fuentes reproducibles. Sigue [entrega y diagnóstico](references/entrega.md) para comprobar el archivo y GitHub.

## Criterio de cierre

Entrega enlaces probados o rutas comprobadas del MP4, portada y carpeta de producción. Incluye título, hashtags y duración. Indica lo pendiente, los límites de la animación y cualquier decisión importante tomada sin indicación expresa. Diferencia una copia local, un commit remoto y una publicación en YouTube. Evita prometer vistas o inventar tendencias.
