# Add-ons

Add-ons do UNI2-IM são pastas em `UNI2-IM\Addons\`. Uma pasta se torna um add-on quando contém
`addon.ini`. Dependendo do manifesto, um add-on pode ser um add-on de script Lua, um add-on de DLL
nativa, um ativador de módulo, um asset pack ou uma combinação.

**Confiança:** CONFIRMED (source) no commit `0fb16f9d...` para descoberta, parsing de manifesto,
ativação e carregamento; o comportamento em runtime dos scripts está fora desta auditoria.

## Layout de pastas

```text
UNI2-IM/
  Addons/
    <folder>/
      addon.ini              required manifest
      <scripts>.lua          referenced by Entry/Script
      <native>.dll           referenced by Native/Dll
      BasePals/...           optional asset folders (see asset-packs.md)
      Patches/...
      StageIcons/...
      Shaders/...
      .addon-source.json     written by loader/updaters for installed add-ons
  Config/
    Addons.ini               [Addons] Order/Off (pipe-separated IDs)
```

- Raiz: `AddonManager::Root()` retorna `GetModRootPath("Addons")`
  (`src/Addons/AddonManager.cpp:63,1017-1020`).
- Descoberta (`AddonManager.cpp:907-958`): enumera subpastas diretas, pula entradas iniciadas por
  ponto e arquivos, exige um `addon.ini` legível, o analisa e armazena um registro com ID de manifesto
  sanitizado. Listas persistidas de ordem/desativados são indexadas pelo ID de manifesto, não pelo
  nome da pasta (`:931-935`).
- `[Addons] Order` e `[Addons] Off` são listas separadas por pipe armazenadas em
  `Config\Addons.ini` (`AddonManager.cpp:63-67,888-905`; roteamento em
  `src/Core/Config/ConfigLayout.cpp:27`).

## `addon.ini`

Analisado por `AddonManifest::Parse` (`src/Addons/AddonManifest.cpp:75-138`). Regras:

- Apenas a seção `[Addon]` é lida (sem diferenciar maiúsculas/minúsculas; texto antes de qualquer
  seção conta como dentro dela). Outras seções são ignoradas (`:81-103`). Linhas que começam com `;`
  ou `#` são comentários (`:92-93`). Chaves são divididas no primeiro `=`; chaves e valores são
  aparados (`:105-111`).
- `Id`: usado somente se válido; caso contrário, o nome da pasta contenedora é usado como fallback
  (`:77-78,113-114`). IDs válidos têm 1–64 caracteres, não são `.` ou `..` e não podem conter bytes
  `<= 0x20` ou `>= 0x7f` nem qualquer um de `| [ ] / \ :` (`:57-71`).
- `Name`: usado se não vazio; caso contrário, fallback para o ID (`:78-79,115-116`).
- `Version`, `Author`: strings simples (`:117-120`).
- `Description` ou `Note`: string simples (`:121-122`).
- `Entry` ou `Script`: script de entrada Lua (`:123-124`). `IsLua()` é verdadeiro quando não vazio.
- `Native` ou `Dll`: nome da DLL nativa (`:125-126`). `IsNative()` é verdadeiro quando não vazio.
- `Url`: armazenado (`:127-128`); o loader o usa como URL de origem de fallback quando
  `.addon-source.json` não tem uma.
- `Modules`, `Module` ou `EnablesModule`: listas de tokens combinadas (`:129-130`); tokens são
  separados por espaço, vírgula, `|` ou `;` (`:34-55`). `IsModule()` é verdadeiro quando não vazio.
- `Assets`: armazenado como string livre (`:131-132`). **Isso não controla o carregamento de assets**;
  veja D-04 em [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).
- Configurações no estilo `[AddonSettings]` são analisadas separadamente por `AddonSettings::Parse`
  (`:135`).

Os predicados de tipo de manifesto estão declarados em `src/Addons/AddonManifest.h:8-27`.

### Exemplo (sintético)

```ini
[Addon]
Id = example-lua-addon
Name = Example Lua Add-on
Version = 1.0.0
Author = Example Author
Description = Minimal example.
Entry = main.lua
Url = https://github.com/example/example-lua-addon
```

## Ativação na inicialização

