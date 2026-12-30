# Evidence log

Dated record of the experiments behind the CONFIRMED and STRONGLY SUPPORTED claims in this
repository. Inputs are hashed; extracted outputs are never committed. Paths such as
`/tmp/opencode/verify` are temporary working directories on the research machine.

Environment: Linux host, Python 3.13.5, `uni2-mod-doc` 0.1.0 (E-001–E-006) / 0.2.0 (E-007–E-008) /
0.3.0 (E-009), UNI2-IM source at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4),
Steam installation of app `2076010`.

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

## Pending experiments

Recorded in [open-questions.md](open-questions.md). The next planned experiment is a read-only
tag census across all 591 `.pat` entries (aggregate counts only), followed by independent
verification of the `fbxex` container description in UNI2-IM's wiki.
