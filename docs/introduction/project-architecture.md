# Project architecture

This page describes how Uni2-Mod_Doc is put together: the knowledge base, the read-only toolkit,
the format registry, the checks that keep them consistent, and the boundary with UNI2-IM.

## Layers

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ docs/                        evidence-based knowledge base              │
│   introduction/ research/ improvement-mod/ formats/ game-structure/     │
│   extraction/ sprites/ palettes/ animation/ audio/ characters/ stages/   │
│   reconstruction/ addon-development/ troubleshooting/ glossary/          │
│   mcp/ skills/  pt-BR/ es/ (complete localized mirrors)                  │
├──────────────────────────────────────────────────────────────────────────┤
│ schemas/resource-formats/    machine-readable registry + metadata        │
│   registry.json              id, confidence, tooling, spec path         │
│   <format>.json              summary, evidence, limits, tooling flags   │
├──────────────────────────────────────────────────────────────────────────┤
│ src/uni2_mod_doc/            Python 3.11+ standard-library toolkit       │
│   archive.py  pat.py         read-only parsers / validators / extractors │
│   registry.py checks.py      registry validation, repository checks      │
│   docs.py  mcp.py            Markdown helpers, stdio MCP server          │
│   cli.py  issues.py errors.py                                            │
├──────────────────────────────────────────────────────────────────────────┤
│ skills/  opencode.json       four Agent Skills, OpenCode registration,   │
│                              SKILL.pt-BR.md / SKILL.es.md references     │
├──────────────────────────────────────────────────────────────────────────┤
│ tests/  examples/  .github/workflows/ci.yml                              │
│   synthetic fixtures, CLI/MCP tests, repo/skill checks, opt-in game tests│
└──────────────────────────────────────────────────────────────────────────┘
```

### 1. Knowledge base (`docs/`)

- **Introduction** explains the project's purpose and structure.
- **Research** holds methodology, status, sources, the dated evidence log, documentation/source
  discrepancies and open questions. It is the backbone that other pages cite.
- **Improvement-mod** documents how UNI2-IM actually behaves, verified against its source at a
  pinned commit, with guide discrepancies called out.
- **Formats** contains one specification page per registered format. Verified formats describe
  layout, validation and limits; unknown formats describe only what is known to exist and what
  must be verified.
- **Game structure / extraction** describe the installation, inventory and safe extraction.
- **Domain pages** (sprites, palettes, animation, audio, characters, stages) summarise what is
  and is not known for each area and point back to formats and readiness.
- **Reconstruction** separates reading from rebuilding and provides the readiness matrix.
- **Addon development, troubleshooting, glossary** are practical references.
- **MCP and skills** document the local MCP server (tools, protocol, bounds, safety) and the four
  Agent Skills under `skills/`, which are validated by `docs check` and served as MCP resources.
- **Localized mirrors** under `docs/pt-BR/` and `docs/es/` reproduce every English page in
  Brazilian Portuguese and Spanish; root policy docs (`CONTRIBUTING`, `SECURITY`, `ROADMAP`,
  `CHANGELOG`) and skill reference files (`SKILL.pt-BR.md`, `SKILL.es.md`) are translated too.
  English remains authoritative if a translation lags or conflicts.

Every page is expected to be non-empty and to link to the evidence behind it. `docs check`
enforces presence, skill structure, translation completeness and link validity; human review
enforces evidence quality and translation accuracy.

### 2. Resource-format registry (`schemas/resource-formats/`)

`registry.json` is the single index of formats. Each entry carries:

- `id`, `name`, `confidence` (one of the five labels);
- `tooling`: a list of read-only capabilities such as `inspect`, `validate`, `extract`,
  `extract-dds`, `decode`;
- `spec`: path to the specification page (must exist);
- `metadata`: filename of the per-format JSON beside the registry.

Per-format metadata records `category`, `summary`, `specification`, a `tooling` object with
explicit boolean flags (`read`, `validate`, `extract`, `extract_dds`, `decode`, `write`,
`reconstruct`, …), `evidence`, `limits`, and `reconstruction_implied`.

`registry.py` enforces consistency:

- required keys in the registry and metadata;
- unique ids, valid confidence labels, existing spec paths;
- metadata `id`, `name`, `confidence` and `specification` match the registry entry;
- `reconstruction_implied` must be `false`;
- `write` and `reconstruct` flags may not be `true` in the foundation release;
- non-empty registry `tooling` if and only if at least one metadata tooling flag is `true`;
- non-empty `evidence` and `limits`.

Unknown formats (`ha6`, `pal`, `fbxex-stage-model`) are registered with `confidence: "unknown"`,
empty tooling lists and all-false metadata tooling flags. This makes the absence of support
explicit rather than implicit.

### 3. Read-only toolkit (`src/uni2_mod_doc/`)

| Module | Responsibility |
|---|---|
| `errors.py` | Exception hierarchy: `NotAnIndexError`, `ArchiveIntegrityError`, `ArchiveExtractionError`, `PatError`, `PatExtractionError`, `RegistryError`, `DocsCheckError`, `DocsToolError`. |
| `issues.py` | `Issue(severity, code, message)` with `error`/`warning` severities and stable machine-readable codes. |
| `archive.py` | `ArchiveIndex` parser, `find`/`find_virtual`, `validate_entries`, `inspect_index_file`, `scan_game_dir`, `extract_entry`, `extract_virtual_path`, shared `resolve_game_dir` (`UNI2_GAME_DIR` fallback). |
| `pat.py` | `parse_pat`/`load_pat`, pattern/sprite/part/atlas structures, `rle_decode`, DDS header checks, `extract_dds`. |
| `registry.py` | `load_registry`, `validate_registry`, `list_formats`, `get_format`. |
| `checks.py` | `check_repository`: required files/sections, skills, translation completeness, links, registry, forbidden asset extensions. |
| `docs.py` | Bounded, path-safe Markdown listing, search and read helpers for MCP tools and resources. |
| `mcp.py` | Stdlib-only MCP server over stdio: JSON-RPC dispatch, 15 tools, resources, argument validation. |
| `cli.py` | Argument parsing and JSON/text output for `archive`, `pat`, `registry`, `docs`, `mcp serve`. |

Design choices:

- **Standard library only.** No runtime dependencies; CI installs nothing. Python 3.11+.
- **Separate parse and validate.** Parsers return data plus `Issue` lists. `ArchiveIndex.from_file`
  raises on structurally invalid headers; integrity problems (missing archive, out-of-bounds entry)
  are reported as errors by `validate_entries` and by `scan`. For PAT, `parse_pat` never raises on
  malformed content; it records issues and `ok` is false if any error exists.
- **Stricter where safety or clarity demands.** `ArchiveIndex.from_bytes` rejects archive names
  containing path separators, non-printable names, folder-count sums that disagree with the header
  file count, and trailing bytes. UNI2-IM's reader is more permissive (it stops reading entries
  when the folder counts exceed the file count and does not check trailing bytes). This strictness
  is documented in [data-archive-index.md](../formats/data-archive-index.md).
- **Mirror where compatibility matters.** PAT tag walking, resynchronisation offsets (`at + 4`),
  the 64 MiB surface limit, the direct-payload rule (`packed == surface + 128`) and RLE semantics
  mirror `PatReader.cpp` so counts and payloads can be compared with the integration target. Extra
  checks (RLE completion, stream consumption, DDS header consistency) are additive and reported as
  issues.
- **Safe extraction.** Output paths are caller-supplied. Archive extraction streams in 1 MiB chunks
  to a `.part` file, validates entry bounds, refuses to overwrite existing output without `force`,
  and refuses to write over the source archive or index. Virtual paths reject drive letters,
  absolute paths, `..`, empty segments and control characters. PAT DDS extraction sanitises `PGNM`
  names to one safe filename component inside the target directory and checks that every planned
  output is collision-free and absent before writing anything.

CLI exit codes: `0` success, `1` validation failure or failed extraction, `2` expected tool error
(missing file, unsafe path, refused overwrite, malformed registry input).

**MCP server and Skills (0.2.0).** `mcp.py` exposes the same verified functions as 15 MCP tools:
five archive (`scan`, `index_info`, `list_folders`, `list_entries`, `extract_path`), three PAT
(`inspect`, `validate`, `extract_dds`), three registry (`list`, `get`, `validate`) and four docs
(`list`, `search`, `read`, `check`). Thirteen are read-only; the two extraction tools write only to
explicit caller-provided output paths and reuse the CLI's overwrite, bounds and path protections.
Tool arguments are validated against declared JSON schemas before dispatch (unknown keys, wrong
types and out-of-range values produce JSON-RPC `-32602`); expected execution failures return
`isError: true`. `resources/list` and `resources/read` expose Markdown under `docs/` and `skills/`
as `uni2://docs/...` and `uni2://skills/...`, with path containment and a 256 KiB read cap.
The server speaks newline-delimited JSON-RPC 2.0 over stdio and supports the classic `initialize`
handshake for protocol revisions `2024-11-05`, `2025-03-26` and `2025-06-18`. It has no network
listener, authentication or sandbox. `skills/<id>/SKILL.md` holds four workflow guides and
`opencode.json` registers `./skills` for OpenCode; skills are plain instructions and add no
capabilities. Details: [MCP server](../mcp/README.md) and [Skills](../skills/README.md).

