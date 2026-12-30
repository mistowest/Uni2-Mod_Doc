# Contenedor de modelo de escenario (`bg.fbx.bin` / `fbxex`)

**Estado: UNKNOWN.** La wiki de UNI2-IM describe los modelos de escenario como archivos
`bg.fbx.bin` en un contenedor French-Bread llamado `fbxex`. Este proyecto ha observado los nombres
de entradas relacionados con escenarios en los archivos instalados, pero **no** ha verificado de
forma independiente el diseño del contenedor ni ninguna ruta de conversión.

- Metadatos del registro: [`fbxex-stage-model.json`](../../../schemas/resource-formats/fbxex-stage-model.json)
- Herramientas: ninguna (sin parser, validador, extractor ni conversor).

## Qué afirma la wiki de UNI2-IM (solo afirmación documental)

De `wiki/Stage-models.md` en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`:

- Un escenario es una carpeta `bg\bgNNN` con archivos sueltos: `bg.fbx.bin` (modelo 3D en el
  contenedor `fbxex`), texturas `*.dds` (DXT1/DXT3/DXT5, sin mipmaps), `object.txt` (capa de
  objetos 2D), `*.pat` (hoja de sprites), `stage_color.img` y archivos relacionados.
- La página describe bloques `fbxex` (textura, material, nodo, anime), un formato de vértice y
  pistas de animación, y dice que el mod puede reconstruir los escenarios distribuidos byte a byte.

Ninguno de estos detalles fue verificado por este proyecto. Se registran como pistas y como una
pregunta de investigación (Q-07), no como hechos.

## Qué está confirmado en el juego instalado

Del inventario de `d/` ([evidence-log.md](../research/evidence-log.md) E-002, E-003):

- **No hay un directorio `bg/` suelto** en la raíz del juego; los archivos de escenario son
  entradas dentro de los archivos de `d/`.
- La carpeta de nivel superior `bg` contiene **899** entradas de archivo.
- Los nombres de entrada relacionados con escenarios encontrados en los archivos incluyen
  `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` y
  `BgList_str.txt`.
- **7** entradas de archivo terminan en `.fbx`, bajo `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`,
  `bg\bg027`, `bg\bg028` y `bg\bg090`.

**Nota de discrepancia:** la afirmación de la wiki de que "un escenario es una carpeta suelta
`bg\bgNNN`" describe como máximo un diseño de sustitución de mod (`UNI2-IM\Mods\bg\bgNNN` o un
pack) o una copia de trabajo extraída; en el juego instalado los archivos son entradas de archivo.
Véase D-12 en [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Qué no se sabe

- Si la descripción de `fbxex` en la wiki coincide con los bytes reales de `bg.fbx.bin`.
- Cabecera/magic del contenedor, directorio de bloques, versionado, endianness, compresión.
- Diseños de vértice/índice/material/textura/animación y cómo se relacionan `bg.fbx`,
  `bg.fbx.json` y `object.txt` con `bg.fbx.bin`.
- Si las entradas `.fbx` son FBX estándar u otro formato del motor.
- Formatos de textura de las entradas `.dds` de escenario (los atlas PAT documentados en
  [dds.md](dds.md) son un conjunto de evidencia distinto).
- Cualquier aceptación en runtime de un modelo reconstruido.

## Cómo investigar (planeado, solo lectura)

1. Extrae algunas entradas `bg.fbx.bin` y `.fbx` en modo de solo lectura a un directorio temporal;
   registra tamaños y hashes (solo agregados).
2. Revisa los primeros bytes en busca del magic `fbxex` y compara recuentos/tamaños de bloques con
   la descripción de la wiki.
3. Inspecciona `object.txt` y `bg.fbx.json` como texto para entender las referencias a `.pat` y
   `.dds`.
4. Solo si el diseño se verifica en varios escenarios deben actualizarse una página de formato, la
   confianza del registro y un parser.

Registrado como Q-07 en [open-questions.md](../research/open-questions.md). Para el manejo propio
de escenarios en UNI2-IM, véase [stages/README.md](../stages/README.md).

## Fuentes

- `wiki/Stage-models.md` (afirmación documental)
- `docs/research/evidence-log.md` E-002, E-003
- `schemas/resource-formats/fbxex-stage-model.json`
