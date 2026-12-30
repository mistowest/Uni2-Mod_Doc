# Paletas

El material relacionado con paletas en UNI2 se divide en dos temas separados: los archivos `.pal`
del juego (formato **UNKNOWN**) y las features de paleta de UNI2-IM y los assets `BasePals`
basados en PNG (comportamiento de mod confirmado en el código fuente). No uses uno para inferir el
otro.

## Archivos `.pal` en el juego

- **Estado:** UNKNOWN.
- El inventario instalado de `d/` cuenta **114** entradas de archivo que terminan en `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- No se ha verificado ningún diseño, cabecera, codificación de entrada ni relación con
  personajes/trajes.
- No existe parser, extractor ni escritor en este kit de herramientas.
- Esbozo de formato: [formats/pal.md](../formats/pal.md).

El wiki de UNI2-IM dice que `.pal` es el formato del juego escrito por Hantei-kun
(`wiki/Palettes.md`, afirmación de documentación). Hantei-kun se trata solo como pista de la
comunidad; su licencia no se confirmó y no se importó código ni datos.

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
- **Qué contienen los PNG de BasePals** (diseño de hoja, muestras de color, miniaturas) es
  **UNKNOWN** (Q-10).
- **El código de memoria/editor de paletas en runtime** no se auditó para esta base; solo se
  comprobaron la entrada del catálogo de módulos y el consumidor de BasePals.

## Preguntas abiertas

- Q-05: ¿Cuál es el diseño binario de `.pal`?
- Q-10: ¿Qué son las hojas PNG de `BasePals` y cómo se relacionan con las paletas?
- ¿Cómo funciona el intercambio online de paletas (protocolo, formato de datos, qué rutas de
  código del módulo)?

Ambas se siguen en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:12`; `src/Core/Config/settings.def:291`; `src/Core/Config/default_ini.h:215`
- `src/Core/Config/Features.cpp:21`
- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`
- `wiki/Palettes.md` (afirmación de documentación)
- `schemas/resource-formats/pal.json`
