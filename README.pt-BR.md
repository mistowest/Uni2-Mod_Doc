# Uni2-Mod_Doc

Base de conhecimento técnico baseada em evidências e ferramentas de pesquisa **somente leitura**
para modding de **UNDER NIGHT IN-BIRTH II Sys:Celes** (UNI2), construída a partir do comportamento
real do [UNI2-Improvement-Mod](https://github.com/Zanaylo/UNI2-Improvement-Mod) (UNI2-IM).

**Idiomas:** [English](README.md) · Português (Brasil) (este arquivo) · [Español](README.es.md) ·
**Documentação completa:** [Português (Brasil)](docs/pt-BR/README.md) · [Español](docs/es/README.md)

> **Status: versão 0.4.0.** Uma passagem completa de verificação/documentação somente leitura: todas
> as 591 entradas `.pat` instaladas analisadas com zero problemas; levantamentos agregados de DDS
> soltos, `.cg`, `.img`, `.ha6`, `.pal`/`BasePals`, áudio, entradas de texto/lista, modelos de palco
> fbxex, agregados de replay e tokens de `uni2.exe`; verificações cruzadas de fontes; extensões do
> analisador de PAT para tamanhos de referência opcionais `PANA`, `PRAS` e `PPTE`/`PGTE`; e
> configuração opcional de `UNI2_GAME_DIR` via `.env.example`. A documentação completa continua
> disponível em inglês, português do Brasil e espanhol, e o **servidor MCP** local via stdio e as
> quatro **Agent Skills** expõem apenas as capacidades verificadas e somente leitura abaixo. Ainda
> **não há** escritor, patcher, repacker, conversor de modelos, compilador de animação nem
> distribuição de assets do jogo. Veja [ROADMAP.pt-BR.md](ROADMAP.pt-BR.md) e
> [docs/pt-BR/research/research-status.md](docs/pt-BR/research/research-status.md).

## O que é este projeto

- Uma **base de documentação primeiro**, na qual cada afirmação técnica tem um rótulo de confiança
  explícito e uma fonte rastreável (caminho e linha no código-fonte, ou experimento registrado).
- Um **kit Python somente leitura** (`uni2-mod-doc`, apenas biblioteca padrão) que valida índices
  de arquivo de `d/`, lista e extrai entradas individuais, inspeciona estruturalmente arquivos
  `PAniDataFile` (`.pat`), decodifica os streams RLE dos atlas, extrai payloads DDS de atlas e
  verifica o registro e a documentação deste repositório.
- Um **registro de formatos de recurso** (`schemas/resource-formats/`) que separa o que está
  confirmado daquilo que apenas se sabe existir.
- Um **servidor MCP (Model Context Protocol) local** (`uni2-mod-doc mcp serve`) e quatro
  **Agent Skills** em `skills/` para pesquisa de arquivos, inspeção de PAT, referência de add-ons do
  UNI2-IM e contribuição com este repositório. Eles envolvem as mesmas operações somente leitura já
  testadas; não adicionam formatos novos nem capacidades de reconstrução.
- **Traduções completas da documentação:** cada página em `docs/` tem espelho em português do Brasil
  em [`docs/pt-BR/`](docs/pt-BR/README.md) e em espanhol em [`docs/es/`](docs/es/README.md);
  `CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG` e os textos de referência das skills também são
  traduzidos.
- **Configuração de ambiente opcional:** [`.env.example`](.env.example) documenta `UNI2_GAME_DIR`
  para o diretório `d/` do jogo; `.env` é ignorado pelo git e nunca carregado automaticamente. CLI
  `archive scan`/`archive extract-path`, o script de exemplo e MCP
  `archive_scan`/`archive_extract_path` omitem `d_dir` quando ele está definido (caminhos explícitos
  ainda prevalecem).

## O que este projeto ainda não é

- **Não** é um mod loader nem substitui o UNI2-IM. O UNI2-IM é o alvo de integração em runtime e é
  licenciado em GPL-3.0; este repositório é um projeto MIT independente e não contém código do UNI2-IM.
- **Não** afirma que extração implica reconstrução. Extrair um DDS de um `.pat` ou um arquivo de um
  arquivo `d/` não diz nada sobre o jogo aceitar uma versão modificada ou reconstruída em runtime.
- **Não** distribui assets do jogo, conteúdo descriptografado, texturas extraídas, áudio ou modelos
  convertidos. Toda saída de verificação fica fora do controle de versão.
- **Não** documenta formatos não verificados. `.ha6`, `.pal` e o contêiner de modelos de palco
  `fbxex` estão registrados como `unknown` com apenas observações estruturais e sem ferramentas; veja
  [docs/pt-BR/formats/README.md](docs/pt-BR/formats/README.md).

## Verificado em resumo

Tudo nesta tabela é sustentado por evidência registrada em
[docs/pt-BR/research/evidence-log.md](docs/pt-BR/research/evidence-log.md) ou no código-fonte do
UNI2-IM no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM versão 1.1.4).

