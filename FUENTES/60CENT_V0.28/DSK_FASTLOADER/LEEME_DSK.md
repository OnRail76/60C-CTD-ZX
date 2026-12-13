# 60 CENT CONTRA TODO DIOS — V0.28 +3 FASTLOADER (prueba)

## Uso en Fuse

1. Seleccionar la máquina **Spectrum +3** (128K con disco).
2. En Options > Disk Options, cambiar **+3 Drive A** a **Double-sided 80 track**. El valor de fábrica de Fuse suele ser 40 pistas y una cara: no sirve para esta imagen.
3. Insertar `60CENT_V0.28_FASTLOADER_720K.dsk` en Media > Disk > +3 > Drive A.
4. Reiniciar la máquina y escoger **Loader** en el menú del +3.

La imagen arranca por su sector de boot, no mediante BASIC ni un TAP encapsulado. No tiene directorio de archivos +3DOS: no usar CAT, FORMAT ni intentar cargarla con LOAD de BASIC. Es de solo lectura por diseño del cargador (ninguna orden de escritura al FDC). El soporte físico requiere una unidad A compatible con 80 cilindros, 2 caras y 9 sectores de 512 bytes, o un emulador de disquetera configurado para esa geometría. No cabe en la cara original de 180 KiB del +3.

## Diseño

- Imagen DSK estándar: 80 cilindros, dos caras, nueve sectores de 512 B; 737280 B de capacidad, 778496 B de imagen con cabeceras.
- Sector 1 de pista 0, cara 0: arranque Z80 en FE10, checksum 3 modulo 256 según el manual del +3. Sectores 2 y 3: servicio de carga.
- Datos a continuación en bloques alineados a sector: residente, SCR, extensión de código, seis bancos de cada fase y SCR final. 46 bloques. 1193 de 1440 sectores ocupados, incluido boot y servicio.
- Acceso directo al controlador uPD765 por 2FFD y 3FFD. Lectura MFM no DMA por grupos de hasta 9 sectores, búsqueda de cilindro solo cuando cambia, comprobación de estados y tamaño, tres intentos por grupo, timeout y borde rojo en error fatal. Motor apagado mientras se juega.
- Servicio de carga: 875 bytes ejecutados en B900 durante carga; copia conservada a partir de 5B40 durante el combate, trampolín en 5B00. Se evita el área temporal de sprites, que puede invadir B900 al dibujar.
- Las cinco fases conservan todos los bancos, extensión y pantallas originales V0.28, sin modificaciones de sprites, sonido ni combate. Solo se modifican las rutas de carga en los residentes. Se elimina la segunda espera de pulsación tras una carga de disco: arranque al título o continuación automática. Se conservan vidas y puntuación en las transiciones.
- Al vencer al Pigterventor se muestra el SCR final durante 250 interrupciones, aparece PULSA FUEGO, y la pulsación recarga fase 1 directamente desde disco para volver al título. No aparece el mensaje de rebobinado.

## Reconstrucción

Desde el proyecto completo, situado junto a esta carpeta `DSK_FASTLOADER`:

```
python DSK_FASTLOADER/build_dsk.py
python DSK_FASTLOADER/test_dsk.py
```

El constructor utiliza exclusivamente Python 3 y el pequeño ensamblador `asm.py`, y lee los binarios ya compilados del proyecto V0.28. Para recompilar el juego primero, usar el script original COMPILAR_V028.sh. También acepta dos argumentos: ruta al proyecto y directorio de salida. Las pruebas utilizan el intérprete funcional de instrucciones Z80 del proyecto, con un modelo del protocolo FDC y los sectores extraídos de la propia imagen DSK. Dependencias de las pruebas: Pillow, numpy, scipy (según el entorno original).

## Pruebas y limitaciones

Consultar `test.log`: arranque en FE10, hashes de los 46 bloques, error de lectura CRC inyectado y reintento, cuatro transiciones por disco, comparación de los bancos y SCR, 320 fotogramas de combate, persistencia del cargador y reinicio final con vidas/puntuación nuevas. Se fuerzan las victorias para probar transiciones. No se llama a la rutina de cinta 0556.

**Prueba funcional, no certificación en Fuse o hardware.** El modelo no emula tiempos rotacionales, contención, señales físicas ni el proceso de arranque de la ROM +3 previo a FE10. No se ha medido el tiempo real de carga. Es una primera edición de prueba del transporte de disco; el TAP V0.28 permanece intacto. Un borde rojo fijo durante carga indica error del controlador o geometría incorrecta.

Referencias técnicas:
- Manual Sinclair +3, capítulos 8.26 y 8.27: https://worldofspectrum.net/ZXSpectrum128%2B3Manual/chapter8pt26.html y https://worldofspectrum.net/ZXSpectrum128%2B3Manual/chapter8pt27.html
- Puertos FDC: https://www.worldofspectrum.net/faq/reference/diskreference.htm
- Configuración Fuse: https://manpages.debian.org/trixie/fuse-emulator-common/fuse.1.en.html
