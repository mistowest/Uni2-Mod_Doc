# Open questions

The research backlog behind [ROADMAP.md](../../ROADMAP.md). Each question states why it matters,
what is known today, and what evidence would resolve it. Nothing here is a commitment to
implement a writer or converter.

## Q-01 — What tags exist across all `.pat` files, and what does `PatReader` skip?

- **Why it matters:** the structural reader mirrors `PatReader.cpp`'s resynchronising byte scan.
  Unknown tags are skipped by searching for the next known tag, which can hide fields or whole
  sections. A full tag census tells us how much of the format is actually understood.
- **Known (0.4.0):** all **591/591** installed `.pat` entries (1,689,309,167 bytes) parse with
  zero issues: 78,422 patterns, 675,695 sprites, 93,938 parts and 911 atlases (911 valid DDS
  headers; 480 direct, 431 RLE, all 431 RLE streams complete). Three files contain 12 unnamed
  `P_ST` patterns without `PANA`; our parser intentionally continues structurally while
  `PatReader` stops its pattern walk. `PRAS` occurs 1,772 times in 4 files; `PPTE` is present in
  all parts and `PGTE` in all atlases (E-011).
- **Still open:** unknown tags skipped by resynchronisation were not enumerated or counted across
  all files; the complete grammar, `PRAS` meaning, `PPTE`/`PGTE` reference-size semantics and the
  8 deduplicated `PPSS` size-relation outlier groups remain **UNKNOWN**.
- **How to resolve:** instrument the tag walk to count every recognised and skipped tag per
  context across all 591 files (aggregate counts only), then inspect representative files with
  skipped bytes.
- **Exit criterion:** census report with every tag either documented or listed as unknown with
  counts.

## Q-02 — What do the sprite and part fields mean at runtime?

- **Why it matters:** field positions are source-confirmed (`PRXY`, `PRZM`, `PRCL`, `PRPR`,
  `PRAL`, `PRA3`, `PRFL`, `PRRV`, `PRSP`, `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`, `PPPP`,
  `PPJP`), but their effects (coordinate units, zoom/rotation semantics, blend modes, priority,
  draw order, pivot) are not verified. Writing a valid `.pat` requires this.
- **Known:** `PatReader` reads and exposes these fields; `PRA3` reads floats at +8/+12/+16;
  `PRAL` is a single byte; parts have UV, pivot, size and atlas ID. 0.4.0 adds `PRAS` (two i32)
  and `PPTE`/`PGTE` low-u16 reference sizes; the `PPSS` relation
  `size == (PPUV * reference_size) // 256` holds for 99.976% of parts (E-011). None of the
  runtime meanings is known.
- **How to resolve:** controlled experiments (changing one field in a copy of a `.pat` loaded by
  the game via UNI2-IM's file override) with screenshots or logs, or cross-checking against other
  French-Bread engine documentation where licences permit. Runtime experiments inside the game
  remain out of scope for this repository's read-only toolkit (Windows Python runs under Wine are
  covered in E-008, but no in-game behaviour was executed).
- **Exit criterion:** documented semantics with experimental evidence per field, or explicit
  UNKNOWN status.

## Q-03 — Why do parts reference atlas IDs that have no `PGST` block in the same file?

- **Known (0.4.0):** 88,082 non-zero `PPTP` references exist across all 591 files; 64,891
  (73.67%) point to an atlas ID not embedded in the same file. 543 files have at least one such
  reference and 44 resolve all references internally; 121 distinct missing atlas IDs and 20
  distinct present IDs were observed. The three initial sample files showed the same pattern
  (9/12/8 parts).
- **Hypothesis (unverified):** shared/global atlas IDs resolved elsewhere by the engine.
- **How to resolve:** correlate missing IDs with atlas IDs defined in other `.pat` files and
  inspect engine/UNI2-IM code paths that load shared atlases.
- **Exit criterion:** explained or recorded as an open observation.

## Q-04 — Can a `.pat` be rebuilt and accepted by the game?

- **Why it matters:** this is the core reconstruction question for sprites and screen art.
- **Known:** we can parse, decode RLE and extract DDS for the verified subset, and the structural
  census covers all 591 installed files. We have no RLE encoder, no writer, and no runtime test.
- **Prerequisites:** Q-01, Q-02, Q-03, plus an RLE encoder verified against real streams, plus a
  byte-identical round-trip test on a sample of real files, plus a runtime acceptance test.
- **Status:** **not started; gated.** No reconstruction is claimed.

## Q-05 — What is the `.pal` binary layout?

- **Why it matters:** 114 `.pal` entries exist; UNI2-IM has palette features, and its wiki says
  `.pal` is the game's format written by Hantei-kun.
