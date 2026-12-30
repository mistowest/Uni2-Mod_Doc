# Visão geral do UNI2-Improvement-Mod

O **UNI2-Improvement-Mod (UNI2-IM)** é um mod para Windows de UNDER NIGHT IN-BIRTH II Sys:Celes que
carrega como `dinput8.dll` ao lado de `uni2.exe`, intercepta APIs de arquivo para servir arquivos
substituídos, adiciona um overlay no jogo e fornece um sistema de módulos/add-ons. É o alvo de
integração em runtime do Uni2-Mod_Doc.

- **Upstream:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Commit fixado para esta documentação:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
  (2026-12-27)
- **Versão nesse commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licença:** GPL-3.0. Este repositório é MIT; o UNI2-IM é citado e reimplementado de forma
  independente onde o comportamento se sobrepõe, nunca copiado.
- **Jogo suportado nesse commit:** "Ver.0.10.0", stamp `0x6ad1f4af`, tamanho de imagem `0x44e5000`
  (`src/Core/info.h:17-19`). O `uni2.exe` da instalação de pesquisa coincide com esses valores (veja
  [evidence-log.md](../research/evidence-log.md) E-002).

Salvo indicação contrária, as afirmações nas páginas do UNI2-IM são **CONFIRMED (source)**: vêm da
leitura do C++/PowerShell/JSON no commit fixado. Elas descrevem o que o código faz, não um teste de
runtime no Windows. O próprio guia e a wiki do UNI2-IM são tratados como afirmações documentais e
auditados em [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Componentes

`tools/package.ps1:65-118` compila e empacota três executáveis no ZIP da release:

| Arquivo | Papel |
|---|---|
| `dinput8.dll` | O mod central carregado pelo jogo (proxy de DLL). Contém hooks, overlay, módulos, host de add-ons Lua/nativos e tratamento de assets. |
| `UNI2ModLoader.exe` | Loader/gerenciador autônomo: add-ons, File Mods, alternância de módulos, catálogo/atualização, inicialização do jogo (`src/ModLoader/`). |
| `UNI2IMUpdater.exe` | Atualizador autônomo que baixa uma release, verifica seu SHA-256 contra o `manifest.json` da release, prepara e substitui os executáveis, e pode fazer rollback (`src/Updater/`). |

O ZIP da release também carrega `manifest.json` (versão de esquema 1: `version`, `tag`, `channel`,
`os`, `arch`, `assetName`, `sha256`, nomes de entrada e `variants`). Asset packs (BasePals, Patches,
StageIcons, exemplos de shaders) são empacotados separadamente por `tools/package_addons.ps1` em
`UNI2-IM-Assets-<version>.zip` com um catálogo `addons-manifest.json` (veja
[asset-packs.md](asset-packs.md) e [distribution-and-updates.md](distribution-and-updates.md)).

## Como se encaixa no jogo

```text
uni2.exe
  └─ loads dinput8.dll (proxy DLL in the game folder)
       ├─ hooks kernel32 file APIs (CreateFileA/W, GetFileAttributesA/W)
       │    └─ ModFiles: virtual file index → serves replacement files from disk
       ├─ GameArchive reader: reads d/ index files and referenced archives
       ├─ Feature modules (14): frozen once at startup
       ├─ Overlay (F1): ImGui/RmlUi UI
       ├─ Addons: Lua 5.4 scripts and native x86 DLLs under UNI2-IM\Addons
       └─ Assets: BasePals, Patches, StageIcons, Shaders under UNI2-IM\Assets
```

Âncoras principais no código-fonte:

- Hooks de arquivo instalados em `src/Game/Files/ModFiles.cpp:651-657`; raiz de Mods do usuário é
  `UNI2-IM\Mods` (`:615`), raiz de packs `UNI2-IM\Packs` (`src/Game/Files/ModPacks.cpp:26,1039`),
  raiz de mods do jogo `<game>\mods` (`ModPacks.cpp:259-267`), cache de zip
  `UNI2-IM\Generated\ZipMods` (`ModPacks.cpp:292`).
- Leitor de arquivos em `src/Game/Files/GameArchive.cpp` (documentado em
  [data-archive-index.md](../formats/data-archive-index.md)).
- Catálogo de módulos `src/Core/Config/FeatureCatalog.cpp:5-20`; congelamento em
  `src/Core/Config/Features.cpp:60-74`; ativação de módulos por add-ons antes do congelamento em
  `src/Addons/AddonManager.cpp:1022-1044`.
- Tabela do host de add-ons `src/Addons/AddonManager.cpp:778-...`; carga nativa `:976-1013`.
- Configuração dividida entre `UNI2-IM\Config\*.ini` e `UNI2-IM\Data\*.ini`
  (`src/Core/Config/ConfigLayout.cpp:17-53`).

## O que o UNI2-IM não é

- Não faz parte do jogo; remover `dinput8.dll` e os dois executáveis remove o mod (embora as pastas de
  estado `UNI2-IM\` permaneçam, a menos que sejam apagadas). Veja D-08 em
  [doc-source-discrepancies.md](../research/doc-source-discrepancies.md) para a inconsistência de
  "dois arquivos" no guia.
- Não é código aberto sob licença permissiva; é GPL-3.0. Não copie seu código para projetos MIT.
- Não é um conversor de formato. Ele substitui arquivos e expõe APIs em runtime; a conversão é feita
  por ferramentas externas ou não é feita.

## Mapa da documentação

| Página | Conteúdo |
|---|---|
| [File mods](file-mods.md) | Raízes de substituição, ordem de camadas, `mod.ini`, pastas e ZIPs. |
| [Add-ons](addons.md) | Layout de pastas, `addon.ini`, descoberta, ativação/desativação e comportamento de recarga. |
| [API Lua](lua-api.md) | Global `uni2`, funções raiz e subtabelas verificados na fonte. |
| [API nativa](native-api.md) | Versão 7 da API, exports, struct do host e fluxo de carga. |
| [Módulos](modules.md) | Os 14 módulos de recursos, padrões, ativação e congelamento. |
| [Asset packs](asset-packs.md) | BasePals, Patches, StageIcons, Shaders: layout e precedência. |
| [Distribuição e atualizações](distribution-and-updates.md) | Tipos de manifesto, catálogos, checksums, loader e atualizador. |

## Fronteira de integração deste repositório

O kit, o servidor MCP e as skills da 0.3.0 **não** carregam, aplicam patch, interceptam nem
configuram o UNI2-IM. Eles leem apenas arquivos do jogo, arquivos `.pat` e a documentação deste
repositório. A documentação do UNI2-IM aqui existe para que futuras ferramentas e add-ons possam
mirar o comportamento real (caminhos virtuais, manifestos, módulos, APIs) sem repetir a auditoria.

Quando uma futura ferramenta quiser produzir um arquivo que o UNI2-IM servirá, os fatos relevantes
são:

1. o caminho virtual que o jogo abre (por exemplo `grpdat\Announce\round_d00.pat`);
2. onde o UNI2-IM procura substituições (Mods do usuário, packs, add-ons) e em que ordem;
3. o que o formato alvo deve conter para o jogo aceitá-lo — o que, para a maioria dos formatos, ainda
   é **UNKNOWN** e é acompanhado em
   [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).
