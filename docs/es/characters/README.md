# Personajes

Los archivos relacionados con personajes aparecen bajo `data/` y en convenciones de nombres usadas
por UNI2-IM. La mayoría de los formatos sigue siendo **UNKNOWN**.

## Qué está confirmado

- El inventario instalado de `d/` cuenta **773** entradas bajo la carpeta de nivel superior `data`
  y **143** entradas que terminan en `.ha6` ([evidence-log.md](../research/evidence-log.md) E-003).
- El wiki de UNI2-IM usa `data\chr002\chr002.ha6` como ejemplo de ruta virtual que un File Mod
  puede sobrescribir (`wiki/Replacing-game-files.md`, afirmación de documentación). Es un ejemplo
  de documentación; el diseño general de carpetas por personaje no se auditó en todo el
  inventario.
- El cargador de assets `BasePals` de UNI2-IM direcciona personajes por número 0–127 usando
  nombres `chrNNN` (`src/Game/Customize/BasePals.cpp:16-19,31-44`), y `AddonManager`/`BasePals`
  usan conjuntos 0–3 y revisiones 0–3. Es una **convención de nombres de assets de mod**,
  confirmada en fuente; por sí sola no prueba cómo el juego almacena datos de personajes.
- UNI2-IM expone funciones Lua relacionadas con personajes por nombre: `uni2.game.character`,
  `uni2.game.character_name`, `uni2.game.moves` (`src/Addons/LuaBindingsCore.cpp:1416-1418`) y
  `uni2.training.player` (`src/Addons/LuaBindingsTraining.cpp:366`). La semántica no se auditó.
- El módulo `CharacterArt` se describe como "Alternate character art and the MELTY BLOOD TYPE
  LUMINA announcers." (`src/Core/Config/FeatureCatalog.cpp:17`; valor por defecto de reparación 0,
  valor por defecto de instalación nueva 1). `GamePatches` se describe como "Playing an older
  version's battle data" (`FeatureCatalog.cpp:16`).

## Qué no se sabe

- El diseño interno de los archivos `.ha6` (Q-06) y si son scripts de personaje, tablas de datos,
  contenedores u otra cosa.
- Qué otros datos de personaje viven en `data/` (`.csv`, `.txt`, `.dat`, `.cg`, `.img`, etc.) y
  cómo se estructuran.
- Cómo los IDs de personaje se mapean a nombres, retratos, movimientos, voces y escenarios.
- Cómo funcionan en detalle `CharacterArt`, `GamePatches` y las capas de retrato de UNI2-IM; solo
  se comprobaron el catálogo de módulos y los nombres de capas de File Mod
  (`src/Game/Files/ModFiles.cpp:500-518`).

## Trabajar con archivos de personaje hoy

La extracción genérica está disponible a través del lector de archivos una vez localizada una
entrada:

```bash
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json
uni2-mod-doc archive extract-path "/path/to/game/d" 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6
```

La extracción es una copia de bytes; no interpreta `.ha6`. Mantén los archivos extraídos fuera del
repositorio.

## Preguntas abiertas

- Q-06 — ¿Qué es `.ha6`?
- Q-10 — ¿Qué son las hojas PNG de `BasePals`?
- Mapeo de ID/nombre de personaje e inventario de carpetas por personaje (se añadirá al backlog
  cuando se investigue).

## Fuentes

- `docs/research/evidence-log.md` E-003
- `src/Game/Customize/BasePals.cpp:16-19,31-44`
- `src/Core/Config/FeatureCatalog.cpp:16-17`
- `src/Addons/LuaBindingsCore.cpp:1416-1418`; `src/Addons/LuaBindingsTraining.cpp:366`
- `src/Game/Files/ModFiles.cpp:500-518`
- `wiki/Replacing-game-files.md` (afirmación de documentación)
- [formats/ha6.md](../formats/ha6.md)
