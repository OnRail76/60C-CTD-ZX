# V0.28 — director y armas

Versión actual: `V0.28_CAMBIOS.md`. Compilación: `./COMPILAR_V028.sh`. Pruebas: `./PROBAR_V028.sh`. Los apartados siguientes son el historial previo.

# 60 CENT V0.27 — candidato de revisión gráfica

Consulta [V0.27_CAMBIOS.md](V0.27_CAMBIOS.md) y [REGLA_DE_ORO_SPRITES.md](REGLA_DE_ORO_SPRITES.md). Compilación: `bash COMPILAR_V027.sh`. No se considera aprobada la marcha.

---

# 60 CENT V0.24 — cinco fases

Consulta [V0.24_CAMBIOS.md](V0.24_CAMBIOS.md). Compilación: `./COMPILAR_V024.sh`.

# 60 CENT V0.21 — SCR OFICIALES

- Cinco SCR originales del autor, byte a byte, en `SCR_OFICIALES/FASE1` a `FASE5`. Nombre definitivo de fase 5: **ESTACIÓN SINSANTS**. Fases 4 y 5 todavía no jugables. El SCR final definitivo se conserva sin modificar en `SCR_OFICIALES/FINAL/60CENT_FINAL.scr`, reservado para la victoria de ESTACIÓN SINSANTS. No aparece al terminar la fase 3.
- Fase 1: carga general original y título arcade conservados. Tras fuego y jingle, presentación EL BARRIO durante 150 interrupciones (3 s a 50 Hz), también al reiniciar. Se guarda comprimida sin pérdida en espacio libre de banco 6 y residente; 5072 bytes de flujo, más un terminador de división. Descompresión temporal en la RAM del mapa, antes de construirlo. No se eliminan recursos.
- Fases 2 y 3: SCR originales nuevos reemplazan las presentaciones provisionales en las cargas existentes. No cambian sprites, música, IA ni combate.
- Compilar con `bash COMPILAR_V021.sh`. TAP completo: `FASE1/60CENT_MULTICARGA_V0.21.tap`. Pruebas funcionales en logs/V021; no se ha ejecutado Fuse ni medido temporización real.

## Historial anterior
# V0.20 — EL POLLO POPEYE
Sobre V0.19, tres fases enlazadas. Una caja rompible en el segundo tramo de cada fase, en el centro y cerca del borde inferior (x=128, pies y=176). Un golpe frontal a 28 px o menos, diferencia de profundidad <=12 px, la convierte en cubo de pollo. Acercarse a 12 px o menos para recogerlo. Recupera 16 de 32 PV, limitado a 32; no se recoge saltando ni como ANTISYSTEM. No reaparece al perder una vida. Mensaje temporal de 50 actualizaciones de juego, en la primera fila del HUD; el indicador de energía permanece visible. El carácter @ del banco CENT BLOCK representa ¡. Jingle ascendente de tres tonos AY sobre canal C, sin alterar la música A/B. No hay voz digital. Se conservan las mecánicas y recursos anteriores; no se añaden fases 4 y 5. La fase 3 termina en B5F5, 11 bytes libres antes de la zona de trabajo B600. No se modifican los bancos gráficos.

Reconstruir: `bash COMPILAR_V020.sh` (Python 3, numpy, Pillow). Pruebas: `python src/test_food20.py` y `python src/test_shadow.py` en cada fase; `python src/test_multicarga.py` en FASE1. Resultados en logs/V020: 732 fotogramas de referencia, recogida, orientación, curación limitada, caducidad del mensaje, doble búfer y transiciones correctas en el simulador funcional. Pendiente prueba audiovisual en Fuse y hardware.

---

# 60 CENT — V0.19 · LA LUZ
Tony C. Ware · ZX Spectrum 128K · tres fases enlazadas, cada una con cuatro tramos.

