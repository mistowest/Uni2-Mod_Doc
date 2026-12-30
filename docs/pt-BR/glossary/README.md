# Glossário

Termos usados na documentação. Cada entrada aponta para a página com a evidência. Os rótulos de
confiança seguem [research-methodology.md](../research/research-methodology.md).

## Termos de evidência e projeto

| Termo | Significado |
|---|---|
| **CONFIRMED** | Verificado diretamente em arquivos do jogo instalado e/ou código-fonte primário, com evidência reproduzível em [evidence-log.md](../research/evidence-log.md). |
| **STRONGLY SUPPORTED** | Sustentado por múltiplas observações independentes ou fontes primárias, mas não verificado exaustivamente em todas as variantes. |
| **EXPERIMENTAL** | Observado em casos limitados ou inferido de evidência parcial; as ferramentas devem rotular resultados experimentais. |
| **UNKNOWN** | Sabe-se que existe (por exemplo, pela extensão), mas layout ou semântica não foram verificados aqui. |
| **UNSUPPORTED** | Alegado em outro lugar, mas sem suporte nas evidências disponíveis; não implementado. |
| **E-XXX** | Uma entrada de experimento em [evidence-log.md](../research/evidence-log.md). |
| **D-XX** | Uma discrepância documentação-versus-fonte em [doc-source-discrepancies.md](../research/doc-source-discrepancies.md). |
| **Q-XX** | Uma questão aberta de pesquisa em [open-questions.md](../research/open-questions.md). |
| **Extração** | Copiar bytes de um arquivo ou decodificar um payload para um arquivo. Não diz nada sobre se o jogo aceita uma versão reconstruída. |
| **Reconstrução** | Produzir um arquivo que o jogo aceita no lugar de um recurso original. Bloqueada; veja [readiness-matrix.md](../reconstruction/readiness-matrix.md). |
| **MCP** | Model Context Protocol; aqui, um servidor JSON-RPC 2.0 stdio local (`uni2-mod-doc mcp serve`) que expõe as funções verificadas do kit de ferramentas como ferramentas e recursos somente leitura. Veja [docs/mcp/README.md](../mcp/README.md). |
| **Ferramenta MCP** | Uma das 15 operações chamáveis (`archive_*`, `pat_*`, `registry_*`, `docs_*`). Treze são somente leitura; `archive_extract_path` e `pat_extract_dds` gravam apenas em caminhos de saída explícitos. |
| **Recurso MCP** | Um documento Markdown somente leitura endereçado por URI: `uni2://docs/<path>` ou `uni2://skills/<path>`. |
| **Stdio JSON-RPC** | Mensagens JSON-RPC 2.0 delimitadas por linhas sobre stdin/stdout; stdout carrega apenas dados do protocolo e diagnósticos vão para stderr. |
| **Agent Skill** | Um diretório `skills/<id>/SKILL.md` com frontmatter `name`/`description` e instruções de fluxo de trabalho carregadas sob demanda por um agente. Instruções, não permissões nem código executável. Cada skill também tem cópias de referência traduzidas `SKILL.pt-BR.md` e `SKILL.es.md` ao lado do `SKILL.md` canônico. Veja [docs/skills/README.md](../skills/README.md). |
| **`opencode.json`** | Configuração do OpenCode no repositório; seu array `skills` registra `./skills` para descoberta de skills. |
| **Espelhos localizados** | Traduções completas de cada página em inglês em `docs/`, armazenadas em `docs/pt-BR/` (português do Brasil) e `docs/es/` (espanhol), além de documentos de política localizados na raiz e cópias de referência das skills. Verificados por `docs check`; o inglês é autoritativo. |
| **`UNI2_GAME_DIR` / `.env.example`** | Variável de ambiente opcional que aponta para o diretório `d/` do jogo, documentada em `.env.example` e ignorada em `.env`. Usada quando `d_dir` é omitido por `archive scan`, `archive extract-path`, o script de exemplo e as ferramentas MCP correspondentes. `.env` nunca é carregado automaticamente. |
| **Verificação em Wine (E-008)** | A suíte de testes do kit de ferramentas/CLI/MCP e as verificações do jogo real executadas com Windows Python 3.13.5 sob Wine 10. Não representa Windows nativo nem testes de runtime do UNI2-IM no jogo. |

## Recursos e formatos do jogo

