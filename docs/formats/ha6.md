# HA6 data files (`.ha6`)

**Status: UNKNOWN.** `.ha6` files exist in the installed game's archives, and a 0.4.0 read-only
survey recorded a shared prefix and raw tag-byte occurrences (E-019). The complete layout,
purpose, field meanings and runtime relationship to other files are **not** verified, so the
registry entry remains `unknown` with no tooling.

- Registry metadata: [`ha6.json`](../../schemas/resource-formats/ha6.json)
- Tooling: none (no parser, validator, extractor or writer).

## Structural observations (E-019)

- **143** archive entries end in `.ha6` (18,944,168 bytes; min 14,304, max 664,080; extensions
  as stored: `HA6` 2, `ha6` 141); all 143 have unique SHA-256 hashes.
- Families: `data` 3 files (515,293 B), `edit_chr` 28 (405,640), `csel_chr` 28 (447,968), `chr`
  28 (14,346,605), `chr_temp` 28 (2,731,498), `ava_chr` 28 (497,164).
- All 143 share an exact 49-byte prefix: ASCII `Hantei6DataFile` (15 bytes) + 17 NUL bytes to
  offset 32, `_STR` + LE u32 `1000` at 32–40, `PSTR` + u32 `0` at 40–48, followed by byte `P`.
- Raw byte substring presence (not a grammar; `PSTR` also occurs inside `PENDPSTR`): all 143
  contain `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED`;
  `AFOF` 142; `ASSM` 116, `AFF1` 116, `ASVX` 71, `AFD3` 62, `HRNM` 60, `FSNH` 60, `HRNS` 57,
  `AFJC` 57, `AFJH` 57. All 28 `edit_chr` files contain `PSTR`, `AFGX` and `AFOF`.
- UNI2-IM `src/Game/Customize/CgImage.cpp:380-459` byte-scans `edit_chrNNN.ha6` for `PSTR`
  (skips 8 bytes), `AFGX` (skips 16 bytes, reads three i32 fields) and `AFOF` (skips 12 bytes,
  reads two offset i32 values). `PatchLibrary.cpp:25-37,270`, `PatchDigest.cpp:14`,
  `AddedCharacters.cpp:18` and `ModLayout.cpp:18` also reference `.ha6` paths.
- `uni2.exe` contains the ASCII token `Hantei6DataFile` once and several tag tokens (E-020).
  Token presence is binary-string evidence only and does not prove runtime use.

The entries live inside the `d/` archives and can be extracted read-only with
`uni2-mod-doc archive extract` once located through an index scan. Extraction is byte-for-byte
copy; it does not interpret the file.

## What is not known

- The complete grammar, section structure, endianness (beyond the observed LE fields), versioning
  and checksums.
- Whether `.ha6` is a container, bytecode, table, encrypted/compressed data or a mix; what the
  raw tag strings mean and how the fields scanned by `CgImage.cpp` are used at runtime.
- Whether it is character-specific, shared, or referenced by `data/` tables (`.csv`, `.txt`).
- How UNI2-IM patches that touch character data treat `.ha6` files beyond the `CgImage.cpp` scan.
- Whether a modified `.ha6` would be accepted by the game (reconstruction is not claimed).

Community projects (for example Fatih120/undernightinbirth and Zanaylo/Hantei-kun) are listed
as **leads only** in [sources.md](../research/sources.md). No code or assets from them were
imported, and their licences were not confirmed.

## Remaining work (read-only)

1. Instrument the tag/newline structure only if a parser model can be grounded in source or
   controlled experiments; keep aggregate statistics only in the evidence log.
2. Audit the callers of `.ha6` paths in UNI2-IM and the game's data tables, citing exact lines.
3. Only if the structure is verified on multiple files should a format page/registry confidence
   change or a parser be added; runtime semantics require controlled in-game tests.

Tracked as Q-06 in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003, E-019, E-020
- `src/Game/Customize/CgImage.cpp:380-459`
- `wiki/Replacing-game-files.md` (documentation claim)
- `schemas/resource-formats/ha6.json`