## Novedades
- EL BARRIO: se mantiene el mapa, los sprites, el título, la IA y el Patinetero de la versión aprobada. El cambio común es el nuevo láser.
- PASEO MALÍSIMO (antes Puerto Mal): SCR de capítulo, tramado progresivo del pavimento y fachada inferior. Los personajes anteriores permanecen idénticos.
- CATEDRAL DEL MAL: cuatro tramos, Sister Sin, Sister Blasphemy, Páter Muerte y El Santísimo Tricéfalo (traje de chaqueta, corbata, tres cabezas de dragón). 32 poses originales hacia la derecha y 32 espejos, convertidas a tinta y máscara de un bit, con anclaje fijo y sin injertos. El Tricéfalo usa el mismo windup y golpe que los otros jefes, con cabezazo a corta distancia y una bola horizontal esquivable a distancia. Música AY de fase 3, reutilizando la composición original del banco de cinco fases.
- ANTISYSTEM: rayo rojo brillante de seis líneas (cuatro sólidas, dos bordes pulsantes), 24 PV de daño a jefes, eliminación de enemigos normales, tolerancia de profundidad de 16 px. Sonido de tono y ruido AY, canal C. El atributo del rayo se aplica únicamente al búfer oculto y se restaura después. Se mantiene la transformación de 250 interrupciones, aproximadamente cinco segundos a 50 Hz.
- SCR de transición 2 y 3: 6912 bytes cada uno; no ocupan bancos gráficos durante el combate. Tras victoria, pulsar fuego, continuar cinta sin rebobinar, esperar beep, pulsar de nuevo y jugar. Se conservan vidas y puntuación; se recupera energía como en la transición anterior. HUD ST indica fase global (1, 2, 3), no número de tramo.

## Jugar
- `FASE1/60CENT_MULTICARGA_V0.19.tap`: juego desde el inicio, 27 bloques TAP, tres fases.
- `FASE2/60CENT_FASE2_LINK_V0.19.tap`: inicio directo en fase 2 y continuación a fase 3.
- `FASE3/60CENT_FASE3_128K_V0.19.tap`: arranque directo para probar la Catedral.
- Spectrum 128K, LOAD "", controles anteriores y Kempston. No rebobinar durante la multicarga.

## Compilar
`bash COMPILAR_V019.sh` desde esta carpeta. Python 3, Pillow y numpy; scipy solo para importar láminas. No es necesario ejecutar scripts de migración (crear_fase3.py, integrar_v019.py, actualizar_pruebas.py) sobre esta versión: los recursos y fuentes finales ya están incorporados. Los originales gráficos se conservan en CONCEPTOS/V019. `importar_catedral.py` convierte la lámina final y `crear_transiciones_v019.py` crea los SCR. Los scripts de versiones anteriores pertenecen al historial y no deben aplicarse al proyecto actual.

## Verificación y límites
Pruebas funcionales del Z80: 732 fotogramas (244 por fase), doble búfer y restauración de píxeles/atributos, 480 actualizaciones de formación, Patinetero y explosión, título/AY, 27 bloques TAP y dos transiciones mediante victoria forzada, proyectil y cabezazo del jefe. No se ha ejecutado Fuse ni medido contención/velocidad en hardware. La fase 3 está cerca del límite de memoria (resident hasta 0xB5A4, máximo 0xB600). Los gráficos y las transiciones necesitan aprobación estética y prueba completa de juego real. Fase 3 termina provisionalmente en su pantalla de victoria: faltan fases 4 (Paseo de la Desgracia), 5 (Sants sin Santos), sus SCR y el final definitivo. Los demás jefes/escenarios de esas fases siguen siendo diseño, no contenido jugable.

## Historial anterior
# 60 CENT — V0.18 PATINETE BOOM

- Exclusivamente fase 1: el Patinetero explota al recibir un golpe definitivo, con tres poses monocromas (destello, estallido, chatarra dispersa) y cinco actualizaciones visibles. Sigue teniendo 1 PV, las tolerancias de impacto aprobadas y ninguna colisión después de morir. La explosión es decorativa, no causa daño adicional. Efecto AY de ruido con decaimiento de 16 interrupciones (0,32 s nominales), compartiendo canal C con otros efectos. Se conservan música, sprites previos, IA, título y combate.
- Fase 2 independiente y bloques de datos de fase 2 sin cambios respecto a V0.17; por eso conserva el nombre interno V0.17.
- Reconstrucción: `python FASE2/src/build.py`; `PHASE2_DIR="$PWD/FASE2" python FASE1/src/build.py`. Los recursos de explosión ya están incorporados; no volver a ejecutar crear_explosion.py sobre ellos.
- Pruebas: `python FASE1/src/test_blast18.py`, test_scooter11.py, test_shadow.py, test_sinclair.py, test_walk17.py y test_multicarga.py. Simulador funcional, no Fuse. Pendiente comprobar sensación y sonido en hardware.

## Historial
# 60 CENT — V0.17 WALK & SCOOTER FIX
Tony C. Ware · ZX Spectrum 128K · dos cargas.

