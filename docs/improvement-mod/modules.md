# Feature modules

UNI2-IM organises optional behaviour into **14 feature modules**. A module can be toggled in
`UNI2-IM\Config\Modules.ini` under `[Modules]`, enabled in-memory by an add-on before startup
freeze, or toggled from the loader UI (applied on the next launch). The catalogue lives in
`src/Core/Config/FeatureCatalog.cpp:5-20` at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`.

**Confidence:** CONFIRMED (source) for module keys, catalogue titles/summaries, defaults,
activation and freeze semantics. The runtime behaviour of each module beyond its catalogue
summary is outside this audit.

> `MODDING_GUIDE.md:296-297` lists only 7 of the 14 keys as valid `Modules =` tokens (D-03). All
> 14 catalogue keys are resolved case-insensitively by `ResolveFeatureKey`
> (`src/Addons/AddonManager.cpp:960-974`); internal enum names such as `Id_Training` are **not**
> accepted.

## The 14 modules

Source: `src/Core/Config/FeatureCatalog.cpp:5-20`; repair defaults:
`src/Core/Config/settings.def:285-298`; fresh-install defaults:
`src/Core/Config/default_ini.h:208-223`.

| Key | Catalogue title | Catalogue summary | Repair default | Fresh default |
|---|---|---|---:|---:|
| `Music` | Music | Soundpacks, your tracks and the rules for what plays where. | 0 | 1 |
| `Subtitles` | Subtitles | On-screen lines for what each character says. | 0 | 1 |
| `Privacy` | Privacy | Hides opponent names, room names and IR. | 1 | 1 |
| `NetcodePatches` | Netcode patches | The mod's time sync and round trip tuning for online matches. | 1 | 1 |
| `NetplayWindow` | Netplay window | Rollback, ping, the room and your match history. | 1 | 1 |
| `Training` | Training | Hitboxes, the frame meter, frame stepping, the dummy and the training HUD. | 1 | 1 |
| `Palettes` | Palettes | Custom palettes, the colour editor and sharing palettes online. | 1 | 1 |
| `Stages` | Stages | Added and hidden stages, stage cards and the random stage pick. | 0 | 1 |
| `Replays` | Replays | Replay files, Start Replay and keeping the replay when the game closes. | 1 | 1 |
| `VoicesAndSound` | Voices and sound | Voice swaps and sound effect packs. | 0 | 1 |
| `GamePatches` | Game patches | Playing an older version's battle data. Online, the host's version still applies. | 0 | 1 |
| `CharacterArt` | Character art and announcers | Alternate character art and the MELTY BLOOD TYPE LUMINA announcers. | 0 | 1 |
| `ModPacks` | Mod packs | Folders in `UNI2-IM\Packs` that replace game files. | 1 | 1 |
| `Graphics` | Graphics | Output and stage resolution, shaders, POTATO MODE and frame pacing. | 0 | 1 |

`TrainingHidden` is an integer `[Modules]` setting, not a module key
(`src/Core/Config/settings.def:299`).

## Two different default sets

This is an undocumented source behaviour (D-10):

- **True fresh split** (no `Config\Mod.ini` and no legacy `UNI2_IM.ini`): `ConfigBoot` builds
  defaults from `default_ini.h`, and `ConfigFiles::SplitFirstTime` writes the split files
  (`src/Core/Config/ConfigBoot.cpp:22-46`; `src/Core/Config/ConfigFiles.cpp:135-174`). All 14
  `[Modules]` keys are `1` (`src/Core/Config/default_ini.h:208-223`; the legacy template
  `resource/UNI2_IM.ini:205-220` agrees).
- **Later repair / missing keys / deleted satellite file**: `Settings::LoadSettingsFile` and
  `CompleteIniFile` add missing keys from `settings.def` (`src/Core/Config/Settings.cpp:202-218,348-369`),
  which yields the 7-on/7-off split in the table above. Because writes are routed, deleting
  `Modules.ini` while `Config\Mod.ini` exists recreates it via repair with the 7-on split.
- The loader's `IsCoreModule` / `ResetCleanBaseModules` ("clean base") mirrors the 7-on split
  (`src/ModLoader/LoaderConfig.cpp:132-170`).

Do not assume a repaired config has the same module defaults as a fresh install.

## Config routing

- `[Modules]` and `[Mods]` route to `UNI2-IM\Config\Modules.ini`.
- `[Addons]` routes to `UNI2-IM\Config\Addons.ini`.
- Unknown sections route to `UNI2-IM\Config\Mod.ini`.

Source: `src/Core/Config/ConfigLayout.cpp:17-53,84-98`. Loader-only state
(`[Loader] UpdateOnStart`, `OfficialAssetsInstalled`) lives in `Config\ModLoader.ini`, and the
loader's saved game directory/language live in `UNI2ModLoader.ini` beside the loader executable
(`src/ModLoader/LoaderConfig.cpp:43-57,102-115,172-230`).

## Activation and freeze

Startup order (`src/Core/Boot/dllmain.cpp:145-160,400-401,443-448`):

1. Staged assets are handled.
2. Settings load (`Stage_Settings`: `LoadSettingsFile`, `ApplySettings`, language/hotkeys).
3. `AddonManager::PrepareBeforeFreeze()` creates the add-ons root, discovers add-ons, and for
   every **enabled** add-on with module tokens resolves each token to a catalogue ID and calls
   `Features::EnableTransient(id)` (`src/Addons/AddonManager.cpp:1022-1044`).
4. `Features::Freeze()` snapshots `IsOn(id) && !(streamerMode && suppressed(id))` into
   `g_loaded` for the process (`src/Core/Config/Features.cpp:60-74`).
5. Later, `AddonManager::Initialize()` loads Lua/native add-ons and starts update checks
   (`src/Addons/AddonManager.cpp:1046-1095`).

Consequences (CONFIRMED source):

- **Add-on module activation is in-memory only.** `EnableTransient` sets the flag and does not
  write `Modules.ini` (`src/Core/Config/Features.cpp:76-82`).
- **Unknown module tokens are ignored** (`AddonManager.cpp:1035-1040`).
- **After freeze, `IsLoaded` returns the frozen snapshot** (`Features.cpp:98-107`).
- **Changing a module at runtime requires a restart** to affect loaded behaviour.
  `Features::Set` writes the setting immediately; `Features::NeedsRestart` compares the current
  desired state (including streamer suppression) with the frozen state
  (`Features.cpp:119-145`).
- **Streamer mode suppresses 8 modules at freeze**: `Music`, `Subtitles`, `Palettes`, `Stages`,
  `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`. It does not suppress `Privacy`,
  `NetcodePatches`, `NetplayWindow`, `Training`, `Replays` or `Graphics`
  (`Features.cpp:15-31`). This applies to add-on-enabled modules too.

## Disabling an add-on does not switch a module off

`AddonManager::SetEnabled` persists `[Addons] Off`/`Order` and, where applicable, reloads Lua
scripts; it does **not** rewrite `Modules.ini` or clear frozen flags. Add-ons that declare
modules set a restart requirement (`src/Addons/AddonManager.cpp:1097-1138`). If a module was
enabled by an add-on in a previous session, the next session depends on the module's
`Modules.ini` value and on whether any enabled add-on still requests it. See D-05.

## Module-only and module+asset add-ons

An add-on with `Modules = ...` and no `Entry`/`Native` is valid: it enables the modules before
freeze and contributes its asset folders (asset discovery is by directory convention; see
[asset-packs.md](asset-packs.md)). Disabling it takes effect on the next launch.

Example (synthetic):

```ini
[Addon]
Id = example-stage-enabler
Name = Example Stage Enabler
Version = 1.0.0
Modules = Stages, ModPacks
```

## Module tokens accepted in `addon.ini`

- Keys: `Modules`, `Module`, `EnablesModule` (all accumulated)
  (`src/Addons/AddonManifest.cpp:129-130`).
- Tokens are split on whitespace, comma, `|` or `;`; empty tokens are skipped
  (`AddonManifest.cpp:34-55`).
- Matching is case-insensitive against the 14 catalogue keys (`AddonManager.cpp:960-974`).

## Sources

- `src/Core/Config/FeatureCatalog.cpp:5-20`
- `src/Core/Config/settings.def:28-29,285-299`
- `src/Core/Config/default_ini.h:208-223`
- `src/Core/Config/Features.cpp:15-145`
- `src/Core/Config/ConfigLayout.cpp:17-53,84-98`
- `src/Core/Boot/dllmain.cpp:145-160,400-401,443-448`
- `src/Addons/AddonManager.cpp:960-974,1022-1138`
- `src/ModLoader/LoaderConfig.cpp:43-57,102-115,132-170,172-230`
- `MODDING_GUIDE.md:296-298` (documentation claim, incomplete)
