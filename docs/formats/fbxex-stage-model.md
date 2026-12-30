# Stage model container (`bg.fbx.bin` / `fbxex`)

**Status: UNKNOWN.** UNI2-IM's wiki describes stage models as `bg.fbx.bin` files in a
French-Bread container called `fbxex`. This project has observed the stage-related entry names
in the installed archives, but has **not** independently verified the container layout or any
conversion path.

- Registry metadata: [`fbxex-stage-model.json`](../../schemas/resource-formats/fbxex-stage-model.json)
- Tooling: none (no parser, validator, extractor or converter).

## What the UNI2-IM wiki claims (documentation claim only)

From `wiki/Stage-models.md` at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`:

- A stage is a folder `bg\bgNNN` with loose files: `bg.fbx.bin` (3D model in the `fbxex`
  container), `*.dds` textures (DXT1/DXT3/DXT5, no mipmaps), `object.txt` (2D object layer),
  `*.pat` (sprite sheet), `stage_color.img` and related files.
- The page describes `fbxex` blocks (texture, material, node, anime), a vertex format and
  animation tracks, and says the mod can rebuild the shipped stages byte for byte.

None of these details has been verified by this project. They are recorded as leads and as a
research question (Q-07), not as facts.

## What is confirmed from the installed game

From the `d/` inventory ([evidence-log.md](../research/evidence-log.md) E-002, E-003):

- There is **no loose `bg/` directory** in the game root; stage files are entries inside the
  `d/` archives.
- The top-level `bg` folder contains **899** archive entries.
- Stage-related entry names found in the archives include `bg.fbx.bin`, `bg.fbx`,
  `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` and `BgList_str.txt`.
- **7** archive entries end in `.fbx`, under `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`,
  `bg\bg027`, `bg\bg028` and `bg\bg090`.

**Discrepancy note:** the wiki's "stage is a loose folder `bg\bgNNN`" describes at most a mod
override layout (`UNI2-IM\Mods\bg\bgNNN` or a pack) or an extracted working copy; in the
installed game the files are archive entries. See D-12 in
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## What is not known

- Whether the `fbxex` description in the wiki matches the actual `bg.fbx.bin` bytes.
- Container header/magic, block directory, versioning, endianness, compression.
- Vertex/index/material/texture/animation layouts and how `bg.fbx`, `bg.fbx.json` and
  `object.txt` relate to `bg.fbx.bin`.
- Whether `.fbx` entries are standard FBX or another engine format.
- Texture formats of stage `.dds` entries (the PAT atlases documented in [dds.md](dds.md) are a
  different evidence set).
- Any runtime acceptance of a rebuilt model.

## How to investigate (planned, read-only)

1. Extract a few `bg.fbx.bin` and `.fbx` entries read-only to a temporary directory; record
   sizes and hashes (aggregate only).
2. Check the first bytes for the `fbxex` magic and compare block counts/sizes against the wiki's
   description.
3. Inspect `object.txt` and `bg.fbx.json` as text to understand references to `.pat` and `.dds`.
4. Only if the layout is verified on multiple stages should a format page, registry confidence
   and parser be updated.

Tracked as Q-07 in [open-questions.md](../research/open-questions.md). For UNI2-IM's own stage
handling, see [stages/README.md](../stages/README.md).

## Sources

- `wiki/Stage-models.md` (documentation claim)
- `docs/research/evidence-log.md` E-002, E-003
- `schemas/resource-formats/fbxex-stage-model.json`