## Cambios
- Enemigos a pie: reposo fijo, animación de marcha únicamente si se acepta un desplazamiento real. Cuatro poses sucesivas, movimiento horizontal de 4 píxeles por actualización y vertical de hasta 2 píxeles. Al acabar la recuperación del ataque, cuatro pasos de retroceso (hasta 16 píxeles, si hay espacio), antes de reanudar la aproximación. Se elimina el empuje posterior de separación: cada paso comprueba ocupación por los demás enemigos, admite salir de solapes existentes y busca un rodeo en profundidad si se bloquea el avance. Se conserva el máximo de cuatro enemigos.
- Patinetero: 1 PV; golpe válido hasta 40 píxeles de distancia horizontal y 22 píxeles en profundidad, por cualquiera de los lados. Cinco actualizaciones activas por golpe, en vez de una. No se puede golpear mientras está oculto. Contacto ofensivo más estrecho (hasta 12 px horizontales y 8 px en profundidad); salto sigue esquivándolo. Pausa de retorno de 22 actualizaciones en lugar de 14. Muerte corta: cuatro actualizaciones, parpadeo y sonido de desaparición Sinclair, sin sprite nuevo. No causa daño ni puntúa más de una vez al morir.
- Sin cambios en los recursos gráficos, pantallas, temas AY, motor de doble búfer o reglas de golpes contra los demás enemigos. Comparación de archivos assets/loading y pistas AY con V0.16 superada.

## Jugar y reconstruir
- FASE1/60CENT_MULTICARGA_V0.17.tap: fases 1 y 2, Spectrum 128K.
- FASE2/60CENT_FASE2_128K_V0.17.tap: Puerto Mal independiente.
- Python 3 con numpy y Pillow. Desde la raíz: `python FASE2/src/build.py`; después `PHASE2_DIR="$PWD/FASE2" python FASE1/src/build.py`.
- Pruebas: `python FASE1/src/test_walk17.py`, `python FASE2/src/test_walk17.py`, `python FASE1/src/test_scooter11.py`, además de las pruebas de render, título, AY y multicarga existentes. Logs en logs/V017.

## Verificación y límites
488 fotogramas de combate coinciden con el compositor independiente, sin escrituras sobre la pantalla visible. Prueba de marcha aislada y 160 actualizaciones de formación en cada fase; 60 casos de hitbox del Patinetero, cinco ventanas de golpe, muerte y puntuación, salto y retorno. Multicarga comprobada con estados de victoria forzados. El simulador es funcional, no Fuse: pendiente de verificar sensación de marcha, dificultad, velocidad y sonido en emulador/hardware. No se garantiza que todos los ciclos sean visualmente perfectos por el mero hecho de avanzar las poses correctamente.

## Historial V0.16 y anteriores
# 60 CENT — V0.16 ARCADE TITLE
ZX Spectrum 128K, dos cargas. Nueva pantalla de título: SCR original aportado por el autor, conservado exactamente fuera del pie negro de 16 píxeles. PULSA FUEGO en CENT BLOCK ampliada a 2x, centrado, amarillo brillante 20 interrupciones, oculto 12, cian brillante 20, oculto 12; ciclo de 64 interrupciones (1,28 s). Al pulsar espacio o fuego Kempston, el texto queda blanco fijo y suena un jingle AY original de confirmación durante 32 interrupciones (0,64 s); después se espera la liberación del fuego y arranca la música de la fase. Se mantiene el jingle de título anterior. La pantalla de carga y su beep/espera no cambian. Fase 2 independiente muestra el título nuevo; la multicarga continúa directamente a la fase 2.

Los 297 recursos previos de cada carpeta assets, los cuatro temas/jingles AY anteriores y la pantalla de carga coinciden byte a byte con V0.15. No se modifica la lógica de combate. Ambos TAP compilados y probados con el simulador funcional Z80; 488 fotogramas de combate, sin escritura en pantalla visible, comprobación del título durante 128 interrupciones por fase, sonido de arranque, controles y multicarga (estados forzados). No se ha ejecutado Fuse ni medido contención real.

Reconstrucción: cd FASE2 && python src/build.py; cd ../FASE1 && PHASE2_DIR=../FASE2 python src/build.py. Ejecutar python src/test_title16.py y demás pruebas en cada fase; python src/test_multicarga.py desde FASE1. Logs en logs/V016. El SCR original está en assets/title/ORIGINAL.scr. TITULO.scr incluye el texto amarillo inicial. Los atributos se animan por código. El WAV del jingle es aproximación offline, no grabación de hardware.

