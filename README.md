# Uni2-Mod_Doc

Evidence-based technical knowledge base and read-only research tooling for modding
**UNDER NIGHT IN-BIRTH II Sys:Celes** (UNI2), built around the real behaviour of
[UNI2-Improvement-Mod](https://github.com/Zanaylo/UNI2-Improvement-Mod) (UNI2-IM).

**Languages:** English (this file) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)
· **Full docs:** [Português (Brasil)](docs/pt-BR/README.md) · [Español](docs/es/README.md)

> **Status: release 0.4.0.** A full read-only verification/documentation pass: all 591 installed
> `.pat` entries parsed with zero issues; aggregate surveys of loose DDS, `.cg`, `.img`, `.ha6`,
> `.pal`/`BasePals`, audio, text/list entries, fbxex stage models, replay aggregates and `uni2.exe`
> tokens; source cross-checks; PAT parser extensions for optional `PANA`, `PRAS` and
> `PPTE`/`PGTE` reference sizes; and optional `UNI2_GAME_DIR` configuration via `.env.example`.
> Complete documentation remains available in English, Brazilian Portuguese and Spanish, and the
> local stdio **MCP server** and four **Agent Skills** expose only the verified, read-only
> capabilities below. There is still **no writer, patcher, repacker, model converter, animation
> compiler or game-asset distribution**. See [ROADMAP.md](ROADMAP.md) and
> [docs/research/research-status.md](docs/research/research-status.md).

## What this project is

- A **documentation-first knowledge base** where every technical claim carries an explicit
  confidence label and a traceable source (source-code path and line, or a recorded experiment).
- A **read-only Python toolkit** (`uni2-mod-doc`, standard library only) that validates `d/`
  archive indexes, lists/extracts individual archive entries, structurally inspects
  `PAniDataFile` (`.pat`) files, decodes their atlas RLE streams, extracts atlas DDS payloads,
  and checks this repository's registry and documentation.
- A **registry of resource formats** (`schemas/resource-formats/`) that separates what is
  confirmed from what is only known to exist.
- A **local Model Context Protocol (MCP) server** (`uni2-mod-doc mcp serve`) and four
  **Agent Skills** under `skills/` for archive research, PAT inspection, UNI2-IM add-on reference
  and contributing to this repository. They wrap the same tested read-only operations; they do
  not add new formats or reconstruction capabilities.
- **Full documentation translations:** every page under `docs/` has a Brazilian Portuguese mirror
  under [`docs/pt-BR/`](docs/pt-BR/README.md) and a Spanish mirror under
  [`docs/es/`](docs/es/README.md); `CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG` and the
  skill reference texts are also translated.
- **Optional environment configuration:** [`.env.example`](.env.example) documents
  `UNI2_GAME_DIR` for the game's `d/` directory; `.env` is ignored by git and never loaded
  automatically. CLI `archive scan`/`archive extract-path`, the example script and MCP
  `archive_scan`/`archive_extract_path` omit `d_dir` when it is set (explicit paths still win).

## What this project is not (yet)

- It is **not** a mod loader or a replacement for UNI2-IM. UNI2-IM is the runtime integration
  target and is licensed GPL-3.0; this repository is an independent MIT project and contains no
  UNI2-IM source code.
- It does **not** claim that extraction implies reconstruction. Extracting a DDS from a `.pat`
  or a file from a `d/` archive says nothing about whether the game accepts a modified or rebuilt
  version at runtime.
- It does **not** distribute game assets, decrypted content, extracted textures, audio, or
  converted models. All verification outputs stay outside version control.
- It does **not** document formats that were not verified. `.ha6`, `.pal` and the `fbxex`
  stage-model container are registered as `unknown` with structural observations only and no
  tooling; see [docs/formats/README.md](docs/formats/README.md).

## Verified at a glance

Everything in this table is backed by evidence recorded in
[docs/research/evidence-log.md](docs/research/evidence-log.md) or by UNI2-IM source at commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM version 1.1.4).

