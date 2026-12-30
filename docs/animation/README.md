# Animation

`PAniDataFile` (`.pat`) is the container that holds named **patterns** of sprites, and patterns
are the closest thing to animation data this project has verified. What the fields mean for
playback and timing is **not** verified.

**Confidence:** CONFIRMED (structural subset) for the pattern/sprite/part tag walk across all
591 installed `.pat` entries (E-011; see [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)).
**UNKNOWN** for timing, keyframes, interpolation, playback order, looping, blending, `PRAS`
semantics and rendering.

## What is confirmed

- A `.pat` starts with zero or more pattern blocks (`P_ST` followed by `PANA` with a 1-byte
  length and name), then top-level parts (`PPST`) and atlases (`PGST`) until `_END`
  (`src/Screens/PatReader.cpp:352-422,436-461`). `PANA` is optional in the installed files:
  12 unnamed `P_ST` patterns occur in 3 files; our parser continues the structural walk and
  records `patterns_without_pana`, whereas `PatReader` stops (E-011).
- Each pattern contains an ordered list of sprites. Each sprite starts with `PRST` and carries
  tags for part ID (`PRID`), position (`PRXY`), zoom (`PRZM`), tint (`PRCL`), priority (`PRPR`),
  blend (`PRAL`), angles (`PRA3`) and `PRAS` (two i32, 1,772 occurrences).
- `P_ED` ends a pattern; `PPED` ends a part; `PGED` ends an atlas.
- Pattern lookup matches an exact name first, then a name trimmed of leading/trailing spaces and
  tabs (`PatReader.cpp:424-432,463-478`).
- Verified sample counts (E-004):

| File | Patterns | Sprites | Average sprites/pattern | Parts | Atlases |
|---|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 2.6 | 198 | 3 |
| `round_d00.pat` | 322 | 5,391 | 16.7 | 219 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 27.8 | 37 | 1 |

- Full installed census (E-011): **591/591** files parse with 0 issues; 78,422 patterns, 675,695
  sprites, 93,938 parts, 911 atlases; 0 missing sprite→part references; 25 files contain
  duplicate pattern names (150 excess occurrences); 93,915/93,938 parts follow the `PPSS` size
  relation from `PPUV` and `PPTE` (99.976%; 23 outlier parts in 8 deduplicated groups).
- Unknown tags are skipped by byte resynchronisation; unknown tags inside a pattern are skipped
  one byte at a time (`PatReader.cpp:379-385`).

## What is not verified

- **Timing and keyframes.** No frame durations, keyframe tables or interpolation curves have
  been identified. It is not established whether each pattern is one frame, a pose, a timeline
  or something else. `PRAS` runtime meaning is **UNKNOWN**.
- **Field semantics.** Units and effects of `x/y`, `zoom`, `tint`, `priority`, `blend`,
  `pitch/yaw/turns`, `PRAS`, pivot, UV and `PPTE`/`PGTE` reference sizes (Q-02).
- **Playback.** How the game selects patterns, sequences them, loops them or blends sprites.
- **Complete grammar.** Unknown tags skipped by resynchronisation were not enumerated across
  all 591 files (Q-01); 64,891/88,082 non-zero `PPTP` references point to atlas IDs not embedded
  in the same file (Q-03).
- **Reconstruction.** There is no writer, no RLE encoder and no runtime test (Q-04).

## Practical use today

You can inspect the structural pattern/sprite data and extract atlas textures:

```bash
uni2-mod-doc pat inspect /tmp/uni2/round_d00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/round_d00.pat /tmp/uni2/round_d00-dds
```

The JSON includes `counts.patterns_without_pana`, each pattern's name, offset, name length,
`has_pana`, sprite count and (in the full JSON) each sprite's fields (including `pras`). Each
part includes `reference_size` when `PPTE` is present, and each atlas includes `reference_size`
from `PGTE`. Keep extracted textures outside the repository.

## Sources

- `src/Screens/PatReader.cpp:301-478`
- `docs/research/evidence-log.md` E-004, E-005, E-011
- [open-questions.md](../research/open-questions.md) Q-01, Q-02, Q-03, Q-04