## Historial V0.15 y anteriores
# 60 CENT — V0.15 COMBAT SPRITES
Dos cargas ZX Spectrum 128K. Se sustituyen todas las poses utilizadas por el motor para 60, Quinqui, Gorras, El Cuñao, Samantha, Sabrina, Marta y Danuta: reposo, cuatro pasos, preparación, ataque y daño; 60 también patada, salto y muerte. Se importan cuerpos completos de las tres últimas láminas, con escala fija por personaje. Algunos recursos auxiliares no usados por el motor son alias de las poses disponibles. El segundo puñetazo y el segundo paso de cruce de las chicas aprovechan un dibujo completo del lado opuesto, invertido. No se incluyen muertes tumbadas de enemigos: modo Sinclair. La caída intermedia de 60 se incluye como recurso; el motor conserva su postura final al morir. Patinetero y mecha intactos byte a byte. No se cambia jugabilidad, música o escenario.

PNG RGBA binario, tinta y máscaras AND, simetrías exactas, cajas y anclajes originales. Las siluetas opacas se infieren del original blanco sobre negro; la naturalidad del ciclo requiere comprobación visual. No se ha ejecutado Fuse. Pruebas funcionales: 488 fotogramas, cero escrituras en VRAM visible, carga, combate, separación, Sinclair, AY y transición de cinta. Victoria y transición comprobadas con estados forzados. Logs en logs/V015.

Jugar: FASE1/60CENT_MULTICARGA_V0.15.tap o FASE2/60CENT_FASE2_128K_V0.15.tap. Spectrum 128K, LOAD "", beep y pulsación nueva; O/P/Q/A, espacio, X, M; Kempston. PLAY TAPE tras el Cuñao, sin rebobinar.

Reconstrucción: python importar_animaciones_v015.py (numpy, Pillow, scipy); cd FASE2 && python src/build.py; cd ../FASE1 && PHASE2_DIR=../FASE2 python src/build.py. Las tres láminas de origen están en CONCEPTOS/V015. SPRITES_V015.png y MARCHA_V015.gif muestran gráficos nativos. Los PNG de versiones anteriores son históricos.

## Historial
# 60 CENT: CONTRA TODO DIOS — V0.14 · NUEVO REPARTO / PRUEBA DE LOCOMOCIÓN
Tony C. Ware · ZX Spectrum 128K · dos cargas.

## Qué está integrado
- Reposo y cuatro fotogramas de marcha completamente nuevos para 60 CENT, Quinqui, Gorras, El Cuñao, Samantha, Sabrina, Marta y Danuta, importados de las dos láminas sin texto aprobadas. 80 fotogramas de diseño (incluidas simetrías); el segundo idle de 60 se duplica para conservar la tabla existente. No se injertan partes antiguas en las marchas.
- PNG RGBA binario, tinta de un bit, máscaras AND de un bit, filas lineales MSB primero y offsets/anclajes compatibles con V0.13. Silueta de máscara inferida del original sobre negro y borde oscuro de un píxel. Las dimensiones de las cajas son las existentes del motor: 48×48, 56×56, 64×56 y 64×64 según personaje. La escala se fija por personaje para todo el ciclo; el pie de apoyo se ancla a la fila preexistente. Las orientaciones izquierdas son simetrías de las derechas.
- IMPORTANTE: las láminas aprobadas solo incluyen reposo/marcha; las poses de ataque, daño, salto y muerte de 60 y las poses de ataque/daño de los enemigos aún son las de V0.13. La integración es jugable, pero el cambio de aspecto durante esas acciones no está resuelto. El Patinetero y ANTISYSTEM conservan sus gráficos originales. No se modifica la música, mapas, IA ni lógica de combate.
- Pruebas ejecutadas: 488 fotogramas en ambas fases, cero escrituras en VRAM visible, carga, combate, separación, muerte Sinclair, AY, Patinetero y multicarga con vidas y puntuación. Ver logs/V014. El simulador es funcional, no Fuse ni emulación de contención ULA; naturalidad de la marcha y velocidad real pendientes de comprobación en máquina/emulador.

## Jugar
- FASE1/60CENT_MULTICARGA_V0.14.tap (ambas cargas).
- FASE2/60CENT_FASE2_128K_V0.14.tap (Puerto Mal independiente).
- Spectrum 128K, 128 BASIC, LOAD "". O/P/Q/A, espacio, X, M; Kempston. Tras el beep, pulsación nueva; al completar fase 1, PLAY TAPE y fuego sin rebobinar.