| Termo | Significado |
|---|---|
| **Diretório `d/`** | A pasta de dados do jogo contendo 27 arquivos de índice e 27 arquivos referenciados (mais 84 arquivos não-índice na instalação de pesquisa). Veja [game-structure/README.md](../game-structure/README.md). |
| **Índice de arquivo** | Arquivo pequeno em `d/` que descreve pastas e entradas dentro de um arquivo: cabeçalho de 64 bytes, registros de pasta de 128 bytes, registros de entrada de 80 ou 64 bytes. Veja [data-archive-index.md](../formats/data-archive-index.md). |
| **Caminho virtual** | Um caminho de arquivo do jogo como `grpdat\System\sys_combo00.pat`, formado por pasta + nome da entrada. O UNI2-IM também o usa para sobrescritas de file-mod. |
| **`PAniDataFile` (`.pat`)** | Contêiner de sprites/telas baseado em tags com padrões, partes e atlas. `PANA` opcional, `PRAS` e tamanhos de referência `PPTE`/`PGTE` são expostos estruturalmente pelo parser da 0.4.0; significados em runtime UNKNOWN. Veja [panidatafile-pat.md](../formats/panidatafile-pat.md). |
| **Padrão** | Lista nomeada de sprites em um `.pat` (`P_ST` + `PANA`), terminada por `P_ED`. |
| **Sprite** | Entrada em um padrão (`PRST`), com referência de parte, posição, zoom, tinta, prioridade, mesclagem e etiquetas de ângulo. |
| **Parte** | Retângulo em um `.pat` (`PPST`) com nome, UV, pivô, tamanho e ID de atlas; terminado por `PPED`. |
| **Atlas** | Bloco de textura em um `.pat` (`PGST`) com nome (`PGNM`) e payload (`PGT2`); terminado por `PGED`. |
| **Fluxo RLE** | Compressão de atlas PAT: byte diferente de zero = literal; `0x00 value count` = repetição de `value`. Veja [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads). |
| **Atlas direto** | Atlas armazenado como payload DDS bruto; detectado quando `packed == surface + 128`. |
| **DDS** | Contêiner de textura: cabeçalho `DDS ` de 128 bytes mais superfície. Atlas PAT: 911/911 cabeçalhos válidos (numérico 21, `DXT5`, `DXT1`); `.dds` soltos (2,809) inspecionados estruturalmente; semântica de `NVT3`/dword 72 **UNKNOWN**. Veja [dds.md](../formats/dds.md). |
| **DXT1 / DXT3 / DXT5** | Formatos de textura com compressão em blocos (8 ou 16 bytes por bloco 4×4). Atlas PAT incluem DXT5 (318) e DXT1 (10); `.dds` soltos incluem DXT1/DXT5/DXT3; `.dds` de palco (735) incluem todos os três. Sem decodificação de pixels. |
| **`.ha6`** | 143 entradas de arquivo compartilhando um prefixo de 49 bytes e ocorrências de tags brutas; gramática/semântica completa **UNKNOWN**. Veja [ha6.md](../formats/ha6.md). |
| **`.pal`** | 114 entradas de arquivo, cada uma com 133,136 B, cabeçalho fixo e 130 blocos; RGB do bloco 0 corresponde ao PLTE dos PNGs de BasePals (apenas correlação). Formato/semântica **UNKNOWN**; distinto dos PNGs de `BasePals` e do formato `.pal` do próprio UNI2-IM. Veja [pal.md](../formats/pal.md). |
| **`fbxex` / `bg.fbx.bin`** | Contêiner de modelo de palco em 29 diretórios de palco; comparado estruturalmente com `bg.fbx.json` em um levantamento externo; conversão/runtime/reconstrução **UNKNOWN**, sem parser no kit. Veja [fbxex-stage-model.md](../formats/fbxex-stage-model.md). |
| **Entradas `.fbx`** | Sete entradas de palco em formato FBX ASCII (`; FBX 6.0`/`7.0`), não Kaydara binário. |
| **`.img`** | 84 entradas de arquivo com cabeçalho de cinco i32 LE `(0,7,2,dword3,dword4)` e payload `20+dword3*dword4*4`; semântica em runtime **UNKNOWN**. |
| **`BasePals`** | Pasta de assets do UNI2-IM com PNGs nomeados `chrNNN[_pS][_vR].png` para personagem/conjunto/revisão. Veja [asset-packs.md](../improvement-mod/asset-packs.md). |
| **`stage-icons.pack`** | Pacote de cards de palco com magic `SICN`, versão 1, stamp/contagem no cabeçalho e diretório de cards. |
| **`PATCHPACK`** | Tipo de asset embutido/`.pack` usado pelo carregador `Patches` do UNI2-IM; formato interno não auditado. |

