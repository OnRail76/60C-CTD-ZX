# 60 CENT: CONTRA TODO DIOS — V1.0

Tony C. Ware · ZX Spectrum 128K · diciembre de 2026

**HABEMUS PUTO JUEGO.**

Edición definitiva aprobada por el autor. 5 fases, 20 tramos, 205 enemigos normales, 5 jefes, AY, UZI, ANTISYSTEM, Pollo Popeye y final oficial.

## Jugar

- `JUEGO/60CENT_CONTRA_TODO_DIOS_V1.0.tap`: Spectrum 128K, LOAD "", seguir las indicaciones del cargador. No rebobinar entre fases. Al finalizar, rebobinar cuando se solicite.
- `JUEGO/60CENT_CONTRA_TODO_DIOS_V1.0_FASTLOADER_720K.dsk`: Spectrum +3; en Fuse configurar +3 Drive A como **Double-sided 80 track**, insertar en A, reiniciar y seleccionar Loader. No es un disco de 180 KiB ni utiliza un directorio +3DOS. Al finalizar se vuelve al título directamente.
- Teclado: O/P izquierda/derecha; Q/A arriba/abajo; espacio ataque; X salto; M ANTISYSTEM. Joystick Kempston para direcciones y fuego.

## Contenido

- `DOCUMENTACION/`: Atlas Supremo (45 páginas), instrucciones (7 páginas), historia original y fuentes de maquetación.
- `ARTE/`: carátula oficial del Tricéfalo, ilustración de carga, capturas funcionales nuevas de los 20 tramos y jefes, referencias visuales y tipografía activa.
- `FUENTES/60CENT_V0.28/`: árbol de desarrollo completo e intacto; incluye `FASE1` a `FASE5`, `assets` con todos los fotogramas, máscaras y mapas, `bancos`, `src`, `SCR_OFICIALES`, `BSO_AY` (BIN y WAV), `CONCEPTOS`, `logs` y `DSK_FASTLOADER`.
- `INVENTARIO_RECURSOS.csv`: rutas, tamaños y SHA-256 de los recursos fuente. `SHA256SUMS`: hashes de toda la distribución salvo el propio manifiesto.

## Versión y trazabilidad

La V1.0 publica los mismos binarios aprobados de V0.28 y su fastloader, verificados por SHA-256. No hay un cambio de código, arte o juego por el mero cambio de numeración pública. Los nombres internos V0.28 y títulos históricos de algunos archivos se conservan. Se publica la edición sin atribuir tiempos de carga medidos ni certificación de hardware: las pruebas archivadas son de un intérprete funcional Z80 y un modelo FDC; el autor aprobó el juego en sus pruebas. No se ha realizado una prueba de Fuse adicional durante el trabajo editorial.

Compilación desde `FUENTES/60CENT_V0.28`: `bash COMPILAR_V028.sh`. Pruebas: `bash PROBAR_V028.sh`. Reconstruir DSK: `python DSK_FASTLOADER/build_dsk.py`; `python DSK_FASTLOADER/test_dsk.py`. Python 3, Pillow, NumPy; SciPy para importación de arte. No ejecutar scripts de migración de antiguas versiones sobre el banco definitivo.

Las capturas de la documentación son reales del modelo funcional salvo las claramente rotuladas como ilustraciones de concepto. Se conserva el relato del autor tal como lo dictó.
