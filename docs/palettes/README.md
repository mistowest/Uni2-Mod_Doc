# Palettes

Palette-related material in UNI2 splits into two separate topics: the game's `.pal` files (format
**UNKNOWN**) and UNI2-IM's palette features and PNG-based `BasePals` assets (source-confirmed
mod behaviour, with structural observations of the shipped PNGs). Do not use one to infer the
other.

## `.pal` files in the game

- **Status:** UNKNOWN (structural observations only; E-014).
- The installed `d/` inventory counts **114** archive entries ending in `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003). Every file is **133,136 B** with
  header `(65535, 1, 0, 130)` and **130 blocks of 1,024 B**; 14,820/14,820 blocks are non-zero,
  each block has 256 four-byte entries with alpha 255, and there are 29 unique SHA-256 groups.
  The common tail layout (blocks 0, 1–39, 0) holds in 106/114 files; the 8 exceptions are the
  `chr008` (67 unique blocks) and `chr010` (79) files in four folders each.
- Block 0 RGB matches the `PLTE` RGB of the 30 shipped `BasePals` PNGs. This is an observed
  correlation only, not proof of how the engine uses `.pal`.
- No parser, extractor or writer exists in this toolkit; the registry entry remains `unknown`
  with empty tooling.
- Format stub: [formats/pal.md](../formats/pal.md).

UNI2-IM's wiki says `.pal` is the game's format written by Hantei-kun (`wiki/Palettes.md`,
documentation claim). Hantei-kun is treated as a community lead only; its licence was not
confirmed and no code or data was imported. `src/Palette/PaletteFile.cpp` is **UNI2-IM's own
`.pal` format**, not the game's `.pal` entries.

## UNI2-IM palette features (source-confirmed)

- **Module:** `Palettes` is one of the 14 feature modules, summarised as "Custom palettes, the
  colour editor and sharing palettes online" (`src/Core/Config/FeatureCatalog.cpp:12`). Its
  repair default is `1`; fresh-install default is `1` (`settings.def:291`;
  `default_ini.h:215`). It is suppressed by streamer mode (`Features.cpp:21`). See
  [modules.md](../improvement-mod/modules.md).
- **BasePals assets:** UNI2-IM loads PNG files from `BasePals\` by character number, set and
  revision (`src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`):
  - character 0–127, set 0–3, revision 0–3;
  - file names `chrNNN.png`, `chrNNN_v1.png`…, `chrNNN_p1.png`…, `chrNNN_p1_v1.png`…;
  - search order: `UNI2-IM\Assets\BasePals` → enabled add-ons' `BasePals` → `UNI2-IM\Packs\<folder>\BasePals`
    → embedded resources;
  - no PNG validation; bytes are accepted as-is and cached per lookup.
  Details are in [asset-packs.md](../improvement-mod/asset-packs.md).
- **Shipped BasePals PNG structure (E-014):** 30 files (`chr000`–`chr027`, `chr027_p1`,
  `chr027_p1_v1`), 88,769–163,665 B, all 1,500×1,300 8-bit indexed (PNG color type 3), `PLTE`
  768 B, `tRNS` 1 B (`00`), 256 distinct indices, zero CRC errors. The 29 `pHYs` chunks are
  3780×3780 unit 1; `sBIT` is `(8,8,8)` in 26; `iTXt` appears in `chr000`/`chr007`/`chr020`;
  `eXIf` is 14 B in 3 files.
- **Source audit:** `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`.
  `PngPalette::Write` has no callers in the pinned tree; `Recolour` is called only from
  `PaletteWindow.cpp:105` and `Read` from `PaletteWindow.cpp:1238`.
- **What BasePals PNGs mean** (sheet layout, swatches, thumbnails, runtime effects) is still
  **UNKNOWN** (Q-10); the runtime palette memory/editor and online sharing protocol are not fully
  audited.

## Open questions

- Q-05: What is the `.pal` binary layout and runtime slot/costume mapping?
- Q-10: What are the `BasePals` PNG sheets and how do they relate to palettes?
- How does online palette sharing work (protocol, data format, which module code paths)?

All are tracked in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003, E-014
- `src/Core/Config/FeatureCatalog.cpp:12`; `src/Core/Config/settings.def:291`; `src/Core/Config/default_ini.h:215`
- `src/Core/Config/Features.cpp:21`
- `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`
- `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270`
- `wiki/Palettes.md` (documentation claim)
- `schemas/resource-formats/pal.json`
