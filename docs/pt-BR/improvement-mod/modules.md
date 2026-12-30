# Módulos de recursos

O UNI2-IM organiza o comportamento opcional em **14 módulos de recursos**. Um módulo pode ser
alternado em `UNI2-IM\Config\Modules.ini` sob `[Modules]`, ativado em memória por um add-on antes do
congelamento na inicialização, ou alternado na UI do loader (aplicado no próximo lançamento). O
catálogo vive em `src/Core/Config/FeatureCatalog.cpp:5-20` no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`.

**Confiança:** CONFIRMED (source) para chaves de módulo, títulos/resumos do catálogo, padrões,
ativação e semântica de congelamento. O comportamento em runtime de cada módulo além do resumo do
catálogo está fora desta auditoria.

> `MODDING_GUIDE.md:296-297` lista apenas 7 das 14 chaves como tokens válidos de `Modules =` (D-03).
> Todas as 14 chaves do catálogo são resolvidas sem diferenciar maiúsculas/minúsculas por
> `ResolveFeatureKey` (`src/Addons/AddonManager.cpp:960-974`); nomes internos de enum como `Id_Training`
> **não** são aceitos.

## Os 14 módulos

Fonte: `src/Core/Config/FeatureCatalog.cpp:5-20`; padrões de reparo:
`src/Core/Config/settings.def:285-298`; padrões de instalação limpa:
`src/Core/Config/default_ini.h:208-223`.

| Chave | Título do catálogo | Resumo do catálogo | Padrão de reparo | Padrão limpo |
|---|---|---|---:|---:|
| `Music` | Music | Soundpacks, suas faixas e as regras do que toca onde. | 0 | 1 |
| `Subtitles` | Subtitles | Linhas na tela para o que cada personagem diz. | 0 | 1 |
| `Privacy` | Privacy | Oculta nomes de oponentes, nomes de salas e IR. | 1 | 1 |
| `NetcodePatches` | Netcode patches | O ajuste de sincronia de tempo e ida e volta do mod para partidas online. | 1 | 1 |
| `NetplayWindow` | Netplay window | Rollback, ping, a sala e seu histórico de partidas. | 1 | 1 |
| `Training` | Training | Hitboxes, o medidor de frames, avanço de frames, o dummy e o HUD de treino. | 1 | 1 |
| `Palettes` | Palettes | Paletas personalizadas, o editor de cores e compartilhamento de paletas online. | 1 | 1 |
| `Stages` | Stages | Palcos adicionados e ocultos, cartões de palco e a escolha aleatória de palco. | 0 | 1 |
| `Replays` | Replays | Arquivos de replay, Start Replay e manter o replay quando o jogo fecha. | 1 | 1 |
| `VoicesAndSound` | Voices and sound | Trocas de voz e packs de efeitos sonoros. | 0 | 1 |
| `GamePatches` | Game patches | Jogar dados de batalha de uma versão mais antiga. Online, a versão do host ainda vale. | 0 | 1 |
| `CharacterArt` | Character art and announcers | Arte alternativa de personagens e os narradores de MELTY BLOOD TYPE LUMINA. | 0 | 1 |
| `ModPacks` | Mod packs | Pastas em `UNI2-IM\Packs` que substituem arquivos do jogo. | 1 | 1 |
| `Graphics` | Graphics | Resolução de saída e de palco, shaders, POTATO MODE e ritmo de frames. | 0 | 1 |

`TrainingHidden` é uma configuração inteira de `[Modules]`, não uma chave de módulo
(`src/Core/Config/settings.def:299`).

## Dois conjuntos de padrões diferentes

Este é um comportamento não documentado da fonte (D-10):

- **Divisão realmente limpa** (sem `Config\Mod.ini` e sem `UNI2_IM.ini` legado): `ConfigBoot` constrói
  padrões a partir de `default_ini.h`, e `ConfigFiles::SplitFirstTime` grava os arquivos separados
  (`src/Core/Config/ConfigBoot.cpp:22-46`; `src/Core/Config/ConfigFiles.cpp:135-174`). Todas as 14
  chaves de `[Modules]` são `1` (`src/Core/Config/default_ini.h:208-223`; o modelo legado
  `resource/UNI2_IM.ini:205-220` concorda).
- **Reparo posterior / chaves ausentes / arquivo satélite apagado**: `Settings::LoadSettingsFile` e
  `CompleteIniFile` adicionam chaves ausentes de `settings.def`
  (`src/Core/Config/Settings.cpp:202-218,348-369`), o que produz a divisão 7 ligados/7 desligados na
  tabela acima. Como as gravações são roteadas, apagar `Modules.ini` enquanto `Config\Mod.ini` existe
  o recria via reparo com a divisão de 7 ligados.
- O `IsCoreModule` / `ResetCleanBaseModules` ("base limpa") do loader reflete a divisão de 7 ligados
  (`src/ModLoader/LoaderConfig.cpp:132-170`).

Não presuma que uma configuração reparada tenha os mesmos padrões de módulo de uma instalação limpa.

## Roteamento de configuração

- `[Modules]` e `[Mods]` roteiam para `UNI2-IM\Config\Modules.ini`.
- `[Addons]` roteia para `UNI2-IM\Config\Addons.ini`.
- Seções desconhecidas roteiam para `UNI2-IM\Config\Mod.ini`.

Fonte: `src/Core/Config/ConfigLayout.cpp:17-53,84-98`. O estado exclusivo do loader
(`[Loader] UpdateOnStart`, `OfficialAssetsInstalled`) vive em `Config\ModLoader.ini`, e o diretório
do jogo/idioma salvos pelo loader vivem em `UNI2ModLoader.ini` ao lado do executável do loader
(`src/ModLoader/LoaderConfig.cpp:43-57,102-115,172-230`).

## Ativação e congelamento

Ordem de inicialização (`src/Core/Boot/dllmain.cpp:145-160,400-401,443-448`):

1. Assets preparados (staged) são tratados.
2. Configurações são carregadas (`Stage_Settings`: `LoadSettingsFile`, `ApplySettings`,
   idioma/atalhos de teclado).
3. `AddonManager::PrepareBeforeFreeze()` cria a raiz de add-ons, descobre add-ons e, para cada add-on
   **habilitado** com tokens de módulo, resolve cada token para um ID do catálogo e chama
   `Features::EnableTransient(id)` (`src/Addons/AddonManager.cpp:1022-1044`).
4. `Features::Freeze()` tira um snapshot de `IsOn(id) && !(streamerMode && suppressed(id))` em
   `g_loaded` para o processo (`src/Core/Config/Features.cpp:60-74`).
5. Mais tarde, `AddonManager::Initialize()` carrega add-ons Lua/nativos e inicia verificações de
   atualização (`src/Addons/AddonManager.cpp:1046-1095`).

Consequências (CONFIRMED source):

- **A ativação de módulos por add-on é somente em memória.** `EnableTransient` define a flag e não
  grava `Modules.ini` (`src/Core/Config/Features.cpp:76-82`).
- **Tokens de módulo desconhecidos são ignorados** (`AddonManager.cpp:1035-1040`).
- **Após o congelamento, `IsLoaded` retorna o snapshot congelado** (`Features.cpp:98-107`).
- **Alterar um módulo em runtime exige reinício** para afetar o comportamento carregado.
  `Features::Set` grava a configuração imediatamente; `Features::NeedsRestart` compara o estado
  desejado atual (incluindo supressão do modo streamer) com o estado congelado
  (`Features.cpp:119-145`).
- **O modo streamer suprime 8 módulos no congelamento**: `Music`, `Subtitles`, `Palettes`, `Stages`,
  `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`. Não suprime `Privacy`,
  `NetcodePatches`, `NetplayWindow`, `Training`, `Replays` nem `Graphics`
  (`Features.cpp:15-31`). Isso também se aplica a módulos ativados por add-ons.

## Desativar um add-on não desliga um módulo

`AddonManager::SetEnabled` persiste `[Addons] Off`/`Order` e, quando aplicável, recarrega scripts Lua;
**não** reescreve `Modules.ini` nem limpa flags congeladas. Add-ons que declaram módulos definem a
necessidade de reinício (`src/Addons/AddonManager.cpp:1097-1138`). Se um módulo foi ativado por um
add-on em uma sessão anterior, a próxima sessão depende do valor do módulo em `Modules.ini` e de se
algum add-on habilitado ainda o solicita. Veja D-05.

## Add-ons somente de módulo e de módulo+asset

Um add-on com `Modules = ...` e sem `Entry`/`Native` é válido: ele ativa os módulos antes do
congelamento e contribui com suas pastas de assets (a descoberta de assets é por convenção de
diretório; veja [asset-packs.md](asset-packs.md)). Desativá-lo surte efeito no próximo lançamento.

Exemplo (sintético):

```ini
[Addon]
Id = example-stage-enabler
Name = Example Stage Enabler
Version = 1.0.0
Modules = Stages, ModPacks
```

## Tokens de módulo aceitos em `addon.ini`

- Chaves: `Modules`, `Module`, `EnablesModule` (todas acumuladas)
  (`src/Addons/AddonManifest.cpp:129-130`).
- Os tokens são divididos por espaço, vírgula, `|` ou `;`; tokens vazios são ignorados
  (`AddonManifest.cpp:34-55`).
- A correspondência não diferencia maiúsculas/minúsculas contra as 14 chaves do catálogo
  (`AddonManager.cpp:960-974`).

## Fontes

- `src/Core/Config/FeatureCatalog.cpp:5-20`
- `src/Core/Config/settings.def:28-29,285-299`
- `src/Core/Config/default_ini.h:208-223`
- `src/Core/Config/Features.cpp:15-145`
- `src/Core/Config/ConfigLayout.cpp:17-53,84-98`
- `src/Core/Boot/dllmain.cpp:145-160,400-401,443-448`
- `src/Addons/AddonManager.cpp:960-974,1022-1138`
- `src/ModLoader/LoaderConfig.cpp:43-57,102-115,132-170,172-230`
- `MODDING_GUIDE.md:296-298` (afirmação documental, incompleta)