| Área | Constatação | Confiança |
|---|---|---|
| Índices de arquivo de `d/` | Cabeçalho de 64 bytes + pastas de 128 bytes + entradas de 80 ou 64 bytes; equação exata de tamanho; jogo instalado: 27 índices, 1.126 pastas, 20.188 entradas, todos os registros de 80 bytes; correlações de campos cabeçalho/pasta 27/27 e 1.126/1.126 | CONFIRMED |
| `PAniDataFile` (`.pat`) | Contêiner baseado em tags com padrões `P_ST`/`PANA`, partes `PPST` e atlas `PGST`/`PGT2`; **591/591** arquivos instalados analisam com 0 problemas; `PANA` opcional (12 padrões), `PRAS` e tamanhos de referência `PPTE`/`PGTE` expostos estruturalmente | CONFIRMED (subconjunto estrutural) |
| RLE dos atlas PAT | Byte diferente de zero = literal; `0x00 value count` = repetição; **431/431** atlas RLE instalados decodificam exatamente para o tamanho declarado | CONFIRMED |
| Payloads DDS dos atlas | Cabeçalho `DDS ` de 128 bytes + superfície; 911/911 atlas PAT válidos (480 diretos, 431 RLE); formatos: numérico 21 (583), DXT5 (318), DXT1 (10) | CONFIRMED |
| Entradas `.dds` soltas | 2.809 arquivos levantados estruturalmente: ARGB32/DXT5/DXT1/DXT3; payload corresponde à base ou à cadeia de mips 2.809/2.809; 15 arquivos com mipmaps são apenas assets de UI/sistema/idioma; semântica de `NVT3`/dword 72 desconhecida | CONFIRMED (estrutura de cabeçalho/payload) |
| Outros levantamentos 0.4.0 | 112 `.cg` (`BMP Cutter3`), 84 `.img` (cabeçalho de cinco i32), 143 `.ha6` (prefixo compartilhado de 49 bytes + tags brutas), 114 `.pal` (133.136 B; correlação PLTE de BasePals), 11.907 `.wav` (RIFF PCM 48 kHz/16 bits), 29 diretórios de palco com concordância estrutural fbxex/JSON, 918 agregados de wrapper de replay | CONFIRMED (observações estruturais) / UNKNOWN em runtime |
| API nativa de add-ons do UNI2-IM | `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit` / `UNI2_AddonShutdown`; o `MODDING_GUIDE.md` ainda diz v2 | CONFIRMED (fonte) |
| Módulos de recursos do UNI2-IM | 14 entradas em `FeatureCatalog.cpp` | CONFIRMED (fonte) |
| API Lua do UNI2-IM | Tabela global `uni2` com funções raiz e subtabelas; o `MODDING_GUIDE.md` omite ou descreve errado algumas entradas | CONFIRMED (fonte) |
| Manifestos do UNI2-IM | Chaves e regras de validação de `addon.ini` (`[Addon]`) e `mod.ini` (`[mod]`) | CONFIRMED (fonte) |
| `.ha6`, `.pal`, `fbxex` | Existem no jogo; apenas observações estruturais (prefixo/tags compartilhados, blocos fixos/correlação PLTE, correspondência binário-vs-JSON de fbxex); sem gramática/ferramentas e runtime/reconstrução não verificados | UNKNOWN |

