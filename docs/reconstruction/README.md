# Reconstruction overview

**Reconstruction** means producing a file that the game (or UNI2-IM) accepts in place of an
original resource. It is a separate problem from **extraction**: copying bytes out of an archive
or decoding a payload proves nothing about whether a modified or rebuilt file will load, render or
behave correctly.

> **Current status (0.4.0): no reconstruction is implemented or claimed.** The toolkit, MCP
> server and skills are read-only apart from extraction to explicit caller-chosen paths. There is
> no archive repacker, PAT writer, RLE encoder, DDS encoder, palette writer, model converter or
> audio pipeline. See [readiness-matrix.md](readiness-matrix.md) for the per-format breakdown.

## Why extraction is not reconstruction

For a resource to be rebuilt, at least five things must be known:

1. **Complete layout.** Every byte of the original must be understood or preserved. A parser that
   resynchronises on known tags can extract some fields while silently skipping unknown sections.
   That is sufficient for inspection but not for faithful rewriting.
2. **Field semantics.** Positions and sizes are not enough: coordinate units, blend modes,
   priorities, UV conventions, timing and engine references determine whether a rebuilt file
   behaves like the original.
3. **Encoding.** Reading an RLE stream or a DDS header does not provide an encoder. Round-trip
   compatibility (decode → encode → decode, and ideally byte comparison where the format permits
   it) must be tested.
4. **Runtime acceptance.** The game must load the rebuilt file without crashing and show the
   intended result. This requires controlled runtime testing with UNI2-IM or a game copy, which
   this project has not performed.
5. **Safe distribution.** Even a technically valid file must respect copyright and the project's
   no-assets policy. Tools may operate on user-supplied files; the repository must not contain
   game resources.

## What is verified today

| Area | Read | Write / rebuild | Evidence |
|---|---|---|---|
| `d/` archive index | Parsed, validated, entries extracted; field correlations recorded | None | [data-archive-index.md](../formats/data-archive-index.md), E-003/E-010 |
| `PAniDataFile` (`.pat`) | Structural subset parsed and validated across all 591 installed files (0 issues) | None | [panidatafile-pat.md](../formats/panidatafile-pat.md), E-004/E-005/E-011 |
| PAT atlas RLE | Decoded; 431/431 installed RLE atlases complete | No encoder | [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads) |
| DDS payloads from PAT atlases | Header validated, extracted byte-for-byte; 911/911 PAT atlases valid | No DDS writer or pixel codec | [dds.md](../formats/dds.md) |
| Loose `.dds` entries | Structurally surveyed (2,809); no toolkit parser | None | [dds.md](../formats/dds.md), E-016 |
| `.ha6`, `.pal`, `fbxex` stage models | Structural observations only; not parsed | None | [ha6.md](../formats/ha6.md), [pal.md](../formats/pal.md), [fbxex-stage-model.md](../formats/fbxex-stage-model.md) |
| `.cg`, `.img`, lists/CSV/TXT/audio/replays | Read-only aggregate surveys; no toolkit parser | None | [audio/README.md](../audio/README.md), [open-questions.md](../research/open-questions.md) |

The fact that all 591 `.pat` files parse cleanly, 431 RLE atlases decode to their declared length,
and 911 PAT atlas payloads have valid DDS headers does **not** establish that a modified `.pat`,
atlas or DDS is accepted by the game. Structural surveys of other extensions likewise do not
provide readers, writers or runtime acceptance.

## Gates for any future writer or converter

Every future writing capability must pass all gates below, documented in the evidence log and
covered by tests, before it is exposed in the CLI, registry or any Skill/MCP surface:

| Gate | Requirement |
|---|---|
| **G1 — Complete evidence** | Layout and all tags/fields needed for the operation are documented with game + source evidence; remaining unknown fields are either proven invariant or preserved byte-for-byte. |
| **G2 — Synthetic round-trip** | Encoder is tested on synthetic fixtures with known bytes; decode(encode(x)) matches x and, where the format allows, encode(decode(original)) matches the original byte-for-byte. |
| **G3 — Real-file round-trip** | On a sample of real files kept outside the repository, a no-op rebuild reproduces the original hash (or a documented, bounded difference). Hashes and counts are logged, never the assets. |
| **G4 — Runtime acceptance** | The game with UNI2-IM loads the rebuilt file in a controlled test; the result is recorded with game build, UNI2-IM commit and observations. Without this gate, status stays EXPERIMENTAL at best. |
| **G5 — Safety and hygiene** | Writers refuse unsafe paths/overwrites by default, never modify the game in place without explicit output paths, and keep all game-derived output out of the repository. |

The registry enforces two static invariants already: `reconstruction_implied` must be `false`, and
`write`/`reconstruct` tooling flags cannot be `true` in 0.x. The MCP server and skills expose no
writer or reconstruction tool; adding one would have to pass the gates above first.

## Research order

The roadmap in [ROADMAP.md](../../ROADMAP.md) orders the prerequisites:

1. Unknown-tag frequency census and resynchronisation audit across all 591 `.pat` entries (Q-01);
   the structural full-file parse census is done (E-011).
2. Sprite/part field semantics (Q-02) and shared atlas references (Q-03), including the 64,891
   unresolved non-zero `PPTP` references and 8 `PPSS` outlier groups.
3. RLE encoder and `.pat` writer research (Q-04) only after 1–2.
4. Further read-only surveys or controlled runtime tests for `.pal` (Q-05), `.ha6` (Q-06), `fbxex`
   stage models (Q-07), audio substitution (Q-08), replays (Q-09), shared palettes (Q-10) and the
   other open questions Q-11–Q-15. Structural surveys for these areas are recorded in E-012–E-020
   but do not constitute parsers or acceptance tests.

Until then, tools can inspect, validate and extract; they cannot rebuild.

## Legal and ethical boundary

- Game resources are copyrighted. Extraction is for local research only; outputs stay outside the
  repository and are deleted when no longer needed.
- Do not ship tools that bundle or download game assets.
- Online play with modified game data is out of scope unless both sides run identical changes;
  UNI2-IM's own documentation notes host-version effects for `GamePatches`.
- See [SECURITY.md](../../SECURITY.md) and [CONTRIBUTING.md](../../CONTRIBUTING.md).
