# Research status

Snapshot for release 0.3.0 (2026-12-30). UNI2-IM facts are pinned to commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); game facts to Steam build `26038165`
(`uni2.exe` SHA-256 `0c3e8642…ce4d2ba`). Full experiments are in
[evidence-log.md](evidence-log.md).

## Summary by area

| Area | Confidence | What is verified | What is not |
|---|---|---|---|
| `d/` archive index layout | **CONFIRMED** | Header (64 B), folders (128 B), entries (80 B in all 27 installed indexes; 64 B variant in source), exact size equation, archive existence check, name/entry lookup rules, field offsets. | Meaning of header dword at +8, folder dwords at +4/+8, entry dwords at +0/+4. |
| `d/` scanner and extraction | **CONFIRMED** | Full installed `d/` scan on Linux and on Windows Python 3.13.5 under Wine 10: 27 indexes, 1,126 folders, 20,188 entries, zero errors/warnings; extraction of three entries reproduces declared sizes and hashes; example and MCP scan match on both (E-003, E-004, E-008). | Native Windows case-insensitive filesystem edge cases; archives other than the installed build. |
| `PAniDataFile` structure (PatReader subset) | **CONFIRMED** (structural subset) | Signature, body offset `0x20`, `_STR`, `P_ST`/`PANA` patterns and sprite tags, `PPST` parts, `PGST`/`PGNM`/`PGT2` atlases, `_END`. Three real files parse with zero issues. | Unknown tags skipped by resynchronisation; meaning of many sprite/part tags; full grammar; animation timing; 588 other `.pat` entries not examined in depth. |
| PAT atlas RLE | **CONFIRMED** | Literal and `0x00 value count` run decoding; zero-filled output; all four RLE atlases in the sample decode to exactly `plainLen` bytes and consume their full stream. | Encoder/round-trip; streams with trailing bytes; behaviour for count 0 across all files. |
| DDS payloads from PAT atlases | **CONFIRMED** | 128-byte DDS header + surface; ARGB (format 21) and DXT5 observed; headers match atlas dimensions and expected surface size. | Pixel decoding, mipmaps, loose DDS files in stage folders, writing DDS. |
| `.ha6` | **UNKNOWN** | 143 archive entries end in `.ha6`. | Everything else: layout, relation to scripts/character data, whether it is a container. |
| `.pal` | **UNKNOWN** | 114 archive entries end in `.pal`; UNI2-IM has palette features and PNG-based `BasePals` assets. | Binary layout, relationship to `BasePals`, effect colours, palette sharing protocol. |
| Stage model `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (UNI2-IM wiki claims exist) | Stage entries exist under `bg\bgNNN` in archives, including `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `.pat` and `.dds`; 7 `.fbx` entries. | Whether the wiki's container description is accurate; conversion; runtime behaviour. |
| Audio entries and sound packs | **UNKNOWN** for binary formats | 11,907 `.wav` entries in `d/`; UNI2-IM's wiki describes Ogg Vorbis substitution and sound packs. | Container/codec details, exact substitution rules from source, conversion pipeline. |
| UNI2-IM native add-on API | **CONFIRMED** (source) | `UNI2_ADDON_API_VERSION 7u`, exports, `Uni2AddonHost` fields, loading sequence, containment checks. | Runtime behaviour of individual callbacks; Windows ABI testing. |
| UNI2-IM Lua API | **CONFIRMED** (source registrations) | Global `uni2` table, root functions and subtables registered across `LuaBindings*.cpp` files. | Semantics of every function; arguments/returns beyond names; discrepancies with guide noted. |
| UNI2-IM feature modules | **CONFIRMED** (source) | 14 module keys, summaries, repair defaults, fresh-install defaults, activation by add-ons, freeze semantics. | Runtime effect of each module beyond its catalogue summary. |
| UNI2-IM manifests | **CONFIRMED** (source) | `addon.ini` keys and ID rules; `mod.ini` keys and list fields; manifest/catalog file names and roles. | How all fields are used in every UI path. |
| UNI2-IM file-mod layering | **CONFIRMED** (source) | Order of layers in `ModFiles::Rebuild`; roots for Mods, Packs, zip cache, generated files. | Runtime verification of each layer; Windows path normalisation edge cases. |
| UNI2-IM asset packs | **CONFIRMED** (source) | Directory conventions and lookup order for `BasePals`, `Patches`, `StageIcons`; `Shaders` seeding/runtime scan. | Actual rendered results; binary formats of `.pack` files. |
| UNI2-IM distribution/updates | **CONFIRMED** (source) | Manifest formats, catalog flow, trusted-host and checksum rules, updater allowlist/rollback, packaging scripts. | Network behaviour (WinINet redirects/TLS), GitHub API limits, Windows file locking, release attestation reality. |
| Community claims | **UNSUPPORTED / UNKNOWN** | Leads identified: Hantei-kun (`.pal`), inbirth.wiki.gg (portrait gallery), UNI2-IM wiki format notes. | Not independently verified; no code or assets used. |
| MCP server and Skills (this project) | **CONFIRMED** (this project) | Local stdio MCP server exposing 15 tools and read-only `docs/`/`skills/` resources; four `SKILL.md` skills validated by `docs check`; protocol, bounds and traversal tests run over real subprocesses on Linux and Windows Python 3.13.5 under Wine 10 (E-007, E-008). | No new format knowledge, no writers, no pixels or runtime behaviour; not tested in a GUI MCP/OpenCode session, native Windows or in-game UNI2-IM runtime; skill text not model-evaluated. |
| Localized documentation (this project) | **CONFIRMED** (this project) | Complete pt-BR and Spanish mirrors of every page under `docs/`, localized root policy docs (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) and skill reference copies (`SKILL.pt-BR.md`, `SKILL.es.md`); completeness, non-empty text and links checked by `docs check` and tests (E-009). | Translation drift after future English edits; no external native-speaker review or automated semantic-equivalence check. |