### 4. Tests, examples and CI

- `tests/fixtures.py` builds synthetic archive indexes (80- and 64-byte records) and minimal
  `PAniDataFile` blobs (direct and RLE atlases, a pattern/sprite/part) without any game data.
- `tests/test_archive.py`, `tests/test_pat.py`, `tests/test_cli_repo.py` cover parsing, validation,
  extraction safety, CLI behaviour, registry validation and repository checks.
- `tests/test_mcp.py` starts `mcp serve` as a subprocess and tests the stdio handshake, error
  codes, argument validation, message-size limit, resources, path traversal rejection and every
  tool against synthetic archive/PAT fixtures and the repository.
- `tests/test_skills.py` verifies the four skills, `opencode.json` and skill-checker rejections.
- `tests/test_translations.py` verifies translation completeness checks and the localized
  documentation/test links.
- `tests/test_real_game.py` is opt-in via `UNI2_GAME_DIR` (path to the game's `d/` folder,
  documented in `.env.example`) and skips otherwise. It scans the installation and extracts to a
  temporary directory the sample PAT plus edge-case PATs (optional `PANA`, `PRAS`, `PPTE`/`PGTE`
  reference sizes). The 0.3.0 suite, CLI and MCP stdio checks were also run with Windows Python
  3.13.5 under Wine 10 (E-008, E-009); 0.4.0 additions, including the new MCP env fallback, are
  verified on Linux (E-021).
