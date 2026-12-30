# Extraction workflow

The `uni2-mod-doc` toolkit can extract individual entries from `d/` archives and atlas DDS
payloads from `.pat` files. Extraction is **read-only with respect to the game** and always
writes to a path you choose.

**Confidence:** CONFIRMED (this project) — the behaviours below are implemented in
`src/uni2_mod_doc/archive.py`, `src/uni2_mod_doc/pat.py`, `src/uni2_mod_doc/cli.py` and the MCP
tools in `src/uni2_mod_doc/mcp.py`, and covered by synthetic tests plus real-file runs on Linux
and on Windows Python 3.13.5 under Wine 10 (evidence-log E-004, E-006, E-007, E-008).

> **Extraction is not reconstruction.** Getting a file or texture out of the game says nothing
> about whether the game will accept a modified or rebuilt version. See
> [reconstruction/README.md](../reconstruction/README.md).

## Rules

1. **Never extract into the repository.** Extracted `.pat`, `.dds`, `.wav`, `.ha6`, `.pal`,
   `.fbx` and other game files are copyrighted assets. Use a temporary directory such as
   `/tmp/uni2-work` or `%TEMP%\uni2-work` and delete it when done.
2. **Never write into the game installation.** The toolkit only reads `d/` and writes to the
   output path argument. Do not pass a path inside `d/` as output.
3. **Hash what you extract** when recording evidence. `archive extract` prints the byte count and
   SHA-256; `pat extract-dds` reports the same per atlas.
4. **Record only metadata** (counts, hashes, sizes, field values) in this repository, never
   payloads or screenshots containing game art.
5. **Respect licences.** UNI2-IM is GPL-3.0; community tools are leads only until their licences
   are confirmed.

## Step-by-step

```bash
# Optional convenience: copy .env.example to .env, set UNI2_GAME_DIR to the d/ path,
# then source it explicitly (the toolkit never loads .env automatically):
cp .env.example .env
# edit .env, then:
set -a; . ./.env; set +a
export WORK="/tmp/uni2-work"
mkdir -p "$WORK"

# 1. Validate the installation's indexes (read-only; d_dir defaults to UNI2_GAME_DIR)
uni2-mod-doc archive scan

# 2. Find an index and folder. Example: sys_combo00.pat lives in grpdat\System
#    (use `archive scan --indexes --json` or `archive list` to locate files)
uni2-mod-doc archive scan --indexes --json > "$WORK/scan.json"

# 3. Extract one entry by virtual path across indexes (d_dir omitted via UNI2_GAME_DIR)
uni2-mod-doc archive extract-path 'grpdat/System/sys_combo00.pat' "$WORK/sys_combo00.pat"

# 4. Inspect and validate the .pat structure
uni2-mod-doc pat inspect "$WORK/sys_combo00.pat"
uni2-mod-doc pat validate "$WORK/sys_combo00.pat"

# 5. Extract atlas DDS payloads to the temporary directory
uni2-mod-doc pat extract-dds "$WORK/sys_combo00.pat" "$WORK/sys_combo00-dds"

# 6. When done, remove extracted assets
rm -rf "$WORK"
```

An explicit path argument still works and overrides `UNI2_GAME_DIR`:

```bash
uni2-mod-doc archive scan "/path/to/game/d"
uni2-mod-doc archive extract-path "/path/to/game/d" 'grpdat/System/sys_combo00.pat' "$WORK/sys_combo00.pat"
```

For an explicit index file (name visible in `scan --indexes`):

```bash
uni2-mod-doc archive info "$UNI2_GAME_DIR/<index-file>" --entries
uni2-mod-doc archive extract "$UNI2_GAME_DIR/<index-file>" 'grpdat\System' sys_combo00.pat "$WORK/sys_combo00.pat"
```

## Command reference

| Command | Reads | Writes | Notes |
|---|---|---|---|
| `archive scan [d_dir] [--json] [--indexes]` | all files in `d/` up to 32 MiB | nothing | Validates indexes, archive existence and entry bounds. `d_dir` defaults to `UNI2_GAME_DIR`. |
| `archive info <index_file> [--entries] [--json]` | one index and its archive metadata | nothing | Shows header/folders/entries and issues. |
| `archive list <index_file> [--folder F] [--json]` | one index | nothing | Lists folders or entries in a folder. |
| `archive extract <index_file> <folder> <file> <output> [--force] [--json]` | index + archive entry | `<output>` | Refuses overwrite without `--force`; refuses source overwrite. |
| `archive extract-path [d_dir] <virtual_path> <output> [--force] [--json]` | valid indexes in sorted name order | `<output>` | Virtual path must be relative with a folder and file. `d_dir` defaults to `UNI2_GAME_DIR`. |
| `pat inspect <file.pat> [--json] [--no-details]` | `.pat` | nothing | Prints counts, atlases, RLE status and issues. |
| `pat validate <file.pat> [--json]` | `.pat` | nothing | Exits non-zero if error-level issues exist. |
| `pat extract-dds <file.pat> <output_dir> [--force] [--json]` | `.pat` | `.dds` files | Refuses error-level documents; refuses overwrite without `--force`. |

