# Changelog

Todas as mudanças notáveis do Uni2-Mod_Doc são documentadas aqui. O formato segue
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) e o projeto usa versionamento semântico
enquanto está na série de fundação 0.x.

## [0.4.0] — 2026-12-30

Passagem completa de verificação e documentação somente leitura. Nenhum escritor, patcher,
decodificador de pixels, conversor de modelos, hook de runtime ou asset do jogo é adicionado;
formatos desconhecidos continuam UNKNOWN com ferramentas vazias.

### Added

- **Censo completo de PAT e extensões do analisador:** todas as 591 entradas `.pat` instaladas
  analisadas em somente leitura (1.689.309.167 bytes) com 0 problemas, 78.422 padrões, 675.695
  sprites, 93.938 partes e 911 atlas (911 cabeçalhos DDS válidos: 480 diretos + 431 RLE, 431/431
  completos). O analisador expõe `PANA` opcional ausente (`has_pana=false`, nome vazio,
  `counts.patterns_without_pana`, continuação intencional onde o `PatReader` para; 12 padrões em 3
  arquivos), payloads `PRAS` (1.772 ocorrências em 4 arquivos) e tamanhos de referência
  `PPTE`/`PGTE`; saídas de resumo/JSON ganham `reference_size`, `pras` e a nova contagem. Testes
  sintéticos e opcionais de jogo real adicionados.
- **Levantamentos agregados somente leitura (scripts/resultados externos mantidos fora do repositório):**
  `.dds` soltos (2.809), `.cg` (112), `.img` (84), `.ha6` (143), `.pal` (114) e PNGs BasePals (30),
  `.wav` (11.907), listas `.lst`/`.csv`/`.txt` e de áudio, modelos de palco fbxex (29 diretórios)
  com verificação estrutural binário-vs-JSON, agregados de wrapper de replay (918) e varredura de
  tokens ASCII/UTF-16LE de `uni2.exe`. Achados, hashes e limites estão em E-010–E-020; nenhum
  destes adiciona ferramentas ao registro.
- **Verificações cruzadas de fontes:** correlações de campos de arquivo, `DdsImage.cpp`, tratamento
  de `.cg`/`.ha6` em `CgImage.cpp`, separação de `BasePals.cpp`/`PngPalette.cpp`/`PaletteFile.cpp`,
  magia `.img` de `StageArchive.cpp`, campos de material fbxex, código de listas de áudio/pacotes de
  som e fontes de replay no commit fixado do UNI2-IM.
- **Conveniência de ambiente:** `.env.example` documenta `UNI2_GAME_DIR`; `.env` é ignorado pelo
  `.gitignore` e nunca carregado automaticamente. Um fallback compartilhado `archive.resolve_game_dir`
  torna `d_dir` opcional na CLI `archive scan`/`archive extract-path`, no script de exemplo e no MCP
  `archive_scan`/`archive_extract_path`; caminhos explícitos ainda sobrescrevem a variável de
  ambiente e um valor ausente retorna um erro claro/exit 2. Testes cobrem casos positivos e de
  ambiente ausente na CLI e no protocolo stdio do MCP.
- **Documentação e metadados:** páginas de pesquisa, páginas de formato e metadados por formato
  atualizados (DDS/DDS soltos, censo PAT, correlações de campos de arquivo, observações estruturais
  para formatos desconhecidos), páginas de domínio/reconstrução/estrutura do
  jogo/extração/introdução/MCP/skills/solução de problemas, glossário, orientações de `.env.example`,
  espelhos pt-BR/es completos e as versões 0.4.0.

### Changed

- Versão atualizada para `0.4.0` em `pyproject.toml` e `uni2_mod_doc.__version__`.
- Formatos desconhecidos (`ha6`, `pal`, `fbxex-stage-model`) permanecem `confidence: "unknown"` com
  todas as flags de ferramenta falsas e listas de CLI/ferramentas vazias; as ferramentas de registro
  de DDS continuam limitadas a payloads de atlas PAT.