- `examples/inspect_installation.py` demonstrates a read-only scan, extraction of a `.pat` to a
  temporary directory and PAT summary; it shares the `UNI2_GAME_DIR` fallback with the CLI and
  MCP tools.
- `.env.example` documents `UNI2_GAME_DIR`; `.env` is ignored by `.gitignore` and never loaded
  automatically. The CLI `archive scan`/`archive extract-path`, the example script and the MCP
  `archive_scan`/`archive_extract_path` tools accept an omitted `d_dir` and fall back to
  `UNI2_GAME_DIR`; an explicit argument overrides it.
- `.github/workflows/ci.yml` runs the test suite (38 tests total: 35 synthetic/repository plus 3
  opt-in real-game; without `UNI2_GAME_DIR` 35 pass and 3 skip), `registry validate`, `docs
  check`, CLI smoke checks and an MCP stdio smoke test on Python 3.11, 3.12 and 3.13.

### 5. Repository checks (`checks.py`)

`check_repository(root)` reports:

- missing or empty required files (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`,
  `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `opencode.json`, the registry, `docs/README.md`,
  `docs/mcp/README.md`, `docs/skills/README.md` and core docs);
- missing or empty required documentation sections;
- skill issues: missing `skills/` directory or required skill, invalid kebab-case IDs, skill
  directories without `SKILL.md`, missing frontmatter `name`/`description`, over-long descriptions
  or empty instruction bodies;
