# Miko con el vestuario de Blue

[Comparación](comparativa.jpg) · [Giro de 360°](Blue_Miko.mp4) · [Poses](poses.jpg) · [En el patio](entrenamiento.jpg) · [Modelo](Blue_Miko.glb) · [Visor autónomo](Blue_Studio.html) · [Paquete editable](Blue_Miko_Studio.zip)

Prueba de vestuario sobre **Miko Studio v3.1** aportado por el creador. La comparación muestra el traje original, el frente de Blue y su espalda. El giro es una prueba sin sonido de cuatro segundos. Se conserva el fondo del estudio del creador dentro del visor. La vista de comparación usa iluminación y fondo de estudio aparte.

## Usar

Descomprime el ZIP y abre Blue_Studio.html en el navegador. El archivo contiene el modelo. Para editar el visor utiliza los módulos de la carpeta Blue_Miko desde un servidor local. El archivo assets/miko_real.glb equivale a Blue_Miko.glb y se puede sustituir en una copia del proyecto original. Para otros motores, importa el GLB conservando las texturas y colores de vértices. Las expresiones dinámicas dependen del módulo MikoReal.js del visor.

## Diseño

- Chaqueta deportiva azul con cierre y cordones dibujados en el mapa UV, emblemas blancos, franjas celestes y remates amarillos. El pantalón, las muñequeras y las zapatillas usan la misma paleta.
- BlueHood es una capucha continua con ribete, ligada a la columna y el cuello. BlueCap se liga a la cabeza y deja visible el mechón. Ambas son mallas independientes del cuerpo.
- Se mantienen el rostro, el cuerpo de Miko, los 53 huesos y las siete animaciones originales. Las pruebas de poses no cubren todos los ángulos ni garantizan ausencia de intersecciones en movimientos extremos.

## Reproducir

Ejecutar en esta carpeta con el ZIP original como primer argumento. Se necesitan Python, NumPy, SciPy y Pillow. Para las capturas se usan Playwright, Chromium, ImageMagick y FFmpeg.

```bash
python personalizar.py Miko_Studio_v3_1.zip
python verificar.py Miko_Studio_v3_1.zip
python paquete.py Miko_Studio_v3_1.zip
bash muestra.sh Miko_Studio_v3_1.zip
python visor.py
```

Los scripts originales de construcción quedan en el ZIP de origen. Reconstruir desde miko_base.glb sin personalizar de nuevo devolvería la ropa original. El visor incluye Three.js bajo licencia MIT, incluida en vendor/LICENSE y en el HTML.