| Area | Finding | Confidence |
|---|---|---|
| `d/` archive indexes | 64-byte header + 128-byte folders + 80- or 64-byte entries; exact size equation; installed game: 27 indexes, 1,126 folders, 20,188 entries, all 80-byte records; header/folder field correlations 27/27 and 1,126/1,126 | CONFIRMED |
| `PAniDataFile` (`.pat`) | Tag-based container with `P_ST`/`PANA` patterns, `PPST` parts and `PGST`/`PGT2` atlases; **591/591** installed files parse with 0 issues; optional `PANA` (12 patterns), `PRAS` and `PPTE`/`PGTE` reference sizes exposed structurally | CONFIRMED (structural subset) |
| PAT atlas RLE | Non-zero byte = literal; `0x00 value count` = run; **431/431** installed RLE atlases decode to exactly their declared size | CONFIRMED |
| Atlas DDS payloads | 128-byte `DDS ` header + surface; 911/911 PAT atlases valid (480 direct, 431 RLE); formats numeric 21 (583), DXT5 (318), DXT1 (10) | CONFIRMED |
| Loose `.dds` entries | 2,809 files surveyed structurally: ARGB32/DXT5/DXT1/DXT3; payload matches base or mip chain 2,809/2,809; 15 mipmapped files are UI/system/language assets only; `NVT3`/dword 72 semantics unknown | CONFIRMED (header/payload structure) |
| Other 0.4.0 surveys | 112 `.cg` (`BMP Cutter3`), 84 `.img` (five-i32 header), 143 `.ha6` (shared 49-byte prefix + raw tags), 114 `.pal` (133,136 B; BasePals PLTE correlation), 11,907 `.wav` (RIFF PCM 48 kHz/16-bit), 29 stage dirs with fbxex/JSON structural agreement, 918 replay wrapper aggregates | CONFIRMED (structural observations) / UNKNOWN runtime |
| UNI2-IM native add-on API | `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit` / `UNI2_AddonShutdown`; `MODDING_GUIDE.md` still says v2 | CONFIRMED (source) |
| UNI2-IM feature modules | 14 entries in `FeatureCatalog.cpp` | CONFIRMED (source) |
| UNI2-IM Lua API | Global `uni2` table with root functions and subtables; `MODDING_GUIDE.md` omits or misstates some entries | CONFIRMED (source) |
| UNI2-IM manifests | `addon.ini` (`[Addon]`) and `mod.ini` (`[mod]`) keys and validation rules | CONFIRMED (source) |
| `.ha6`, `.pal`, `fbxex` | Exist in the game; structural observations only (shared prefix/tags, fixed blocks/PLTE correlation, fbxex binary-vs-JSON match); no grammar/tooling and runtime/rebuild unverified | UNKNOWN |

Toolkit verification: the 38-test suite (35 synthetic/repository tests including translation and
CLI/MCP env-fallback checks, plus three opt-in real-game tests against the installed `d/`), CLI
checks, the example script and an MCP stdio smoke test pass on Linux (the 0.3.0 suite, CLI, example
and MCP checks also passed on Windows Python 3.13.5 under Wine 10; E-008, E-009, E-021). Without
`UNI2_GAME_DIR`, 35 pass and 3 skip. CI runs on Linux Python 3.11, 3.12 and 3.13. Native Windows
and in-game UNI2-IM runtime behaviour were not tested by this project.

## Quick start

Requirements: Python 3.11 or newer. No third-party packages are required.

```bash
# Run without installing
PYTHONPATH=src python3 -m uni2_mod_doc --version

# Or install in editable mode (provides the uni2-mod-doc command)
python3 -m pip install -e .
uni2-mod-doc --version
```

### Inspect a game installation (read-only)

Point the tool at the game's `d/` directory, or configure it once with `.env.example`. Nothing is
written next to the game files.

```bash
# Option A: copy .env.example to .env, edit UNI2_GAME_DIR, then source it explicitly:
#   set -a; . ./.env; set +a
uni2-mod-doc archive scan
uni2-mod-doc archive scan --json
uni2-mod-doc archive scan --indexes

# Option B: pass the d/ path explicitly (overrides UNI2_GAME_DIR)
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" --json
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" --indexes
```

