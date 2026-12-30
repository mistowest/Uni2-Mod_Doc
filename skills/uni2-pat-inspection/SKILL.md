---
name: uni2-pat-inspection
description: Inspect and validate PAniDataFile (.pat) files read-only, summarize patterns, sprites, parts and atlases, and extract embedded DDS payloads to a temporary directory. Use for sprite/atlas research; never for reconstructing or patching .pat files.
---

# UNI2 PAT Inspection

Use this skill for structural inspection of a `.pat` file (`PAniDataFile`) extracted
from a Sys:Celes `d/` archive or supplied by the user. The parser mirrors UNI2-IM's
`PatReader.cpp` tag walk for the verified subset, validates atlas DDS headers and
decodes the PAT zero-escape RLE stream to check completion.

## What this skill can and cannot do

- **Can:** report signature/end-marker status, pattern/sprite/part/atlas counts, atlas
  dimensions/format/storage, RLE completion, DDS hashes, validation issues, and extract
  atlas DDS payloads byte-for-byte.
- **Cannot:** decode pixels, edit or write `.pat` files, re-encode RLE, repack archives,
  or prove runtime compatibility. There is no animation compiler. See
  [the readiness matrix](../../docs/reconstruction/readiness-matrix.md).

## Workflow

1. **Obtain a file in a temporary location** (usually via the `uni2-archive-research`
   skill). Never point extraction into the repository or game directory.
2. **Validate first** with the MCP tool `pat_validate` (`{"file": "..."}`) or CLI:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc pat validate "/tmp/uni2-research/sample.pat" --json
   ```
   Separate **errors** from **warnings**. Error-level issues make the document fail
   validation and block DDS extraction. Warnings include `missing_end_marker`,
   `trailing_bytes_after_end`, `atlas_without_dds` and DDS dimension/size mismatches.
3. **Inspect structure** with `pat_inspect`: keep the default summary (`include_details`
   false) for large files; with `include_details=true`, `max_items` bounds the returned
   part and pattern samples (default 50, max 500) and a `details` block reports totals
   and truncation.
4. **Extract DDS atlases only when needed**, into a temporary directory:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc pat extract-dds \
     "/tmp/uni2-research/sample.pat" "/tmp/uni2-research/dds"
   ```
   `pat_extract_dds` refuses error-level documents and existing `.dds` files unless
   `force=true`; filenames are sanitised. Extracted DDS files are copyrighted game
   assets: keep them outside the repository and delete them when done.
5. **Interpret carefully.** Two atlas formats have been observed and validated
   (numeric ARGB format 21 and DXT5), and both direct and RLE storage appear;
   `packed == surface + 128` distinguishes direct storage. Missing atlas references
   in parts, unknown tags and
   animation semantics are open research questions. Report counts/hashes and cite the
   format docs; do not infer gameplay meaning from names alone.

## Reference map

- [PAniDataFile format](../../docs/formats/panidatafile-pat.md) — tags, atlas payloads,
  RLE rules, limits and open questions.
- [DDS output](../../docs/formats/dds.md) — observed headers, validation and limits.
- [Extraction guide](../../docs/extraction/README.md) — CLI/MCP options and refusal rules.
- [Evidence log](../../docs/research/evidence-log.md) — verified real-file checks and
  their exact hashes/counts.
- [MCP server](../../docs/mcp/README.md) — tool schemas and client configuration.