## Reconstrucción
- `python importar_marchas_v014.py` desde raíz, para regenerar el reposo y las marchas de las dos láminas en CONCEPTOS/V014. Python 3, numpy, Pillow, scipy.
- `cd FASE2 && python src/build.py`, luego `cd ../FASE1 && PHASE2_DIR=../FASE2 python src/build.py`.
- `SPRITES_V014.png` y `MARCHA_V014.gif` muestran los fotogramas realmente empaquetados. Los PNG históricos de revisiones anteriores no representan necesariamente el arte vigente.
- Los directorios assets conservan los nombres internos del motor: cent, sin, blasphemy, pater, papa, mecha. Fase 1: sin=Quinqui, blasphemy=Patinetero, pater=Gorras, papa=El Cuñao. Fase 2: sin=Samantha, blasphemy=Sabrina, pater=Marta, papa=Danuta.

## Historial anterior
# 60 CENT: CONTRA TODO DIOS — V0.13 · FULL BODY & SOFT AY
Tony C. Ware · ZX Spectrum 128K · dos cargas.

- Marchas de Quinqui, Gorras y El Cuñao redibujadas como cuerpos completos a resolución nativa, con piernas, pelvis, ropa y brazos construidos juntos y conservación de la cabeza original. 4 poses únicas por sentido, 24 fotogramas. No se pegan franjas de torso sobre piernas. Se mantienen poses de reposo y combate, cajas, anclajes y lógica. El resultado estético requiere aprobación del autor. Patinetero, 60, mecha, las Pijas y los mapas no se modifican.
- AY: melodía una octava más baja, volumen de lead reducido, percusión con caja/charles de ruido atenuados y bombo grave. Se elimina el antiguo registro agudo de la melodía y se modifica la percusión de todos los temas y jingles; se conservan las composiciones de 61,44 s y el sistema compacto. No se puede identificar de forma inequívoca el timbre oído por el autor sin grabación de Fuse: pendiente de escucha real. Los efectos de juego no se alteran. Los temas 3–5 son recursos para futuras fases.
- Pruebas: 488 fotogramas frente al compositor de referencia, cero escrituras en VRAM visible; registros AY de 768 filas por fase y 32 por jingle coinciden con la partitura; carga SCR, muerte Sinclair, ANTISYSTEM, Patinetero y transición de cinta preservando vidas y puntuación superadas en simulador funcional. No es una prueba en Fuse ni certificación estética. Ver logs/.
- Jugar: FASE1/60CENT_MULTICARGA_V0.13.tap y FASE2/60CENT_FASE2_128K_V0.13.tap. Mismos controles y carga Spectrum 128K.
- Reconstruir: `cd FASE2 && python src/build.py`, luego `cd ../FASE1 && PHASE2_DIR=../FASE2 python src/build.py`. `python exportar_bso.py` desde raíz genera WAV/BIN. `redibujar_marcha_v013.py` reconstruye los 3 ciclos. Las capturas/hojas históricas se conservan como referencia; MARCHA_V013 es la vigente para fase 1.

## Historial
# 60 CENT: CONTRA TODO DIOS — V0.12 · WALK BODY FIX
Corrección puntual de la V0.11. Se conservan las marchas aprobadas del resto del reparto, 60, el mecha, la IA, el patinete, la música, los mapas y las dos cargas.

- Quinqui y El Cuñao: cuatro pasos por dirección, 16 fotogramas retocados. Se recupera el cuerpo superior de los originales V0.10 hasta y=32 y y=46 respectivamente, incluidos cintura, barriga y brazos; se reconstruyen las piernas por debajo. Máscaras y simetrías verificadas. No se escala el sprite entero. Estética pendiente de aprobación en Fuse.
- Fase 2 independiente idéntica byte a byte a V0.11. Fase 1 recompilada; 244 fotogramas comparados con compositor de referencia, cero escrituras en VRAM visible. Pruebas de carga, multicarga, patinete, sonido y combate superadas en simulador funcional; no se ha probado Fuse.
- Jugar: FASE1/60CENT_MULTICARGA_V0.12.tap; FASE2/60CENT_FASE2_128K_V0.12.tap. Mismos controles y procedimiento de carga anteriores.
- Reconstrucción: cd FASE2; python src/build.py; cd ../FASE1; PHASE2_DIR=../FASE2 python src/build.py. Los recursos finales ya están incluidos. `python fix_marcha_v012.py ORIGINALES_V010` reproduce únicamente el retoque. Comparativa y GIF en el proyecto.
- Norma: preservar silueta y anatomía originales antes de modificar la locomoción; no cortar a altura arbitraria. Ver PRUEBAS_V0.12.txt.

## Historial anterior

# 60 CENT: CONTRA TODO DIOS — V0.11 · WALK & BEATS
Tony C. Ware · ZX Spectrum 128K · alfa de desarrollo · dos cargas

