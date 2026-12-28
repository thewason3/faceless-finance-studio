# Verificar, archivar y publicar

## Google Drive del creador

El creador ha pedido que subamos siempre cada vídeo terminado a su Google Drive. Al entregar un Short o un largo, subir el MP4 final verificado sin pedir otra confirmación. Usar la carpeta privada indicada por el creador o, en su ausencia, Mi unidad. Mantener los permisos privados y conservar el respaldo en GitHub.

Comprobar si ya existe una copia idéntica para evitar duplicados. Conservar las versiones anteriores. Verificar el archivo remoto por nombre, tamaño y, si está disponible, suma de comprobación. Entregar el enlace de Drive. Si falta acceso o falla la carga, indicar qué vídeo queda pendiente y facilitar el enlace de descarga disponible.

## Control previo

- Abrir el MP4 final y observar los primeros cuatro segundos con sonido y en silencio. Revisar un fotograma entero en móvil y los planos de contacto a resolución original. Confirmar que la escena se lee antes de la explicación.
- Comprobar labios y pausas, manos, objetos, pies, reacción del reparto, sombras, penetraciones, cortes, texto, última sílaba, cola y fotogramas negros. Escuchar voz, música y efectos juntos. Si solo se revisaron muestras, especificar cuáles.
- El verificador comprueba decodificación completa, formato H.264 yuv420p, AAC estéreo, fps, duración, cuadros y tiempos SRT. No mide naturalidad, originalidad ni exactitud de las palabras. No afirmar que se simuló física si solo se animaron posiciones.
- Comparar el nuevo inicio, clímax y final con las hojas anteriores sin depender de los subtítulos. Anotar qué cambió en la tabla del estudio.

## Paquete editorial

Preparar título recomendado y dos alternativas que abran una pregunta. Evitar revelar el remate. Redactar descripción corta con créditos y licencias, de tres a cinco hashtags relevantes y una pregunta específica para el comentario fijado. Si hay acceso, comprobar tendencias de YouTube en el mercado objetivo y documentar fecha, fuente y región. Un término popular en búsquedas no demuestra que un hashtag sea tendencia. Si faltan datos, presentar sugerencias temáticas.

Crear portada original vertical 9:16 con la identidad de BLUE, un gesto reconocible, el conflicto y muy pocas palabras. Comprobar ortografía y dedos. Separar la ilustración del video y marcar un segundo útil para elegir miniatura dentro del Short. Si falta una herramienta de imágenes, preparar un fotograma real y describir el límite.

Categoría editorial sugerida para las historias animadas del canal, **Cine y animación**. Seleccionar público según los destinatarios reales. Evitar cualquier cambio de visibilidad, publicación en YouTube o modificación del canal sin autorización específica.

## Archivo y GitHub

1. Completar el README del episodio con el [modelo editorial](../assets/episodio.md). Incluir autoría, dependencias, reproducción y limitaciones. Actualizar enlaces y tabla de mundos en blue-motions/README.md. Distinguir ensayo y entrega.
2. Tras la revisión, copiar check.jpg a planos.jpg y el MP4 a videos con nombre inequívoco. Ante una revisión, elegir un nombre nuevo o la versión solicitada. Verificar tamaño antes de subir. Si se acerca al límite de 100 MiB por archivo de GitHub, ajustar CRF y comprobar de nuevo la calidad.
3. Revisar permisos de voz, modelos, música e imágenes antes de compartir fuentes. Conservar materiales previos. Mantener fuera de Git credenciales, cachés, entornos, WAV regenerables, exportaciones temporales y capturas privadas de Studio.
4. Con autorización para guardar en GitHub, comprobar rama, destino y cambios ajenos. Seleccionar archivos por nombre. Ejemplo para un episodio nuevo con las variables de la guía técnica.

```bash
destino="videos/$ep.mp4"
origen="blue-motions/$ep"
cp -n "$out/check.jpg" "$origen/planos.jpg"
cp -n "$mp4" "$destino"
cmp "$mp4" "$destino" && cmp "$out/check.jpg" "$origen/planos.jpg"
git status -sb
git add -- blue-motions/{README.md,producir.sh,subtitulos.py} "$destino" "$origen"/{film.py,score.py,voz.mp3,voz.txt,guion.srt,planos.jpg,portada.png,README.md}
git diff --cached --check
git diff --cached --stat
```

Si cmp falla, elegir rutas de versión nuevas antes de continuar. Añadir fuentes auxiliares autorizadas si existen. Confirmar que el índice solo contiene lo encargado. En este repositorio se ha usado origin/main. Si el destino sigue siendo el mismo y está autorizado, ejecutar lo siguiente.

```bash
git commit -m "Entrega el corto de BLUE-MOTIONS $ep"
git push origin HEAD:refs/heads/main
git rev-parse HEAD
git ls-remote origin refs/heads/main
git status -sb
```

Comparar ambos identificadores. Si el remoto avanzó, revisar sin forzar. Usar enlaces de GitHub al MP4, portada y carpeta según sus rutas reales. Explicar cualquier subida pendiente o fallo de reproducción. El creador ha preferido descargas directas de GitHub.

## Después de publicar

Si piden analizar rendimiento, pedir o usar datos de Studio del Short correcto. Comparar la misma ventana desde publicación, visibilidad, restricciones, veces mostrado en el feed, porcentaje que se quedó, duración media, retención en apertura y cierre, fuentes y suscriptores. Separar poca distribución de abandono temprano. Evitar inferir una penalización por pocas vistas o decir que la categoría garantiza alcance. Proponer una hipótesis por prueba y registrar qué cambió.
