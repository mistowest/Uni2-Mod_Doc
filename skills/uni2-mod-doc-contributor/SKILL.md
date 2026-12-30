---
name: uni2-mod-doc-contributor
description: Contribute evidence-backed documentation, registry metadata, tools, MCP tools or skills to the Uni2-Mod_Doc repository. Use when modifying this repository, adding a format or research finding, or running its checks; enforces confidence labels, source citations, asset hygiene and tests.
---

# Uni2-Mod_Doc Contributor Workflow

Use this skill when changing the Uni2-Mod_Doc repository itself: docs, format registry,
CLI/library code, MCP server tools, skills, tests or CI.

## Non-negotiable rules

- **Evidence over assumptions.** Label claims CONFIRMED, STRONGLY SUPPORTED,
  EXPERIMENTAL, UNKNOWN or UNSUPPORTED and cite the source (game file, UNI2-IM path and
  line at the pinned commit, or an experiment). Read
  [research-methodology.md](../../docs/research/research-methodology.md).
- **Never claim extraction is reconstruction.** No writer/reconstruction tooling or
  claim without passing the gates in
  [readiness-matrix.md](../../docs/reconstruction/readiness-matrix.md) and recording
  evidence in [evidence-log.md](../../docs/research/evidence-log.md).
- **No game assets or GPL code.** Do not commit `.pat`, `.dds`, `.wav`, `.ha6`, `.pal`,
  `.fbx`, `.exe`, `.dll`, `.zip`, `.dat`, `.d`, images or extracted data, and do not
  copy UNI2-IM GPL source into this MIT repository. Use synthetic fixtures and keep
  extracted samples in `/tmp` or `%TEMP%`.
- **Respect the registry contract.** Every format metadata file needs evidence, limits,
  `reconstruction_implied: false` and tooling flags matching registry entries; see
  [CONTRIBUTING.md](../../CONTRIBUTING.md) and [SECURITY.md](../../SECURITY.md).
- **Record discrepancies** between UNI2-IM docs and source in
  [doc-source-discrepancies.md](../../docs/research/doc-source-discrepancies.md), and
  open questions in [open-questions.md](../../docs/research/open-questions.md).

## Workflow

1. **Inspect the current state** (`git status`, relevant docs/source/tests) and read the
   evidence log. Do not overwrite unrelated work.
2. **Add or update evidence** before drawing conclusions. For source citations, verify
   the pinned UNI2-IM commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`; for game
   observations, record counts and hashes only, never assets.
3. **Update the registry and readiness matrix** if format capabilities changed. A new
   MCP tool must wrap an implemented, tested function; never advertise unimplemented
   capabilities.
4. **Add tests with the implementation**:
   - library/CLI tests: `tests/test_*.py`, standard-library `unittest` only;
   - real-game checks must be opt-in via `UNI2_GAME_DIR` (see `.env.example`) and skip cleanly;
   - MCP changes need stdio protocol tests in `tests/test_mcp.py`;
   - skills need valid frontmatter/description under `skills/<id>/SKILL.md` (checked by
     `docs check`) and useful relative links.
5. **Run all checks** from the repository root:
   ```bash
   PYTHONPATH=src python3 -m unittest discover -s tests -t . -v
   PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .
   PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .
   ```
   Optionally source `.env` with `UNI2_GAME_DIR` set and run the real-game tests or
   `python3 examples/inspect_installation.py` without repeating the game path (an explicit
   path argument still works and overrides the environment variable).
6. **Document changes**: update affected pages under `docs/`, the relevant skill if
   workflow changes, [CHANGELOG.md](../../CHANGELOG.md), [ROADMAP.md](../../ROADMAP.md)
   and the evidence log for new verified runs. Update the MCP/skills pages when adding
   tools or skills: [MCP server](../../docs/mcp/README.md),
   [skills](../../docs/skills/README.md).

## Reference map

- [Research methodology](../../docs/research/research-methodology.md)
- [Research status](../../docs/research/research-status.md)
- [Evidence log](../../docs/research/evidence-log.md)
- [MCP server guide](../../docs/mcp/README.md)
- [Skills guide](../../docs/skills/README.md)
- [Troubleshooting](../../docs/troubleshooting/README.md)
