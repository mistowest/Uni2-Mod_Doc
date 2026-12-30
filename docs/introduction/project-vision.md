# Project vision

## The problem

Modding UNDER NIGHT IN-BIRTH II Sys:Celes sits on a narrow base of knowledge. Most of what exists
is either code in a single Windows mod (UNI2-Improvement-Mod, GPL-3.0), a short guide that has
drifted from that code, or community notes that do not distinguish observation from guess. A
newcomer cannot easily tell:

- which file formats are actually understood, and how completely;
- which statements come from the game, from UNI2-IM, or from someone's memory of an older game;
- what a tool can do today versus what someone hopes it will do;
- whether extracting a texture means it can be edited and put back.

The result is repeated reverse engineering, broken tools, and overstated claims ("full sprite
support", "stage converter") that collapse on contact with the real files.

## The vision

**Uni2-Mod_Doc** is a durable, evidence-based technical knowledge base for UNI2 modding, paired
with small, read-only tools that enforce the same evidence standard in code.

It should become the place where a modder can answer, with citations:

1. How does the game store a given resource? (Format pages, confidence labels.)
2. How does UNI2-IM actually load, override or extend it? (Integration pages, source citations.)
3. What does the toolkit verify or extract today, and what does it deliberately refuse to claim?
4. What would reconstruction require, and which prerequisites are still missing?
   ([Readiness matrix](../reconstruction/readiness-matrix.md).)
5. How do I report a new finding so it becomes durable knowledge?

## Principles

1. **Evidence over assumption.** Every technical claim has a confidence label and a source. If
   something was not verified, the page says so.
2. **Source separation.** The game, UNI2-IM source, UNI2-IM's own docs, community tools and this
   project's experiments are distinct evidence classes. UNI2-IM's documentation is audited against
   its source, and disagreements are recorded, not smoothed over.
3. **Extraction is not reconstruction.** Read support, validation, extraction, writing and runtime
   compatibility are separate capabilities, tracked separately.
4. **Read-only until proven otherwise.** Tools read game files and write only to caller-chosen
   output paths. No writer or patcher ships until the format and round-trip behaviour are verified.
5. **No game assets, ever.** The repository holds synthetic fixtures, hashes, counts and
   documentation. Extracted assets stay outside version control.
6. **No empty scaffolding.** A tool, command, registry entry, MCP tool or skill exists only when
   there is tested implementation behind it. Unknown formats are documented as unknown and have no
   fake parser.
7. **Licence hygiene.** UNI2-IM is GPL-3.0 and is studied as a runtime target; this project is an
   independent MIT implementation. No GPL code is copied.
8. **Honest status.** The README, roadmap, changelog and registry state what exists now, not what
   is planned as if it already worked.

## Audience

- **Modders** who need to know which files to override and how UNI2-IM resolves them.
- **Tool authors** who need verified format details and a registry that separates confirmed from
  unknown.
- **Researchers** who want a reproducible evidence log and a clear list of open questions.
- **Add-on authors** who need the real manifest, module, Lua and native API behaviour rather than
  drifted guide text.
- **Maintainers of UNI2-IM** who want discrepancies between their docs and source documented
  with line numbers.

## Delivered scope (0.1.0–0.4.0)

In scope and delivered:

- verified documentation of the `d/` data archive index, the structural subset of
  `PAniDataFile` (`.pat`) read by UNI2-IM, its atlas RLE stream, and the DDS payloads PAT atlases
  produce;
- verified documentation of UNI2-IM's add-on manifests, native API version, feature modules, Lua
  binding registrations, file-mod layer order, asset-pack layout and distribution/update
  mechanics;
- read-only tools for those formats, a machine-readable registry, tests, CI and repository checks;
- in 0.2.0, a local stdio MCP server (15 tools, read-only docs/skill resources) and four Agent
  Skills under `skills/` that wrap only the tested capabilities and preserve the same evidence
  limits;
- in 0.3.0, complete Brazilian Portuguese and Spanish documentation mirrors, localized root
  policy docs and skill reference translations, enforced by `docs check`; verification of the
  toolkit, CLI, real-game tests and MCP stdio checks with Windows Python 3.13.5 under Wine 10
  (E-008);
- in 0.4.0, a full read-only verification/documentation pass: all 591 `.pat` entries parsed with
  0 issues and PAT parser extensions for optional `PANA`, `PRAS` and `PPTE`/`PGTE` reference
  sizes; aggregate surveys of loose DDS, `.cg`, `.img`, `.ha6`, `.pal`/`BasePals`, audio, lists,
  fbxex stage models, replay aggregates and `uni2.exe` token presence; source cross-checks; and
  optional `UNI2_GAME_DIR` configuration via `.env.example` shared by CLI, example and MCP.

Out of scope for these releases (and gated on further research):

- writing, patching, repacking, RLE encoding, pixel decoding, model or animation conversion;
- verified runtime semantics or writers for `.ha6`, `.pal`, `fbxex`, `.img`, replay files, audio
  containers or scripts (0.4.0 structural surveys are not parsers or specifications);
- MCP prompts, sampling, elicitation, resource subscriptions, the `io.modelcontextprotocol/skills`
  extension or any network service;
- native Windows runtime, in-game UNI2-IM add-on execution tests or runtime compatibility claims
  of any kind.

## What success looks like

- A modder can point to a confidence label and a line of source or an evidence-log entry for every
  claim they rely on.
- A tool author can tell from the registry, without reading code, which formats have verified
  read support and which do not.
- When UNI2-IM changes, the pinned commit and discrepancy list make re-verification a bounded task.
- Nobody is misled into believing that extraction equals reconstruction.

See [project-architecture.md](project-architecture.md) for how the pieces are organised, and
[ROADMAP.md](../../ROADMAP.md) for the sequence of future work.
