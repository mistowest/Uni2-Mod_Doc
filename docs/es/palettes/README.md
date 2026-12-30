# Paletas

El material relacionado con paletas en UNI2 se divide en dos temas separados: los archivos `.pal`
del juego (formato **UNKNOWN**) y las features de paleta de UNI2-IM y los assets `BasePals`
basados en PNG (comportamiento de mod confirmado en el código fuente, con observaciones
estructurales de los PNG distribuidos). No uses uno para inferir el otro.

## Archivos `.pal` en el juego

- **Estado:** UNKNOWN (solo observaciones estructurales; E-014).
- El inventario instalado de `d/` cuenta **114** entradas de archivo que terminan en `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003). Todos los archivos tienen **133,136 B** con
  cabecera `(65535, 1, 0, 130)` y **130 bloques de 1,024 B**; 14,820/14,820 bloques son distintos de
  cero, cada bloque tiene 256 entradas de cuatro bytes con alfa 255, y hay 29 grupos SHA-256 únicos.
  El diseño de cola común (bloques 0, 1–39, 0) se cumple en 106/114 archivos; las 8 excepciones son
  los archivos `chr008` (67 bloques únicos) y `chr010` (79) en cuatro carpetas cada uno.
- El RGB del bloque 0 coincide con el RGB de `PLTE` de los 30 PNG `BasePals` distribuidos. Esto es
  una correlación observada únicamente, no una prueba de cómo usa el motor `.pal`.
- No existe parser, extractor ni escritor en este kit de herramientas; la entrada del registro
  sigue siendo `unknown` con herramientas vacías.
- Esbozo de formato: [formats/pal.md](../formats/pal.md).

El wiki de UNI2-IM dice que `.pal` es el formato del juego escrito por Hantei-kun
(`wiki/Palettes.md`, afirmación de documentación). Hantei-kun se trata solo como pista de la
comunidad; su licencia no se confirmó y no se importó código ni datos. `src/Palette/PaletteFile.cpp`
es **el formato `.pal` propio de UNI2-IM**, no las entradas `.pal` del juego.

## Features de paleta de UNI2-IM (confirmadas en fuente)

- **Módulo:** `Palettes` es uno de los 14 módulos de features, resumido como "Custom palettes, the
  colour editor and sharing palettes online" (`src/Core/Config/FeatureCatalog.cpp:12`). Su valor
  por defecto de reparación es `1`; el de instalación nueva es `1` (`settings.def:291`;
  `default_ini.h:215`). Se suprime con el modo streamer (`Features.cpp:21`). Véase
  [modules.md](../improvement-mod/modules.md).
- **Assets BasePals:** UNI2-IM carga archivos PNG de `BasePals\` por número de personaje,
  conjunto y revisión (`src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`):
  - personaje 0–127, conjunto 0–3, revisión 0–3;
  - nombres de archivo `chrNNN.png`, `chrNNN_v1.png`…, `chrNNN_p1.png`…, `chrNNN_p1_v1.png`…;
  - orden de búsqueda: `UNI2-IM\Assets\BasePals` → `BasePals` de los add-ons activados →
    `UNI2-IM\Packs\<folder>\BasePals` → recursos embebidos;
  - sin validación de PNG; los bytes se aceptan tal cual y se almacenan en caché por búsqueda.
  Los detalles están en [asset-packs.md](../improvement-mod/asset-packs.md).
- **Estructura de los PNG BasePals distribuidos (E-014):** 30 archivos (`chr000`–`chr027`,
  `chr027_p1`, `chr027_p1_v1`), 88,769–163,665 B, todos 1,500×1,300 indexados de 8 bits (tipo de
  color PNG 3), `PLTE` 768 B, `tRNS` 1 B (`00`), 256 índices distintos, cero errores CRC. Los 29
  chunks `pHYs` son 3780×3780 unidad 1; `sBIT` es `(8,8,8)` en 26; `iTXt` aparece en
  `chr000`/`chr007`/`chr020`; `eXIf` es 14 B en 3 archivos.
- **Auditoría de fuente:** `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`.
  `PngPalette::Write` no tiene llamadores en el árbol fijado; `Recolour` se llama solo desde
  `PaletteWindow.cpp:105` y `Read` desde `PaletteWindow.cpp:1238`.
- **Qué significan los PNG de BasePals** (diseño de hoja, muestras de color, miniaturas, efectos en
  runtime) sigue siendo **UNKNOWN** (Q-10); la memoria/editor de paletas en runtime y el protocolo de
  intercambio online no se auditaron por completo.

## Preguntas abiertas

- Q-05: ¿Cuál es el diseño binario de `.pal` y el mapeo de slot/traje en runtime?
- Q-10: ¿Qué son las hojas PNG de `BasePals` y cómo se relacionan con las paletas?
- ¿Cómo funciona el intercambio online de paletas (protocolo, formato de datos, qué rutas de
  código del módulo)?

Todas se siguen en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003, E-014
- `src/Core/Config/FeatureCatalog.cpp:12`; `src/Core/Config/settings.def:291`; `src/Core/Config/default_ini.h:215`
- `src/Core/Config/Features.cpp:21`
- `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`
- `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270`
- `wiki/Palettes.md` (afirmación documental)
- `schemas/resource-formats/pal.json`
