# Stages

Stage files live in the `d/` archives under `bg\bgNNN`. UNI2-IM has a `Stages` module, a stage
card pack and stage-list overrides. The 3D model container (`fbxex` / `bg.fbx.bin`) is
**UNKNOWN** here.

## What is confirmed

### Game inventory

From [evidence-log.md](../research/evidence-log.md) E-002, E-003:

- The top-level `bg` folder contains **899** archive entries.
- There is **no loose `bg/` directory** in the game root; stage files are archive entries.
- Stage-related entry names observed: `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`,
  `stage_color.img`, `BgList.txt`, `BgList_str.txt`.
- **7** archive entries end in `.fbx`: under `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`,
  `bg\bg027`, `bg\bg028`, `bg\bg090`.
- No stage file contents were parsed by this project; `bg.fbx.bin` and `.fbx` layouts are
  **UNKNOWN** (Q-07).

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
  container, `.dds` textures, `object.txt` and `.pat` files. This is a documentation claim only;
  see [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md).

### UNI2-IM wiki claims (documentation only)

From `wiki/Stages.md` and `wiki/Stage-models.md` at the pinned commit:

- The stage picker is built from `BgSelectList` in `BgList.txt`; two shipped stages are hidden
  and can be enabled through the mod.
- Both tabs write to `UNI2-IM\Mods\bg`; the game reads its stage list once at startup, so changes
  need a restart.
- A stage is a folder `bg\bgNNN` with loose files (`bg.fbx.bin`, `*.dds`, `object.txt`, `*.pat`,
  `stage_color.img`).

The "loose folder" wording conflicts with the installed layout (archive entries in `d/`); it
applies at most to mod overlay folders or extracted copies (D-12). These claims were not
runtime-tested here.

## What is not known

- The `fbxex` / `bg.fbx.bin` container layout and conversion (Q-07).
- What `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` and
  `BgList_str.txt` contain and how they reference each other.
- Texture formats used by stage `.dds` entries (PAT atlas DDS is a separate evidence set).
- Whether a rebuilt stage model or stage list would be accepted by the game.

## Working with stage files today

```bash
# Locate stage entries via the scan JSON
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json

# Extract one entry (example virtual path; verify against the scan first)
uni2-mod-doc archive extract-path "/path/to/game/d" 'bg/bg028/bg.fbx.bin' /tmp/uni2/bg.fbx.bin
```

Extraction is a byte copy; keep stage assets outside the repository. There is no stage model
parser, converter, stage list editor or repacker in this toolkit.

## Sources

- `docs/research/evidence-log.md` E-002, E-003
- `src/Core/Config/FeatureCatalog.cpp:13`; `src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`
- `src/Core/Config/Features.cpp:22`
- `src/Game/Files/ModFiles.cpp:484-530`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `wiki/Stages.md`, `wiki/Stage-models.md` (documentation claims)
- [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
