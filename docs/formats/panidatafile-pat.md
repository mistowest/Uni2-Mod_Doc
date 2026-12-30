# PAniDataFile (`.pat`)

`PAniDataFile` (`.pat`) is a tag-based container used for sprite sheets, screen art and stage
object layers. It stores named **patterns** (lists of sprites), **parts** (rectangles referencing
an atlas), and **atlases** (texture payloads, sometimes RLE-compressed, that decode to DDS).

**Confidence:** CONFIRMED (structural subset) for the signature, body offset, tag walk, pattern
and sprite fields, part fields, atlas fields, RLE decoding and DDS payloads. Verified in depth on
three files (E-004), then read-only across **591/591** installed `.pat` entries with 0 issues
(E-011), and cross-checked against `src/Screens/PatReader.cpp` at UNI2-IM commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. **UNKNOWN** for the complete grammar, unknown tags,
`PRAS`/`PPTE`/`PGTE` runtime meaning, `PPSS` outlier semantics, animation timing, rendering
semantics and runtime reconstruction.

- Registry metadata: [`panidatafile-pat.json`](../../schemas/resource-formats/panidatafile-pat.json)
- RLE metadata: [`pat-rle-atlas.json`](../../schemas/resource-formats/pat-rle-atlas.json)
- Toolkit: `src/uni2_mod_doc/pat.py`
- Evidence: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011