On the research installation this reports 27 valid indexes, 1,126 folders, 20,188 entries,
16,092,311,770 declared bytes, no errors and no warnings (84 non-index files in `d/` are skipped,
exactly as UNI2-IM's scanner skips them).

### Extract one entry to a location you choose

```bash
# Using an explicit index file (folder, file and output path)
uni2-mod-doc archive info  "/path/to/d/<index-file>" --entries
uni2-mod-doc archive extract "/path/to/d/<index-file>" "grpdat\\System" sys_combo00.pat /tmp/uni2/sys_combo00.pat

# Or resolve a virtual path across every valid index in d/
uni2-mod-doc archive extract-path "/path/to/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat

# With UNI2_GAME_DIR set (see .env.example), omit the d/ path:
uni2-mod-doc archive extract-path "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat
```

Extraction is streamed, writes to a temporary `.part` file and renames on success, refuses to
overwrite without `--force`, refuses to write over the source archive, and checks entry bounds
before reading. Output paths are always chosen by you; the tool never writes into `d/`.

### Inspect a `.pat` file and extract its atlas DDS payloads

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`pat inspect` prints patterns, sprites, parts, atlas storage (direct or RLE), RLE completion and
structural issues. `pat validate` exits non-zero if any error-level issue is found.
`pat extract-dds` refuses to run on a document with errors and writes each atlas as
`atlas_<id>.dds` (or its sanitised `PGNM` name) with hashes reported.

> Extracted `.dds` files are game assets. Keep them outside this repository.

### Validate this repository

```bash
uni2-mod-doc registry list --root .
uni2-mod-doc registry validate --root .
uni2-mod-doc docs check --root .
```

`docs check` verifies required files and documentation sections, the four skills, complete
pt-BR and Spanish translations of the documentation, internal Markdown links, the format registry
and its per-format metadata, and rejects committed files with game-asset or binary extensions.

### Use the MCP server and Skills

The server runs over stdio (newline-delimited JSON-RPC 2.0, no network listener, standard library
only) and exposes 15 tools: archive scan/info/list/extract, PAT inspect/validate/extract-DDS,
registry list/get/validate and docs list/search/read/check. It also serves `uni2://docs/...` and
`uni2://skills/...` resources.

```bash
# Run from the repository root; stdout carries only protocol messages
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

Example OpenCode configuration (`opencode.jsonc`) for the repository checkout:

```jsonc
{
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": ["python3", "-m", "uni2_mod_doc", "mcp", "serve", "--root", "/path/to/Uni2-Mod_Doc"],
        "environment": { "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src" },
        "protocol": "legacy"
      }
    }
  }
}
```

The repository's [`opencode.json`](opencode.json) registers [`skills/`](skills) for OpenCode; other
clients can point at the same `skills/<id>/SKILL.md` files. See
[docs/mcp/README.md](docs/mcp/README.md) for tool schemas, bounds, protocol details and client
examples, and [docs/skills/README.md](docs/skills/README.md) for the skills and authoring rules.
Extraction tools still write only to explicit caller paths; keep extracted assets outside the
repository.

## Repository map

```text
README.md, README.pt-BR.md, README.es.md   entry points (English, pt-BR, Spanish)
CONTRIBUTING/SECURITY/ROADMAP/CHANGELOG    English policy docs + .pt-BR.md and .es.md mirrors
LICENSE                                    MIT licence
pyproject.toml                             package metadata (uni2-mod-doc 0.4.0)
opencode.json                              registers ./skills for OpenCode
src/uni2_mod_doc/                          read-only toolkit + MCP server (stdlib only)
  archive.py                               d/ index parser, scanner, safe extractor
  pat.py                                   PAniDataFile structural reader, RLE decoder, DDS extractor
  registry.py                              format registry loader and validator
  checks.py                                docs, skills, translation and hygiene checks
  docs.py                                  path-safe Markdown list/search/read helpers
  mcp.py                                   stdio MCP server (JSON-RPC 2.0)
  cli.py, errors.py, issues.py             command line, exceptions, Issue model
skills/                                    four Agent Skills (SKILL.md + pt-BR/es reference copies)
schemas/resource-formats/                  registry.json + per-format metadata
tests/                                     synthetic unit tests + opt-in game tests
examples/                                  runnable read-only walkthrough
.env.example                               optional UNI2_GAME_DIR template (.env is ignored)
docs/                                      English knowledge base (start at docs/README.md)
  pt-BR/, es/                              complete Brazilian Portuguese and Spanish mirrors
