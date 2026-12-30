# Arquitetura do projeto

Esta página descreve como o Uni2-Mod_Doc é montado: a base de conhecimento, o kit somente leitura, o
registro de formatos, as verificações que os mantêm consistentes e a fronteira com o UNI2-IM.

## Camadas

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ docs/                        evidence-based knowledge base              │
│   introduction/ research/ improvement-mod/ formats/ game-structure/     │
│   extraction/ sprites/ palettes/ animation/ audio/ characters/ stages/   │
│   reconstruction/ addon-development/ troubleshooting/ glossary/          │
│   mcp/ skills/  pt-BR/ es/ (complete localized mirrors)                  │
├──────────────────────────────────────────────────────────────────────────┤
│ schemas/resource-formats/    machine-readable registry + metadata        │
│   registry.json              id, confidence, tooling, spec path         │
│   <format>.json              summary, evidence, limits, tooling flags   │
├──────────────────────────────────────────────────────────────────────────┤
│ src/uni2_mod_doc/            Python 3.11+ standard-library toolkit       │
│   archive.py  pat.py         read-only parsers / validators / extractors │
│   registry.py checks.py      registry validation, repository checks      │
│   docs.py  mcp.py            Markdown helpers, stdio MCP server          │
│   cli.py  issues.py errors.py                                            │
├──────────────────────────────────────────────────────────────────────────┤
│ skills/  opencode.json       four Agent Skills, OpenCode registration,   │
│                              SKILL.pt-BR.md / SKILL.es.md references     │
├──────────────────────────────────────────────────────────────────────────┤
│ tests/  examples/  .github/workflows/ci.yml                              │
│   synthetic fixtures, CLI/MCP tests, repo/skill checks, opt-in game tests│
└──────────────────────────────────────────────────────────────────────────┘
```

### 1. Base de conhecimento (`docs/`)

- **Introdução** explica o propósito e a estrutura do projeto.
- **Pesquisa** reúne metodologia, status, fontes, o evidence log datado, discrepâncias entre
  documentação e código-fonte, e questões em aberto. É a espinha dorsal citada por outras páginas.
- **Improvement-mod** documenta como o UNI2-IM realmente se comporta, verificado contra seu código
  fonte em um commit fixado, com discrepâncias do guia destacadas.
- **Formatos** contém uma página de especificação por formato registrado. Formatos verificados
  descrevem layout, validação e limites; formatos desconhecidos descrevem apenas o que se sabe
  existir e o que deve ser verificado.
- **Estrutura do jogo / extração** descrevem a instalação, o inventário e a extração segura.
- **Páginas de domínio** (sprites, paletas, animação, áudio, personagens, palcos) resumem o que é e
  o que não é conhecido em cada área e apontam de volta para formatos e prontidão.
- **Reconstrução** separa leitura de reconstrução e fornece a matriz de prontidão.
- **Desenvolvimento de add-ons, solução de problemas, glossário** são referências práticas.
- **MCP e skills** documentam o servidor MCP local (ferramentas, protocolo, limites, segurança) e as
  quatro Agent Skills em `skills/`, que são validadas por `docs check` e servidas como recursos MCP.
- **Espelhos localizados** em `docs/pt-BR/` e `docs/es/` reproduzem cada página em português do
  Brasil e espanhol; os documentos de política raiz (`CONTRIBUTING`, `SECURITY`, `ROADMAP`,
  `CHANGELOG`) e arquivos de referência das skills (`SKILL.pt-BR.md`, `SKILL.es.md`) também são
  traduzidos. O inglês permanece autoritativo se uma tradução atrasar ou divergir.

Espera-se que cada página não esteja vazia e linke à evidência por trás dela. `docs check` impõe
presença, estrutura de skills, completude de traduções e validade de links; a revisão humana impõe
qualidade de evidência e precisão das traduções.

### 2. Registro de formatos de recurso (`schemas/resource-formats/`)

`registry.json` é o índice único de formatos. Cada entrada carrega:

- `id`, `name`, `confidence` (um dos cinco rótulos);
- `tooling`: uma lista de capacidades somente leitura como `inspect`, `validate`, `extract`,
  `extract-dds`, `decode`;
- `spec`: caminho para a página de especificação (deve existir);
- `metadata`: nome do arquivo JSON por formato ao lado do registro.

Os metadados por formato registram `category`, `summary`, `specification`, um objeto `tooling` com
flags booleanas explícitas (`read`, `validate`, `extract`, `extract_dds`, `decode`, `write`,
`reconstruct`, …), `evidence`, `limits` e `reconstruction_implied`.

`registry.py` impõe consistência:

- chaves obrigatórias no registro e nos metadados;
- ids únicos, rótulos de confiança válidos, caminhos de especificação existentes;
- `id`, `name`, `confidence` e `specification` dos metadados coincidem com a entrada do registro;
- `reconstruction_implied` deve ser `false`;
- as flags `write` e `reconstruct` não podem ser `true` na versão de base;
- `tooling` não vazio no registro se e somente se pelo menos uma flag de ferramenta dos metadados
  for `true`;
- `evidence` e `limits` não vazios.

Formatos desconhecidos (`ha6`, `pal`, `fbxex-stage-model`) são registrados com
`confidence: "unknown"`, listas de ferramentas vazias e todas as flags de ferramenta dos metadados
falsas. Isso torna explícita a ausência de suporte, em vez de implícita.

### 3. Kit somente leitura (`src/uni2_mod_doc/`)

| Módulo | Responsabilidade |
|---|---|
| `errors.py` | Hierarquia de exceções: `NotAnIndexError`, `ArchiveIntegrityError`, `ArchiveExtractionError`, `PatError`, `PatExtractionError`, `RegistryError`, `DocsCheckError`, `DocsToolError`. |
| `issues.py` | `Issue(severity, code, message)` com severidades `error`/`warning` e códigos estáveis legíveis por máquina. |
| `archive.py` | Parser `ArchiveIndex`, `find`/`find_virtual`, `validate_entries`, `inspect_index_file`, `scan_game_dir`, `extract_entry`, `extract_virtual_path`, `resolve_game_dir` compartilhado (fallback `UNI2_GAME_DIR`). |
| `pat.py` | `parse_pat`/`load_pat`, estruturas de pattern/sprite/part/atlas, `rle_decode`, verificações de cabeçalho DDS, `extract_dds`. |
| `registry.py` | `load_registry`, `validate_registry`, `list_formats`, `get_format`. |
| `checks.py` | `check_repository`: arquivos/seções obrigatórios, skills, completude de traduções, links, registro, extensões proibidas de assets. |
| `docs.py` | Helpers de listagem, busca e leitura de Markdown limitados e seguros para caminhos, para ferramentas e recursos MCP. |
| `mcp.py` | Servidor MCP somente stdlib sobre stdio: despacho JSON-RPC, 15 ferramentas, recursos, validação de argumentos. |
| `cli.py` | Parsing de argumentos e saída JSON/texto para `archive`, `pat`, `registry`, `docs`, `mcp serve`. |

Escolhas de design:

- **Somente biblioteca padrão.** Sem dependências de runtime; a CI não instala nada. Python 3.11+.
- **Separar parsing e validação.** Parsers retornam dados mais listas de `Issue`. `ArchiveIndex.from_file`
  lança exceção em cabeçalhos estruturalmente inválidos; problemas de integridade (arquivo ausente,
  entrada fora dos limites) são relatados como erros por `validate_entries` e por `scan`. Para PAT,
  `parse_pat` nunca lança exceção em conteúdo malformado; registra problemas e `ok` é falso se existir
  algum erro.
- **Mais rigoroso onde segurança ou clareza exigem.** `ArchiveIndex.from_bytes` rejeita nomes de
  arquivo contendo separadores de caminho, nomes não imprimíveis, somas de contagem de pastas que
  discordam da contagem de arquivos do cabeçalho e bytes excedentes. O leitor do UNI2-IM é mais
  permissivo (para de ler entradas quando as contagens de pastas excedem a contagem de arquivos e não
  verifica bytes excedentes). Esse rigor é documentado em
  [data-archive-index.md](../formats/data-archive-index.md).
- **Espelhar onde compatibilidade importa.** A varredura de tags PAT, os deslocamentos de
  ressincronização (`at + 4`), o limite de superfície de 64 MiB, a regra de payload direto
  (`packed == surface + 128`) e a semântica RLE espelham `PatReader.cpp` para que contagens e
  payloads possam ser comparados com o alvo de integração. Verificações extras (conclusão de RLE,
  consumo do stream, consistência do cabeçalho DDS) são aditivas e relatadas como problemas.
- **Extração segura.** Os caminhos de saída são fornecidos pelo chamador. A extração de arquivos
  transmite em blocos de 1 MiB para um arquivo `.part`, valida limites de entrada, recusa sobrescrever
  saída existente sem `force` e recusa gravar sobre o arquivo ou índice de origem. Caminhos virtuais
  rejeitam letras de unidade, caminhos absolutos, `..`, segmentos vazios e caracteres de controle. A
  extração DDS de PAT sanitiza nomes `PGNM` para um componente de nome de arquivo seguro dentro do
  diretório de destino e verifica se toda saída planejada está livre de colisões e ausente antes de
  gravar qualquer coisa.

Códigos de saída da CLI: `0` sucesso, `1` falha de validação ou extração malsucedida, `2` erro
esperado da ferramenta (arquivo ausente, caminho inseguro, sobrescrita recusada, entrada de registro
malformada).

**Servidor MCP e Skills (0.2.0).** `mcp.py` expõe as mesmas funções verificadas como 15 ferramentas
MCP: cinco de arquivo (`scan`, `index_info`, `list_folders`, `list_entries`, `extract_path`), três de
PAT (`inspect`, `validate`, `extract_dds`), três de registro (`list`, `get`, `validate`) e quatro de
docs (`list`, `search`, `read`, `check`). Treze são somente leitura; as duas ferramentas de extração
gravam apenas em caminhos de saída explícitos fornecidos pelo chamador e reutilizam as proteções de
sobrescrita, limites e caminho da CLI. Os argumentos das ferramentas são validados contra esquemas
JSON declarados antes do despacho (chaves desconhecidas, tipos errados e valores fora de faixa
produzem JSON-RPC `-32602`); falhas esperadas de execução retornam `isError: true`.
`resources/list` e `resources/read` expõem Markdown em `docs/` e `skills/` como `uni2://docs/...` e
`uni2://skills/...`, com contenção de caminho e limite de leitura de 256 KiB. O servidor fala JSON-RPC
2.0 delimitado por nova linha sobre stdio e suporta o handshake clássico `initialize` para revisões de
protocolo `2024-11-05`, `2025-03-26` e `2025-06-18`. Não tem listener de rede, autenticação ou
sandbox. `skills/<id>/SKILL.md` contém quatro guias de fluxo de trabalho e `opencode.json` registra
`./skills` para o OpenCode; skills são instruções simples e não adicionam capacidades. Detalhes:
[Servidor MCP](../mcp/README.md) e [Skills](../skills/README.md).

