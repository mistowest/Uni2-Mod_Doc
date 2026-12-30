# Sprites and parts

Sprites in UNI2 are stored inside `PAniDataFile` (`.pat`) files. A `.pat` file holds named
**patterns** (lists of sprites), **parts** (rectangles referencing an atlas), and **atlases**
(texture payloads that decode to DDS).

**Confidence:** CONFIRMED (structural subset) for the tag walk and field positions, verified on
three real `.pat` files and cross-checked against `src/Screens/PatReader.cpp` at UNI2-IM commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. **UNKNOWN** for field semantics, rendering, pixel
decoding and the remaining 588 `.pat` entries in the installed game.

- Format reference: [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)
- Texture output: [formats/dds.md](../formats/dds.md)
- Evidence: [evidence-log.md](../research/evidence-log.md) E-004, E-005

## The model as far as verified

```text
PAniDataFile
  patterns[]          P_ST + PANA (name), sprite list ending at P_ED
    sprites[]         PRST (id), PRID (part), PRXY (x,y), PRZM (zoom),
                      PRCL (tint), PRPR (priority), PRAL (blend), PRA3 (angles)
  parts[id]           PPST + PPNA (name), PPUV (uv), PPCC (pivot), PPSS (size),
                      PPTP (atlas id), ..., PPED
  atlases[]           PGST + PGNM (name), PGT2 (dimensions, format, DDS or RLE), PGED
```

### Parts

- Part IDs are 32-bit integers from the `PPST` header. A later part with the same ID replaces the
  earlier one (our parser warns `duplicate_part_id`).
- `PPTP` gives the atlas ID; `PPUV` gives `u, v, w, h`; `PPCC` gives pivot `x, y`; `PPSS` gives
  `width, height`; `PPNA` gives the name.
- In the three verified files: 198, 219 and 37 parts; 0, 3 and 1 empty part names.
- Parts can reference atlas IDs that have no `PGST` block in the same file (9, 12 and 8 parts in
  the three files). The reason is **UNKNOWN** (Q-03).

### Sprites

- Each `PRST` begins a sprite and sets its `id`. Subsequent tags until the next `PRST` or `P_ED`
  apply to the current sprite.
- Fields exposed by the reader: `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`,
  `blend`, `pitch`, `yaw`, `turns`.
- Defaults when tags are absent: `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`.
- In the three verified files every sprite referenced an existing part ID; sprite totals were
  2,082, 5,391 and 639 across 795, 322 and 23 patterns.

### Atlases and textures

- Atlas storage is **direct** when `packed == surface + 128`; otherwise the atlas is an RLE
  stream (`PGT2+36` stream length, `PGT2+40` plain length, data at `PGT2+44`).
- Four RLE atlases in the three sample files decoded to exactly their declared plain length and
  consumed the full declared stream.
- Extracted payloads are DDS (128-byte header + surface). Observed formats: numeric 21 (32-bit
  ARGB) and `DXT5`. See [formats/dds.md](../formats/dds.md).

## What is not verified

- What coordinates, zoom, tint, blend, priority, pivot, UV and angle values mean at runtime
  (Q-02).
- How the engine resolves atlas IDs that are not defined in the same file (Q-03).
- Unknown tags skipped by resynchronisation across the other 588 `.pat` entries (Q-01).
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
- `docs/research/evidence-log.md` E-004, E-005
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`, `dds.json`
