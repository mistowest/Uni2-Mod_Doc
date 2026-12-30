# Archivos de paleta (`.pal`)

**Estado: UNKNOWN.** Existen archivos `.pal` en los archivos del juego instalado, pero este
proyecto no ha verificado su diseño binario. UNI2-IM tiene funciones relacionadas con paletas y
assets `BasePals` basados en PNG; estos son independientes del formato de archivo `.pal` y no deben
usarse para inferirlo.

- Metadatos del registro: [`pal.json`](../../../schemas/resource-formats/pal.json)
- Herramientas: ninguna (sin parser, validador, extractor ni escritor).

## Qué está confirmado

- El inventario instalado de `d/` cuenta **114** entradas de archivo terminadas en `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- El `FeatureCatalog` de UNI2-IM incluye un módulo `Palettes` descrito como "Custom palettes, the
  colour editor and sharing palettes online" (`src/Core/Config/FeatureCatalog.cpp:12`). Es una
  función de mod en runtime, no una especificación del formato binario `.pal`.
- UNI2-IM carga archivos PNG desde `BasePals\` usando nomenclatura de
  personaje/conjunto/revisión (`src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`); véase
  [asset-packs.md](../improvement-mod/asset-packs.md). Esos PNG son una convención de asset de mod
  y no son evidencia sobre `.pal`.
- `wiki/Palettes.md` afirma que `.pal` es el formato propio del juego "the one Hantei-kun writes"
  (afirmación documental, no verificada de forma independiente).

## Qué no se sabe

- Cabecera/magic, codificación de las entradas de paleta (RGB/RGBA/profundidad de bits), orden,
  mapeo por personaje, estructura de bancos, compresión o cifrado.
- Cómo asocia el juego los archivos `.pal` con personajes, trajes o efectos.
- Cómo almacena y comparte paletas en runtime el editor de paletas de UNI2-IM (su código fuente no
  fue auditado para esta base).
- Si el juego aceptaría un `.pal` modificado.

## Cómo investigar (planeado, solo lectura)

1. Extrae algunas entradas `.pal` en modo de solo lectura a un directorio temporal; registra
   tamaños y hashes (solo agregados).
2. Compara archivos entre personajes/paletas para encontrar registros de tamaño fijo, cabeceras y
   rangos de valores.
3. Lee el código de paletas de UNI2-IM (`PaletteMemory` y archivos relacionados) para ver qué lee o
   escribe realmente; cita las líneas exactas.
4. Trata a Hantei-kun solo como pista hasta que se confirme su licencia; no importes su código ni
   datos.

Registrado como Q-05 en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:12`
- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`
- `wiki/Palettes.md` (afirmación documental)
- `schemas/resource-formats/pal.json`
