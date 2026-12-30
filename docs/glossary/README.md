# Glossary

Terms used across the documentation. Each entry links to the page with the evidence. Confidence
labels follow [research-methodology.md](../research/research-methodology.md).

## Evidence and project terms

| Term | Meaning |
|---|---|
| **CONFIRMED** | Verified directly against installed game files and/or primary source code, with reproducible evidence in [evidence-log.md](../research/evidence-log.md). |
| **STRONGLY SUPPORTED** | Supported by multiple independent observations or primary sources, but not exhaustively verified across all variants. |
| **EXPERIMENTAL** | Observed in limited cases or inferred from partial evidence; tooling must label results experimental. |
| **UNKNOWN** | Known to exist (for example by extension) but layout or semantics are not verified here. |
| **UNSUPPORTED** | Claimed elsewhere but not supported by available evidence; not implemented. |
| **E-XXX** | An experiment entry in [evidence-log.md](../research/evidence-log.md). |
| **D-XX** | A documentation-vs-source discrepancy in [doc-source-discrepancies.md](../research/doc-source-discrepancies.md). |
| **Q-XX** | An open research question in [open-questions.md](../research/open-questions.md). |
| **Extraction** | Copying bytes out of an archive or decoding a payload into a file. Says nothing about whether the game accepts a rebuilt version. |
| **Reconstruction** | Producing a file the game accepts in place of an original resource. Gated; see [readiness-matrix.md](../reconstruction/readiness-matrix.md). |
| **MCP** | Model Context Protocol; here a local stdio JSON-RPC 2.0 server (`uni2-mod-doc mcp serve`) exposing the verified toolkit functions as tools and read-only resources. See [docs/mcp/README.md](../mcp/README.md). |
| **MCP tool** | One of 15 callable operations (`archive_*`, `pat_*`, `registry_*`, `docs_*`). Thirteen are read-only; `archive_extract_path` and `pat_extract_dds` write only to explicit output paths. |
| **MCP resource** | A read-only Markdown document addressed by URI: `uni2://docs/<path>` or `uni2://skills/<path>`. |
| **Stdio JSON-RPC** | Newline-delimited JSON-RPC 2.0 messages over stdin/stdout; stdout carries protocol data only and diagnostics go to stderr. |
| **Agent Skill** | A directory `skills/<id>/SKILL.md` with frontmatter `name`/`description` and workflow instructions loaded on demand by an agent. Instructions, not permissions or executable code. Each skill also has translated reference copies `SKILL.pt-BR.md` and `SKILL.es.md` next to the canonical `SKILL.md`. See [docs/skills/README.md](../skills/README.md). |
| **`opencode.json`** | Repository OpenCode configuration; its `skills` array registers `./skills` for skill discovery. |
| **Localized mirrors** | Complete translations of every English page under `docs/` stored in `docs/pt-BR/` (Brazilian Portuguese) and `docs/es/` (Spanish), plus localized root policy docs and skill reference copies. Checked by `docs check`; English is authoritative. |
| **`UNI2_GAME_DIR` / `.env.example`** | Optional environment variable pointing at the game's `d/` directory, documented in `.env.example` and ignored in `.env`. Used when `d_dir` is omitted by `archive scan`, `archive extract-path`, the example script and the corresponding MCP tools. `.env` is never loaded automatically. |
| **Wine verification (E-008)** | The toolkit/CLI/MCP test suite and real-game checks executed with Windows Python 3.13.5 under Wine 10. Does not represent native Windows or in-game UNI2-IM runtime testing. |

## Game resources and formats

| Term | Meaning |
|---|---|
| **`d/` directory** | The game's data folder containing 27 index files and 27 referenced archives (plus 84 non-index files in the research installation). See [game-structure/README.md](../game-structure/README.md). |
| **Archive index** | Small file in `d/` describing folders and entries inside one archive: 64-byte header, 128-byte folder records, 80- or 64-byte entry records. See [data-archive-index.md](../formats/data-archive-index.md). |
| **Virtual path** | A game file path such as `grpdat\System\sys_combo00.pat`, formed from folder + entry name. UNI2-IM also uses it for file-mod overrides. |
| **`PAniDataFile` (`.pat`)** | Tag-based sprite/screen container with patterns, parts and atlases. Optional `PANA`, `PRAS` and `PPTE`/`PGTE` reference sizes are exposed structurally by the 0.4.0 parser; runtime meanings UNKNOWN. See [panidatafile-pat.md](../formats/panidatafile-pat.md). |
| **Pattern** | Named list of sprites in a `.pat` (`P_ST` + `PANA`), terminated by `P_ED`. |
| **Sprite** | Entry in a pattern (`PRST`), with part reference, position, zoom, tint, priority, blend and angle tags. |
| **Part** | Rectangle in a `.pat` (`PPST`) with name, UV, pivot, size and atlas ID; terminated by `PPED`. |
| **Atlas** | Texture block in a `.pat` (`PGST`) with name (`PGNM`) and payload (`PGT2`); terminated by `PGED`. |
| **RLE stream** | PAT atlas compression: non-zero byte = literal; `0x00 value count` = run of `value`. See [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads). |
| **Direct atlas** | Atlas stored as a raw DDS payload; detected when `packed == surface + 128`. |
| **DDS** | Texture container: 128-byte `DDS ` header plus surface. PAT atlases: 911/911 valid headers (numeric 21, `DXT5`, `DXT1`); loose `.dds` (2,809) surveyed structurally; `NVT3`/dword 72 semantics **UNKNOWN**. See [dds.md](../formats/dds.md). |
| **DXT1 / DXT3 / DXT5** | Block-compressed texture formats (8 or 16 bytes per 4×4 block). PAT atlases include DXT5 (318) and DXT1 (10); loose `.dds` include DXT1/DXT5/DXT3; stage `.dds` (735) include all three. No pixel decoding. |
| **`.ha6`** | 143 archive entries sharing a 49-byte prefix and raw tag occurrences; full grammar/semantics **UNKNOWN**. See [ha6.md](../formats/ha6.md). |
| **`.pal`** | 114 archive entries, each 133,136 B with fixed header and 130 blocks; block 0 RGB matches BasePals PNG PLTE (correlation only). Format/semantics **UNKNOWN**; distinct from `BasePals` PNGs and UNI2-IM's own `.pal` format. See [pal.md](../formats/pal.md). |
| **`fbxex` / `bg.fbx.bin`** | Stage-model container in 29 stage directories; structurally compared with `bg.fbx.json` in an external survey; conversion/runtime/rebuild **UNKNOWN**, no toolkit parser. See [fbxex-stage-model.md](../formats/fbxex-stage-model.md). |
| **`.fbx` entries** | Seven stage entries in ASCII FBX format (`; FBX 6.0`/`7.0`), not binary Kaydara. |
| **`.img`** | 84 archive entries with five LE i32 header `(0,7,2,dword3,dword4)` and payload `20+dword3*dword4*4`; runtime semantics **UNKNOWN**. |
| **`BasePals`** | UNI2-IM asset folder of PNGs named `chrNNN[_pS][_vR].png` for character/set/revision. See [asset-packs.md](../improvement-mod/asset-packs.md). |
| **`stage-icons.pack`** | Stage card pack with `SICN` magic, version 1, header stamp/count and card directory. |
| **`PATCHPACK`** | Embedded/`.pack` asset type used by UNI2-IM's `Patches` loader; internal format not audited. |

