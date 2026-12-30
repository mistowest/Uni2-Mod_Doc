# Preguntas abiertas

El backlog de investigación detrás de [ROADMAP.md](../../../ROADMAP.es.md). Cada pregunta indica por
qué importa, qué se sabe hoy y qué evidencia la resolvería. Nada aquí es un compromiso de implementar
un escritor o conversor.

## Q-01 — ¿Qué etiquetas existen en todos los archivos `.pat`, y qué omite `PatReader`?

- **Por qué importa:** el lector estructural refleja el escaneo de bytes con resincronización de
  `PatReader.cpp`. Las etiquetas desconocidas se omiten buscando la siguiente etiqueta conocida, lo que
  puede ocultar campos o secciones enteras. Un censo completo de etiquetas nos dice cuánto del formato
  se entiende realmente.
- **Conocido:** existen 591 entradas `.pat` en los archivos instalados; 3 se examinaron en profundidad
  (`sys_combo00.pat`, `round_d00.pat`, `round_tutorial00.pat`). Las tres se analizan sin problemas con
  el subconjunto de etiquetas de `PatReader`.
- **Cómo resolver:** escaneo de solo lectura de cada entrada `.pat` (extraída a un directorio temporal
  una a la vez), agregando frecuencias de etiquetas, saltos de resincronización, recuentos de
  problemas, formatos de atlas y modos de almacenamiento. Publica solo recuentos agregados. Luego,
  inspecciona archivos representativos con etiquetas desconocidas.
- **Criterio de salida:** informe de censo en el registro de evidencia; cada etiqueta documentada o
  enumerada como desconocida con recuentos.

## Q-02 — ¿Qué significan los campos de sprite y part en runtime?

- **Por qué importa:** las posiciones de los campos están confirmadas en la fuente (`PRXY`, `PRZM`,
  `PRCL`, `PRPR`, `PRAL`, `PRA3`, `PRFL`, `PRRV`, `PRSP`, `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`,
  `PPTE`, `PPPP`, `PPJP`), pero sus efectos (unidades de coordenada, semántica de zoom/rotación, modos
  de blend, prioridad, orden de dibujado, pivot) no están verificados. Escribir un `.pat` válido exige
  esto.
- **Conocido:** `PatReader` lee y expone esos campos; `PRA3` lee floats en +8/+12/+16; `PRAL` es un
  solo byte; las parts tienen UV, pivot, tamaño e ID de atlas.
- **Cómo resolver:** experimentos controlados (cambiar un campo en una copia de un `.pat` cargado por
  el juego mediante la sustitución de archivos de UNI2-IM) con capturas o logs, o contrastar con otra
  documentación del motor French-Bread cuando las licencias lo permitan. Los experimentos de runtime
  dentro del juego siguen fuera de alcance para el kit de solo lectura de este repositorio (las
  ejecuciones de Python de Windows bajo Wine están cubiertas en E-008, pero no se ejecutó ningún
  comportamiento dentro del juego).
- **Criterio de salida:** semántica documentada con evidencia experimental por campo, o estado UNKNOWN
  explícito.

## Q-03 — ¿Por qué las parts referencian IDs de atlas sin bloque `PGST` en el mismo archivo?

- **Conocido:** 9/12/8 parts en los tres archivos muestreados referencian IDs de atlas no definidos en
  ese archivo (por ejemplo IDs 1, 16, 46–49, 198). Ningún nombre de pattern duplicado; todos los
  sprites referencian parts existentes.
- **Hipótesis (sin verificar):** IDs de atlas compartidos/globales resueltos en otro lugar por el
  motor.
- **Cómo resolver:** censo de rangos de IDs de atlas en todos los archivos `.pat` y correlación con IDs
  de atlas presentes en otros archivos o en código del juego/parches de UNI2-IM.
- **Criterio de salida:** explicado o registrado como observación abierta.

## Q-04 — ¿Puede reconstruirse un `.pat` y ser aceptado por el juego?

