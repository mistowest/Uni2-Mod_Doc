# Changelog

All notable changes to Uni2-Mod_Doc are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses semantic versioning
while in the 0.x foundation series.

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
