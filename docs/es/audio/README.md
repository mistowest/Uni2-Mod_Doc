# Audio

Los archivos de audio forman la mayor parte de los archivos `d/` del juego instalado por recuento
de entradas. La encuesta de solo lectura de 0.4.0 verificó el formato de contenedor `.wav` y las
estructuras de listas de audio y auditó el código fuente relacionado de UNI2-IM, pero el
comportamiento de sustitución, conversión y caché en runtime sigue siendo **UNKNOWN**.

## Qué está confirmado

- El inventario instalado de `d/` contiene **11,907** entradas de archivo que terminan en `.wav`;
  la carpeta de nivel superior `se` por sí sola guarda 11,908 entradas de todas las extensiones, y
  `Bgm` guarda 1 ([evidence-log.md](../research/evidence-log.md) E-003, E-020).
- **Las 11,907 entradas `.wav`** (4,641,533,038 B; mín. 7,674, máx. 2,918,422 B) son RIFF/WAVE
  con `riff_size + 8 == file size`, etiqueta PCM 1, 48,000 Hz, 16 bits, tamaño de `fmt ` 16;
  mono 11,891 / estéreo 16; la fórmula de alineación de bloques coincide en 11,907/11,907; bloques
  de datos pares; 0 errores de análisis (E-020). Secuencias de bloques: `fmt+data` 11,873;
  `fmt+data+LIST+id3 ` 17; `fmt+data+LIST+iXML` 16; `fmt+data+_PMX+DISP` 1. Bytes de datos
  totales 4,640,988,498; fotogramas totales 2,318,613,765; duración total 48,304.453 s.
- Principales directorios de audio: `se\battle_se` 5,499 archivos / 730,889,750 B / 7,592.137 s;
  `se\talk` 2,253 / 2,521,775,546 B / 26,267.463 s; `se\normal_se` 2,117 / 290,940,878 B /
  3,009.049 s; `se\gallery` 677 / 180,510,522 B / 1,880.008 s; `se\winner_message` 578 /
  736,835,246 B / 7,675.102 s; `se\mainmenu_se` 470 / 57,536,244 B / 599.12 s (los 10
  principales cubren los 11,907 archivos; lista completa en E-020).
- **Listas de audio:** 28 archivos `chrNNN_se_list.txt` (9,972 líneas) contienen 84 llamadas
  `Path.append(` (3 por archivo, todas asociadas con `Status.resize`) y 5,791 atributos `file=`;
  `se\normal_se_list.txt` tiene 229 líneas, 0 llamadas `Path.append(`, 3 atributos `file=` y
  11 líneas de comentario. En conjunto: 29 listas, 10,201 líneas, 5,794 atributos `file=`
  (E-013, E-020).
- **`Bgm\bgm.txt`:** 4,865 B, 291 líneas CRLF, cp932; apariciones de claves `File` 52,
  `IsLoop` 52, `LoopPos` 52, `Volume` 1; 16 líneas de comentario; ninguna mención a `.ogg` o
  `.wav`. El contenido en japonés de comentarios/valores no se reproduce en este repositorio
  (E-013).
- La API Lua registra `uni2.music.*` (14 funciones) y `uni2.sound.*` (6 funciones); los nombres
  están confirmados en fuente, la semántica no se auditó
  (`src/Addons/LuaBindingsMedia.cpp:732-748,796-804`). Véase
  [lua-api.md](../improvement-mod/lua-api.md).
- **Auditoría de código fuente:** `src/Game/Audio/SeList.cpp:12-15` define `Path.append(`,
  `file=`, `path=` y `};`; `SeListFile.cpp:1-30,76-165`;
  `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`; `AudioFile.cpp:517-536,617-663`;
  `ModFiles.cpp:413-431,524-531` (E-020).
- El catálogo de features de UNI2-IM incluye dos módulos relacionados
  (`src/Core/Config/FeatureCatalog.cpp:6,15`):
  - `Music` — "Soundpacks, your tracks and the rules for what plays where." (valor por defecto de
    reparación 0)
  - `VoicesAndSound` — "Voice swaps and sound effect packs." (valor por defecto de reparación 0)
- Los File Mods pueden sobrescribir rutas de archivo; el wiki de UNI2-IM usa
  `se\normal_se\SE000.wav` como ejemplo de ruta virtual (`wiki/Replacing-game-files.md`,
  afirmación de documentación).
- El kit de herramientas **no** analiza, decodifica, convierte ni escribe audio. Solo aplica la
  extracción genérica de archivos. `uni2.exe` contiene dos veces el token ASCII `RIFF` (E-020);
  la presencia del token es solo evidencia de cadenas binarias.

## Qué afirma el wiki de UNI2-IM (solo documentación)

De `wiki/Voices-and-sound.md` y páginas relacionadas del wiki en el commit fijado:

- El motor del juego lee WAV de su propio archivo; los archivos WAV sueltos suenan en silencio.
- La sustitución de sonido requiere Ogg Vorbis; las entradas WAV/MP3 se convierten y se almacenan
  en caché.
- Los paquetes de sonido viven en una carpeta gestionada por el mod y se seleccionan mediante el
  overlay.

El formato de contenedor ya está verificado, pero estas afirmaciones de runtime/conversión **no**
se verificaron contra el comportamiento en runtime aquí. Trátalas como pistas (Q-08).

## Qué no se sabe

- Reglas exactas de sustitución/conversión/caché en runtime, interpretación de metadatos de bucle,
  mezcla y comportamiento de decodificación.
- Cómo el motor direcciona `Bgm`, `se`, las tablas `.lst`/`.csv` y los archivos de voz en runtime.
- Si el juego aceptaría un archivo de audio modificado.

## Trabajo restante (primero, solo lectura)

1. Audita más a fondo las rutas de llamada de paquetes de sonido y carga de audio de UNI2-IM,
   citando líneas exactas del código fuente; no infieras reglas de runtime solo a partir del código
   fuente.
2. Comprueba cómo las capas `Music` y `VoicesAndSound` alimentan el índice virtual de archivos
   (`src/Game/Files/ModFiles.cpp:526-529`).
3. Las pruebas de sustitución en runtime requieren una sesión controlada dentro del juego fuera
   del kit de solo lectura de este repositorio. Nunca hagas commit de archivos de audio;
   `docs check` rechaza `.wav`, `.ogg` y `.mp3`.

Seguido como Q-08 en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003, E-013, E-020
- `src/Core/Config/FeatureCatalog.cpp:6,15`
- `src/Addons/LuaBindingsMedia.cpp:732-748,796-804`
- `src/Game/Audio/SeList.cpp:12-15`; `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`; `AudioFile.cpp:517-536,617-663`
- `src/Game/Files/ModFiles.cpp:413-431,524-531`
- `wiki/Voices-and-sound.md`, `wiki/Replacing-game-files.md` (afirmaciones de documentación)
- [formats/README.md](../formats/README.md) (ningún formato de audio registrado)
