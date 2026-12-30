# Audio

Audio files make up the largest part of the installed game's `d/` archives by entry count. The
0.4.0 read-only survey verified the `.wav` container format and audio-list structures and audited
related UNI2-IM source, but runtime substitution, conversion and caching behaviour remain
**UNKNOWN**.

## What is confirmed

- The installed `d/` inventory contains **11,907** archive entries ending in `.wav`; the
  top-level `se` folder alone holds 11,908 entries of all extensions, and `Bgm` holds 1
  ([evidence-log.md](../research/evidence-log.md) E-003, E-020).
- **All 11,907 `.wav` entries** (4,641,533,038 B; min 7,674, max 2,918,422 B) are RIFF/WAVE with
  `riff_size + 8 == file size`, PCM tag 1, 48,000 Hz, 16-bit, `fmt ` size 16; mono 11,891 /
  stereo 16; block-align formula matches 11,907/11,907; data chunks even; 0 parse errors (E-020).
  Chunk sequences: `fmt+data` 11,873; `fmt+data+LIST+id3 ` 17; `fmt+data+LIST+iXML` 16;
  `fmt+data+_PMX+DISP` 1. Data bytes total 4,640,988,498; total frames 2,318,613,765; total
  duration 48,304.453 s.
- Top audio directories: `se\battle_se` 5,499 files / 730,889,750 B / 7,592.137 s; `se\talk`
  2,253 / 2,521,775,546 B / 26,267.463 s; `se\normal_se` 2,117 / 290,940,878 B / 3,009.049 s;
  `se\gallery` 677 / 180,510,522 B / 1,880.008 s; `se\winner_message` 578 / 736,835,246 B /
  7,675.102 s; `se\mainmenu_se` 470 / 57,536,244 B / 599.12 s (the top 10 cover all 11,907 files;
  full list in E-020).
- **Audio lists:** 28 `chrNNN_se_list.txt` files (9,972 lines) contain 84 `Path.append(` calls
  (3 per file, all associated with `Status.resize`) and 5,791 `file=` attributes;
  `se\normal_se_list.txt` has 229 lines, 0 `Path.append(` calls, 3 `file=` attributes and 11
  comment lines. Combined: 29 lists, 10,201 lines, 5,794 `file=` attributes (E-013, E-020).
- **`Bgm\bgm.txt`:** 4,865 B, 291 CRLF lines, cp932; key occurrences `File` 52, `IsLoop` 52,
  `LoopPos` 52, `Volume` 1; 16 comment lines; no `.ogg` or `.wav` mentions. Japanese comment/value
  content is not reproduced in this repository (E-013).
- The Lua API registers `uni2.music.*` (14 functions) and `uni2.sound.*` (6 functions); names
  are source-confirmed, semantics were not audited
  (`src/Addons/LuaBindingsMedia.cpp:732-748,796-804`). See
  [lua-api.md](../improvement-mod/lua-api.md).
- **Source audit:** `src/Game/Audio/SeList.cpp:12-15` defines `Path.append(`, `file=`, `path=`
  and `};`; `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`;
  `AudioFile.cpp:517-536,617-663`; `ModFiles.cpp:413-431,524-531` (E-020).
- UNI2-IM's feature catalogue includes two related modules
  (`src/Core/Config/FeatureCatalog.cpp:6,15`):
  - `Music` — "Soundpacks, your tracks and the rules for what plays where." (repair default 0)
  - `VoicesAndSound` — "Voice swaps and sound effect packs." (repair default 0)
- File Mods can override archive paths; UNI2-IM's wiki gives `se\normal_se\SE000.wav` as an
  example of a virtual path (`wiki/Replacing-game-files.md`, documentation claim).
- The toolkit does **not** parse, decode, convert or write audio. Only generic archive
  extraction applies. `uni2.exe` contains the ASCII token `RIFF` twice (E-020); token presence is
  binary-string evidence only.

## What UNI2-IM's wiki claims (documentation only)

From `wiki/Voices-and-sound.md` and related wiki pages at the pinned commit:

- The game engine reads WAV from its own archive; loose WAV files play silent.
- Sound substitution requires Ogg Vorbis; WAV/MP3 inputs are converted and cached.
- Sound packs live under a mod-managed folder and are selected through the overlay.

The container format is now verified, but these runtime/conversion claims were **not** verified
against runtime behaviour here. Treat them as leads (Q-08).

## What is not known

- Exact runtime substitution/conversion/caching rules, loop metadata interpretation, mixing and
  decoding behaviour.
- How `Bgm`, `se`, `.lst`/`.csv` tables and voice files are addressed by the engine at runtime.
- Whether a modified audio file would be accepted by the game.

## Remaining work (read-only first)

1. Audit UNI2-IM's sound-pack and audio-loading call paths more deeply, citing exact source
   lines; do not infer runtime rules from source alone.
2. Check how `Music` and `VoicesAndSound` layers feed the virtual file index
   (`src/Game/Files/ModFiles.cpp:526-529`).
3. Runtime substitution tests require a controlled in-game session outside this repository's
   read-only toolkit. Never commit audio files; `docs check` rejects `.wav`, `.ogg` and `.mp3`.

Tracked as Q-08 in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003, E-013, E-020
- `src/Core/Config/FeatureCatalog.cpp:6,15`
- `src/Addons/LuaBindingsMedia.cpp:732-748,796-804`
- `src/Game/Audio/SeList.cpp:12-15`; `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`; `AudioFile.cpp:517-536,617-663`
- `src/Game/Files/ModFiles.cpp:413-431,524-531`
- `wiki/Voices-and-sound.md`, `wiki/Replacing-game-files.md` (documentation claims)
- [formats/README.md](../formats/README.md) (no audio format registered)