## Jugar
- `FASE1/60CENT_MULTICARGA_V0.11.tap`: EL BARRIO + PUERTO MAL.
- `FASE2/60CENT_FASE2_128K_V0.11.tap`: fase 2 independiente.
- Spectrum 128K en Fuse, 128 BASIC, LOAD "". Tras el beep, pulsación nueva; título PRESS FIRE. Tras EL CUÑAO, seguir cinta y pulsar fuego en PLAY TAPE; no rebobinar. Se conservan vidas y puntuación.
- O/P/Q/A movimiento, ESPACIO ataque, X salto, M ANTISYSTEM; Kempston movimiento y fuego.

## Cambios V0.11
- Marcha reconstruida a resolución nativa de Quinqui, Gorras, El Cuñao, Samantha, Sabrina, Marta y Danuta: cuatro poses de apoyo/paso alternos, pie elevado distinto, sombreado de pierna próxima/lejana, zapatos proporcionados, bolsas dibujadas completas y simetrías D/I. 56 fotogramas de marcha retocados. El ritmo de marcha enemigo avanza cada dos actualizaciones de movimiento, en vez de cuatro; reposo reinicia el ciclo. Los sprites de reposo, ataque y daño de los siete caminantes se conservan. Se conserva el cuerpo superior de las poses originales. Pendiente aprobación visual en Fuse; no se presupone que una comprobación binaria certifique naturalidad anatómica.
- Patinetero: dos poses montadas únicas en 48×56, 4 imágenes incluyendo simetrías; las antiguas entradas de tabla se mantienen como alias para no romper índices de pose. Sin puñetazos ni windup. Se mueve 8 px por actualización, contacto causa daño, se esquiva con salto/profundidad; en los márgenes seguros del compositor (centro x=24 o 228) se oculta 14 actualizaciones, después gira y ajusta la profundidad al jugador. La entrada/salida es por margen seguro, no clipping real fuera de pantalla. Se puede golpear mientras está visible, no durante su pausa oculta. Motor AY breve al regresar. No interviene en la separación de peatones. Muerte Sinclair normal.
- Nueva BSO original, formato compacto residente con diccionarios de tonos, percusión y secuencias de compases: temas de 24 compases y 768 filas de 4 ticks a 50 Hz (61,44 s por vuelta, ~93,75 BPM), 8 compases diferentes en cada arreglo, melodía, bajo y percusión con envolventes. Jingles título, game over y fase superada de 2,56 s con final silencioso. Temas 1 y 2 integrados; temas 3–5 preparados. No se copia melodía de ningún tema comercial. El canal C sigue compartido con efectos; A/B permanecen activos. WAVs aproximados del mismo flujo de registros, no audio grabado en Spectrum.
- Los bancos musicales compactos ocupan aproximadamente 1,9 KiB fijos por carga; no se cambia de banco desde el reproductor. `music11.py` contiene composiciones y formato; `build.py` emite el decodificador Z80. `exportar_bso.py` exporta los registros AY expandidos y WAV.
- 60, mecha, escenarios, título gráfico resultante y pantalla de carga se mantienen (los bancos de imágenes cent/mecha/street se comprobaron idénticos a V0.10). Doble búfer, separación, HUD, aviso ANTISYSTEM y multicarga conservados. Se conservan las cuatro plazas de enemigos.
- Pruebas: 488 fotogramas frente al compositor de referencia con cero escrituras en VRAM visible, 768 filas por tema verificadas en la rutina Z80, jingles, paso motorizado (colisión, esquiva, retorno, muerte), carga, controles, láser, y cambio de cinta. Pruebas de transición usan estados forzados. No se ha ejecutado Fuse ni medido contención ULA; velocidad real, estética y sonido requieren comprobación del autor.
- `MARCHA_V011.png` y `MARCHA_V011.gif` en cada fase; `PRUEBAS_V0.11.txt` incluye los registros de pruebas y benchmark. `RESERVA_FASE3` queda intacta; sus marchas se revisarán antes de integrar esa fase.

## Reconstrucción V0.11
Python 3, numpy, Pillow; scipy para herramientas antiguas. Los recursos finales están incluidos. No ejecutar herramientas de retoque de nuevo sobre imágenes ya corregidas. Ejecutar:
```
cd FASE2
python src/build.py
cd ../FASE1
PHASE2_DIR=../FASE2 python src/build.py
python src/test_multicarga.py
python src/test_scooter11.py
```
En ambos: `python src/test_music11.py`, `test_z80.py`, `test_shadow.py`, `test_stages.py`, `test_loading.py`, `test_sinclair.py`, `test_arcade08.py`, `bench_render.py`. Desde la raíz, `python exportar_bso.py` regenera WAV/BIN. `retoque_marcha_v011.py` documenta el retoque de una sola pasada sobre V0.10. Fuentes definitivas en cada `src/`.

