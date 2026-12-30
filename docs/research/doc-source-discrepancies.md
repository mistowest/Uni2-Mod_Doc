# Documentation vs. source discrepancies

UNI2-IM's `MODDING_GUIDE.md`, `wiki/` and `README.md` are useful but lag behind the source. This
page records disagreements found while auditing the repository at commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). **Source code is treated as authoritative
for UNI2-IM's behaviour**; documentation claims are listed so readers are not misled.

When citing this page elsewhere, cite the discrepancy ID (D-01, D-02, …).

## D-01 — Native add-on API version: guide says 2, source defines 7

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:238` says to use `UNI2_ADDON_API_VERSION = 2`; `:255` checks `host->apiVersion < 2u`; `:269` calls it "`Uni2AddonHost` v2". |
| Source | `src/Addons/AddonApi.h:6` defines `UNI2_ADDON_API_VERSION 7u`; `src/Addons/AddonManager.cpp:784` sets `host.apiVersion = UNI2_ADDON_API_VERSION`; the host struct spans `AddonApi.h:86` onward with many callbacks beyond the v2 description. |

**Impact:** add-ons built against the guide's example still work (they check `< 2u`, which v7
satisfies) but are unaware of newer host fields. Documentation in this repository documents v7.

## D-02 — Lua API reference omissions and misstatements

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:139-224` "Referência rápida da API `uni2`" lists a subset of functions. `:147` lists `uni2.mem` functions ending at `write_i32` and `read_rva_i32`/`write_rva_i32` without `write_u16`/`write_u8`. `:144` lists events `frame`, `hud`, `game_started`, `game_ended`, `shutdown`; root `setting` and the `on` registration style are only partially represented. |
| Source | `src/Addons/LuaBindingsCore.cpp:1357-1372` registers root functions including `on` and `setting`; `:1393-1405` registers `mem.write_u16` and `mem.write_u8`; `:1448-1462` registers replay compact functions `is_compact`, `pack_compact`, `unpack_compact`, `inspect_compact`; `LuaBindingsMedia.cpp:759-774` registers `ui.image`, `ui.draw_image`, `ui.image_button`, `ui.selectable`, `ui.progress_bar`, `ui.get_clipboard`, `ui.begin_child`, `ui.end_child`, `ui.push_id`, `ui.pop_id`, `ui.begin_group`, `ui.end_group`, `ui.input_text_multiline`, many absent from the guide's `ui` row. |

**Impact:** add-on authors relying only on the guide miss functions that exist. The full
source-verified registration list is in [lua-api.md](../improvement-mod/lua-api.md). Names are
source-confirmed; individual semantics were not audited.

## D-03 — Module list: guide lists 7 of 14 keys

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:296-297` says supported `Modules =` values are `Stages`, `Graphics`, `GamePatches`, `Music`, `Subtitles`, `VoicesAndSound`, `CharacterArt`. |
| Source | `src/Core/Config/FeatureCatalog.cpp:5-20` defines 14 modules: those seven plus `Privacy`, `NetcodePatches`, `NetplayWindow`, `Training`, `Palettes`, `Replays`, `ModPacks`. `src/Addons/AddonManager.cpp:960-974,1028-1042` resolves any of the 14 keys case-insensitively. |

**Why the confusion:** the seven listed are the "heavy" modules that default to 0 in
`src/Core/Config/settings.def:285-298`; the other seven default to 1 there. All 14 are valid
tokens.

## D-04 — `Assets = ...` in `addon.ini` is display-only

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:283-294` presents `Modules = ...` and `Assets = ...` as activating modules and supplying assets, and `:299-303` lists asset folders "reconhecidas automaticamente em add-ons ativados". |
| Source | `src/Addons/AddonManifest.cpp:131-132` stores `Assets` as a string; the loader only displays it (`src/ModLoader/LoaderUi.cpp:613-614`). Consumers scan `UNI2-IM\Assets\<Type>` and then every enabled add-on folder (`BasePals.cpp:96-105`, `BundledPack.cpp:114-117`, `StageIcons.cpp:93-99`, `BundledShaders.cpp:115-118`), independent of the `Assets` field. |

