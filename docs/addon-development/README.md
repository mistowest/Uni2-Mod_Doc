# Add-on development

Practical, source-grounded notes for writing add-ons for **UNI2-Improvement-Mod (UNI2-IM)** at
the pinned commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). This page is a guide to the
verified integration points; the authoritative details and line citations are in
[addons.md](../improvement-mod/addons.md), [lua-api.md](../improvement-mod/lua-api.md),
[native-api.md](../improvement-mod/native-api.md), [modules.md](../improvement-mod/modules.md),
[asset-packs.md](../improvement-mod/asset-packs.md) and
[distribution-and-updates.md](../improvement-mod/distribution-and-updates.md).

**Confidence:** the manifest keys, paths, module tokens, API registrations and loading rules
below are **CONFIRMED (source)**. No add-on in this repository has been executed in the game;
runtime behaviour, most Lua argument/return contracts and native callback threading are
**UNKNOWN** and must be tested by the author.

> **Licence boundary.** UNI2-IM is GPL-3.0. This repository is MIT and does not ship UNI2-IM
> headers or code. If you compile a native add-on against `AddonApi.h`, obtain that header from
> UNI2-IM and comply with its licence and any obligations that apply to your add-on.

## Choose the add-on shape

| Shape | Manifest keys | What it does | Runtime notes |
|---|---|---|---|
| Lua add-on | `Entry` or `Script` | Runs a Lua 5.4 script with the global `uni2` API. | Lua scripts can be reloaded by the manager; module activation still happens only before startup freeze. |
| Native add-on | `Native` or `Dll` | Loads a 32-bit x86 DLL exporting `UNI2_AddonInit` (and optional `UNI2_AddonShutdown`). | Requires restart; no sandbox; API version is 7. |
| Module enabler | `Modules`, `Module` or `EnablesModule` | Requests one or more of the 14 feature modules before freeze. | In-memory only; does not edit `Modules.ini`; restart to change. |
| Asset pack | Conventional folders (`BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`) | Contributes assets discovered from enabled add-on folders. | The `Assets = ...` key is display-only (D-04). Restart after changing assets. |
| Combination | Any of the above | Lua and/or native entry plus modules and/or assets. | If both `Entry` and `Native` are declared, Lua loads first and native loads only if Lua succeeded. |

## Folder and manifest

An add-on is a direct subfolder of `UNI2-IM\Addons\` containing `addon.ini`:

```text
UNI2-IM/Addons/my-addon/
  addon.ini
  main.lua              # if Entry = main.lua
  my-addon.dll          # if Native = my-addon.dll (x86)
  BasePals/             # optional
  Patches/              # optional
  StageIcons/           # optional
  Shaders/              # optional