## Toolkit coverage (verified by tests and real files)

| Capability | Command | Status |
|---|---|---|
| Scan `d/` indexes | `uni2-mod-doc archive scan <d_dir>` | Implemented; verified on installed game (0 errors, 0 warnings). |
| Inspect one index | `archive info`, `archive list` | Implemented; synthetic + real. |
| Extract one archive entry | `archive extract`, `archive extract-path` | Implemented; verified on 3 real entries; safe overwrite/bounds/path rules tested. |
| Inspect / validate `.pat` | `pat inspect`, `pat validate` | Implemented; verified on 3 real files. |
| Extract PAT atlas DDS | `pat extract-dds` | Implemented; verified on 3 real files (7 DDS payloads, 4 from RLE). |
| Decode RLE | `pat.rle_decode` | Implemented; tested with synthetic and real streams. |
| Registry validation | `registry list`, `registry validate` | Implemented; tested. |
| Repository docs/hygiene check | `docs check` | Implemented; tested; now also validates skills, `opencode.json` presence and complete pt-BR/Spanish translations with valid links. |
| MCP server over stdio | `mcp serve --root .` | Implemented (0.2.0); 15 tools + `uni2://docs/` and `uni2://skills/` resources; subprocess protocol tests; 13 read-only, 2 explicit-output extractors; verified on Linux and Windows Python 3.13.5 via Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Four skills implemented (0.2.0), with pt-BR/es reference copies (0.3.0); frontmatter/body validated by `docs check` and `tests/test_skills.py`; registered via `opencode.json`. |
| Documentation translations | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Complete mirrors added (0.3.0); translation completeness and links verified by `docs check` and tests. |
| Write / repack / encode / convert | — | Not implemented; gated (see [ROADMAP.md](../../ROADMAP.md)). |

## Recent changes in status

- **2026-12-30 (0.3.0):** Complete Brazilian Portuguese and Spanish documentation mirrors
  (`docs/pt-BR/`, `docs/es/`), localized root policy documents and skill reference translations,
  plus translation completeness checks. The toolkit/CLI/MCP/translation suite (34 tests) and real-game checks
  were also executed with Windows Python 3.13.5 under Wine 10 (E-008); native Windows and in-game
  UNI2-IM runtime remain untested.
- **2026-12-30 (0.2.0):** Local stdio MCP server and four Agent Skills added on top of the
  verified read-only functions; no new format claims. Tool list, resources, protocol handshake,
  bounds/path protections and all 15 tools are exercised by `tests/test_mcp.py`; skill structure is
  checked by `docs check` and `tests/test_skills.py`.
- **2026-12-30 (0.1.0):** Foundation established. Archive and PAT readers verified against the installed
  game; UNI2-IM source audit completed for API v7, modules, manifests, Lua bindings, asset packs
  and distribution; guide/source discrepancies documented.
- Earlier working assumptions that turned out wrong (now corrected in docs):
  - `MODDING_GUIDE.md`'s native API v2 is stale; the source defines v7.
  - The module list in `MODDING_GUIDE.md` is incomplete (7 of 14 keys).
  - `Assets = ...` in `addon.ini` is display-only; asset discovery is by directory convention.

## Confidence in the foundation itself

The toolkit's behaviour on the verified subset is covered by synthetic/repository tests plus
2 opt-in real-game tests (skipped when `UNI2_GAME_DIR` is unset) and recorded real-file runs; the
same suite also passes with Windows Python 3.13.5 under Wine 10 (E-008). Translation completeness
is validated mechanically; prose accuracy relies on review against the English source. The MCP
server reuses the same tested functions and adds protocol/traversal/bounds tests; the skills
are instructions validated structurally, not independently executed by a model in CI. The main
residual risk is **coverage**: only 3 of 591 `.pat` entries and none of the unverified formats
were examined in depth. The next research step is a read-only PAT tag census across all `.pat`
entries to find tags and edge cases outside the `PatReader` subset.

See [open-questions.md](open-questions.md) for the backlog and
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) for what each gap
means for rebuilding resources.
