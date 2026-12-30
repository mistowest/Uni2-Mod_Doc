# Archivos de paleta (`.pal`)

**Estado: UNKNOWN.** Existen archivos `.pal` en los archivos del juego instalado. Un sondeo de solo
lectura de 0.4.0 registró tamaños fijos, valores de cabecera, estructura de bloques y una
correlación con las paletas PNG `BasePals` distribuidas (E-014), pero el formato completo y la
semántica en runtime **no** están verificados. Las funciones de paleta de UNI2-IM y los assets
`BasePals` basados en PNG son independientes del formato de archivo `.pal` del juego y no deben
usarse para inferirlo. La entrada del registro sigue siendo `unknown` sin herramientas.

- Metadatos del registro: [`pal.json`](../../../schemas/resource-formats/pal.json)
- Herramientas: ninguna (sin parser, validador, extractor ni escritor).

## Observaciones estructurales (E-014)

- **114** entradas de archivo terminan en `.pal`; todos los archivos tienen **133,136 bytes** con
  cabecera `(65535, 1, 0, 130)` (cuatro u32/valores little-endian según lo observado) y **130
  bloques de 1,024 bytes**; 14,820/14,820 bloques son distintos de cero.
- Cada bloque contiene 256 entradas de cuatro bytes; el alfa es 255 en todas las entradas.
- Existen 29 grupos SHA-256 únicos (28 grupos de 4 copias más `chr027_p1` en 2 copias). Recuentos
  de bloques únicos por archivo: 40 bloques en 106 archivos, 67 en los cuatro archivos `chr008`, 79
  en los cuatro archivos `chr010`. El diseño de cola común (bloques 0, 1–39, 0) se cumple en 106/114
  archivos; las 8 discrepancias son exactamente los archivos `chr008`/`chr010` en cuatro carpetas
  cada uno.
- **PNG de BasePals:** 30 archivos (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`), 88,769–163,665
  B, todos 1,500×1,300 indexados de 8 bits (tipo de color PNG 3), `PLTE` 768 B, `tRNS` 1 B (`00`),
  256 índices distintos, cero errores CRC. Chunks: `IHDR` 30, `sBIT` 26, `PLTE` 30, `tRNS` 30,
  `pHYs` 29, `iTXt` 3, `IDAT` 429, `eXIf` 3, `IEND` 30; `pHYs` 3780×3780 unidad 1 en 29 archivos,
  `sBIT` `(8,8,8)` en 26, `iTXt` en `chr000`/`chr007`/`chr020`, `eXIf` 14 B en 3.
- El RGB del bloque 0 coincide con las entradas RGB `PLTE` del PNG en los 30 PNG. Esto es una
  **correlación observada únicamente**; no demuestra cómo usa el motor o UNI2-IM ninguno de los dos
  archivos.
- Código fuente de UNI2-IM: `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`;
  `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`.
  `PngPalette::Write` no tiene llamadores en el árbol fijado; `Recolour` se llama solo desde
  `PaletteWindow.cpp:105` y `Read` desde `PaletteWindow.cpp:1238`. El módulo `Palettes` se describe
  como "Custom palettes, the colour editor and sharing palettes online"
  (`src/Core/Config/FeatureCatalog.cpp:12`).
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270` define **el formato `.pal` propio de UNI2-IM**
  y no debe equipararse con las entradas `.pal` del juego.
- `wiki/Palettes.md` afirma que `.pal` es el formato propio del juego "el que escribe Hantei-kun"
  (afirmación documental, no verificada de forma independiente).

## Qué no se sabe

- Revisión, mapeo de traje/slot, qué codifica cada bloque/entrada y cómo asocia el juego los
  archivos `.pal` con personajes, trajes o efectos; si algún valor distinto del alfa es opaco.
- El protocolo de intercambio de paletas y cómo el editor de paletas de UNI2-IM almacena/carga/
  comparte datos en runtime.
- Si las diferencias de diseño de cola de `chr008`/`chr010` reflejan bloques adicionales u otra
  variante de diseño.
- Si el juego aceptaría un `.pal` modificado.

## Trabajo restante (solo lectura)

1. Auditar los llamadores de `PaletteMemory`, `PaletteFile.cpp` y `PaletteWindow.cpp`, citando
   líneas exactas; mantener el formato `.pal` propio de UNI2-IM separado de las entradas `.pal` del
   juego.
2. Correlacionar los grupos `.pal` con otros recursos de personaje sin confirmar payloads.
3. Tratar a Hantei-kun solo como pista hasta que se confirme su licencia; no importar su código ni
   datos.
4. Las preguntas de slot/traje en runtime y aceptación de modificaciones requieren pruebas
   controladas en el juego fuera del kit de solo lectura de este repositorio.

Registrado como Q-05 y Q-10 en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003, E-014
- `src/Core/Config/FeatureCatalog.cpp:12`
- `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`
- `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270`
- `wiki/Palettes.md` (afirmación documental)
- `schemas/resource-formats/pal.json`