Verificação do kit: a suíte de 38 testes (35 testes sintéticos/de repositório incluindo verificações
de tradução e de fallback de ambiente da CLI/MCP, mais três testes opcionais de jogo real contra o
`d/` instalado), as verificações da CLI, o script de exemplo e um teste de fumaça MCP stdio passam
no Linux (a suíte, a CLI, o exemplo e as verificações MCP da 0.3.0 também passaram no Python 3.13.5
do Windows sob Wine 10; E-008, E-009, E-021). Sem `UNI2_GAME_DIR`, 35 passam e 3 são pulados. A CI
roda em Python 3.11, 3.12 e 3.13 no Linux. Windows nativo e o comportamento em runtime do UNI2-IM no
jogo não foram testados por este projeto.

## Início rápido

Requisitos: Python 3.11 ou mais novo. Nenhum pacote de terceiros é necessário.

```bash
# Run without installing
PYTHONPATH=src python3 -m uni2_mod_doc --version

# Or install in editable mode (provides the uni2-mod-doc command)
python3 -m pip install -e .
uni2-mod-doc --version
```

### Inspecionar uma instalação do jogo (somente leitura)

Aponte a ferramenta para o diretório `d/` do jogo, ou configure-o uma vez com `.env.example`. Nada
é escrito ao lado dos arquivos do jogo.

```bash
# Option A: copy .env.example to .env, edit UNI2_GAME_DIR, then source it explicitly:
#   set -a; . ./.env; set +a
uni2-mod-doc archive scan
uni2-mod-doc archive scan --json
uni2-mod-doc archive scan --indexes

# Option B: pass the d/ path explicitly (overrides UNI2_GAME_DIR)
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" --json
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" --indexes
```

Na instalação de pesquisa isso relata 27 índices válidos, 1.126 pastas, 20.188 entradas,
16.092.311.770 bytes declarados, sem erros nem avisos (84 arquivos que não são índices em `d/` são
ignorados, exatamente como o scanner do UNI2-IM os ignora).

### Extrair uma entrada para um local escolhido por você

```bash
# Using an explicit index file (folder, file and output path)
uni2-mod-doc archive info  "/path/to/d/<index-file>" --entries
uni2-mod-doc archive extract "/path/to/d/<index-file>" "grpdat\\System" sys_combo00.pat /tmp/uni2/sys_combo00.pat

# Or resolve a virtual path across every valid index in d/
uni2-mod-doc archive extract-path "/path/to/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat

# With UNI2_GAME_DIR set (see .env.example), omit the d/ path:
uni2-mod-doc archive extract-path "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat
```

A extração é em streaming, grava em um arquivo temporário `.part` e renomeia em caso de sucesso,
recusa sobrescrever sem `--force`, recusa gravar sobre o arquivo de origem e verifica os limites da
entrada antes de ler. Os caminhos de saída são sempre escolhidos por você; a ferramenta nunca grava
em `d/`.

### Inspecionar um arquivo `.pat` e extrair seus payloads DDS de atlas

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`pat inspect` imprime padrões, sprites, partes, armazenamento dos atlas (direto ou RLE), conclusão
do RLE e problemas estruturais. `pat validate` sai com código diferente de zero se encontrar algum
problema de nível erro. `pat extract-dds` se recusa a rodar em um documento com erros e grava cada
atlas como `atlas_<id>.dds` (ou seu nome `PGNM` saneado) com hashes relatados.

> Arquivos `.dds` extraídos são assets do jogo. Mantenha-os fora deste repositório.

### Validar este repositório

```bash
uni2-mod-doc registry list --root .
uni2-mod-doc registry validate --root .
uni2-mod-doc docs check --root .
```

`docs check` verifica arquivos e seções obrigatórios, as quatro skills, traduções completas da
documentação em pt-BR e espanhol, links Markdown internos, o registro de formatos e seus metadados
por formato, e rejeita arquivos commitados com extensões de assets do jogo ou binários.

### Usar o servidor MCP e as Skills

O servidor roda via stdio (JSON-RPC 2.0 delimitado por nova linha, sem listener de rede, apenas
biblioteca padrão) e expõe 15 ferramentas: archive scan/info/list/extract, PAT
inspect/validate/extract-DDS, registry list/get/validate e docs list/search/read/check. Também serve
recursos `uni2://docs/...` e `uni2://skills/...`.