### 4. Testes, exemplos e CI

- `tests/fixtures.py` constrói índices de arquivo sintéticos (registros de 80 e 64 bytes) e blobs
  `PAniDataFile` mínimos (atlas diretos e RLE, um pattern/sprite/part) sem nenhum dado do jogo.
- `tests/test_archive.py`, `tests/test_pat.py`, `tests/test_cli_repo.py` cobrem parsing, validação,
  segurança de extração, comportamento da CLI, validação de registro e verificações de repositório.
- `tests/test_mcp.py` inicia `mcp serve` como subprocesso e testa o handshake stdio, códigos de erro,
  validação de argumentos, limite de tamanho de mensagem, recursos, rejeição de path traversal e cada
  ferramenta contra fixtures sintéticos de arquivo/PAT e o repositório.
- `tests/test_skills.py` verifica as quatro skills, `opencode.json` e rejeições do verificador de
  skills.
- `tests/test_translations.py` verifica as checagens de completude de traduções e os links de
  documentação/testes localizados.
- `tests/test_real_game.py` é opcional via `UNI2_GAME_DIR` (caminho para a pasta `d/` do jogo,
  documentado em `.env.example`) e é ignorado caso contrário. Ele varre a instalação e extrai para
  um diretório temporário o PAT de amostra mais PATs de casos extremos (`PANA` opcional, `PRAS`,
  tamanhos de referência `PPTE`/`PGTE`). A suíte, a CLI e as verificações stdio do MCP da 0.3.0
  também foram executadas com Python 3.13.5 do Windows sob Wine 10 (E-008, E-009); os acréscimos
  da 0.4.0, incluindo o novo fallback de ambiente do MCP, são verificados no Linux (E-021).