.github/workflows/ci.yml                   tests, checks and MCP smoke test
```

## Documentation

Start at [docs/README.md](docs/README.md) (English), [docs/pt-BR/README.md](docs/pt-BR/README.md)
or [docs/es/README.md](docs/es/README.md). Every page listed below is mirrored in both localized
trees. Highlights:

- **Introduction:** [project vision](docs/introduction/project-vision.md) ·
  [architecture](docs/introduction/project-architecture.md)
- **Research:** [methodology](docs/research/research-methodology.md) ·
  [status](docs/research/research-status.md) · [sources](docs/research/sources.md) ·
  [evidence log](docs/research/evidence-log.md) ·
  [documentation vs. source discrepancies](docs/research/doc-source-discrepancies.md) ·
  [open questions](docs/research/open-questions.md)
- **UNI2-IM integration:** [overview](docs/improvement-mod/overview.md) ·
  [file mods](docs/improvement-mod/file-mods.md) · [add-ons](docs/improvement-mod/addons.md) ·
  [Lua API](docs/improvement-mod/lua-api.md) · [native API](docs/improvement-mod/native-api.md) ·
  [modules](docs/improvement-mod/modules.md) · [asset packs](docs/improvement-mod/asset-packs.md) ·
  [distribution and updates](docs/improvement-mod/distribution-and-updates.md)
- **Formats:** [index](docs/formats/README.md) · [archive index](docs/formats/data-archive-index.md) ·
  [PAniDataFile](docs/formats/panidatafile-pat.md) · [DDS](docs/formats/dds.md) ·
  [`.ha6`](docs/formats/ha6.md) · [`.pal`](docs/formats/pal.md) ·
  [stage model container](docs/formats/fbxex-stage-model.md)
- **Game structure and extraction:** [game structure](docs/game-structure/README.md) ·
  [extraction](docs/extraction/README.md)
- **Domains:** [sprites](docs/sprites/README.md) · [palettes](docs/palettes/README.md) ·
  [animation](docs/animation/README.md) · [audio](docs/audio/README.md) ·
  [characters](docs/characters/README.md) · [stages](docs/stages/README.md)
- **Reconstruction:** [overview](docs/reconstruction/README.md) ·
  [readiness matrix](docs/reconstruction/readiness-matrix.md)
- **MCP and Skills:** [MCP server](docs/mcp/README.md) · [Skills](docs/skills/README.md)
- **Ecosystem:** [add-on development](docs/addon-development/README.md) ·
  [troubleshooting](docs/troubleshooting/README.md) · [glossary](docs/glossary/README.md)

## Evidence model

Every claim in this repository uses one of five labels:

| Label | Meaning |
|---|---|
| **CONFIRMED** | Verified directly against installed game files and/or primary source code, with reproducible evidence recorded in the repository. |
| **STRONGLY SUPPORTED** | Supported by multiple independent observations or primary sources, but not exhaustively verified across all variants. |
| **EXPERIMENTAL** | Observed in limited cases or inferred from partial evidence; tooling must label results experimental. |
| **UNKNOWN** | Known to exist (for example by file extension) but layout or semantics are not verified by this project. |
| **UNSUPPORTED** | Claimed elsewhere but not supported by evidence available to this project; not implemented. |

Sources are always separated: **game** (installed files), **UNI2-IM** (source code or its own
documentation), **community** (third-party tools and wikis), and **this project's experiments**.
See [docs/research/research-methodology.md](docs/research/research-methodology.md).

## Safety, assets and licensing

- **Read-only by default.** Tools read game files and write only to output paths you pass
  explicitly. Game resources are never modified. The MCP server is local stdio with no
  authentication or sandbox; run it as you would run the CLI. Skills are instructions, not
  permissions.
- **No game assets in this repository.** Tests use synthetic fixtures built from the documented
  layouts. `docs check` fails if files with asset or binary extensions are committed.
- **Licence:** [MIT](LICENSE) for this repository. UNI2-IM is GPL-3.0 and is referenced, not
  copied. Third-party community tools are cited as leads only; their code and licences were not
  imported.
- **Security:** see [SECURITY.md](SECURITY.md) ([pt-BR](SECURITY.pt-BR.md) ·
  [es](SECURITY.es.md)). Please report unsafe extraction paths or validation bypasses privately.
- **Contributing:** see [CONTRIBUTING.md](CONTRIBUTING.md) ([pt-BR](CONTRIBUTING.pt-BR.md) ·
  [es](CONTRIBUTING.es.md)). Evidence, confidence labels and reproducible commands are required
  for every technical claim.
