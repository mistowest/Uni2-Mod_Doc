# Stage model container (`bg.fbx.bin` / `fbxex`)

**Status: UNKNOWN (structural observations only).** UNI2-IM's wiki describes stage models as
`bg.fbx.bin` files in a French-Bread container called `fbxex`. The 0.4.0 read-only survey parsed
all 29 installed `bg.fbx.bin` entries structurally and compared them with `bg.fbx.json` (E-017),
and surveyed all `.img` entries (E-018), but conversion/runtime behaviour and byte-for-byte
rebuild are **not** verified. No parser/tooling is registered and the registry entry remains
`unknown`.

- Registry metadata: [`fbxex-stage-model.json`](../../schemas/resource-formats/fbxex-stage-model.json)
- Tooling: none (no parser, validator, extractor or converter).

## What the UNI2-IM wiki claims (documentation claim only)

From `wiki/Stage-models.md` at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`:

- A stage is a folder `bg\bgNNN` with loose files: `bg.fbx.bin` (3D model in the `fbxex`
  container), `*.dds` textures (DXT1/DXT3/DXT5, no mipmaps), `object.txt` (2D object layer),
  `*.pat` (sprite sheet), `stage_color.img` and related files.
- The page describes `fbxex` blocks (texture, material, node, anime), a vertex format and
  animation tracks, and says the mod can rebuild the shipped stages byte for byte.

The structural survey confirms part of this description and leaves the rest unverified (D-12).

## Structural observations (E-017, E-018)

- **29** stage directories contain `bg.fbx.bin`: `bg001`–`bg028` and `bg090` (229,909,212 B total;
  min 549,192, max 16,314,292), alongside 29 `bg.fbx.json` files (400,797,525 B).
- Every `bg.fbx.bin` starts with magic `fbxex\0\0\0` followed by 8 zero bytes (16-byte header
  `66627865780000000000000000000000` in 29/29), contains 4 blocks and has no trailing bytes; all
  29 parse cleanly in the external survey script.
- Aggregate totals: 691 textures, 5,516 materials, 6,634 nodes, 6,634 anime records, 1,425,937
  anime frames, 1,600 multi-frame records, 5,325 meshes, 5,516 submeshes, 5,516 submesh material
  references, 2,562,679 vertices, 3,455,685 indices and 93,772 material floats (17 per material).
  Node types 0 = 1,309 / 1 = 5,325; blend mode 0 = 3,868 / 1 = 1,457; alpha flag 0 = 5,299 /
  1 = 26.
- UNI2-IM source defines the 17 material floats as `DiffuseColor[0..3]`, `AmbientColor[4..7]`,
  `SpecularColor[8..11]`, `EmissiveColor[12..15]` and `Shininess[16]`
  (`src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`, `FbxExReader.cpp:150-166`,
  `FbxExWriter.cpp:109-117`, `FbxExWriter.h:10,31-36`). In the survey, slots 3/7/11/15 contain
  only 0.0/1.0; slots 0–2 range 0.0699782–1; 4–6 are 0 in 3,352 and 1 in 4; 8–10 are 0 in 4,178
  and 1 in 80; 12–14 are 0 in 5,483 with max 0.125193; slot 16 is 0 in 1,880 with max 50.
- Binary-vs-JSON check: 29/29 counts, block order, texture names, node types, blend/alpha
  histograms and per-anime frame lists match `bg.fbx.json`. Material value hashes differ in 6
  stages (`bg010`, `bg013`, `bg014`, `bg019`, `bg023`, `bg028`) only because the JSON stores
  rounded decimals while the binary stores float32; maximum absolute difference is ≈3.6×10⁻⁸
  (effectively equal). This is a **structural comparison, not an independent byte-for-byte
  rebuild**.
- 39 texture entries reference names not present as stage files (including two empty names in
  `bg010`/`bg025`); 204 material texture references are not stage files (199 in `bg020`, 3 in
  `bg010`, 2 in `bg025`).
- Stage-directory files: `.dds` 735 (DXT1 443, DXT5 270, DXT3 22), `.bin` 29, `.json` 29, `.img`
  81, `.pat` 4, `.txt` 5, `.png` 2, `.fbx` 7. The seven `.fbx` entries are ASCII FBX
  (`; FBX 6.0` or `; FBX 7.0` prefix), not binary Kaydara FBX.
- **`.img` entries (E-018):** all 84 installed `.img` entries (2,197,160 B; min 24, max 32,788)
  begin with five LE i32 `(0, 7, 2, dword3, dword4)`; payload size `20 + dword3*dword4*4` matches
  84/84. 81 files are in 27 stage directories (three per stage: `stage_bokashi_alpha.img`,
  `stage_color.img`, `stage_specular.img`); `bg027` and `bg028` have `bg.fbx.bin` but no `.img`;
  `bg\bg65535` has three `.img` (`stage_bokashi_alpha.img` 24 B `(1,1)`, `stage_color.img`
  32,788 B `(4096,2)`, `stage_specular.img` 28 B `(1,2)`) and no `bg.fbx.bin`/`bg.fbx.json`.
  UNI2-IM `src/Game/Stages/StageArchive.cpp:67-72` lists the `.img` magic as
  `"\0\0\0\0\x07\0\0\0"` (length 8), checked by `MagicFor :101-112` and `MagicOk :1879-1893`;
  `Take`/`MbtlSource :270-315`; `StageMbtlIndex.inc` lists three `.img` per stage.

## Discrepancy and remaining unknowns

**Discrepancy note:** the wiki's "stage is a loose folder `bg\bgNNN`" describes at most a mod
override layout (`UNI2-IM\Mods\bg\bgNNN` or a pack) or an extracted working copy; in the
installed game the files are archive entries inside `d/`. In addition, 29 directories carry
`bg.fbx.bin` (including `bg090`), while the wiki claims "28 shipped stages". See D-12 in
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

Still **UNKNOWN**:

- Conversion/runtime behaviour, rendering and animation playback of the container blocks.
- Meaning of the 39 missing texture names and 204 non-stage material texture references, and of
  the empty texture names.
- Meaning of `.img` `dword3`/`dword4`, pixel interpretation and engine use (Q-15).
- Whether a rebuilt `bg.fbx.bin` is accepted or matches the original byte-for-byte.
- What `object.txt`, `bg.fbx`, `bg.fbx.json` and other stage files contain/mean beyond the
  structural JSON match.

## Remaining work (read-only first)

1. Audit UNI2-IM's stage readers/writers (`FbxExReader.cpp`, `FbxExWriter.cpp`,
   `FbxToFbxEx.cpp`, `StageArchive.cpp`) and document only source-confirmed fields.
2. Build an independent parser/test only after the layout is fully specified and synthetic
   fixtures are possible; keep registry confidence `unknown` until then.
3. Byte-for-byte rebuild and runtime acceptance require explicit tests and controlled in-game
   runs outside this repository's read-only toolkit.

Tracked as Q-07 and Q-15 in [open-questions.md](../research/open-questions.md). For UNI2-IM's own
stage handling, see [stages/README.md](../stages/README.md).

## Sources

- `wiki/Stage-models.md` (documentation claim)
- `src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`
- `src/Game/Stages/FbxExReader.cpp:150-166`; `FbxExWriter.cpp:109-117`; `FbxExWriter.h:10,31-36`
- `src/Game/Stages/StageArchive.cpp:67-72,101-112,270-315,1879-1893`
- `docs/research/evidence-log.md` E-002, E-003, E-017, E-018, E-020
- `schemas/resource-formats/fbxex-stage-model.json`
