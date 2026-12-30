# Data archive index (`d/`)

The game keeps most resources in a folder named `d/`. It contains large archive files with
scrambled names and small **index files** that describe which folders and files live inside each
archive, with byte offsets and sizes. UNI2-IM reads these indexes in
`src/Game/Files/GameArchive.cpp`; this project's `archive.py` is an independent implementation
of the same layout with stricter validation.

**Confidence:** CONFIRMED for the layout, size equation, lookup rules, installed-game counts and
recorded field correlations (see [evidence-log.md](../research/evidence-log.md) E-003, E-010).
**UNKNOWN** for the intended semantics of the correlated dwords, entry `field0`/`field4`, and
why folder suffix collisions exist.

- Registry metadata: [`data-archive-index.json`](../../schemas/resource-formats/data-archive-index.json)
- Source: `src/Game/Files/GameArchive.cpp:13-331` at UNI2-IM commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`

## Layout

All integers are little-endian. Names are NUL-padded fixed-width byte fields; the installed
game uses printable ASCII.

### Header (64 bytes)

| Offset | Size | Field | Notes |
|---:|---:|---|---|
| 0 | 4 | `folder_count` | Must be 1..20,000 in UNI2-IM (`GameArchive.cpp:135-139`). |
| 4 | 4 | `file_count` | Must be 1..200,000 (`:136-139`). |
| 8 | 4 | `dword8` (semantics unknown) | Equals the referenced archive size and the sum of entry sizes in 27/27 indexes; intended meaning **UNKNOWN** (E-010). |
| 12 | 52 | `archive_name` | Plain file name of the archive next to the index; NUL-padded; must be printable (`:146-152`). |

### Folder records (`folder_count` × 128 bytes)

| Offset (relative) | Size | Field | Notes |
|---:|---:|---|---|
| 0 | 4 | `entry_count` | Number of entry records that follow for this folder. |
| 4 | 4 | `dword4` (semantics unknown) | Equals the cumulative entry count before this folder in 1,126/1,126 folders (E-010). |
| 8 | 4 | `dword8` (semantics unknown) | Follows `u8[0] = 0; u8[i] = (u8[i-1] + start_offset_i) mod 2^32`, where `start_offset_i` is the sum of entry sizes in earlier folders, in 1,126/1,126 folders (E-010). |
| 12 | 116 | `name` | Folder path, for example `grpdat\System`; NUL-padded. |

### Entry records (`file_count` × 80 or 64 bytes)

UNI2-IM accepts entry record sizes 80 and 64 (`kEntrySizes`, `:19`); the record size is inferred
from the exact file-size equation, not stored in the file. The name field is 64 bytes for
80-byte records and 48 bytes for 64-byte records (`nameBytes = entryBytes - 16`, `:17,154`).

| Offset (relative) | Size | Field | Notes |
|---:|---:|---|---|
| 0 | 4 | `field0` | Always 0 in the installed game's 20,188 entries; not interpreted. |
| 4 | 4 | `field4` | Often equals a DDS surface size (e.g. 4,194,432 or 262,272); not interpreted. |
| 8 | 4 | `size` | Payload size in bytes. |
| 12 | 4 | `offset` | Payload offset in the referenced archive. |
| 16 | 64 or 48 | `name` | File name within the folder; NUL-padded. |

Entries are stored grouped by folder: `entry_count` records for folder 0, then for folder 1,
and so on.

### Exact size equation

An index file is accepted only if its byte length equals exactly one of:

```text
64 + folder_count * 128 + file_count * 80
64 + folder_count * 128 + file_count * 64
```

This is `EntrySizeFor` in `GameArchive.cpp:62-74`, checked at `:141-144`. The installed game has
only 80-byte records across all 27 indexes.

## What UNI2-IM does when reading

Source: `src/Game/Files/GameArchive.cpp:78-200`.

- It scans every non-directory file in `d/` no larger than 32 MiB, reads at least 64 bytes and
  offers it to `TakeIndex`; files that fail the checks are silently skipped (`:95-108`).
- An index is accepted when: size ≥ 64; folder/file counts are in range; the exact size equation
  holds; `archive_name` is non-empty printable ASCII; and the referenced archive exists in `d/`
  (`:130-152`).
- UNI2-IM reads each folder's `entry_count` and then reads that many entry records, capping the
  total at the header `file_count` (`:179-197`). It does **not** check that folder counts sum to
  `file_count`, that parsing consumes the whole file, or that entries lie inside the archive.
- Entries with `size == 0` or an empty name are ignored (`:192-193`).
- The folder's third dword (`unknown` at +8 of the folder record) and the header dword at +8 are
  read nowhere in the parsing path and are not interpreted here.

### Lookup semantics

`GameArchive::Find` (`GameArchive.cpp:227-249`):

1. Try folders whose name equals the requested folder **case-insensitively**; within the folder,
   compare file names case-insensitively (`:213-225,230-237`).
2. If no exact folder matched, try folders whose name **ends with** the requested folder text,
   case-insensitively, in index order (`EndsWithNoCase`, `:202-211,239-246`).
3. Return the first match.

`FolderFor` (used by `List`) uses only the suffix test (`:202-211,260-276`). `ReadHead` seeks to
`entry.offset`, reads `min(entry.size, limit)` bytes and reports the full entry size
(`:284-322`). The read path does not validate that `offset + size` fits the archive; a truncated
archive read fails via `fread`.

## Installed-game evidence (E-003)

Scan of the research installation's `d/` with `archive scan`:

| Metric | Value |
|---|---|
| Files in `d/` | 111 |
| Total bytes | 16,262,962,472 |
| Indexes found / valid | 27 / 27 |
| Non-index files skipped | 84 |
| Folders | 1,126 |
| Entries | 20,188 |
| Declared entry bytes | 16,092,311,770 |
| Entry record sizes observed | `[80]` only |
| Index file sizes | 272 – 574,128 bytes |
| Errors / warnings | 0 / 0 |

Top-level folder entry counts and extension counts are tabulated in
[evidence-log.md](../research/evidence-log.md) E-003. The seven `.fbx` entries are under
`bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` and `bg\bg090`.

## Extra field correlations (E-010)

Read-only statistical analysis of all 27 installed indexes (1,126 folders, 20,188 entries)
established these arithmetic relations; the intended meaning of the fields remains **UNKNOWN**:

- Header dword at +8 equals both the archive file size and the sum of entry sizes in 27/27
  indexes (range 124 – 2,046,465,225 bytes).
- Folder dword at +4 equals the cumulative entry count before that folder in 1,126/1,126 folders.
- Folder dword at +8 follows the cumulative-offset recurrence above in 1,126/1,126 folders.
- Folder entry regions are contiguous with zero gaps and no overlaps in all indexes; the first
  folder starts at archive offset 0 in 27/27 indexes.
- Exact duplicate folder groups: 0. Suffix-collision groups: 210 (group sizes 2→4, 9→147, 10→2,
  18→29, 29→28). Eight language-prefixed trees (`___English` … `___T_Chinese`) each have 73
  folders. 1,239 file names occur in more than one folder (most frequent `winmes.csv`, 224).
- Entry `field0` (always 0) and `field4` (often a DDS surface size) remain uninterpreted.

## Our reader and its extra checks

`src/uni2_mod_doc/archive.py` implements the same header, folder and entry layout, plus checks
that UNI2-IM does not perform:

- Index limit 32 MiB, folder limit 20,000, file limit 200,000 (same constants as source).
- Folder `entry_count` values must sum to the header `file_count`
  (`archive_integrity` error otherwise).
- Parsing must consume the file exactly; trailing bytes are rejected.
- The referenced archive must exist; every entry must satisfy `offset + size <= archive_size`
  (otherwise an `entry_out_of_bounds` error).
- Archive names and index names must be plain printable ASCII names without separators, drive
  colons or `.`/`..`; this is stricter than UNI2-IM's printable-name check.
- Extraction refuses entries with an empty name or zero size (UNI2-IM ignores them), refuses to
  overwrite without `--force`, refuses to write over the source archive, and writes through a
  `.part` temp file with `os.replace`.
- `extract-path` normalises `/` to `\`, rejects absolute paths, drive colons, control
  characters, empty segments and `.`/`..` segments, and searches valid indexes in sorted index
  file name order. It does not claim to reproduce UNI2-IM's global folder order across archives.

## Commands

```bash
# Validate every index in a d/ directory (read-only)
uni2-mod-doc archive scan "/path/to/game/d"
uni2-mod-doc archive scan "/path/to/game/d" --json --indexes

