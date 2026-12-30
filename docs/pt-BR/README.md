# Documentação do Uni2-Mod_Doc

**Idiomas:** [English](../README.md) · Português (Brasil) (esta página) · [Español](../es/README.md)

Este diretório é a base de conhecimento para a pesquisa de modding de UNDER NIGHT IN-BIRTH II
Sys:Celes. Ele acompanha o kit somente leitura `uni2-mod-doc`, o servidor MCP local e as Agent
Skills, além do registro de formatos de recurso em
[`schemas/resource-formats/`](../../schemas/resource-formats/registry.json).
Cada página em inglês neste diretório tem um espelho em português do Brasil em
[`pt-BR/`](../pt-BR/README.md) e um espelho em espanhol em [`es/`](../es/README.md); a tabela
abaixo lista os originais em inglês, e cada índice localizado lista suas próprias páginas.

**Novo por aqui?** Leia [Introdução → Visão do projeto](introduction/project-vision.md), depois
[Status da pesquisa](research/research-status.md) para saber o que realmente se sabe, e
[Prontidão para reconstrução](reconstruction/readiness-matrix.md) antes de assumir que algum
formato pode ser reconstruído.

## Como ler uma página

- Toda afirmação técnica traz um rótulo de confiança: **CONFIRMED**, **STRONGLY SUPPORTED**,
  **EXPERIMENTAL**, **UNKNOWN** ou **UNSUPPORTED**. As definições estão em
  [research-methodology.md](research/research-methodology.md).
- As fontes são separadas em **jogo**, **UNI2-IM**, **comunidade** e **este projeto**.
- As citações do código-fonte do UNI2-IM usam caminhos relativos ao repositório dele no commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (versão 1.1.4), por exemplo
  `src/Game/Files/GameArchive.cpp:13`. A documentação do próprio UNI2-IM (`MODDING_GUIDE.md`,
  `wiki/`) é tratada como uma *afirmação*, não como prova; divergências em relação ao código-fonte
  são registradas em [doc-source-discrepancies.md](research/doc-source-discrepancies.md).
- Os fatos do jogo citam os experimentos em [evidence-log.md](research/evidence-log.md), que
  registram hashes, contagens e comandos. Os arquivos do jogo em si nunca são versionados.
- "A extração funciona" nunca significa "a reconstrução funciona". Veja
  [reconstruction/README.md](reconstruction/README.md).
- A página em inglês é a autoritativa; se uma tradução estiver atrasada ou divergir, siga o
  original em inglês e atualize os dois espelhos (`docs check` exige que os espelhos existam e que
  os links resolvam).

## Mapa da documentação

### Introdução

| Página | O que cobre |
|---|---|
| [Visão do projeto](introduction/project-vision.md) | Por que este projeto existe, princípios, público, escopo e não objetivos. |
| [Arquitetura do projeto](introduction/project-architecture.md) | Como docs, kit de ferramentas, registro, testes, CI e a fronteira de integração com o UNI2-IM se encaixam. |

### Pesquisa

| Página | O que cobre |
|---|---|
| [Metodologia de pesquisa](research/research-methodology.md) | Rótulos de confiança, protocolo de evidências, regras somente leitura, limitações. |
| [Status da pesquisa](research/research-status.md) | Estado verificado atual por área e o que permanece desconhecido. |
| [Fontes](research/sources.md) | Fontes fixadas em commit, metadados da instalação do jogo, pistas da comunidade. |
| [Registro de evidências](research/evidence-log.md) | Experimentos datados com hashes, contagens e comandos de reprodução. |
| [Discrepâncias entre documentação e código-fonte](research/doc-source-discrepancies.md) | Onde o guia/wiki do UNI2-IM discorda do código-fonte. |
| [Questões abertas](research/open-questions.md) | O backlog de pesquisa, com por que cada questão importa e como testá-la. |

### Integração com o UNI2-IM

| Página | O que cobre |
|---|---|
| [Visão geral](improvement-mod/overview.md) | O que é o UNI2-IM, como carrega, sua licença e a fronteira de integração. |
| [File mods](improvement-mod/file-mods.md) | Sobrescritas virtuais de arquivos, precedência de camadas, `mod.ini`, pacotes e zips. |
| [Add-ons](improvement-mod/addons.md) | Pastas de add-ons, `addon.ini`, descoberta, ativação e semântica de recarga. |
| [API Lua](improvement-mod/lua-api.md) | Tabela global `uni2` verificada no código-fonte, subtabelas e discrepâncias com o guia. |
| [API nativa](improvement-mod/native-api.md) | `UNI2_ADDON_API_VERSION 7`, struct de host, exports, fluxo de carregamento. |
| [Módulos](improvement-mod/modules.md) | Os 14 módulos de recursos, padrões, ativação e comportamento de congelamento. |
| [Pacotes de assets](improvement-mod/asset-packs.md) | Layout e precedência de `BasePals`, `Patches`, `StageIcons`, `Shaders`. |
| [Distribuição e atualizações](improvement-mod/distribution-and-updates.md) | Manifestos, catálogos, regras de checksum, fluxo do loader e do atualizador. |

