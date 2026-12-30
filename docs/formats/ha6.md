# HA6 data files (`.ha6`)

**Status: UNKNOWN.** `.ha6` files exist in the installed game's archives, but this project has
not verified their internal layout, purpose or relationship to other files.

- Registry metadata: [`ha6.json`](../../schemas/resource-formats/ha6.json)
- Tooling: none (no parser, validator, extractor or writer).

## What is confirmed

- The installed `d/` inventory counts **143** archive entries whose name ends in `.ha6`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- UNI2-IM's wiki uses `data\chr002\chr002.ha6` as an example of a virtual path a File Mod can
  override (`wiki/Replacing-game-files.md`, documentation claim).
- Entries live inside the `d/` archives and can be extracted read-only with
  `uni2-mod-doc archive extract` once located through an index scan. Extraction is byte-for-byte
  copy; it does not interpret the file.

## What is not known

- Whether `.ha6` is a container, bytecode, table, encrypted/compressed data or plain text.
- Its header/magic, endianness, section structure, versioning and checksums.
- Whether it is character-specific, shared, or referenced by `data/` tables (`.csv`, `.txt`).
- How UNI2-IM patches that touch character data treat `.ha6` files.
- Whether a modified `.ha6` would be accepted by the game (reconstruction is not claimed).

Community projects (for example Fatih120/undernightinbirth and Zanaylo/Hantei-kun) are listed
as **leads only** in [sources.md](../research/sources.md). No code or assets from them were
imported, and their licences were not confirmed.

## How to investigate (planned, read-only)

1. Extract a small sample of `.ha6` entries to a temporary directory outside the repository,
   recording sizes and SHA-256 hashes (aggregate statistics only in the evidence log).
2. Inspect header bytes and size distributions; compare files across characters and languages.
3. Check UNI2-IM's source for readers/writers of these paths, if any, and cite exact lines.
4. Only if the structure is verified on multiple files should a format page, registry entry
   update and parser be added.

Tracked as Q-06 in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003
- `wiki/Replacing-game-files.md` (documentation claim)
- `schemas/resource-formats/ha6.json`
