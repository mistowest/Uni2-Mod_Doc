# Fontes

Esta página lista as fontes usadas até a versão 0.4.0 e como cada uma é tratada. Para a evidência
extraída delas, veja [evidence-log.md](evidence-log.md).

## 1. UNI2-Improvement-Mod (alvo de integração primário)

- **Repositório:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Commit fixado:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27)
- **Versão no commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licença:** GPL-3.0. Este repositório é MIT e não contém código do UNI2-IM. O UNI2-IM é lido
  para comportamento e citado por caminho e linha.
- **Como é tratado:** o código-fonte é evidência primária do comportamento do UNI2-IM
  (**CONFIRMED (source)**); sua documentação é uma afirmação a verificar.

Principais arquivos-fonte referenciados nestes docs:

| Área | Arquivos |
|---|---|
| Arquivos de dados | `src/Game/Files/GameArchive.cpp`, `GameArchive.h` |
| Leitura de PAT | `src/Screens/PatReader.cpp` |
| Cabeçalhos/decodificação DDS | `src/Core/Formats/DdsImage.cpp` |
| Customização, `.cg` e varredura `.ha6` | `src/Game/Customize/CgImage.cpp`, `BasePals.cpp`, `PngPalette.cpp`, `src/Palette/PaletteFile.cpp` (formato `.pal` próprio do UNI2-IM, não o formato do jogo) |
| Modelos de palco e `.img` | `src/Game/Stages/FbxToFbxEx.cpp`, `FbxExReader.cpp`, `FbxExWriter.cpp`, `FbxExWriter.h`, `StageArchive.cpp`, `StageMbtlIndex.inc` |
| Listas de áudio e pacotes de som | `src/Game/Audio/SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp`, `src/Game/Files/ModFiles.cpp` |
| Replays | `src/Game/Replays/ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` |
| Manifestos e carregamento de add-ons | `src/Addons/AddonManifest.{h,cpp}`, `AddonPaths.cpp`, `AddonManager.cpp`, `AddonApi.h`, `AddonCatalog.h` |
| Bindings Lua | `src/Addons/LuaBindingsCore.cpp`, `LuaBindingsMedia.cpp`, `LuaBindingsUi.cpp`, `LuaBindingsRml.cpp`, `LuaBindingsSocket.cpp`, `LuaBindingsMissions.cpp`, `LuaBindingsTraining.cpp`, `LuaHost.cpp` |
| Módulos de recursos e configuração | `src/Core/Config/FeatureCatalog.cpp`, `Features.cpp`, `settings.def`, `default_ini.h`, `ConfigLayout.cpp`, `ConfigBoot.cpp`, `ConfigFiles.cpp`, `Settings.cpp`, `src/Core/Boot/dllmain.cpp` |
| File mods | `src/Game/Files/ModManifest.cpp`, `ModPacks.cpp`, `ModFiles.cpp` |
| Assets | `src/Game/Customize/BasePals.cpp`, `src/Game/Patches/BundledPack.cpp`, `src/Game/Stages/StageIcons.cpp`, `src/D3D9/Post/BundledShaders.cpp`, `ShaderPack.cpp`, `src/Core/utils.cpp` |
| Distribuição e atualizações | `src/Addons/AddonUpdateCheck.cpp`, `src/ModLoader/AddonCatalog.cpp`, `AddonStore.cpp`, `AddonReleaseFetch.h`, `src/Core/Boot/StagedAssets.cpp`, `src/Web/ReleasePackage.cpp`, `src/Updater/Standalone.cpp`, `tools/package_addons.ps1`, `tools/package.ps1`, `addons/catalog.json` |
| Documentação auditada | `README.md`, `MODDING_GUIDE.md`, `wiki/Replacing-game-files.md`, `wiki/Stages.md`, `wiki/Stage-models.md`, `wiki/Palettes.md`, `wiki/Voices-and-sound.md`, `wiki/Patches.md`, `wiki/Portraits.md`, `wiki/Installing.md`, `wiki/The-ini-file.md` |

Afirmações da documentação do UNI2-IM usadas nestes docs (sempre rotuladas como afirmações de
documentação, salvo quando verificadas de forma independente):

- `wiki/Replacing-game-files.md` — substituição virtual de arquivos, tempo de carregamento, ordem de
  mods, tratamento de listas de palcos e músicas.
- `wiki/Stage-models.md` — arquivos da pasta de palco, descrição do contêiner `fbxex`, formatos
  DDS, arquivos `.img`.
- `wiki/Stages.md` — palcos ocultos, `BgList.txt`, pastas de palco e blocos `[bgNNN]` de `mod.ini`.
- `wiki/Palettes.md` — arquivos `.pal` e "Hantei-kun" como ferramenta que os escreve.
- `wiki/Voices-and-sound.md` — substituição de voz/som, requisito de Ogg Vorbis, pacotes
  `UNI2-IM\Sounds`.
- `wiki/Patches.md` — patches de equilíbrio sob `UNI2-IM\Patches`.
- `wiki/Portraits.md` — pacote de retratos de inbirth.wiki.gg e arquivos de tela pintados.
- `README.md` — instalação/desinstalação, lista de privacidade/rede, afirmação de atestação do
  GitHub.

