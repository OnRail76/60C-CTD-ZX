# 60 CENT: CONTRA TODO DIOS — V0.5 · FASE 1
Tony C. Ware · Proyecto ZX Spectrum 128K · Prototipo de referencia

## Jugar
Abrir `JUGAR_FASE_1.html` en Firefox/Chromium. Es autónomo: no necesita servidor, dependencias ni Internet. Resolución lógica 256×192, 25 actualizaciones por segundo, monocromo de 1 bit para el juego. No es una ROM ni una emulación de Spectrum.

- O/P/Q/A o cursores: izquierda/derecha/arriba/abajo.
- Espacio: combinación de golpes y patada; mantener para repetir. En ANTISYSTEM, láser penetrante.
- X: salto. M: especial (requiere más de 1 PV). ESC: pausa. Botón REINICIAR.
- Mando compatible con Gamepad API: stick/cruceta, A golpe, B salto, Y especial. Mando físico no probado.
- La transformación dura 125 actualizaciones (5 segundos), inmunidad, muerte por contacto a enemigos normales, daño a jefe. Regreso a 1 PV. No tiene explicación argumental.
- Avanza cuando aparece GO. Tres encuentros, máximo cuatro enemigos simultáneos; el cuarto tramo es Anti Papa. Algunas derrotas generan botiquines. Tres vidas, daño, victoria, Game Over.

## Gráficos
Se conservan marcha y reposo de 60 Cent V0.3, Sister Sin y mecha. En V0.5 se corrigen las máscaras de 13 poses de combate y sus espejos (26 fotogramas), incluidos huecos entre piernas, una fila de guardia y una línea residual de apoyo. Se han añadido Sister Blasphemy (64×56, incluye espacio para vara), Páter Muerte (56×56), Anti Papa (64×64). Los nuevos sprites son conversiones de conceptos aprobados: máscaras y ambas orientaciones; falta aprobación estética a tamaño real. Las poses de ataque y daño de Páter y Anti Papa son TEMPORALES (reutilizan poses de marcha/reposo). Los derribos de los nuevos personajes son provisionales y se han rotado a partir del sprite de reposo; deben dibujarse a mano para la edición final. No se incluyen transformaciones dibujadas ni partículas.

`assets/street/` contiene un mapa 128×24 de índices de 16 bits, 362 tiles de 8×8 y el bitmap reconstruido de 1024×192. Los locales son referencias creativas, no reconstrucciones documentales de fachadas reales. El juego monta el escenario desde los tiles, no desde el bitmap de referencia. Se usa desplazamiento en pasos de 8 px al cambiar de tramo, con pantalla fija durante los encuentros. Diseño gráfico inicial, no arte final.

## ZX_BANKS
164 fotogramas (incluye aliases provisionales), máscaras AND y sprites INK. Binarios de páginas de 16 KiB y manifiesto con offsets, tamaño, anclaje y dirección 0xC000+offset. Formato de filas dispersas: por fila, un byte de número de pares; si es distinto de cero, un byte de desplazamiento horizontal y los pares AND,INK. Ambos sentidos, deduplicación de fotogramas idénticos. Reconstrucción bit a bit comprobada. No incluye alineaciones sub-byte, código de render, tablas de desplazamiento ni runtime. Propuesta de asignación de bancos 0,1,3,4; no es una integración real con GRIT. Los bancos 2 y 5 quedan fuera del paquete y 6/7 no se usan; el mapa de memoria final dependerá del motor y de la multicarga. Los PNG, conceptos y fuentes no forman parte del consumo de RAM ZX.

## Reconstrucción y pruebas
`python -m pip install pillow numpy scipy` para regenerar el arte y los bancos. Ejecutar desde esta carpeta:
```
python src/build_art.py
python src/pack_zx.py
python src/build_demo.py
python tests/test_art.py
node tests/test_game.js
python tests/test_visual_fix.py
```
Prueba gráfica en Chromium (opcional, requiere Playwright y Chromium instalado): `python tests/test_browser.py`. Utiliza HTML embebido en una página sin red por la política del contenedor que impide navegar con file://. Las capturas son de escenas de prueba preparadas, no de una ROM.

`src/game.js` es la lógica ejecutada por la demo. `src/antisystem.c/h` se conservan como referencia portable de la V0.3, NO son llamados por esta demo. Sonido provisional WebAudio, no AY. No hay compilación Z80, multicarga TAP, prueba Fuse ni benchmark de Spectrum. La velocidad real de hardware aún no se puede afirmar.

## Procedencia técnica
PUNKS DON'T DIE: https://github.com/OnRail76/Punks-Dont-Die
GRIT ENGINE ZX: https://github.com/OnRail76/Grit-Engine-ZX
RED ABYSS LEVIATHAN: https://github.com/OnRail76/Red-Abyss-Leviathan
Este prototipo independiente no modifica los repositorios. El patrón de filas dispersas está inspirado en el código original de Punks, con formato documentado propio. Los recursos de 60 CENT provienen de las hojas aprobadas de esta conversación y de los bancos V0.3.

## Cambios V0.5
Los rótulos BAR LOS CUÑAOS y DOBLE DRAGÓN utilizan glifos propios de 1 bit con Ñ y Ó. Mapa y bancos recompilados. Total empaquetado 63.426 bytes. No se ha modificado la lógica del juego. La prueba sigue siendo HTML, no TAP.
