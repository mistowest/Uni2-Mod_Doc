# Open questions

The research backlog behind [ROADMAP.md](../../ROADMAP.md). Each question states why it matters,
what is known today, and what evidence would resolve it. Nothing here is a commitment to
implement a writer or converter.

## Q-01 — What tags exist across all `.pat` files, and what does `PatReader` skip?

- **Why it matters:** the structural reader mirrors `PatReader.cpp`'s resynchronising byte scan.
  Unknown tags are skipped by searching for the next known tag, which can hide fields or whole
  sections. A full tag census tells us how much of the format is actually understood.
- **Known:** 591 `.pat` entries exist in the installed archives; 3 were examined in depth
  (`sys_combo00.pat`, `round_d00.pat`, `round_tutorial00.pat`). All three parse cleanly with the
  `PatReader` tag subset.
- **How to resolve:** read-only scan of every `.pat` entry (extracted to a temp directory one at a
  time), aggregating tag frequencies, resynchronisation jumps, issue counts, atlas formats and
  storage modes. Publish aggregate counts only. Then inspect representative files with unknown
  tags.
- **Exit criterion:** census report in the evidence log; every tag either documented or listed as
  unknown with counts.

## Q-02 — What do the sprite and part fields mean at runtime?

- **Why it matters:** field positions are source-confirmed (`PRXY`, `PRZM`, `PRCL`, `PRPR`,
  `PRAL`, `PRA3`, `PRFL`, `PRRV`, `PRSP`, `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`, `PPPP`,
  `PPJP`), but their effects (coordinate units, zoom/rotation semantics, blend modes, priority,
  draw order, pivot) are not verified. Writing a valid `.pat` requires this.
- **Known:** `PatReader` reads and exposes these fields; `PRA3` reads floats at +8/+12/+16;
  `PRAL` is a single byte; parts have UV, pivot, size and atlas ID.
- **How to resolve:** controlled experiments (changing one field in a copy of a `.pat` loaded by
  the game via UNI2-IM's file override) with screenshots or logs, or cross-checking against other
  French-Bread engine documentation where licences permit. Runtime experiments inside the game
  remain out of scope for this repository's read-only toolkit (Windows Python runs under Wine are
  covered in E-008, but no in-game behaviour was executed).
- **Exit criterion:** documented semantics with experimental evidence per field, or explicit
  UNKNOWN status.

## Q-03 — Why do parts reference atlas IDs that have no `PGST` block in the same file?

- **Known:** 9/12/8 parts in the three sampled files reference atlas IDs not defined in that file
  (for example IDs 1, 16, 46–49, 198). No duplicate pattern names; all sprites reference existing
  parts.
- **Hypothesis (unverified):** shared/global atlas IDs resolved elsewhere by the engine.
- **How to resolve:** census of atlas ID ranges across all `.pat` files and correlation with
  atlas IDs present in other files or in game code/UNI2-IM patches.
- **Exit criterion:** explained or recorded as an open observation.

## Q-04 — Can a `.pat` be rebuilt and accepted by the game?

- **Why it matters:** this is the core reconstruction question for sprites and screen art.
- **Known:** we can parse, decode RLE and extract DDS for the verified subset. We have no RLE
  encoder, no writer, and no runtime test.
- **Prerequisites:** Q-01, Q-02, Q-03, plus an RLE encoder verified against real streams, plus a
  byte-identical round-trip test on a sample of real files, plus a runtime acceptance test.
- **Status:** **not started; gated.** No reconstruction is claimed.

## Q-05 — What is the `.pal` binary layout?

- **Why it matters:** 114 `.pal` entries exist; UNI2-IM has palette features, and its wiki says
  `.pal` is the game's format written by Hantei-kun.
- **Known:** `.pal` exists in archives; UNI2-IM also uses PNG `BasePals` sheets (`chrNNN.png`,
  variants) for its palette editor/thumbnails, which are a different thing from `.pal` files.
- **How to resolve:** inspect real `.pal` files read-only (sizes, headers, entropy, comparison
  across characters/palettes), inspect UNI2-IM palette source to see what it reads/writes, and if
  needed consult Hantei-kun after confirming its licence. Do not infer `.pal` from PNG assets.
- **Exit criterion:** verified layout or UNKNOWN with documented observations.

## Q-06 — What is `.ha6`?

- **Why it matters:** 143 entries, many under `data\chrNNN\...`; UNI2-IM's wiki uses
  `data\chr002\chr002.ha6` as an example of a replaced game file. It is likely character or
  script data but this is unverified.
