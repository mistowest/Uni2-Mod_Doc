# Sources

This page lists the sources used through release 0.4.0 and how each is treated. For the
evidence drawn from them, see [evidence-log.md](evidence-log.md).

## 1. UNI2-Improvement-Mod (primary integration target)

- **Repository:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Pinned commit:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27)
- **Version at commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licence:** GPL-3.0. This repository is MIT and contains no UNI2-IM code. UNI2-IM is read for
  behaviour and cited by path and line.
- **How it is treated:** source code is primary evidence for UNI2-IM's behaviour
  (**CONFIRMED (source)**); its documentation is a claim to verify.

Key source files referenced in these docs:

| Area | Files |
|---|---|
| Data archives | `src/Game/Files/GameArchive.cpp`, `GameArchive.h` |
| PAT reading | `src/Screens/PatReader.cpp` |
| DDS headers/decoding | `src/Core/Formats/DdsImage.cpp` |
| Customization, `.cg` and `.ha6` scan | `src/Game/Customize/CgImage.cpp`, `BasePals.cpp`, `PngPalette.cpp`, `src/Palette/PaletteFile.cpp` (UNI2-IM's own `.pal`, not the game format) |
| Stage models and `.img` | `src/Game/Stages/FbxToFbxEx.cpp`, `FbxExReader.cpp`, `FbxExWriter.cpp`, `FbxExWriter.h`, `StageArchive.cpp`, `StageMbtlIndex.inc` |
| Audio lists and sound packs | `src/Game/Audio/SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp`, `src/Game/Files/ModFiles.cpp` |
| Replays | `src/Game/Replays/ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` |
| Add-on manifests and loading | `src/Addons/AddonManifest.{h,cpp}`, `AddonPaths.cpp`, `AddonManager.cpp`, `AddonApi.h`, `AddonCatalog.h` |
| Lua bindings | `src/Addons/LuaBindingsCore.cpp`, `LuaBindingsMedia.cpp`, `LuaBindingsUi.cpp`, `LuaBindingsRml.cpp`, `LuaBindingsSocket.cpp`, `LuaBindingsMissions.cpp`, `LuaBindingsTraining.cpp`, `LuaHost.cpp` |
| Feature modules and config | `src/Core/Config/FeatureCatalog.cpp`, `Features.cpp`, `settings.def`, `default_ini.h`, `ConfigLayout.cpp`, `ConfigBoot.cpp`, `ConfigFiles.cpp`, `Settings.cpp`, `src/Core/Boot/dllmain.cpp` |
| File mods | `src/Game/Files/ModManifest.cpp`, `ModPacks.cpp`, `ModFiles.cpp` |
| Assets | `src/Game/Customize/BasePals.cpp`, `src/Game/Patches/BundledPack.cpp`, `src/Game/Stages/StageIcons.cpp`, `src/D3D9/Post/BundledShaders.cpp`, `ShaderPack.cpp`, `src/Core/utils.cpp` |
| Distribution and updates | `src/Addons/AddonUpdateCheck.cpp`, `src/ModLoader/AddonCatalog.cpp`, `AddonStore.cpp`, `AddonReleaseFetch.h`, `src/Core/Boot/StagedAssets.cpp`, `src/Web/ReleasePackage.cpp`, `src/Updater/Standalone.cpp`, `tools/package_addons.ps1`, `tools/package.ps1`, `addons/catalog.json` |
| Documentation audited | `README.md`, `MODDING_GUIDE.md`, `wiki/Replacing-game-files.md`, `wiki/Stages.md`, `wiki/Stage-models.md`, `wiki/Palettes.md`, `wiki/Voices-and-sound.md`, `wiki/Patches.md`, `wiki/Portraits.md`, `wiki/Installing.md`, `wiki/The-ini-file.md` |

UNI2-IM documentation claims used in these docs (always labelled as documentation claims unless
independently verified):

- `wiki/Replacing-game-files.md` — virtual file replacement, load timing, mod order, stage and
  music list handling.
- `wiki/Stage-models.md` — stage folder files, `fbxex` container description, DDS formats, `.img`
  files.
- `wiki/Stages.md` — hidden stages, `BgList.txt`, stage folders and `mod.ini` `[bgNNN]` blocks.
- `wiki/Palettes.md` — `.pal` files and "Hantei-kun" as a tool that writes them.
- `wiki/Voices-and-sound.md` — voice/sound substitution, Ogg Vorbis requirement, `UNI2-IM\Sounds`
  packs.
- `wiki/Patches.md` — balance patches under `UNI2-IM\Patches`.
- `wiki/Portraits.md` — portrait pack from inbirth.wiki.gg and painted screen files.
- `README.md` — install/uninstall, privacy/network list, GitHub attestation claim.

## 2. Installed game (read-only)

- **Platform:** Steam app `2076010` (UNDER NIGHT IN-BIRTH II Sys:Celes), Linux Steam library.
- **Manifest:** `appmanifest_2076010.acf` — `buildid 26038165`, `StateFlags 4`,
  `SizeOnDisk 16,468,879,529`.
- **Executable:** `uni2.exe` — 6,921,216 bytes, SHA-256
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`, PE machine `0x14c` (x86),
  TimeDateStamp `0x6ad1f4af`, SizeOfImage `0x44e5000`. These stamp and image-size values match
  UNI2-IM's supported version constants (`src/Core/info.h:17-19`, "Ver.0.10.0").
- **Data directory `d/`:** 111 files, 16,262,962,472 bytes; 27 valid index files referencing 27
  archives. See [evidence-log.md](evidence-log.md) E-002/E-003 and
  [data-archive-index.md](../formats/data-archive-index.md).
- **How it is treated:** primary evidence for game facts. Only hashes, counts and metadata are
  recorded here; no game files or extracted assets are committed.

## 3. This project

- `uni2-mod-doc` 0.2.0/0.3.0/0.4.0, commits recorded in the repository history.
- Synthetic fixtures in `tests/fixtures.py` (constructed from documented layouts, not game data).
- Real-file verification outputs kept outside the repository under `/tmp/opencode/verify` on the
  research machine; hashes recorded in [evidence-log.md](evidence-log.md).
- 0.4.0 read-only survey scripts and aggregate JSON results in `/home/mrwest/uni2-research/`
  (external to the repository); only aggregate counts and hashes are recorded in the evidence log.
- `uni2.exe` was scanned as raw bytes for ASCII/UTF-16LE tag tokens (E-020). This is binary-string
  evidence only: no disassembly or decompilation was performed, and token presence does not prove
  runtime use.

## 4. Protocol and agent conventions (0.2.0)

These sources define interoperability conventions only; they are not evidence about the game or
UNI2-IM.

- **Model Context Protocol (MCP):** the stdio transport and JSON-RPC 2.0 handshake/tool/resource
  shapes implemented in `src/uni2_mod_doc/mcp.py`, using protocol revisions `2024-11-05`,
  `2025-03-26` and `2025-06-18` (classic `initialize` handshake; no 2026-07-28 `server/discover`).
  The server is implemented without an MCP SDK and tested over subprocess stdio.
- **OpenCode V2 documentation:** <https://opencode.ai/docs/skills> and
  <https://opencode.ai/docs/mcp-servers>, consulted for skill directory/`SKILL.md` conventions,
  the `skills` config array and local MCP server configuration (`mcp.servers`, `type: "local"`,
  optional `protocol: "legacy"`). These conventions are not game evidence and runtime behaviour
  of specific agent clients is not tested here.

## 5. Community leads (not used as evidence)

These are pointers for future verification. None of their code, data or assets were imported,
and their licences were not confirmed.

| Lead | Referenced by | Status |
|---|---|---|
| **Hantei-kun** (community palette tool) | UNI2-IM `wiki/Palettes.md` says `.pal` is "the one Hantei-kun writes". | Not inspected. `.pal` structural observations are recorded (E-014), but the format remains **UNKNOWN**. |
| **inbirth.wiki.gg** gallery | UNI2-IM `wiki/Portraits.md` as the source of a portrait pack. | Not inspected; contains game artwork. Not a technical format source. |
| **Fatih120/undernightinbirth** | Community UNI2 research/tooling project noted during initial scoping. | Not inspected; licence unconfirmed; not used for any claim. |
| **Zanaylo/Hantei-kun** | Community repository name associated with the palette tool. | Not inspected; licence unconfirmed. |

If any community source is used later, its licence must be confirmed and compatible, and its
claims must be verified against game files before receiving a CONFIRMED label.

## 6. Sources explicitly not used

- Decompilation or disassembly of `uni2.exe`: not performed for this release. The PE metadata was
  read only to compare with UNI2-IM's version constants.
- Runtime memory inspection, DLL injection or launching the game: not performed.
- Third-party mods or asset packs: not downloaded or examined.
- Unofficial wikis other than as leads: not used.
