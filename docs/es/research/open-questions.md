# Preguntas abiertas

El backlog de investigación detrás de [ROADMAP.md](../../../ROADMAP.es.md). Cada pregunta indica por
qué importa, qué se sabe hoy y qué evidencia la resolvería. Nada aquí es un compromiso de implementar
un escritor o conversor.

## Q-01 — ¿Qué etiquetas existen en todos los archivos `.pat`, y qué omite `PatReader`?

- **Por qué importa:** el lector estructural refleja el escaneo de bytes con resincronización de
  `PatReader.cpp`. Las etiquetas desconocidas se omiten buscando la siguiente etiqueta conocida, lo que
  puede ocultar campos o secciones enteras. Un censo completo de etiquetas nos dice cuánto del formato
  se entiende realmente.
- **Conocido (0.4.0):** las **591/591** entradas `.pat` instaladas (1,689,309,167 bytes) se analizan
  con cero problemas: 78,422 patrones, 675,695 sprites, 93,938 partes y 911 atlas (911 cabeceras DDS
  válidas; 480 directos, 431 RLE, los 431 flujos RLE completos). Tres archivos contienen 12 patrones
  `P_ST` sin nombre y sin `PANA`; nuestro analizador continúa estructuralmente de forma intencionada
  mientras `PatReader` detiene su recorrido de patrones. `PRAS` aparece 1,772 veces en 4 archivos;
  `PPTE` está presente en todas las partes y `PGTE` en todos los atlas (E-011).
- **Sigue abierto:** no se enumeraron ni contaron en todos los archivos las etiquetas desconocidas
  omitidas por resincronización; la gramática completa, el significado de `PRAS`, la semántica de los
  tamaños de referencia `PPTE`/`PGTE` y los 8 grupos atípicos deduplicados de la relación de tamaños
  `PPSS` siguen siendo **UNKNOWN**.
- **Cómo resolver:** instrumentar el recorrido de etiquetas para contar cada etiqueta reconocida y
  omitida por contexto en los 591 archivos (solo recuentos agregados) y luego inspeccionar archivos
  representativos con bytes omitidos.
- **Criterio de salida:** informe de censo con cada etiqueta documentada o enumerada como desconocida
  con recuentos.

## Q-02 — ¿Qué significan los campos de sprite y part en runtime?

- **Por qué importa:** las posiciones de los campos están confirmadas en la fuente (`PRXY`, `PRZM`,
  `PRCL`, `PRPR`, `PRAL`, `PRA3`, `PRFL`, `PRRV`, `PRSP`, `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`,
  `PPTE`, `PPPP`, `PPJP`), pero sus efectos (unidades de coordenada, semántica de zoom/rotación, modos
  de blend, prioridad, orden de dibujado, pivot) no están verificados. Escribir un `.pat` válido exige
  esto.
- **Conocido:** `PatReader` lee y expone esos campos; `PRA3` lee floats en +8/+12/+16; `PRAL` es un
  solo byte; las parts tienen UV, pivot, tamaño e ID de atlas. 0.4.0 añade `PRAS` (dos i32) y tamaños
  de referencia u16 bajos de `PPTE`/`PGTE`; la relación `PPSS`
  `size == (PPUV * reference_size) // 256` se cumple en el 99.976% de las partes (E-011). No se conoce
  ninguno de los significados en runtime.
- **Cómo resolver:** experimentos controlados (cambiar un campo en una copia de un `.pat` cargado por
  el juego mediante la sustitución de archivos de UNI2-IM) con capturas o logs, o contrastar con otra
  documentación del motor French-Bread cuando las licencias lo permitan. Los experimentos de runtime
  dentro del juego siguen fuera de alcance para el kit de solo lectura de este repositorio (las
  ejecuciones de Python de Windows bajo Wine están cubiertas en E-008, pero no se ejecutó ningún
  comportamiento dentro del juego).
- **Criterio de salida:** semántica documentada con evidencia experimental por campo, o estado UNKNOWN
  explícito.

## Q-03 — ¿Por qué las parts referencian IDs de atlas sin bloque `PGST` en el mismo archivo?

- **Conocido (0.4.0):** existen 88,082 referencias `PPTP` no nulas en los 591 archivos; 64,891
  (73.67%) apuntan a un ID de atlas no embebido en el mismo archivo. 543 archivos tienen al menos una
  de esas referencias y 44 resuelven todas las referencias internamente; se observaron 121 IDs de
  atlas ausentes distintos y 20 IDs presentes distintos. Los tres archivos de muestra iniciales
  mostraron el mismo patrón (9/12/8 parts).