- `examples/inspect_installation.py` demonstra uma varredura somente leitura, extração de um `.pat`
  para um diretório temporário e resumo de PAT; compartilha o fallback `UNI2_GAME_DIR` com a CLI e
  as ferramentas MCP.
- `.env.example` documenta `UNI2_GAME_DIR`; `.env` é ignorado por `.gitignore` e nunca carregado
  automaticamente. Os comandos CLI `archive scan`/`archive extract-path`, o script de exemplo e as
  ferramentas MCP `archive_scan`/`archive_extract_path` aceitam `d_dir` omitido e usam
  `UNI2_GAME_DIR` como fallback; um argumento explícito o substitui.
- `.github/workflows/ci.yml` executa a suíte de testes (38 testes no total: 35 sintéticos/repositório
  mais 3 opcionais com o jogo real; sem `UNI2_GAME_DIR`, 35 passam e 3 são ignorados),
  `registry validate`, `docs check`, smoke tests da CLI e um smoke test stdio do MCP em Python 3.11,
  3.12 e 3.13.

### 5. Verificações de repositório (`checks.py`)

`check_repository(root)` relata:

- arquivos obrigatórios ausentes ou vazios (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`,
  `ROADMAP.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `opencode.json`, o registro,
  `docs/README.md`, `docs/mcp/README.md`, `docs/skills/README.md` e docs principais);
