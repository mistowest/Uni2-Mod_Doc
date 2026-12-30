---
name: uni2-improvement-mod-addons
description: Answer questions and guide authoring for UNI2-Improvement-Mod (UNI2-IM) add-ons, modules, File Mods, asset packs, Lua/native APIs, packaging and updates using source-verified documentation pinned to v1.1.4. Use when working with UNI2-IM internals, addon.ini, Modules.ini, uni2 Lua calls or native add-on API; never invent untested API contracts.
---

# UNI2-IM Add-ons and Integration Reference

Use this skill when a task touches UNI2-Improvement-Mod: add-on manifests, Lua or
native add-ons, the 14 feature modules, asset packs (`BasePals`, `Patches`,
`StageIcons`, `Shaders`), File Mods, `repo.txt`, updates or release packaging.

## Evidence rules

- The pinned source of truth is `Zanaylo/UNI2-Improvement-Mod` at commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). Citations in the docs use paths
  relative to that repository.
- UNI2-IM's `MODDING_GUIDE.md` and `wiki/` are **claims**, not proof. The docs record
  disagreements in [doc-source-discrepancies.md](../../docs/research/doc-source-discrepancies.md)
  — for example the native API is **version 7** in source, not the v2 shown in the
  guide (D-01), and the Lua reference omits several registered functions (D-02).
- Names and table membership of Lua bindings are audited; argument types, return
  contracts, threading and some event semantics are **UNKNOWN** unless the docs say
  otherwise. Do not present guessed signatures as fact.
- UNI2-IM is **GPL-3.0**; this repository is MIT and does not copy GPL code or headers.
  When discussing native add-ons, direct the user to obtain `AddonApi.h` from UNI2-IM and
  respect its licence.
- Runtime behaviour was audited from source, not reproduced on Windows here. Label
  Windows-specific runtime claims clearly.

## Workflow

1. **Identify the area** and search/read the relevant page with the MCP tools
   `docs_search` / `docs_read` or from `docs/improvement-mod/`:
   - Add-on folder, `addon.ini` keys, loading and reload rules:
     [addons.md](../../docs/improvement-mod/addons.md).
   - Module keys, fresh-vs-repaired defaults, streamer mode and transient enabling:
     [modules.md](../../docs/improvement-mod/modules.md).
   - File Mod roots/layers, `mod.ini` and pack discovery:
     [file-mods.md](../../docs/improvement-mod/file-mods.md).
   - Asset folders and validation:
     [asset-packs.md](../../docs/improvement-mod/asset-packs.md).
   - Lua global `uni2` tables and caveats:
     [lua-api.md](../../docs/improvement-mod/lua-api.md).
   - Native API v7 exports/host struct and illustrative skeleton:
     [native-api.md](../../docs/improvement-mod/native-api.md).
   - Store, `repo.txt`, manifests, checksums, updates and packaging:
     [distribution-and-updates.md](../../docs/improvement-mod/distribution-and-updates.md).
   - Practical author checklist and discrepancy table:
     [addon-development/README.md](../../docs/addon-development/README.md).
2. **Answer with source-grounded specifics**: quote manifest keys, module tokens,
   paths, limits and source line references from the docs. If a detail is not documented
   or was not audited, say **UNKNOWN** and explain how to verify it against the pinned
   source or a controlled Windows test.
3. **Flag known traps** proactively: `Assets = ...` is display-only (D-04); disabling an
   add-on does not rewrite `Modules.ini` (D-05); GitHub installs need a release manifest
   and ZIP, not a branch zipball (D-06); `addons/catalog.json` is packaging input, not the
   live store catalog (D-07); direct downloads require ZIP and show an unsigned warning
   (D-11); module activation happens before the startup freeze; streamer mode suppresses
   eight modules.
4. **For authoring requests**, follow
   [the add-on development guide](../../docs/addon-development/README.md): minimal
   manifest, folder layout, x86 DLL requirements, Lua safety limits and a testing
   checklist. Do not claim an add-on works without a runtime test. Do not generate or
   request game assets to bundle.

## Reference map

- [UNI2-IM overview](../../docs/improvement-mod/overview.md)
- [Documentation/source discrepancies](../../docs/research/doc-source-discrepancies.md)
- [Project research status](../../docs/research/research-status.md)
- [MCP server](../../docs/mcp/README.md)
