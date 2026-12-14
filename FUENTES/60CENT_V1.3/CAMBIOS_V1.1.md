# 60 CENT V1.1 — Doble contraste negro
Base: V1.0, binarios V0.28 y fastloader aprobado. No se redibujan ni se modifican las poses. Se aplica una dilatación cruzada de 1 píxel a la máscara opaca existente de cada fotograma de personaje (664 fotogramas, incluidas ambas orientaciones y repeticiones por carga), dentro de sus celdas y anclajes originales. Los SPRITES.bin de las cinco fases son byte a byte idénticos a los originales. Se añaden 121060 píxeles negros opacos acumulados. En 26 fotogramas la máscara llega al borde de la celda; la ampliación queda limitada por esa celda. No se modifica la lógica de juego ni la música. Las armas, proyectiles y objetos dibujados por rutinas independientes no se rediseñan.

Para encajar en RAM, cada fila no vacía almacena longitud y desplazamiento en un único byte (4 bits por campo). El compositor Z80 interpreta el nuevo formato en las cinco cargas. Esto ahorra espacio, pero añade instrucciones por fila; no se ha medido el rendimiento en Fuse. El script doble_contraste.py es de una sola ejecución sobre los recursos originales, no ejecutar sobre los ya ampliados. Los scripts de compilación conservan los nombres internos V0.28; los binarios de distribución son V1.1.

## Comprobaciones de esta revisión
- Compilación completa de las cinco fases.
- 664 fotogramas: bytes de tinta y metadatos de anclaje originales idénticos; las máscaras únicamente crecen.
- 1048 entradas de sprites compilados comparadas con máscaras e tinta nativas (ambas orientaciones y desplazamientos).
- 49 bloques TAP: checksum e identidad de cada residente, pantalla, extensión y banco con los datos recompilados.
- DSK: geometría, boot checksum y 46 bloques de datos comprobados, 1190 sectores usados de 1440.
- Arranque funcional Z80 y tres fotogramas por fase; 244 fotogramas de composición y doble búfer en FASE5.
- Las pruebas largas restantes no finalizaron dentro del tiempo de ejecución. No se afirma que la nueva multicarga DSK haya sido probada íntegramente en el modelo FDC o en Fuse; queda pendiente la prueba de usuario y la medición de fluidez.

## Uso del disco
Spectrum +3, unidad A de 80 pistas doble cara, insertar DSK y elegir Loader. La geometría y el protocolo del fastloader original no cambian; se reconstruye el índice con los nuevos bancos y residentes.
