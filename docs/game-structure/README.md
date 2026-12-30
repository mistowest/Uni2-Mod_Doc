# Game structure

This page records what was observed in the research installation of UNDER NIGHT IN-BIRTH II
Sys:Celes on Steam. All observations are **CONFIRMED (game)** and recorded in
[evidence-log.md](../research/evidence-log.md) E-002 and E-003.

## Installation metadata

| Item | Value |
|---|---|
| Steam app ID | `2076010` |
| Manifest | `appmanifest_2076010.acf` |
| `buildid` | `26038165` |
| `StateFlags` | `4` |
| `SizeOnDisk` | `16,468,879,529` bytes |
| Game executable | `uni2.exe` |
| `uni2.exe` size | `6,921,216` bytes |
| `uni2.exe` SHA-256 | `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba` |
| PE machine | `0x14c` (x86, 32-bit) |
| PE TimeDateStamp | `0x6ad1f4af` |
| PE SizeOfImage | `0x44e5000` |

The TimeDateStamp and SizeOfImage match UNI2-IM's supported game constants for "Ver.0.10.0":
`UNI2_IM_SUPPORTED_GAME_VERSION`, `UNI2_IM_SUPPORTED_GAME_STAMP 0x6ad1f4af` and
`UNI2_IM_SUPPORTED_GAME_IMAGE_SIZE 0x44e5000` (`src/Core/info.h:17-19`). This links the pinned
UNI2-IM version (1.1.4) to the installed game build.

## Game root layout

Root listing at the time of research:

```text
Movie/
Save/
UNI2-IM/                 UNI2-IM state folder (installed mod)
UNI2IMUpdater.exe
UNI2IMUpdater.exe.old
UNI2ModLoader.exe
d/                       data archives and index files
dinput8.dll              UNI2-IM core (DLL proxy)
opencode.json            research-tool artefact (not part of the game)
steam_api.dll
uni2.exe
```

- There is **no loose `bg/` directory** at the game root. Stage files live in `d/` archives.
- `uni2.exe` is small because game resources are in `d/`; this is expected, not a missing
  install.
- `dinput8.dll`, `UNI2ModLoader.exe` and `UNI2IMUpdater.exe` are UNI2-IM files, not game files.
  UNI2-IM's state lives under `UNI2-IM/` (`Config/`, `Data/`, `Assets/`, `Addons/`, `Packs/`,
  `Shaders/`, `Cache/`, `Updater/` as used). See
  [improvement-mod/overview.md](../improvement-mod/overview.md).

## The `d/` folder

`d/` holds the game's data. It contains 27 **index files** and 27 corresponding archive files
with scrambled names, plus 84 other files that the scanner skips (for example archives are not
indexes; both live side by side in `d/`). The layout of an index file is documented in
[formats/data-archive-index.md](../formats/data-archive-index.md).

Scan summary (`uni2-mod-doc archive scan <d_dir>`, E-003):

| Metric | Value |
|---|---|
| Files in `d/` | 111 |
| Total bytes | 16,262,962,472 |
| Indexes found | 27 |
| Indexes valid | 27 |
| Non-index files skipped | 84 |
| Folders | 1,126 |
| Entries | 20,188 |
| Declared entry bytes | 16,092,311,770 |
| Entry record sizes | 80 bytes only |
| Index file sizes | 272 – 574,128 bytes |
| Errors / warnings | 0 / 0 |

Every referenced archive exists, every entry lies inside its archive and every index satisfies
the exact size equation. UNI2-IM's log line ("1126 folder(s) across 27 archive(s)") agrees.

### Top-level folders (first path segment)

| Folder | Entries | Folder | Entries |
|---|---:|---|---:|
| `se` | 11,908 | `___S_Chinese` | 318 |
| `grpdat` | 3,196 | `___T_Chinese` | 297 |
| `BattleRes` | 1,037 | `___Korean` | 289 |
| `bg` | 899 | `___German` | 264 |
| `data` | 773 | `___Spanish` | 264 |
| `___Italian` | 264 | `___French` | 264 |
| `System` | 98 | `Shader` | 25 |
| `script` | 17 | `DLC` | 14 |
| `Bgm` | 1 | `Movie` | 1 |

