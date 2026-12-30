# Palette files (`.pal`)

**Status: UNKNOWN.** `.pal` files exist in the installed game's archives, but their binary layout
has not been verified by this project. UNI2-IM has palette-related features and PNG-based
`BasePals` assets; those are separate from the `.pal` file format and must not be used to infer
it.

- Registry metadata: [`pal.json`](../../schemas/resource-formats/pal.json)
- Tooling: none (no parser, validator, extractor or writer).

## What is confirmed

- The installed `d/` inventory counts **114** archive entries ending in `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- UNI2-IM's `FeatureCatalog` includes a `Palettes` module described as "Custom palettes, the
  colour editor and sharing palettes online" (`src/Core/Config/FeatureCatalog.cpp:12`). This is a
  runtime mod feature, not a specification of the `.pal` binary format.
- UNI2-IM loads PNG files from `BasePals\` using character/set/revision naming
  (`src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`); see
  [asset-packs.md](../improvement-mod/asset-packs.md). Those PNGs are a mod asset convention and
  are not evidence about `.pal`.
- `wiki/Palettes.md` states that `.pal` is the game's own format "the one Hantei-kun writes"
  (documentation claim, not independently verified).

## What is not known

- Header/magic, palette entry encoding (RGB/RGBA/bit depth), ordering, per-character mapping,
  bank structure, compression or encryption.
- How the game associates `.pal` files with characters, costumes or effects.
- How UNI2-IM's palette editor stores and shares palettes at runtime (its source code was not
  audited for this foundation).
- Whether a modified `.pal` would be accepted by the game.

## How to investigate (planned, read-only)

1. Extract a few `.pal` entries read-only to a temp directory; record sizes and hashes
   (aggregate only).
2. Compare files across characters/palettes to find fixed-size records, headers and value ranges.
3. Read UNI2-IM's palette code (`PaletteMemory` and related files) to see what it actually reads
   or writes; cite exact lines.
4. Treat Hantei-kun as a lead only until its licence is confirmed; do not import its code or data.

Tracked as Q-05 in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:12`
- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`
- `wiki/Palettes.md` (documentation claim)
- `schemas/resource-formats/pal.json`