```bash
# Run from the repository root; stdout carries only protocol messages
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

Exemplo de configuração do OpenCode (`opencode.jsonc`) para o checkout do repositório:

```jsonc
{
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": ["python3", "-m", "uni2_mod_doc", "mcp", "serve", "--root", "/path/to/Uni2-Mod_Doc"],
        "environment": { "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src" },
        "protocol": "legacy"
      }
    }
  }
}
```

O [`opencode.json`](opencode.json) do repositório registra [`skills/`](skills) para o OpenCode;
outros clientes podem apontar para os mesmos arquivos `skills/<id>/SKILL.md`. Veja
[docs/pt-BR/mcp/README.md](docs/pt-BR/mcp/README.md) para esquemas de ferramentas, limites, detalhes
do protocolo e exemplos de cliente, e [docs/pt-BR/skills/README.md](docs/pt-BR/skills/README.md)
para as skills e regras de autoria. As ferramentas de extração continuam gravando apenas em caminhos
explícitos fornecidos pelo chamador; mantenha assets extraídos fora do repositório.

## Mapa do repositório

```text
README.md, README.pt-BR.md, README.es.md   entry points (English, pt-BR, Spanish)
CONTRIBUTING/SECURITY/ROADMAP/CHANGELOG    English policy docs + .pt-BR.md and .es.md mirrors
LICENSE                                    MIT licence
pyproject.toml                             package metadata (uni2-mod-doc 0.4.0)
opencode.json                              registers ./skills for OpenCode
src/uni2_mod_doc/                          read-only toolkit + MCP server (stdlib only)
  archive.py                               d/ index parser, scanner, safe extractor
  pat.py                                   PAniDataFile structural reader, RLE decoder, DDS extractor
  registry.py                              format registry loader and validator
  checks.py                                docs, skills, translation and hygiene checks
  docs.py                                  path-safe Markdown list/search/read helpers
  mcp.py                                   stdio MCP server (JSON-RPC 2.0)
  cli.py, errors.py, issues.py             command line, exceptions, Issue model
skills/                                    four Agent Skills (SKILL.md + pt-BR/es reference copies)
schemas/resource-formats/                  registry.json + per-format metadata
tests/                                     synthetic unit tests + opt-in game tests
examples/                                  runnable read-only walkthrough
.env.example                               optional UNI2_GAME_DIR template (.env is ignored)
docs/                                      English knowledge base (start at docs/README.md)
  pt-BR/, es/                              complete Brazilian Portuguese and Spanish mirrors
