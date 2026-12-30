# Evidence log

Dated record of the experiments behind the CONFIRMED and STRONGLY SUPPORTED claims in this
repository. Inputs are hashed; extracted outputs are never committed. Paths such as
`/tmp/opencode/verify` are temporary working directories on the research machine.

Environment: Linux host, Python 3.13.5, `uni2-mod-doc` 0.1.0 (E-001–E-006) / 0.2.0 (E-007–E-008) /
0.3.0 (E-009) / 0.4.0 (E-010–E-021), UNI2-IM source at commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4), Steam installation of app `2076010`.
Read-only survey scripts and raw JSON results for 0.4.0 live outside the repository; only
aggregate counts, hashes and paths needed as evidence are recorded here. No game assets or
player identifiers are committed.

---

## E-001 — UNI2-IM source snapshot (2026-12-30)

- Source: `Zanaylo/UNI2-Improvement-Mod`, commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
  (2026-12-27). Version macros: `UNI2_IM_VERSION_MAJOR 1`, `MINOR 1`, `PATCH 4`
  (`src/Core/info.h:4-8`).
- Licence: GPL-3.0. Read-only reference; no code copied into this MIT repository.
- Supported game constants: `UNI2_IM_SUPPORTED_GAME_VERSION "Ver.0.10.0"`, stamp `0x6ad1f4af`,
  image size `0x44e5000` (`src/Core/info.h:17-19`).
- Key code facts recorded with citations in
  [improvement-mod/overview.md](../improvement-mod/overview.md) and related pages:
  - Archive index reader: `src/Game/Files/GameArchive.cpp:13-23` (sizes and limits), `:62-74`
    (exact size equation), `:130-200` (index acceptance and entry reading), `:227-249`
    (exact-then-suffix lookup), `:284-322` (read path).
  - PAT reader: `src/Screens/PatReader.cpp:7` (body `0x20`), `:14-17` (tag sets), `:25-46`
    (resync), `:81-102` (surface sizes), `:104-137` (RLE), `:139-211` (atlas), `:213-299` (parts),
    `:301-350` (sprite tags), `:352-409` (patterns), `:411-422` (pattern loop), `:436-461`
    (top-level walk).
  - Native API: `src/Addons/AddonApi.h:6-8` (version 7, export names), `:86-...` (host struct);
    `src/Addons/AddonManager.cpp:784` (`host.apiVersion`), `:976-1013` (native load), `:1017-1020`
    (Addons root), `:1022-1044` (module activation before freeze).
  - Modules: `src/Core/Config/FeatureCatalog.cpp:5-20` (14 entries); `src/Core/Config/settings.def:285-298`
    (repair defaults); `src/Core/Config/default_ini.h:208-223` (fresh defaults, all 1);
    `src/Core/Config/Features.cpp:60-82` (freeze and transient enable).
  - Manifests: `src/Addons/AddonManifest.cpp:34-71,75-138`; `src/Game/Files/ModManifest.cpp:27-44`
    and following.
  - Lua bindings: `src/Addons/LuaBindingsCore.cpp:1355-1493`; `LuaBindingsMedia.cpp:730-813`;
    `LuaBindingsUi.cpp:569-623`; `LuaBindingsRml.cpp:257-282`; `LuaBindingsSocket.cpp:50-60`;
    `LuaBindingsMissions.cpp:169-181`; `LuaBindingsTraining.cpp:357-373`.
  - Asset consumers: `src/Game/Customize/BasePals.cpp:16-19,87-106`; `src/Game/Patches/BundledPack.cpp:38-50,107-123`;
    `src/Game/Stages/StageIcons.cpp:21-30,91-100`; `src/D3D9/Post/BundledShaders.cpp:39-50,110-124`;
    `src/Core/utils.cpp:133-156`.
  - Distribution: `src/Addons/AddonUpdateCheck.cpp:42-45,791-804,819-821`; `tools/package_addons.ps1:41-91`;
    `tools/package.ps1:65-118`; `addons/catalog.json`.
- **Confidence:** CONFIRMED (source reading).

---

## E-002 — Installed game metadata (2026-12-30)

| Item | Value |
|---|---|
| Steam app / manifest | `2076010` / `appmanifest_2076010.acf` |
| `buildid` | `26038165` |
| `StateFlags` | `4` |
| `SizeOnDisk` | `16,468,879,529` bytes |
| `uni2.exe` size | `6,921,216` bytes |
| `uni2.exe` SHA-256 | `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba` |
| PE machine | `0x14c` (x86) |
| PE TimeDateStamp | `0x6ad1f4af` |
| PE SizeOfImage | `0x44e5000` |

The TimeDateStamp and SizeOfImage match UNI2-IM's supported constants for "Ver.0.10.0"
(`src/Core/info.h:17-19`). The on-disk executable is small because the game's resources live in
`d/`; this is not a discrepancy.

Game root listing at the time of research: `Movie`, `Save`, `UNI2-IM` (installed mod state),
`UNI2IMUpdater.exe`, `UNI2IMUpdater.exe.old`, `UNI2ModLoader.exe`, `d`, `dinput8.dll`,
`opencode.json`, `steam_api.dll`, `uni2.exe`. There is no loose `bg` directory at the root; stage
files are archive entries (see E-003).

**Confidence:** CONFIRMED (game).

---

## E-003 — `d/` inventory and index validation (2026-12-30)

