# Distribution, catalogs and updates

UNI2-IM ships three executables, two packaging scripts and several distinct JSON/INI manifests.
This page separates them, describes the source-verified install/update flow, and lists the
security controls and their limits.

**Confidence:** CONFIRMED (source) for manifest formats, host checks, checksum rules, archive
limits, packaging output and update flow at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`.
Network behaviour (WinINet redirects/TLS, GitHub API rate limits), Windows file locking and
runtime GUI flows were **not executed** here and remain UNKNOWN.

## The manifests, and what reads each one

Five similarly named files have different owners and consumers:

| File | Written by | Read by | Role |
|---|---|---|---|
| `UNI2-IM\Addons\<folder>\addon.ini` | Add-on author | Game, loader | Installed add-on manifest (`[Addon]` section). |
| `UNI2-IM\Addons\<folder>\.addon-source.json` | Loader/store/updater | Store, in-game updater | Source metadata: `url`, `tag`, `version`, `sha256`, `source`, `id` (`src/ModLoader/AddonStore.cpp:29-44,333-347`). |
| `addons/catalog.json` (upstream repo) | Maintainers | `tools/package_addons.ps1` only | Packaging input `{"schemaVersion":1,"externalAddons":[...]}`; checked in empty (`addons/catalog.json:1-4`). **Not** a runtime catalog. |
| `addons-manifest.json` (official release asset) | `tools/package_addons.ps1` | Loader/store, in-game updater | Schema v2: official asset bundle plus catalog (`modVersion`, `assetsName`, `assetsBytes`, `assetsSha256`, `addonCount`, `addons[]`). |
| `addon-manifest.json` (fallback `manifest.json`) on an add-on's GitHub release | External add-on author | `AddonReleaseFetch` | Per-add-on latest release metadata + ZIP asset name/SHA-256. |
| `manifest.json` on a core release | `tools/package.ps1` | `UNI2IMUpdater.exe` | Schema v1 core checksum manifest: `version`, `tag`, `channel`, `os`, `arch`, `assetName`, `sha256`, entry names, `variants`. |

`addons/catalog.json` is **not** the live store catalog (D-07): clients fetch
`addons-manifest.json` from the latest official release (fallback local copies) and append
`repo.txt` entries (`src/ModLoader/AddonStore.cpp:1302-1391`).

## Packaging

### Core (`tools/package.ps1:65-118`)

- Builds `UNI2_IM.vcxproj`, `UNI2ModLoader.vcxproj`, `UNI2IMUpdater.vcxproj` unless
  `-SkipBuild`.
- Stages exactly `dinput8.dll`, `UNI2ModLoader.exe`, `UNI2IMUpdater.exe`; removes
  `steam_appid.txt`; zips to `export/UNI2-Improvement-Mod-<version>-dll-only.zip`.
- Writes `export/manifest.json` (schema 1) with the lowercase SHA-256 of the ZIP, the three entry
  names and a `variants` array (`dll-only`).

### Asset bundle (`tools/package_addons.ps1:37-87`)

- Copies `resource/basepals`, `resource/patches`, `resource/stageicons` and
  `resource/shaders/examples` (excluding `examples.zip`) into
  `export/UNI2-IM-Assets-<version>/` under `BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`.
- Zips to `UNI2-IM-Assets-<version>.zip`, computes size and lowercase SHA-256.
- Turns `addons/catalog.json` entries into catalog items with `source: "github"`, `repo`, and
  `url = repo`; no per-add-on download URL or checksum is emitted here (`:56-75`).
- Writes `export/addons-manifest.json` (schema 2).

### Repository automation

At the pinned commit, `.github/workflows/` contains only `wiki.yml` (publishes `wiki/*.md` to
the GitHub wiki). There is no checked-in release build, signing or attestation workflow.
`README.md:85-88` says every release is built on GitHub with a verifiable attestation; that
claim is a documentation statement not demonstrated by checked-in automation (the release
process itself was not observed). See [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Loader and store installation paths

`UNI2ModLoader.exe` manages add-ons, File Mods, module toggles, catalog refresh and game launch
(`src/ModLoader/`). It finds the game from its own directory, `UNI2ModLoader.ini [Loader] GameDir`,
or the Steam library for app `2076010` (`src/ModLoader/LoaderConfig.cpp:61-95`;
`src/Core/info.h:31-34`).

`AddonStore` accepts:

- local folders and ZIPs,
- HTTPS URLs and Google Drive links,
- GitHub repository URLs (`https://github.com/<owner>/<repo>`),
- official catalog items and release assets,
- entries from `repo.txt`.

Drag-and-drop routes to `AddonStore` only if the dropped folder, a direct child, or any ZIP
entry contains `addon.ini`; otherwise it goes to `PackStore` as a File Mod
(`src/ModLoader/LoaderUi.cpp:1554-1606,1686-1700`; `src/ModLoader/Main.cpp:80-94`).

### GitHub repository installs

- Repository URLs must parse as `https://github.com/<owner>/<repo>` (owner/repo 1–100 chars of
  `[A-Za-z0-9._-]`, not `.`/`..`) (`src/ModLoader/AddonCatalog.cpp:281-338`).
- Resolution uses the latest release's `addon-manifest.json` (fallback `manifest.json`) and a
  release ZIP asset (`src/ModLoader/AddonReleaseFetch.cpp:8-82`;
  `src/ModLoader/AddonStore.cpp:1161-1203`). **There is no branch or `main` zipball fallback**
  (D-06), despite `MODDING_GUIDE.md:313`.

### Direct URL and Google Drive installs

- Direct URLs must be HTTPS, non-empty host, no control characters and no `@` userinfo
  (`AddonCatalog.cpp:110-174`). Google Drive host support is limited to
  `drive.google.com` and `drive.usercontent.google.com` with file IDs of 1–128
  `[A-Za-z0-9_-]` (`AddonStore.cpp:356-408`); downloads retry once through the HTML confirm form
  (`:733-782`).
- Every direct/Drive archive receives the warning `"Direct archive download without a signed
  release manifest or SHA-256 checksum."`, has no checksum verification and requires user
  confirmation (`AddonStore.cpp:1248-1287`). It must be a ZIP.

### Release asset installs

- Download URLs must pass `IsTrustedGitHubUrl` (`https://`, exact host `github.com` /
  `api.github.com` or a host longer than 22 characters ending in `.githubusercontent.com`, no
  `@` userinfo) (`AddonCatalog.cpp:161-187`). Release-asset parsing uses an even stricter host
  allowlist (`github.com`, `api.github.com`, `objects.githubusercontent.com`,
  `release-assets.githubusercontent.com`) (`src/Web/GitHubRelease.cpp:59-86,88-135`).
- SHA-256 handling (`AddonStore.cpp:1055-1159`): a mismatch is a hard failure; a missing or
  malformed checksum on a normal add-on install is a warning and requires confirmation.
  During **official asset bootstrap** any inspection warning aborts the install
  (`AddonStore.cpp:2280-2397`).

### Archive and folder inspection

Sources: `src/ModLoader/AddonCatalog.cpp:203-279`; `src/ModLoader/AddonStore.cpp:419-672`;
`src/Core/Formats/ZipArchive.cpp:19-22`; `src/Web/Http.cpp:19-25`.

- ZIPs must have `PK` magic, a non-empty listing and only safe entry paths (no leading slash,
  `:`, control characters, `.`/`..`, trailing dot/space segments or Windows reserved device
  names). Any unsafe path is a hard error.
- ZIPs at or above 500 MiB get a large-archive warning.
- Blocked executable/script extensions (`.exe .com .bat .cmd .ps1 .psm1 .vbs .vbe .js .jse .wsf
  .wsh .msi .msp .scr .pif .hta .lnk .reg .inf .cpl .jar .sys .drv .ocx .url`) and native binary
  extensions (`.dll .asi .pyd .node`) produce **warnings that require confirmation**, not
  unconditional rejection.
- Folder installs reject any reparse point (`FILE_ATTRIBUTE_REPARSE_POINT`) as a hard error and
  scan contents recursively.
- Extraction stages in `%TEMP%\uni2_addon_stage_<tick>`. ZIP limits: 32 MiB central directory,
  16,384 entries, 64 MiB per entry, 256 MiB total extracted; CRCs are verified and reparse
  targets refused.
- HTTP limits: 20 s connect timeout, 60 s receive timeout, 4 MiB text cap, 512 MiB download cap,
  no-cache/no-UI flags, HTTP status ≥ 400 fails. SHA-256 uses CryptoAPI.

### Installed layout and metadata

- A shared single top-level ZIP root is stripped; `addon.ini` discovery goes to depth 2. Multiple
  add-ons in one ZIP install into individual folders; a single folder updates in place. No-manifest
  archives copy as a tree into an add-on folder, or into `<game>\mods\<fallback>.zip` when the
  path is a pack install (`AddonStore.cpp:784-1053,1128-1158,1259-1286`).
- `.addon-source.json` is written only for single-folder installs and stores the expected SHA if
  supplied, otherwise the computed SHA where available (`AddonStore.cpp:1042-1048,1211-1218`).
- Add-on folder names are sanitized to alphanumeric plus `- _ . space`, trimmed, max 64 chars,
  reserved device stems rejected, with fallback `addon` (`AddonStore.cpp:194-256`).
- Icons are downloaded only from trusted GitHub URLs to `UNI2-IM\Cache\AddonIcons\`, must be
  8 bytes–2 MiB with PNG magic, else they are deleted/skipped
  (`AddonStore.cpp:435-454,1393-1419`).

### Official asset bootstrap

At loader startup, if a game dir is valid, `HasImAssets` is false (BasePals/Patches/StageIcons
directories absent), `OfficialAssetsInstalled` is unset and the store is idle, the loader starts
the official bundle bootstrap (`src/ModLoader/LoaderUi.cpp:1078-1118`;
`src/ModLoader/LoaderConfig.cpp:221-240`). It fetches the latest release, parses
`addons-manifest.json`, falls back to scanning release assets for a `.zip` whose name contains
`IM-Assets`, downloads to `%TEMP%`, verifies SHA-256 when present, inspects the ZIP, extracts to a
temp directory, checks reparse points, copies into `UNI2-IM\Assets` and sets
`[Loader] OfficialAssetsInstalled=1` (`AddonStore.cpp:2218-2397`).

## In-game add-on updates and `repo.txt`

- `AddonUpdateCheck::Start` runs during `AddonManager::Initialize`. It starts when the game
  directory has a non-empty `repo.txt`, or when `[Mod] CheckAddonUpdates` (default `1`) is enabled
  and at least one add-on is installed (`src/Addons/AddonUpdateCheck.cpp:1472-1479`;
  `src/Core/Config/settings.def:29`).
- `repo.txt` accepts `owner/repo`, `https://github.com/owner/repo`, direct `http(s)://` URLs and
  Google Drive/direct GitHub file links; comments start with `#` or `;`, entries are deduplicated
  (`src/ModLoader/RepoList.cpp:15-122,177-238`). The parser accepts `http://` direct URLs, but
  install paths require HTTPS, so those entries are effectively unusable
  (`RepoList.cpp:201-220`; `AddonUpdateCheck.cpp:897-898`; `AddonStore.cpp:1215-1218`).
- The loader reads `repo.txt` from the game directory and the loader directory and merges them;
  the in-game check reads only the game directory (`AddonStore.cpp:1289-1300`;
  `AddonUpdateCheck.cpp:869-873`).
- Installed snapshots come from `addon.ini` plus `.addon-source.json`. Add-ons without a source
  URL (or matching the official repository) consult the official `addons-manifest.json`; other
  GitHub repos consult their own latest release manifest (`AddonUpdateCheck.cpp:1003-1027,1056-1170`).
- **Apply:** requires a trusted GitHub download URL; verifies the checksum when present (missing/
  malformed warns, mismatch fails); inspects the ZIP; content warnings are suppressed only when
  there are no warnings and the repo owner matches the official repo's owner, otherwise they
  require confirmation (`AddonUpdateCheck.cpp:783-806,1243-1318`).
- Extraction stages in `%TEMP%\uni2_ingame_addon_<tick>` and copies over the target **without
  deleting stale files** (`AddonUpdateCheck.cpp:955-1001`). Pure Lua add-ons schedule
  `ReloadLua`; all others require a restart (`:1220-1240`).
- No-manifest archives synced from `repo.txt` become File Mods in `<game>\mods` and are tracked in
  `UNI2-IM\Config\RepoSync.ini [Packs]` (`AddonUpdateCheck.cpp:682-747,808-953`;
  `RepoList.cpp:124-147,277-310`).

### Version comparison

`AddonCatalog::NeedsUpdate` strips a leading `v`. If both versions are numeric, it compares up to
four integers (`sscanf("%d.%d.%d.%d")`): higher updates, lower skips, equal falls back to SHA
mismatch only when both SHAs are present. Otherwise it compares tags case-insensitively, then
SHA, then treats any non-empty remote version/tag as an update
(`src/ModLoader/AddonCatalog.cpp:363-378,645-683`; `src/Web/GitHubRelease.cpp:14-28,167-186`).
Prerelease or non-numeric suffixes are **not** ordered with semver rules.

## Core update check and updater

- **Check:** runs when `[Mod] CheckForUpdates` (default `1`) is enabled. It requests
  `https://api.github.com/repos/Zanaylo/UNI2-Improvement-Mod/releases?per_page=30`, filters out
  drafts and prereleases, sorts by numeric version descending and compares against
  `UNI2_IM_VERSION` (`src/Core/info.h:23-25`; `src/Web/UpdateCheck.cpp:20-135,230-247`;
  `src/Core/Config/settings.def:28`). Skipping an update stores `[Mod] SkippedUpdate`.
- **In-game hand-off:** `UpdateInstall` waits up to 15 s for save data to go idle, launches
  `UNI2IMUpdater.exe --update --parent <pid>`, flushes the INI and exits. It requires the updater
  next to `uni2.exe` (`src/Web/UpdateInstall.cpp:16-133`).
- **Standalone updater:** locates the game/Steam folder and reads the installed DLL's version
  from PE version metadata (`src/Updater/Standalone.cpp:179-218,235-315`). It selects a
  non-minimal release ZIP (exact `UNI2-Improvement-Mod-<version>.zip`, else the first non
  `-minimal.zip`, else any `.zip`) (`src/Web/ReleasePackage.cpp:27-41,184-195`), downloads the
  ZIP and release `manifest.json`, requires an exact 64-hex SHA-256 that matches the file, and
  rejects missing/mismatching manifests (`ReleasePackage.cpp:43-56,147-180,197-274`).
- **Allowed ZIP entries:** only `dinput8.dll`, `UNI2IMUpdater.exe`, `UNI2ModLoader.exe`, and files
  under `UNI2-IM/Assets/` or `UNI2-IM\Assets\`; `dinput8.dll` is required
  (`ReleasePackage.cpp:107-180,276-298`).
- **Apply/rollback:** stages under `UNI2-IM\Updater\stage`, backs up the three executables to
  `UNI2-IM\Updater\backups\<tag>-<UTCstamp>`, copies staged executables and rolls back touched
  files on failure (`src/Updater/Standalone.cpp:220-233,317-378`;
  `src/Updater/Install.cpp:229-283`). Relaunch tries `steam://rungameid/2076010`, then
  `uni2.exe` (`src/Updater/Install.cpp:285-317`).
- **Staged assets:** the updater does not replace `UNI2-IM\Assets` directly. At the next startup,
  `StagedAssets::Install` moves `UNI2-IM\Updater\stage\UNI2-IM\Assets` into place only if the
  staged `dinput8.dll` matches the installed DLL's size and last-write time
  (`src/Core/Boot/StagedAssets.cpp:20-34,57-74`).

## Security assessment

**Controls present (source-confirmed):**

- HTTPS requirement and host allowlists for add-on/update downloads.
- ZIP structural caps, CRC checks, path traversal and reserved-name rejection.
- Reparse-point rejection during folder/ZIP inspection and staged asset installation.
- SHA-256 validation with hard refusal on mismatch for release assets and core updates.
- Core updater allowlist, executable backup and rollback.
- User confirmation prompts for executable/script/native content and direct/Drive downloads.

**Limits (source-confirmed):**

- **No code signing or signature verification** of archives. The updater checks SHA-256 against
  `manifest.json` fetched over HTTPS/GitHub, not a cryptographic signature.
- Missing or malformed checksums on normal add-on installs are warnings, not failures.
- Direct and Drive archives have no checksum at all.
- Executable, script and native DLL files are warnings that users can confirm, not blocks. Once
  installed, native DLLs and Lua scripts run with game/user privileges.
- `repo.txt` can trigger automatic downloads/installs. Direct/Drive entries always warn and
  require confirmation; GitHub entries with a valid checksum and no warnings can finalize in some
  paths without confirmation.
- Trusted-host checks differ between `AddonCatalog` and release-asset parsing (see above).
- The network/privacy list in upstream `README.md:90-102` omits add-on update checks and
  `repo.txt` sync (default `CheckAddonUpdates=1`), loader catalog/manifest/icon/ZIP downloads and
  optional `UpdateOnStart` (D-09). No telemetry was found in the audited code, but the inventory
  in the README is incomplete.

## Unverified runtime behaviour

Not tested on Windows here: WinINet redirects/TLS/proxy behaviour, GitHub unauthenticated API
rate limits, Recycle Bin outcomes, Steam URI relaunch, file-lock races between the game,
`UNI2IMUpdater.exe --update` and `StagedAssets::Install`, Windows case-insensitivity/reparse
semantics, GUI confirmation flows, and PowerShell packaging.

## Sources

- `src/Addons/AddonUpdateCheck.cpp:42-45,783-806,869-1001,1056-1170,1210-1250,1465-1490`
- `src/ModLoader/AddonCatalog.cpp:110-338,363-378,380-476,478-643,645-683`
- `src/ModLoader/AddonStore.cpp:29-44,194-256,333-454,493-672,733-782,784-1287,1289-1300,1336-1468,2218-2397`
- `src/ModLoader/AddonReleaseFetch.cpp:8-82`
- `src/ModLoader/RepoList.cpp:15-147,177-238,277-310`
- `src/ModLoader/LoaderConfig.cpp:43-115,172-240`
- `src/ModLoader/PackStore.cpp:94-158,219-374`
- `src/Core/Formats/ZipArchive.cpp:19-22`; `src/Web/Http.cpp:19-25`
- `src/Web/GitHubRelease.cpp:14-28,59-135,167-186`; `src/Web/UpdateCheck.cpp:20-135,230-247`
- `src/Web/UpdateInstall.cpp:16-133`; `src/Web/ReleasePackage.cpp:13-56,107-180,197-300`
- `src/Updater/Standalone.cpp:179-233,235-378`; `src/Updater/Install.cpp:184-317`
- `src/Core/Boot/StagedAssets.cpp:20-34,57-74`
- `tools/package.ps1:65-118`; `tools/package_addons.ps1:37-87`; `addons/catalog.json`
- `src/Core/info.h:3-34`; `src/Core/Config/settings.def:28-29`
- `README.md:85-102`; `MODDING_GUIDE.md:277,313,317-320` (documentation claims)