## UNI2-IM terms

| Term | Meaning |
|---|---|
| **UNI2-IM** | UNI2-Improvement-Mod, a GPL-3.0 Windows mod loaded as `dinput8.dll`, pinned here to v1.1.4 commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. See [overview.md](../improvement-mod/overview.md). |
| **`dinput8.dll`** | UNI2-IM core DLL proxy loaded by the game; contains hooks, overlay, modules and add-on host. |
| **`UNI2ModLoader.exe`** | Standalone loader/manager for add-ons, File Mods, modules, catalog and launch. |
| **`UNI2IMUpdater.exe`** | Standalone updater that verifies a release ZIP against `manifest.json`, stages/replaces executables and can roll back. |
| **File Mod** | A file overriding a game virtual path via `UNI2-IM\Mods`, packs (`UNI2-IM\Packs`, `<game>\mods`) or generated layers. See [file-mods.md](../improvement-mod/file-mods.md). |
| **Mod Pack** | Folder or ZIP of override files, optionally with `mod.ini` (`[mod]` section: id, name, requires, conflicts, above, below, …). |
| **Add-on** | Folder under `UNI2-IM\Addons\` with `addon.ini`; can contain Lua, native DLL, module requests and/or asset folders. See [addons.md](../improvement-mod/addons.md). |
| **`addon.ini`** | Add-on manifest with `[Addon]` keys (`Id`, `Name`, `Entry`, `Native`, `Modules`, `Assets`, …). |
| **Module** | One of 14 feature toggles in `FeatureCatalog.cpp` (for example `Stages`, `Training`, `ModPacks`). See [modules.md](../improvement-mod/modules.md). |
| **Freeze** | Startup point where module on/off state (minus streamer-mode suppression) is snapshotted for the process; `IsLoaded` returns the snapshot. |
| **Transient enable** | In-memory `Features::EnableTransient` called for add-on module tokens before freeze; never writes `Modules.ini`. |
| **Streamer mode** | Setting that suppresses 8 of the 14 modules at freeze (`Music`, `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`). |
| **`uni2`** | Global Lua 5.4 table exposing the add-on API (root functions and subtables). See [lua-api.md](../improvement-mod/lua-api.md). |
| **Native add-on API v7** | C ABI in `src/Addons/AddonApi.h`: `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit`/`UNI2_AddonShutdown`, 66-field host struct. See [native-api.md](../improvement-mod/native-api.md). |
| **`Uni2AddonHost`** | Host callback struct passed to native add-on init; API version 7 at the pinned commit. |
| **`repo.txt`** | Optional list of add-on repositories/direct links for in-game update checks and loader sync. |
| **`addons/catalog.json`** | Upstream packaging input read only by `tools/package_addons.ps1`; not the live store catalog (D-07). |
| **`addons-manifest.json`** | Official release asset catalog schema v2 emitted by `package_addons.ps1` and read by loader/store/in-game updater. |
| **`addon-manifest.json`** | Per-add-on GitHub release manifest (fallback `manifest.json`) describing release asset and SHA-256. |
| **Core `manifest.json`** | Schema v1 release manifest read by `UNI2IMUpdater.exe` to verify the core ZIP SHA-256. |
| **Official asset bundle** | `UNI2-IM-Assets-<version>.zip` containing `BasePals`, `Patches`, `StageIcons` and shader examples. |
| **Staged assets** | Core update assets left under `UNI2-IM\Updater\stage\UNI2-IM\Assets`; installed at next startup only if the staged DLL matches the installed DLL's size and last-write time. |
| **`.addon-source.json`** | Installed add-on metadata (`url`, `tag`, `version`, `sha256`, `source`, `id`) used by store/updater. |
| **Trusted GitHub URL** | HTTPS URL on `github.com`/`api.github.com` or a `*.githubusercontent.com` host (stricter allowlist for release assets), with no `@` userinfo. |
