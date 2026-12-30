# Asset packs (BasePals, Patches, StageIcons, Shaders)

Besides Lua/native add-ons, UNI2-IM loads four kinds of **asset packs** from
`UNI2-IM\Assets\<Type>` and from every enabled add-on folder. Asset discovery is by directory
convention; the `Assets = ...` key in `addon.ini` is stored and displayed only and does **not**
gate loading (D-04; `src/Addons/AddonManifest.cpp:131-132`; `src/ModLoader/LoaderUi.cpp:613-614`).

**Confidence:** CONFIRMED (source) for paths, naming rules, search order, validation and caching
at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. The internal format of `.pack` files, the
PNG contents and actual rendered results are not verified here.

## Search order and caching

`AddonManager::EnabledFolders()` returns every enabled add-on folder in persisted order,
independent of the manifest's `Modules` or `Assets` text (`src/Addons/AddonManager.cpp:877-886,941-957,1324-1330`).

Each consumer prefers the main asset folder first, then enabled add-ons in order, then embedded
resources compiled into `dinput8.dll` (when `UNI2_IM_FULL_EMBEDS` is enabled):

| Consumer | Search order |
|---|---|
| BasePals | `UNI2-IM\Assets\BasePals` → each enabled add-on's `BasePals` → `UNI2-IM\Packs\<folder>\BasePals` → embedded RCDATA |
| Patches | `UNI2-IM\Assets\Patches` → each enabled add-on's `Patches` → embedded `PATCHPACK` |
| StageIcons | `UNI2-IM\Assets\StageIcons\stage-icons.pack` → each enabled add-on's `StageIcons\stage-icons.pack` → embedded `STAGEICONS` |
| Shaders | `UNI2-IM\Assets\Shaders` + each enabled add-on's `Shaders` → copied once into `UNI2-IM\Shaders`; runtime scans only `UNI2-IM\Shaders` |

Caching:

- BasePals caches each lookup per `(character, set, revision)` (`BasePals.cpp:143-176`).
- Patches and StageIcons scan once per process (`BundledPack.cpp:107-123`; `StageIcons.cpp:173-177`).
- Shader examples are installed once per version stamp (`ShaderPack.cpp:456-491`).

**Restart after changing asset files.** Live removal or replacement is not reliable because of
these caches. Only Lua scripts have a hot-reload path.

## BasePals

Source: `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105,109-176`.

BasePals are PNG images looked up by character number, set and revision. Limits:

| Dimension | Range | Notes |
|---|---|---|
| Character | 0–127 (`kMaxChara 128`) | 3-digit zero-padded number. |
| Set | 0–3 (`kMaxSets 4`) | Set 0 is the base character set. |
| Revision | 0–3 (`kMaxRevisions 4`) | Revision 0 is current. |

File naming (lower-case for disk files):

| Set | Revision | File name |
|---:|---:|---|
| 0 | 0 | `chrNNN.png` |
| 0 | 1–3 | `chrNNN_v1.png` … `chrNNN_v3.png` |
| 1–3 | 0 | `chrNNN_p1.png` … `chrNNN_p3.png` |
| 1–3 | 1–3 | `chrNNN_p1_v1.png` … (set suffix then revision suffix) |

Examples: `chr002.png`, `chr002_v2.png`, `chr002_p1.png`, `chr003_p2_v1.png`.

Embedded resource names use the same stems in upper case (`CHR002`, `CHR002_V2`, `CHR002_P1`,
`CHR003_P2_V1`) as `RT_RCDATA`.

Rules and limits:

- Files are read whole; empty files are ignored (`:50`). There is **no PNG magic, dimension or
  size validation** in this code; any non-empty bytes are accepted.
- `UNI2-IM\Packs\<folder>\BasePals` is scanned one folder level deep, skipping dot-folders
  (`:58-85`).
- The first existing source wins; there is no merging across layers.
- What the PNG contains (sheet layout, swatches, thumbnails) is **UNKNOWN** here; see
  [open-questions.md](../research/open-questions.md) Q-10.

## Patches

Source: `src/Game/Patches/BundledPack.cpp:38-123`.