### Formatos

| Página | Status | O que cobre |
|---|---|---|
| [Índice de formatos](formats/README.md) | — | Visão geral do registro e como adicionar um formato. |
| [Índice de arquivo de dados](formats/data-archive-index.md) | CONFIRMED | Layout do índice de `d/`, regras de busca, validação, extração. |
| [PAniDataFile (.pat)](formats/panidatafile-pat.md) | CONFIRMED (subconjunto) | Assinatura, padrões, sprites, partes, atlas, RLE, DDS, limites. |
| [Saída DDS](formats/dds.md) | CONFIRMED | Layout do cabeçalho produzido pelos atlas de PAT, censo de atlas PAT (911/911 válidos) e levantamento estrutural de DDS soltos (2,809), limites. |
| [HA6](formats/ha6.md) | UNKNOWN | Apenas observações estruturais (prefixo compartilhado, ocorrências de tags brutas); sem gramática ou ferramentas. |
| [Paleta (.pal)](formats/pal.md) | UNKNOWN | Apenas observações de tamanho/cabeçalho/bloco fixos e correlação com BasePals; sem parser ou ferramentas. |
| [Modelo de palco fbxex](formats/fbxex-stage-model.md) | UNKNOWN | Comparação estrutural de 29 arquivos/JSON e observações de `.img`; conversão/reconstrução não verificadas, sem ferramentas. |

### MCP e Skills

| Página | O que cobre |
|---|---|
| [Servidor MCP](mcp/README.md) | Servidor stdio local, suporte a protocolo, 15 ferramentas, recursos, configuração de cliente, limites e segurança. |
| [Skills](skills/README.md) | As quatro Agent Skills, descoberta/instalação, uso com MCP e regras de autoria. |

### Estrutura do jogo, extração e domínios

| Página | O que cobre |
|---|---|
| [Estrutura do jogo](game-structure/README.md) | Layout da instalação, inventário de `d/`, executáveis, metadados de build, correlações de campos de índice. |
| [Extração](extraction/README.md) | Fluxo seguro de extração, conveniência de `UNI2_GAME_DIR`, higiene de saída, regras legais e de assets. |
| [Sprites](sprites/README.md) | Modelo de sprite/parte/atlas de PAT até onde foi verificado; limites. |
| [Paletas](palettes/README.md) | Recursos de paleta do UNI2-IM versus layout binário não verificado de `.pal`. |
| [Animação](animation/README.md) | Padrões e campos de sprite; o que "animação" é e o que não está verificado. |
| [Áudio](audio/README.md) | Entradas de áudio nos arquivos, pacotes de som do UNI2-IM e alegações de substituição. |
| [Personagens](characters/README.md) | Pastas indexadas por personagem, pistas sobre `.ha6`, lacunas. |
| [Palcos](stages/README.md) | Entradas de palco, `BgList`, modelos/texturas, alegações sobre manipulação de palcos no UNI2-IM. |
| [Visão geral da reconstrução](reconstruction/README.md) | O que a reconstrução exigiria e por que está bloqueada. |
| [Matriz de prontidão](reconstruction/readiness-matrix.md) | Estado por formato de leitura/validação/extração/escrita/reconstrução. |
| [Desenvolvimento de add-ons](addon-development/README.md) | Notas práticas e baseadas no código-fonte para autores de add-ons (com ressalvas). |
| [Solução de problemas](troubleshooting/README.md) | Problemas comuns de ferramentas e fluxos de trabalho. |
| [Glossário](glossary/README.md) | Termos usados na documentação. |

## Verificações da documentação

`uni2-mod-doc docs check --root .` verifica se os arquivos e seções obrigatórios existem e não
estão vazios, se as skills têm IDs, frontmatter, instruções e cópias de referência traduzidas
válidos, se toda página em inglês em `docs/` tem espelhos não vazios em pt-BR e espanhol (e se não
existem traduções órfãs), se os documentos de política localizados na raiz existem, se os links
Markdown relativos resolvem, se o registro e os metadados por formato são consistentes e se nenhum
arquivo com extensão de asset do jogo ou binária foi commitado. Ele roda no CI e na suíte de
testes.

## Contribuindo com a documentação

Veja [CONTRIBUTING.md](../../CONTRIBUTING.pt-BR.md) ([English](../../CONTRIBUTING.md) ·
[es](../../CONTRIBUTING.es.md)). Em resumo: cite uma fonte com número de linha ou uma entrada do
registro de evidências, atribua um rótulo de confiança, declare os limites e nunca cole assets do
jogo ou grandes volumes de dados extraídos. O inglês é o idioma canônico da documentação; toda
página em inglês deve manter seus espelhos em português do Brasil (`docs/pt-BR/`) e espanhol
(`docs/es/`) sincronizados, assim como os documentos de política localizados na raiz e as
traduções de referência das skills.