**Impact:** asset folders work by directory convention in any enabled add-on; `Assets` is
descriptive text, not a gate.

## D-05 — Disabling an add-on does not switch modules off or unload assets

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:305`: "Quando o add-on é desativado no `UNI2ModLoader.exe`, o módulo volta a ficar desligado e seus assets não são carregados." |
| Source | Module activation happens once before freeze (`AddonManager.cpp:1022-1044`, `Features.cpp:60-82`). `AddonManager::SetEnabled` only rewrites configuration and reloads Lua when applicable; native add-ons require a restart, and modules declared by an add-on set `g_needsRestart` (`AddonManager.cpp:1097-1138`). Disabling does not rewrite `Modules.ini` or clear frozen flags. Asset caches/one-time scans persist (`BasePals.cpp:143-176`, `BundledPack.cpp:107-123`, `StageIcons.cpp:173-176`). |

**Impact:** treat restart as required after toggling modules or native add-ons, and do not expect
`Modules.ini` to change automatically.

## D-06 — GitHub repository install has no `main` zipball fallback

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:313`: "Publique um `.zip` na aba **Releases** (ou deixe apenas o branch `main` — o Mod Loader também sabe baixar o zipball automaticamente!)". |
| Source | GitHub installs resolve the latest release manifest (`addon-manifest.json`, fallback `manifest.json`) and a release ZIP asset (`src/ModLoader/AddonReleaseFetch.cpp:8-82`, `src/ModLoader/AddonStore.cpp:1161-1203`). No branch/zipball path was found. |

