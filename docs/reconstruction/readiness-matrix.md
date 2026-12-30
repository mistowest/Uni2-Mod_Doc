# Reconstruction readiness matrix

This matrix is the authoritative summary of what the toolkit can do per format or domain. It
separates **read/inspect**, **validate**, **extract** (byte copy), **decode** (turn an encoded
stream into its payload) and **write/reconstruct**. Readiness for writing is gated by the criteria
in [README.md](README.md).

**Snapshot:** `uni2-mod-doc` 0.3.0, 2026-12-30. No `write` or `reconstruct` flag is true in any
registry metadata file, `reconstruction_implied` is `false` everywhere, and the 0.2.0 MCP tools,
skills and 0.3.0 localized documentation add no write/reconstruct surface.

## Registered formats

| Format | Confidence | Read | Validate | Extract | Decode | Write / rebuild | Runtime acceptance | Main blockers |
|---|---|---|---|---|---|---|---|---|
| `d/` archive index (`data-archive-index`) | CONFIRMED | Yes | Yes (stricter than UNI2-IM) | Yes, single entries | n/a | **No** | Not tested | Unknown header/folder/entry dwords; no index/archive writer; unknown engine expectations; G1–G5. |
| `PAniDataFile` (`.pat`, `panidatafile-pat`) | CONFIRMED (structural subset) | Yes, `PatReader` tag subset | Yes (structural + DDS/RLE checks) | Atlas DDS payloads | Yes for RLE atlases | **No** | Not tested | Q-01 unknown tags; Q-02 field semantics; Q-03 shared atlas IDs; no RLE encoder; no writer; only 3 of 591 files examined; G1–G5. |
| PAT atlas RLE (`pat-rle-atlas`) | CONFIRMED | Yes | Yes (completion/consumption) | n/a | Yes | **No** (no encoder) | Not tested | Encoder and round-trip untested; edge cases (e.g. count 0, trailing stream bytes) not surveyed across all files; G2–G4. |
| DDS texture container (`dds`) | CONFIRMED (header + observed payloads) | Header/metadata | Header/dimensions/size | Yes, payload bytes from PAT | No pixel decoding | **No** | Not tested | No pixel codec, no DDS writer, mipmaps/other formats unverified; loose stage DDS not examined; G1–G4. |
| HA6 (`ha6`) | UNKNOWN | No | No | Generic archive copy only | No | **No** | Not tested | Layout completely unknown; Q-06. |
| PAL (`pal`) | UNKNOWN | No | No | Generic archive copy only | No | **No** | Not tested | Layout unknown; must not be inferred from `BasePals` PNGs; Q-05. |
| fbxex stage model (`fbxex-stage-model`) | UNKNOWN | No | No | Generic archive copy only | No | **No** | Not tested | Wiki claims unverified; container layout unknown; Q-07. |

"Generic archive copy only" means the format-agnostic `archive extract` command can copy the
entry's bytes; it does not interpret or validate them.

## Other domains (not registered formats)

| Domain | What is known | Tooling | Reconstruction status |
|---|---|---|---|
| Audio (`.wav` entries, sound packs) | 11,907 `.wav` entries; UNI2-IM `Music`/`VoicesAndSound` modules; wiki claims about Ogg Vorbis substitution | None (archive copy only) | **No**; formats and substitution rules unverified (Q-08). |
| Replays | `uni2.replay` functions registered, including compact replay helpers; files live outside `d/` | None | **No**; layout unknown (Q-09). |
| Animation | Patterns/sprites exist in `.pat`; no timing/keyframe data verified | Structural PAT inspection only | **No**; semantics and playback unknown. |
| Palettes (runtime) | `Palettes` module and `BasePals` PNG lookup confirmed in source | None | **No**; `BasePals` sheet layout unknown (Q-10), `.pal` unknown (Q-05). |
| Characters | `data/` entries and `.ha6` count; `BasePals` naming convention | Archive copy only | **No**; character data formats unknown (Q-06). |
| Stages | `bg` entries, stage file names, `StageIcons` pack format parsed by UNI2-IM source (not by our toolkit) | Archive copy only | **No**; model/texture/list formats unverified (Q-07). |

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