Fonte: `src/Addons/AddonManager.cpp:1022-1044`, `src/Core/Config/Features.cpp:60-82`,
`src/Core/Boot/dllmain.cpp:145-160`.

1. Antes de os módulos serem congelados, `AddonManager::PrepareBeforeFreeze()` cria a raiz de
   add-ons, descobre add-ons e, para cada add-on **habilitado** com tokens de módulo, resolve cada
   token sem diferenciar maiúsculas/minúsculas contra as 14 chaves de `FeatureCatalog`
   (`AddonManager.cpp:960-974`) e chama `Features::EnableTransient(id)`.
2. `Features::Freeze()` tira um snapshot do estado habilitado (menos supressões do modo streamer) para
   o processo. Após o congelamento, `IsLoaded` retorna o snapshot congelado.
3. Mais tarde, `AddonManager::Initialize()` carrega scripts Lua e DLLs nativas habilitados e inicia o
   verificador de atualizações.

Consequências (CONFIRMED source):

- A ativação de módulos por add-ons é **somente em memória**; não grava `Modules.ini`.
- Tokens de módulo desconhecidos são ignorados.
- Add-ons desativados não contribuem com nada. Habilitar/desabilitar um add-on tem efeito na próxima
  inicialização para módulos e código nativo; scripts Lua podem ser recarregados em runtime
  (`AddonManager.cpp:1097-1138,1332-1361`).
- O modo streamer suprime um conjunto fixo de módulos no congelamento (`Features.cpp:15-31`),
  incluindo os habilitados por add-ons.

## Add-ons Lua

- O script de entrada é resolvido por `AddonPaths::ResolveContained`, que rejeita caminhos absolutos,
  formatos com unidade/dois-pontos, caracteres de controle, segmentos `..` e caminhos que escapam da
  pasta do add-on (incluindo alvos de reparse point) (`src/Addons/AddonPaths.cpp:69-129`; usado em
  `src/Addons/LuaHost.cpp:489-496`).
- Lua 5.4 é embutido; a API é exposta pela tabela global `uni2`. Veja
  [lua-api.md](lua-api.md) para a lista de registros verificados na fonte.
- A recarga em runtime (`ReloadLua`) descarrega e recarrega scripts Lua habilitados; não descarrega
  plugins nativos nem reexecuta a ativação de módulos.

## Add-ons nativos

- O nome da DLL é resolvido com a mesma verificação de contenção (`AddonManager.cpp:976-984`),
  carregado com `LoadLibraryA`, e `UNI2_AddonInit` é chamado com a tabela do host e a pasta do
  add-on. `UNI2_AddonShutdown` é opcional no carregamento e armazenado se presente (`:986-1012`).
- Veja [native-api.md](native-api.md) para versão 7 da API, exports e campos do host.

## Add-ons somente de assets / somente de módulos

Um add-on pode ter apenas `Modules = ...` e/ou pastas de assets. Sem `Entry` e sem `Native`, ele ativa
módulos (se houver) antes do congelamento e contribui com pastas de assets por estar habilitado. Não
há carregamento de Lua ou DLL. A chave `Assets` não é necessária para descoberta de assets.

## Remoção e desativação

- `AddonManager::SetEnabled` persiste o novo estado. Add-ons nativos (incluindo add-ons somente de
  assets ou somente de módulos sem Lua) definem `g_needsRestart`. Add-ons Lua disparam `ReloadLua`; se
  também declararem `Modules`, um reinício também é necessário (`AddonManager.cpp:1097-1138`).
- O loader grava as mesmas listas `Order`/`Off`; remover um add-on no loader o envia para a Lixeira
  (`src/ModLoader/AddonStore.cpp:1794-1811`).
- Consumidores de assets armazenam em cache/varrem uma vez (`BasePals.cpp:143-176`,
  `BundledPack.cpp:107-123`, `StageIcons.cpp:173-176`), então a remoção de assets em tempo real não é
  confiável. Reinicie após alterações.

## Metadados de publicação

Add-ons instalados podem carregar `.addon-source.json` com campos `url`, `tag`, `version`, `sha256`,
`source` e `id` (`src/ModLoader/AddonStore.cpp:29-44,333-347`). O atualizador dentro do jogo e o
loader usam isso mais os manifestos de release para decidir se existe uma atualização. Veja
[distribution-and-updates.md](distribution-and-updates.md).