## D-07 — `addons/catalog.json` is a packaging input, not the live catalog

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:277` says an add-on can attach `addon-manifest.json` to its GitHub Release and "ser listado em `addons/catalog.json` para aparecer na loja do UNI2 Mod Loader". |
| Source | `addons/catalog.json` is read only by `tools/package_addons.ps1:56-75` to emit entries into the release asset `addons-manifest.json`; clients fetch `addons-manifest.json` from the official latest release (fallback local file) and/or `repo.txt` (`AddonStore.cpp:1302-1391`). The checked-in `addons/catalog.json` is `{"schemaVersion":1,"externalAddons":[]}`. |

**Impact:** the release `addon-manifest.json` is what clients read for an external add-on; listing
in `catalog.json` only affects future official bundles.

## D-08 — Install/uninstall file count and settings location

| Side | Evidence |
|---|---|
| Docs | `README.md:19` lists three executables (`dinput8.dll`, `UNI2ModLoader.exe`, `UNI2IMUpdater.exe`), but `README.md:27,29` says "delete those files"/"Same two files"; `wiki/Installing.md:9,17` says "two files" and "delete both files". `README.md:60` says every setting lives in the ini beside the DLL; `wiki/The-ini-file.md:9-24` omits `Addons.ini`, `ModLoader.ini` and `RepoSync.ini`. |
| Source | `tools/package.ps1:77-91` packages three executables. Settings are split across `UNI2-IM\Config\*.ini` and `Data\*.ini` (`src/Core/Config/ConfigLayout.cpp:17-53`), including `Config\Addons.ini` (`:27`); the loader also stores `Config\ModLoader.ini` and `UNI2ModLoader.ini` beside the loader. |

## D-09 — Network/privacy list is incomplete

| Side | Evidence |
|---|---|
| Docs | `README.md:90-102` says "This is everything it does over the network" and lists update check, updates, palette sharing and replay upload. |
| Source | Also network-active: add-on update checks and `repo.txt` sync (default `CheckAddonUpdates=1`, `src/Core/Config/settings.def:29`; `AddonUpdateCheck.cpp:1472-1479`), loader catalog/manifest/icon/ZIP downloads (`AddonStore.cpp:1336-1468`), and optional `UpdateOnStart` (`LoaderConfig.cpp:196-205`). |

**Impact:** no evidence of telemetry was found, but the documented network inventory is not
exhaustive.

## D-10 — Fresh-install vs. repair module defaults are undocumented

| Side | Evidence |
|---|---|
| Docs | No reviewed UNI2-IM doc explains the difference. |
| Source | A true fresh split writes `default_ini.h:208-223` with all 14 `[Modules]` keys = 1; later repair/missing keys use `settings.def:285-298` where 7 are 1 and 7 are 0 (`ConfigBoot.cpp:22-46`, `ConfigFiles.cpp:135-174`, `Settings.cpp:202-218,348-369`). The loader's clean base mirrors the 7-on split (`LoaderConfig.cpp:132-170`). |

## D-11 — External release manifest "branch fallback" and Drive bundles

| Side | Evidence |
|---|---|
| Guide | `MODDING_GUIDE.md:317-320` says pasting a Google Drive link installs a multi-add-on bundle "de uma só vez". |
| Source | Direct/Drive downloads are supported (`AddonStore.cpp:733-782,1205-1287`) and multi-add-on ZIPs are detected, but every direct/Drive archive triggers the warning "Direct archive download without a signed release manifest or SHA-256 checksum" and requires user confirmation; the archive must be a ZIP. |

## D-12 — UNI2-IM wiki format claims: verified parts and remaining unknowns

These are not contradictions with source; they are documentation claims checked against the
installed game and source where possible. The 0.4.0 read-only surveys (E-010–E-020) changed the
status of several items:

- `wiki/Stage-models.md` describes the `fbxex` container, DDS formats (DXT1/3/5, no mipmaps),
  `.img` headers, and states stages are loose folders under `bg\bgNNN`.
  - **Verified structurally (CONFIRMED for the observed bytes):** 29 stage directories
    (`bg001`–`bg028`, `bg090`) contain `bg.fbx.bin`; all 29 begin with `fbxex\0\0\0` + 8 zero
    header bytes, contain 4 blocks and parse cleanly; counts/order/names/types/anime frames match
    `bg.fbx.json` in 29/29 (material values match up to JSON decimal rounding in 6 stages).
    Stage directories contain 735 `.dds` (DXT1 443, DXT5 270, DXT3 22; no stage DDS has
    `mipmap_count > 1`). All 84 `.img` entries have a five-i32 header
    `(0, 7, 2, dword3, dword4)`, and `StageArchive.cpp:67-72` checks the first 8 bytes as magic.
    See [fbxex-stage-model.md](../formats/fbxex-stage-model.md), E-017 and E-018.
  - **Not verified / corrected:** in the inspected installation, stage files are archive entries
    inside `d/`, not a loose `bg\` directory; the "loose folder" description applies at most to
    mod overlay folders (`UNI2-IM\Mods\bg\...`). The claim that the mod "rebuilds all 28 shipped
    stages byte for byte" was not verified here: 29 directories carry `bg.fbx.bin` (including
    `bg090`), and this project has no model writer or independent byte-for-byte rebuild test.
    Runtime conversion/rendering semantics remain **UNKNOWN**.
- `wiki/Voices-and-sound.md` states the engine only reads WAV from its own archive, loose WAV
  plays silent, and Ogg Vorbis is required (WAV/MP3 are converted and cached).
  - **Observed (CONFIRMED container only):** all 11,907 `.wav` entries are RIFF/WAVE PCM, tag 1,
    48 kHz, 16-bit, 0 parse errors (E-020). The runtime substitution/loose-file claims are not
    verified here; our toolkit does not process audio.
- `wiki/Palettes.md` states `.pal` is the game's own format "the one Hantei-kun writes".
  - **Observed (CONFIRMED structure only):** 114 `.pal` files are 133,136 B each with header
    `(65535, 1, 0, 130)` and 130 × 1,024 B blocks; block 0 RGB matches the 30 shipped `BasePals`
    PNG `PLTE` RGB entries (observed correlation only). The `.pal` binary format and runtime
    slot/costume semantics remain **UNKNOWN**; the registry stays `unknown` with no tooling. See
    E-014.

## Reporting new discrepancies

Add an entry with an ID, both sides, line references, and the impact. Verify against the pinned
commit first; if upstream has changed, note the new commit.
