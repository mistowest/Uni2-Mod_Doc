# Sprites and parts

Sprites in UNI2 are stored inside `PAniDataFile` (`.pat`) files. A `.pat` file holds named
**patterns** (lists of sprites), **parts** (rectangles referencing an atlas), and **atlases**
(texture payloads that decode to DDS).

**Confidence:** CONFIRMED (structural subset) for the tag walk and field positions, verified in
depth on three real `.pat` files, structurally across **all 591** installed `.pat` entries with
0 issues (E-004, E-011), and cross-checked against `src/Screens/PatReader.cpp` at UNI2-IM commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. **UNKNOWN** for field semantics, rendering, pixel
decoding, unknown-tag frequency, shared atlas resolution and reconstruction.

- Format reference: [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)
- Texture output: [formats/dds.md](../formats/dds.md)
- Evidence: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011

## The model as far as verified

```text
PAniDataFile
  patterns[]          P_ST + optional PANA (name), sprite list ending at P_ED
    sprites[]         PRST (id), PRID (part), PRXY (x,y), PRZM (zoom),
                      PRCL (tint), PRPR (priority), PRAL (blend), PRA3 (angles), PRAS
  parts[id]           PPST + PPNA (name), PPUV (uv), PPCC (pivot), PPSS (size),
                      PPTP (atlas id), PPTE (reference size), ..., PPED
  atlases[]           PGST + PGNM (name), PGT2 (dimensions, format, DDS or RLE),
                      PGTE (reference size), PGED
```

### Parts

- Part IDs are 32-bit integers from the `PPST` header. A later part with the same ID replaces the
  earlier one (our parser warns `duplicate_part_id`).
- `PPTP` gives the atlas ID; `PPUV` gives `u, v, w, h`; `PPCC` gives pivot `x, y`; `PPSS` gives
  `width, height`; `PPNA` gives the name. `PPTE` (two u16 at +4) is exposed as `reference_size`;
  `PGTE` is the atlas counterpart; runtime meanings are **UNKNOWN**.
- In the three in-depth files: 198, 219 and 37 parts; 0, 3 and 1 empty part names.
- Across all 591 files: 93,938 parts, all with `PPTE` (dimensions 32–2,048, no zero values);
  `PPSS.width == (PPUV.w * PPTE.width) // 256` and the height equivalent hold for 93,915/93,938
  parts (99.976%); 23 outlier parts in 8 deduplicated groups (IDs only in E-011).
- Parts can reference atlas IDs that have no `PGST` block in the same file: 9, 12 and 8 parts in
  the three in-depth files; across all files 64,891/88,082 non-zero `PPTP` references (73.67%)
  point to an atlas ID not embedded in the same file (543 files affected; 44 files resolve all
  references internally; 121 distinct missing IDs and 20 present IDs observed). The reason is
  **UNKNOWN** (Q-03).

### Sprites

- Each `PRST` begins a sprite and sets its `id`. Subsequent tags until the next `PRST` or `P_ED`
  apply to the current sprite.
- Fields exposed by the reader: `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`,
  `blend`, `pitch`, `yaw`, `turns`, `pras`.
- Defaults when tags are absent: `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`.
- In the three in-depth files every sprite referenced an existing part ID; sprite totals were
  2,082, 5,391 and 639 across 795, 322 and 23 patterns. Across all 591 files: 78,422 patterns,
  675,695 sprites, 0 missing sprite→part references, 25 files with duplicate pattern names
  (150 excess occurrences), and 12 unnamed `P_ST` patterns without `PANA` in 3 files (the parser
  continues structurally with `has_pana=false`; `PatReader` stops there). `PRAS` occurs 1,772
  times in 4 files.

### Atlases and textures

- Atlas storage is **direct** when `packed == surface + 128`; otherwise the atlas is an RLE
  stream (`PGT2+36` stream length, `PGT2+40` plain length, data at `PGT2+44`).
- In the three in-depth files, four RLE atlases decoded to exactly their declared plain length
  and consumed the full declared stream. Across all 591 files: 911 atlases, 911 valid `DDS `
  headers, 480 direct + 431 RLE, 431/431 RLE complete; formats numeric 21 (583), `DXT5` (318),
  `DXT1` (10).
- Extracted payloads are DDS (128-byte header + surface). See [formats/dds.md](../formats/dds.md);
  loose DDS entries were surveyed separately (2,809 files; E-016).

## What is not verified

- What coordinates, zoom, tint, blend, priority, pivot, UV, angle and `PRAS` values mean at
  runtime (Q-02).
- How the engine resolves atlas IDs not defined in the same file (Q-03).
- Unknown tags skipped by resynchronisation across the 591 `.pat` files (Q-01).
- Pixel decoding of DDS surfaces, transparency, colour spaces and rendering order.
- Whether a modified `.pat` or atlas is accepted by the game (Q-04).

## Working with sprites

```bash
# Structural summary of one .pat (no files written)
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat

# Dump full structural JSON for analysis
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json > /tmp/uni2/sys_combo00.json

# Extract atlas textures to a temp directory (game assets; never commit)
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

The toolkit is **read-only** for `.pat` files: there is no sprite editor, atlas repacker, RLE
encoder or DDS writer. See
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Sources

- `src/Screens/PatReader.cpp:73-137,139-211,213-350,352-409,436-478`
- `docs/research/evidence-log.md` E-004, E-005, E-011, E-016
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`, `dds.json`
