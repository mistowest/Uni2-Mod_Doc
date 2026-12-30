# API nativa de add-ons

UNI2-IM puede cargar add-ons de DLL x86 nativas desde `UNI2-IM\Addons\<folder>\`. La ABI C pública
se define en `src/Addons/AddonApi.h` en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
(UNI2-IM 1.1.4).

**Confianza:** CONFIRMED (source) para el número de versión, los nombres de exportación, el diseño
de la struct y la secuencia de carga. La API **no fue ejecutada** en Windows por este proyecto; el
comportamiento de los callbacks y las reglas de threading son UNKNOWN.

> **Discrepancia en la guía (D-01).** `MODDING_GUIDE.md:238,255,269` todavía describe
> `UNI2_ADDON_API_VERSION = 2` y un host "v2". El código fuente define la versión **7** con muchos más
> callbacks del host. Véase [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Versión y exportaciones

| Elemento | Valor | Fuente |
|---|---|---|
| Macro de versión de API | `UNI2_ADDON_API_VERSION 7u` | `src/Addons/AddonApi.h:6` |
| Exportación obligatoria | `UNI2_AddonInit` (`bool __stdcall(const Uni2AddonHost*, const char* addonDir)`) | `AddonApi.h:7,211` |
| Exportación opcional | `UNI2_AddonShutdown` (`void __stdcall()`) | `AddonApi.h:8,212` |
| Campo de la tabla del host | `uint32_t apiVersion` definido como `UNI2_ADDON_API_VERSION` | `AddonApi.h:88`; `AddonManager.cpp:784` |

Se espera que el add-on compruebe `host->apiVersion` por sí mismo; el loader llama a
`UNI2_AddonInit` sin comprobar antes las expectativas del add-on
(`src/Addons/AddonManager.cpp:976-1013`).

## Secuencia de carga

Fuente: `src/Addons/AddonManager.cpp:976-1013,1046-1095`; construcción de la tabla del host en `:778-851`.

1. `AddonManager::Initialize` se ejecuta después de que los módulos se congelen. Construye la tabla
   del host una vez (`BuildHostTable`) y luego recorre los registros descubiertos en orden, saltando
   los desactivados.
2. Para un registro habilitado con `Native`/`Dll` en `addon.ini` (después de que cualquier entrada
   Lua se haya cargado correctamente), `LoadNative` resuelve el nombre de la DLL con
   `AddonPaths::ResolveContained` (`:980-984`). Se rechaza una ruta que escape de la carpeta del
   add-on.
3. `LoadLibraryA(dllPath)` carga la DLL (`:986-992`). Un fallo marca el add-on como no cargado.
4. `GetProcAddress(module, "UNI2_AddonInit")` debe tener éxito (`:994-1001`); de lo contrario, el
   módulo se libera y el add-on falla.
5. Se llama a `init(&host, addonDir)` (`:1003-1008`). Devolver `false` libera el módulo y hace fallar
   el add-on.
6. Se busca `GetProcAddress(module, "UNI2_AddonShutdown")` (opcional) y se almacena el registro del
   plugin (`:1010-1012`).
7. Los add-ons pueden ser Lua, nativos o ambos (`IsLua()` e `IsNative()` son independientes). Si se
   declaran ambos, Lua carga primero y el nativo solo carga si Lua tuvo éxito (`:1073-1083`).

`host.gameDir` es el directorio del juego y `host.modRootDir` es la raíz de `UNI2-IM`
(`AddonManager.cpp:780-787`). El `addonDir` pasado a `UNI2_AddonInit` es la carpeta del add-on
(`:1003`).

## `Uni2AddonHost` (versión 7 de la API)

La struct se declara en `src/Addons/AddonApi.h:86-209`. Todos los punteros a función usan
`__stdcall`. El orden de los campos forma parte de la ABI. Los grupos siguientes siguen el orden de
la declaración.

### Identidad (4 campos, líneas 88-91)

`apiVersion`, `imVersion`, `gameDir`, `modRootDir`.

### Handles de log y renderizado (4, líneas 93-96)

`log(level, message)`, `getD3D9Device()`, `getGameWindow()`, `getImGuiContext()`.

### Memoria y firmas (4, líneas 98-101)

`rvaToAddress(rva)`, `signatureAddress(rva)`, `readMemory(dst, address, size)`,
`writeMemory(address, src, size)`.

### Callbacks de frame, overlay y entrada (5, líneas 103-112)

`registerFrameCallback`, `registerOverlayCallback`, `registerHudCallback`,
`registerWndProcCallback`, `registerDeviceCallbacks(onLost, onReset, user)`.

### Ayudantes de UI (3, líneas 114-122)

`showToast`, `notify`, `addMainMenuButton`.

### Renderizado, eventos del juego, hooks y entrada del overlay (6, líneas 124-133)

`registerRenderCallback`, `registerGameEvents(onStarted, onEnded, user)`, `setOverlayBlocksInput`,
`createHook`, `createApiHook`, `setHookEnabled`.

### Estado del juego (8, líneas 135-142)

`getScene`, `getSceneFrames`, `isInMatch`, `isOnline`, `isSpectating`, `getLocalSide`,
`getLoadedCharacter(side)`, `getCharacterName(charaId)`.

### Steam y replays (4, líneas 144-154)

`getLocalSteamId`, `setRichPresenceNote`, `getReplayFolder`, `saveReplayRecord`.

### Configuración (4, líneas 156-164)

`configGetString`, `configGetInt`, `configSetString`, `configSetInt`.

### Netplay, sesiones y espectación (17, líneas 166-195)

`registerNetSessionProvider`, `isSpectatorStoreHeld`, `registerConfirmedInputProvider`,
`getRawScene`, `getLobbyMemberData`, `getNetplaySummary`, `setSessionBuilder`,
`getSpectateState`, `spectateWatch`, `spectateLeave`, `getSpectatorsAllowed`,
`setSpectatorsAllowed`, `getSpectateNewestFrame`, `getSpectateBufferedFrames`,
`getSpectateUploadBytes`, `setCatchUp`, `setPresentSkip`.

### Entrada, overlay, callbacks de Steam, texto, display, round (7, líneas 197-208)

`setKeyboardModal`, `isImOverlayOpen`, `registerSteamCallbackFilter`, `drawGameText`,
`getDisplayTimingInfo`, `setDisplayPhaseOffsetNs`, `getRoundIndex`.

La implementación asigna todos los campos en `BuildHostTable`
(`src/Addons/AddonManager.cpp:783-850`).

## Tipos de apoyo

Declarados en `src/Addons/AddonApi.h`:

| Tipo | Líneas | Notas |
|---|---|---|
| `Uni2AddonLogLevel` | 12-18 | `INFO=0`, `WARN=1`, `ERROR=2`, `DEBUG=3`. |
| `Uni2AddonToastKind` | 20-26 | `INFO=0`, `SUCCESS=1`, `WARNING=2`, `ERROR=3`. |
| `Uni2GameEnding` | 28-33 | `DECIDED=0`, `OPPONENT_LEFT=1`, `CONNECTION_LOST=2`. |
| `Uni2GameResult` | 35-44 | Ending, ganador, lado local, dos Steam IDs, dos IDs de personaje, puntero/tamaño del registro de replay. |
| `Uni2NetSessionStatus` | 46-59 | Steam ID del peer, estado del peer, recuentos de jugadores/espectadores, ping, throughput, salida pendiente, retraso de frame, flags. |
| `Uni2TextAlign` | 61-66 | `LEFT=0`, `CENTRE=1`, `RIGHT=2`; `UNI2_GAME_FONT_CURRENT (-1)` en la línea 68. |
| `Uni2SpectateState` | 70-80 | `IDLE` hasta `WATCHING`, además de `REFUSED`, `KICKED`. |
| Callback typedefs | 82-84 | `Uni2QueryNetSessionFn`, `Uni2GetConfirmedFrameFn`, `Uni2ReadConfirmedInputFn`. |
| Init/shutdown typedefs | 211-212 | Usados por `LoadNative`. |

## Forma mínima de un add-on nativo (ilustrativa)

Este esqueleto se escribió para esta documentación a partir de los nombres de campo anteriores. **No
fue compilado ni ejecutado** por este proyecto; trátalo como punto de partida y pruébalo en Windows
con la versión objetivo de UNI2-IM.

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

Notas:

- El ejecutable del juego es x86 de 32 bits (máquina PE `0x14c`, véase
  [evidence-log.md](../research/evidence-log.md) E-002), por lo que la DLL debe coincidir con esa
  arquitectura y convención de llamada.
- `UNI2_AddonShutdown` es opcional. Si está presente, se almacena en el momento de la carga; esta
  auditoría no rastreó cuándo se invoca.
- Los hooks y las escrituras en memoria pueden colgar el juego o corromper el estado. No hay sandbox.

## Campos del manifiesto del add-on relevantes para DLL nativas

De `src/Addons/AddonManifest.cpp:125-126` (analizado por `AddonManifest::Parse`):

```ini
[Addon]
Id = example-native
Name = Example Native Add-on
Version = 1.0.0
Native = example.dll
```

`Native` y `Dll` son alias. El nombre se resuelve en relación con la carpeta del add-on con
comprobaciones de contención. Véase [addons.md](addons.md) para la referencia completa del
manifiesto.

## Seguridad y distribución

- La inspección de add-ons del loader advierte sobre extensiones binarias nativas (`.dll`, `.asi`,
  `.pyd`, `.node`), pero no las bloquea; los usuarios confirman la advertencia
  (`src/ModLoader/AddonCatalog.cpp:248-279`; `src/ModLoader/AddonStore.cpp:551-553,1150-1158`).
- Las DLL nativas se ejecutan con los privilegios del juego. Instala solo add-ons nativos cuyo
  origen y código fuente confíes.
- El actualizador/instalador de UNI2-IM no implementa firma de código ni verificación de firmas;
  véase [distribution-and-updates.md](distribution-and-updates.md).

## Fuentes

- `src/Addons/AddonApi.h:1-214`
- `src/Addons/AddonManager.cpp:778-851,960-1095`
- `src/Addons/AddonPaths.cpp:69-129`
- `src/Addons/AddonManifest.cpp:125-126`
- `MODDING_GUIDE.md:228-269` (afirmación documental, versión desactualizada)