- **Hipótesis (sin verificar):** IDs de atlas compartidos/globales resueltos en otro lugar por el
  motor.
- **Cómo resolver:** correlacionar los IDs ausentes con IDs de atlas definidos en otros archivos
  `.pat` e inspeccionar rutas de código del motor/UNI2-IM que cargan atlas compartidos.
- **Criterio de salida:** explicado o registrado como observación abierta.

## Q-04 — ¿Puede reconstruirse un `.pat` y ser aceptado por el juego?

- **Por qué importa:** es la pregunta central de reconstrucción para sprites y arte de pantalla.
- **Conocido:** podemos analizar, decodificar RLE y extraer DDS para el subconjunto verificado, y el
  censo estructural cubre los 591 archivos instalados. No tenemos codificador RLE, escritor ni prueba
  de runtime.
- **Requisitos previos:** Q-01, Q-02, Q-03, más un codificador RLE verificado contra flujos reales, más
  una prueba de ida y vuelta idéntica en bytes sobre una muestra de archivos reales, más una prueba de
  aceptación en runtime.
- **Estado:** **no iniciado; condicionado.** No se afirma ninguna reconstrucción.

## Q-05 — ¿Cuál es el diseño binario de `.pal`?

- **Por qué importa:** existen 114 entradas `.pal`; UNI2-IM tiene funciones de paleta, y su wiki dice
  que `.pal` es el formato del juego que escribe Hantei-kun.
- **Conocido (0.4.0):** los 114 archivos `.pal` miden 133,136 B con cabecera `(65535,1,0,130)`,
  130 bloques de 1,024 B, 256 entradas de 4 bytes por bloque con alfa 255 en todas las entradas, y 29
  grupos SHA-256 únicos. El diseño común de la cola (bloques 0, 1–39, 0) se cumple en 106/114
  archivos; las 8 excepciones son los archivos `chr008` (67 bloques únicos) y `chr010` (79). El RGB
  del bloque 0 coincide con el RGB `PLTE` de los 30 PNG `BasePals` instalados (solo correlación). Se
  auditaron `BasePals.cpp` y `PngPalette.cpp` de UNI2-IM; `src/Palette/PaletteFile.cpp` es el formato
  `.pal` propio de UNI2-IM y no el formato del juego (E-014).
- **Sigue abierto:** el mapeo de slot/disfraz en runtime, qué significan los bloques no nulos, el
  protocolo de compartición de paletas y si se aceptan archivos `.pal` modificados. Hantei-kun no se
  inspeccionó.
- **Cómo resolver:** experimentos controlados en runtime y análisis de fuente/xref; no inferir el
  formato a partir de assets PNG.
- **Criterio de salida:** diseño verificado o UNKNOWN con observaciones documentadas.

## Q-06 — ¿Qué es `.ha6`?

- **Por qué importa:** 143 entradas, muchas bajo `data\chrNNN\...`; la wiki de UNI2-IM usa
  `data\chr002\chr002.ha6` como ejemplo de archivo del juego reemplazado.
- **Conocido (0.4.0):** los 143 archivos (18,944,168 B) comparten un prefijo exacto de 49 bytes: ASCII
  `Hantei6DataFile` + 17 bytes NUL, `_STR` + u32 LE 1000, `PSTR` + u32 0, luego el byte `P`. Los
  escaneos de bytes sin procesar encuentran `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`,
  `AFGX`, `FEND`, `AFED`, `ASED` en los 143, y otras etiquetas en subconjuntos (`AFOF` 142,
  `ASSM`/`AFF1` 116, etc.). `CgImage.cpp:380-459` de UNI2-IM escanea bytes de `edit_chrNNN.ha6`
  buscando `PSTR`, `AFGX` y `AFOF`; otros archivos de parche referencian rutas `.ha6` (E-019).
- **Sigue abierto:** la gramática completa, los significados de los campos, si es un
  contenedor/script/tabla y el comportamiento en runtime.
- **Criterio de salida:** contenedor/formato documentado o UNKNOWN explícito.

## Q-07 — ¿Es correcta la descripción del modelo de escenario `fbxex` en la wiki de UNI2-IM?

- **Por qué importa:** `wiki/Stage-models.md` ofrece un diseño detallado del contenedor y afirma
  reconstrucciones byte a byte de los escenarios instalados.