- **Known (0.4.0):** all 114 `.pal` files are 133,136 B with header `(65535,1,0,130)`, 130 blocks
  of 1,024 B, 256 4-byte entries per block with alpha 255 in all entries, and 29 unique SHA-256
  groups. The common tail layout (blocks 0, 1–39, 0) holds in 106/114 files; the 8 exceptions are
  the `chr008` (67 unique blocks) and `chr010` (79) files. Block 0 RGB matches the `PLTE` RGB of
  the 30 shipped `BasePals` PNGs (correlation only). UNI2-IM's `BasePals.cpp` and `PngPalette.cpp`
  were audited; `src/Palette/PaletteFile.cpp` is UNI2-IM's own `.pal` format and is not the game
  format (E-014).
- **Still open:** runtime slot/costume mapping, what the non-zero blocks mean, palette sharing
  protocol and whether modified `.pal` files are accepted. Hantei-kun was not inspected.
- **How to resolve:** controlled runtime experiments and source/xref analysis; do not infer the
  format from PNG assets.
- **Exit criterion:** verified layout/runtime mapping or UNKNOWN with documented observations.

## Q-06 — What is `.ha6`?

- **Why it matters:** 143 entries, many under `data\chrNNN\...`; UNI2-IM's wiki uses
  `data\chr002\chr002.ha6` as an example of a replaced game file.
- **Known (0.4.0):** all 143 files (18,944,168 B) share an exact 49-byte prefix: ASCII
  `Hantei6DataFile` + 17 NUL bytes, `_STR` + LE u32 1000, `PSTR` + u32 0, then byte `P`. Raw byte
  scans find `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED` in
  all 143, and other tags in subsets (`AFOF` 142, `ASSM`/`AFF1` 116, etc.). UNI2-IM
  `CgImage.cpp:380-459` byte-scans `edit_chrNNN.ha6` for `PSTR`, `AFGX` and `AFOF`; other patch
  files reference `.ha6` paths (E-019).
- **Still open:** full grammar, field meanings, whether it is a container/script/table, and
  runtime behaviour.
- **Exit criterion:** documented container/format or explicit UNKNOWN.

## Q-07 — Is the `fbxex` stage-model description in UNI2-IM's wiki correct?

- **Why it matters:** `wiki/Stage-models.md` gives a detailed container layout and claims
  byte-for-byte rebuilds of the shipped stages.
- **Known (0.4.0):** 29 stage directories (`bg001`–`bg028`, `bg090`) contain `bg.fbx.bin` and
  `bg.fbx.json`. All 29 binaries parse as magic `fbxex\0\0\0` + 8 zero bytes + 4 blocks with no
  trailing bytes; counts/order/texture names/node types/blend/alpha/anime frames match the JSON in
  29/29 (material float values match up to JSON decimal rounding in 6 stages). Totals include 691
  textures, 5,516 materials, 6,634 nodes, 1,425,937 anime frames, 5,325 meshes and 2,562,679
  vertices. The seven `.fbx` entries are ASCII FBX (`; FBX 6.0`/`7.0`), not binary Kaydara. Stage
  directories also contain 735 `.dds` (DXT1/5/3) and 81 `.img` files in 27 dirs, while `bg027` and
  `bg028` have no `.img`; `bg\bg65535` has three `.img` and no `bg.fbx.bin` (E-017, E-018).
- **Still open:** conversion/runtime behaviour, the wiki's "28 shipped stages" versus the 29
  directories observed, and byte-for-byte rebuild acceptance.
- **Exit criterion:** wiki description verified (CONFIRMED) or corrected with evidence.

## Q-08 — How does audio substitution work in UNI2-IM, and what are the audio containers?

- **Why it matters:** 11,907 `.wav` entries; UNI2-IM's wiki describes voice/sound packs and Ogg
  Vorbis substitution with WAV/MP3 conversion.
- **Known (0.4.0):** all 11,907 `.wav` files are RIFF/WAVE PCM tag 1, 48 kHz, 16-bit, mono 11,891
  / stereo 16, with 0 parse errors and total duration 48,304.453 s. The 28 character SE lists and
  the normal SE list contain 10,201 lines and 5,794 `file=` attributes; `Bgm\bgm.txt` has 52
  `File`/`IsLoop`/`LoopPos` keys, 1 `Volume` key and 16 comment lines (content not reproduced).
  UNI2-IM's `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` and `ModFiles.cpp`
  were audited (E-013, E-020).
- **Still open:** exact runtime substitution/conversion/caching rules, loop metadata, mixing and
  decoding behaviour; no audio parser/tooling exists.
- **Exit criterion:** verified container facts and substitution rules with controlled runtime
  tests; a format page only if a container is understood.

## Q-09 — What are the replay file and compact replay formats?

- **Why it matters:** UNI2-IM exposes `uni2.replay.*` including `is_compact`, `pack_compact`,
  `unpack_compact`, `inspect_compact` (`LuaBindingsCore.cpp:1448-1462`). Replays are a common
  modding target.
