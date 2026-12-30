# Changelog

All notable changes to Uni2-Mod_Doc are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses semantic versioning
while in the 0.x foundation series.

## [0.4.0] — 2026-12-30

Full read-only verification and documentation pass. No writers, patchers, pixel decoders, model
converters, runtime hooks or game assets are added; unknown formats remain UNKNOWN with empty
tooling.

### Added

- **Full PAT census and parser extensions:** all 591 installed `.pat` entries parsed read-only
  (1,689,309,167 bytes) with 0 issues, 78,422 patterns, 675,695 sprites, 93,938 parts and 911
  atlases (911 valid DDS headers: 480 direct + 431 RLE, 431/431 complete). The parser exposes
  optional missing `PANA` (`has_pana=false`, empty name, `counts.patterns_without_pana`, intentional
  continuation where `PatReader` stops; 12 patterns in 3 files), `PRAS` payloads (1,772
  occurrences in 4 files) and `PPTE`/`PGTE` reference sizes; summary/JSON outputs gain
  `reference_size`, `pras` and the new count. Synthetic and opt-in real-game tests added.
- **Read-only aggregate surveys (external scripts/results kept outside the repo):** loose `.dds`
  (2,809), `.cg` (112), `.img` (84), `.ha6` (143), `.pal` (114) and BasePals PNGs (30), `.wav`
  (11,907), `.lst`/`.csv`/`.txt` and audio lists, fbxex stage models (29 dirs) with a
  binary-vs-JSON structural check, replay wrapper aggregates (918) and `uni2.exe` ASCII/UTF-16LE
  token scan. Findings, hashes and limits are in E-010–E-020; none of these adds registry tooling.
- **Source cross-checks:** archive field correlations, `DdsImage.cpp`, `CgImage.cpp` `.cg`/`.ha6`
  handling, `BasePals.cpp`/`PngPalette.cpp`/`PaletteFile.cpp` separation, `StageArchive.cpp`
  `.img` magic, fbxex material fields, audio list/sound-pack code and replay sources at the
  pinned UNI2-IM commit.
- **Environment convenience:** `.env.example` documents `UNI2_GAME_DIR`; `.env` is ignored by
  `.gitignore` and never loaded automatically. A shared `archive.resolve_game_dir` fallback makes
  `d_dir` optional on CLI `archive scan`/`archive extract-path`, the example script and MCP
  `archive_scan`/`archive_extract_path`; explicit paths still override the environment variable and
  a missing value returns a clear error/exit 2. Tests cover positive and missing-env cases in the
  CLI and MCP stdio protocol.
- **Documentation and metadata:** updated research pages, format pages and per-format metadata
  (DDS/loose-DDS, PAT census, archive-field correlations, structural observations for unknown
  formats), domain/reconstruction/game-structure/extraction/introduction/MCP/skills/troubleshooting
  pages, glossary, `.env.example` guidance, complete pt-BR/es mirrors, and the 0.4.0 versions.

### Changed

- Version bumped to `0.4.0` in `pyproject.toml` and `uni2_mod_doc.__version__`.
- Unknown formats (`ha6`, `pal`, `fbxex-stage-model`) stay `confidence: "unknown"` with all
  tooling flags false and empty CLI/tool lists; DDS registry tooling remains limited to PAT atlas
  payloads.
- MCP `archive_scan` and `archive_extract_path` schemas no longer require `d_dir` when
  `UNI2_GAME_DIR` is present; protocol/error semantics are unchanged.

### Verified in this release

- Linux suite: 38 tests total; with `UNI2_GAME_DIR` all 38 pass; without it 35 pass and 3 real-game
  tests skip (E-021). `docs check`, `registry validate`, `compileall`, CLI/example env-fallback
  smoke tests and an MCP stdio smoke test pass.
- Read-only invariant: post-run `d/` listing hash matches the pre-run baseline
  (`e518ec586144bd9fcdf0357a895918194756eab67582227ce058833c61b0bde3`).
- Windows Python 3.13.5 under Wine 10 verification remains the 0.3.0 suite (E-008, E-009); the
  0.4.0 additions were verified on Linux only.

### Known limitations