Command:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc archive scan "/path/to/game/d" --json
```

Result on the research installation:

| Metric | Value |
|---|---|
| Files in `d/` | 111 |
| Total bytes in `d/` | 16,262,962,472 |
| Indexes found | 27 |
| Indexes valid | 27 |
| Non-index files skipped | 84 |
| Folders | 1,126 |
| Entries | 20,188 |
| Declared entry bytes | 16,092,311,770 |
| Entry record sizes observed | `[80]` |
| Index file size range | 272 – 574,128 bytes |
| Errors | none |
| Warnings | none |

Every referenced archive exists, every entry is within its archive's bounds, and every index
satisfies the exact size equation `64 + folders*128 + files*entry_size`. UNI2-IM's log line format
("GameArchive: 1126 folder(s) across 27 archive(s)") agrees with these counts.

Top-level folder entry counts (first path segment):

| Folder | Entries | Folder | Entries |
|---|---:|---|---:|
| `se` | 11,908 | `___S_Chinese` | 318 |
| `grpdat` | 3,196 | `___T_Chinese` | 297 |
| `BattleRes` | 1,037 | `___Korean` | 289 |
| `bg` | 899 | `___German` | 264 |
| `data` | 773 | `___Spanish` | 264 |
| `___Italian` | 264 | `___French` | 264 |

Other top-level folders seen: language trees (`___*`), `System` (98), `Shader` (25), `script` (17),
`DLC` (14), `Bgm` (1), `Movie` (1).

Entries by extension (case-insensitive, lower-case):

| Extension | Count | Extension | Count | Extension | Count |
|---|---:|---|---:|---|---:|
| `.wav` | 11,907 | `.pat` | 591 | `.bin` | 29 |
| `.dds` | 2,809 | `.lst` | 170 | `.json` | 29 |
| `.csv` | 1,785 | `.ha6` | 143 | `.png` | 12 |
| `.dat` | 1,340 | `.pal` | 114 | `.fbx` | 7 |
| `.txt` | 924 | `.cg` | 112 | | |
| | | `.img` | 84 | | |
| | | `.bmp` | 56 | | |
| | | `.ini` | 43 | | |
| | | `.fnt` | 33 | | |

Observations recorded without interpretation:

- Every entry record in the installed indexes has its first 32-bit field (`field0`) equal to 0.
- The second field (`field4`) often equals a DDS surface size (for example `4,194,432` appears 706
  times, `262,272` appears 180 times). Its meaning is not verified.
- The header's third dword and the two unknown dwords in each folder record vary; not interpreted.
- Stage-related entry names found in the archives include `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`,
  `object.txt`, `stage_color.img`, `BgList.txt` and `BgList_str.txt`. The seven `.fbx` entries are
  in `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` and `bg\bg090`.

**Confidence:** CONFIRMED (game) for layout and counts; UNKNOWN for the uninterpreted fields.

---

## E-004 — Three real `PAniDataFile` (`.pat`) files (2026-12-30)

Entries were located through the `d/` scan and extracted read-only to `/tmp/opencode/verify`:

| File | Index file | Archive | Folder | Offset | Size |
|---|---|---|---|---|---:|---:|
| `sys_combo00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\System` | `0x376d1143` | 550,550 |
| `round_d00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\Announce` | `0x0` | 8,883,349 |
| `round_tutorial00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\Announce` | `0x8f8d15` | 1,107,989 |

Extraction (`archive extract-path ... --force`) reproduced each declared size; SHA-256 of the
extracted files:

| File | SHA-256 |
|---|---|
| `sys_combo00.pat` | `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2` |
| `round_d00.pat` | `fdd166956752c036f3a66ac13310dc422df8be19a971af55bea1259646228cc0` |
| `round_tutorial00.pat` | `40dee8723cea1e6fa4ca966f9f216657b955e9c5eb8d958f3087794bb964ceed` |

Structural validation (`pat validate` and `pat inspect --json`): all three files have the
`PAniDataFile` signature at 0, `_STR` at `0x20`, `_END` as the last 4 bytes, zero trailing bytes
and zero issues.

| File | Patterns | Sprites | Parts | Atlases | Parts referencing an atlas ID absent as `PGST` in the file | Empty part names |
|---|---:|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 198 | 3 | 9 | 0 |
| `round_d00.pat` | 322 | 5,391 | 219 | 3 | 12 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 37 | 1 | 8 | 1 |

No duplicate pattern names were found; all sprites reference existing part IDs. The missing-atlas
observation is recorded, not treated as a warning: parts can reference atlas IDs that are not
defined as `PGST` blocks in the same file (likely shared/global atlas IDs, unverified).

Atlas details:

| File | Atlas ID | `PGNM` name | Dimensions | Format | Storage | Packed | Plain / stream | DDS bytes | DDS SHA-256 |
|---:|---|---|---|---|---|---:|---:|---:|---|
| `sys_combo00.pat` | 0 | `sys_combo00.dds` | 256×256 | 21 | RLE | 111,339 | 262,272 / 111,323 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | `sys_combo03.dds` | 256×256 | 21 | RLE | 70,974 | 262,272 / 70,958 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | `sys_combo02.dds` | 256×256 | 21 | RLE | 200,902 | 262,272 / 200,886 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | `round_c00.dds` | 1024×1024 | 21 | direct | 4,194,432 | 4,194,432 / — | 4,194,432 | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | `round_c01.dds` | 1024×1024 | 21 | direct | 4,194,432 | 4,194,432 / — | 4,194,432 | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | `rc_tsubu00.dds` | 256×256 | DXT5 | RLE | 57,627 | 65,664 / 57,611 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | `round_t00.dds` | 512×512 | 21 | direct | 1,048,704 | 1,048,704 / — | 1,048,704 | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Notes:

- "Packed" is the `PGT2+4` dword. For direct atlases it equals `surface + 128` (for example
  4,194,432 = 128 + 4,194,304). For RLE atlases the declared stream length at `PGT2+36` is 16 bytes
  smaller than the packed value in all four observed cases (for example 111,323 vs 111,339);
  `PatReader` reads `PGT2+36` as the stream length. This is recorded as observed.
- RLE decode results: all four streams produced exactly `plainLen` bytes (262,272 or 65,664),
  consumed the full declared stream (consumed == declared length), and began with a valid DDS
  header. No incomplete RLE stream was found.
- DDS header fields observed:
  - Format 21 (ARGB): bytes 0–3 `DDS `, `dwSize` 124, `dwFlags` `0x1007`, `dwHeight`/`dwWidth`
    matching the atlas, pitch equal to width, `ddspf.dwSize` 32, `ddspf.dwFlags` `0x41`,
    `dwRGBBitCount` 32, masks R `0x00ff0000`, G `0x0000ff00`, B `0x000000ff`, A `0xff000000`,
    `dwCaps` `0x1002`.
  - DXT5: `ddspf.dwFlags` `0x4`, fourCC `DXT5`, `dwCaps` `0x1000`.
- `pat extract-dds` was also exercised into `/tmp/opencode/...` directories; extracted files are
  game assets and are not committed.

**Confidence:** CONFIRMED (game + source) for the structural subset and RLE/DDS payloads.

---

## E-005 — `PatReader.cpp` behaviour cross-check (2026-12-30)

Source reading of `src/Screens/PatReader.cpp` at the pinned commit, compared with E-004:

- Body starts at `0x20` (`kBody`, line 7). Top-level tags `P_ST`, `PPST`, `PGST`, `VEST`, `_END`
  (line 14); cut-out tags lines 15–16; atlas tags line 17.
- Surface sizes (lines 81–102): `DXT5` and `DXT1` block sizes; numeric formats 21/22 → 4 bytes per
  pixel; 23/25/26 → 2 bytes per pixel; anything else → 0 (no DDS).
- RLE (lines 104–137): output zero-filled to `size`; non-zero byte is a literal; `0x00` requires
  two more bytes within both stream and file (`value`, `count`), otherwise the loop breaks; count
  is clamped to remaining space.
- Atlas (lines 139–211): `PGNM` skipped as `4 + 0x20`; unknown tags skipped by `+= 8`; `PGT2`
  reads packed at +4, width +8, height +12, format at +16; direct when
  `packed == surface + 128`, data at `PGT2 + 28`; otherwise stream length at +36, plain length at
  +40, data at +44; RLE decoded only when `128 < plainLen <= 64 MiB`; atlas is added to the
  document only if the decoded DDS buffer is non-empty; resync begins at `streamAt + streamLen`
  (or current position) using the atlas tag set.
- Our parser adds checks not present in `PatReader`: RLE completion/consumption tracking, DDS
  header validation, dimension and size consistency, missing `_END`, trailing bytes, and the
  structural issue list. These additions do not change which bytes are decoded or extracted.

**Confidence:** CONFIRMED (source).

---

## E-006 — Toolkit test suite at 0.1.0 (2026-12-30)

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` runs 23 tests: 21 synthetic
  archive/PAT/RLE/CLI/registry/docs tests pass and 2 opt-in real-game tests skip when
  `UNI2_GAME_DIR` is unset.
- Synthetic fixtures in `tests/fixtures.py` build indexes with 80- and 64-byte records and minimal
  PAT files with direct and RLE atlases; no game data is used in the committed test suite.
- Opt-in real-game tests (`tests/test_real_game.py`) run only when `UNI2_GAME_DIR` points at a
  `d/` directory. Run against the research installation with
  `UNI2_GAME_DIR=".../d" PYTHONPATH=src python3 -m unittest tests.test_real_game -v`, both pass:
  the scan reports 27 indexes / 1,126 folders / 20,188 entries with no errors, and
  `grpdat\System\sys_combo00.pat` is extracted to a temporary directory, validated, and its three
  atlas DDS payloads are extracted and removed with the temporary directory.
- `examples/inspect_installation.py <d_dir>` performs the same read-only scan, temporary `.pat`
  extraction and PAT summary, and deletes the temporary directory.
