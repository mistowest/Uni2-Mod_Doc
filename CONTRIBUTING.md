# Contributing to Uni2-Mod_Doc

Thank you for helping improve the evidence base for UNDER NIGHT IN-BIRTH II Sys:Celes modding.
This project values **traceable evidence over volume**: a small, reproducible finding is worth more
than a large unverified claim.

## Ground rules

1. **Never commit game assets.** That includes files extracted from `d/` archives, `.pat` files,
   `.dds` textures, audio, `.ha6`, `.pal`, `.fbx`, screenshots containing game art, or modified
   game binaries. Tests must use synthetic fixtures built in code. `uni2-mod-doc docs check`
   rejects files with asset or binary extensions.
2. **Keep game installations read-only.** Research scripts must not write into the game directory,
   modify `d/`, or replace executables. Extract to a temporary directory outside the repository.
3. **Respect licences and do not copy GPL code.** UNI2-IM is GPL-3.0. This repository is MIT.
   You may read UNI2-IM source to understand and cite behaviour (path + line + commit), but do not
   copy its code, comments, tables or assets into this repository. Community tools are leads unless
   their licence is confirmed and compatible; ask before importing anything.
4. **Label confidence and separate sources.** Every technical claim needs one of the labels below
   and must state whether it comes from the **game**, **UNI2-IM** (source or its docs), **community**
   tools/wikis, or **this project's experiments**. UNI2-IM's own documentation is a claim to verify,
   not proof.
5. **Never claim extraction implies reconstruction.** Do not describe a reader or extractor as
   evidence that a writer, repacker, importer or runtime replacement works. If reconstruction is
   untested, say so.
6. **No empty scaffolding.** Do not add scripts, directories, MCP tools, skills, schemas or
   commands that have no working, tested implementation behind them.

## Confidence labels

| Label | Use when |
|---|---|
| **CONFIRMED** | Verified directly against installed game files and/or primary source code, with reproducible evidence recorded in the repository. |
| **STRONGLY SUPPORTED** | Multiple independent observations or primary sources agree, but not every variant was checked. |
| **EXPERIMENTAL** | Observed in a limited sample or inferred from partial evidence; tooling and docs must flag it. |
| **UNKNOWN** | Existence is known, but layout or semantics are not verified here. |
| **UNSUPPORTED** | Claimed elsewhere but not supported by evidence available to this project. |

The authoritative definitions live in
[schemas/resource-formats/registry.json](schemas/resource-formats/registry.json) and
[docs/research/research-methodology.md](docs/research/research-methodology.md).

## Evidence requirements

For a new or changed format claim, include:

- **What was observed:** file names, sizes and SHA-256 hashes of the inputs you examined.
- **How it was observed:** the command or minimal code used, and the tool version.
- **What the primary source says:** UNI2-IM path and line numbers at a named commit, or the
  documentation file and lines.
- **Limits:** what you did *not* verify (other files, variants, platforms, game versions).
- **A reproducible check:** a synthetic test if the layout can be modelled, or an opt-in game test
  if it needs the real installation.

Record experiments in [docs/research/evidence-log.md](docs/research/evidence-log.md) and update
[docs/research/research-status.md](docs/research/research-status.md) when a question is resolved or
opened.

## Adding or changing a format in the registry

1. Edit `schemas/resource-formats/registry.json` (schema version 1).
2. Add or update the per-format metadata JSON next to it. Required keys: `id`, `name`, `category`,
   `confidence`, `summary`, `specification`, `tooling`, `evidence`, `limits`,
   `reconstruction_implied`.
3. Write the specification under `docs/formats/`. Every `spec` path in the registry must exist.
4. `reconstruction_implied` must be `false`. The 0.x line does not support `write` or
   `reconstruct` tooling flags; do not set them to `true` without an implemented, tested writer and
   a separate design review.
5. Registry `tooling` must agree with the metadata: non-empty tooling list when any metadata tooling
   flag is `true`, empty when none is.
6. Run `uni2-mod-doc registry validate --root .` and `uni2-mod-doc docs check --root .`.

## Development workflow

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -t . -v
uni2-mod-doc docs check --root .
uni2-mod-doc registry validate --root .

