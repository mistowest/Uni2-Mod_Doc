# Palette files (`.pal`)

**Status: UNKNOWN.** `.pal` files exist in the installed game's archives. A 0.4.0 read-only
survey recorded fixed sizes, header values, block structure and a correlation with the shipped
`BasePals` PNG palettes (E-014), but the full format and runtime semantics are **not** verified.
UNI2-IM's palette features and PNG-based `BasePals` assets are separate from the game `.pal`
format and must not be used to infer it. The registry entry remains `unknown` with no tooling.

- Registry metadata: [`pal.json`](../../schemas/resource-formats/pal.json)
- Tooling: none (no parser, validator, extractor or writer).

## Structural observations (E-014)

- **114** archive entries end in `.pal`; every file is **133,136 bytes** with header
  `(65535, 1, 0, 130)` (four little-endian u32/values as observed) and **130 blocks of
  1,024 bytes**; 14,820/14,820 blocks are non-zero.
- Each block holds 256 four-byte entries; alpha is 255 in all entries.
- 29 unique SHA-256 groups exist (28 groups of 4 copies plus `chr027_p1` in 2 copies). Unique
  block counts per file: 40 blocks in 106 files, 67 in the four `chr008` files, 79 in the four
  `chr010` files. The common tail layout (blocks 0, 1–39, 0) holds in 106/114 files; the 8
  mismatches are exactly the `chr008`/`chr010` files in four folders each.
- **BasePals PNGs:** 30 files (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`), 88,769–163,665 B,
  all 1,500×1,300 8-bit indexed (PNG color type 3), `PLTE` 768 B, `tRNS` 1 B (`00`), 256 distinct
  indices, zero CRC errors. Chunks: `IHDR` 30, `sBIT` 26, `PLTE` 30, `tRNS` 30, `pHYs` 29,
  `iTXt` 3, `IDAT` 429, `eXIf` 3, `IEND` 30; `pHYs` 3780×3780 unit 1 in 29 files, `sBIT`
  `(8,8,8)` in 26, `iTXt` in `chr000`/`chr007`/`chr020`, `eXIf` 14 B in 3.
- Block 0 RGB matches the PNG `PLTE` RGB entries in all 30 PNGs. This is an **observed
  correlation only**; it does not prove how the engine or UNI2-IM uses either file.
- UNI2-IM source: `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`;
  `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`.
  `PngPalette::Write` has no callers in the pinned tree; `Recolour` is called only from
  `PaletteWindow.cpp:105` and `Read` from `PaletteWindow.cpp:1238`. The `Palettes` module is
  described as "Custom palettes, the colour editor and sharing palettes online"
  (`src/Core/Config/FeatureCatalog.cpp:12`).
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270` defines **UNI2-IM's own `.pal` format** and
  must not be equated with the game's `.pal` entries.
- `wiki/Palettes.md` states that `.pal` is the game's own format "the one Hantei-kun writes"
  (documentation claim, not independently verified).

## What is not known

- Revision, costume/slot mapping, what each block/entry encodes and how the game associates `.pal`
  files with characters, costumes or effects; whether any values other than alpha are opaque.
- The palette sharing protocol and how UNI2-IM's palette editor stores/loads/shared data at
  runtime.
- Whether the `chr008`/`chr010` tail-layout differences reflect additional blocks or another
  layout variant.
- Whether a modified `.pal` would be accepted by the game.

## Remaining work (read-only)

1. Audit the callers of `PaletteMemory`, `PaletteFile.cpp` and `PaletteWindow.cpp`, citing exact
   lines; keep UNI2-IM's own `.pal` format separate from game `.pal` entries.
2. Correlate `.pal` groups with other character resources without committing payloads.
3. Treat Hantei-kun as a lead only until its licence is confirmed; do not import its code or data.
4. Runtime slot/costume and modification-acceptance questions require controlled in-game tests
   outside this repository's read-only toolkit.

Tracked as Q-05 and Q-10 in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003, E-014
- `src/Core/Config/FeatureCatalog.cpp:12`
- `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`
- `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270`
- `wiki/Palettes.md` (documentation claim)
- `schemas/resource-formats/pal.json`