- `PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .` and
  `PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .` pass on the published tree.
- GitHub Actions CI (`https://github.com/mistowest/Uni2-Mod_Doc/actions/runs/52789483616`)
  completed successfully on Python 3.11, 3.12 and 3.13 (test suite, registry validation, docs
  check and CLI smoke test). `tests/test_real_game.py` skips in CI because `UNI2_GAME_DIR` is not
  set; it was run successfully on the research installation as noted above.

**Confidence:** CONFIRMED (this project).

---

## E-007 — MCP server and Agent Skills at 0.2.0 (2026-12-30)

Scope: new agent integration surfaces only. No new game format, UNI2-IM behaviour or runtime
compatibility claims were added.

Commands and results on the research tree:

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **30 tests**: 28 synthetic and
  repository tests pass; 2 opt-in real-game tests skip when `UNI2_GAME_DIR` is unset.
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → all
  **30 tests pass**, confirming the shared `inspect_index_file` refactor did not change
  `archive info` or the real-game scan/extraction results from E-003/E-004.
- `PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .` → `docs check OK` (now also validates
  `opencode.json` presence and the four skills).
- `PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .` → `registry OK`.
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.2.0`.

MCP stdio smoke (piped newline-delimited JSON-RPC, `mcp serve --root .`):

- `initialize` with protocol `2025-06-18` returned `serverInfo` `{"name":"uni2-mod-doc",
  "version":"0.2.0"}`, `capabilities.tools.listChanged=false`,
  `capabilities.resources.subscribe=false`, and read-only/asset-handling instructions.
- `ping` returned `{}`; `tools/call` for `docs_search` returned `isError: false` with JSON text
  content; stdout contained only protocol lines and no diagnostics.
- `tools/list` returns 15 tools: `archive_scan`, `archive_index_info`, `archive_list_folders`,
  `archive_list_entries`, `archive_extract_path`, `pat_inspect`, `pat_validate`,
  `pat_extract_dds`, `registry_list`, `registry_get`, `registry_validate`, `docs_list`,
  `docs_search`, `docs_read`, `docs_check`.

Automated coverage added (`tests/test_mcp.py`, `tests/test_skills.py`):

- Real subprocess `mcp serve` handshake, notifications (no response), `ping`, protocol fallback to
  `2025-06-18` for an unsupported requested revision, `tools/list` schemas/annotations,
  `resources/list` and `resources/read`, empty `resources/templates/list`.
- Protocol errors: unknown method `-32601`, malformed JSON `-32700`, unknown tool/argument/type/
  out-of-range/missing argument `-32602`, unknown/excluded resource `-32002`.
- All 15 tools executed end-to-end: synthetic archive fixture (1 index, 2 folders, 2 entries) for
  scan/index_info/paginated folder+entry listing/extract_path; extracted synthetic PAT for
  validate/inspect details bounds/extract_dds; repository registry and docs tools; `docs_check`
  returns `ok: true`.
- Safety: existing output refused unless `force: true`; invalid PAT refused for DDS extraction;
  docs/resource traversal, non-Markdown and hidden/excluded paths rejected; oversized stdio
  message rejected with `-32600` and the next message still handled; stderr empty in subprocess
  tests.
- Skills: four directories under `skills/` with `SKILL.md`, path-derived kebab-case IDs,
  frontmatter `name`/`description`, non-empty bodies, relative links checked; `opencode.json`
  declares `"skills": ["./skills"]`; malformed synthetic skills produce the expected error codes.

Protocol/agent conventions checked against `https://opencode.ai/docs/skills` (fetched
2026-12-30): skill IDs are derived from the path and recommended as lowercase kebab-case; the
frontmatter `description` is what makes a skill discoverable; directory-form skills use
`<source>/<id>/SKILL.md`; extra sources are added through the `skills` array in `opencode.json`.
OpenCode's MCP configuration (`mcp.servers`, `type: "local"`, command array, optional `cwd`,
`environment`, `protocol: "legacy"`) was used for the documented examples; `protocol: "legacy"`
selects the classic handshake implemented here.

Limits: no GUI MCP client or OpenCode session was run; skill text was not evaluated against a
model in CI; Windows-specific paths and runtime behaviour remain untested; the server adds no
format knowledge, writers or pixel decoding.

GitHub Actions CI (`https://github.com/mistowest/Uni2-Mod_Doc/actions/runs/52792298162`, commit
`19d1bc4`) completed successfully on Python 3.11, 3.12 and 3.13 (30-test suite with real-game
tests skipped because `UNI2_GAME_DIR` is unset, `registry validate`, `docs check`, CLI smoke and
the MCP stdio smoke test checking `serverInfo.name == "uni2-mod-doc"` and 15 tools).

**Confidence:** CONFIRMED (this project) for local runs; agent-client GUI interoperability is
**EXPERIMENTAL/UNKNOWN** beyond the protocol tests above.

---

## E-008 — Windows Python under Wine verification (2026-12-30)

Scope: run the same toolkit, CLI, real-game tests and MCP stdio checks from a Windows Python
interpreter under Wine, without launching or modifying the game.

Environment:

- Host: Linux (same machine as E-001–E-007), system Wine 10.0 (`wine-10.0`, Debian
  `10.0~repack-6`), temporary 64-bit prefix `WINEPREFIX=/tmp/opencode/wineprefix`,
  `WINEARCH=win64`, `WINEDEBUG=-all`. The running Steam/GE-Proton session and the game files were
  left untouched.
- Interpreter: official Python 3.13.5 embeddable amd64 ZIP from python.org, unpacked under
  `/tmp/opencode/winpy/py313` (archive SHA-256
  `7d2650fd9d1b9d002d4a315d5f354247fd6a44f30517c7ef577b08f57a0fb6d9`). Reported version:
  `3.13.5 (tags/v3.13.5:6cb20a2, Jun 11 2025, 16:15:46) [MSC v.1943 64 bit (AMD64)]`;
  platform `win32` / `Windows 10`.
- Game files were accessed read-only through Wine drive `Z:`:
  `Z:\home\mrwest\.local\share\Steam\steamapps\common\UNDER NIGHT IN-BIRTH II Sys Celes\d`.

Commands and results (run from the repository root):

- `wine python.exe -m unittest discover -s tests -t . -v` (no `UNI2_GAME_DIR`) → **30 tests**,
  28 synthetic/repository tests pass, 2 opt-in real-game tests skip, `OK` (3.887 s).