- **Conocido (0.4.0):** 29 directorios de escenario (`bg001`–`bg028`, `bg090`) contienen `bg.fbx.bin`
  y `bg.fbx.json`. Los 29 binarios se analizan con magic `fbxex\0\0\0` + 8 bytes a cero + 4 bloques
  sin bytes finales; los recuentos/orden/nombres de textura/tipos de nodo/blend/alfa/fotogramas de
  anime coinciden con el JSON en 29/29 (los valores float de material coinciden salvo el redondeo
  decimal del JSON en 6 escenarios). Los totales incluyen 691 texturas, 5,516 materiales, 6,634
  nodos, 1,425,937 fotogramas de anime, 5,325 mallas y 2,562,679 vértices. Las siete entradas `.fbx`
  son FBX ASCII (`; FBX 6.0`/`7.0`), no Kaydara binario. Los directorios de escenario también
  contienen 735 `.dds` (DXT1/5/3) y 81 archivos `.img` en 27 directorios, mientras que `bg027` y
  `bg028` no tienen `.img`; `bg\bg65535` tiene tres `.img` y ningún `bg.fbx.bin` (E-017, E-018).
- **Sigue abierto:** el comportamiento de conversión/runtime, los "28 escenarios instalados" de la
  wiki frente a los 29 directorios observados y la aceptación de reconstrucción byte a byte.
- **Criterio de salida:** descripción de la wiki verificada (CONFIRMED) o corregida con evidencia.

## Q-08 — ¿Cómo funciona la sustitución de audio en UNI2-IM, y cuáles son los contenedores de audio?

- **Por qué importa:** 11,907 entradas `.wav`; la wiki de UNI2-IM describe packs de voz/sonido y
  sustitución por Ogg Vorbis con conversión de WAV/MP3.
- **Conocido (0.4.0):** los 11,907 archivos `.wav` son RIFF/WAVE PCM tag 1, 48 kHz, 16 bits, mono
  11,891 / estéreo 16, con 0 errores de análisis y duración total 48,304.453 s. Las 28 listas SE de
  personaje y la lista SE normal contienen 10,201 líneas y 5,794 atributos `file=`; `Bgm\bgm.txt` tiene
  52 claves `File`/`IsLoop`/`LoopPos`, 1 clave `Volume` y 16 líneas de comentario (contenido no
  reproducido). Se auditaron `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` y
  `ModFiles.cpp` de UNI2-IM (E-013, E-020).
- **Sigue abierto:** las reglas exactas de sustitución/conversión/caché en runtime, los metadatos de
  bucle, el comportamiento de mezcla y decodificación; no existe analizador/herramientas de audio.
- **Criterio de salida:** hechos de contenedor y reglas de sustitución verificados con pruebas de
  runtime controladas; una página de formato solo si se entiende un contenedor.

## Q-09 — ¿Cuáles son los formatos de archivo de replay y de replay compacto?

- **Por qué importa:** UNI2-IM expone `uni2.replay.*`, incluidas `is_compact`, `pack_compact`,
  `unpack_compact`, `inspect_compact` (`LuaBindingsCore.cpp:1448-1462`). Los replays son un objetivo
  común de modding.
- **Conocido (0.4.0):** relevamiento solo agregado de 918 archivos `.rep` bajo `UNI2-IM/Replays`:
  envoltorio `UNI2IMRP` v3, tamaño de registro 31,368, bloque de nombre de 128 bytes, deflate OK
  918/918, versiones internas 101/100/0, magic de payload `MBTLReplayFile\0\0`, locked 0, winner 0/1.
  Fuente leída en `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp` y `ReplayArchive.cpp`
  (E-015). Las muestras pueden contener identificadores de jugadores y no se almacenaron ni se
  enviaron al repositorio.
- **Cómo resolver:** análisis estructural guiado por la fuente solo con redacción/agregación, más
  pruebas de runtime controladas; nunca hacer commit de muestras de replay ni identificadores.
- **Criterio de salida:** diseño verificado documentado con salvaguardas de PII, o UNKNOWN explícito.

## Q-10 — ¿Qué son las hojas PNG `BasePals` y cómo se relacionan con las paletas?

- **Por qué importa:** `BasePals.cpp:16-19,87-106` carga `BasePals\<name>.png` con conjuntos y
  revisiones (hasta 128 personajes × 4 conjuntos × 4 revisiones).