## Termos do UNI2-IM

| Termo | Significado |
|---|---|
| **UNI2-IM** | UNI2-Improvement-Mod, um mod Windows GPL-3.0 carregado como `dinput8.dll`, fixado aqui no commit v1.1.4 `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. Veja [overview.md](../improvement-mod/overview.md). |
| **`dinput8.dll`** | Proxy DLL central do UNI2-IM carregado pelo jogo; contém hooks, overlay, módulos e host de add-ons. |
| **`UNI2ModLoader.exe`** | Loader/gerenciador autônomo para add-ons, File Mods, módulos, catálogo e inicialização. |
| **`UNI2IMUpdater.exe`** | Atualizador autônomo que verifica um ZIP de release contra `manifest.json`, prepara/substitui executáveis e pode fazer rollback. |
| **File Mod** | Um arquivo que sobrescreve um caminho virtual do jogo via `UNI2-IM\Mods`, pacotes (`UNI2-IM\Packs`, `<game>\mods`) ou camadas geradas. Veja [file-mods.md](../improvement-mod/file-mods.md). |
| **Mod Pack** | Pasta ou ZIP de arquivos de sobrescrita, opcionalmente com `mod.ini` (seção `[mod]`: id, name, requires, conflicts, above, below, …). |
| **Add-on** | Pasta sob `UNI2-IM\Addons\` com `addon.ini`; pode conter Lua, DLL nativa, solicitações de módulos e/ou pastas de assets. Veja [addons.md](../improvement-mod/addons.md). |
| **`addon.ini`** | Manifesto de add-on com chaves `[Addon]` (`Id`, `Name`, `Entry`, `Native`, `Modules`, `Assets`, …). |
| **Módulo** | Um dos 14 toggles de recurso em `FeatureCatalog.cpp` (por exemplo `Stages`, `Training`, `ModPacks`). Veja [modules.md](../improvement-mod/modules.md). |
| **Freeze** | Ponto de inicialização em que o estado ligado/desligado dos módulos (menos a supressão do modo streamer) é fotografado para o processo; `IsLoaded` retorna a fotografia. |
| **Ativação transitória** | `Features::EnableTransient` em memória chamado para tokens de módulo de add-on antes do freeze; nunca grava `Modules.ini`. |
| **Modo streamer** | Configuração que suprime 8 dos 14 módulos no freeze (`Music`, `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`). |
| **`uni2`** | Tabela global Lua 5.4 que expõe a API de add-ons (funções raiz e subtabelas). Veja [lua-api.md](../improvement-mod/lua-api.md). |
| **API de add-on nativa v7** | ABI C em `src/Addons/AddonApi.h`: `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit`/`UNI2_AddonShutdown`, struct de host com 66 campos. Veja [native-api.md](../improvement-mod/native-api.md). |
| **`Uni2AddonHost`** | Struct de callbacks do host passado ao init de add-ons nativos; versão de API 7 no commit fixado. |
| **`repo.txt`** | Lista opcional de repositórios/links diretos de add-ons para verificações de atualização no jogo e sincronização do loader. |
| **`addons/catalog.json`** | Entrada de empacotamento upstream lida apenas por `tools/package_addons.ps1`; não é o catálogo da loja ao vivo (D-07). |
| **`addons-manifest.json`** | Esquema de catálogo de assets de release oficial v2 emitido por `package_addons.ps1` e lido pelo loader/loja/atualizador no jogo. |
| **`addon-manifest.json`** | Manifesto de release do GitHub por add-on (fallback `manifest.json`) descrevendo o asset de release e o SHA-256. |
| **`manifest.json` central** | Manifesto de release de esquema v1 lido por `UNI2IMUpdater.exe` para verificar o SHA-256 do ZIP central. |
| **Pacote de assets oficial** | `UNI2-IM-Assets-<version>.zip` contendo `BasePals`, `Patches`, `StageIcons` e exemplos de shaders. |
| **Assets preparados (staged)** | Assets de atualização central deixados em `UNI2-IM\Updater\stage\UNI2-IM\Assets`; instalados na próxima inicialização somente se a DLL preparada coincidir com o tamanho e a última gravação da DLL instalada. |
| **`.addon-source.json`** | Metadados de add-on instalado (`url`, `tag`, `version`, `sha256`, `source`, `id`) usados pela loja/atualizador. |
| **URL GitHub confiável** | URL HTTPS em `github.com`/`api.github.com` ou um host `*.githubusercontent.com` (allowlist mais restrita para assets de release), sem userinfo `@`. |