> **Read-only.** The parser and extractor never write `.pat` files, never re-encode RLE and do
> not claim the game will accept a modified or rebuilt `.pat`. See
> [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Overall layout

`PatReader.cpp` does not verify a signature; it starts reading at byte `0x20` (`kBody`, line 7).
Our parser checks that bytes 0–11 are `PAniDataFile` and reports an error if not.

```text
0x00  "PAniDataFile" signature (12 bytes)   [checked by our parser; not by PatReader]
...   bytes up to 0x20 not interpreted
0x20  optional "_STR" tag (4 bytes)
      zero or more pattern blocks, each starting with "P_ST"
      then a sequence of top-level blocks until "_END":
        "PPST" + id (i32) + part body
        "PGST" + id (i32) + atlas body
        other bytes skipped by tag resynchronisation
      "_END" (4 bytes)
```

`_STR` is consumed only if it is at `0x20` (`PatReader.cpp:413-416`). Patterns are read only
while `P_ST` is at the current offset and at least 8 bytes remain (`:418-419`). After the pattern
loop, the top-level loop requires `at + 8 <= size` and stops on `_END` (`:442-460`).

### Resynchronisation

When an unknown tag is encountered, `Resync` scans forward byte-by-byte starting at `at + 4` for
the next tag from the relevant set (`PatReader.cpp:24-41`):

| Context | Tags |
|---|---|
| Top level | `P_ST`, `PPST`, `PGST`, `VEST`, `_END` (`:14`) |
| Part body | `PPNA`, `PPNM`, `PPUV`, `PPCC`, `PPSS`, `PPPA`, `PPTP`, `PPPP`, `PPTE`, `PPJP`, `PPED` (`:15-16`) |
| Atlas end | `PGST`, `PPST`, `P_ST`, `VEST`, `_END` (`:17`) |

This is a resilient byte scan, not a grammar: fields between known tags can be skipped silently.
The full set of tags used across all 591 `.pat` entries is **UNKNOWN** (Q-01).

## Patterns and sprites

Pattern block (`PatReader.cpp:352-409,418-419`):

- `P_ST` at offset `N`; `ReadPattern` is called at `N + 8`, so bytes `N + 4 .. N + 7` are not
  interpreted.
- `PANA` at `N + 8`; byte at `PANA + 4` is the name length; the name follows at `+5` (CP932 in
  our parser, NUL-terminated at the first zero).
  - **Intentional parser extension:** UNI2-IM's `PatReader` returns end-of-file if `PANA` is
    missing, stopping the whole pattern walk. Three installed files contain **12** `P_ST`
    patterns without `PANA`: `data\_coloredit\edit_chr024.pat` (6), `data\_csel\csel_chr007.pat`
    (3) and `grpdat\Network\new\avater\ava_chr007.pat` (3; the latter two are byte-identical,
    SHA-256 `fb9803d4b4cf2e86aafdbddd4ade880c8a0f4743ac7729a8cf9423c7fa6d44fb`). Our parser records
    an empty name, `has_pana=false` and `counts.patterns_without_pana`, then continues the
    structural walk (E-011).
- Sprite tags follow until `P_ED` (4 bytes, no payload), which ends the pattern.

Sprite tags are 4-byte tags plus a fixed payload (`SpriteTagSize`, `:301-322`):

| Tag | Payload bytes | Field read by `ReadSpriteTag` (`:324-350`) |
|---|---:|---|
| `PRST` | 4 | Starts a new sprite; payload is sprite `id` (i32). Initialises `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`. |
| `PRID` | 4 | Part ID (i32). |
| `PRXY` | 8 | `x`, `y` (two i32). |
| `PRZM` | 8 | `zoomX`, `zoomY` (two f32). |
| `PRAS` | 8 | Two i32 at +4 and +8; exposed by our parser as `pras`; runtime meaning **UNKNOWN**. |
| `PRCL` | 4 | `tint` (u32). |
| `PRPR` | 4 | `priority` (i32). |
| `PRAL` | 1 | `blend` (u8). |
| `PRA3` | 16 | `pitch` at +8, `yaw` at +12, `turns` at +16 (f32); bytes +4..+7 not read. |
| `PRSP` | 4 | Recognised for size; value not read by `ReadSpriteTag`. |
| `PRFL`, `PRRV` | 1 | Recognised for size; value not read. |
| `PRED`, `APRC`, `LPRA` | 0 | Recognised for size. |

Any other byte advances the pattern cursor by one byte (`:379-385`). A `PRST` after the first
starts a new sprite; tags before the first `PRST` are consumed without a sprite target
(`:387-405`).

Our parser exposes `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`, `blend`,
`pitch`, `yaw`, `turns` and `pras` for each sprite (`pat.py`). `PRAS` occurred 1,772 times in
four installed files (882 each in `edit_chr027.pat`/`chr027.pat`, 4 each in
`edit_chr020.pat`/`chr020.pat`), with payload pairs such as `(0,-100)` and `(0,-200)`; all
observed first values are 0. What these values mean at render time (coordinate units,
zoom/rotation semantics, blend mode, priority order, `PRAS`) is **UNKNOWN** (Q-02).

### Pattern lookup

`PatReader::Find` returns an exact name match if present, otherwise the first pattern whose name
equals the query after trimming spaces/tabs from both sides (`PatReader.cpp:424-432,463-478`).

## Parts

A part block is `PPST` + part ID (i32 at +4) + body at +8, ending at `PPED`
(`PatReader.cpp:213-299,447-451`).

| Tag | Total bytes | Fields (our parser) |
|---|---:|---|
| `PPNA` | 4 + 1 + length | Part name: length byte at +4, bytes at +5 (NUL-terminated). |
| `PPNM` | 4 + 0x20 | Skipped. |
| `PPUV` | 20 | `u`, `v`, `w`, `h` (i32 at +4, +8, +12, +16). |
| `PPCC` | 12 | `pivot_x`, `pivot_y` (i32 at +4, +8). |
| `PPSS` | 12 | `width`, `height` (i32 at +4, +8). |
| `PPTP` | 8 | `atlas` ID (i32 at +4). |
| `PPTE` | 8 | Two u16 at +4 (`reference_size` in our parser: width, height); runtime meaning **UNKNOWN**. |
| `PPPA`, `PPPP` | 8 | Skipped. |
| `PPJP` | 12 | Skipped. |
| `PPED` | 4 | Ends the part. |

Unknown bytes trigger resynchronisation to the next part tag (`:293`). A later part with the
same ID replaces the earlier one (our parser emits a `duplicate_part_id` warning, mirroring
UNI2-IM's map assignment at `:296`).

`PPUV`/`PPSS`/`PPCC` units and the meaning of `PPPA`/`PPTE`/`PPPP`/`PPJP` are not verified.
`PPTE` is present in 93,938/93,938 surveyed parts, with dimensions 32–2,048 and no zero values
(E-011). The relation `PPSS.width == (PPUV.w * PPTE.width) // 256` (and the same for height)
holds for 93,915/93,938 parts (99.976%); outliers are 23 parts in 8 deduplicated groups (IDs
117, 120, 121, 123, 124, 175, 390, 393, 756; pattern/part names not reproduced). Whether `PPTE`
is a reference size in the same sense as `PGTE` is **UNKNOWN**.

## Atlas payloads

An atlas block is `PGST` + atlas ID (i32 at +4) + body at +8, ending at `PGED`
(`PatReader.cpp:139-211,453-457`).

Body tags:

- `PGNM`: name, 4 + 0x20 bytes (`:149-153`). Our parser decodes the 32-byte field as ASCII.
- `PGT2`: texture header and payload (`:155-192`).
  - `+4`: `packed` (u32)
  - `+8`: `width` (i32)
  - `+12`: `height` (i32)
  - `+16`: 4 format bytes (`DXT5`, `DXT1`, or a u32 numeric code)
  - If `packed == surface + 128`: **direct** DDS stored at `PGT2 + 28`, length `surface + 128`.
  - Otherwise: **RLE** stream; `streamLen` at `+36`, `plainLen` at `+40`, stream at `+44`.
    `PatReader` decodes only when `128 < plainLen <= 64 MiB` (`:184-190`).
- `PGTE`: two u16 at +4 (`reference_size` in our parser: width, height), present in
  911/911 surveyed atlases; runtime meaning **UNKNOWN** (E-011).
- Any other tag advances by 8 bytes (`:155-159`); `PGED` ends the atlas body.

Surface size rules (`SurfaceBytes`, `PatReader.cpp:73-102`):

| Format | Bytes per pixel/block |
|---|---|
| `DXT5` | 16 bytes per 4×4 block: `ceil(w/4) * ceil(h/4) * 16` |
| `DXT1` | 8 bytes per 4×4 block: `ceil(w/4) * ceil(h/4) * 8` |
| numeric `21`, `22` | 4 bytes per pixel |
| numeric `23`, `25`, `26` | 2 bytes per pixel |
| anything else | 0 (no DDS produced) |

`surface + 128` must be at most 64 MiB (`kMaxSurface`, `:9,170-171`). The DDS buffer is kept only
if non-empty (`:195-206`). After the atlas, `PatReader` resynchronises from
`streamAt + streamLen` (or the current offset if no stream was recorded) to the next atlas tag
(`:208-210`). Our parser follows the same offsets.

### RLE decoding

`PatReader.cpp:104-137`; our `pat.rle_decode`:

- Output buffer is zero-filled to `plainLen`.
- A non-zero byte is a literal output byte.
- `0x00` is followed by `value` and `count` (u8 each): write `value` repeated `count` times.
  If fewer than 2 bytes remain before `streamEnd` or end of file, decoding stops.
- `count` is clamped to the remaining output space.
- The loop stops when `write == plainLen` or the stream ends.

Our implementation additionally reports `rle_complete` (wrote exactly `plainLen`),
`rle_consumed`, and whether the declared stream lies inside the file. There is **no RLE encoder**
here, so round-trip compatibility is not claimed.

## DDS output

Both direct and RLE payloads are expected to begin with a 128-byte DDS header followed by the
surface. See [dds.md](dds.md) for the observed header layout. Our parser validates the `DDS `
magic, `dwSize == 124`, dimensions against the atlas header, and total length against
`128 + surface`; these checks are additions beyond `PatReader`.

## Verified samples (E-004)

Three real `.pat` files extracted read-only from the installed game:

| File | Size | SHA-256 | Patterns | Sprites | Parts | Atlases |
|---|---:|---|---:|---:|---:|---:|
| `sys_combo00.pat` | 550,550 | `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2` | 795 | 2,082 | 198 | 3 |
| `round_d00.pat` | 8,883,349 | `fdd166956752c036f3a66ac13310dc422df8be19a971af55bea1259646228cc0` | 322 | 5,391 | 219 | 3 |
| `round_tutorial00.pat` | 1,107,989 | `40dee8723cea1e6fa4ca966f9f216657b955e9c5eb8d958f3087794bb964ceed` | 23 | 639 | 37 | 1 |

All three: signature at 0, `_STR` at `0x20`, `_END` as the final 4 bytes, zero trailing bytes,
zero issues. No duplicate pattern names; every sprite references an existing part ID.

| File | Atlas ID | `PGNM` name | Size | Format | Storage | Packed | Stream | Plain | DDS SHA-256 |
|---:|---|---|---|---|---|---:|---:|---:|---|
| `sys_combo00.pat` | 0 | `sys_combo00.dds` | 256×256 | 21 | RLE | 111,339 | 111,323 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | `sys_combo03.dds` | 256×256 | 21 | RLE | 70,974 | 70,958 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | `sys_combo02.dds` | 256×256 | 21 | RLE | 200,902 | 200,886 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | `round_c00.dds` | 1024×1024 | 21 | direct | 4,194,432 | — | — | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | `round_c01.dds` | 1024×1024 | 21 | direct | 4,194,432 | — | — | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | `rc_tsubu00.dds` | 256×256 | DXT5 | RLE | 57,627 | 57,611 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | `round_t00.dds` | 512×512 | 21 | direct | 1,048,704 | — | — | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Observations:

- In all four RLE atlases, `streamLen` (`PGT2+36`) is 16 bytes smaller than `packed`
  (`PGT2+4`), and decoding consumed exactly `streamLen` bytes and wrote exactly `plainLen` bytes.
- Nine parts in `sys_combo00.pat`, twelve in `round_d00.pat` and eight in
  `round_tutorial00.pat` reference atlas IDs that have no `PGST` block in the same file (Q-03).
  Three, three and one parts respectively have empty names. These are recorded, not treated as
  parser errors.

## Full installed-game census (E-011)

All **591/591** installed `.pat` entries (1,689,309,167 bytes) were extracted read-only one at a
time and parsed with the 0.4.0 parser: **0 issues**; 78,422 patterns, 675,695 sprites, 93,938
parts and 911 atlases.

| Measure | Result |
|---|---|
| Atlases with valid `DDS ` header | 911/911 (480 direct + 431 RLE) |
| RLE completion | 431/431 decoded to exactly `plainLen` and consumed the stream |
| Atlas formats | numeric `21` = 583, `DXT5` = 318, `DXT1` = 10 |
| Unnamed `P_ST` patterns without `PANA` | 12 in 3 files (see above) |
| `PRAS` occurrences | 1,772 in 4 files |
| `PPTE` present | 93,938/93,938 parts; dimensions 32–2,048 |
| `PGTE` present | 911/911 atlases |
| Duplicate pattern names | 25 files, 150 excess occurrences |
| Missing sprite → part references | 0 |
| Non-zero `PPTP` atlas references | 88,082 total; 64,891 (73.67%) point to an atlas ID not embedded in the same file |
| Files with at least one unresolved `PPTP` ID | 543 (44 files resolve all non-zero references internally; 121 distinct missing atlas IDs, 20 distinct present IDs) |
| `PPSS` size relation | 93,915/93,938 parts (99.976%); 23 outlier parts in 8 deduplicated groups |

The census is structural. It does not enumerate tags skipped by resynchronisation, and does not
establish the runtime meaning of `PRAS`, `PPTE`/`PGTE`, shared atlas resolution or the `PPSS`
outliers (Q-01, Q-02, Q-03).

## Commands

```bash
# Structural summary: counts, atlases, RLE status, issues
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json --no-details

# Exit non-zero on error-level issues
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat

# Extract atlas DDS payloads (game assets; keep outside the repository)
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`pat extract-dds` refuses to run if the document has error-level issues, writes each atlas
using its sanitized `PGNM` name (or `atlas_<id>.dds`), avoids name collisions by appending the
atlas ID, and refuses to overwrite without `--force`. Limits: 512 MiB input file, 64 MiB surface.

## Limits and open questions

- The tag scan is not a complete grammar; unknown tags skipped by resynchronisation were not
  enumerated across all 591 files (Q-01).
- Field semantics (coordinates, zoom, tint, blend, priority, pivot, UV, `PRAS`,
  `PPTE`/`PGTE` reference sizes) are unverified (Q-02).
- 64,891/88,082 non-zero `PPTP` references point to atlas IDs not embedded in the same file;
  the resolution mechanism is unexplained (Q-03).
- 23 `PPSS` parts (8 deduplicated groups) do not follow the 99.976% size relation; the cause is
  **UNKNOWN**.
- No writer, RLE encoder, or runtime acceptance test exists (Q-04).
- The three E-004 files were examined in depth; all 591 files are covered only by the structural
  census. The toolkit intentionally continues past missing `PANA` where `PatReader` stops.

## Sources

- `src/Screens/PatReader.cpp:1-490` (UNI2-IM commit `0fb16f9d...`)
- `docs/research/evidence-log.md` E-004, E-005, E-011
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`