- Only top-level files matching `*.pack` directly inside `Patches\` are considered (no
  recursion).
- The pack ID is the full file name including `.pack`. Duplicate IDs are first-wins,
  case-insensitive (`:27-36,51-54`).
- Empty files are skipped (`:58-59`).
- Embedded packs are enumerated from `RT_RCDATA` resource type `PATCHPACK` (`:72-105`).
- The scan happens once (`g_scanned`); the pack's internal format is not audited here.

What these packs patch in the game is outside this project's verified evidence; see the
`GamePatches` module summary in [modules.md](modules.md).

## StageIcons

Source: `src/Game/Stages/StageIcons.cpp:21-30,91-177`.

- Exactly one file: `StageIcons\stage-icons.pack` (main assets first, then enabled add-ons,
  then embedded resource `STAGEICONS` named `"stage-icons"`).
- File must be at least 16 bytes and start with magic `SICN` and little-endian version `1`
  (`:138-143`). The header has a stamp at offset 8 and a card count at offset 12 (`:145,166`).
- Card entries after the 16-byte header are: 1-byte key length, key bytes, little-endian
  `uint32` offset, little-endian `uint32` size (`:148-164`). Out-of-bounds entries are skipped;
  truncated directories stop parsing.
- Loaded once per process (`:173-177`).
- How keys map to stages (the report describes lowercase `"<game-key>/<source>"`) and how cards
  are drawn were not runtime-tested here.

## Shaders

Sources: `src/D3D9/Post/BundledShaders.cpp:39-124`; `src/D3D9/Post/ShaderPack.cpp:21-28,109-154,456-499`;
`src/D3D9/Post/ShaderSource.cpp:17-27`.

Two stages:

1. **Seeding.** `BundledShaders::Scan` collects non-empty top-level files from
   `UNI2-IM\Assets\Shaders` and each enabled add-on's `Shaders` folder (plus embedded `SHADERS`
   resources). On refresh, `ShaderPack::InstallBundled` copies them into `UNI2-IM\Shaders` only
   if `UNI2-IM\Shaders\installed.txt` does not match the stamp `"<UNI2_IM_VERSION> packs 3"`,
   never overwriting existing files (`ShaderPack.cpp:463-487`).
2. **Runtime.** `ShaderPack` scans only `UNI2-IM\Shaders`, flat (no subfolders), with extensions
   `.hlsl`, `.ps`, `.fx`, `.slang`, `.glsl`, `.frag`, `.fsh`, sorted, capped at 64 packs
   (`kMaxPacks 64`; `ShaderPack.cpp:21,109-154`; `ShaderSource.cpp:17-25`). `.hlsl`/`.ps` are HLSL
   pixel shaders, `.fx` is parsed as ReShade-style source, and `.slang`/`.glsl`/`.frag`/`.fsh`
   are translated (`ShaderSource.cpp:17-25`).

An add-on's `Shaders\` folder is therefore a **seed**, not a live runtime directory. Editing a
file in an add-on's `Shaders` folder after the first install will not replace the copy already in
`UNI2-IM\Shaders`.

## `Assets` in `addon.ini` is display-only

`AddonManifest::Parse` stores `Assets` as a free-form string (`AddonManifest.cpp:131-132`). The
loader shows it in the add-on details (`LoaderUi.cpp:613-614`), but no asset consumer reads it.
Put files under the conventional `BasePals\`, `Patches\`, `StageIcons\` or `Shaders\` folders in
the add-on folder; they load as long as the add-on is enabled.

## Official assets and staged updates

- The loader can bootstrap the official asset bundle into `UNI2-IM\Assets` (see
  [distribution-and-updates.md](distribution-and-updates.md)).
- A core update stages assets under `UNI2-IM\Updater\stage\UNI2-IM\Assets`. At the next startup
  `StagedAssets::Install` moves them into `UNI2-IM\Assets` only if the staged `dinput8.dll`
  matches the installed DLL's size and last-write time (`src/Core/Boot/StagedAssets.cpp:20-34,57-74`).

## Asset hygiene

Do not copy game-derived PNGs, `.pack` files, shader dumps or other extracted assets into this
repository. `uni2-mod-doc docs check` rejects common asset extensions. See
[CONTRIBUTING.md](../../CONTRIBUTING.md) and [SECURITY.md](../../SECURITY.md).

## Sources

- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105,109-176`
- `src/Game/Patches/BundledPack.cpp:38-123`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `src/D3D9/Post/BundledShaders.cpp:39-124`
- `src/D3D9/Post/ShaderPack.cpp:21-28,109-154,456-499`
- `src/D3D9/Post/ShaderSource.cpp:17-27`
- `src/Core/Boot/StagedAssets.cpp:20-34,57-74`
- `src/Addons/AddonManifest.cpp:131-132`; `src/ModLoader/LoaderUi.cpp:613-614`
- `MODDING_GUIDE.md:283-303` (documentation claim, simplified; D-04)