- seções de documentação obrigatórias ausentes ou vazias;
- problemas de skills: diretório `skills/` ou skill obrigatória ausente, IDs kebab-case inválidos,
  diretórios de skill sem `SKILL.md`, frontmatter `name`/`description` ausente, descrições longas
  demais ou corpos de instrução vazios;
- problemas de tradução: espelhos pt-BR/espanhol ausentes ou vazios para qualquer página em inglês
  em `docs/`, documentos de política raiz localizados ausentes, páginas traduzidas órfãs, ou arquivos
  `SKILL.pt-BR.md` e `SKILL.es.md` ausentes/vazios;
- problemas de validação do registro;
- links Markdown relativos quebrados (código em bloco, código inline e links externos são ignorados);
- arquivos com commit com extensões de assets do jogo ou binários (`.pat`, `.dds`, `.wav`, `.ogg`,
  `.ha6`, `.pal`, `.fbx`, `.exe`, `.dll`, `.zip`, `.d`, `.dat`, `.cg`, `.bmp`, `.png`, `.jpg`, …)
  fora de diretórios de build/saída ignorados.

## A fronteira com o UNI2-IM

O UNI2-IM é o alvo de integração em runtime, não uma dependência. A fronteira é:

- **Apenas referência.** Lemos o código-fonte do UNI2-IM (commit `0fb16f9d...`) para documentar
  comportamento e comparar nossos parsers somente leitura. Não copiamos código, e este repositório é
  MIT enquanto o UNI2-IM é GPL-3.0.
- **Sem acoplamento de runtime.** O kit nunca carrega o UNI2-IM, injeta no jogo nem lê a configuração
  do UNI2-IM para alterá-la. Ele lê apenas arquivos do jogo e arquivos PAT.
- **Docs de integração explícitas.** As páginas de `docs/improvement-mod/` descrevem onde uma futura
  ferramenta ou add-on se encaixaria no UNI2-IM (caminhos virtuais de file-mod, `addon.ini`, módulos,
  APIs Lua/nativa, asset packs, manifestos de atualização), com fatos verificados e ressalvas
  conhecidas.
- **Fixação de versão.** Fatos sobre o UNI2-IM são fixados a um commit e versão (1.1.4). Quando o
  projeto upstream muda, o commit fixado, o evidence log e a lista de discrepâncias indicam o que
  precisa ser reverificado.

## Pontos de extensão

Para adicionar um formato verificado:

1. Reúna evidências e registre-as em [research/evidence-log.md](../research/evidence-log.md).
2. Escreva uma página de especificação em `docs/formats/` e registre o formato com metadados.
3. Implemente um parser/validador/extrator somente leitura em `src/uni2_mod_doc/` com códigos `Issue`.
4. Adicione testes sintéticos e, se útil, um teste opcional com o jogo.
5. Exponha um subcomando CLI somente se tiver implementação real; atualize docs e `ROADMAP.md`.
6. Adicione uma ferramenta MCP somente quando a função subjacente, os limites, os testes e a docs
   existirem; adicione ou atualize uma skill somente quando seu fluxo de trabalho for apoiado por
   ferramentas/docs verificados. Execute a suíte completa:
   `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v`.
7. Ao alterar ou adicionar uma página de documentação em inglês, atualize os espelhos
   correspondentes em `docs/pt-BR/` e `docs/es/` (e docs raiz localizados/referências de skill quando
   esses mudarem); `docs check` impõe completude e links válidos.

Escritores, reempacotadores e hooks de runtime intencionalmente não são pontos de extensão da linha
0.x; eles exigem um design separado que primeiro prove compatibilidade de round-trip.

## O que esta arquitetura evita

- **Capacidades fantasma:** o registro e os docs não podem afirmar ferramentas que o código não tem,
  porque `registry validate` confere as flags dos metadados com a lista do registro.
- **Vazamento de assets:** `docs check` rejeita extensões de assets/binários na árvore de trabalho, e
  os testes nunca exigem arquivos do jogo.
- **Deriva silenciosa:** discrepâncias documentação/código-fonte e o commit fixado tornam visíveis as
  mudanças do UNI2-IM; o evidence log registra entradas exatas (hashes, tamanhos) para que resultados
  possam ser rechecados.
- **Extração insegura:** validação de caminhos, verificações de limites, recusa de sobrescrita e
  proteção da origem são testadas e documentadas em [SECURITY.md](../../../SECURITY.pt-BR.md).
