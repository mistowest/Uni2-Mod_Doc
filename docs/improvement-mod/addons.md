# Add-ons

UNI2-IM add-ons are folders under `UNI2-IM\Addons\`. A folder becomes an add-on when it contains
`addon.ini`. Depending on the manifest, an add-on can be a Lua script add-on, a native DLL
add-on, a module enabler, an asset pack, or a combination.

**Confidence:** CONFIRMED (source) at commit `0fb16f9d...` for discovery, manifest parsing,
activation and loading; runtime behaviour of scripts is outside this audit.

## Folder layout

```text
UNI2-IM/
  Addons/
    <folder>/
      addon.ini              required manifest
      <scripts>.lua          referenced by Entry/Script
      <native>.dll           referenced by Native/Dll
      BasePals/...           optional asset folders (see asset-packs.md)
      Patches/...
      StageIcons/...
      Shaders/...
      .addon-source.json     written by loader/updaters for installed add-ons
  Config/
    Addons.ini               [Addons] Order/Off (pipe-separated IDs)
```

- Root: `AddonManager::Root()` returns `GetModRootPath("Addons")` (`src/Addons/AddonManager.cpp:63,1017-1020`).
- Discovery (`AddonManager.cpp:907-958`): enumerates direct subfolders, skips dot entries and
  files, requires a readable `addon.ini`, parses it, and stores a record with a sanitized
  manifest id. Persisted order/off lists are keyed by manifest id, not folder name
  (`:931-935`).
- `[Addons] Order` and `[Addons] Off` are pipe-separated lists stored in `Config\Addons.ini`
  (`AddonManager.cpp:63-67,888-905`; routing at `src/Core/Config/ConfigLayout.cpp:27`).

## `addon.ini`

Parsed by `AddonManifest::Parse` (`src/Addons/AddonManifest.cpp:75-138`). Rules:

- Only the `[Addon]` section is read (case-insensitive; text before any section counts as inside).
  Other sections are ignored (`:81-103`). Lines starting with `;` or `#` are comments (`:92-93`).
  Keys are split at the first `=`; keys and values are trimmed (`:105-111`).
- `Id`: used only if valid; otherwise the containing folder name is used as fallback
  (`:77-78,113-114`). Valid ids are 1–64 chars, not `.` or `..`, and may not contain bytes
  `<= 0x20` or `>= 0x7f` or any of `| [ ] / \ :` (`:57-71`).
- `Name`: used if non-empty, else fallback id (`:78-79,115-116`).
- `Version`, `Author`: plain strings (`:117-120`).
- `Description` or `Note`: plain string (`:121-122`).
- `Entry` or `Script`: Lua entry script (`:123-124`). `IsLua()` is true when non-empty.
- `Native` or `Dll`: native DLL name (`:125-126`). `IsNative()` is true when non-empty.
- `Url`: stored (`:127-128`); the loader uses it as a fallback source URL when
  `.addon-source.json` lacks one.
- `Modules`, `Module` or `EnablesModule`: token lists appended together (`:129-130`); tokens are
  separated by whitespace, comma, `|` or `;` (`:34-55`). `IsModule()` is true when non-empty.
- `Assets`: stored as a free-form string (`:131-132`). **It does not control asset loading**; see
  D-04 in [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).
- `[AddonSettings]`-style settings are parsed separately by `AddonSettings::Parse` (`:135`).

Manifest type predicates are declared in `src/Addons/AddonManifest.h:8-27`.

### Example (synthetic)

```ini
[Addon]
Id = example-lua-addon
Name = Example Lua Add-on
Version = 1.0.0
Author = Example Author
Description = Minimal example.
Entry = main.lua
Url = https://github.com/example/example-lua-addon
```

## Activation at startup

Source: `src/Addons/AddonManager.cpp:1022-1044`, `src/Core/Config/Features.cpp:60-82`,
`src/Core/Boot/dllmain.cpp:145-160`.

1. Before modules are frozen, `AddonManager::PrepareBeforeFreeze()` creates the add-ons root,
   discovers add-ons, and for each **enabled** add-on with module tokens resolves each token
   case-insensitively against the 14 `FeatureCatalog` keys (`AddonManager.cpp:960-974`) and calls
   `Features::EnableTransient(id)`.
2. `Features::Freeze()` snapshots the enabled state (minus streamer-mode suppressions) for the
   process. After freeze, `IsLoaded` returns the frozen snapshot.
3. Later, `AddonManager::Initialize()` loads enabled Lua scripts and native DLLs and starts the
   update checker.

Consequences (CONFIRMED source):

- Module activation by add-ons is **in-memory only**; it does not write `Modules.ini`.
- Unknown module tokens are ignored.
- Disabled add-ons contribute nothing. Enabling/disabling an add-on takes effect on the next
  launch for modules and native code; Lua scripts can be reloaded at runtime
  (`AddonManager.cpp:1097-1138,1332-1361`).
- Streamer mode suppresses a fixed set of modules at freeze (`Features.cpp:15-31`), including
  add-on-enabled ones.

## Lua add-ons

- The entry script is resolved through `AddonPaths::ResolveContained`, which rejects absolute
  paths, drive/colon forms, control characters, `..` segments and paths that escape the add-on
  folder (including reparse-point targets) (`src/Addons/AddonPaths.cpp:69-129`; used in
  `src/Addons/LuaHost.cpp:489-496`).
- Lua 5.4 is embedded; the API is exposed through the global `uni2` table. See
  [lua-api.md](lua-api.md) for the source-verified registration list.
- Runtime reload (`ReloadLua`) unloads and reloads enabled Lua scripts; it does not unload
  native plugins or re-run module activation.

## Native add-ons

- The DLL name is resolved with the same containment check (`AddonManager.cpp:976-984`), loaded
  with `LoadLibraryA`, and `UNI2_AddonInit` is called with the host table and add-on folder.
  `UNI2_AddonShutdown` is optional at load time and stored if present (`:986-1012`).
- See [native-api.md](native-api.md) for API version 7, exports and host fields.

## Asset-only / module-only add-ons

An add-on may have only `Modules = ...` and/or asset folders. With no `Entry` and no `Native`,
it enables modules (if any) before freeze and contributes asset folders because it is enabled.
There is no Lua or DLL load. The `Assets` key is not required for asset discovery.

## Removal and disabling

- `AddonManager::SetEnabled` persists the new state. Native add-ons (including asset-only or
  module-only add-ons without Lua) set `g_needsRestart`. Lua add-ons trigger `ReloadLua`; if they
  also declare `Modules`, a restart is also required (`AddonManager.cpp:1097-1138`).
- The loader writes the same `Order`/`Off` lists; removing an add-on in the loader sends it to
  the Recycle Bin (`src/ModLoader/AddonStore.cpp:1794-1811`).
- Asset consumers cache/scan once (`BasePals.cpp:143-176`, `BundledPack.cpp:107-123`,
  `StageIcons.cpp:173-176`), so live asset removal is not reliable. Restart after changes.

## Publishing metadata

Installed add-ons may carry `.addon-source.json` with `url`, `tag`, `version`, `sha256`,
`source` and `id` fields (`src/ModLoader/AddonStore.cpp:29-44,333-347`). The in-game updater and
the loader use this plus release manifests to decide whether an update exists. See
[distribution-and-updates.md](distribution-and-updates.md).
