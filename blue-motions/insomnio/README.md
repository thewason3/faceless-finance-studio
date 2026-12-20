# BLUE-MOTIONS · En esta ciudad está prohibido dormir

**Estado** · Entrega verificada de 57 s (1080 × 1920, 30 fps, Motor 3D PBR v2).

[Ver el corto](../../videos/Prohibido_dormir.mp4) · [Portada](portada.png) · [Hoja de planos](planos.jpg) · [Narración](voz.mp3) · [Texto](voz.txt) · [Subtítulos](guion.srt) · [Escenas](film.py) · [Sonido](score.py) · [Visemas](visemas.json)

## Historia y puesta en escena

- **Premisa, protagonista, objetivo y obstáculo**: En una ciudad artificial iluminada 24/7 por reflectores gigantes y patrullada por drones, está prohibido dormir: quien cierra los ojos un segundo desaparece en un haz de luz. Tras ver desaparecer a su vecino —dejando solo su taza de café derramada en la avenida— y llevar cuatro días despierto a punta de café con las manos temblando, BLUE v2 huye a la última azotea oscura, pero el sueño lo vence.
- **Primeros cuatro segundos, prueba sin audio y pregunta pendiente**: Avenida nocturna brillante bajo haces de luz cónicos, un dron con cuatro rotores patrullando en primer plano, BLUE con ojeras sosteniendo su café y el vecino agotado detrás. Incluso en silencio queda clara la amenaza aérea y la pregunta: ¿qué ocurre realmente con quienes se duermen?
- **Reparto y actuación (estilo Roblox R15 joven adulto, audiencia 25–38 años)**:
  - **BLUE v2** (hoodie azul cobalto con emblema `1` blanco, gorra azul hacia atrás, manos con 4 dedos articulados + pulgar): evoluciona de agotamiento extremo con ojeras y temblor de manos al asombro sereno sin ojeras al despertar.
  - **El Vecino** (chaqueta café): cae rendido en la avenida, desaparece en el haz del dron y reaparece descansado y sonriendo en el valle real al amanecer con lip-sync real por visemas (`visemas.json`).
  - **Peatones agotados** caminando bajo los reflectores.
- **Mundo, luz y movimiento que distinguen esta historia de las anteriores**: Contraste radical en tres actos (igual que la evolución cromática de *La isla que nos seguía*): ciudad nocturna neón con reflectores y drones 3D → azotea oscura con cierre cinematográfico de párpados → **valle orgánico al amanecer dorado** con árboles curvos frondosos, flores, manta en el pasto y la cúpula translúcida de la ciudad lejana en el horizonte. Incluye física de caída de la taza de café (`y = y0 - 0.5·g·t²`), plano cenital con conos de luz, cambio dinámico de cielo shader (`set_sky`) y transiciones *whip-pan* / *zoom-blur*.

| Tiempo | Acción y encuadre | Voz, ambiente y corte |
| --- | --- | --- |
| 0–6,55 s | Avenida 24/7 bajo reflectores gigantes; dron patrullero bajando sobre BLUE y peatones agotados. | Voz oficial `blueoficial` + pulso tenso nocturno en Do menor. |
| 6,55–10,55 s | El vecino cae rendido cerrando los ojos; BLUE frena atrás horrorizado mientras el dron desciende. | *Whip-pan* + descenso de zumbido de dron. |
| 10,55–16,75 s | El dron envuelve al vecino en luz cian; partículas suben y su taza de café cae con gravedad y se derrama en el pavimento. | Destello de desaparición + impacto y salpicadura de la taza (`14,18 s`). |
| 16,75–21,45 s | Primer plano con DoF: BLUE con ojeras marcadas y manos de 4 dedos temblando bebe un sorbo de café humeante. | Reloj insomne + cuerdas tensas. |
| 21,45–26,55 s | Plano cenital desde arriba de los edificios: drones cruzando conos de luz sobre la avenida mientras BLUE escapa. | *Zoom-blur* + barrido aéreo. |
| 26,55–34,35 s | Carrera en la última azotea oscura y primer plano extremo con párpados cerrándose hasta oscurecer la pantalla. | Pasos corriendo + pausa dramática al cerrarse los ojos. |
| 34,35–38,80 s | El dron baja justo sobre BLUE dormido bañándolo en luz pura. | Sirena ascendente del dron + fundido blanco-cian. |
| 38,80–47,15 s | **El giro**: cielo dorado al amanecer, valle verde con árboles orgánicos y la cúpula de la ciudad a lo lejos; BLUE abre los ojos sin ojeras junto al vecino sonriendo. | Cambio musical a Sol mayor cálido + brisa y pájaros. |
| 47,15–57,00 s | Primer plano con DoF del vecino hablando con visemas reales (`47,40–55,52 s`) y plano abierto final elevándose sobre el valle dorado. | Cierre sereno con 1,3 s sin subtítulos. |