`--json` output is stable machine-readable data intended for scripts and evidence logs.

### MCP equivalents

The local MCP server exposes the same extraction operations with the same safety checks:

| MCP tool | CLI equivalent | Notes |
|---|---|---|
| `archive_scan` | `archive scan --json` | Optional `include_indexes: true` adds per-index summaries; `d_dir` defaults to the server's `UNI2_GAME_DIR` when omitted. |
| `archive_index_info` | `archive info --json` | Summary only; no entry list. |
| `archive_list_folders` | `archive list --json` | Paginated (`limit` 1–1000, default 200). |
| `archive_list_entries` | `archive list --folder F --json` | Paginated; optional exact folder filter. |
| `archive_extract_path` | `archive extract-path ... --json` | `d_dir` defaults to the server's `UNI2_GAME_DIR` when omitted; writes only to explicit `output`; `force` off by default. |
| `pat_inspect` | `pat inspect --json` | Bounded details via `include_details` and `max_items` (1–500). |
| `pat_validate` | `pat validate --json` | Returns issues in payload; does not fail the protocol call. |
| `pat_extract_dds` | `pat extract-dds ... --json` | Writes only to explicit `output_dir`; `force` off by default. |

See [docs/mcp/README.md](../mcp/README.md) for client configuration, schemas and error handling.
The MCP server is local stdio with no authentication or sandbox; the rules above still apply.

## Safety properties implemented

Archive extraction (`src/uni2_mod_doc/archive.py`):

- Entry must exist, have a non-empty name and non-zero size (UNI2-IM ignores others).
- Entry `offset + size` must fit within the archive file; the archive name must be a plain safe
  file name.
- Output is written to `<output>.part` in 1 MiB chunks and atomically renamed with `os.replace`
  on success; a failed read leaves no partial final file.
- Existing output is refused unless `--force`; the source archive is never overwritten even with
  `--force`.
- Virtual paths are normalised (`/` → `\`) and reject absolute paths, drive colons, control
  characters, empty segments and `.`/`..` segments.
- Index parsing caps index size at 32 MiB, folders at 20,000 and entries at 200,000; folder
  counts must sum to the header count and trailing bytes are rejected.

PAT extraction (`src/uni2_mod_doc/pat.py`):

- Input file is capped at 512 MiB; atlas surfaces at 64 MiB.
- `extract-dds` refuses documents with error-level issues.
- Atlas names are sanitized to safe file names (or `atlas_<id>.dds`); collisions get the atlas ID
  appended; existing files are refused unless `--force`.
- Extracted buffers are validated for DDS magic/size/dimensions as described in
  [formats/dds.md](../formats/dds.md).

## What the evidence log should contain

When publishing a finding, record:

- the source entry's virtual path, index file name, archive name, offset and size;
- the SHA-256 of the extracted input;
- tool version and command line;
- counts/field values or hashes of derived payloads;
- limits and what was **not** checked.

Never commit the extracted files themselves. `uni2-mod-doc docs check` rejects common asset and
binary extensions (`.pat`, `.dds`, `.wav`, `.ha6`, `.pal`, `.fbx`, `.png`, `.d`, `.dat`, `.exe`,
`.dll`, `.zip`, and others) anywhere in the repository.

## Limits

- Extraction of a `.pat` or DDS does not imply the game can load a modified version.
- Only the formats documented in [formats/README.md](../formats/README.md) have readers; 0.4.0
  surveys of loose DDS, `.cg`, `.img`, `.ha6`, `.pal`, audio, lists and replays added evidence,
  not extractors or parsers.
- No archive repacking, no PAT writing, no RLE encoding, no DDS encoding, no audio/model
  conversion.
- `.env` is never loaded automatically; source it explicitly (`set -a; . ./.env; set +a`) and
  never commit `.env` (ignored by `.gitignore`).

## Sources

- `src/uni2_mod_doc/archive.py`, `pat.py`, `cli.py`, `mcp.py`
- `docs/research/evidence-log.md` E-003, E-004, E-006, E-007, E-021
- [CONTRIBUTING.md](../../CONTRIBUTING.md), [SECURITY.md](../../SECURITY.md)
