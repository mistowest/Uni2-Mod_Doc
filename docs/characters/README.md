# Characters

Character-related files appear under `data/` and in naming conventions used by UNI2-IM. Many
formats remain **UNKNOWN**, but the 0.4.0 read-only surveys recorded structural facts for `.ha6`,
`.cg`, `.pal`, project manifests and related entries (E-011–E-020).

## What is confirmed

- The installed `d/` inventory counts **773** entries under the top-level `data` folder and
  **143** entries ending in `.ha6` ([evidence-log.md](../research/evidence-log.md) E-003, E-019).
- `.ha6` (143 files, 18,944,168 B) all share an exact 49-byte prefix (`Hantei6DataFile` + NUL
  padding, `_STR`/`1000`, `PSTR`/`0`, byte `P`) and contain raw tag strings (`PSTR`,
  `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED`, etc.). These are
  byte-presence observations, not a verified grammar. UNI2-IM `CgImage.cpp:380-459` byte-scans
  `edit_chrNNN.ha6` for `PSTR`/`AFGX`/`AFOF` (E-019).
- 113 `.txt` project manifests (112 per-character plus `data\effect.txt`) contain 347 file
  references that all resolve case-insensitively: `.ha6` 170, `.pat` 65, `.cg` 112 (319 direct,
  28 parent-relative; E-013).
- `.cg` entries: 112 files (1,769,872,720 B), all `BMP Cutter3`; families include 28 `chr`
  files (1,636,933,352 B; 24,801 pages, 20,819 images, 434,158 alignments). All images are
  `typeId 0`/8 bpp and all alignment values are multiples of 32; 0 parse errors (E-012). No
  toolkit parser is added.
- UNI2-IM's wiki uses `data\chr002\chr002.ha6` as an example of a virtual path a File Mod can
  override (`wiki/Replacing-game-files.md`, documentation claim).
- UNI2-IM's `BasePals` asset loader addresses characters by number 0–127 using `chrNNN` names
  (`src/Game/Customize/BasePals.cpp:16-19,31-44`), and `AddonManager`/`BasePals` use sets 0–3
  and revisions 0–3. This is a **mod asset naming convention**, source-confirmed; it does not by
  itself prove how the game stores character data. The 30 shipped `BasePals` PNGs cover
  `chr000`–`chr027`, `chr027_p1` and `chr027_p1_v1` (E-014).
- UNI2-IM exposes character-related Lua functions by name: `uni2.game.character`,
  `uni2.game.character_name`, `uni2.game.moves` (`src/Addons/LuaBindingsCore.cpp:1416-1418`) and
  `uni2.training.player` (`src/Addons/LuaBindingsTraining.cpp:366`). Semantics were not audited.
- The `CharacterArt` module is described as "Alternate character art and the MELTY BLOOD TYPE
  LUMINA announcers." (`src/Core/Config/FeatureCatalog.cpp:17`; repair default 0, fresh default
  1). `GamePatches` is described as "Playing an older version's battle data"
  (`FeatureCatalog.cpp:16`).

## What is not known

- The complete grammar and semantics of `.ha6` files (Q-06), including whether they are scripts,
  data tables or containers, and how the `PSTR`/`AFGX`/`AFOF` scan is consumed at runtime.
- What `.cg`, `.pal`, `.csv`, `.txt`, `.dat` and other `data/` entries mean and how they relate
  to characters, costumes, portraits and moves.
- How UNI2-IM's `CharacterArt`, `GamePatches` and portrait layers work in detail; only the module
  catalogue and File Mod layer names were checked (`src/Game/Files/ModFiles.cpp:500-518`).

## Working with character files today

Generic extraction is available through the archive reader once an entry is located:

```bash
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json
uni2-mod-doc archive extract-path "/path/to/game/d" 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6
```

If `UNI2_GAME_DIR` is configured (see `.env.example`), the `d/` argument may be omitted:
`uni2-mod-doc archive extract-path 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6`.

Extraction is a byte copy; it does not interpret `.ha6`, `.cg` or `.pal`. Keep extracted files
outside the repository.

## Open questions

- Q-05 — What is the `.pal` binary layout?
- Q-06 — What is `.ha6`?
- Q-10 — What are `BasePals` PNG sheets?
- Character ID/name mapping and per-character folder inventory beyond the surveys above.

## Sources

- `docs/research/evidence-log.md` E-003, E-012, E-013, E-014, E-019
- `src/Game/Customize/BasePals.cpp:16-19,31-44`
- `src/Game/Customize/CgImage.cpp:380-459`
- `src/Core/Config/FeatureCatalog.cpp:16-17`
- `src/Addons/LuaBindingsCore.cpp:1416-1418`; `src/Addons/LuaBindingsTraining.cpp:366`
- `src/Game/Files/ModFiles.cpp:500-518`
- `wiki/Replacing-game-files.md` (documentation claim)
- [formats/ha6.md](../formats/ha6.md)