- Os esquemas MCP `archive_scan` e `archive_extract_path` não exigem mais `d_dir` quando
  `UNI2_GAME_DIR` está presente; a semântica de protocolo/erro não mudou.

### Verified in this release

- Suíte Linux: 38 testes no total; com `UNI2_GAME_DIR` todos os 38 passam; sem ele, 35 passam e 3
  testes de jogo real são pulados (E-021). `docs check`, `registry validate`, `compileall`, testes
  de fumaça de fallback de ambiente da CLI/exemplo e um teste de fumaça MCP stdio passam.
- Invariante somente leitura: o hash da listagem de `d/` após execução corresponde à linha de base
  anterior à execução (`e518ec586144bd9fcdf0357a895918194756eab67582227ce058833c61b0bde3`).
- A verificação do Python 3.13.5 do Windows sob Wine 10 continua sendo a suíte da 0.3.0 (E-008,
  E-009); as adições da 0.4.0 foram verificadas apenas no Linux.

### Known limitations

- Levantamentos estruturais não são gramáticas completas nem provas de runtime: `PRAS`/`PPTE`/`PGTE`,
  resolução compartilhada de atlas (64.891/88.082 refs), 8 grupos discrepantes de `PPSS`, frequência
  de tags desconhecidas, gramática de `.ha6`, semântica de slot/compartilhamento de `.pal`,
  significado de `.img`/`NVT3`/dword 72, conversão/reconstrução de fbxex, substituição de áudio e
  semântica de registros de replay continuam UNKNOWN.
- A redação "28 palcos incluídos" da wiki e a afirmação de reconstrução byte a byte continuam não
  verificadas (29 diretórios de palco contêm `bg.fbx.bin`); a comparação binário-vs-JSON é apenas
  estrutural.
- Nenhum escritor, codificador, decodificador de pixels, conversor ou hook de runtime. Windows
  nativo, clientes MCP com GUI e testes do UNI2-IM no jogo não foram realizados.

## [0.3.0] — 2026-12-30

Completa o conjunto de documentação em português do Brasil e espanhol e registra a verificação do
Python do Windows sob Wine. Nenhum novo conhecimento de formato, escritores, decodificação de pixels,
integração em runtime com o UNI2-IM ou assets do jogo são adicionados.

### Added

- **Espelhos completos da documentação:** todas as 39 páginas em inglês sob `docs/` agora têm cópias
  em português do Brasil sob `docs/pt-BR/` e cópias em espanhol sob `docs/es/`, preservando títulos,
  blocos de código, comandos, caminhos, hashes e rótulos de confiança.
- **Documentos de política localizados:** `CONTRIBUTING.pt-BR.md`, `CONTRIBUTING.es.md`,
  `SECURITY.pt-BR.md`, `SECURITY.es.md`, `ROADMAP.pt-BR.md`, `ROADMAP.es.md`,
  `CHANGELOG.pt-BR.md`, `CHANGELOG.es.md`, mais `README.pt-BR.md` e `README.es.md` atualizados para
  corresponder ao README inglês da 0.3.0.
- **Traduções de referência das skills:** `SKILL.pt-BR.md` e `SKILL.es.md` ao lado de `SKILL.md` em
  todas as quatro skills; o `SKILL.md` em inglês continua sendo o arquivo canônico carregado pelos
  agentes.
- **Verificações e testes de tradução:** `checks.check_translations` e verificações de tradução de
  skills em `docs check` reportam espelhos ausentes, vazios, não traduzidos ou órfãos
  (`missing_translation`, `empty_translation`, `untranslated_translation`, `orphan_translation`,
  `missing_skill_translation`, `empty_skill_translation`, `untranslated_skill_translation`). O novo
  `tests/test_translations.py` adiciona quatro testes; a suíte cresce para 34 testes (32
  sintéticos/de repositório + 2 opcionais de jogo real).
- **Registro de verificação Windows/Wine (E-008):** Python 3.13.5 do Windows sob Wine 10 executou o
  kit, os testes de jogo real, as verificações da CLI, o script de exemplo e o teste de fumaça MCP
  stdio contra o `d/` instalado em somente leitura; resultados de tradução e verificações locais são
  registrados em E-009.

