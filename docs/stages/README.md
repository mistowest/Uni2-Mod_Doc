# Stages

Stage files live in the `d/` archives under `bg\bgNNN`. UNI2-IM has a `Stages` module, a stage
card pack and stage-list overrides. The 3D model container (`fbxex` / `bg.fbx.bin`) is
**UNKNOWN** (structural observations only; no parser/tooling), and `.img` runtime semantics are
unverified.

## What is confirmed

### Game inventory and structural surveys

From [evidence-log.md](../research/evidence-log.md) E-002, E-003 and the 0.4.0 surveys:

- The top-level `bg` folder contains **899** archive entries.
- There is **no loose `bg/` directory** in the game root; stage files are archive entries.
- Stage-related entry names observed: `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`,
  `stage_color.img`, `BgList.txt`, `BgList_str.txt`.
- **7** archive entries end in `.fbx`: under `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`,
  `bg\bg027`, `bg\bg028`, `bg\bg090`. All seven are ASCII FBX (`; FBX 6.0`/`7.0` prefix), not
  binary Kaydara FBX (E-017).
- **29** stage directories (`bg001`–`bg028`, `bg090`) contain `bg.fbx.bin` and `bg.fbx.json`.
  All 29 binaries start with `fbxex\0\0\0` + 8 zero bytes, contain 4 blocks and parse cleanly in
  the external survey; counts/order/texture names/node types/blend/alpha/anime frames match the
  JSON in 29/29 (material float values match up to JSON decimal rounding in 6 stages). Totals:
  691 textures, 5,516 materials, 6,634 nodes, 1,425,937 anime frames, 5,325 meshes, 2,562,679
  vertices. This is a structural check, **not** an independent byte-for-byte rebuild (E-017).
- Stage-directory files include 735 `.dds` (DXT1 443, DXT5 270, DXT3 22; no stage DDS has
  `mipmap_count > 1`), 81 `.img`, 4 `.pat`, 5 `.txt`, 2 `.png` (E-016, E-017).
- **84 `.img` entries** (2,197,160 B) all begin with five LE i32 `(0, 7, 2, dword3, dword4)`;
  payload length `20 + dword3*dword4*4` matches 84/84. 81 files are in 27 stage directories
  (three per stage: `stage_bokashi_alpha.img`, `stage_color.img`, `stage_specular.img`);
  `bg027` and `bg028` have `bg.fbx.bin` but no `.img`; `bg\bg65535` has three `.img` and no
  `bg.fbx.bin`/`bg.fbx.json`. UNI2-IM `StageArchive.cpp:67-72` checks the first 8 bytes as magic
  (`"\0\0\0\0\x07\0\0\0"`); runtime meaning of the size dwords and pixels is **UNKNOWN** (E-018,
  Q-15).
- No stage parser or writer is provided by this toolkit; `bg.fbx.bin`/`fbxex` registry metadata
  stays `unknown` with empty tooling (Q-07).

### UNI2-IM source

- **Module `Stages`:** "Added and hidden stages, stage cards and the random stage pick."
  (`src/Core/Config/FeatureCatalog.cpp:13`). Repair default 0; fresh default 1
  (`src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`). Suppressed by
  streamer mode (`src/Core/Config/Features.cpp:22`).
- **File Mod layers:** when `Stages` is loaded, `BgListOverride::Layer` contributes a stage-list
  override, and `ModPacks` adds a BGM override/character roster layer
  (`src/Game/Files/ModFiles.cpp:511-518`). User `UNI2-IM\Mods` sits above mod packs
  (`ModFiles.cpp:484-530`).
- **StageIcons asset pack:** `src/Game/Stages/StageIcons.cpp:21-30,91-177` loads exactly
  `StageIcons\stage-icons.pack` from `UNI2-IM\Assets` or enabled add-ons (else an embedded
  `STAGEICONS` resource). The file starts with magic `SICN`, version 1, a stamp at +8, a count at
  +12, and card entries of 1-byte key length + key + `uint32` offset + `uint32` size. See
  [asset-packs.md](../improvement-mod/asset-packs.md).
- **Stage model wiki description:** `wiki/Stage-models.md` describes `bg.fbx.bin` in an `fbxex`
  container, `.dds` textures, `object.txt` and `.pat` files. Structural parts are confirmed
  above; conversion/runtime behaviour remains a documentation claim. See
  [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md) and D-12.

### UNI2-IM wiki claims (documentation only)

From `wiki/Stages.md` and `wiki/Stage-models.md` at the pinned commit:

- The stage picker is built from `BgSelectList` in `BgList.txt`; two shipped stages are hidden
  and can be enabled through the mod.
- Both tabs write to `UNI2-IM\Mods\bg`; the game reads its stage list once at startup, so changes
  need a restart.
- A stage is a folder `bg\bgNNN` with loose files (`bg.fbx.bin`, `*.dds`, `object.txt`, `*.pat`,
  `stage_color.img`).

The "loose folder" wording conflicts with the installed layout (archive entries in `d/`); it
applies at most to mod overlay folders or extracted copies (D-12). The wiki's "28 shipped
stages" also does not match the 29 directories with `bg.fbx.bin` (including `bg090`). These
claims were not runtime-tested here.

## What is not known

- Conversion/runtime behaviour of `fbxex` / `bg.fbx.bin` (Q-07), including 39 texture entries and
  204 material texture references that do not name stage files.
- What `bg.fbx`, `bg.fbx.json`, `object.txt`, `BgList.txt` and `BgList_str.txt` mean beyond the
  structural JSON agreement; `.img` size/pixel semantics (Q-15).
- Whether a rebuilt stage model or stage list would be accepted by the game.

## Working with stage files today

```bash
# Locate stage entries via the scan JSON
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json

# Extract one entry (example virtual path; verify against the scan first)
uni2-mod-doc archive extract-path "/path/to/game/d" 'bg/bg028/bg.fbx.bin' /tmp/uni2/bg.fbx.bin
```

With `UNI2_GAME_DIR` set (see `.env.example`), omit the `d/` argument. Extraction is a byte
copy; keep stage assets outside the repository. There is no stage model parser, converter, stage
list editor or repacker in this toolkit.

## Sources

- `docs/research/evidence-log.md` E-002, E-003, E-016, E-017, E-018, E-020
- `src/Core/Config/FeatureCatalog.cpp:13`; `src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`
- `src/Core/Config/Features.cpp:22`
- `src/Game/Files/ModFiles.cpp:484-530`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `src/Game/Stages/StageArchive.cpp:67-72,101-112,270-315,1879-1893`
- `wiki/Stages.md`, `wiki/Stage-models.md` (documentation claims)
- [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
