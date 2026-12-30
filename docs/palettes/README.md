# Palettes

Palette-related material in UNI2 splits into two separate topics: the game's `.pal` files (format
**UNKNOWN**) and UNI2-IM's palette features and PNG-based `BasePals` assets (source-confirmed
mod behaviour). Do not use one to infer the other.

## `.pal` files in the game

- **Status:** UNKNOWN.
- The installed `d/` inventory counts **114** archive entries ending in `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- No layout, header, entry encoding or relationship to characters/costumes has been verified.
- No parser, extractor or writer exists in this toolkit.
- Format stub: [formats/pal.md](../formats/pal.md).

UNI2-IM's wiki says `.pal` is the game's format written by Hantei-kun (`wiki/Palettes.md`,
documentation claim). Hantei-kun is treated as a community lead only; its licence was not
confirmed and no code or data was imported.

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
- **What BasePals PNGs contain** (sheet layout, swatches, thumbnails) is **UNKNOWN** (Q-10).
- **Runtime palette memory/editor** code was not audited for this foundation; only the module
  catalogue entry and BasePals consumer were checked.

## Open questions

- Q-05: What is the `.pal` binary layout?
- Q-10: What are the `BasePals` PNG sheets and how do they relate to palettes?
- How does online palette sharing work (protocol, data format, which module code paths)?

Both are tracked in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:12`; `src/Core/Config/settings.def:291`; `src/Core/Config/default_ini.h:215`
- `src/Core/Config/Features.cpp:21`
- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`
- `wiki/Palettes.md` (documentation claim)
- `schemas/resource-formats/pal.json`
