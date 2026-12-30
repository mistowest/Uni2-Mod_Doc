# DDS texture container (PAT atlas output)

Atlas payloads inside `.pat` files are either stored directly or RLE-decoded into a **DDS**
payload: a 128-byte `DDS ` header followed by the texture surface. This page documents what was
observed in the seven atlases of the three verified `.pat` files and what the toolkit validates.

**Confidence:** CONFIRMED for the 128-byte header, the observed ARGB (format 21) and DXT5 header
fields, and the relationship between atlas dimensions and payload size. **UNKNOWN** for pixel
decoding, mipmaps, loose `.dds` stage files and DDS files not produced by the verified PAT
atlases.

- Registry metadata: [`dds.json`](../../schemas/resource-formats/dds.json)
- Evidence: [evidence-log.md](../research/evidence-log.md) E-004, E-005
- Related: [panidatafile-pat.md](panidatafile-pat.md)

## Where DDS payloads come from

`PatReader.cpp:81-102,139-211` computes the surface size from the `PGT2` format bytes and
dimensions, then either copies a direct payload or RLE-decodes a stream into a buffer of
`plainLen` bytes. Both paths are expected to produce a 128-byte DDS header plus the surface.

| `PGT2` format | Surface bytes |
|---|---|
| `DXT5` | `ceil(w/4) * ceil(h/4) * 16` |
| `DXT1` | `ceil(w/4) * ceil(h/4) * 8` |
| numeric `21`, `22` | `w * h * 4` |
| numeric `23`, `25`, `26` | `w * h * 2` |
| anything else | 0 — no DDS is produced |

Direct storage is detected when `packed == surface + 128` (`PatReader.cpp:173-182`); otherwise
the atlas uses the RLE stream described in
[panidatafile-pat.md](panidatafile-pat.md#atlas-payloads).

## Standard header layout (128 bytes)

The offsets below are the standard DDS header offsets; the values are those recorded in
evidence-log E-004 for format 21 and DXT5.

| Offset | Size | Field | Format 21 (ARGB) observed | DXT5 observed |
|---:|---:|---|---|---|
| `0x00` | 4 | magic | `DDS ` | `DDS ` |
| `0x04` | 4 | `dwSize` | 124 | 124 |
| `0x08` | 4 | `dwFlags` | `0x1007` | not recorded in E-004 |
| `0x0C` | 4 | `dwHeight` | matches atlas height | matches atlas height |
| `0x10` | 4 | `dwWidth` | matches atlas width | matches atlas width |
| `0x14` | 4 | `dwPitchOrLinearSize` | equal to width | not recorded |
| `0x18` | 4 | `dwDepth` | not recorded | not recorded |
| `0x1C` | 4 | `dwMipMapCount` | not recorded | not recorded |
| `0x20` | 44 | reserved | not recorded | not recorded |
| `0x4C` | 4 | `ddspf.dwSize` | 32 | not recorded |
| `0x50` | 4 | `ddspf.dwFlags` | `0x41` | `0x4` |
| `0x54` | 4 | `ddspf.dwFourCC` | not recorded | `DXT5` |
| `0x58` | 4 | `ddspf.dwRGBBitCount` | 32 | not recorded |
| `0x5C` | 4 | R bit mask | `0x00ff0000` | — |
| `0x60` | 4 | G bit mask | `0x0000ff00` | — |
| `0x64` | 4 | B bit mask | `0x000000ff` | — |
| `0x68` | 4 | A bit mask | `0xff000000` | — |
| `0x6C` | 4 | `dwCaps` | `0x1002` | `0x1000` |
| `0x70` | 16 | caps2–4, reserved2 | not recorded | not recorded |
| `0x80` | … | surface | `w * h * 4` bytes | `ceil(w/4)*ceil(h/4)*16` bytes |

"not recorded" means the field was not noted in the evidence log; it is not a claim that the
field is zero or absent.

## Observed payloads

| Source PAT | Atlas | Format | Storage | Dimensions | DDS bytes | DDS SHA-256 |
|---:|---|---|---|---|---:|---|
| `sys_combo00.pat` | 0 | 21 | RLE | 256×256 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | 21 | RLE | 256×256 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | 21 | RLE | 256×256 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | 21 | direct | 1024×1024 | 4,194,432 | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | 21 | direct | 1024×1024 | 4,194,432 | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | DXT5 | RLE | 256×256 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | 21 | direct | 512×512 | 1,048,704 | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

For every direct atlas, `packed == 128 + surface` (for example 4,194,432 = 128 + 4,194,304).
For every RLE atlas, the decoded buffer length equals `plainLen` (262,272 or 65,664).

## What our toolkit validates

`pat.py` `_check_dds` runs after extraction of the DDS buffer into memory:

- Buffer length ≥ 128, magic `DDS `, `dwSize == 124` — otherwise an error
  (`atlas_dds_header_invalid`).
- `dwWidth`/`dwHeight` at offsets `0x10`/`0x0C` match the atlas header dimensions — otherwise a
  warning (`atlas_dds_dimension_mismatch`).
- Buffer length equals `128 + surface` computed from the atlas format and dimensions — otherwise
  a warning (`atlas_dds_size_mismatch`).

The parser does **not** validate `dwFlags`, `ddspf`, masks, caps, mipmap counts or pixel data.
The header values in the table above were recorded by inspecting extracted payloads, not by the
validator.

## Commands

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`extract-dds` writes one `.dds` per atlas that yielded a DDS payload and reports each file's
bytes and SHA-256. Extracted `.dds` files are game assets: keep them outside the repository.

## Limits

- No pixel decoding, colour conversion, mipmap handling, transcoding or DDS writing is
  implemented.
- Only formats 21 and DXT5 were observed in the three verified PAT files. `DXT1` and numeric
  formats 22/23/25/26 are handled by the size calculation but were not observed.
- Loose `.dds` files in stage folders are outside the verified evidence set; see
  [fbxex-stage-model.md](fbxex-stage-model.md).
- A valid header is a structural check only; it does not prove the pixels are correct.

## Sources

- `src/Screens/PatReader.cpp:73-102,139-211`
- `docs/research/evidence-log.md` E-004, E-005
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/dds.json`