- Structural surveys are not complete grammars or runtime proofs: `PRAS`/`PPTE`/`PGTE`, shared
  atlas resolution (64,891/88,082 refs), 8 `PPSS` outlier groups, unknown-tag frequency, `.ha6`
  grammar, `.pal` slot/sharing semantics, `.img`/`NVT3`/dword 72 meaning, fbxex conversion/rebuild,
  audio substitution and replay record semantics remain UNKNOWN.
- The wiki's "28 shipped stages" and byte-for-byte rebuild claim remain unverified (29 stage
  directories carry `bg.fbx.bin`); the binary-vs-JSON comparison is structural only.
- No writers, encoders, pixel decoders, converters or runtime hooks. Native Windows, GUI MCP
  clients and in-game UNI2-IM tests were not performed.

## [0.3.0] — 2026-12-30

Completes the documentation set in Brazilian Portuguese and Spanish and records Windows Python
under Wine verification. No new format knowledge, writers, pixel decoding, UNI2-IM runtime
integration or game assets are added.

### Added

- **Complete documentation mirrors:** all 39 English pages under `docs/` now have Brazilian
  Portuguese copies under `docs/pt-BR/` and Spanish copies under `docs/es/`, preserving headings,
  code blocks, commands, paths, hashes and confidence labels.
- **Localized policy documents:** `CONTRIBUTING.pt-BR.md`, `CONTRIBUTING.es.md`,
  `SECURITY.pt-BR.md`, `SECURITY.es.md`, `ROADMAP.pt-BR.md`, `ROADMAP.es.md`,
  `CHANGELOG.pt-BR.md`, `CHANGELOG.es.md`, plus updated `README.pt-BR.md` and `README.es.md`
  matching the 0.3.0 English README.
- **Skill reference translations:** `SKILL.pt-BR.md` and `SKILL.es.md` next to `SKILL.md` in all
  four skills; the English `SKILL.md` remains the canonical file loaded by agents.
- **Translation checks and tests:** `checks.check_translations` and skill translation checks in
  `docs check` report missing, empty, untranslated or orphan mirrors (`missing_translation`,
  `empty_translation`, `untranslated_translation`, `orphan_translation`,
  `missing_skill_translation`, `empty_skill_translation`, `untranslated_skill_translation`).
  New `tests/test_translations.py` adds four tests; suite grows to 34 tests (32
  synthetic/repository + 2 opt-in real-game).
- **Windows/Wine verification record (E-008):** Windows Python 3.13.5 under Wine 10 ran the
  toolkit, real-game tests, CLI checks, the example script and the MCP stdio smoke test against
  the installed `d/` read-only; translation and local check results are recorded in E-009.

### Changed

- `docs/` and root READMEs describe the 0.3.0 translation layout, `tests/test_translations.py`,
  localized skill copies and the Wine verification.
- `src/uni2_mod_doc/checks.py` validates translations and skill translation copies alongside
  existing docs, registry, link and asset-hygiene checks.
- MCP `docs_check` description mentions translation and skill-copy validation; MCP resources now
  include localized docs and skill reference copies because they enumerate Markdown files.
- Version bumped to `0.3.0` in `pyproject.toml` and `uni2_mod_doc.__version__`.

### Verified in this release

- All 34 tests pass locally with `UNI2_GAME_DIR` set; 32 pass and 2 skip without it (E-009).
- `registry validate`, `docs check`, JSON validation, compileall and the MCP stdio smoke test pass;
  CI runs on Python 3.11, 3.12 and 3.13.
- Windows Python 3.13.5 under Wine 10 passed the 30-test 0.2.0 toolkit suite and real-game checks
  (E-008), then the 34-test 0.3.0 suite both with and without `UNI2_GAME_DIR`, plus CLI, example
  and MCP stdio checks (E-009); `d/` file names, sizes and mtimes were unchanged before and after
  the runs.

### Known limitations

- Translation checks are mechanical (presence, non-empty, non-identical, link resolution); there
  is no automated semantic-equivalence check or external native-speaker review.
- Translators must keep mirrors in sync when English pages change; English remains authoritative.
- Windows verification used Wine, not native Windows; no GUI MCP/OpenCode client, game launch or
  in-game UNI2-IM add-on/File Mod runtime test was performed.
