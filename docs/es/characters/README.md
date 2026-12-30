# Personajes

Los archivos relacionados con personajes aparecen bajo `data/` y en convenciones de nombres usadas
por UNI2-IM. Muchos formatos siguen siendo **UNKNOWN**, pero las encuestas de solo lectura de
0.4.0 registraron hechos estructurales de `.ha6`, `.cg`, `.pal`, manifiestos de proyecto y
entradas relacionadas (E-011–E-020).

## Qué está confirmado

- El inventario instalado de `d/` cuenta **773** entradas bajo la carpeta de nivel superior `data`
  y **143** entradas que terminan en `.ha6` ([evidence-log.md](../research/evidence-log.md) E-003,
  E-019).
- `.ha6`: 143 archivos (18,944,168 B) que comparten un prefijo exacto de 49 bytes
  (`Hantei6DataFile` + relleno NUL, `_STR`/`1000`, `PSTR`/`0`, byte `P`) y contienen cadenas de
  etiquetas brutas (`PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`,
  `ASED`, etc.). Son observaciones de presencia de bytes, no una gramática verificada.
  `CgImage.cpp:380-459` de UNI2-IM recorre `edit_chrNNN.ha6` byte a byte en busca de
  `PSTR`/`AFGX`/`AFOF` (E-019).
- 113 manifiestos de proyecto `.txt` (112 por personaje más `data\effect.txt`) contienen 347
  referencias de archivo que todas resuelven sin distinguir mayúsculas: `.ha6` 170, `.pat` 65,
  `.cg` 112 (319 directas, 28 relativas al directorio padre; E-013).
- Entradas `.cg`: 112 archivos (1,769,872,720 B), todos `BMP Cutter3`; las familias incluyen 28
  archivos `chr` (1,636,933,352 B; 24,801 páginas, 20,819 imágenes, 434,158 alineaciones). Todas
  las imágenes son `typeId 0`/8 bpp y todos los valores de alineación son múltiplos de 32; 0
  errores de análisis (E-012). No se añade ningún parser al kit.
- El wiki de UNI2-IM usa `data\chr002\chr002.ha6` como ejemplo de ruta virtual que un File Mod
  puede sobrescribir (`wiki/Replacing-game-files.md`, afirmación de documentación).
- El cargador de assets `BasePals` de UNI2-IM direcciona personajes por número 0–127 usando
  nombres `chrNNN` (`src/Game/Customize/BasePals.cpp:16-19,31-44`), y `AddonManager`/`BasePals`
  usan conjuntos 0–3 y revisiones 0–3. Es una **convención de nombres de assets de mod**,
  confirmada en fuente; por sí sola no prueba cómo el juego almacena datos de personajes. Los 30
  PNG de `BasePals` distribuidos cubren `chr000`–`chr027`, `chr027_p1` y `chr027_p1_v1` (E-014).
- UNI2-IM expone funciones Lua relacionadas con personajes por nombre: `uni2.game.character`,
  `uni2.game.character_name`, `uni2.game.moves` (`src/Addons/LuaBindingsCore.cpp:1416-1418`) y
  `uni2.training.player` (`src/Addons/LuaBindingsTraining.cpp:366`). La semántica no se auditó.
- El módulo `CharacterArt` se describe como "Alternate character art and the MELTY BLOOD TYPE
  LUMINA announcers." (`src/Core/Config/FeatureCatalog.cpp:17`; valor por defecto de reparación 0,
  valor por defecto de instalación nueva 1). `GamePatches` se describe como "Playing an older
  version's battle data" (`FeatureCatalog.cpp:16`).

## Qué no se sabe

- La gramática y semántica completas de los archivos `.ha6` (Q-06), incluido si son scripts,
  tablas de datos o contenedores, y cómo se consume en runtime el escaneo de
  `PSTR`/`AFGX`/`AFOF`.
- Qué significan `.cg`, `.pal`, `.csv`, `.txt`, `.dat` y otras entradas de `data/`, y cómo se
  relacionan con personajes, trajes, retratos y movimientos.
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

Si `UNI2_GAME_DIR` está configurado (véase `.env.example`), se puede omitir el argumento `d/`:
`uni2-mod-doc archive extract-path 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6`.

La extracción es una copia de bytes; no interpreta `.ha6`, `.cg` ni `.pal`. Mantén los archivos
extraídos fuera del repositorio.

## Preguntas abiertas

- Q-05 — ¿Cuál es el diseño binario de `.pal`?
- Q-06 — ¿Qué es `.ha6`?
- Q-10 — ¿Qué son las hojas PNG de `BasePals`?
- Mapeo de ID/nombre de personaje e inventario de carpetas por personaje más allá de las encuestas
  anteriores.

## Fuentes

- `docs/research/evidence-log.md` E-003, E-012, E-013, E-014, E-019
- `src/Game/Customize/BasePals.cpp:16-19,31-44`
- `src/Game/Customize/CgImage.cpp:380-459`
- `src/Core/Config/FeatureCatalog.cpp:16-17`
- `src/Addons/LuaBindingsCore.cpp:1416-1418`; `src/Addons/LuaBindingsTraining.cpp:366`
- `src/Game/Files/ModFiles.cpp:500-518`
- `wiki/Replacing-game-files.md` (afirmación de documentación)
- [formats/ha6.md](../formats/ha6.md)