- **Por qué importa:** es la pregunta central de reconstrucción para sprites y arte de pantalla.
- **Conocido:** podemos analizar, decodificar RLE y extraer DDS para el subconjunto verificado. No
  tenemos codificador RLE, escritor ni prueba de runtime.
- **Requisitos previos:** Q-01, Q-02, Q-03, más un codificador RLE verificado contra flujos reales, más
  una prueba de ida y vuelta idéntica en bytes sobre una muestra de archivos reales, más una prueba de
  aceptación en runtime.
- **Estado:** **no iniciado; condicionado.** No se afirma ninguna reconstrucción.

## Q-05 — ¿Cuál es el diseño binario de `.pal`?

- **Por qué importa:** existen 114 entradas `.pal`; UNI2-IM tiene funciones de paleta, y su wiki dice
  que `.pal` es el formato del juego que escribe Hantei-kun.
- **Conocido:** `.pal` existe en los archivos; UNI2-IM también usa hojas PNG `BasePals` (`chrNNN.png`,
  variantes) para su editor/miniaturas de paletas, que son algo distinto de los archivos `.pal`.
- **Cómo resolver:** inspeccionar archivos `.pal` reales en modo de solo lectura (tamaños, cabeceras,
  entropía, comparación entre personajes/paletas), inspeccionar el código de paletas de UNI2-IM para
  ver qué lee/escribe y, si hace falta, consultar a Hantei-kun tras confirmar su licencia. No inferir
  `.pal` a partir de assets PNG.
- **Criterio de salida:** diseño verificado o UNKNOWN con observaciones documentadas.

## Q-06 — ¿Qué es `.ha6`?

- **Por qué importa:** 143 entradas, muchas bajo `data\chrNNN\...`; la wiki de UNI2-IM usa
  `data\chr002\chr002.ha6` como ejemplo de archivo del juego reemplazado. Probablemente son datos de
  personaje o scripts, pero no está verificado.
