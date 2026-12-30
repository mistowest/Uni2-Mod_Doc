# Audio

Audio files make up the largest part of the installed game's `d/` archives by entry count, but
their binary formats and UNI2-IM's audio substitution pipeline have not been verified by this
project.

## What is confirmed

- The installed `d/` inventory contains **11,907** archive entries ending in `.wav`; the
  top-level `se` folder alone holds 11,908 entries of all extensions, and `Bgm` holds 1
  ([evidence-log.md](../research/evidence-log.md) E-003).
- There are 170 `.lst` entries and 1,785 `.csv` entries in the archives; their relationship to
  audio is not verified.
- UNI2-IM's feature catalogue includes two related modules
  (`src/Core/Config/FeatureCatalog.cpp:6,15`):
  - `Music` — "Soundpacks, your tracks and the rules for what plays where." (repair default 0)
  - `VoicesAndSound` — "Voice swaps and sound effect packs." (repair default 0)
- The Lua API registers `uni2.music.*` (14 functions) and `uni2.sound.*` (6 functions); names
  are source-confirmed, semantics were not audited
  (`src/Addons/LuaBindingsMedia.cpp:732-748,796-804`). See
  [lua-api.md](../improvement-mod/lua-api.md).
- File Mods can override archive paths; UNI2-IM's wiki gives `se\normal_se\SE000.wav` as an
  example of a virtual path (`wiki/Replacing-game-files.md`, documentation claim).
- The toolkit does **not** parse, decode, convert or write audio. Only generic archive
  extraction applies.

## What UNI2-IM's wiki claims (documentation only)

From `wiki/Voices-and-sound.md` and related wiki pages at the pinned commit:

- The game engine reads WAV from its own archive; loose WAV files play silent.
- Sound substitution requires Ogg Vorbis; WAV/MP3 inputs are converted and cached.
- Sound packs live under a mod-managed folder and are selected through the overlay.

These claims were **not** verified against UNI2-IM source or runtime here, and the source audit
did not cover the audio-loading code. Treat them as leads (Q-08).

## What is not known

- Whether `.wav` entries are really RIFF/WAVE PCM or another container with a `.wav` name; codec,
  sample rate, channel count and loop metadata.
- How `Bgm`, `se`, `.lst`/`.csv` tables and voice files are addressed by the engine.
- Exact sound-pack layout, conversion/caching rules and runtime substitution behaviour in
  UNI2-IM.
- Whether a modified audio file would be accepted by the game.

## How to investigate (planned, read-only)

1. Extract a few small `.wav` entries to a temp directory; inspect headers and sizes, record
   aggregate statistics and hashes only.
2. Audit UNI2-IM's sound-pack and audio-loading code, citing exact source lines.
3. Check how `Music` and `VoicesAndSound` layers feed the virtual file index
   (`src/Game/Files/ModFiles.cpp:526-529`).
4. Never commit audio files; `docs check` rejects `.wav`, `.ogg` and `.mp3`.

Tracked as Q-08 in [open-questions.md](../research/open-questions.md).

## Sources

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:6,15`
- `src/Addons/LuaBindingsMedia.cpp:732-748,796-804`
- `wiki/Voices-and-sound.md`, `wiki/Replacing-game-files.md` (documentation claims)
- [formats/README.md](../formats/README.md) (no audio format registered)
