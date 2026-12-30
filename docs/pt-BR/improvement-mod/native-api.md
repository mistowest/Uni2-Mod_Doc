# API nativa de add-ons

O UNI2-IM pode carregar add-ons de DLL x86 nativas de `UNI2-IM\Addons\<folder>\`. A ABI C pública
está definida em `src/Addons/AddonApi.h` no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
(UNI2-IM 1.1.4).

**Confiança:** CONFIRMED (source) para o número de versão, nomes de export, layout da struct e sequência
de carga. A API **não foi executada** no Windows por este projeto; o comportamento dos callbacks e as
regras de threading são UNKNOWN.

> **Discrepância do guia (D-01).** `MODDING_GUIDE.md:238,255,269` ainda descreve
> `UNI2_ADDON_API_VERSION = 2` e um host "v2". A fonte define a versão **7** com muitos mais callbacks
> do host. Veja [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Versão e exports

| Item | Valor | Fonte |
|---|---|---|
| Macro de versão da API | `UNI2_ADDON_API_VERSION 7u` | `src/Addons/AddonApi.h:6` |
| Export obrigatório | `UNI2_AddonInit` (`bool __stdcall(const Uni2AddonHost*, const char* addonDir)`) | `AddonApi.h:7,211` |
| Export opcional | `UNI2_AddonShutdown` (`void __stdcall()`) | `AddonApi.h:8,212` |
| Campo da tabela do host | `uint32_t apiVersion` definido como `UNI2_ADDON_API_VERSION` | `AddonApi.h:88`; `AddonManager.cpp:784` |

Espera-se que o add-on verifique `host->apiVersion` por conta própria; o loader chama
`UNI2_AddonInit` sem pré-verificar as expectativas do add-on
(`src/Addons/AddonManager.cpp:976-1013`).

## Sequência de carga

Fonte: `src/Addons/AddonManager.cpp:976-1013,1046-1095`; construção da tabela do host em `:778-851`.

1. `AddonManager::Initialize` roda após os módulos serem congelados. Ele constrói a tabela do host
   uma vez (`BuildHostTable`), depois itera os registros descobertos em ordem, pulando os
   desativados.
2. Para um registro habilitado com `Native`/`Dll` em `addon.ini` (depois de qualquer entrada Lua ter
   carregado com sucesso), `LoadNative` resolve o nome da DLL com `AddonPaths::ResolveContained`
   (`:980-984`). Um caminho que escapa da pasta do add-on é rejeitado.
3. `LoadLibraryA(dllPath)` carrega a DLL (`:986-992`). Falha marca o add-on como não carregado.
4. `GetProcAddress(module, "UNI2_AddonInit")` deve ter sucesso (`:994-1001`); caso contrário, o
   módulo é liberado e o add-on falha.
5. `init(&host, addonDir)` é chamado (`:1003-1008`). Retornar `false` libera o módulo e faz o add-on
   falhar.
6. `GetProcAddress(module, "UNI2_AddonShutdown")` é buscado (opcional) e o registro do plugin é
   armazenado (`:1010-1012`).
7. Add-ons podem ser Lua, nativos ou ambos (`IsLua()` e `IsNative()` são independentes). Se ambos forem
   declarados, Lua carrega primeiro e o nativo carrega somente se Lua tiver sucesso (`:1073-1083`).

`host.gameDir` é o diretório do jogo e `host.modRootDir` é a raiz `UNI2-IM`
(`AddonManager.cpp:780-787`). O `addonDir` passado a `UNI2_AddonInit` é a pasta do add-on (`:1003`).

## `Uni2AddonHost` (versão 7 da API)

A struct está declarada em `src/Addons/AddonApi.h:86-209`. Todos os ponteiros de função usam
`__stdcall`. A ordem dos campos faz parte da ABI. Os grupos abaixo seguem a ordem da declaração.

### Identidade (4 campos, linhas 88-91)

`apiVersion`, `imVersion`, `gameDir`, `modRootDir`.

### Handles de log e renderização (4, linhas 93-96)

`log(level, message)`, `getD3D9Device()`, `getGameWindow()`, `getImGuiContext()`.

### Memória e assinaturas (4, linhas 98-101)

`rvaToAddress(rva)`, `signatureAddress(rva)`, `readMemory(dst, address, size)`,
`writeMemory(address, src, size)`.

### Callbacks de frame, overlay e entrada (5, linhas 103-112)

`registerFrameCallback`, `registerOverlayCallback`, `registerHudCallback`,
`registerWndProcCallback`, `registerDeviceCallbacks(onLost, onReset, user)`.

### Auxiliares de UI (3, linhas 114-122)

`showToast`, `notify`, `addMainMenuButton`.

### Renderização, eventos do jogo, hooks e entrada do overlay (6, linhas 124-133)

`registerRenderCallback`, `registerGameEvents(onStarted, onEnded, user)`, `setOverlayBlocksInput`,
`createHook`, `createApiHook`, `setHookEnabled`.

### Estado do jogo (8, linhas 135-142)

`getScene`, `getSceneFrames`, `isInMatch`, `isOnline`, `isSpectating`, `getLocalSide`,
`getLoadedCharacter(side)`, `getCharacterName(charaId)`.

### Steam e replays (4, linhas 144-154)

`getLocalSteamId`, `setRichPresenceNote`, `getReplayFolder`, `saveReplayRecord`.

### Configuração (4, linhas 156-164)

`configGetString`, `configGetInt`, `configSetString`, `configSetInt`.

### Netplay, sessões e espectador (17, linhas 166-195)

`registerNetSessionProvider`, `isSpectatorStoreHeld`, `registerConfirmedInputProvider`,
`getRawScene`, `getLobbyMemberData`, `getNetplaySummary`, `setSessionBuilder`,
`getSpectateState`, `spectateWatch`, `spectateLeave`, `getSpectatorsAllowed`,
`setSpectatorsAllowed`, `getSpectateNewestFrame`, `getSpectateBufferedFrames`,
`getSpectateUploadBytes`, `setCatchUp`, `setPresentSkip`.

### Entrada, overlay, callbacks Steam, texto, display, round (7, linhas 197-208)

`setKeyboardModal`, `isImOverlayOpen`, `registerSteamCallbackFilter`, `drawGameText`,
`getDisplayTimingInfo`, `setDisplayPhaseOffsetNs`, `getRoundIndex`.

A implementação atribui cada campo em `BuildHostTable` (`src/Addons/AddonManager.cpp:783-850`).

## Tipos de apoio

Declarados em `src/Addons/AddonApi.h`:

| Tipo | Linhas | Notas |
|---|---|---|
| `Uni2AddonLogLevel` | 12-18 | `INFO=0`, `WARN=1`, `ERROR=2`, `DEBUG=3`. |
| `Uni2AddonToastKind` | 20-26 | `INFO=0`, `SUCCESS=1`, `WARNING=2`, `ERROR=3`. |
| `Uni2GameEnding` | 28-33 | `DECIDED=0`, `OPPONENT_LEFT=1`, `CONNECTION_LOST=2`. |
| `Uni2GameResult` | 35-44 | Fim, vencedor, lado local, dois Steam IDs, dois IDs de personagem, ponteiro/tamanho do registro de replay. |
| `Uni2NetSessionStatus` | 46-59 | Steam ID do par, estado do par, contagens de jogadores/espectadores, ping, vazão, saída pendente, defasagem de frame, flags. |
| `Uni2TextAlign` | 61-66 | `LEFT=0`, `CENTRE=1`, `RIGHT=2`; `UNI2_GAME_FONT_CURRENT (-1)` na linha 68. |
| `Uni2SpectateState` | 70-80 | `IDLE` até `WATCHING`, mais `REFUSED`, `KICKED`. |
| Typedefs de callback | 82-84 | `Uni2QueryNetSessionFn`, `Uni2GetConfirmedFrameFn`, `Uni2ReadConfirmedInputFn`. |
| Typedefs de init/shutdown | 211-212 | Usados por `LoadNative`. |

## Forma mínima de um add-on nativo (ilustrativa)

Este esqueleto foi escrito para esta documentação a partir dos nomes de campos acima. Ele **não foi
compilado nem executado** por este projeto; trate-o como ponto de partida e teste no Windows com a
versão alvo do UNI2-IM.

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

- O executável do jogo é x86 de 32 bits (PE machine `0x14c`, veja
  [evidence-log.md](../research/evidence-log.md) E-002), então a DLL deve corresponder a essa
  arquitetura e convenção de chamada.
- `UNI2_AddonShutdown` é opcional. Se presente, é armazenado no momento da carga; esta auditoria não
  rastreou quando ele é invocado.
- Hooks e escritas de memória podem travar o jogo ou corromper o estado. Não há sandbox.

## Campos de manifesto de add-on relevantes para DLLs nativas

De `src/Addons/AddonManifest.cpp:125-126` (analisado por `AddonManifest::Parse`):

```ini
[Addon]
Id = example-native
Name = Example Native Add-on
Version = 1.0.0
Native = example.dll
```

`Native` e `Dll` são aliases. O nome é resolvido relativo à pasta do add-on com verificações de
contenção. Veja [addons.md](addons.md) para a referência completa do manifesto.

## Segurança e distribuição

- A inspeção de add-ons do loader avisa sobre extensões de binários nativos (`.dll`, `.asi`, `.pyd`,
  `.node`), mas não as bloqueia; os usuários confirmam o aviso
  (`src/ModLoader/AddonCatalog.cpp:248-279`; `src/ModLoader/AddonStore.cpp:551-553,1150-1158`).
- DLLs nativas rodam com os privilégios do jogo. Instale apenas add-ons nativos cuja fonte e
  proveniência você confia.
- Nenhuma assinatura de código ou verificação de assinatura é implementada pelo atualizador/instalador
  do UNI2-IM; veja [distribution-and-updates.md](distribution-and-updates.md).

## Fontes

- `src/Addons/AddonApi.h:1-214`
- `src/Addons/AddonManager.cpp:778-851,960-1095`
- `src/Addons/AddonPaths.cpp:69-129`
- `src/Addons/AddonManifest.cpp:125-126`
- `MODDING_GUIDE.md:228-269` (afirmação documental, versão desatualizada)