- **How to resolve:** examine real `.ha6` files read-only (header bytes, size distribution,
  repeated structure, relationship to `.csv`/`.txt` tables and `script\` entries), and inspect
  UNI2-IM patches that touch character data.
- **Exit criterion:** documented container/format or explicit UNKNOWN.

## Q-07 — Is the `fbxex` stage-model description in UNI2-IM's wiki correct?

- **Why it matters:** `wiki/Stage-models.md` gives a detailed container layout (magic `fbxex`,
  texture/material/node/anime blocks, vertex format, animation tracks) and claims byte-for-byte
  rebuilds. If accurate, it is a major asset for stage research; if not, readers need to know.
- **Known:** `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt`
  and `.pat`/`.dds` entries exist under `bg\bgNNN` in the archives; 7 `.fbx` entries exist.
- **How to resolve:** read-only parse of a few `bg.fbx.bin` entries against the wiki's described
  structure; check magic, block sizes, counts, offsets, vertex counts and matrix shapes. Do not
  commit extracted model data.
- **Exit criterion:** wiki description verified (CONFIRMED) or corrected with evidence.

## Q-08 — How does audio substitution work in UNI2-IM, and what are the audio containers?

- **Why it matters:** 11,907 `.wav` entries; UNI2-IM's wiki describes voice/sound packs under
  `UNI2-IM\Sounds` and Ogg Vorbis substitution with WAV/MP3 conversion.
- **Known:** wiki documentation claims; `se` folder dominates the archive inventory. Our toolkit
  does not parse audio.
- **How to resolve:** source audit of the sound-pack and audio-loading code in UNI2-IM, plus
  read-only inspection of a few `.wav` headers (RIFF/WAVE, codec, sample rate, channels) and
  sound list entries (`se` `.lst`/`.csv`?). Keep extracted audio out of the repository.
- **Exit criterion:** verified container facts and substitution rules; a format page if a
  container is understood.

## Q-09 — What are the replay file and compact replay formats?

- **Why it matters:** UNI2-IM exposes `uni2.replay.*` including `is_compact`, `pack_compact`,
  `unpack_compact`, `inspect_compact` (`LuaBindingsCore.cpp:1448-1462`). Replays are a common
  modding target.
- **How to resolve:** inspect replay files in the game's save area (not in `d/`), read UNI2-IM
  replay code, document layout only when verified. Replays may contain player identifiers; treat
  samples as private and never commit them.

## Q-10 — What are `BasePals` PNG sheets and how do they relate to palettes?

- **Why it matters:** `BasePals.cpp:16-19,87-106` loads `BasePals\<name>.png` with sets and
  revisions (up to 128 characters × 4 sets × 4 revisions). Their image layout (sheet dimensions,
  palette swatches or character thumbnails) is not verified here.
- **How to resolve:** source reading of palette editor/thumbnail consumers and read-only
  inspection of a synthetic or real PNG's dimensions (without committing the asset).

## Q-11 — Which game/UNI2-IM versions change the verified facts?

- **Why it matters:** the game updates; UNI2-IM's API and modules change. The pinned commit and
  build ID make re-verification bounded.
- **How to resolve:** when a new build is observed, re-run `archive scan`, re-check the PE stamp
  against `info.h`, and diff UNI2-IM's `AddonApi.h`, `FeatureCatalog.cpp`, manifest parsers and
  Lua registration tables against the pinned commit.

## Q-12 — Do the archive index header/folder/entry dwords have meaning?

- **Known:** header dword at +8, folder dwords at +4/+8, entry dwords at +0 (always 0 in the
  installed game) and +4 (often a DDS surface size) were observed but not interpreted.
- **How to resolve:** statistical correlation across all 20,188 entries and source reading of
  other readers (UNI2-IM only reads offset/size/name for entries and the count for folders).
  Until then, record them as uninterpreted fields.

## Q-13 — What does the archive `EndsWithNoCase` folder lookup mean in practice?

- **Known:** `GameArchive.cpp:202-211,227-249` matches folders exactly first, then by suffix
  (`EndsWithNoCase`), and names case-insensitively. Our `ArchiveIndex.find` mirrors this.
- **Question:** whether suffix matching is intentional for virtual path aliases or an
  implementation convenience, and whether it can return the wrong folder when names collide.
- **How to resolve:** census of folder names where one is a suffix of another; source reading of
  callers. Our `extract_virtual_path` picks the first valid index in sorted index-name order and
  documents this; it does not claim to match UNI2-IM's global folder order.