### Changed

- `docs/` e os READMEs da raiz descrevem o layout de tradução da 0.3.0, `tests/test_translations.py`,
  cópias localizadas de skills e a verificação Wine.
- `src/uni2_mod_doc/checks.py` valida traduções e cópias de tradução de skills junto com as
  verificações existentes de docs, registro, links e higiene de assets.
- A descrição da ferramenta MCP `docs_check` menciona validação de tradução e cópias de skill;
  recursos MCP agora incluem docs localizados e cópias de referência de skills porque enumeram
  arquivos Markdown.
- Versão atualizada para `0.3.0` em `pyproject.toml` e `uni2_mod_doc.__version__`.

### Verified in this release

- Todos os 34 testes passam localmente com `UNI2_GAME_DIR` definido; 32 passam e 2 são pulados sem
  ele (E-009).
- `registry validate`, `docs check`, validação JSON, compileall e o teste de fumaça MCP stdio passam;
  a CI roda em Python 3.11, 3.12 e 3.13.
- Python 3.13.5 do Windows sob Wine 10 passou a suíte de 30 testes do kit 0.2.0 e as verificações de
  jogo real (E-008), depois a suíte de 34 testes da 0.3.0 com e sem `UNI2_GAME_DIR`, além de
  verificações de CLI, exemplo e MCP stdio (E-009); nomes, tamanhos e mtimes dos arquivos de `d/`
  ficaram inalterados antes e depois das execuções.

### Known limitations

- As verificações de tradução são mecânicas (presença, não vacuidade, não identidade, resolução de
  links); não há verificação automatizada de equivalência semântica nem revisão externa por falantes
  nativos.
- Tradutores devem manter os espelhos em sincronia quando páginas em inglês mudarem; o inglês
  continua autoritativo.
- A verificação Windows usou Wine, não Windows nativo; nenhum cliente MCP/OpenCode com GUI, lançamento
  do jogo ou teste em runtime de add-on/File Mod do UNI2-IM foi realizado.
- Nenhum escritor, patcher, repacker, codificador RLE/DDS, decodificador de pixels, conversor ou hook
  de runtime.
- `.ha6`, `.pal` e `fbxex` continuam UNKNOWN sem ferramentas.

## [0.2.0] — 2026-12-30

Adiciona um servidor MCP local stdio e quatro Agent Skills sobre a fundação 0.1.0. Nenhum novo
conhecimento de formato, escritores, decodificação de pixels, integração em runtime com o UNI2-IM ou
assets do jogo são adicionados.

### Added

- **Servidor MCP** (`uni2-mod-doc mcp serve [--root .]`, módulo `src/uni2_mod_doc/mcp.py`):
  - JSON-RPC 2.0 delimitado por nova linha sobre stdio com o handshake clássico `initialize`;
    revisões de protocolo suportadas `2024-11-05`, `2025-03-26`, `2025-06-18` (fallback `2025-06-18`).
  - 15 ferramentas: `archive_scan`, `archive_index_info`, `archive_list_folders`,
    `archive_list_entries`, `archive_extract_path`; `pat_inspect`, `pat_validate`,
    `pat_extract_dds`; `registry_list`, `registry_get`, `registry_validate`; `docs_list`,
    `docs_search`, `docs_read`, `docs_check`.
  - Validação estrita de esquema de entrada, paginação/detalhes/leituras limitados, auxiliares de
    documentação com confinamento de caminho (`src/uni2_mod_doc/docs.py`), códigos de erro JSON-RPC e
    `isError: true` para falhas de execução. Ferramentas somente leitura carregam anotações de somente
    leitura; as duas ferramentas de extração gravam apenas em caminhos explícitos do chamador com as
    proteções existentes de sobrescrita/origem.
  - Recursos MCP somente leitura em `uni2://docs/...` e `uni2://skills/...`; `resources/templates/list`
    vazio. Sem prompts, sampling, elicitation, assinaturas ou listener de rede.