## 2. Jogo instalado (somente leitura)

- **Plataforma:** app Steam `2076010` (UNDER NIGHT IN-BIRTH II Sys:Celes), biblioteca Steam do Linux.
- **Manifesto:** `appmanifest_2076010.acf` — `buildid 26038165`, `StateFlags 4`,
  `SizeOnDisk 16,468,879,529`.
- **Executável:** `uni2.exe` — 6.921.216 bytes, SHA-256
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`, PE machine `0x14c` (x86),
  TimeDateStamp `0x6ad1f4af`, SizeOfImage `0x44e5000`. Esses valores de carimbo e tamanho da imagem
  coincidem com as constantes de versão suportadas do UNI2-IM (`src/Core/info.h:17-19`,
  "Ver.0.10.0").
- **Diretório de dados `d/`:** 111 arquivos, 16.262.962.472 bytes; 27 arquivos de índice válidos
  referenciando 27 arquivos. Veja [evidence-log.md](evidence-log.md) E-002/E-003 e
  [data-archive-index.md](../formats/data-archive-index.md).
- **Como é tratado:** evidência primária para fatos do jogo. Apenas hashes, contagens e metadados
  são registrados aqui; nenhum arquivo do jogo ou asset extraído é commitado.

## 3. Este projeto

- `uni2-mod-doc` 0.2.0/0.3.0/0.4.0, commits registrados no histórico do repositório.
- Fixtures sintéticas em `tests/fixtures.py` (construídas a partir de layouts documentados, não de
  dados do jogo).
- Saídas de verificação com arquivos reais mantidas fora do repositório em `/tmp/opencode/verify` na
  máquina de pesquisa; hashes registrados em [evidence-log.md](evidence-log.md).
- Scripts de levantamento somente leitura e resultados JSON agregados da 0.4.0 em
  `/home/mrwest/uni2-research/` (externos ao repositório); apenas contagens agregadas e hashes são
  registrados no registro de evidências.
- `uni2.exe` foi varrido como bytes brutos em busca de tokens de tag ASCII/UTF-16LE (E-020). Isso é
  apenas evidência de string no binário: nenhuma desmontagem ou descompilação foi realizada, e a
  presença do token não prova uso em runtime.

## 4. Convenções de protocolo e agentes (0.2.0)

Estas fontes definem apenas convenções de interoperabilidade; não são evidência sobre o jogo nem
sobre o UNI2-IM.

- **Model Context Protocol (MCP):** o transporte stdio e as formas JSON-RPC 2.0 de
  handshake/ferramenta/recurso implementadas em `src/uni2_mod_doc/mcp.py`, usando as revisões de
  protocolo `2024-11-05`, `2025-03-26` e `2025-06-18` (handshake clássico `initialize`; sem
  `server/discover` de 2026-07-28). O servidor é implementado sem SDK MCP e testado sobre stdio de
  subprocesso.
- **Documentação do OpenCode V2:** <https://opencode.ai/docs/skills> e
  <https://opencode.ai/docs/mcp-servers>, consultadas para convenções de diretório de skill/`SKILL.md`,
  o array de configuração `skills` e configuração de servidor MCP local (`mcp.servers`,
  `type: "local"`, `protocol: "legacy"` opcional). Essas convenções não são evidência de jogo e o
  comportamento em runtime de clientes de agente específicos não é testado aqui.

## 5. Pistas da comunidade (não usadas como evidência)

Estes são ponteiros para verificação futura. Nenhum de seus códigos, dados ou assets foi importado, e
suas licenças não foram confirmadas.

| Pista | Referenciada por | Status |
|---|---|---|
| **Hantei-kun** (ferramenta de paleta da comunidade) | O `wiki/Palettes.md` do UNI2-IM diz que `.pal` é "the one Hantei-kun writes". | Não inspecionado. Observações estruturais de `.pal` estão registradas (E-014), mas o formato permanece **UNKNOWN**. |
| **inbirth.wiki.gg** galeria | `wiki/Portraits.md` do UNI2-IM como origem de um pacote de retratos. | Não inspecionado; contém arte do jogo. Não é fonte de formato técnico. |
| **Fatih120/undernightinbirth** | Projeto comunitário de pesquisa/ferramentas do UNI2 notado no escopo inicial. | Não inspecionado; licença não confirmada; não usado para nenhuma afirmação. |
| **Zanaylo/Hantei-kun** | Nome de repositório comunitário associado à ferramenta de paleta. | Não inspecionado; licença não confirmada. |

Se alguma fonte comunitária for usada mais tarde, sua licença deverá ser confirmada e compatível, e
suas afirmações deverão ser verificadas contra arquivos do jogo antes de receber um rótulo
CONFIRMED.

## 6. Fontes explicitamente não usadas

- Descompilação ou desmontagem de `uni2.exe`: não realizada nesta versão. Os metadados PE foram
  lidos apenas para comparar com as constantes de versão do UNI2-IM.
- Inspeção de memória em runtime, injeção de DLL ou execução do jogo: não realizadas.
- Mods ou pacotes de assets de terceiros: não baixados nem examinados.
- Wikis não oficiais além de pistas: não usadas.
