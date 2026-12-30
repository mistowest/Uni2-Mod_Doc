# Uni2-Mod_Doc Documentation

**Languages:** English (this page) · [Português (Brasil)](pt-BR/README.md) · [Español](es/README.md)

This directory is the knowledge base for UNDER NIGHT IN-BIRTH II Sys:Celes modding research.
It accompanies the read-only `uni2-mod-doc` toolkit, the local MCP server and Agent Skills, and the
resource-format registry in [`schemas/resource-formats/`](../schemas/resource-formats/registry.json).
Every English page in this directory has a Brazilian Portuguese mirror under
[`pt-BR/`](pt-BR/README.md) and a Spanish mirror under [`es/`](es/README.md); the table below
links the English originals, and each localized index lists its own pages.

**New here?** Read [Introduction → Project vision](introduction/project-vision.md), then
[Research status](research/research-status.md) for what is actually known, and
[Reconstruction readiness](reconstruction/readiness-matrix.md) before assuming any format can be
rebuilt.

## How to read a page

- Every technical claim carries a confidence label: **CONFIRMED**, **STRONGLY SUPPORTED**,
  **EXPERIMENTAL**, **UNKNOWN** or **UNSUPPORTED**. Definitions are in
  [research-methodology.md](research/research-methodology.md).
- Sources are separated into **game**, **UNI2-IM**, **community** and **this project**.
- UNI2-IM source citations use paths relative to its repository at commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (version 1.1.4), for example
  `src/Game/Files/GameArchive.cpp:13`. UNI2-IM's own documentation (`MODDING_GUIDE.md`, `wiki/`) is
  treated as a *claim*, not proof; disagreements with source are recorded in
  [doc-source-discrepancies.md](research/doc-source-discrepancies.md).
- Game facts cite the experiments in [evidence-log.md](research/evidence-log.md), which record
  hashes, counts and commands. Game files themselves are never committed.
- "Extraction works" never means "reconstruction works". See
  [reconstruction/README.md](reconstruction/README.md).
- The English page is authoritative; if a translation lags or conflicts, follow the English
  source and update both mirrors (`docs check` requires the mirrors to exist and links to resolve).

## Map of the documentation

### Introduction

| Page | What it covers |
|---|---|
| [Project vision](introduction/project-vision.md) | Why this project exists, principles, audience, scope and non-goals. |
| [Project architecture](introduction/project-architecture.md) | How docs, toolkit, registry, tests, CI and the UNI2-IM integration boundary fit together. |

### Research

| Page | What it covers |
|---|---|
| [Research methodology](research/research-methodology.md) | Confidence labels, evidence protocol, read-only rules, limitations. |
| [Research status](research/research-status.md) | Current verified state per area and what remains unknown. |
| [Sources](research/sources.md) | Pinned sources, game installation metadata, community leads. |
| [Evidence log](research/evidence-log.md) | Dated experiments with hashes, counts and reproduction commands. |
| [Documentation vs. source discrepancies](research/doc-source-discrepancies.md) | Where UNI2-IM's guide/wiki disagrees with its source. |
| [Open questions](research/open-questions.md) | The research backlog, with why each question matters and how to test it. |

### UNI2-IM integration

| Page | What it covers |
|---|---|
| [Overview](improvement-mod/overview.md) | What UNI2-IM is, how it loads, its licence and integration boundary. |
| [File mods](improvement-mod/file-mods.md) | Virtual file overrides, layer precedence, `mod.ini`, packs and zips. |
| [Add-ons](improvement-mod/addons.md) | Add-on folders, `addon.ini`, discovery, enabling, reload semantics. |
| [Lua API](improvement-mod/lua-api.md) | Source-verified `uni2` global, subtables and discrepancies with the guide. |
| [Native API](improvement-mod/native-api.md) | `UNI2_ADDON_API_VERSION 7`, host struct, exports, loading flow. |
| [Modules](improvement-mod/modules.md) | The 14 feature modules, defaults, activation and freeze behaviour. |
| [Asset packs](improvement-mod/asset-packs.md) | `BasePals`, `Patches`, `StageIcons`, `Shaders` layout and precedence. |
| [Distribution and updates](improvement-mod/distribution-and-updates.md) | Manifests, catalogs, checksum rules, loader and updater flow. |

