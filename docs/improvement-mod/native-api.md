# Native add-on API

UNI2-IM can load native x86 DLL add-ons from `UNI2-IM\Addons\<folder>\`. The public C ABI is
defined in `src/Addons/AddonApi.h` at commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
(UNI2-IM 1.1.4).

**Confidence:** CONFIRMED (source) for the version number, export names, struct layout and load
sequence. The API was **not executed** on Windows by this project; callback behaviour and
threading rules are UNKNOWN.

> **Guide discrepancy (D-01).** `MODDING_GUIDE.md:238,255,269` still describes
> `UNI2_ADDON_API_VERSION = 2` and a "v2" host. The source defines version **7** with many more
> host callbacks. See [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Version and exports

| Item | Value | Source |
|---|---|---|
| API version macro | `UNI2_ADDON_API_VERSION 7u` | `src/Addons/AddonApi.h:6` |
| Required export | `UNI2_AddonInit` (`bool __stdcall(const Uni2AddonHost*, const char* addonDir)`) | `AddonApi.h:7,211` |
| Optional export | `UNI2_AddonShutdown` (`void __stdcall()`) | `AddonApi.h:8,212` |
| Host table field | `uint32_t apiVersion` set to `UNI2_ADDON_API_VERSION` | `AddonApi.h:88`; `AddonManager.cpp:784` |

The add-on is expected to check `host->apiVersion` itself; the loader calls `UNI2_AddonInit`
without pre-checking the add-on's expectations (`src/Addons/AddonManager.cpp:976-1013`).

## Load sequence

Source: `src/Addons/AddonManager.cpp:976-1013,1046-1095`; host table construction at `:778-851`.

1. `AddonManager::Initialize` runs after modules are frozen. It builds the host table once
   (`BuildHostTable`), then iterates discovered records in order, skipping disabled ones.
2. For an enabled record with `Native`/`Dll` in `addon.ini` (after any Lua entry has loaded
   successfully), `LoadNative` resolves the DLL name with `AddonPaths::ResolveContained`
   (`:980-984`). A path that escapes the add-on folder is rejected.
3. `LoadLibraryA(dllPath)` loads the DLL (`:986-992`). Failure marks the add-on as not loaded.
4. `GetProcAddress(module, "UNI2_AddonInit")` must succeed (`:994-1001`); otherwise the module is
   freed and the add-on fails.
5. `init(&host, addonDir)` is called (`:1003-1008`). Returning `false` frees the module and fails
   the add-on.
6. `GetProcAddress(module, "UNI2_AddonShutdown")` is looked up (optional) and the plugin record
   is stored (`:1010-1012`).
7. Add-ons can be Lua, native, or both (`IsLua()` and `IsNative()` are independent). If both are
   declared, Lua loads first and native loads only if Lua succeeded (`:1073-1083`).

`host.gameDir` is the game directory and `host.modRootDir` is the `UNI2-IM` root
(`AddonManager.cpp:780-787`). `addonDir` passed to `UNI2_AddonInit` is the add-on folder
(`:1003`).

## `Uni2AddonHost` (API version 7)

The struct is declared at `src/Addons/AddonApi.h:86-209`. All function pointers use
`__stdcall`. Field order is part of the ABI. Groups below follow the declaration order.

### Identity (4 fields, lines 88-91)

`apiVersion`, `imVersion`, `gameDir`, `modRootDir`.

### Logging and rendering handles (4, lines 93-96)

`log(level, message)`, `getD3D9Device()`, `getGameWindow()`, `getImGuiContext()`.

### Memory and signatures (4, lines 98-101)

`rvaToAddress(rva)`, `signatureAddress(rva)`, `readMemory(dst, address, size)`,
`writeMemory(address, src, size)`.

### Frame, overlay and input callbacks (5, lines 103-112)

`registerFrameCallback`, `registerOverlayCallback`, `registerHudCallback`,
`registerWndProcCallback`, `registerDeviceCallbacks(onLost, onReset, user)`.

### UI helpers (3, lines 114-122)

`showToast`, `notify`, `addMainMenuButton`.

### Render, game events, hooks and overlay input (6, lines 124-133)

`registerRenderCallback`, `registerGameEvents(onStarted, onEnded, user)`, `setOverlayBlocksInput`,
`createHook`, `createApiHook`, `setHookEnabled`.

### Game state (8, lines 135-142)

`getScene`, `getSceneFrames`, `isInMatch`, `isOnline`, `isSpectating`, `getLocalSide`,
`getLoadedCharacter(side)`, `getCharacterName(charaId)`.

### Steam and replays (4, lines 144-154)

`getLocalSteamId`, `setRichPresenceNote`, `getReplayFolder`, `saveReplayRecord`.

### Configuration (4, lines 156-164)

`configGetString`, `configGetInt`, `configSetString`, `configSetInt`.

### Netplay, sessions and spectating (17, lines 166-195)

`registerNetSessionProvider`, `isSpectatorStoreHeld`, `registerConfirmedInputProvider`,
`getRawScene`, `getLobbyMemberData`, `getNetplaySummary`, `setSessionBuilder`,
`getSpectateState`, `spectateWatch`, `spectateLeave`, `getSpectatorsAllowed`,
`setSpectatorsAllowed`, `getSpectateNewestFrame`, `getSpectateBufferedFrames`,
`getSpectateUploadBytes`, `setCatchUp`, `setPresentSkip`.

### Input, overlay, Steam callbacks, text, display, round (7, lines 197-208)

`setKeyboardModal`, `isImOverlayOpen`, `registerSteamCallbackFilter`, `drawGameText`,
`getDisplayTimingInfo`, `setDisplayPhaseOffsetNs`, `getRoundIndex`.

The implementation assigns every field in `BuildHostTable` (`src/Addons/AddonManager.cpp:783-850`).

## Supporting types

Declared in `src/Addons/AddonApi.h`:

| Type | Lines | Notes |
|---|---|---|
| `Uni2AddonLogLevel` | 12-18 | `INFO=0`, `WARN=1`, `ERROR=2`, `DEBUG=3`. |
| `Uni2AddonToastKind` | 20-26 | `INFO=0`, `SUCCESS=1`, `WARNING=2`, `ERROR=3`. |
| `Uni2GameEnding` | 28-33 | `DECIDED=0`, `OPPONENT_LEFT=1`, `CONNECTION_LOST=2`. |
| `Uni2GameResult` | 35-44 | Ending, winner, local side, two Steam IDs, two character IDs, replay record pointer/size. |
| `Uni2NetSessionStatus` | 46-59 | Peer Steam ID, peer state, player/spectator counts, ping, throughput, pending output, frame lag, flags. |
| `Uni2TextAlign` | 61-66 | `LEFT=0`, `CENTRE=1`, `RIGHT=2`; `UNI2_GAME_FONT_CURRENT (-1)` at line 68. |
| `Uni2SpectateState` | 70-80 | `IDLE` through `WATCHING`, plus `REFUSED`, `KICKED`. |
| Callback typedefs | 82-84 | `Uni2QueryNetSessionFn`, `Uni2GetConfirmedFrameFn`, `Uni2ReadConfirmedInputFn`. |
| Init/shutdown typedefs | 211-212 | Used by `LoadNative`. |

## Minimal shape of a native add-on (illustrative)

This skeleton is written for this documentation from the field names above. It was **not
compiled or run** by this project; treat it as a starting point and test on Windows with the
target UNI2-IM version.

```cpp
#include "AddonApi.h"