.github/workflows/ci.yml                   tests, checks and MCP smoke test
```

## Documentação

Comece em [docs/pt-BR/README.md](docs/pt-BR/README.md) (português do Brasil),
[docs/es/README.md](docs/es/README.md) (espanhol) ou [docs/README.md](docs/README.md) (inglês).
Cada página listada abaixo tem espelho em ambas as árvores localizadas. Destaques:

- **Introdução:** [visão do projeto](docs/pt-BR/introduction/project-vision.md) ·
  [arquitetura](docs/pt-BR/introduction/project-architecture.md)
- **Pesquisa:** [metodologia](docs/pt-BR/research/research-methodology.md) ·
  [status](docs/pt-BR/research/research-status.md) · [fontes](docs/pt-BR/research/sources.md) ·
  [registro de evidências](docs/pt-BR/research/evidence-log.md) ·
  [discrepâncias documentação × fonte](docs/pt-BR/research/doc-source-discrepancies.md) ·
  [questões abertas](docs/pt-BR/research/open-questions.md)
- **Integração com o UNI2-IM:** [visão geral](docs/pt-BR/improvement-mod/overview.md) ·
  [file mods](docs/pt-BR/improvement-mod/file-mods.md) · [add-ons](docs/pt-BR/improvement-mod/addons.md) ·
  [API Lua](docs/pt-BR/improvement-mod/lua-api.md) · [API nativa](docs/pt-BR/improvement-mod/native-api.md) ·
  [módulos](docs/pt-BR/improvement-mod/modules.md) · [pacotes de assets](docs/pt-BR/improvement-mod/asset-packs.md) ·
  [distribuição e atualizações](docs/pt-BR/improvement-mod/distribution-and-updates.md)
- **Formatos:** [índice](docs/pt-BR/formats/README.md) · [índice de arquivo](docs/pt-BR/formats/data-archive-index.md) ·
  [PAniDataFile](docs/pt-BR/formats/panidatafile-pat.md) · [DDS](docs/pt-BR/formats/dds.md) ·
  [`.ha6`](docs/pt-BR/formats/ha6.md) · [`.pal`](docs/pt-BR/formats/pal.md) ·
  [contêiner de modelos de palco](docs/pt-BR/formats/fbxex-stage-model.md)
- **Estrutura do jogo e extração:** [estrutura do jogo](docs/pt-BR/game-structure/README.md) ·
  [extração](docs/pt-BR/extraction/README.md)
- **Domínios:** [sprites](docs/pt-BR/sprites/README.md) · [paletas](docs/pt-BR/palettes/README.md) ·
  [animação](docs/pt-BR/animation/README.md) · [áudio](docs/pt-BR/audio/README.md) ·
  [personagens](docs/pt-BR/characters/README.md) · [palcos](docs/pt-BR/stages/README.md)
- **Reconstrução:** [visão geral](docs/pt-BR/reconstruction/README.md) ·
  [matriz de prontidão](docs/pt-BR/reconstruction/readiness-matrix.md)
- **MCP e Skills:** [servidor MCP](docs/pt-BR/mcp/README.md) · [Skills](docs/pt-BR/skills/README.md)
- **Ecossistema:** [desenvolvimento de add-ons](docs/pt-BR/addon-development/README.md) ·
  [solução de problemas](docs/pt-BR/troubleshooting/README.md) · [glossário](docs/pt-BR/glossary/README.md)

## Modelo de evidência

Cada afirmação neste repositório usa um de cinco rótulos:

| Rótulo | Significado |
|---|---|
| **CONFIRMED** | Verificado diretamente contra arquivos do jogo instalado e/ou código-fonte primário, com evidência reproduzível registrada no repositório. |
| **STRONGLY SUPPORTED** | Sustentado por múltiplas observações independentes ou fontes primárias, mas não verificado exaustivamente em todas as variantes. |
| **EXPERIMENTAL** | Observado em casos limitados ou inferido de evidência parcial; as ferramentas devem rotular os resultados como experimentais. |
| **UNKNOWN** | Sabe-se que existe (por exemplo pela extensão do arquivo), mas layout ou semântica não foram verificados por este projeto. |
| **UNSUPPORTED** | Alegado em outro lugar, mas sem suporte de evidência disponível para este projeto; não implementado. |

As fontes são sempre separadas: **jogo** (arquivos instalados), **UNI2-IM** (código-fonte ou sua
própria documentação), **comunidade** (ferramentas e wikis de terceiros) e **experimentos deste
projeto**. Veja [docs/pt-BR/research/research-methodology.md](docs/pt-BR/research/research-methodology.md).

## Segurança, assets e licenciamento

- **Somente leitura por padrão.** As ferramentas leem arquivos do jogo e gravam apenas nos caminhos
  de saída que você fornece explicitamente. Recursos do jogo nunca são modificados. O servidor MCP
  é local via stdio, sem autenticação nem sandbox; execute-o como executaria a CLI. Skills são
  instruções, não permissões.
- **Nenhum asset do jogo neste repositório.** Os testes usam fixtures sintéticas construídas a partir
  dos layouts documentados. `docs check` falha se arquivos com extensões de asset ou binário forem
  commitados.
- **Licença:** [MIT](LICENSE) para este repositório. O UNI2-IM é GPL-3.0 e é referenciado, não
  copiado. Ferramentas da comunidade são citadas apenas como pistas; seu código e licenças não foram
  importados.
- **Segurança:** veja [SECURITY.md](SECURITY.md) ([pt-BR](SECURITY.pt-BR.md) ·
  [es](SECURITY.es.md)). Relate
  caminhos de extração inseguros ou bypasses de validação em particular.
- **Contribuição:** veja [CONTRIBUTING.md](CONTRIBUTING.md) ([pt-BR](CONTRIBUTING.pt-BR.md) ·
  [es](CONTRIBUTING.es.md)).
  Evidência, rótulos de confiança e comandos reproduzíveis são obrigatórios para cada afirmação
  técnica.