# Optional: omit d_dir after setting UNI2_GAME_DIR (see .env.example)
uni2-mod-doc archive scan --json --indexes
uni2-mod-doc archive extract-path 'grpdat/Announce/round_d00.pat' /tmp/uni2/round_d00.pat

# Inspect one index
uni2-mod-doc archive info "/path/to/game/d/<index-file>"
uni2-mod-doc archive info "/path/to/game/d/<index-file>" --entries --json
uni2-mod-doc archive list "/path/to/game/d/<index-file>" --folder 'grpdat\System'

# Extract one entry to an explicit path outside the repository
uni2-mod-doc archive extract "/path/to/game/d/<index-file>" 'grpdat\System' sys_combo00.pat /tmp/uni2/sys_combo00.pat
uni2-mod-doc archive extract-path "/path/to/game/d" 'grpdat/Announce/round_d00.pat' /tmp/uni2/round_d00.pat
```

Extraction prints the bytes written and SHA-256 of the extracted entry. Outputs are game
assets: keep them outside the repository.

## Limits and open questions

- The arithmetic relations for header dword +8 and folder dwords +4/+8 are **CONFIRMED** for the
  installed 27 indexes; their intended semantics remain **UNKNOWN** (Q-12). Entry `field0`/`field4`
  remain uninterpreted.
- The 64-byte entry variant is accepted by source but was not observed in the installed game.
- The suffix folder lookup can match a different folder if one folder name is a suffix of
  another; 210 suffix-collision groups were observed and the practical impact is **UNKNOWN**
  (Q-13).
- Windows case-insensitive filesystem edge cases and other game builds were not tested.

## Sources

- `src/Game/Files/GameArchive.cpp:13-331` (UNI2-IM commit `0fb16f9d...`)
- `docs/research/evidence-log.md` E-002, E-003, E-010
- `schemas/resource-formats/data-archive-index.json`
