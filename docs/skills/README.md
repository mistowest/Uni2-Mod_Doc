# Skills

**Status (since 0.2.0; reference translations in 0.3.0; `UNI2_GAME_DIR` guidance in 0.4.0):** the repository ships four
local Agent Skills under [`skills/`](../../skills). They encode workflows that are
backed by the verified read-only implementation: archive research, PAT inspection,
UNI2-IM add-on reference and contributing to this repository. No skill promises
reconstruction, add-on runtime testing or capabilities that do not exist.

Skills are plain Markdown instructions (`SKILL.md`) loaded on demand by an agent. They
do not execute code, grant permissions or replace the tools: each skill names the
corresponding MCP tools and CLI commands.

## Available skills

| Skill ID | Use it for | Source-backed capabilities |
|---|---|---|
| [`uni2-archive-research`](../../skills/uni2-archive-research/SKILL.md) | Locating, validating and extracting entries from a `d/` directory; planning UNI2-IM File Mod placement. | `archive scan/info/list/extract/extract-path` (env fallback via `UNI2_GAME_DIR`), MCP `archive_*`, index format docs. |
| [`uni2-pat-inspection`](../../skills/uni2-pat-inspection/SKILL.md) | Structural `.pat` inspection, validation, RLE/DDS summary and temporary DDS extraction. | `pat inspect/validate/extract-dds`, MCP `pat_*`, PAT/DDS docs. |
| [`uni2-improvement-mod-addons`](../../skills/uni2-improvement-mod-addons/SKILL.md) | Answering UNI2-IM manifest/module/Lua/native/asset-pack/distribution questions and guiding add-on authoring. | Source-verified UNI2-IM docs pinned to commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, discrepancy log. |
| [`uni2-mod-doc-contributor`](../../skills/uni2-mod-doc-contributor/SKILL.md) | Changing this repository: evidence, registry, docs, tests, MCP tools, skills. | Research methodology, registry contract, checks/tests, evidence log. |

Each skill directory also contains Brazilian Portuguese and Spanish reference copies
(`SKILL.pt-BR.md`, `SKILL.es.md`) for human readers; the agent loader reads the canonical
`SKILL.md` (English). `docs check` requires both translated files and checks their links.
The same skills are described in the localized documentation:
[Português (Brasil)](../pt-BR/skills/README.md) and [Español](../es/skills/README.md).

## Discovery and installation

The repository's [`opencode.json`](../../opencode.json) registers the canonical
`skills/` directory for OpenCode:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["./skills"]
}
```

OpenCode V2 resolves that relative `./skills` path from the **active OpenCode working
directory**, not from the config file, so start OpenCode in the repository root or use an
absolute path in a global config. Other Agent Skills clients that look in
`.claude/skills`, `.agents/skills` or a configured directory can copy or symlink the
`skills/<id>` folders there. The directory form is used so each skill can reference
repository docs via relative paths.

Skill IDs are path-derived, case-sensitive lowercase kebab-case (for example
`uni2-pat-inspection`). The frontmatter carries `name` and `description` for display
and automatic relevance matching; `docs check` enforces both fields, non-empty
instructions and valid directory IDs.

## Using a skill with the MCP server

1. Connect the local MCP server described in [docs/mcp/README.md](../mcp/README.md).
2. Let the agent load the relevant skill by ID, or mention it explicitly.
3. The skill tells the agent which MCP tools to call and which documentation page
   grounds each claim. If MCP is unavailable, it falls back to the equivalent
   `uni2-mod-doc` CLI commands from the repository root.

The MCP server also lists skill Markdown as read-only resources under
`uni2://skills/<id>/SKILL.md` so clients without local skill discovery can read them.

## Authoring rules

- Put a skill in `skills/<id>/SKILL.md`; keep the ID lowercase kebab-case, 1–64
  characters, aligned with the directory name.
- Start with frontmatter containing single-line `name` and `description` (description
  at most 1024 characters) that states when the skill should be used.
- Keep the instructions actionable: rules, workflow, tool names, CLI fallbacks,
  reference links. Use relative Markdown links to existing docs; `docs check` verifies
  them.
- Only describe verified capabilities and preserve confidence labels. Never include
  game assets, extracted data, GPL code, secrets or instructions to bypass safety
  checks.
- Encourage temporary extraction directories and deletion of extracted assets. Do not
  suggest editing the game installation, `d/` archives or UNI2-IM configs as part of
  read-only research.
- Add or update tests when a skill adds a workflow that depends on new tooling; keep
  [docs/skills/README.md](README.md), [docs/mcp/README.md](../mcp/README.md) and the
  root READMEs in sync.

## Validation and limitations

`uni2-mod-doc docs check` runs the skill checks (`missing_skills_dir`, `missing_skill`,
`skill_id_invalid`, `skill_frontmatter_missing`, `skill_description_missing`,
`skill_body_empty`, `missing_skill_translation`, and related codes) together with link,
translation completeness and asset hygiene checks. `tests/test_skills.py` verifies the
repository skills, the OpenCode config and the checker's rejection of malformed skills.

Skills are guidance, not a security boundary: an agent with file or shell access can
still attempt unsafe actions. Permissions and sandboxing belong to the MCP/client
configuration. Runtime behaviour and performance of specific AI clients were not tested
for this release.

## See also

- [MCP server](../mcp/README.md)
- [Research methodology](../research/research-methodology.md)
- [Contributing](../../CONTRIBUTING.md)
- [Security policy](../../SECURITY.md)