- No writers, patchers, repackers, RLE/DDS encoders, pixel decoders, converters or runtime hooks.
- `.ha6`, `.pal` and `fbxex` remain UNKNOWN with no tooling.

## [0.2.0] — 2026-12-30

Adds a local stdio MCP server and four Agent Skills on top of the 0.1.0 foundation. No new format
knowledge, writers, pixel decoding, UNI2-IM runtime integration or game assets are added.

### Added

- **MCP server** (`uni2-mod-doc mcp serve [--root .]`, module `src/uni2_mod_doc/mcp.py`):
  - Newline-delimited JSON-RPC 2.0 over stdio with the classic `initialize` handshake; supported
    protocol revisions `2024-11-05`, `2025-03-26`, `2025-06-18` (fallback `2025-06-18`).
  - 15 tools: `archive_scan`, `archive_index_info`, `archive_list_folders`,
    `archive_list_entries`, `archive_extract_path`; `pat_inspect`, `pat_validate`,
    `pat_extract_dds`; `registry_list`, `registry_get`, `registry_validate`; `docs_list`,
    `docs_search`, `docs_read`, `docs_check`.
  - Strict input-schema validation, bounded pagination/details/reads, path-contained
    documentation helpers (`src/uni2_mod_doc/docs.py`), JSON-RPC error codes and `isError: true`
    for execution failures. Read-only tools carry read-only annotations; the two extraction tools
    write only to explicit caller paths with the existing overwrite/source protections.
  - Read-only MCP resources under `uni2://docs/...` and `uni2://skills/...`; empty
    `resources/templates/list`. No prompts, sampling, elicitation, subscriptions or network
    listener.
- **Agent Skills** under `skills/`: `uni2-archive-research`, `uni2-pat-inspection`,
  `uni2-improvement-mod-addons`, `uni2-mod-doc-contributor`. `opencode.json` registers
  `./skills` for OpenCode V2; skills use `SKILL.md` with `name`/`description` frontmatter and
  reference only verified docs/tools.
- **Documentation**: `docs/mcp/README.md` and `docs/skills/README.md`, plus MCP/skills quickstarts
  in `README.md`, `README.pt-BR.md` and `README.es.md`; updates to architecture, research status
  and methodology, sources, extraction, reconstruction readiness, troubleshooting, glossary and
  evidence log (E-007).
- **Checks and tests**: `docs check` now requires `opencode.json`, the MCP/skills docs pages and
  the four skills, and validates skill IDs/frontmatter/descriptions/bodies. New `tests/test_mcp.py`
  (real stdio subprocess handshake, errors, all 15 tools, resources, traversal, message-size
  limit) and `tests/test_skills.py`; suite grows to 30 tests (28 synthetic/repository + 2 opt-in
  real-game). CI adds CLI and MCP stdio smoke tests.

### Changed

- `archive info` and the MCP `archive_index_info` tool share `archive.inspect_index_file`.
- Registry lookup adds `registry.get_format`; docs page and skill checks extend `checks.py`.
- Version bumped to `0.2.0` in `pyproject.toml` and `uni2_mod_doc.__version__`.

### Verified in this release

- All 30 tests pass locally with `UNI2_GAME_DIR` set; 28 pass and 2 skip without it.
- MCP stdio subprocess tests verify handshake, notifications, `ping`, `tools/list`,
  `resources/list`/`read`, all 15 tools against synthetic fixtures and the repository, error
  codes, traversal rejection and overwrite refusal.
- `registry validate` and `docs check` pass; the shared index helper does not change real-game
  scan counts or extraction results (E-003/E-004).

### Known limitations

- No writers, patchers, repackers, RLE/DDS encoders, pixel decoders, converters or runtime hooks.
- MCP is local stdio only: no authentication, sandbox, network transport or 2026-07-28
  `server/discover` flow; tested via subprocess protocol tests, not inside a GUI client.
- Skills are instructions validated structurally; no model-evaluation harness and no Windows
  runtime testing.
- `.ha6`, `.pal` and `fbxex` remain UNKNOWN with no tooling.

## [0.1.0] — 2026-12-30

First public foundation release (Phases 1–6): verified research, read-only tooling, registry,
tests, CI and documentation. No game assets are included.

