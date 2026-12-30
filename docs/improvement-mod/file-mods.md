# File mods (virtual file replacement)

UNI2-IM lets mods replace files the game opens by name without touching `d/`. It hooks the
Win32 file APIs (`CreateFileA/W`, `GetFileAttributesA/W`) and serves matching files from a
virtual index built from several layers. This page describes the source-verified behaviour at
commit `0fb16f9d...`.

**Confidence:** CONFIRMED (source) for roots, lookup, layer order and `mod.ini` parsing.
Runtime load timing (for example "picked up in about half a second") is a UNI2-IM wiki claim and
is labelled as such where mentioned.

## Override roots

| Root | Source |
|---|---|
| `UNI2-IM\Mods` | Personal override folder; `g_root = GetModRootPath("Mods")` (`src/Game/Files/ModFiles.cpp:615`). |
| `UNI2-IM\Packs` | Mod packs, as folders or `.zip` files (`src/Game/Files/ModPacks.cpp:26,1039`). |
| `<game>\mods` | Mods installed in the game folder (`ModPacks.cpp:259-267`; also watched at `ModFiles.cpp:640-645`). |
| `UNI2-IM\Generated\ZipMods\<id>` | Cache of unpacked ZIP mods (`ModPacks.cpp:292-297`). |

`GetModRootPath(name)` resolves to `<game>\UNI2-IM\<name>` (`src/Core/utils.cpp:84,133-136`).

## Layer order

`ModFiles::Rebuild` (`src/Game/Files/ModFiles.cpp:484-530`) builds the final index. Because
`FileIndex::Add` is last-write-wins (`src/Core/FileIndex.cpp:113-116`), later layers override
earlier ones for the same key. In order:

1. **Mod packs** (if the `ModPacks` module is loaded): `ModPacks::Layer` iterates enabled packs
   from the bottom of the list upward, so packs higher in the user's order win
   (`ModPacks.cpp:846-856`; `ModFiles.cpp:497-498`).
2. **Portrait layer** (if `CharacterArt` is loaded): `PortraitLayer::Layer`
   (`ModFiles.cpp:500-501`).
3. **User Mods** (`UNI2-IM\Mods`), filtered by `ModFileFilter::Keeps` (`ModFiles.cpp:503-509`).
   This layer wins over mod packs.
4. **Stage list override** (if `Stages` loaded): `BgListOverride::Layer` (`ModFiles.cpp:511-512`).
5. **BGM override and character roster** (if `ModPacks` loaded) (`ModFiles.cpp:514-518`).
6. **BGM picker** (if `Music` loaded) (`ModFiles.cpp:520-521`).
7. **Missions** (`ModFiles.cpp:522`).
8. **User music index** (if `Music` loaded) and **sound packs** (if `VoicesAndSound` loaded)
   (`ModFiles.cpp:526-529`).

UNI2-IM's wiki describes the effective order for a user as: personal `UNI2-IM\Mods` pinned on
top, then enabled packs in list order, then the game's `d/` archive; a loaded game patch sits
above all of them (`wiki/Replacing-game-files.md`). The source layering above is consistent with
that description for ordinary files. The exact runtime result for overlapping synthetic layers
was not executed here; treat combined overrides (for example BGM picker vs. user music) as
STRONGLY SUPPORTED rather than independently runtime-tested.

Keys are case-insensitive and `/` is normalised to `\` (`FileIndex::Key`,
`src/Core/FileIndex.cpp:32-45`).

## `mod.ini`

A pack (folder or ZIP) may contain a `mod.ini` with a `[mod]` section. Parsing is in
`src/Game/Files/ModManifest.cpp`:

- Section header `[mod]` is matched case-insensitively (`:9,99-103`); a UTF-8 BOM is stripped
  (`:11,81-84,94`).
- Comments start with `;` or `#` (`:48-51`). Keys are case-insensitive (`:58-79`).
- Text fields (`:26-35`): `id`, `name`, `author`, `version`, `description`, `url` (alias
  `website`), `category`.
- `note` is a fallback for an empty `description` (`:44,114-115,120-...`).
- List fields (`:37-42`), split on `,`, `;` or `|` (`:10,69-76`): `requires`, `conflicts`,
  `above`, `below`.
- Defaults: `id` falls back to the folder name and `name` to the id (`ModManifest::Parse` final
  lines).

`requires`, `conflicts`, `above` and `below` drive pack ordering and issue reporting in the
Mods UI; `ModPacks::SortByRules` refuses contradictory rules (`ModPacks.cpp:803-822`). Enable
state and order are stored under `[Mods]` `Order`/`Off` (pipe-separated) in
`UNI2-IM\Config\ModOptions.ini` (`ModPacks.cpp:28-34`).

## ZIP packs

- A ZIP pack is identified by its file name; unpacked content is cached under
  `UNI2-IM\Generated\ZipMods\<id>\files` with a `.zipstamp` file derived from the archive's
  timestamp and size (`ModPacks.cpp:269-297`). If the stamp is unchanged the cache is reused.
- The loader's `PackStore` accepts folders and `.zip` archives in `UNI2-IM\Packs` and
  `<game>\mods`, and reads `mod.ini` from a folder or from a ZIP's first `mod.ini` entry
  (`src/ModLoader/PackStore.cpp:94-158`).
- ZIP handling in the loader is subject to the archive safety limits described in
  [distribution-and-updates.md](distribution-and-updates.md) (entry path checks, size caps,
  reparse-point checks).

## File selection behaviour (wiki claims)

The following come from `wiki/Replacing-game-files.md` and were not independently tested here:

- Files dropped into `UNI2-IM\Mods` are noticed without a restart and used the next time the game
  opens that path; battle tables and the stage list are read once at startup and need a restart.
- Deleting an override restores the game's own file.
- `UNI2-IM\Mods` is always enabled and pinned above packs.
- For music, `Bgm\bgm.txt` is read once at startup and tracks from mods are added to the game's
  list rather than replacing the highest copy.

Treat these as **STRONGLY SUPPORTED (documentation)** pending runtime verification.

## Relation to extraction and reconstruction

Knowing the virtual path is the first requirement for overriding a file. For example, the three
verified `.pat` entries have virtual paths:

- `grpdat\System\sys_combo00.pat`
- `grpdat\Announce\round_d00.pat`
- `grpdat\Announce\round_tutorial00.pat`

To override one, a mod would place a file at the same relative path under `UNI2-IM\Mods` (or a
pack). Whether a *modified or rebuilt* `.pat` is accepted by the game is a separate question and
is **not** verified — see [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).