# Optional: copy .env.example to .env, set UNI2_GAME_DIR to the game's d/ directory,
# source it explicitly (set -a; . ./.env; set +a), then run real-game/CLI/MCP checks
# without repeating the path. Never commit .env.
```

- Supported Python versions: 3.11, 3.12, 3.13. Use the standard library only; CI does not install
  third-party packages.
- Keep read-only tools read-only. New extraction paths must validate bounds, refuse overwrites
  without an explicit force flag, sanitise output names, and write via a temporary file.
- Add tests for every behaviour change. Use synthetic fixtures in `tests/fixtures.py`.
- MCP changes need stdio protocol tests in `tests/test_mcp.py`; skill changes are checked by
  `docs check` and `tests/test_skills.py`; translation changes are checked by `docs check` and
  `tests/test_translations.py`.
- Game-dependent tests are opt-in: set `UNI2_GAME_DIR` to the game's `d/` directory to enable them
  (see `.env.example` and `tests/test_real_game.py`). They must skip cleanly when the variable is
  unset. CLI `archive scan`/`archive extract-path`, the example and the MCP archive tools fall
  back to the same variable when `d_dir` is omitted; explicit paths still override it.
- Keep documentation links relative and valid; `docs check` verifies internal links and complete
  pt-BR/Spanish translations. Every English doc change needs matching mirror updates.

## MCP server and skills

- **MCP tools must wrap existing implemented, tested functions.** Do not expose a format operation
  through MCP before it exists in the library and has tests. Keep tool schemas strict
  (`additionalProperties: false`), bounds explicit, and annotations accurate: read-only tools use
  `readOnlyHint: true`; extraction tools that can write or replace files must not.
- Tool execution failures (missing file, refused overwrite, invalid PAT) are returned as normal
  tool results with `isError: true`; invalid arguments/unknown tools return JSON-RPC `-32602`.
  Keep the stdio loop clean: stdout is protocol-only, diagnostics go to stderr.
- Add or extend subprocess tests in `tests/test_mcp.py` for every new/changed tool, resource or
  argument rule, including negative cases (traversal, overwrite refusal, type/range errors).
  Update [docs/mcp/README.md](docs/mcp/README.md) and the tool count/description in the READMEs.
- **Skills** live at `skills/<id>/SKILL.md`; IDs are lowercase kebab-case, 1–64 characters, and
  match the directory name. Start with frontmatter containing `name` and a single-line
  `description` (at most 1024 characters). Instructions must be actionable, name the MCP/CLI
  commands and link to existing docs with relative paths. Never include game assets, GPL code,
  secrets or instructions to bypass safety checks. Each skill also requires
  `SKILL.pt-BR.md` and `SKILL.es.md` reference translations of the instructions (keeping the same
  relative links valid from the skill directory).
- Only add a skill when it encodes a verified workflow; update [docs/skills/README.md](docs/skills/README.md)
  and `REQUIRED_SKILLS` in `src/uni2_mod_doc/checks.py` when the expected set changes. Add or
  update tests in `tests/test_skills.py`.
- Skills are plain instructions, not permissions. Keep the repository's `opencode.json`
  (`"skills": ["./skills"]`) and mention that other clients can point at the same directory.

## Documentation style

- Primary documentation is in **English**. Every page under `docs/` requires a Brazilian
  Portuguese mirror under `docs/pt-BR/` and a Spanish mirror under `docs/es/`; the root policy
  documents (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) have `*.pt-BR.md` and `*.es.md`
  mirrors, the READMEs use `README.pt-BR.md`/`README.es.md`, and each skill has
  `SKILL.pt-BR.md`/`SKILL.es.md`. English remains authoritative if a translation lags or
  conflicts. `docs check` verifies presence, non-emptiness, non-identical text, no orphan
  translations and link resolution; semantic accuracy still requires human review.
- In translations, keep headings, code blocks, commands, file paths, hashes, identifiers and
  confidence labels (`CONFIRMED`, `STRONGLY SUPPORTED`, `EXPERIMENTAL`, `UNKNOWN`, `UNSUPPORTED`)
  intact. Adapt links to localized root policy files where appropriate (for example
  `../../CONTRIBUTING.pt-BR.md` from a pt-BR page) and keep every relative link valid.
- Cite UNI2-IM source as `src/Path/File.cpp:line` at commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` unless you are documenting another commit (say which).
- Cite UNI2-IM documentation explicitly as `MODDING_GUIDE.md` or `wiki/<Page>.md`, and label it a
  documentation claim.
- Prefer tables and short sections. State limits directly below the claim they qualify.
- Do not paste game file contents, long decompiled code, or large tables of extracted data.

## Reporting documentation/source discrepancies

If UNI2-IM's guide or wiki disagrees with its source, add an entry to
[docs/research/doc-source-discrepancies.md](docs/research/doc-source-discrepancies.md) with both
sides and line numbers, and fix affected pages here. Do not silently pick one side.

## Pull requests

- Keep changes focused and describe the evidence behind them.
- Note the commands you ran and their results.
- For documentation changes, update the English page and both localized mirrors in the same
  change; run `docs check` and the test suite.
- Confirm no game assets or extracted outputs are staged (`git status`).
- By contributing you agree your changes are licensed under the repository's [MIT licence](LICENSE).

## Questions and security

- Open an issue for research questions or documentation gaps.
- Report unsafe extraction behaviour, path traversal or validation bypasses privately as described
  in [SECURITY.md](SECURITY.md).
