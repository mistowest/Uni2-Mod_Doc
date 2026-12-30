# Research status

Snapshot for release 0.4.0 (2026-12-30). UNI2-IM facts are pinned to commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); game facts to Steam build `26038165`
(`uni2.exe` SHA-256 `0c3e8642…ce4d2ba`). Full experiments are in
[evidence-log.md](evidence-log.md).

## Summary by area

| Area | Confidence | What is verified | What is not |
|---|---|---|---|
| `d/` archive index layout | **CONFIRMED** | Header (64 B), folders (128 B), entries (80 B in all 27 installed indexes; 64 B variant in source), exact size equation, archive existence check, name/entry lookup rules, field offsets. Header +8 equals archive/sum-of-entries size (27/27), folder +4 is cumulative entry count (1,126/1,126), folder +8 follows a cumulative-offset recurrence (1,126/1,126), folders are contiguous from offset 0 (E-010). | Intended meaning of those fields, entry `field0`/`field4`, and why suffix collisions occur. |
| `d/` scanner and extraction | **CONFIRMED** | Full installed `d/` scan on Linux and on Windows Python 3.13.5 under Wine 10: 27 indexes, 1,126 folders, 20,188 entries, zero errors/warnings; extraction of three entries reproduces declared sizes and hashes; example and MCP scan match on both (E-003, E-004, E-008). | Native Windows case-insensitive filesystem edge cases; archives other than the installed build. |
| `PAniDataFile` structure (PatReader subset) | **CONFIRMED** (structural subset) | Signature, body offset `0x20`, `_STR`, `P_ST`/`PANA` patterns and sprite tags, `PPST` parts, `PGST`/`PGNM`/`PGT2` atlases, `_END`. All **591/591** installed `.pat` entries parsed read-only with zero issues: 78,422 patterns, 675,695 sprites, 93,938 parts, 911 atlases (E-011). Optional `PANA` (12 unnamed patterns in 3 files), `PRAS` (1,772 occurrences), `PPTE`/`PGTE` reference sizes, `PPSS` size relation (99.976%) and atlas references surveyed. | Unknown-tag frequency census; meaning of sprite/part tags and `PRAS`/`PPTE`/`PGTE`; animation timing; shared atlas resolution for 64,891/88,082 non-zero `PPTP` references; 8 deduplicated `PPSS` outlier groups. |
| PAT atlas RLE | **CONFIRMED** | Literal and `0x00 value count` run decoding; zero-filled output; all 431 RLE atlases across the 591 files decode to exactly `plainLen` bytes and consume their full stream. | Encoder/round-trip; streams with trailing bytes; behaviour for count 0 across all files. |
| DDS payloads from PAT atlases | **CONFIRMED** | 128-byte DDS header + surface; 911/911 PAT atlases have valid DDS headers (480 direct, 431 RLE); formats numeric 21 (583), DXT5 (318), DXT1 (10) (E-011). | Pixel decoding, writing DDS, runtime texture use. |
| Loose `.dds` entries | **CONFIRMED** (header/payload structure) | 2,809 files, 7,119,518,448 B: all `DDS ` with 124-byte header, formats ARGB32 (1,856), DXT5 (488), DXT1 (443), DXT3 (22); payload matches base or mip chain in 2,809/2,809; 15 mipmapped files are all UI/system/language assets, none in stage folders; `NVT3`/dword 72 distribution recorded (E-016). | Semantics of `NVT3`/dword 72, mipmap use, pixel decoding; no loose-DDS toolkit parser. |
| `.ha6` | **UNKNOWN** (structural observations only) | 143 files (18,944,168 B) share the 49-byte `Hantei6DataFile` prefix with `_STR` 1000 and `PSTR`; raw tag presence (`PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `AFOF`, `FEND`, `AFED`, `ASED`, etc.); UNI2-IM `CgImage.cpp` scans `edit_chrNNN.ha6` for `PSTR`/`AFGX`/`AFOF` (E-019). | Full grammar, field meanings, other tags, runtime behaviour; no parser/tooling. |
| `.pal` | **UNKNOWN** (structural observations only) | 114 files, all 133,136 B, header `(65535,1,0,130)`, 130 blocks × 1,024 B, 256 RGBA entries/block with alpha 255, 29 SHA-256 groups, block-0 RGB matches the 30 `BasePals` PNG `PLTE` entries (correlation only); PNGs are 1,500×1,300 8-bit indexed (E-014). UNI2-IM palette/PNG source paths audited; `PaletteFile.cpp` is UNI2-IM's own `.pal` format. | Runtime slot/costume mapping, palette sharing protocol, engine use; no parser/tooling. |
| Stage model `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (structural observations only) | 29 stage dirs (`bg001`–`bg028`, `bg090`) contain `bg.fbx.bin`; all 29 parse as `fbxex` magic + 8 zero header bytes + 4 blocks with no trailing bytes; totals 691 textures, 5,516 materials, 6,634 nodes/anime records, 1,425,937 anime frames, 5,325 meshes, 2,562,679 vertices; counts/names/types/anime match `bg.fbx.json` in 29/29 (material float hash differs only by JSON decimal rounding in 6 stages); 7 `.fbx` are ASCII FBX, not binary Kaydara (E-017). | Conversion/runtime behaviour; wiki "28 shipped stages" and byte-for-byte rebuild; no parser/tooling. |
| `.img` entries | **CONFIRMED** (header/payload structure) | 84 files (2,197,160 B), all five LE i32 `(0,7,2,dword3,dword4)`; payload size `20 + dword3*dword4*4` matches 84/84; 81 in 27 stage dirs, 3 in `bg\bg65535`; source `StageArchive.cpp` validates the first 8 bytes as magic (E-018). | Runtime meaning of the size dwords and pixel interpretation; no parser/tooling. |
| `.cg` entries | **CONFIRMED** (header/table structure) | 112 files (1,769,872,720 B), all `BMP Cutter3`; 26,830 pages, 22,628 images (all type 0, 8 bpp), 468,226 alignments (coordinates/sizes multiples of 32), 0 parse errors (E-012). | Runtime meaning/decoding; no parser/tooling. |
| Lists, CSV, TXT, other data | **CONFIRMED** (survey) | 170 `.lst` (168/170 count matches 32-byte `.bmp` name slots), 1,785 `.csv` (encodings/language families/records), 924 `.txt` (113 project manifests with 347 resolving refs; 28 character SE lists + 1 normal list with 10,201 lines / 5,794 `file=` attributes; `bgm.txt` aggregate keys only), 29 `bg.fbx.json`, 1,340 `.dat`, 56 `.bmp`, 12 `.png`, 43 `.ini`, 33 `.fnt` (E-013). | Semantics of `.lst` body, `.dat`/`.ini` fields, engine use; no toolkit parsers. |
| Audio entries and sound packs | **CONFIRMED** (container/source) / **UNKNOWN** runtime | 11,907 `.wav` entries, all RIFF/WAVE PCM tag 1, 48 kHz, 16-bit, mono 11,891 / stereo 16, 0 parse errors, total duration 48,304.453 s (E-020). UNI2-IM source audit of `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` and `ModFiles.cpp`. | Exact substitution/conversion/caching rules at runtime, loop metadata, mixing/decoding; no audio parser/tooling. |
| Replays | **CONFIRMED** (aggregate wrapper) / **UNKNOWN** inner semantics | 918 `.rep` files (aggregate only): `UNI2IMRP` v3, record size 31,368, name block present, deflate OK 918/918, inner versions 101/100/0, payload magic `MBTLReplayFile\0\0` 918/918; source `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` (E-015). | Inner record semantics and runtime behaviour; no parser/tooling; no replay samples or player identifiers stored. |
| UNI2-IM native add-on API | **CONFIRMED** (source) | `UNI2_ADDON_API_VERSION 7u`, exports, `Uni2AddonHost` fields, loading sequence, containment checks. | Runtime behaviour of individual callbacks; Windows ABI testing. |
| UNI2-IM Lua API | **CONFIRMED** (source registrations) | Global `uni2` table, root functions and subtables registered across `LuaBindings*.cpp` files. | Semantics of every function; arguments/returns beyond names; discrepancies with guide noted. |
| UNI2-IM feature modules | **CONFIRMED** (source) | 14 module keys, summaries, repair defaults, fresh-install defaults, activation by add-ons, freeze semantics. | Runtime effect of each module beyond its catalogue summary. |
| UNI2-IM manifests | **CONFIRMED** (source) | `addon.ini` keys and ID rules; `mod.ini` keys and list fields; manifest/catalog file names and roles. | How all fields are used in every UI path. |
| UNI2-IM file-mod layering | **CONFIRMED** (source) | Order of layers in `ModFiles::Rebuild`; roots for Mods, Packs, zip cache, generated files. | Runtime verification of each layer; Windows path normalisation edge cases. |
| UNI2-IM asset packs | **CONFIRMED** (source) | Directory conventions and lookup order for `BasePals`, `Patches`, `StageIcons`; `Shaders` seeding/runtime scan. Shipped `BasePals` PNGs structurally inspected (1,500×1,300 indexed, 30 files). | Actual rendered results; binary formats of `.pack` files; runtime palette semantics. |
| UNI2-IM distribution/updates | **CONFIRMED** (source) | Manifest formats, catalog flow, trusted-host and checksum rules, updater allowlist/rollback, packaging scripts. | Network behaviour (WinINet redirects/TLS), GitHub API limits, Windows file locking, release attestation reality. |
| Community claims | **UNSUPPORTED / UNKNOWN** | Leads identified: Hantei-kun (`.pal`), inbirth.wiki.gg (portrait gallery), UNI2-IM wiki format notes. Several wiki structural descriptions were independently checked in E-011–E-020 (see D-12). | Hantei-kun and other community tools were not inspected; runtime claims remain unverified. |
| MCP server and Skills (this project) | **CONFIRMED** (this project) | Local stdio MCP server exposing 15 tools and read-only `docs/`/`skills/` resources; four `SKILL.md` skills validated by `docs check`; protocol, bounds and traversal tests run over real subprocesses on Linux and Windows Python 3.13.5 under Wine 10 (E-007, E-008). | No new format knowledge, no writers, no pixels or runtime behaviour; not tested in a GUI MCP/OpenCode session, native Windows or in-game UNI2-IM runtime; skill text not model-evaluated. |
| Localized documentation (this project) | **CONFIRMED** (this project) | Complete pt-BR and Spanish mirrors of every page under `docs/`, localized root policy docs (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) and skill reference copies (`SKILL.pt-BR.md`, `SKILL.es.md`); completeness, non-empty text and links checked by `docs check` and tests (E-009). | Translation drift after future English edits; no external native-speaker review or automated semantic-equivalence check. |

## Toolkit coverage (verified by tests and real files)

| Capability | Command | Status |
|---|---|---|
| Scan `d/` indexes | `uni2-mod-doc archive scan <d_dir>` | Implemented; verified on installed game (0 errors, 0 warnings). |
| Inspect one index | `archive info`, `archive list` | Implemented; synthetic + real. |
| Extract one archive entry | `archive extract`, `archive extract-path` | Implemented; verified on 3 real entries; safe overwrite/bounds/path rules tested. |
| Inspect / validate `.pat` | `pat inspect`, `pat validate` | Implemented; verified on 3 real files and used read-only across all 591 installed `.pat` files (0 issues). Exposes optional-`PANA` status, `PRAS`, and `PPTE`/`PGTE` `reference_size`. |
| Extract PAT atlas DDS | `pat extract-dds` | Implemented; verified on 3 real files (7 DDS payloads, 4 from RLE); 911/911 PAT atlases had valid DDS headers in the census. |
| Decode RLE | `pat.rle_decode` | Implemented; tested with synthetic and real streams; 431/431 RLE atlases complete in census. |
| Registry validation | `registry list`, `registry validate` | Implemented; tested. |
| Repository docs/hygiene check | `docs check` | Implemented; tested; validates skills, `opencode.json` presence and complete pt-BR/Spanish translations with valid links. |
| MCP server over stdio | `mcp serve --root .` | Implemented (0.2.0); 15 tools + `uni2://docs/` and `uni2://skills/` resources; subprocess protocol tests; 13 read-only, 2 explicit-output extractors; verified on Linux and Windows Python 3.13.5 via Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Four skills implemented (0.2.0), with pt-BR/es reference copies (0.3.0); frontmatter/body validated by `docs check` and `tests/test_skills.py`; registered via `opencode.json`. |
| Documentation translations | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Complete mirrors added (0.3.0); translation completeness and links verified by `docs check` and tests. |
| Structural surveys (external scripts) | not part of the CLI | Read-only 0.4.0 surveys of all `.pat`, loose `.dds`, `.cg`, `.img`, `.ha6`, `.pal`, `.wav`, `.lst`/`.csv`/`.txt`, fbxex stage dirs, replay aggregates and `uni2.exe` string tokens; scripts/results live outside the repository. |
| Write / repack / encode / convert | — | Not implemented; gated (see [ROADMAP.md](../../ROADMAP.md)). |

## Recent changes in status

- **2026-12-30 (0.4.0):** Full verification/documentation pass. Read-only census of all 591 `.pat`
  entries (0 issues) and parser extensions for optional `PANA`, `PRAS` and `PPTE`/`PGTE` reference
  sizes; surveys of loose DDS (2,809), `.cg` (112), `.img` (84), `.ha6` (143), `.pal` (114) with
  `BasePals` PNGs (30), `.wav` (11,907), text/list entries, fbxex stage models (29 dirs), replay
  aggregates (918) and `uni2.exe` tokens; source cross-checks in `DdsImage.cpp`, `CgImage.cpp`,
  `BasePals.cpp`/`PngPalette.cpp`, `StageArchive.cpp`, fbxex writers/readers, audio-list/sound-pack
  code and replay code. No writers or runtime claims were added; unknown formats remain
  UNKNOWN/empty tooling.
- **2026-12-30 (0.3.0):** Complete Brazilian Portuguese and Spanish documentation mirrors
  (`docs/pt-BR/`, `docs/es/`), localized root policy documents and skill reference translations,
  plus translation completeness checks. The toolkit/CLI/MCP/translation suite (34 tests at that
  release) and real-game checks were also executed with Windows Python 3.13.5 under Wine 10
  (E-008); native Windows and in-game UNI2-IM runtime remain untested.
- **2026-12-30 (0.2.0):** Local stdio MCP server and four Agent Skills added on top of the
  verified read-only functions; no new format claims. Tool list, resources, protocol handshake,
  bounds/path protections and all 15 tools are exercised by `tests/test_mcp.py`; skill structure is
  checked by `docs check` and `tests/test_skills.py`.
- **2026-12-30 (0.1.0):** Foundation established. Archive and PAT readers verified against the installed
  game; UNI2-IM source audit completed for API v7, modules, manifests, Lua bindings, asset packs
  and distribution; guide/source discrepancies documented.
- Earlier working assumptions that turned out wrong (now corrected in docs):
  - `MODDING_GUIDE.md`'s native API v2 is stale; the source defines v7.
  - The module list in `MODDING_GUIDE.md` is incomplete (7 of 14 keys).
  - `Assets = ...` in `addon.ini` is display-only; asset discovery is by directory convention.

## Confidence in the foundation itself

The toolkit's behaviour on the verified subset is covered by 35 synthetic/repository tests plus 3
opt-in real-game tests (skipped when `UNI2_GAME_DIR` is unset), for 38 tests total, and recorded
real-file runs; the same 0.3.0 suite also passed with Windows Python 3.13.5 under Wine 10 (E-008,
E-009), while the 0.4.0 additions are verified on Linux (E-021). Translation completeness is
validated mechanically; prose accuracy relies on review against the English source. The MCP
server reuses the same tested functions and adds protocol/traversal/bounds tests; the skills are
instructions validated structurally, not independently executed by a model in CI. The main
residual risk is now **semantics and runtime**: structure is surveyed across the installed build,
but sprite/part/`PRAS`/`PPTE`/`PGTE` meaning, `.ha6`/`.pal`/`fbxex`/`.img` runtime use, audio
substitution, replay playback and rebuild acceptance remain UNKNOWN without controlled in-game
tests. See [open-questions.md](open-questions.md) for the backlog and
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) for what each gap
means for rebuilding resources.