- **Agent Skills** em `skills/`: `uni2-archive-research`, `uni2-pat-inspection`,
  `uni2-improvement-mod-addons`, `uni2-mod-doc-contributor`. `opencode.json` registra `./skills` para
  OpenCode V2; as skills usam `SKILL.md` com frontmatter `name`/`description` e referenciam apenas
  docs/ferramentas verificadas.
- **Documentação**: `docs/mcp/README.md` e `docs/skills/README.md`, mais inícios rápidos de MCP/skills
  em `README.md`, `README.pt-BR.md` e `README.es.md`; atualizações de arquitetura, status e metodologia
  de pesquisa, fontes, extração, prontidão de reconstrução, solução de problemas, glossário e registro
  de evidências (E-007).
- **Verificações e testes**: `docs check` agora exige `opencode.json`, as páginas de docs de MCP/skills
  e as quatro skills, e valida IDs/frontmatter/descrições/corpos de skills. Novos `tests/test_mcp.py`
  (handshake real de subprocesso stdio, erros, todas as 15 ferramentas, recursos, travessia, limite de
  tamanho de mensagem) e `tests/test_skills.py`; a suíte cresce para 30 testes (28 sintéticos/de
  repositório + 2 opcionais de jogo real). A CI adiciona testes de fumaça de CLI e MCP stdio.

### Changed

- `archive info` e a ferramenta MCP `archive_index_info` compartilham `archive.inspect_index_file`.
- A busca no registro adiciona `registry.get_format`; verificações de páginas de docs e skills
  estendem `checks.py`.
- Versão atualizada para `0.2.0` em `pyproject.toml` e `uni2_mod_doc.__version__`.

### Verified in this release

- Todos os 30 testes passam localmente com `UNI2_GAME_DIR` definido; 28 passam e 2 são pulados sem
  ele.
- Testes de subprocesso MCP stdio verificam handshake, notificações, `ping`, `tools/list`,
  `resources/list`/`read`, todas as 15 ferramentas contra fixtures sintéticas e o repositório, códigos
  de erro, rejeição de travessia e recusa de sobrescrita.
- `registry validate` e `docs check` passam; o auxiliar compartilhado de índice não muda contagens de
  varredura do jogo real nem resultados de extração (E-003/E-004).

### Known limitations

- Nenhum escritor, patcher, repacker, codificador RLE/DDS, decodificador de pixels, conversor ou hook
  de runtime.
- MCP é apenas stdio local: sem autenticação, sandbox, transporte de rede ou fluxo `server/discover`
  de 2026-07-28; testado via testes de protocolo de subprocesso, não dentro de cliente com GUI.
- Skills são instruções validadas estruturalmente; sem harness de avaliação de modelo e sem testes de
  runtime no Windows.
- `.ha6`, `.pal` e `fbxex` continuam UNKNOWN sem ferramentas.

## [0.1.0] — 2026-12-30

Primeira versão pública de fundação (Fases 1–6): pesquisa verificada, kit somente leitura, registro,
testes, CI e documentação. Nenhum asset do jogo é incluído.

### Added

- **Kit de arquivo de dados somente leitura** (`uni2-mod-doc archive`):
  - `scan` valida cada índice em um diretório `d/`, espelhando as regras de descoberta do UNI2-IM e
    relatando achados de integridade mais estritos (soma de contagens de pasta, bytes finais, arquivos
    ausentes, entradas fora de limites, nomes de arquivo inseguros).
  - `info` e `list` inspecionam um arquivo de índice, pastas e entradas.
  - `extract` e `extract-path` transmitem uma única entrada em streaming para um caminho de saída
    escolhido pelo chamador, usando um arquivo temporário `.part`, recusando sobrescritas sem
    `--force`, recusando sobrescrever o arquivo de origem ou o índice, e validando limites e caminhos
    virtuais.
  - Suporta os registros de entrada de 80 bytes presentes no jogo instalado e a variante de 64 bytes
    aceita pela fonte do UNI2-IM.