## Historial previo (V0.10 y anteriores)

# 60 CENT: CONTRA TODO DIOS — V0.10 HERO PASS
Tony C. Ware · ZX Spectrum 128K · alfa de desarrollo · dos cargas

## Jugar
- `FASE1/60CENT_MULTICARGA_V0.10.tap`: cinta completa, EL BARRIO y PUERTO MAL.
- `FASE2/60CENT_FASE2_128K_V0.10.tap`: segunda fase independiente.
- Fuse: máquina Spectrum 128K, 128 BASIC, LOAD "". Pantalla de carga original, beep y pulsación nueva; título PRESS FIRE. Tras EL CUÑAO, continuar la cinta y pulsar fuego en PLAY TAPE; no rebobinar. Se conservan vidas y puntuación.
- O/P/Q/A movimiento, ESPACIO ataque, X salto, M ANTISYSTEM. Kempston para movimiento y fuego.

## Cambios V0.10 — HERO PASS
- 26 poses de 60 Cent (52 fotogramas D/I) revisadas en ambas cargas. Expansión central selectiva y remuestreo de píxel más próximo, sin interpolación gris. Reposo: caja útil 24×37 → 30×42; tinta blanca 242 → 351 px. Misma caja de 48×48, anclaje y secuencia de marcha. Las posturas aéreas conservan el punto inferior original. Las posturas de caída mantienen el apoyo en el suelo. No se modifican las cajas lógicas ni los controles.
- PNG, máscaras y binarios coherentes; ambos bancos de 60 idénticos. Enemigos, mecha, mapas, pantalla de carga y música conservados byte a byte. El título se recompone con el protagonista revisado.
- Para acomodar el banco gráfico ampliado: compresión mixta de literales y repeticiones del título, mapa compacto sin pérdida también en Puerto Mal y ampliación del almacenamiento fijo hasta B600 (búfer temporal B600–B90A; reutilización temporal del espacio del stub durante combate, stub instalado únicamente tras terminar la fase). No cambia el compositor durante combate.
- 488 fotogramas comprobados en el simulador funcional, cero escrituras en VRAM visible durante combate. Pruebas de carga, título, muertes, separación, ANTISYSTEM y multicarga superadas. Coste nominal medio fase 1: 202978 / 210683 / 218777 / 101328 T-states activos, aproximadamente +1.8 a +3.9% respecto a V0.9. No mide la velocidad real en Fuse ni la contención ULA. Pendiente aprobación estética y prueba física.
- `retocar_hero_v010.py` documenta el retoque sobre la V0.9; no volver a ejecutarlo sobre las imágenes finales. Comparativa en `COMPARATIVA_HERO.png`.

## Cambios V0.9 — DOUBLE CONTRAST (histórico)
- 64 fotogramas de los cuatro enemigos de El Barrio (32 poses en ambas direcciones): contorno negro opaco lateral de 1 px, refuerzo selectivo de trazos blancos, especialmente Quinqui. Conservados tamaño, anclaje, detalle negro original y simetría. No se rellenan por completo los huecos anatómicos.
- Fachadas bajas (y=72–127) atenuadas mediante trama monocroma fija; 15.128 → 8.368 píxeles de tinta en el mapa completo de cuatro tramos (−44,7 %). Rótulos, colores superiores y geometría conservados. No implica una duplicación fotométrica literal del contraste.
- Mapa de fase 1 empaquetado con índices de 9 bits y filas repetidas deduplicadas: 6.144 → 2.304 bytes, más tabla de direcciones en código. Decodificación solo al preparar cada tramo. Doble búfer, IA, sonido y jugabilidad de V0.8 conservados.
- Puerto Mal: TAP independiente idéntico byte a byte a V0.8. 60 Cent y ANTISYSTEM conservan sus gráficos. No se ha modificado la reserva de fases posteriores.
- Resultados V0.9: 244 fotogramas en los cuatro tramos de fase 1, comparación exacta contra compositor de referencia, cero escrituras en VRAM visible. Multicarga, vida/puntuación, separación, muertes, carga SCR y láser verificados. Coste nominal medio por tramo: 199134 / 206839 / 214933 / 97484 T-states activos (aprox. +1–2 % respecto a V0.8). No es medición de FPS en Fuse. Pendiente aprobación visual y prueba real.

