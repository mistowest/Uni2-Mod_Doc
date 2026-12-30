# Reconstruction readiness matrix

This matrix is the authoritative summary of what the toolkit can do per format or domain. It
separates **read/inspect**, **validate**, **extract** (byte copy), **decode** (turn an encoded
stream into its payload) and **write/reconstruct**. Readiness for writing is gated by the criteria
in [README.md](README.md).

**Snapshot:** `uni2-mod-doc` 0.4.0, 2026-12-30. No `write` or `reconstruct` flag is true in any
registry metadata file, `reconstruction_implied` is `false` everywhere, and the MCP tools, skills
and localized documentation add no write/reconstruct surface. The 0.4.0 read-only surveys added
aggregate evidence and external scripts, not registry tooling.

## Registered formats

| Format | Confidence | Read | Validate | Extract | Decode | Write / rebuild | Runtime acceptance | Main blockers |
|---|---|---|---|---|---|---|---|---|
| `d/` archive index (`data-archive-index`) | CONFIRMED | Yes | Yes (stricter than UNI2-IM) | Yes, single entries | n/a | **No** | Not tested | Intended meaning of correlated header/folder/entry dwords; 210 suffix-collision groups; no index/archive writer; unknown engine expectations; G1–G5. |
| `PAniDataFile` (`.pat`, `panidatafile-pat`) | CONFIRMED (structural subset) | Yes, `PatReader` tag subset plus optional-PANA/PRAS/PPTE/PGTE fields | Yes (structural + DDS/RLE checks) | Atlas DDS payloads | Yes for RLE atlases | **No** | Not tested | Q-01 unknown-tag frequency; Q-02 field semantics; Q-03 shared atlas IDs (64,891/88,082 refs); 8 deduplicated `PPSS` outlier groups; no RLE encoder; no writer; G1–G5. |
| PAT atlas RLE (`pat-rle-atlas`) | CONFIRMED | Yes | Yes (completion/consumption) | n/a | Yes | **No** (no encoder) | Not tested | Encoder and round-trip untested; edge cases constructed synthetically but not all exhaustively surveyed; G2–G4. |
| DDS texture container (`dds`) | CONFIRMED (header + observed payloads) | Header/metadata | Header/dimensions/size | Yes, payload bytes from PAT | No pixel decoding | **No** | Not tested | No pixel codec, no DDS writer; loose DDS surveyed structurally only (2,809 files; 15 UI mipmapped files); `NVT3`/dword 72 semantics UNKNOWN; G1–G4. |
| HA6 (`ha6`) | UNKNOWN | No | No | Generic archive copy only | No | **No** | Not tested | 49-byte prefix and raw tag occurrences observed only; complete grammar/semantics UNKNOWN; Q-06. |
| PAL (`pal`) | UNKNOWN | No | No | Generic archive copy only | No | **No** | Not tested | 133,136 B layout and block/PLTE correlation observed only; format/slot semantics UNKNOWN; must not be inferred from `BasePals` PNGs or UNI2-IM's own `.pal` format; Q-05. |
| fbxex stage model (`fbxex-stage-model`) | UNKNOWN | No | No | Generic archive copy only | No | **No** | Not tested | 29 `bg.fbx.bin` structurally compared with `bg.fbx.json` only; conversion/runtime semantics and byte-for-byte rebuild untested; Q-07. |

"Generic archive copy only" means the format-agnostic `archive extract` command can copy the
entry's bytes; it does not interpret or validate them.

## Other domains (not registered formats)

| Domain | What is known | Tooling | Reconstruction status |
|---|---|---|---|
| Audio (`.wav` entries, sound packs) | 11,907 `.wav` entries all RIFF/WAVE PCM tag 1, 48 kHz, 16-bit, 0 parse errors; 29 audio lists / 5,794 `file=` attributes; UNI2-IM source audit of list/sound-pack code (E-020) | None (archive copy only) | **No**; runtime substitution/conversion/caching rules UNKNOWN (Q-08). |
| Replays | 918 `.rep` files aggregate only: `UNI2IMRP` v3 wrapper, deflate OK 918/918, payload magic `MBTLReplayFile\0\0`; source audit (E-015) | None | **No**; inner record semantics and runtime behaviour UNKNOWN (Q-09). |
| Animation | Patterns/sprites in `.pat`; 591/591 structural census; no timing/keyframe data verified | Structural PAT inspection only | **No**; semantics and playback UNKNOWN. |
| Palettes (runtime) | `Palettes` module and `BasePals` PNG lookup confirmed in source; 30 shipped PNGs structurally inspected; `.pal` surveyed structurally only | None | **No**; `BasePals` sheet layout (Q-10) and `.pal` (Q-05) UNKNOWN. |
| Characters | `data/` entries and 143 `.ha6`; 112 `.cg` and 113 project manifests surveyed; `BasePals` naming convention | Archive copy only | **No**; character data formats UNKNOWN (Q-06). |
| Stages | 29 stage dirs with `bg.fbx.bin` structurally comparable to `bg.fbx.json`; 84 `.img` headers; 735 stage `.dds`; `StageIcons` pack format read by UNI2-IM source (not our toolkit) | Archive copy only | **No**; model/texture/list semantics UNKNOWN (Q-07, Q-15). |
| Lists, CSV, TXT, `.cg`, `.img` | Structural aggregate surveys: 170 `.lst`, 1,785 `.csv`, 924 `.txt`, 112 `.cg`, 84 `.img` (E-012, E-013, E-018) | Archive copy only | **No**; no toolkit parsers or writers. |

## Gate checklist for a future writer

Use this as a PR/review template. A writer is not accepted until every applicable box has
evidence in [evidence-log.md](../research/evidence-log.md) and tests in `tests/`.

- [ ] **G1 Evidence:** layout/fields documented with game + source citations; unknown fields
      listed and either proven invariant or preserved.
- [ ] **G2 Synthetic round-trip:** encoder tested on synthetic fixtures; byte-identical round-trip
      where expected.
- [ ] **G3 Real-file round-trip:** no-op rebuild hashes match on a temporary sample outside the
      repository (or differences are explained).
- [ ] **G4 Runtime acceptance:** tested on Windows with the pinned game build and UNI2-IM version;
      observations recorded.
- [ ] **G5 Safety/hygiene:** overwrite/path protections tested; no game assets committed; docs and
      registry updated without implying more than was verified.

## How the registry reflects this

- `schemas/resource-formats/registry.json` lists only read-only tooling for the four confirmed
  formats and empty tooling for the three unknown ones.
- Each metadata file has explicit boolean flags; `write` and `reconstruct` are `false`.
- `uni2-mod-doc registry validate` fails if metadata claims `reconstruction_implied: true`, if a
  forbidden tooling flag is set, or if registry tooling and metadata flags disagree.
- `uni2-mod-doc docs check` additionally rejects game-asset and binary extensions in the tree.

## See also

- [Reconstruction overview](README.md)
- [Format index](../formats/README.md)
- [Research status](../research/research-status.md)
- [Open questions](../research/open-questions.md)
- [Roadmap](../../ROADMAP.md)