## Publicación

- **Título recomendado**: En mi ciudad está prohibido dormir… y hoy descubrí por qué 👁️✨
- **Alternativas**:
  - Si cierras los ojos un segundo en esta ciudad, desapareces 🚁🌌
  - Llevaba 4 días sin dormir hasta que un dron me atrapó en la azotea 😱☕
- **Descripción lista para copiar**:
  En mi ciudad está prohibido dormir… y si cierras los ojos un segundo, un dron baja del cielo y desapareces. Yo llevaba cuatro días despierto a punta de café, pero cuando por fin caí rendido en la azotea, descubrí la verdad detrás de los reflectores. ☕🌌

  Animación 3D original de BLUE-MOTIONS (Motor 3D PBR v2 en Python, ModernGL, GLSL, NumPy y SciPy).

  #Shorts #Animacion3D #HistoriasAnimadas #BlueMotions #MisterioAnimado
- **Etiquetas**: `#Shorts #Animacion3D #HistoriasAnimadas #BlueMotions #MisterioAnimado` (sugerencias temáticas; sin consulta en vivo de tendencias de YouTube/Google Trends).
- **Categoría editorial sugerida**: Cine y animación.
- **Comentario fijado**: Si vivieras en esta ciudad, ¿cuántos días aguantarías despierto antes de atreverte a cerrar los ojos? ☕👁️
- **Fotograma alternativo para Shorts**: Segundo **2,80** (avenida bajo reflectores con dron patrullero) o **41,20** (BLUE despertando en el valle dorado al amanecer).

## Producción y verificación

- **Procedencia y permisos**:
  - **Voz (`voz.mp3`)**: Narración generada con la voz oficial **`blueoficial`** (`dJ5ZwoDohtewUpbg1jid`, ElevenLabs `eleven_multilingual_v2`, velocidad 1,07, estabilidad 36 %, similitud 80 %, estilo 25 %, refuerzo activado) y alineación carácter por carácter (`visemas.json`). Toma íntegra de 55,50 s sin recortes ni aceleración.
  - **Escenas 3D (`film.py` + `../motor_v2.py`) y música/SFX (`score.py`)**: 100 % originales en Python (ModernGL, GLSL PBR, NumPy, SciPy, OpenCV y Pillow).
  - **Portada (`portada.png`)**: Ilustración promocional vertical 9:16 (756 × 1344) revisada en ortografía (`¡NO DUERMAS!`) e identidad de BLUE v2 en ropa azul.
- **Parámetros de exportación**: 1080 × 1920, 30 fps, 57 s (1710 cuadros), H.264 `yuv420p` CRF 19 (renderizado en 4 bloques y unido sin pérdida con FFmpeg `-c:v copy`), AAC estéreo 192 kbps, `faststart`.
- **Resultados de verificación y limitaciones**: `verificar.py` aprobó `1080x1920 · 1710 cuadros · 39 subtítulos · 31.5 MiB` (H.264 `yuv420p` CRF 19, AAC estéreo 192 kbps, 30 fps, 57 s exactos). Sonoridad `ebur128`: integrada `-14.7 LUFS`, rango `3.9 LU`, pico verdadero `-4.1 dBFS`. Se aprobaron las 10 escenas clave en previsualización antes del render final y se revisaron `check.jpg` e `inicio.jpg`. Los visemas usan la alineación carácter por carácter de ElevenLabs (`visemas.json`); la caída de la taza usa cinemática vertical con gravedad y las demás interacciones están coreografiadas en código.

Desde `blue-motions` con el [entorno activo](../README.md) y el episodio registrado:

```bash
bash producir.sh insomnio check
python subtitulos.py
bash producir.sh insomnio
```