- **Kit PAniDataFile somente leitura** (`uni2-mod-doc pat`):
  - `inspect`, `validate` e `extract-dds` para arquivos `.pat`.
  - Leitor estrutural para padrões `P_ST`/`PANA`, sprites, partes `PPST` e atlas `PGST`/`PGT2`,
    seguindo a caminhada de tags e a ressincronização de `PatReader.cpp`.
  - Decodificador RLE sem escape com relatório de conclusão e consumo do stream.
  - Validação de cabeçalho DDS (cabeçalho de 128 bytes, dimensões, tamanho contra a superfície do
    atlas) e extração DDS saneada.
- **Registro de formatos de recurso** (`schemas/resource-formats/`): registro de versão 1 do esquema
  com metadados para `data-archive-index`, `panidatafile-pat`, `pat-rle-atlas` e `dds` (CONFIRMED,
  ferramentas somente leitura) e `ha6`, `pal`, `fbxex-stage-model` (UNKNOWN, sem ferramentas).
  Validação de registro e metadados via `uni2-mod-doc registry validate`.
- **Verificações de repositório** (`uni2-mod-doc docs check`): arquivos e seções obrigatórios,
  verificação de links Markdown internos, consistência do registro e rejeição de extensões de assets
  do jogo ou binárias commitadas.
- **Documentação** sob `docs/`:
  - Introdução (visão, arquitetura).
  - Metodologia, status, fontes, registro de evidências, discrepâncias documentação/fonte e questões
    abertas.
  - Integração com o UNI2-IM: visão geral, file mods, add-ons, API Lua, API nativa, módulos, pacotes
    de assets, distribuição e atualizações.
  - Especificações de formatos verificados: índice de arquivo de dados, PAniDataFile (padrões,
    sprites, partes, atlas), saída DDS, mais páginas de formatos UNKNOWN para `.ha6`, `.pal` e
    `fbxex`.
  - Estrutura do jogo, extração, sprites, paletas, animação, áudio, personagens, palcos, matriz de
    prontidão de reconstrução, desenvolvimento de add-ons, solução de problemas e glossário.
  - Pontos de entrada README em português (Brasil) e espanhol.
- **Testes**: suíte `unittest` de biblioteca padrão com fixtures sintéticas de arquivo e PAT, testes
  de CLI, verificações de registro/docs e testes opcionais de jogo real habilitados com
  `UNI2_GAME_DIR`.
- **Exemplo**: `examples/inspect_installation.py` (varredura somente leitura, extração para diretório
  temporário, resumo de PAT).
- **CI**: workflow do GitHub Actions executando testes e verificações de repositório em Python 3.11,
  3.12 e 3.13.
- **Arquivos do projeto**: `LICENSE` MIT, `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`, este
  changelog, `pyproject.toml`.

### Verified evidence recorded in this release

- `d/` do jogo instalado: 27 índices válidos, 1.126 pastas, 20.188 entradas, todos os registros de
  80 bytes, 16.092.311.770 bytes declarados, zero erros de validação.
- `sys_combo00.pat`, `round_d00.pat`, `round_tutorial00.pat`: contagens estruturais e quatro
  decodificações de atlas RLE iguais aos tamanhos declarados, todos os três validando com zero
  problemas.
- UNI2-IM (commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, v1.1.4): API nativa de add-ons v7,
  14 módulos de recursos, análise de manifestos, registros de bindings Lua, layout de pacotes de
  assets e formato de manifesto de atualização.
- Discrepâncias de documentação registradas (por exemplo `MODDING_GUIDE.md` afirmando API nativa v2 e
  omitindo várias funções Lua presentes na fonte).

### Known limitations

- Nenhum escritor, patcher, repacker, codificador RLE, decodificador de pixels, conversor ou hook de
  runtime.
- Layouts de `.ha6`, `.pal` e `fbxex` não estão verificados e não têm ferramentas.
- A análise de PAT espelha a varredura com ressincronização de `PatReader.cpp` e não é uma gramática
  completa.
- Nenhum servidor MCP ou Skills é publicado nesta versão.

[0.1.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.1.0
[0.2.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.2.0
[0.3.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.3.0
[0.4.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.4.0
