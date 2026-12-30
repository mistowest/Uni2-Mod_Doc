# Format registry and index

The machine-readable registry lives in
[`schemas/resource-formats/registry.json`](../../schemas/resource-formats/registry.json). Each
format has a metadata file in the same directory, and each specification page below is validated
by `uni2-mod-doc registry validate` and `uni2-mod-doc docs check`.

Confidence labels describe **evidence**, not permission to redistribute assets. See
[research-methodology.md](../research/research-methodology.md) for the definitions.

## Registered formats

| ID | Format | Confidence | Read | Validate | Extract / decode | Write / reconstruct | Specification |
|---|---|---|---|---|---|---|---|
| `data-archive-index` | `d/` data archive index | **CONFIRMED** | yes | yes | extract entries | no | [data-archive-index.md](data-archive-index.md) |
| `panidatafile-pat` | `PAniDataFile` (`.pat`) | **CONFIRMED** (structural subset) | yes | yes | extract DDS atlases | no | [panidatafile-pat.md](panidatafile-pat.md) |
| `pat-rle-atlas` | PAT atlas zero-escape RLE stream | **CONFIRMED** | yes | yes | decode | no | [panidatafile-pat.md](panidatafile-pat.md#atlas-payloads) |
| `dds` | DDS texture container (PAT atlas output) | **CONFIRMED** | header | header | extract DDS | no | [dds.md](dds.md) |
| `ha6` | HA6 data files (`.ha6`) | **UNKNOWN** (structural observations only) | no | no | no | no | [ha6.md](ha6.md) |
| `pal` | Palette files (`.pal`) | **UNKNOWN** (structural observations only) | no | no | no | no | [pal.md](pal.md) |
| `fbxex-stage-model` | Stage model container (`bg.fbx.bin` / `fbxex`) | **UNKNOWN** (structural observations only) | no | no | no | no | [fbxex-stage-model.md](fbxex-stage-model.md) |

Every metadata file sets `"reconstruction_implied": false`. No format has `write` or
`reconstruct` tooling.

## Metadata files

| Format | Metadata |
|---|---|
| `data-archive-index` | [`data-archive-index.json`](../../schemas/resource-formats/data-archive-index.json) |
| `panidatafile-pat` | [`panidatafile-pat.json`](../../schemas/resource-formats/panidatafile-pat.json) |
| `pat-rle-atlas` | [`pat-rle-atlas.json`](../../schemas/resource-formats/pat-rle-atlas.json) |
| `dds` | [`dds.json`](../../schemas/resource-formats/dds.json) |
| `ha6` | [`ha6.json`](../../schemas/resource-formats/ha6.json) |
| `pal` | [`pal.json`](../../schemas/resource-formats/pal.json) |
| `fbxex-stage-model` | [`fbxex-stage-model.json`](../../schemas/resource-formats/fbxex-stage-model.json) |

## What "verified" means here

- **CONFIRMED** formats were parsed from real installed-game files (hashes and counts in
  [evidence-log.md](../research/evidence-log.md)) and cross-checked against UNI2-IM's source where
  applicable.
- **CONFIRMED (structural subset)** for `.pat` means the tag subset and fields read by
  UNI2-IM's `PatReader.cpp` are verified on three files in depth (E-004) and structurally across
  all 591 installed entries with zero issues (E-011). It is **not** a complete grammar: unknown
  tags are skipped by resynchronisation, and animation/render semantics are not verified.
- **UNKNOWN** formats (`ha6`, `pal`, `fbxex-stage-model`) have structural observations recorded
  in their pages and the evidence log, but no verified grammar and no parser/tooling. No layout
  or semantics are claimed. Other surveyed extensions (`.wav`, `.cg`, `.img`, `.lst`, `.csv`,
  `.txt`, replays) are documented on domain/evidence pages but are not registered formats and
  have no toolkit parsers.

Extraction never implies reconstruction. See
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Adding or changing a format entry

1. Add or update the metadata JSON in `schemas/resource-formats/`.
2. Register it in `registry.json` (`id`, `name`, `metadata`, `confidence`, `tooling`, `spec`).
3. Write or update the specification page under `docs/formats/` with confidence labels, exact
   evidence (source lines or evidence-log entries) and explicit limits.
4. Only set tooling flags that correspond to implemented, tested code. Leave `write` and
   `reconstruct` false unless a writer has passed round-trip and runtime-acceptance evidence.
5. Run:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .
PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .
```

`registry validate` checks that registry entries and metadata agree on `id`, `name`, `confidence`
and `spec`, that evidence and limits are non-empty, that `reconstruction_implied` is false and
that metadata tooling flags are consistent with the registry's tooling list.
