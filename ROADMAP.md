# Roadmap

This roadmap describes the intended evolution of Uni2-Mod_Doc. It is deliberately conservative:
each phase starts only when the previous phase's evidence and tests exist. Items are not promises
of dates, and anything not backed by verified evidence will not be shipped as if it were.

Status legend: **done** · **in progress** · **planned** · **not started / gated on research**.

## Phase 1 — Research methodology and source verification (done)

- [x] Establish confidence labels and source separation (game, UNI2-IM, community, experiments).
- [x] Pin UNI2-IM source to a specific commit (`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, v1.1.4).
- [x] Verify archive index layout against `src/Game/Files/GameArchive.cpp` and the installed game.
- [x] Verify `PAniDataFile` structural reader behaviour against `src/Screens/PatReader.cpp`.
- [x] Verify native add-on API version, exports, host struct and loading flow.
- [x] Verify feature module catalogue, manifests, Lua bindings, asset-pack layout and update flow.
- [x] Record evidence and documentation/source discrepancies.

## Phase 2 — Format registry and data-archive tooling (done)

- [x] `schemas/resource-formats/registry.json` plus per-format metadata.
- [x] Read-only archive index parser supporting 80- and 64-byte entry records.
- [x] `d/` scanner mirroring UNI2-IM's index discovery, with stricter integrity reporting.
- [x] Bounded streaming extraction with overwrite and source-overwrite protection.
- [x] Synthetic tests covering header rules, lookup semantics, bounds, and unsafe paths.
- [x] Real-installation verification: 27 indexes, 1,126 folders, 20,188 entries, zero errors.

## Phase 3 — PAT structural tooling (done for the verified subset)

- [x] Pattern/sprite/part/atlas structural parser mirroring `PatReader.cpp`.
- [x] Zero-escape RLE decoder with completion and stream-consumption tracking.
- [x] DDS header validation and atlas DDS extraction with sanitised file names.
- [x] Real-file verification on three `.pat` files (counts, four RLE atlases, DDS hashes).
- [x] Synthetic tests for direct/RLE atlases, truncated input, bad DDS headers, incomplete RLE.

## Phase 4 — Documentation foundation (done)

- [x] Introduction, research, UNI2-IM integration, formats, game structure, extraction and domain
      pages with real content and citations.
- [x] Reconstruction readiness matrix that separates "can read" from "can rebuild".
- [x] Portuguese (Brazil) and Spanish README entry points.
- [x] `docs check` and registry validation wired into tests and CI.

## Phase 5 — Quality gates and distribution of the foundation (done)

- [x] Standard-library `unittest` suite; opt-in real-game tests via `UNI2_GAME_DIR`.
- [x] GitHub Actions CI on Python 3.11, 3.12 and 3.13.
- [x] Runnable read-only example (`examples/inspect_installation.py`).
- [x] MIT licence, changelog, contributing and security policies.

## Phase 6 — Publication and review (in progress)

- [x] Initialize repository, commit, push to `mistowest/Uni2-Mod_Doc`.
- [x] Confirm CI is green on GitHub for all supported Python versions (3.11, 3.12, 3.13).
- [ ] Triage issues and research questions from the first public review.

## Phase 7 — MCP server and Agent Skills (done in 0.2.0)

- [x] Local, standard-library stdio MCP server (`uni2-mod-doc mcp serve --root .`) exposing 15 tools
      that wrap already-implemented, tested read-only/extraction functions.
- [x] Read-only `uni2://docs/...` and `uni2://skills/...` resources with path containment and read
      caps; classic `initialize` handshake across protocol revisions 2024-11-05, 2025-03-26 and
      2025-06-18.
- [x] Four Agent Skills under `skills/` (archive research, PAT inspection, UNI2-IM add-on
      reference, repository contributor) and `opencode.json` registration.
- [x] Stdio subprocess protocol, argument-validation, bounds, traversal and end-to-end tests for
      every MCP tool; skill validation in `docs check` and `tests/test_skills.py`.
- [x] CI MCP stdio smoke test and documentation (`docs/mcp/`, `docs/skills/`, README quickstarts).
- [x] CI green on Python 3.11, 3.12 and 3.13 (run 52792298162 for commit `19d1bc4`).

## Phase 8 — Complete pt-BR and Spanish documentation (done in 0.3.0)

- [x] Translate every English page under `docs/` into Brazilian Portuguese
      (`docs/pt-BR/`) and Spanish (`docs/es/`), preserving structure, code blocks and confidence
      labels.
- [x] Add localized root policy documents (`*.pt-BR.md`, `*.es.md` for `CONTRIBUTING`, `SECURITY`,
      `ROADMAP`, `CHANGELOG`) and update `README.pt-BR.md`/`README.es.md`.
- [x] Add `SKILL.pt-BR.md` and `SKILL.es.md` reference copies for all four skills.
- [x] Enforce translation completeness, non-empty/non-identical mirrors, orphan detection and
      skill translation copies in `docs check`; add `tests/test_translations.py`.
- [x] Record Windows Python 3.13.5 under Wine 10 verification (E-008) and translation/check run
      (E-009).

## Phase 9 — Full 0.4.0 verification and documentation pass (done in 0.4.0)

- [x] Read-only census of all 591 installed `.pat` entries: 591/591 parsed with 0 issues
      (78,422 patterns, 675,695 sprites, 93,938 parts, 911 atlases; 480 direct/431 RLE; 0 RLE
      failures).
- [x] PAT parser extensions (no writer): optional missing `PANA` recorded with `has_pana` and
      `patterns_without_pana` (intentional continuation where `PatReader` stops), `PRAS` payloads,
      `PPTE`/`PGTE` reference sizes; synthetic and real-game tests.
- [x] Aggregate read-only surveys: loose DDS (2,809), `.cg` (112), `.img` (84), `.ha6` (143),
      `.pal` (114) and BasePals PNGs (30), `.wav` (11,907), `.lst`/`.csv`/`.txt`/audio lists,
      fbxex stage models (29 dirs) with binary-vs-JSON structural check, replay wrapper aggregates
      (918), and `uni2.exe` ASCII/UTF-16LE token scan; results recorded in E-010–E-020.
- [x] Source cross-checks for archive fields, DDS headers, `.cg`/`.ha6` scans, palette/BasePals,
      audio lists/sound packs, replays, fbxex material fields and stage `.img` magic.
- [x] `.env.example` plus `UNI2_GAME_DIR` fallback in CLI `archive scan`/`archive extract-path`,
      example script and MCP `archive_scan`/`archive_extract_path` (explicit path still overrides;
      `.env` never loaded automatically and ignored by git).
- [x] Updated English docs, format metadata (unknown formats remain `unknown` with empty tooling),
      pt-BR/es mirrors, root README/ROADMAP/CHANGELOG and 0.4.0 version.
- [x] Linux verification of 38 tests with `UNI2_GAME_DIR` (35 pass + 3 skip without it), `docs
      check`, `registry validate`, CLI/example/MCP smokes, and unchanged read-only `d/` listing
      (E-021).

## Next: deepen verified coverage (planned)

These items are ordered by how directly they unblock reconstruction work, but each requires new
evidence first.

1. **PAT unknown-tag frequency census.** Structural parsing of all 591 `.pat` entries is done
   (E-011); still walk every tag without resynchronisation loss, count unknown tags and
   resynchronisation events, and document what `PatReader` skips.
2. **Sprite/part semantics.** Verify what `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`, `PPPP`,
   `PPJP`, `PRAS`, sprite flags (`PRFL`, `PRRV`, `PRSP`, `APRC`, `LPRA`) and `PRA3` actually mean at
   runtime, plus shared atlas resolution (64,891/88,082 refs) and the 8 `PPSS` outlier groups.
   Requires targeted runtime experiments or game cross-checks.
3. **DDS pixel decoding.** Decode ARGB and DXT5/DXT1 payloads to validate surfaces and produce
   diagnostics without shipping decoded assets, and determine `NVT3`/dword 72 semantics. Needs
   synthetic reference textures and runtime evidence.
4. **PAT writer research.** Only after complete tag/field semantics are understood: design an
   encoder for the verified subset and test round-trips synthetically. **Not started; gated.**
5. **Palette format (`.pal`).** Structural survey is done (E-014); runtime slot/costume mapping,
   sharing protocol and whether modified files load remain open. Compare with UNI2-IM palette code
   and the Hantei-kun lead (licence permitting) without equating UNI2-IM's own `.pal` format.
6. **Character data (`.ha6`, `data/`, `script/`).** Prefix/tag survey is done (E-019); the complete
   grammar and semantics remain open. No parser until verified.
7. **Stage model container (`fbxex`).** 29-file structural comparison with `bg.fbx.json` is done
   (E-017); full grammar, conversion/runtime behaviour, the "28 shipped stages" wording and
   byte-for-byte rebuild remain open. No converter until verified.
8. **Audio substitution path.** Container/list survey is done (E-020); exact runtime naming,
   accepted inputs, conversion and cache behaviour remain open.
9. **Replay format.** Wrapper/aggregate survey is done (E-015); inner record semantics and runtime
   behaviour remain open.
10. **Animation semantics.** Investigate how patterns, sprites and game timing relate. No
    animation compiler is planned until the `.pat` semantics are confirmed.
11. **`.cg`, `.img`, lists/CSV/TXT semantics.** Structural surveys E-012/E-013/E-018 recorded
    counts and fields but no parser/tooling; runtime meanings remain open (Q-11–Q-15).

## Later: tooling and ecosystem (planned, gated)

- **Add-on development helpers** (manifest linter, API reference generated from verified bindings)
  once the Lua/native surface is re-verified against the target release.
- **C++ helper library** only for operations with tests and a clear licence boundary; no copied
  GPL code.
- **Additional MCP tools and skills** only when backed by newly verified, tested capabilities with
  explicit input bounds. No untested tools will be published. (The 0.2.0 MCP server and four
  skills are done; see Phase 7.)
- **Examples and packaging** for verified workflows; no binary assets.
- **Translation maintenance:** keep the complete pt-BR and Spanish mirrors in sync with every English change; native-speaker review is welcome.

## Explicitly out of scope for now

- Redistributing or bundling game assets, decrypted game content, or extracted textures/audio.
- Modifying the game executable or bypassing anti-cheat/online integrity expectations.
- Supporting online play with modified game data where both sides are not identically patched.
- Claiming runtime compatibility for any rebuilt file without a separate runtime test.

See [docs/research/open-questions.md](docs/research/open-questions.md) for the research backlog
behind these items and [docs/research/research-status.md](docs/research/research-status.md) for the
current state.