## Cambios V0.8 (histórico)
- Corrección de recortes del Quinqui (línea aislada del cuarto fotograma contando reposo) y El Cuñao (fragmento de pie de fotograma contiguo). Simetrías, PNG y máscaras AND recompilados.
- Poses de daño normalizadas cuando su altura era inferior al 91% de la pose de reposo; Marta corregida. Conservar postura de impacto, no reducir al personaje completo. No se garantiza igualdad exacta de altura cuando la postura se inclina o el ancho limita el escalado.
- Separación entre pares de enemigos vivos (zona de proximidad de 40 px horizontal y 22 px vertical): preservar la posición del más próximo en X a 60, desplazar al más alejado. La IA de ataque se conserva. Cuatro enemigos activos máximo, refuerzos continuos.
- Muerte Sinclair: congelar la última pose, deshabilitar golpes y HP, tres ciclos de visibilidad de dos actualizaciones, separados por dos actualizaciones ocultas, desaparición y último sonido de caída. Sonido de muerte por pulsos y ruido final descendente; los efectos simultáneos comparten canal C y pueden solaparse o sustituirse. Solo 60 usa pose tumbada.
- CENT BLOCK: nueva fuente pixelada 8x8, ASCII 32–95, para título, HUD y mensajes. Los rótulos preexistentes mantienen su lettering y Ñ/Ó. El título ahora usa el banco de fuente propio; el SCR de carga aportado por el autor no se modifica.
- Color mediante atributos del Spectrum en los ocho primeros renglones de celdas (64 px), sin colorear el área de combate. HUD amarillo/cian, barra verde, carteles del Barrio y KE PACHA resaltados. ANTI SYSTEM MODE en rojo brillante con FLASH mientras dura la transformación. La indicación usa FLASH de hardware, no el parpadeo del renderizador.
- Temas originales AY: IN DA HOOD y PUERTO MAL, reproducción a 50 Hz (registros de música renovados cada 4 interrupciones). Jingles de título, game over y fase superada, y efectos de puñetazo, patada, golpe recibido, muerte, salto, láser, transformación y ataque. Los temas de las fases 3–5 están preparados en BSO_AY como recursos, aún no en la cinta. WAVs son aproximaciones offline, no grabaciones de Fuse.
- Conservados doble búfer y carga 128K; no se ha reducido la cantidad de enemigos. Los mapas siguen siendo pantallas fijas por tramos, no scroll suave.

## Reconstrucción
Python 3 + numpy + Pillow; scipy para herramientas de retoque de imágenes. Los recursos finales están incluidos. No ejecutar los conversores históricos para reconstruir: sobreescribirían retoques manuales. Las fuentes finales están en FASE1/src y FASE2/src.
```
cd FASE2
python src/build.py
cd ../FASE1
PHASE2_DIR=../FASE2 python src/build.py
python src/test_multicarga.py
```
En ambos: test_z80.py, test_shadow.py, test_stages.py, test_loading.py, test_sinclair.py, test_arcade08.py (dentro de src). `python exportar_bso.py` desde raíz regenera BIN y WAV. `convertir_repartos.py`, `retocar_v08.py` y `patch_v08.py` documentan el pipeline de versiones previas, no pasos de reconstrucción; no son idempotentes. `retocar_contraste_v09.py` documenta el retoque aplicado sobre recursos V0.8, no debe repetirse sobre V0.9. Alias internos sin/blasphemy/pater/papa son IDs de los cuatro enemigos, no el reparto de la tercera fase. RESERVA_FASE3 conserva la orden satánica.

## Verificación y límites de V0.8 (histórico)
488 fotogramas de combate con comparación de píxeles, atributos, bancos intactos, cero escrituras en VRAM visible durante combate. 90 actualizaciones de separación por fase, dos plazas de ataque activas en cada escenario de prueba. Muerte y efectos verificados por estados de Z80. Multicarga funcional con ROM simulada, preservando puntuación y vidas. Banco de pruebas nominal de CPU (FASE1, media T-states activos en 10 actualizaciones por tramo): V0.7 194333 / 204706 / 212881 / 96212; V0.8 195245 / 203206 / 211975 / 96616. Variación menor del 1% en las muestras; no mide contención ULA ni FPS reales. Las pruebas fuerzan ciertos estados de derrota/transición, no equivalen a completar ambas fases con controles. Falta prueba en Fuse y hardware, escucha de AY real y aprobación estética de los recortes y equilibrio de separación. Fases 3–5 no jugables aún. No se han tocado repositorios remotos.

## V0.22
Ver V0.22_CAMBIOS.md y COMPILAR_V022.sh. Cuatro fases jugables.

## V0.23
Ver V0.23_CAMBIOS.md y COMPILAR_V023.sh.