- `UNI2_GAME_DIR='Z:\home\mrwest\...\UNDER NIGHT IN-BIRTH II Sys Celes\d' wine python.exe -m
  unittest discover -s tests -t . -v` → **30 tests, all pass**, `OK` (5.175 s). This covers
  `test_mcp.py` (real Windows subprocess stdio), `test_skills.py`, synthetic archive/PAT tests and
  the two real-game tests (installation scan and `sys_combo00.pat` extraction/validation/DDS
  extraction) using Windows path APIs under Wine.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.2.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 files, 27/27 valid indexes,
  1,126 folders, 20,188 entries; extracted `grpdat\System\sys_combo00.pat` (550,550 bytes,
  SHA-256 `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 patterns, 2,082
  sprites, 198 parts, 3 RLE atlases, 0 issues — matching the Linux results.
- Windows Python driver spawning `sys.executable -m uni2_mod_doc mcp serve --root Z:\...\Uni2-Mod_Doc`:
  `initialize` returned `serverInfo` `{"name":"uni2-mod-doc","version":"0.2.0"}`, 15 tools,
  `archive_scan` on the real `d/` returned `ok`, 27 indexes, 1,126 folders, 20,188 entries, no
  errors/warnings; `docs_check` and `registry_validate` returned `ok: true`; `ping` returned `{}`;
  stderr empty.
- Read-only observation while verifying: the latest UNI2-IM session log on this machine reports
  `UNI2 Improvement Mod 1.1.4 starting, loaded as DINPUT8.dll`, environment
  `Wine/Proton 11.0 on Linux`, and `CodeSignatures: 306 of 306 game functions verified`. This is
  an observation of the user's running game session, **not** a controlled test of add-ons, File
  Mods or module behaviour.

Safety: file listing with name, size and mtime for the game's `d/` (111 files) was identical
before and after the Linux and Wine runs; all extraction tests wrote under temporary directories
in the Wine prefix or host `/tmp`, and the repository working tree stayed clean.

Limits: Wine is not native Windows; no native-Windows run, no GUI MCP/OpenCode client, no game
launch, no in-game UNI2-IM add-on/File Mod test and no 32-bit Windows Python run were performed.
`test_real_game.py` and the MCP smoke only read game files.

**Confidence:** CONFIRMED (this project, Windows Python 3.13.5 on Wine 10) for the toolkit/CLI/MCP
runs above; native Windows and in-game UNI2-IM runtime behaviour remain **UNKNOWN/untested**.

---

## E-009 — Complete pt-BR and Spanish documentation mirrors (2026-12-30)

Scope: complete localized documentation, root policy documents, skill reference copies, automated
translation checks and Linux plus Windows/Wine verification. No new format or runtime knowledge is
added.

Completed content:

- All 39 English pages under `docs/` are mirrored at the same relative path under `docs/pt-BR/`
  and `docs/es/` (39 pages per locale), preserving headings, code blocks, commands, paths, hashes
  and confidence labels.
- Ten localized root files: `README.pt-BR.md` / `README.es.md` matching the 0.3.0 English README,
  plus `.pt-BR.md` and `.es.md` copies of `CONTRIBUTING`, `SECURITY`, `ROADMAP` and `CHANGELOG`.
- Eight skill reference translations: `SKILL.pt-BR.md` and `SKILL.es.md` for each of the four
  skills; the English `SKILL.md` remains the canonical file loaded by agents.
- `check_translations`, `check_skills` and `check_links` enforce root mirrors, every English docs
  mirror, no orphan localized docs, non-empty/non-identical translated text, skill copies and
  relative links. `tests/test_translations.py` adds four tests; diagnostic paths are normalized to
  POSIX `/` separators so Windows results match Linux.

Commands and results on Linux (Python 3.13.5):

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34 tests**: 32
  synthetic/repository tests pass, 2 opt-in real-game tests skip, `OK` (0.623 s).
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34
  tests, all pass**, `OK` (0.916 s).
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`;
  `python3 -m compileall -q src tests examples` clean; all 9 JSON files under
  `schemas/resource-formats/` plus `opencode.json` parse.
- MCP stdio smoke (`mcp serve --root .`): `initialize` returned version `0.3.0` and 15 tools;
  `archive_scan` on the real `d/` returned 27/27 valid indexes, 1,126 folders, 20,188 entries and no
  errors/warnings; `docs_search`/`docs_read` resolved English and localized docs;
  `resources/read` returned `uni2://docs/es/README.md` and
  `uni2://skills/uni2-pat-inspection/SKILL.es.md`; `docs_check` and `registry_validate` returned
  `ok: true`; `ping` returned `{}`; stderr empty.

Windows Python 3.13.5 under Wine 10 (same environment as E-008):

- `wine python.exe -m unittest discover -s tests -t . -v` without `UNI2_GAME_DIR` → **34 tests**,
  32 synthetic/repository tests pass, 2 real-game tests skip, `OK` (6.887 s).
- The same command with `UNI2_GAME_DIR` set to the read-only `Z:` game `d/` → **34 tests, all pass**,
  `OK` (8.080 s), including real Windows subprocess MCP stdio, translation/skill checks and both
  real-game tests.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`; `docs check --root .` →
  `docs check OK`; `registry validate --root .` → `registry OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 files, 27/27 valid indexes,
  1,126 folders, 20,188 entries; extracted `grpdat\System\sys_combo00.pat` (550,550 bytes, SHA-256
  `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 patterns, 2,082 sprites,
  198 parts, 3 RLE atlases, 0 issues.
- Windows MCP stdio smoke returned version `0.3.0`, 15 tools, the same 27/27 real `archive_scan`
  counts, localized `docs_read` and `resources/read` results, `docs_check`/`registry_validate`
  `ok: true`, `ping` `{}` and empty stderr.

Safety: the sorted listing of the game's `d/` files (name, size, mtime; 111 files) had the same
SHA-256 (`7f39e7253bed521e671fd4ebdf81585fe564a0936678ea7c4c3b48ed0889694f`) before and after the
Linux and Wine runs. All extraction tests wrote to temporary directories outside the repository
and game directory.

Limits: translation checks are mechanical; no automated semantic-equivalence check or external
native-speaker review was performed, and English remains authoritative. Wine is not native Windows;
no GUI MCP/OpenCode client, game launch or in-game UNI2-IM runtime test was performed.

**Confidence:** CONFIRMED (this project) for complete mirrors, checks and Linux/Windows-Wine test
runs above; semantic equivalence of translations beyond structural/link checks is not independently
verified.

---

## E-010 — Archive index extra-field correlations (2026-12-30)

Scope: read-only statistical analysis of all 27 installed index files (1,126 folders, 20,188
entries; see E-003) using an external research script. Only aggregate relations were recorded;
no game files were modified.

- Header dword at +8 equals both the referenced archive file size and the sum of entry sizes in
  27/27 indexes (range 124 – 2,046,465,225 bytes).
- Folder dword at +4 equals the cumulative entry count before that folder in 1,126/1,126 folders.
- Folder dword at +8 follows `u2[0] = 0; u2[i] = (u2[i-1] + start_offset_i) mod 2^32`, where
  `start_offset_i` is the sum of entry sizes in earlier folders, in 1,126/1,126 folders.
- Folder entry regions are contiguous with zero gaps and no overlaps in all indexes; the first
  folder starts at archive offset 0 in 27/27 indexes.
- Exact duplicate folder groups: 0. Suffix-collision groups: 210 (group sizes: 2→4, 9→147,
  10→2, 18→29, 29→28). Eight language-prefixed trees (`___English` … `___T_Chinese`) each have 73
  folders. 1,239 file names occur in more than one folder (most frequent: `winmes.csv`, 224).
- Entry `field0` (always 0) and `field4` (often a DDS surface size) remain uninterpreted.

**Confidence:** CONFIRMED (this project) for the arithmetic relations and counts above;
**UNKNOWN** for the intended semantics of the fields and the reason for suffix collisions (Q-12,
Q-13).

---

## E-011 — Full `.pat` census and parser extensions (2026-12-30)

Scope: all 591 `.pat` archive entries (1,689,309,167 bytes) were extracted one at a time to
memory/temporary storage and parsed read-only with the toolkit's PAT parser plus 0.4.0 extensions
(optional `PANA`, `PRAS` payload, `PPTE`/`PGTE` reference sizes). Aggregate counts only; no `.pat`
content is committed.

Census totals:

- 591/591 files parsed with **0 issues**; 78,422 patterns, 675,695 sprites, 93,938 parts and 911
  atlases; 911/911 atlases carry a valid DDS header; 480 direct + 431 RLE atlases; all 431 RLE
  atlases decoded to exactly `plainLen` and consumed their stream.
- Atlas formats: numeric `21` = 583, `DXT5` = 318, `DXT1` = 10.
- 12 unnamed patterns (no `PANA`) in 3 files:
  - `data\_coloredit\edit_chr024.pat` (SHA-256
    `27efc5a85876c5efb6be0ce1c343131f7e9a13e12cafde1b07a772e77a5088dd`): 6 unnamed of 728
    patterns, 556 parts, 2 atlases.
  - `data\_csel\csel_chr007.pat` and `grpdat\Network\new\avater\ava_chr007.pat` (byte-identical,
    SHA-256 `fb9803d4b4cf2e86aafdbddd4ade880c8a0f4743ac7729a8cf9423c7fa6d44fb`): 3 unnamed each
    of 725 patterns, 600 parts, 1 atlas.
- `PRAS` payload (two i32 at +4/+8): 1,772 occurrences — 882 each in
  `data\_coloredit\edit_chr027.pat` and `data\chr027\chr027.pat`, 4 each in
  `data\_coloredit\edit_chr020.pat` and `data\chr020\chr020.pat`. Payload pairs: `(0,-100)` 868,
  `(0,-200)` 852, `(0,-110)` 16, `(0,-10)` 8, `(0,-114)` 8, `(0,-115)` 8, `(0,-50)` 4,
  `(0,-55)` 4, `(0,-57)` 4.
- `PPTE` (part reference size, two u16 at +4) present in 93,938/93,938 parts; dimension range
  32–2,048, no zero dimensions. Most frequent pairs: 1024×1024 (56,672), 2048×2048 (19,545),
  512×512 (8,137), 2048×1024 (5,842), 512×256 (1,295), 1024×2048 (908), 1024×512 (733),
  256×256 (543), 128×128 (228). `PGTE` present in 911/911 atlases; most frequent: 1024×1024 (298),
  512×256 (253), 512×512 (177), 256×256 (57), 2048×2048 (55), 128×128 (38), 2048×1024 (26).
- Duplicate pattern names: 25 files, 150 excess occurrences. Missing sprite→part references: 0.
  Non-zero `PPTP` atlas references: 88,082, of which 64,891 (73.67%) point to an atlas ID not
  embedded in the same file; 543 files have at least one such reference, 44 files have all
  references embedded; 121 distinct missing atlas IDs and 20 distinct present IDs were observed.
- `PPSS` size relation: `width == (PPUV.w * PPTE.width) // 256` and the equivalent height formula
  hold for 93,915/93,938 parts (99.976%). Mismatches: 14 width, 21 height, 12 both (23 union
  parts; 8 deduplicated groups). Affected part IDs only: 117, 120, 121, 123, 124, 175, 390, 393,
  756; paths in `grpdat\CSel\csel00.pat` across the 8 language trees and base, `data\_coloredit`
  / `data` files for `chr012` (6 parts each) and `chr019` (1 part each). Pattern/part names are
  intentionally not reproduced.

Parser extension and tests:

- The repo parser now treats `PANA` as optional: when absent it records an empty name,
  `has_pana=false` and `counts.patterns_without_pana`, and continues the structural walk. UNI2-IM's
  `PatReader.cpp` stops the entire pattern walk at a missing `PANA`; this is an intentional
  extension, recorded in [doc-source-discrepancies.md](doc-source-discrepancies.md).
- `PRAS` is exposed as `pras` (two i32); `PPTE`/`PGTE` low 16-bit pairs are exposed as
  `reference_size` for parts and atlases. Runtime meaning of these fields is **UNKNOWN**.
- Synthetic test `test_optional_pana_pras_ppte_and_pgte`; opt-in real-game test
  `test_edge_file_unnamed_patterns_and_reference_sizes` covers `edit_chr024.pat`,
  `csel_chr007.pat`/`ava_chr007.pat` and `edit_chr027.pat` (882 `PRAS` with first int 0).

**Confidence:** CONFIRMED (this project) for the structural census and parser behaviour;
**UNKNOWN** for runtime meaning of `PRAS`, `PPTE`/`PGTE` reference sizes, shared atlas resolution
and the 8 `PPSS` outlier groups.

---

## E-012 — `.cg` BMP Cutter3 survey (2026-12-30)

Scope: all 112 `.cg` archive entries (1,769,872,720 bytes; min 465,712, max 143,221,416), read-only
aggregate parse; no images or palettes exported into the repository.

- All 112 begin with the `BMP Cutter3` signature. Header table offset is `0x2014`; page count is
  `u32@0x2014`, alignment count `u32@0x201c`, image count `u32@0x2020` (8212 decimal = `0x2014`).
- Families: `_coloredit`/other 28 files (19,959,448 B; 309 pages, 133 images, 4,394 alignments),
  `_csel` 28 (34,572,440 B; 528/495/9,004), `chr` 28 (1,636,933,352 B; 24,801/20,819/434,158),
  `avater` 28 (78,407,480 B; 1,192/1,181/20,670). Totals: 26,830 pages, 22,628 images, 468,226
  alignments.
- All 22,628 images have `typeId 0` and 8 bpp; all alignment width, height, source X and source Y
  values are multiples of 32 (and 16); 16-pixel cell collisions = 0; parse errors = 0; embedded
  palette is non-zero in 112/112 files.
- UNI2-IM source: `src/Game/Customize/CgImage.cpp:15-25,70-135,380-459,470-505,546+` (reader
  structures and the targeted `edit_chrNNN.ha6` scan noted in E-019).

**Confidence:** CONFIRMED (this project) for structural counts and field ranges; **UNKNOWN** for
runtime meaning and decoding semantics. No toolkit parser is added.

---

## E-013 — Lists, CSV, TXT, project manifests and other text/data entries (2026-12-30)

Scope: read-only aggregate survey of `.lst`, `.csv`, `.txt`, `.json`, `.dat`, `.bmp`, `.png`,
`.ini` and `.fnt` archive entries. File contents are not reproduced in the repository.

- **`.lst`**: 170 files, 17,673,872 B (min 328, max 179,144); families `data_effect` 2,
  `_coloredit` 28, `_csel` 28, `data_chr` 84, `avater` 28. For 168/170 files the first LE u32
  equals the number of 32-byte NUL-padded `.bmp` name slots (64,266 slots total). Two zero-count
  files (`data\effect.LST`, `data\effect_temp.LST`, 128,008 B each) have different bodies. The
  remaining body layout is **UNKNOWN**.
- **`.csv`**: 1,785 files, 6,756,633 B (min 5, max 510,662); language families `jp` 145 plus
  8 languages × 205. Encodings: ASCII 290, cp932 76, cp1252 805, cp949 204, cp950 204, gb18030
  205, UTF-8 1 (`System\str_jp\Utf8.csv`). 12 files in non-JP language folders fall back to cp932
  (English 6; German, Korean, Spanish, Italian, French and T_Chinese 1 each; paths recorded in
  the external research JSON). Line endings CRLF 1,778 / none 7; 70,475 records and 372,968
  fields; 1,618 files contain quotes and 1,587 embedded newlines.
- **`.txt`**: 924 files, 8,794,192 B; categories other 781, `bgm.txt` 1, project manifests 113,
  character SE lists 28, normal SE list 1. Encodings cp932 687 / ASCII 198 / UTF-8 39; CRLF 895 /
  no EOL 29. The 113 project manifests (112 per-character files plus `data\effect.txt`) contain
  347 file references, all resolving case-insensitively: `.ha6` 170, `.pat` 65, `.cg` 112; 319
  direct and 28 parent-relative.
- **Audio lists**: 28 `chrNNN_se_list.txt` files (9,972 lines) contain 84 `Path.append(` calls
  (3 per file, all associated with `Status.resize`) and 5,791 `file=` attributes;
  `se\normal_se_list.txt` is 14,619 B, 229 lines, 0 `Path.append(`, 3 `file=` attributes and 11
  comment lines. Combined: 29 lists, 10,201 lines, 5,794 `file=` attributes.
- **`Bgm\bgm.txt`**: 4,865 B, 291 CRLF lines, cp932; key occurrences `File` 52, `IsLoop` 52,
  `LoopPos` 52, `Volume` 1; 16 comment lines; no `.ogg` or `.wav` mentions. Japanese comments and
  values are not reproduced here or in any repository page.
- **`.json`**: 29 files, all named `bg.fbx.json`, 400,797,525 B (min 798,352, max 27,205,095);
  top-level key `fbxex` in 29/29; all parse as JSON (details in E-017).
- **`.dat`**: 1,340 files, 1,388,078 B (270–2,988 B), all under `grpdat\tutorial\chrNNN`; first
  8 bytes `0100000008000000` in 1,340/1,340.
- **`.bmp`**: 56 files, all 3,382 B, 48×48 8 bpp, under `grpdat\Network\dot_face`.
- **`.png`**: 12 files, 9,460,411 B; 9 under `BattleRes\talk\st_bg`, 1 each in `bg\bg007`,
  `bg\bg012`, `grpdat\System`.
- **`.ini`**: 43 files, 359,342 B; **`.fnt`**: 33 files, 4,590,230 B, all starting with `BMF`.

**Confidence:** CONFIRMED (this project) for counts, encodings, line endings and reference
resolution; **UNKNOWN** for semantics of fields and engine use. No toolkit parser is added for
these extensions.

---

## E-014 — `.pal` and `BasePals` PNG survey (2026-12-30)

Scope: all 114 `.pal` entries (133,136 B each) and the 30 shipped `BasePals` PNGs (read-only
aggregate analysis; assets not copied into the repository).

- `.pal`: every file is 133,136 B with header `(65535, 1, 0, 130)` and 130 blocks of 1,024 B
  (14,820/14,820 blocks non-zero). Each block has 256 4-byte entries; alpha is 255 in all entries.
  There are 29 unique SHA-256 groups (28 groups of 4 copies plus `chr027_p1` in 2 copies). Unique
  block counts per file: 40 blocks in 106 files, 67 in 4 `chr008` files, 79 in 4 `chr010` files.
  The common tail layout (blocks 0, 1–39, 0) holds in 106/114 files; the 8 mismatches are exactly
  the `chr008`/`chr010` files in four folders each.
- `BasePals` PNGs: 30 files (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`), 88,769–163,665 B,
  all 1,500×1,300 8-bit indexed (color type 3), `PLTE` 768 B, `tRNS` 1 B (`00`), 256 distinct
  indices, zero-pixel fraction 0.3139–0.6444, 0 CRC errors. Chunk counts: `IHDR` 30, `sBIT` 26,
  `PLTE` 30, `tRNS` 30, `pHYs` 29, `iTXt` 3, `IDAT` 429, `eXIf` 3, `IEND` 30. The 29 `pHYs`
  chunks are 3780×3780 unit 1; `sBIT` is `(8,8,8)` in 26; `iTXt` appears in `chr000`, `chr007`,
  `chr020` (Photoshop marker in `chr007`/`chr020` XMP); `eXIf` is 14 B in 3 files.
- Block 0 RGB matches the PNG `PLTE` RGB entries in all 30 PNGs (observed correlation only; it does
  not prove how the engine uses either file).
- UNI2-IM source: `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`;
  `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`. `PngPalette::Write`
  has no callers in the pinned tree; `Recolour` is called only from `PaletteWindow.cpp:105` and
  `Read` from `PaletteWindow.cpp:1238`. `src/Palette/PaletteFile.cpp:1-60,115-180,193-270` defines
  UNI2-IM's own `.pal` format and must not be equated with the game's `.pal` entries.

**Confidence:** CONFIRMED (this project) for file sizes, block structure, PNG metadata and source
calls; **UNKNOWN** for runtime slot/costume mapping, palette sharing protocol and how the engine
consumes `.pal` or PNGs. Registry metadata stays `unknown` with no tooling.

---

## E-015 — Replay aggregate survey (2026-12-30)

Scope: 918 `.rep` files under `UNI2-IM/Replays` (908 in the root, 3 and 7 in dated
subdirectories), 3,232,240 B total (min 1,693, max 9,750). Only aggregate counters were recorded;
names, player identifiers and records were not stored.

- Wrapper magic `UNI2IMRP` version 3 in 918/918; record size 31,368 in 918/918; 128-byte name
  block present in 918/918; zlib/deflate decompression succeeded 918/918 and decompressed size
  matched 918/918; record decode errors = 0.
- Inner version histogram: 101 = 895, 100 = 8, 0 = 15. Payload sizes 7,584–26,752 B, total
  10,327,920 B. Locked flag 0 in 918/918; winner 0 = 489, 1 = 429. Payload magic
  `MBTLReplayFile\0\0` in 918/918; compact U2CR record start = 0. Character histogram covered IDs
  0–27 in aggregate only.
- UNI2-IM source: `src/Game/Replays/ReplayRecord.h:8-35`,
  `src/Game/Replays/ReplayFiles.cpp:30-210,686-716,850-1085`,
  `src/Game/Replays/CompactReplay.cpp:1-200`, `src/Game/Replays/ReplayArchive.cpp`.

**Confidence:** CONFIRMED (this project) for aggregate wrapper/decode counts; **UNKNOWN** for
inner record semantics and runtime behaviour. No replay parser or extractor is added.

---

## E-016 — Loose DDS survey and `DdsImage.cpp` check (2026-12-30)

Scope: all 2,809 loose `.dds` archive entries (7,119,518,448 B; min 160, max 21,233,792), read-only
header/payload survey; aggregate only.

- 2,809/2,809 start with `DDS `, header size 124 and pixel-format size 32. Formats:
  uncompressed ARGB32 1,856, `DXT5` 488, `DXT1` 443, `DXT3` 22. Flags: `0x100f` 1,833, `0x81007`
  936, `0x1007` 25, `0xa1007` 15. Depth: 1 in 2,070, 0 in 739. Mipmap counts: 1 in 2,056, 0 in
  738, 10 in 11, 9 in 3, 7 in 1. Caps: `0x1000` 2,790, `0x401008` 15, `0x1002` 4; caps2/3/4 all 0.
- Payload length matches either the base surface (2,794) or the full mip chain (15) in all 2,809
  files; mismatches = 0.
- The 15 files with `mipmap_count > 1` are all outside `bg/`: nine copies of
  `grpdat\MainMenuCS\option_list00.dds` (256×512, mip 10; base + 8 language trees), five in
  `grpdat\System` (`system_button00_steam_keycap.dds` 512×512 mip 10,
  `system_button00_steam_type1.dds` 256×256 mip 9, `system_button00_steam_type2.dds` 256×256
  mip 9, `sys_controller_steam.dds` 512×512 mip 10, `sys_win_title0s_steam.dds` 256×256 mip 9),
  and `grpdat\Network\new\network_icon_fpslevel_steam.dds` (64×64 mip 7). No stage `.dds` has a
  mipmap chain longer than 1.
- Bytes 68–71 are ASCII `NVT3` in 2,070 files; the dword at 72 is 0 in 1,540 and 1 in 530.
  `NVT3` by format/dword72: ARGB32|0 1,347, ARGB32|1 447, DXT1|1 38, DXT5|0 193, DXT5|1 45.
- UNI2-IM `src/Core/Formats/DdsImage.cpp`: `kHeaderBytes = 128`, `kReservedBytes = 44` (`:29`);
  `ReadSize :134-143` checks `DDS `, size ≥ 128, height at +12 and width at +16;
  `DecodePlain :317-333` requires 32 bpp at +88; `Decode :335+` reads flags at +80 and FourCC at
  +84 and supports uncompressed ARGB32 plus DXT1/DXT5 only. It never reads reserved bytes 68–71 or
  dword 72; its writer `Header()` emits 44 zero reserved bytes at 32–75 (`:152-180`).
- The 911 PAT atlas payloads (E-011) also all have valid `DDS ` headers; the PAT extraction
  validator remains unchanged. No loose-DDS parser was added to the toolkit.

**Confidence:** CONFIRMED (this project) for header/payload counts and source reading;
**UNKNOWN** for the meaning of `NVT3`/dword 72, mipmap use at runtime and pixel decoding. All 15
mipmapped loose files are UI/system/language-folder assets, not stage textures.

---

## E-017 — `fbxex` stage survey and binary-vs-JSON verification (2026-12-30)

Scope: all 29 stage directories containing `bg.fbx.bin` (`bg001`–`bg028` and `bg090`; 229,909,212 B,
min 549,192, max 16,314,292) and their 29 `bg.fbx.json` files (400,797,525 B). Read-only parse;
no model/texture data committed.

- Every `bg.fbx.bin` starts with magic `fbxex\0\0\0` followed by 8 zero bytes (16-byte header
  `66627865780000000000000000000000` in 29/29), contains 4 blocks and has no trailing bytes; all 29
  parse cleanly.
- Aggregate totals: 691 textures, 5,516 materials, 6,634 nodes, 6,634 anime records, 1,425,937
  anime frames, 1,600 multi-frame records, 5,325 meshes, 5,516 submeshes, 5,516 submesh material
  references, 2,562,679 vertices, 3,455,685 indices and 93,772 material floats (17 per material).
  Node types: 0 = 1,309, 1 = 5,325. Blend mode: 0 = 3,868, 1 = 1,457. Alpha flag: 0 = 5,299,
  1 = 26. Material slot presence: 1.0 = 20,178, 0.0 = 1,886.
- UNI2-IM source defines the 17 material floats as `DiffuseColor[0..3]`, `AmbientColor[4..7]`,
  `SpecularColor[8..11]`, `EmissiveColor[12..15]` and `Shininess[16]`
  (`src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`, `FbxExReader.cpp:150-166`,
  `FbxExWriter.cpp:109-117`, `FbxExWriter.h:10,31-36`). Slots 3/7/11/15 contain only 0.0/1.0;
  slots 0–2 range 0.0699782–1 (5,511 ones); 4–6 are 0 in 3,352 and 1 in 4; 8–10 are 0 in 4,178
  and 1 in 80; 12–14 are 0 in 5,483 with max 0.125193; slot 16 is 0 in 1,880 with max 50.
  Normals range 0–1.0000008619446286, colours 0–1, UVs −31.411–52.3398.
- 39 texture entries reference names that are not present as stage files (including two empty
  names in `bg010`/`bg025`); 204 material texture references are not stage files (199 in `bg020`,
  3 in `bg010`, 2 in `bg025`).
- Stage directory file extensions: `.dds` 735 (DXT1 443, DXT5 270, DXT3 22), `.bin` 29, `.json` 29,
  `.img` 81, `.pat` 4, `.txt` 5, `.png` 2, `.fbx` 7. The seven `.fbx` entries are ASCII FBX
  (`; FBX 6.0` or `; FBX 7.0` prefix), not binary Kaydara FBX.
- Binary-vs-JSON check: 29/29 counts, block order, texture names, node types, blend/alpha
  histograms and per-anime frame lists match the JSON. Material value hashes differ in 6 stages
  (`bg010`, `bg013`, `bg014`, `bg019`, `bg023`, `bg028`) only because the JSON stores rounded
  decimals while the binary stores float32; maximum absolute difference is ≈3.6×10⁻⁸ (effectively
  equal). This is a structural comparison, **not** an independent byte-for-byte rebuild.

**Confidence:** CONFIRMED (this project) for container/JSON structural agreement and source field
names; **UNKNOWN** for conversion/runtime behaviour. UNI2-IM's wiki claim of "28 shipped stages"
and byte-for-byte rebuild remain unverified: 29 directories carry `bg.fbx.bin`, including `bg090`.
Registry metadata stays `unknown` with no tooling.

---

## E-018 — All `.img` entries and `StageArchive.cpp` check (2026-12-30)

Scope: all 84 `.img` archive entries (2,197,160 B; min 24, max 32,788), read-only header/payload
check.

- Every file begins with five LE i32: `(0, 7, 2, dword3, dword4)`. Histogram: `(4096,2)` ×54,
  `(4096,1)` ×26, `(1,1)` ×2, `(1,2)` ×2. Payload size `20 + dword3 * dword4 * 4` matches 84/84.
- 28 directories contain `.img`: 81 files in 27 stage directories (three per stage:
  `stage_bokashi_alpha.img`, `stage_color.img`, `stage_specular.img`, 28 occurrences of each name);
  `bg027` and `bg028` have `bg.fbx.bin` but no `.img`. `bg\bg65535` has 3 `.img` entries and no
  `bg.fbx.bin`/`bg.fbx.json`: `stage_bokashi_alpha.img` 24 B `(1,1)`, `stage_color.img` 32,788 B
  `(4096,2)`, `stage_specular.img` 28 B `(1,2)`.
- UNI2-IM `src/Game/Stages/StageArchive.cpp:67-72` lists `.img` magic
  `"\0\0\0\0\x07\0\0\0"` (length 8), checked by `MagicFor :101-112` and `MagicOk :1879-1893`;
  `Take`/`MbtlSource :270-315`; `StageMbtlIndex.inc` lists three `.img` files per stage.

**Confidence:** CONFIRMED (this project) for header layout, payload equation and counts;
**UNKNOWN** for runtime meaning of the two size dwords, pixel interpretation and engine use. No
toolkit parser is added.

---

## E-019 — `.ha6` survey and `CgImage.cpp` targeted scan (2026-12-30)

Scope: all 143 `.ha6` entries (18,944,168 B; min 14,304, max 664,080), read-only header/raw-tag
scan; no character data or scripts reproduced.

- Extensions as stored: `HA6` 2, `ha6` 141. All 143 have unique SHA-256 hashes. Families:
  `data` 3 files (515,293 B), `edit_chr` 28 (405,640), `csel_chr` 28 (447,968), `chr` 28
  (14,346,605), `chr_temp` 28 (2,731,498), `ava_chr` 28 (497,164).
- All 143 share an exact 49-byte prefix: ASCII `Hantei6DataFile` (15 bytes) + 17 NUL bytes to
  offset 32, `_STR` + LE u32 1000 at 32–40, `PSTR` + u32 0 at 40–48, followed by byte `P`.
- Raw byte tag presence (substring scan, not a grammar): all 143 contain `PSTR`, `PENDPSTR`,
  `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED`; `AFOF` 142; `ASSM` 116,
  `AFF1` 116, `ASVX` 71, `AFD3` 62, `HRNM` 60, `FSNH` 60, `HRNS` 57, `AFJC` 57, `AFJH` 57. All
  28 `edit_chr` files contain `PSTR`, `AFGX` and `AFOF`.
- UNI2-IM `src/Game/Customize/CgImage.cpp:380-459` byte-scans `edit_chrNNN.ha6` for `PSTR`
  (skips 8 bytes), `AFGX` (skips 16 bytes, reads three i32 fields) and `AFOF` (skips 12 bytes, reads
  two offset i32 values). `PatchLibrary.cpp:25-37,270`, `PatchDigest.cpp:14`,
  `AddedCharacters.cpp:18` and `ModLayout.cpp:18` also reference `.ha6` paths.

**Confidence:** CONFIRMED (this project) for prefix bytes, family counts and raw tag presence;
**UNKNOWN** for the complete grammar, field meanings, other tags and runtime behaviour. The
registry remains `unknown` with no parser/tooling.

---

## E-020 — `.wav` survey, audio lists and `uni2.exe` token scan (2026-12-30)

Scope: all 11,907 `.wav` entries (4,641,533,038 B), the audio-list files, and an ASCII/UTF-16LE
substring scan of `uni2.exe` (6,921,216 B, SHA-256
`0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`). No audio data or game
strings beyond tag tokens are reproduced.

- All 11,907 files are RIFF/WAVE with `riff_size + 8 == file size`; PCM tag 1, 48,000 Hz, 16-bit,
  `fmt ` size 16; mono 11,891, stereo 16; block-align formula matches 11,907/11,907; data chunks
  even; 0 errors. Chunk sequences: `fmt+data` 11,873; `fmt+data+LIST+id3 ` 17;
  `fmt+data+LIST+iXML` 16; `fmt+data+_PMX+DISP` 1. Data chunk is last in 11,873 and not last in
  34. Data bytes 4,640,988,498; total frames 2,318,613,765; total duration 48,304.453 s.
- Top directories: `se\battle_se` 5,499 files / 730,889,750 B / 7,592.137 s; `se\talk` 2,253 /
  2,521,775,546 B / 26,267.463 s; `se\normal_se` 2,117 / 290,940,878 B / 3,009.049 s;
  `se\gallery` 677 / 180,510,522 B / 1,880.008 s; `se\winner_message` 578 / 736,835,246 B /
  7,675.102 s; `se\mainmenu_se` 470 / 57,536,244 B / 599.12 s; `se\chat_se` 112 / 25,424,356 B /
  264.786 s; `se\charaselect_se` 85 / 40,217,034 B / 418.888 s; `se\rannyuu_dst` 60 / 34,570,052 B
  / 360.077 s; `se\continue_se` 56 / 22,833,410 B / 237.822 s (sum 11,907).
- Audio lists: 28 character lists contain 9,972 lines, 84 `Path.append(` calls (3 per file, all
  with `Status.resize`) and 5,791 `file=` attributes; `se\normal_se_list.txt` has 229 lines, 0
  `Path.append(` calls, 3 `file=` attributes and 11 comment lines. Combined totals: 10,201 lines
  and 5,794 `file=` attributes. `Bgm\bgm.txt` aggregate counts are in E-013 (content not quoted).
- UNI2-IM source: `src/Game/Audio/SeList.cpp:12-15` defines `Path.append(`, `file=`, `path=` and
  `};`; `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`;
  `AudioFile.cpp:517-536,617-663`; `ModFiles.cpp:413-431,524-531`.
- `uni2.exe` ASCII token hits: `Hantei6DataFile` 1, `_STR` 4, `PSTR` 1, `PTT2` 1, `PDS2` 1,
  `AFST` 3, `AFGX` 1, `AFOF` 1, `AFED` 1, `AFJC` 1, `AFJH` 1, `AFD3` 1, `AFF1` 1, `ASSM` 3,
  `ASVX` 1, `ASED` 2, `HRNS` 5, `HRNM` 5, `FSNH` 3, `FEND` 3, `PAniDataFile` 1, `PPTP`/`PPTE`/
  `PGTE`/`PPSS`/`PPUV`/`PANA`/`PRAS` 1 each, `stage_specular.img` 1, `stage_bokashi_alpha.img` 1,
  `fbxex` 5, `BMP Cutter3` 1, `RIFF` 2, `chr%03d` 16. No ASCII hits for `PENDPSTR`, `FSTR`,
  `NVT3`, `stage_color.img`, `bg.fbx.json`, `bg.fbx.bin`, `DDS `, `BasePals`, `BaseData.HA6`,
  `edit_chr`; all UTF-16LE counts were 0. Token presence is binary-string evidence only, not proof
  of runtime behaviour; absence in this scan is not proof of absence from the binary.

**Confidence:** CONFIRMED (this project) for container/stream statistics, list counts and token
counts; **UNKNOWN** for runtime substitution rules, loop metadata, mixing/decoding and engine use.
No audio parser is added.

---

## E-021 — 0.4.0 Linux verification, tests and environment fallback (2026-12-30)

Scope: Linux host, Python 3.13.5, `uni2-mod-doc` 0.4.0, installed game `d/` at
`/home/mrwest/.local/share/Steam/steamapps/common/UNDER NIGHT IN-BIRTH II Sys Celes/d`. No game
files were written; the game session was not touched.

- Test suite: **38 tests total** = 35 synthetic/repository tests + 3 opt-in real-game tests.
  Without `UNI2_GAME_DIR`: 35 pass, 3 skip. With `UNI2_GAME_DIR` set: 38 pass, 0 skipped. New
  coverage: synthetic optional-`PANA`/`PRAS`/`PPTE`/`PGTE` PAT fields; real-game edge PATs
  (`edit_chr024.pat`, byte-identical `csel_chr007.pat`/`ava_chr007.pat`, `edit_chr027.pat`);
  CLI `archive scan`/`extract-path` with `UNI2_GAME_DIR` and missing-variable error (exit 2);
  MCP `archive_scan`/`archive_extract_path` env fallback and missing-variable tool error.
- Repository checks: `python -m uni2_mod_doc docs check --root .` → `docs check OK`;
  `registry validate --root .` → `registry OK`; `python -m compileall -q src examples` passed.
- CLI/example smoke: `archive scan --json` with omitted `d_dir` and `UNI2_GAME_DIR` set matched
  the explicit-path result (27 indexes, 1,126 folders, 20,188 entries, 0 errors);
  `examples/inspect_installation.py` ran with `UNI2_GAME_DIR`; missing variable produced a clear
  error/exit 2. Environment variables are only read from the process environment; `.env` is ignored
  by git and never loaded automatically by the toolkit.
- MCP stdio smoke: `mcp serve` handshake reports 0.4.0 and 15 tools; real-game `archive_scan`
  returns 27 indexes, 1,126 folders, 20,188 entries with 0 errors; `docs_check` and
  `registry_validate` succeed; optional-`d_dir` calls work with `UNI2_GAME_DIR`.
- Read-only invariant: the `d/` listing (111 top-level files; sorted `name<TAB>size<TAB>mtime_ns`
  plus trailing LF) hashed before and after the 0.4.0 surveys and tests as
  `e518ec586144bd9fcdf0357a895918194756eab67582227ce058833c61b0bde3` (unchanged).
- Windows verification for 0.4.0 was not rerun: the 0.3.0 suite/CLI/MCP checks under Windows
  Python 3.13.5 via Wine 10 remain recorded in E-008/E-009; the Wine interpreter was not present
  during this pass. Native Windows, GUI MCP clients and in-game UNI2-IM runtime were not tested.

**Confidence:** CONFIRMED (this project) for the Linux suite, repository checks, CLI/example/MCP
smokes and unchanged read-only listing; Windows-native and in-game behaviour remain UNTESTED.

---

## Pending experiments

Recorded in [open-questions.md](open-questions.md). Remaining work requires either controlled
runtime/in-game tests (sprite/part semantics, PAT rebuild acceptance, audio substitution, replay
playback, `.pal` slot mapping) or deeper parser work (unknown-tag frequency census, `.ha6` full
grammar, `.lst` body, `.img` runtime semantics, `NVT3`/dword-72 semantics, `fbxex` independent
rebuild).
