# Characters

Character-related files appear under `data/` and in naming conventions used by UNI2-IM. Most
formats remain **UNKNOWN**.

## What is confirmed

- The installed `d/` inventory counts **773** entries under the top-level `data` folder and
  **143** entries ending in `.ha6` ([evidence-log.md](../research/evidence-log.md) E-003).
- UNI2-IM's wiki uses `data\chr002\chr002.ha6` as an example of a virtual path a File Mod can
  override (`wiki/Replacing-game-files.md`, documentation claim). This is a documentation
  example; the general per-character folder layout was not audited across the inventory.
- UNI2-IM's `BasePals` asset loader addresses characters by number 0–127 using `chrNNN` names
  (`src/Game/Customize/BasePals.cpp:16-19,31-44`), and `AddonManager`/`BasePals` use sets 0–3
  and revisions 0–3. This is a **mod asset naming convention**, source-confirmed; it does not by
  itself prove how the game stores character data.
- UNI2-IM exposes character-related Lua functions by name: `uni2.game.character`,
  `uni2.game.character_name`, `uni2.game.moves` (`src/Addons/LuaBindingsCore.cpp:1416-1418`) and
  `uni2.training.player` (`src/Addons/LuaBindingsTraining.cpp:366`). Semantics were not audited.
- The `CharacterArt` module is described as "Alternate character art and the MELTY BLOOD TYPE
  LUMINA announcers." (`src/Core/Config/FeatureCatalog.cpp:17`; repair default 0, fresh default
  1). `GamePatches` is described as "Playing an older version's battle data"
  (`FeatureCatalog.cpp:16`).

## What is not known

- The internal layout of `.ha6` files (Q-06) and whether they are character scripts, data
  tables, containers or something else.
- What other character data lives under `data/` (`.csv`, `.txt`, `.dat`, `.cg`, `.img`, etc.) and
  how it is structured.
- How character IDs map to names, portraits, moves, voices and stages.
- How UNI2-IM's `CharacterArt`, `GamePatches` and portrait layers work in detail; only the module
  catalogue and File Mod layer names were checked (`src/Game/Files/ModFiles.cpp:500-518`).

## Working with character files today

Generic extraction is available through the archive reader once an entry is located:

```bash
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json
uni2-mod-doc archive extract-path "/path/to/game/d" 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6
```

Extraction is a byte copy; it does not interpret `.ha6`. Keep extracted files outside the
repository.

## Open questions

- Q-06 — What is `.ha6`?
- Q-10 — What are `BasePals` PNG sheets?
- Character ID/name mapping and per-character folder inventory (to be added to the backlog when
  investigated).

## Sources

- `docs/research/evidence-log.md` E-003
- `src/Game/Customize/BasePals.cpp:16-19,31-44`
- `src/Core/Config/FeatureCatalog.cpp:16-17`
- `src/Addons/LuaBindingsCore.cpp:1416-1418`; `src/Addons/LuaBindingsTraining.cpp:366`
- `src/Game/Files/ModFiles.cpp:500-518`
- `wiki/Replacing-game-files.md` (documentation claim)
- [formats/ha6.md](../formats/ha6.md)
