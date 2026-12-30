# UNI2-Improvement-Mod overview

**UNI2-Improvement-Mod (UNI2-IM)** is a Windows mod for UNDER NIGHT IN-BIRTH II Sys:Celes that
loads as `dinput8.dll` next to `uni2.exe`, hooks file APIs to serve replaced files, adds an
in-game overlay, and provides a module/add-on system. It is the runtime integration target for
Uni2-Mod_Doc.

- **Upstream:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Pinned commit for this documentation:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
  (2026-12-27)
- **Version at that commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licence:** GPL-3.0. This repository is MIT; UNI2-IM is cited and independently reimplemented
  where behaviour overlaps, never copied.
- **Supported game at that commit:** "Ver.0.10.0", stamp `0x6ad1f4af`, image size `0x44e5000`
  (`src/Core/info.h:17-19`). The research installation's `uni2.exe` matches these values (see
  [evidence-log.md](../research/evidence-log.md) E-002).

Unless stated otherwise, statements on the UNI2-IM pages are **CONFIRMED (source)**: they come
from reading the C++/PowerShell/JSON at the pinned commit. They describe what the code does, not
a runtime test on Windows. UNI2-IM's own guide and wiki are treated as documentation claims and
audited in [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Components

`tools/package.ps1:65-118` builds and packages three executables into the release ZIP:

| File | Role |
|---|---|
| `dinput8.dll` | The core mod loaded by the game (DLL proxy). Contains hooks, overlay, modules, Lua/native add-on host, asset handling. |
| `UNI2ModLoader.exe` | Standalone loader/manager: add-ons, File Mods, module toggles, catalog/update, game launch (`src/ModLoader/`). |
| `UNI2IMUpdater.exe` | Standalone updater that downloads a release, verifies its SHA-256 against the release `manifest.json`, stages and replaces the executables, and can roll back (`src/Updater/`). |

The release ZIP also carries `manifest.json` (schema version 1: `version`, `tag`, `channel`, `os`,
`arch`, `assetName`, `sha256`, entry names and `variants`). Asset packs (BasePals, Patches,
StageIcons, shader examples) are packaged separately by `tools/package_addons.ps1` into
`UNI2-IM-Assets-<version>.zip` with an `addons-manifest.json` catalog (see
[asset-packs.md](asset-packs.md) and [distribution-and-updates.md](distribution-and-updates.md)).

## How it fits into the game

```text
uni2.exe
  └─ loads dinput8.dll (proxy DLL in the game folder)
       ├─ hooks kernel32 file APIs (CreateFileA/W, GetFileAttributesA/W)
       │    └─ ModFiles: virtual file index → serves replacement files from disk
       ├─ GameArchive reader: reads d/ index files and referenced archives
       ├─ Feature modules (14): frozen once at startup
       ├─ Overlay (F1): ImGui/RmlUi UI
       ├─ Addons: Lua 5.4 scripts and native x86 DLLs under UNI2-IM\Addons
       └─ Assets: BasePals, Patches, StageIcons, Shaders under UNI2-IM\Assets
```

Key source anchors:

- File hooks installed in `src/Game/Files/ModFiles.cpp:651-657`; user Mods root is
  `UNI2-IM\Mods` (`:615`), packs root `UNI2-IM\Packs` (`src/Game/Files/ModPacks.cpp:26,1039`),
  game mods root `<game>\mods` (`ModPacks.cpp:259-267`), zip cache `UNI2-IM\Generated\ZipMods`
  (`ModPacks.cpp:292`).
- Archive reader in `src/Game/Files/GameArchive.cpp` (documented in
  [data-archive-index.md](../formats/data-archive-index.md)).
- Module catalogue `src/Core/Config/FeatureCatalog.cpp:5-20`; freeze in
  `src/Core/Config/Features.cpp:60-74`; add-on module activation before freeze in
  `src/Addons/AddonManager.cpp:1022-1044`.
- Add-on host table `src/Addons/AddonManager.cpp:778-...`; native load `:976-1013`.
- Config split across `UNI2-IM\Config\*.ini` and `UNI2-IM\Data\*.ini`
  (`src/Core/Config/ConfigLayout.cpp:17-53`).

## What UNI2-IM is not

- It is not part of the game; removing `dinput8.dll` and the two executables removes the mod
  (though `UNI2-IM\` state folders remain unless deleted). See D-08 in
  [doc-source-discrepancies.md](../research/doc-source-discrepancies.md) for the guide's
  "two files" inconsistency.
- It is not open source under a permissive licence; it is GPL-3.0. Do not copy its code into
  MIT projects.
- It is not a format converter. It replaces files and exposes runtime APIs; conversion is done by
  external tools or not at all.

## Documentation map

| Page | Contents |
|---|---|
| [File mods](file-mods.md) | Override roots, layer order, `mod.ini`, folders and ZIPs. |
| [Add-ons](addons.md) | Folder layout, `addon.ini`, discovery, enable/disable and reload behaviour. |
| [Lua API](lua-api.md) | Source-verified `uni2` global, root functions and subtables. |
| [Native API](native-api.md) | API version 7, exports, host struct and load flow. |
| [Modules](modules.md) | The 14 feature modules, defaults, activation and freeze. |
| [Asset packs](asset-packs.md) | BasePals, Patches, StageIcons, Shaders: layout and precedence. |
| [Distribution and updates](distribution-and-updates.md) | Manifest types, catalogs, checksums, loader and updater. |

## Integration boundary for this repository

The 0.3.0 toolkit, MCP server and skills do **not** load, patch, hook or configure UNI2-IM. They
read game archives, `.pat` files and this repository's documentation only. UNI2-IM documentation
here exists so that future tools and add-ons can target the real behaviour (virtual paths,
manifests, modules, APIs) without repeating the audit.

When a future tool wants to produce a file that UNI2-IM will serve, the relevant facts are:

1. the virtual path the game opens (for example `grpdat\Announce\round_d00.pat`);
2. where UNI2-IM looks for overrides (user Mods, packs, add-ons) and in what order;
3. what the target format must contain for the game to accept it — which for most formats is
   still UNKNOWN and is tracked in [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).