- **Known (0.4.0):** aggregate-only survey of 918 `.rep` files under `UNI2-IM/Replays`: wrapper
  `UNI2IMRP` v3, record size 31,368, 128-byte name block, deflate OK 918/918, inner versions
  101/100/0, payload magic `MBTLReplayFile\0\0`, locked 0, winner 0/1. Source read in
  `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp` and `ReplayArchive.cpp` (E-015).
  Samples may contain player identifiers and were not stored or committed.
- **How to resolve:** source-guided structural parsing with redaction/aggregation only, plus
  controlled runtime tests; never commit replay samples or identifiers.
- **Exit criterion:** documented verified layout with PII safeguards, or explicit UNKNOWN.

## Q-10 — What are `BasePals` PNG sheets and how do they relate to palettes?

- **Why it matters:** `BasePals.cpp:16-19,87-106` loads `BasePals\<name>.png` with sets and
  revisions (up to 128 characters × 4 sets × 4 revisions).
- **Known (0.4.0):** the 30 shipped PNGs (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`) are
  1,500×1,300 8-bit indexed images with a 768-byte `PLTE`, 1-byte `tRNS` `00`, 256 distinct
  indices and no CRC errors. Their `PLTE` RGB matches `.pal` block 0 in all 30 files (observed
  correlation only). UNI2-IM's `PngPalette.cpp` `Write` has no callers; `Read` and `Recolour`
  have callers in `PaletteWindow.cpp` (E-014).
- **Still open:** the sheet layout semantics (swatches vs thumbnails), how the game or UNI2-IM
  renders them, and runtime palette behaviour.
- **How to resolve:** source reading of palette editor/thumbnail consumers and controlled runtime
  tests without committing assets.

## Q-11 — Which game/UNI2-IM versions change the verified facts?

- **Why it matters:** the game updates; UNI2-IM's API and modules change. The pinned commit and
  build ID make re-verification bounded.
- **How to resolve:** when a new build is observed, re-run `archive scan`, re-check the PE stamp
  against `info.h`, and diff UNI2-IM's `AddonApi.h`, `FeatureCatalog.cpp`, manifest parsers and
  Lua registration tables against the pinned commit.

## Q-12 — Do the archive index header/folder/entry dwords have meaning?

- **Known (0.4.0):** header dword at +8 equals both the archive file size and the sum of entry
  sizes (27/27); folder dword at +4 equals the cumulative entry count before that folder
  (1,126/1,126); folder dword at +8 follows a cumulative-offset recurrence
  (`u2[i] = (u2[i-1] + start_offset_i) mod 2^32`, 1,126/1,126); folders are contiguous from
  archive offset 0. Entry `field0` (always 0) and `field4` (often a DDS surface size) remain
  uninterpreted (E-010).
- **How to resolve:** statistical correlation of entry `field4` with payload types and source
  reading of other readers. Until then, record the semantics as UNKNOWN.

## Q-13 — What does the archive `EndsWithNoCase` folder lookup mean in practice?

- **Known:** `GameArchive.cpp:202-211,227-249` matches folders exactly first, then by suffix
  (`EndsWithNoCase`), and names case-insensitively. Our `ArchiveIndex.find` mirrors this. E-010
  found 210 suffix-collision groups (group sizes 2, 9, 10, 18 and 29 folders; the 29-folder group
  is repeated across the language trees) and 1,239 file names duplicated across folders.
- **Question:** whether suffix matching is intentional for virtual path aliases or an
  implementation convenience, and whether it can return the wrong folder when names collide.
- **How to resolve:** source reading of callers and runtime path-resolution tests. Our
  `extract_virtual_path` picks the first valid index in sorted index-name order and documents
  this; it does not claim to match UNI2-IM's global folder order.

## Q-14 — What do the loose DDS `NVT3` bytes and dword 72 mean?

- **Known (0.4.0):** bytes 68–71 are ASCII `NVT3` in 2,070 of 2,809 loose DDS files; the dword at
  72 is 0 in 1,540 and 1 in 530 files. UNI2-IM's `DdsImage.cpp` never reads either field and its
  writer emits 44 zero reserved bytes. All 2,809 payload lengths match the base surface or mip
  chain (E-016).
- **How to resolve:** engine code/xref or controlled texture-loading experiments; token absence
  from the `uni2.exe` string scan is not proof.

## Q-15 — What are the `.img` size fields and pixel semantics?

- **Known (0.4.0):** all 84 `.img` entries share five LE i32 `(0,7,2,dword3,dword4)` and payload
  length `20 + dword3*dword4*4`; `StageArchive.cpp` validates only the first 8 bytes as magic
  (E-018). Most files have `dword3=4096` and `dword4` 1 or 2; `bg\bg65535` has small
  `(1,1)`/`(1,2)` variants.
- **How to resolve:** engine reading/xref or controlled stage tests; pixel format and meaning of
  the two size fields are UNKNOWN.
