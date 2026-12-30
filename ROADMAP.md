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

## Next: deepen verified coverage (planned)

These items are ordered by how directly they unblock reconstruction work, but each requires new
evidence first.

1. **PAT full tag census.** Walk every `.pat` in the installed game read-only, count unknown tags
   and resynchronisation events, and document what `PatReader` skips. Exit criterion: a census
   report (aggregate counts only, no assets) and a list of unresolved tags.
2. **Sprite/part semantics.** Verify what `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`, `PPPP`,
   `PPJP`, sprite flags (`PRFL`, `PRRV`, `PRSP`, `APRC`, `LPRA`) and `PRA3` actually mean at
   runtime. Requires either targeted runtime experiments or a cross-check against game behaviour.
3. **DDS pixel decoding.** Decode ARGB and DXT5 payloads to validate surfaces and produce
   diagnostics (for example tile checks) without shipping decoded assets. Needs synthetic
   reference textures.
4. **PAT writer research.** Only after the tag census and sprite semantics are understood: design
   an encoder for the verified subset and test round-trips synthetically. **Not started; gated.**
5. **Palette format (`.pal`).** Inspect real `.pal` files, compare with UNI2-IM's palette code and
   the community Hantei-kun lead (licence permitting), and verify whether `.pal` can be parsed
   independently of PNG-based `BasePals` assets.
6. **Character data (`.ha6`, `data/`, `script/`).** Establish whether `.ha6` is a container or
   compiled script data, and document only what is verified. No parser until then.
7. **Stage model container (`fbxex`).** Independently verify the layout described in UNI2-IM's
   `wiki/Stage-models.md` against real `bg.fbx.bin` entries and record it as CONFIRMED or correct
   the wiki. No converter until verified.
8. **Audio substitution path.** UNI2-IM's wiki describes Ogg Vorbis substitution and conversion;
   verify the exact file naming, accepted inputs and cache behaviour from source and experiments.
9. **Replay format.** Investigate `uni2.replay` compact functions and replay files; document only
   the verified layout.
10. **Animation semantics.** Investigate how patterns, sprites and game timing relate. No
    animation compiler is planned until the `.pat` semantics are confirmed.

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