- translation issues: missing or empty pt-BR/Spanish mirrors for any English page under `docs/`,
  missing localized root policy docs, orphan translated pages, or missing/empty `SKILL.pt-BR.md`
  and `SKILL.es.md` files;
- registry validation issues;
- broken relative Markdown links (fenced code, inline code and external links are ignored);
- committed files with game-asset or binary extensions (`.pat`, `.dds`, `.wav`, `.ogg`, `.ha6`,
  `.pal`, `.fbx`, `.exe`, `.dll`, `.zip`, `.d`, `.dat`, `.cg`, `.bmp`, `.png`, `.jpg`, …) outside
  ignored build/output directories.

## The UNI2-IM boundary

UNI2-IM is the runtime integration target, not a dependency. The boundary is:

- **Reference only.** We read UNI2-IM source (commit `0fb16f9d...`) to document behaviour and
  compare our read-only parsers. We do not copy code, and this repository is MIT while UNI2-IM is
  GPL-3.0.
- **No runtime coupling.** The toolkit never loads UNI2-IM, injects into the game, or reads
  UNI2-IM configuration to change it. It reads game archives and PAT files only.
- **Explicit integration docs.** The `docs/improvement-mod/` pages describe where a future tool
  or add-on would plug into UNI2-IM (file-mod virtual paths, `addon.ini`, modules, Lua/native
  APIs, asset packs, update manifests), with verified facts and known caveats.
- **Version pinning.** Facts about UNI2-IM are pinned to a commit and version (1.1.4). When the
  upstream project changes, the pinned commit, evidence log and discrepancy list indicate what
  needs re-verification.

## Extension points

To add a verified format:

1. Gather evidence and record it in [research/evidence-log.md](../research/evidence-log.md).
2. Write a spec page under `docs/formats/` and register the format with metadata.
3. Implement a read-only parser/validator/extractor in `src/uni2_mod_doc/` with `Issue` codes.
4. Add synthetic tests and, if useful, an opt-in game test.
5. Expose a CLI subcommand only if it has a real implementation; update docs and `ROADMAP.md`.
6. Add an MCP tool only when the underlying function, bounds, tests and docs exist; add or update a
   skill only when its workflow is backed by verified tools/docs. Run the full suite:
   `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v`.
7. When changing or adding an English documentation page, update the corresponding
   `docs/pt-BR/` and `docs/es/` mirrors (and localized root docs/skill references when those
   change); `docs check` enforces completeness and valid links.

Writers, repackers and runtime hooks are intentionally not extension points of the 0.x line;
they require a separate design that first proves round-trip compatibility.

## What this architecture prevents

- **Phantom capabilities:** the registry and docs cannot claim tooling the code does not have,
  because `registry validate` cross-checks metadata flags and the registry list.
- **Asset leaks:** `docs check` rejects asset/binary extensions in the working tree, and tests
  never require game files.
- **Silent drift:** documentation/source discrepancies and the pinned commit make UNI2-IM changes
  visible; the evidence log records exact inputs (hashes, sizes) so results can be re-checked.
- **Unsafe extraction:** path validation, bounds checks, overwrite refusal and source protection
  are tested and documented in [SECURITY.md](../../SECURITY.md).