### Formats

| Page | Status | What it covers |
|---|---|---|
| [Format index](formats/README.md) | — | Registry overview and how to add a format. |
| [Data archive index](formats/data-archive-index.md) | CONFIRMED | `d/` index layout, lookup semantics, validation, extraction. |
| [PAniDataFile (.pat)](formats/panidatafile-pat.md) | CONFIRMED (subset) | Signature, patterns, sprites, parts, atlases, RLE, DDS, limits. |
| [DDS output](formats/dds.md) | CONFIRMED | Header layout as produced by PAT atlases, PAT atlas census (911/911 valid) and loose-DDS structural survey (2,809), limits. |
| [HA6](formats/ha6.md) | UNKNOWN | Structural observations (shared prefix, raw tag occurrences) only; no grammar or tooling. |
| [Palette (.pal)](formats/pal.md) | UNKNOWN | Fixed size/header/block and BasePals correlation observations only; no parser or tooling. |
| [fbxex stage model](formats/fbxex-stage-model.md) | UNKNOWN | Structural 29-file/JSON comparison and `.img` observations; conversion/rebuild unverified, no tooling. |

### MCP and Skills

| Page | What it covers |
|---|---|
| [MCP server](mcp/README.md) | Local stdio server, protocol support, 15 tools, resources, client configuration, bounds and safety. |
| [Skills](skills/README.md) | The four Agent Skills, discovery/installation, usage with MCP and authoring rules. |

### Game structure, extraction and domains

| Page | What it covers |
|---|---|
| [Game structure](game-structure/README.md) | Installation layout, `d/` inventory, executables, build metadata, index field correlations. |
| [Extraction](extraction/README.md) | Safe extraction workflow, `UNI2_GAME_DIR` convenience, output hygiene, legal/asset rules. |
| [Sprites](sprites/README.md) | PAT sprite/part/atlas model as far as verified; limits. |
| [Palettes](palettes/README.md) | UNI2-IM palette features vs. unverified `.pal` binary layout. |
| [Animation](animation/README.md) | Patterns and sprite fields; what "animation" is and is not verified. |
| [Audio](audio/README.md) | Audio entries in archives, UNI2-IM sound packs and substitution claims. |
| [Characters](characters/README.md) | Character-indexed folders, `.ha6` leads, gaps. |
| [Stages](stages/README.md) | Stage entries, `BgList`, models/textures, UNI2-IM stage handling claims. |
| [Reconstruction overview](reconstruction/README.md) | What reconstruction would require and why it is gated. |
| [Readiness matrix](reconstruction/readiness-matrix.md) | Per-format read/validate/extract/write/reconstruct status. |
| [Add-on development](addon-development/README.md) | Practical, source-grounded notes for add-on authors (with cautions). |
| [Troubleshooting](troubleshooting/README.md) | Common tool and workflow problems. |
| [Glossary](glossary/README.md) | Terms used across the docs. |

## Documentation checks

`uni2-mod-doc docs check --root .` verifies that required files and sections exist and are
non-empty, that skills have valid IDs, frontmatter, instructions and translated reference copies,
that every English page under `docs/` has non-empty pt-BR and Spanish mirrors (and no orphan
translations exist), that localized root policy docs exist, that relative Markdown links resolve,
that the registry and per-format metadata are consistent, and that no game-asset or binary
extensions are committed. It runs in CI and in the test suite.

## Contributing to the docs

See [CONTRIBUTING.md](../CONTRIBUTING.md) ([pt-BR](../CONTRIBUTING.pt-BR.md) ·
[es](../CONTRIBUTING.es.md)). In short: cite a source with a line number or an evidence-log entry,
assign a confidence label, state the limits, and never paste game assets or large extracted data.
English is the canonical documentation language; every English page must keep its Brazilian
Portuguese (`docs/pt-BR/`) and Spanish (`docs/es/`) mirrors in sync, along with the localized root
policy docs and skill reference translations.