`___*` trees are language-specific resources. The counts above are entries, not bytes.

### Entries by extension

| Extension | Count | Extension | Count | Extension | Count |
|---|---:|---|---:|---|---:|
| `.wav` | 11,907 | `.pat` | 591 | `.bin` | 29 |
| `.dds` | 2,809 | `.lst` | 170 | `.json` | 29 |
| `.csv` | 1,785 | `.ha6` | 143 | `.png` | 12 |
| `.dat` | 1,340 | `.pal` | 114 | `.fbx` | 7 |
| `.txt` | 924 | `.cg` | 112 | | |
| | | `.img` | 84 | | |
| | | `.bmp` | 56 | | |
| | | `.ini` | 43 | | |
| | | `.fnt` | 33 | | |

Extensions describe names only; they do not establish a file's internal format. The 0.4.0
read-only surveys recorded aggregate structure for `.wav` (11,907 RIFF/WAVE PCM files), `.dds`
(2,809 loose files), `.pat` (all 591 parsed with 0 issues), `.cg` (112 `BMP Cutter3` files),
`.img` (84 five-i32 headers), `.ha6` (143 files sharing a 49-byte prefix), `.pal` (114 files of
133,136 B), `.lst`/`.csv`/`.txt` and fbxex stage directories (E-010–E-020). `.dds` entries
include PAT atlases and loose textures; seven `.fbx` entries are ASCII FBX, not binary Kaydara.
These observations are not parsers or runtime claims; see
[research-status.md](../research/research-status.md).

### Stage entries

Stage-related entry names found under `bg` include `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`,
`object.txt`, `stage_color.img`, `BgList.txt` and `BgList_str.txt`. The seven `.fbx` entries are
under `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` and `bg\bg090`.
See [stages/README.md](../stages/README.md) and
[formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md).

### Index field correlations

Recorded from all 27 indexes (E-003, E-010):

- Header dword at +8 equals the referenced archive size and the sum of entry sizes in 27/27
  indexes.
- Folder dword at +4 equals the cumulative entry count before the folder in 1,126/1,126 folders.
- Folder dword at +8 follows the cumulative-offset recurrence in 1,126/1,126 folders.
- Folder entry regions are contiguous from archive offset 0 with no gaps/overlaps; there are 0
  exact duplicate folder groups, 210 suffix-collision groups and 1,239 repeated file names across
  folders (most frequent `winmes.csv`, 224 occurrences). Eight language-prefixed trees each have
  73 folders.
- Entry `field0` is always 0 in the installed game's 20,188 entries; `field4` is often a DDS
  surface size (for example 4,194,432 appears 706 times and 262,272 appears 180 times).

The intended semantics of these fields and why suffix collisions exist are **UNKNOWN** (Q-12,
Q-13). The archive tool preserves them in JSON output for future correlation.

## Reading the game safely

Use the read-only toolkit to inspect the installation:

```bash
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive list "/path/to/game/d/<index-file>" --folder 'grpdat\System'

# Optional: copy .env.example to .env, set UNI2_GAME_DIR, source it, then omit d_dir
uni2-mod-doc archive scan --json
```

Never write into the game folder during research. Extracted files are game assets and must stay
outside this repository; see [extraction/README.md](../extraction/README.md).

## What is not covered

- Other game builds, platforms or languages (only one Steam installation was examined).
- Windows-specific runtime behaviour, save files and replay files.
- Meaning of `.ha6`, `.pal`, `.cg`, `.dat`, `.img` or other formats not listed in the registry.
- How the game engine loads or renders these resources.

## Sources

- `docs/research/evidence-log.md` E-002, E-003
- `src/Core/info.h:17-19` (UNI2-IM)
- `src/Game/Files/GameArchive.cpp:13-331` (UNI2-IM)
