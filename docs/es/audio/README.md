# Audio

Los archivos de audio forman la mayor parte de los archivos `d/` del juego instalado por recuento
de entradas, pero sus formatos binarios y el pipeline de sustitución de audio de UNI2-IM no han
sido verificados por este proyecto.

## Qué está confirmado

- El inventario instalado de `d/` contiene **11,907** entradas de archivo que terminan en `.wav`;
  la carpeta de nivel superior `se` por sí sola guarda 11,908 entradas de todas las extensiones, y
  `Bgm` guarda 1 ([evidence-log.md](../research/evidence-log.md) E-003).
- Hay 170 entradas `.lst` y 1,785 entradas `.csv` en los archivos; su relación con el audio no está
  verificada.
- El catálogo de features de UNI2-IM incluye dos módulos relacionados
  (`src/Core/Config/FeatureCatalog.cpp:6,15`):
  - `Music` — "Soundpacks, your tracks and the rules for what plays where." (valor por defecto de
    reparación 0)
  - `VoicesAndSound` — "Voice swaps and sound effect packs." (valor por defecto de reparación 0)
- La API Lua registra `uni2.music.*` (14 funciones) y `uni2.sound.*` (6 funciones); los nombres
  están confirmados en fuente, la semántica no se auditó
  (`src/Addons/LuaBindingsMedia.cpp:732-748,796-804`). Véase
  [lua-api.md](../improvement-mod/lua-api.md).
- Los File Mods pueden sobrescribir rutas de archivo; el wiki de UNI2-IM usa
  `se\normal_se\SE000.wav` como ejemplo de ruta virtual (`wiki/Replacing-game-files.md`,
  afirmación de documentación).
- El kit de herramientas **no** analiza, decodifica, convierte ni escribe audio. Solo aplica la
  extracción genérica de archivos.

## Qué afirma el wiki de UNI2-IM (solo documentación)

De `wiki/Voices-and-sound.md` y páginas relacionadas del wiki en el commit fijado:

- El motor del juego lee WAV de su propio archivo; los archivos WAV sueltos suenan en silencio.
- La sustitución de sonido requiere Ogg Vorbis; las entradas WAV/MP3 se convierten y se almacenan
  en caché.
- Los paquetes de sonido viven en una carpeta gestionada por el mod y se seleccionan mediante el
  overlay.

Estas afirmaciones **no** se verificaron contra el código fuente ni el runtime de UNI2-IM aquí, y
la auditoría del código fuente no cubrió el código de carga de audio. Trátalas como pistas
(Q-08).

## Qué no se sabe

- Si las entradas `.wav` son realmente RIFF/WAVE PCM u otro contenedor con nombre `.wav`; códec,
  frecuencia de muestreo, número de canales y metadatos de bucle.
- Cómo el motor direcciona `Bgm`, `se`, las tablas `.lst`/`.csv` y los archivos de voz.
- El diseño exacto de los paquetes de sonido, las reglas de conversión/caché y el comportamiento de
  sustitución en runtime en UNI2-IM.
- Si el juego aceptaría un archivo de audio modificado.

## Cómo investigar (planificado, solo lectura)

1. Extrae unas pocas entradas `.wav` pequeñas a un directorio temporal; inspecciona cabeceras y
   tamaños, registra solo estadísticas agregadas y hashes.
2. Audita el código de paquetes de sonido y carga de audio de UNI2-IM, citando líneas exactas del
   código fuente.
3. Comprueba cómo las capas `Music` y `VoicesAndSound` alimentan el índice virtual de archivos
   (`src/Game/Files/ModFiles.cpp:526-529`).
4. Nunca versiones archivos de audio; `docs check` rechaza `.wav`, `.ogg` y `.mp3`.

Seguido como Q-08 en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:6,15`
- `src/Addons/LuaBindingsMedia.cpp:732-748,796-804`
- `wiki/Voices-and-sound.md`, `wiki/Replacing-game-files.md` (afirmaciones de documentación)
- [formats/README.md](../formats/README.md) (ningún formato de audio registrado)