```

### Minimal Lua add-on manifest (synthetic)

```ini
[Addon]
Id = my-lua-addon
Name = My Lua Add-on
Version = 1.0.0
Author = Your Name
Description = What it does.
Entry = main.lua
```

### Minimal native add-on manifest (synthetic)

```ini
[Addon]
Id = my-native-addon
Name = My Native Add-on
Version = 1.0.0
Native = my-native-addon.dll
```

### Minimal module/asset add-on manifest (synthetic)

```ini
[Addon]
Id = my-stage-pack
Name = My Stage Pack
Version = 1.0.0
Modules = Stages
Assets = StageIcons
```

Remember that `Assets` is descriptive only: files are found by directory convention in any
enabled add-on. `Modules = Stages` requests the `Stages` module in memory for that launch.

### Manifest rules to respect

- Only the `[Addon]` section is read by `AddonManifest::Parse` (`src/Addons/AddonManifest.cpp:75-138`).
  Other sections are ignored there; `[AddonSettings]` is handled separately.
- `Id` must be 1–64 characters, not `.`/`..`, with no bytes ≤ 0x20 or ≥ 0x7f and none of
  `| [ ] / \ :`. An invalid or missing id falls back to the folder name.
- `Entry`/`Script` and `Native`/`Dll` are resolved relative to the add-on folder with containment
  checks that reject absolute paths, `..` segments and escaping reparse targets
  (`src/Addons/AddonPaths.cpp:69-129`).
- Module tokens are split on whitespace, comma, `|` or `;` and matched case-insensitively against
  the 14 catalogue keys. `Id_Training`-style enum names are not valid tokens.
- A missing `Name` falls back to the id.

## Module activation rules

- Add-on module activation runs **before** modules are frozen; `Features::EnableTransient` only
  changes the in-memory flag and never writes `Modules.ini` (`Features.cpp:60-82`).
- After freeze, `IsLoaded` returns the frozen snapshot; toggling a module at runtime requires a
  restart to affect loaded behaviour (`Features.cpp:98-145`).
- Streamer mode suppresses eight modules at freeze, including add-on-enabled ones: `Music`,
  `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`.
- Disabling an add-on does not switch modules off in `Modules.ini`; treat restart as required
  (D-05).
- Unknown module tokens are ignored.

## Lua add-ons

- Lua 5.4 is embedded. The binding files register a global `uni2` table with root functions and
  the subtables listed in [lua-api.md](../improvement-mod/lua-api.md): `config`, `fs`, `mem`,
  `game`, `steam`, `replay`, `http`, `draw`, `music`, `image`, `ui`, `drop`, `codec`, `sound`,
  `rml`, `ws`, `missions`, `training` and `offsets`.
- The audit confirms **names and table membership** from the registration tables. It did **not**
  audit argument types, return values, error behaviour or threading for each function. Do not
  treat the guide's short list as complete: `MODDING_GUIDE.md` omits functions such as
  `mem.write_u16`/`write_u8`, compact replay helpers and many `ui` functions (D-02).
- `uni2.mem` functions read and write process memory and `uni2.http` performs network requests;
  both are powerful and unsafe if misused. There is no sandbox.
- `uni2.fs.write` writes files as the game process; keep test runs isolated and never target the
  game's original files.
- `uni2.on` event names in the guide (`frame`, `hud`, `game_started`, `game_ended`, `shutdown`)
  are documentation claims; handler semantics were not audited.

This foundation does not ship a tested Lua add-on example because the per-function contracts were
not verified. When writing one, inspect the corresponding `LuaBindings*.cpp` implementation at
the pinned commit and test in a controlled game installation.

## Native add-ons

- The game is 32-bit x86 (`uni2.exe` PE machine `0x14c`). The DLL must match that architecture and
  `__stdcall` calling convention.
- Exports: required `UNI2_AddonInit(const Uni2AddonHost*, const char* addonDir)` returning `bool`;
  optional `UNI2_AddonShutdown()`.
- The host table is API version **7**, not the v2 described in `MODDING_GUIDE.md` (D-01). Check
  `host->apiVersion` against the version your add-on actually needs.
- The loader calls `LoadLibraryA` and then `UNI2_AddonInit`; it does not pre-check your required
  version. If `UNI2_AddonInit` is missing or returns `false`, the add-on fails and the module is
  freed.
- The host struct has 66 fields covering logging, rendering handles, memory/signatures, callbacks,
  UI helpers, hooks, game state, Steam/replay, config, netplay/spectate and display/input. See
  [native-api.md](../improvement-mod/native-api.md) for the field list and the illustrative
  (untested) skeleton.
- Callback threading, lifetime of pointers, shutdown timing and hook safety were **not** audited
  or tested. Hooks and memory writes can crash the game or corrupt state.

## Asset folders

Put files under the conventional folder in the add-on directory; they are loaded from every
enabled add-on in persisted order:

| Folder | Expected content | Limits and notes |
|---|---|---|
| `BasePals/` | `chrNNN.png`, `chrNNN_v1.png`…, `chrNNN_p1.png`…, `chrNNN_p1_v1.png`… | Characters 0–127, sets 0–3, revisions 0–3. No PNG validation; first source wins; cached per lookup. |
| `Patches/` | Top-level `*.pack` files | Pack id is the full file name; duplicates first-wins; scanned once; internal format not audited. |
| `StageIcons/` | Exactly `stage-icons.pack` | Magic `SICN`, version 1, header stamp/count and card directory; scanned once. |
| `Shaders/` | `.hlsl`, `.ps`, `.fx`, `.slang`, `.glsl`, `.frag`, `.fsh` | Add-on folder is a **seed**: copied once into `UNI2-IM\Shaders` and never overwritten; runtime scans only `UNI2-IM\Shaders`. |

See [asset-packs.md](../improvement-mod/asset-packs.md) for exact search order and validation.

## Packaging and publishing

1. Put `addon.ini` at the root of the add-on folder (or one shared top-level ZIP folder; the
   loader strips it and searches to depth 2).
2. Publish a GitHub Release with a ZIP asset and an `addon-manifest.json` (or fallback
   `manifest.json`) describing the release asset and SHA-256. GitHub installs resolve the latest
   release manifest and a release ZIP; **there is no `main` branch zipball fallback** (D-06).
3. Direct URLs and Google Drive links work only for ZIP archives and always trigger the warning
   `"Direct archive download without a signed release manifest or SHA-256 checksum."` and a user
   confirmation (D-11).
4. Listing in the upstream `addons/catalog.json` is a packaging input for future official asset
   bundles, not the live store catalog (D-07).
5. Installed add-ons may receive `.addon-source.json` (`url`, `tag`, `version`, `sha256`, `source`,
   `id`) from the loader/store. Do not hand-edit it unless you know how the updater will compare
   it.
6. Archive hygiene matters: unsafe entry paths (absolute, drive colon, `..`, control characters,
   reserved Windows device names) are hard errors; executable/script/native files trigger
   confirmation warnings. There is no code signing.

## Testing checklist for authors

- Test on a copy or with backups; never edit files in `d/` and keep extracted game assets outside
  any repository you publish.
- Restart the game after changing modules, native DLLs, `addon.ini` or asset folders; Lua reload
  does not re-run module activation and does not unload native plugins.
- Check that a module you rely on is actually enabled in `UNI2-IM\Config\Modules.ini` (fresh vs.
  repaired defaults differ; D-10) and not suppressed by streamer mode.
- For native add-ons, verify the DLL is x86, exports `UNI2_AddonInit`, checks `apiVersion`, and
  returns `false` cleanly on unsupported hosts.
- For Lua add-ons, verify each `uni2` call against the pinned source and the target UNI2-IM version;
  names can change between versions.
- Never include game assets or extracted data in a published add-on unless you have the right to
  distribute them.

## Known guide/source discrepancies relevant to authors

| ID | Summary |
|---|---|
| D-01 | Native API is version 7 in source; guide says v2. |
| D-02 | Guide's Lua reference omits/misstates functions. |
| D-03 | Guide lists 7 of 14 module keys. |
| D-04 | `Assets = ...` in `addon.ini` is display-only. |
| D-05 | Disabling an add-on does not switch modules off or unload assets immediately. |
| D-06 | GitHub installs require a release manifest/ZIP; no `main` zipball fallback. |
| D-07 | `addons/catalog.json` is a packaging input, not the live store catalog. |
| D-11 | Direct/Drive downloads require ZIP and show an unsigned-download warning. |

Full details and line references: [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).
