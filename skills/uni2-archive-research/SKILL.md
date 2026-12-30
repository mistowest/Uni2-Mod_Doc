---
name: uni2-archive-research
description: Inspect UNDER NIGHT IN-BIRTH II Sys:Celes d/ archive indexes and extract individual entries read-only. Use when locating game files, validating d/ indexes, planning UNI2-IM File Mods, or investigating archive contents without modifying the installation.
---

# UNI2 Archive Research

Use this skill to inspect a Sys:Celes `d/` directory and extract a single entry for
research. All operations are read-only with respect to the game; extraction writes only
to an explicit output path.

## Rules

- Never edit, rename or delete anything in the game directory. Run extraction to a
  temporary directory outside the repository.
- Never commit extracted files (`.pat`, `.dds`, `.wav`, `.ha6`, `.pal`, `.dat`, `.fbx`,
  etc.); the repository rejects game-asset extensions. Record hashes and counts instead.
- Extraction is not reconstruction. Do not claim that an extracted or edited resource can
  be loaded by the game; check
  [the reconstruction readiness matrix](../../docs/reconstruction/readiness-matrix.md).
- Report index findings with the exact path, counts and any errors/warnings. An invalid
  index is not usable evidence.

## Workflow

1. **Locate `d/`**. It is the directory containing the game's archive indexes and
   referenced archives, not the game root. Do not guess: ask the user for the path if it
   is unclear. The CLI, example and MCP archive tools accept `UNI2_GAME_DIR` (see
   `.env.example`) when `d_dir` is omitted; an explicit path overrides it. The toolkit
   never loads `.env` automatically, so source it in the shell or MCP server environment.
2. **Scan indexes** with the MCP tool `archive_scan` (`{"include_indexes": true}`, with
   `d_dir` optional when `UNI2_GAME_DIR` is set) or the CLI:
   ```bash
   # After setting UNI2_GAME_DIR (or pass "<game>/d" as the first argument)
   PYTHONPATH=src python3 -m uni2_mod_doc archive scan --indexes
   ```
   Check `indexes_found == indexes_valid`, `errors == []`, folder/entry counts and
   entry record sizes (the verified installation uses 80-byte records).
3. **Inspect one index** with `archive_index_info`, then list folders with
   `archive_list_folders` and entries with `archive_list_entries`. Both list tools are
   paginated: `limit` defaults to 200 (max 1000); use `offset` to page. Folder filtering
   is exact and case-insensitive; `/` is accepted.
4. **Find a virtual path** such as `grpdat\System\sys_combo00.pat` by listing the folder.
   When the same path may exist in multiple indexes, identify the specific index file and
   use the CLI `archive extract <index_file> <folder> <file> <output>` for deterministic
   selection. `archive_extract_path` searches valid indexes in sorted file-name order and
   picks the first match.
5. **Extract to a temporary directory** with `archive_extract_path` or:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc archive extract-path \
     "grpdat/System/sys_combo00.pat" "/tmp/uni2-research/sys_combo00.pat"
   ```
   `d_dir` is omitted here because `UNI2_GAME_DIR` is set; pass it explicitly to override.
   Existing outputs are refused unless `force=true`; never force over a source archive.
   Verify the reported `bytes_written` and SHA-256.
6. **Hand off by content**. For `.pat` files use the `uni2-pat-inspection` skill. For
   other extensions, report only what is verified; `.ha6`, `.pal`, `fbxex`, audio and
   replay layouts are not parsed by this toolkit.

## Reference map

- [Data archive index format](../../docs/formats/data-archive-index.md) — header, folder,
  entry records and validation rules.
- [Game structure](../../docs/game-structure/README.md) — observed `d/` inventory and
  archive layout.
- [Extraction guide](../../docs/extraction/README.md) — CLI and MCP commands, safety
  behaviour and output hygiene.
- [UNI2-IM File Mods](../../docs/improvement-mod/file-mods.md) — how virtual paths and
  override layers relate to mods (integration context, not a writer).
- [MCP server](../../docs/mcp/README.md) and
  [troubleshooting](../../docs/troubleshooting/README.md) — tool setup and common errors.