static const Uni2AddonHost* g_host = nullptr;

extern "C" __declspec(dllexport) bool __stdcall
UNI2_AddonInit(const Uni2AddonHost* host, const char* addonDir)
{
    if (!host || host->apiVersion < 7u)
        return false;
    g_host = host;
    host->log(UNI2_LOG_INFO, "example add-on initialised");
    return true;
}

extern "C" __declspec(dllexport) void __stdcall UNI2_AddonShutdown()
{
    g_host = nullptr;
}
```

Notes:

- The game executable is 32-bit x86 (PE machine `0x14c`, see
  [evidence-log.md](../research/evidence-log.md) E-002), so the DLL must match that architecture
  and calling convention.
- `UNI2_AddonShutdown` is optional. If present, it is stored at load time; this audit did not
  trace when it is invoked.
- Hooks and memory writes can crash the game or corrupt state. There is no sandbox.

## Add-on manifest fields relevant to native DLLs

From `src/Addons/AddonManifest.cpp:125-126` (parsed by `AddonManifest::Parse`):

```ini
[Addon]
Id = example-native
Name = Example Native Add-on
Version = 1.0.0
Native = example.dll
```

`Native` and `Dll` are aliases. The name is resolved relative to the add-on folder with
containment checks. See [addons.md](addons.md) for the full manifest reference.

## Security and distribution

- The loader's add-on inspection warns about native binary extensions (`.dll`, `.asi`, `.pyd`,
  `.node`) but does not block them; users confirm the warning
  (`src/ModLoader/AddonCatalog.cpp:248-279`; `src/ModLoader/AddonStore.cpp:551-553,1150-1158`).
- Native DLLs run with the game's privileges. Only install native add-ons whose source and
  provenance you trust.
- No code signing or signature verification is implemented by UNI2-IM's updater/installer; see
  [distribution-and-updates.md](distribution-and-updates.md).

## Sources

- `src/Addons/AddonApi.h:1-214`
- `src/Addons/AddonManager.cpp:778-851,960-1095`
- `src/Addons/AddonPaths.cpp:69-129`
- `src/Addons/AddonManifest.cpp:125-126`
- `MODDING_GUIDE.md:228-269` (documentation claim, stale version)