- **Conocido (0.4.0):** los 30 PNG instalados (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`) son
  imágenes indexadas de 8 bits de 1,500×1,300 con un `PLTE` de 768 bytes, `tRNS` de 1 byte `00`, 256
  índices distintos y sin errores de CRC. Su RGB `PLTE` coincide con el bloque 0 de `.pal` en los 30
  archivos (solo correlación observada). El `Write` de `PngPalette.cpp` de UNI2-IM no tiene
  llamadores; `Read` y `Recolour` tienen llamadores en `PaletteWindow.cpp` (E-014).
- **Sigue abierto:** la semántica del diseño de la hoja (muestras frente a miniaturas), cómo las
  renderiza el juego o UNI2-IM y el comportamiento de las paletas en runtime.
- **Cómo resolver:** lectura de la fuente de consumidores del editor/miniaturas de paletas y pruebas
  de runtime controladas sin hacer commit de assets.

## Q-11 — ¿Qué versiones del juego/UNI2-IM cambian los hechos verificados?

- **Por qué importa:** el juego se actualiza; la API y los módulos de UNI2-IM cambian. El commit y el
  build ID fijados acotan la reverificación.
- **Cómo resolver:** cuando se observe una nueva build, volver a ejecutar `archive scan`, recomprobar
  el stamp PE contra `info.h` y comparar `AddonApi.h`, `FeatureCatalog.cpp`, parsers de manifiesto y
  tablas de registro Lua de UNI2-IM con el commit fijado.

## Q-12 — ¿Tienen significado los dwords de cabecera/carpeta/entrada del índice de archivo?

- **Conocido (0.4.0):** el dword de cabecera en +8 es igual tanto al tamaño del archivo referenciado
  como a la suma de los tamaños de entrada (27/27); el dword de carpeta en +4 es igual al recuento
  acumulado de entradas antes de esa carpeta (1,126/1,126); el dword de carpeta en +8 sigue una
  recurrencia de desplazamiento acumulado (`u2[i] = (u2[i-1] + start_offset_i) mod 2^32`,
  1,126/1,126); las carpetas son contiguas desde el desplazamiento 0 del archivo. La entrada `field0`
  (siempre 0) y `field4` (a menudo un tamaño de superficie DDS) siguen sin interpretarse (E-010).
- **Cómo resolver:** correlación estadística de `field4` de las entradas con tipos de payload y
  lectura de la fuente de otros lectores. Hasta entonces, registrar la semántica como UNKNOWN.

## Q-13 — ¿Qué significa en la práctica la búsqueda de carpeta `EndsWithNoCase` del archivo?

- **Conocido:** `GameArchive.cpp:202-211,227-249` empareja carpetas primero de forma exacta, luego por
  sufijo (`EndsWithNoCase`), y nombres sin distinguir mayúsculas/minúsculas. Nuestro
  `ArchiveIndex.find` refleja esto. E-010 encontró 210 grupos de colisión de sufijo (tamaños de grupo
  2, 9, 10, 18 y 29 carpetas; el grupo de 29 carpetas se repite en los árboles de idioma) y 1,239
  nombres de archivo duplicados entre carpetas.
- **Pregunta:** si la coincidencia por sufijo es intencional para alias de rutas virtuales o una
  comodidad de implementación, y si puede devolver la carpeta equivocada cuando los nombres coinciden.
- **Cómo resolver:** lectura de la fuente de los llamadores y pruebas de resolución de rutas en
  runtime. Nuestro `extract_virtual_path` elige el primer índice válido en orden de nombre de índice
  ordenado y lo documenta; no afirma coincidir con el orden global de carpetas de UNI2-IM.

## Q-14 — ¿Qué significan los bytes `NVT3` de los DDS sueltos y el dword 72?

- **Conocido (0.4.0):** los bytes 68–71 son ASCII `NVT3` en 2,070 de los 2,809 archivos DDS sueltos;
  el dword en 72 es 0 en 1,540 y 1 en 530 archivos. `DdsImage.cpp` de UNI2-IM nunca lee ninguno de
  los dos campos y su escritor emite 44 bytes reservados a cero. Las 2,809 longitudes de payload
  coinciden con la superficie base o la cadena de mips (E-016).
- **Cómo resolver:** código del motor/xref o experimentos controlados de carga de texturas; la
  ausencia del token en el escaneo de cadenas de `uni2.exe` no es prueba.

## Q-15 — ¿Qué son los campos de tamaño de `.img` y la semántica de píxeles?

- **Conocido (0.4.0):** las 84 entradas `.img` comparten cinco i32 LE `(0,7,2,dword3,dword4)` y
  longitud de payload `20 + dword3*dword4*4`; `StageArchive.cpp` valida solo los primeros 8 bytes como
  magic (E-018). La mayoría de los archivos tienen `dword3=4096` y `dword4` 1 o 2; `bg\bg65535` tiene
  variantes pequeñas `(1,1)`/`(1,2)`.
- **Cómo resolver:** lectura del motor/xref o pruebas controladas de escenario; el formato de píxel y
  el significado de los dos campos de tamaño son UNKNOWN.