- **Cómo resolver:** examinar archivos `.ha6` reales en modo de solo lectura (bytes de cabecera,
  distribución de tamaños, estructura repetida, relación con tablas `.csv`/`.txt` y entradas de
  `script\`) e inspeccionar parches de UNI2-IM que tocan datos de personaje.
- **Criterio de salida:** contenedor/formato documentado o UNKNOWN explícito.

## Q-07 — ¿Es correcta la descripción del modelo de escenario `fbxex` en la wiki de UNI2-IM?

- **Por qué importa:** `wiki/Stage-models.md` ofrece un diseño detallado del contenedor (magic
  `fbxex`, bloques de textura/material/nodo/anime, formato de vértice, pistas de animación) y afirma
  reconstrucciones byte a byte. Si es exacta, es un activo importante para la investigación de
  escenarios; si no, los lectores necesitan saberlo.
- **Conocido:** `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` y
  entradas `.pat`/`.dds` existen bajo `bg\bgNNN` en los archivos; existen 7 entradas `.fbx`.
- **Cómo resolver:** analizar en modo de solo lectura algunas entradas `bg.fbx.bin` contra la
  estructura descrita por la wiki; comprobar magic, tamaños de bloque, recuentos, desplazamientos,
  recuentos de vértices y formas de matriz. No hacer commit de datos de modelo extraídos.
- **Criterio de salida:** descripción de la wiki verificada (CONFIRMED) o corregida con evidencia.

## Q-08 — ¿Cómo funciona la sustitución de audio en UNI2-IM, y cuáles son los contenedores de audio?

- **Por qué importa:** 11,907 entradas `.wav`; la wiki de UNI2-IM describe packs de voz/sonido bajo
  `UNI2-IM\Sounds` y sustitución por Ogg Vorbis con conversión de WAV/MP3.
- **Conocido:** afirmaciones documentales de la wiki; la carpeta `se` domina el inventario de archivos.
  Nuestro kit no analiza audio.
- **Cómo resolver:** auditoría del código fuente de packs de sonido y carga de audio en UNI2-IM, más
  inspección de solo lectura de algunas cabeceras `.wav` (RIFF/WAVE, códec, tasa de muestreo, canales)
  y entradas de lista de sonidos (`se` ¿`.lst`/`.csv`?). Mantén el audio extraído fuera del
  repositorio.
- **Criterio de salida:** hechos de contenedor y reglas de sustitución verificados; una página de
  formato si se entiende un contenedor.

## Q-09 — ¿Cuáles son los formatos de archivo de replay y de replay compacto?

- **Por qué importa:** UNI2-IM expone `uni2.replay.*`, incluidas `is_compact`, `pack_compact`,
  `unpack_compact`, `inspect_compact` (`LuaBindingsCore.cpp:1448-1462`). Los replays son un objetivo
  común de modding.
- **Cómo resolver:** inspeccionar archivos de replay en el área de guardado del juego (no en `d/`), leer
  el código de replay de UNI2-IM, documentar el diseño solo cuando esté verificado. Los replays pueden
  contener identificadores de jugadores; trata las muestras como privadas y nunca las hagas commit.

## Q-10 — ¿Qué son las hojas PNG `BasePals` y cómo se relacionan con las paletas?

- **Por qué importa:** `BasePals.cpp:16-19,87-106` carga `BasePals\<name>.png` con conjuntos y
  revisiones (hasta 128 personajes × 4 conjuntos × 4 revisiones). Su diseño de imagen (dimensiones de
  hoja, muestras de paleta o miniaturas de personaje) no está verificado aquí.
- **Cómo resolver:** lectura del código fuente de consumidores del editor/miniaturas de paletas e
  inspección de solo lectura de las dimensiones de un PNG sintético o real (sin hacer commit del
  asset).

## Q-11 — ¿Qué versiones del juego/UNI2-IM cambian los hechos verificados?

- **Por qué importa:** el juego se actualiza; la API y los módulos de UNI2-IM cambian. El commit y el
  build ID fijados acotan la reverificación.
- **Cómo resolver:** cuando se observe una nueva build, volver a ejecutar `archive scan`, recomprobar
  el stamp PE contra `info.h` y comparar `AddonApi.h`, `FeatureCatalog.cpp`, parsers de manifiesto y
  tablas de registro Lua de UNI2-IM con el commit fijado.

## Q-12 — ¿Tienen significado los dwords de cabecera/carpeta/entrada del índice de archivo?

- **Conocido:** el dword de cabecera en +8, los dwords de carpeta en +4/+8, los dwords de entrada en +0
  (siempre 0 en el juego instalado) y +4 (a menudo un tamaño de superficie DDS) se observaron pero no se
  interpretaron.
- **Cómo resolver:** correlación estadística en las 20,188 entradas y lectura del código fuente de
  otros lectores (UNI2-IM solo lee desplazamiento/tamaño/nombre para entradas y el recuento para
  carpetas). Hasta entonces, regístralos como campos sin interpretar.

## Q-13 — ¿Qué significa en la práctica la búsqueda de carpeta `EndsWithNoCase` del archivo?

- **Conocido:** `GameArchive.cpp:202-211,227-249` empareja carpetas primero de forma exacta, luego por
  sufijo (`EndsWithNoCase`), y nombres sin distinguir mayúsculas/minúsculas. Nuestro
  `ArchiveIndex.find` refleja esto.
- **Pregunta:** si la coincidencia por sufijo es intencional para alias de rutas virtuales o una
  comodidad de implementación, y si puede devolver la carpeta equivocada cuando los nombres coinciden.
- **Cómo resolver:** censo de nombres de carpeta en los que uno es sufijo de otro; lectura de los
  llamadores en la fuente. Nuestro `extract_virtual_path` elige el primer índice válido en orden de
  nombre de índice ordenado y lo documenta; no afirma coincidir con el orden global de carpetas de
  UNI2-IM.