### Added

- **Read-only data-archive tooling** (`uni2-mod-doc archive`):
  - `scan` validates every index in a `d/` directory, mirroring UNI2-IM's discovery rules while
    reporting stricter integrity findings (folder-count sum, trailing bytes, missing archives,
    out-of-bounds entries, unsafe archive names).
  - `info` and `list` inspect an index file, folders and entries.
  - `extract` and `extract-path` stream a single entry to a caller-chosen output path, using a
    temporary `.part` file, refusing overwrites without `--force`, refusing to overwrite the
    source archive or index, and validating bounds and virtual paths.
  - Supports the 80-byte entry records present in the installed game and the 64-byte variant
    accepted by UNI2-IM's source.
- **Read-only PAniDataFile tooling** (`uni2-mod-doc pat`):
  - `inspect`, `validate` and `extract-dds` for `.pat` files.
  - Structural reader for `P_ST`/`PANA` patterns, sprites, `PPST` parts and `PGST`/`PGT2` atlases,
    following `PatReader.cpp`'s tag walking and resynchronisation.
  - Zero-escape RLE decoder with completion and stream-consumption reporting.
  - DDS header validation (128-byte header, dimensions, size against atlas surface) and sanitised
    DDS extraction.
- **Resource-format registry** (`schemas/resource-formats/`): schema-version-1 registry with
  metadata for `data-archive-index`, `panidatafile-pat`, `pat-rle-atlas` and `dds` (CONFIRMED,
  read-only tooling) and `ha6`, `pal`, `fbxex-stage-model` (UNKNOWN, no tooling). Registry and
  metadata validation via `uni2-mod-doc registry validate`.
- **Repository checks** (`uni2-mod-doc docs check`): required files and documentation sections,
  internal Markdown link checking, registry consistency and rejection of committed game-asset or
  binary extensions.
- **Documentation** under `docs/`:
  - Introduction (vision, architecture).
  - Research methodology, status, sources, evidence log, documentation/source discrepancies and
    open questions.
  - UNI2-IM integration: overview, file mods, add-ons, Lua API, native API, modules, asset packs,
    distribution and updates.
  - Verified format specifications: data archive index, PAniDataFile (patterns, sprites, parts,
    atlases), DDS output, plus UNKNOWN-format pages for `.ha6`, `.pal` and `fbxex`.
  - Game structure, extraction, sprites, palettes, animation, audio, characters, stages,
    reconstruction readiness matrix, add-on development, troubleshooting and glossary.
  - Portuguese (Brazil) and Spanish README entry points.
- **Tests**: standard-library `unittest` suite with synthetic archive and PAT fixtures, CLI tests,
  registry/docs checks, and opt-in real-game tests enabled with `UNI2_GAME_DIR`.
- **Example**: `examples/inspect_installation.py` (read-only scan, extraction to a temporary
  directory, PAT summary).
- **CI**: GitHub Actions workflow running tests and repository checks on Python 3.11, 3.12 and 3.13.
- **Project files**: MIT `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`, this changelog,
  `pyproject.toml`.

### Verified evidence recorded in this release

- Installed game `d/`: 27 valid indexes, 1,126 folders, 20,188 entries, all 80-byte records,
  16,092,311,770 declared bytes, zero validation errors.
- `sys_combo00.pat`, `round_d00.pat`, `round_tutorial00.pat`: structural counts and four RLE atlas
  decodes matching declared sizes, all three validating with zero issues.
- UNI2-IM (commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, v1.1.4): native add-on API v7,
  14 feature modules, manifest parsing, Lua binding registrations, asset-pack layout and update
  manifest format.
- Documentation discrepancies recorded (for example `MODDING_GUIDE.md` claiming native API v2 and
  omitting several Lua functions present in source).

### Known limitations

- No writers, patchers, repackers, RLE encoders, pixel decoders, converters or runtime hooks.
- `.ha6`, `.pal` and `fbxex` layouts are not verified and have no tooling.
- PAT parsing mirrors `PatReader.cpp`'s resynchronising scan and is not a complete grammar.
- No MCP server or Skills are published in this release.

[0.1.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.1.0
[0.2.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.2.0
[0.3.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.3.0
[0.4.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.4.0
