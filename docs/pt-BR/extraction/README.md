# Fluxo de extração

O kit `uni2-mod-doc` pode extrair entradas individuais dos arquivos `d/` e payloads DDS de atlas a
partir de arquivos `.pat`. A extração é **somente leitura em relação ao jogo** e sempre grava em um
caminho escolhido por você.

**Confiança:** CONFIRMED (este projeto) — os comportamentos abaixo estão implementados em
`src/uni2_mod_doc/archive.py`, `src/uni2_mod_doc/pat.py`, `src/uni2_mod_doc/cli.py` e nas
ferramentas MCP em `src/uni2_mod_doc/mcp.py`, e são cobertos por testes sintéticos e execuções com
arquivos reais no Linux e no Python 3.13.5 do Windows sob Wine 10 (evidence-log E-004, E-006,
E-007, E-008).

> **Extração não é reconstrução.** Obter um arquivo ou textura do jogo não diz nada sobre se o jogo
> aceitará uma versão modificada ou reconstruída. Veja
> [reconstruction/README.md](../reconstruction/README.md).

## Regras

1. **Nunca extraia para dentro do repositório.** Arquivos `.pat`, `.dds`, `.wav`, `.ha6`, `.pal`,
   `.fbx` e outros arquivos do jogo extraídos são assets protegidos por direitos autorais. Use um
   diretório temporário como `/tmp/uni2-work` ou `%TEMP%\uni2-work` e apague-o ao terminar.
2. **Nunca grave na instalação do jogo.** O kit apenas lê `d/` e grava no argumento de caminho de
   saída. Não passe um caminho dentro de `d/` como saída.
3. **Calcule o hash do que você extrair** ao registrar evidências. `archive extract` imprime a
   contagem de bytes e o SHA-256; `pat extract-dds` informa o mesmo por atlas.
4. **Registre apenas metadados** (contagens, hashes, tamanhos, valores de campos) neste
   repositório, nunca payloads ou capturas de tela contendo arte do jogo.
5. **Respeite licenças.** O UNI2-IM é GPL-3.0; ferramentas da comunidade são apenas pistas até que
   suas licenças sejam confirmadas.

## Passo a passo

```bash
# Optional convenience: copy .env.example to .env, set UNI2_GAME_DIR to the d/ path,
# then source it explicitly (the toolkit never loads .env automatically):
cp .env.example .env
# edit .env, then:
set -a; . ./.env; set +a
export WORK="/tmp/uni2-work"
mkdir -p "$WORK"

# 1. Validate the installation's indexes (read-only; d_dir defaults to UNI2_GAME_DIR)
uni2-mod-doc archive scan

# 2. Find an index and folder. Example: sys_combo00.pat lives in grpdat\System
#    (use `archive scan --indexes --json` or `archive list` to locate files)
uni2-mod-doc archive scan --indexes --json > "$WORK/scan.json"

# 3. Extract one entry by virtual path across indexes (d_dir omitted via UNI2_GAME_DIR)
uni2-mod-doc archive extract-path 'grpdat/System/sys_combo00.pat' "$WORK/sys_combo00.pat"

# 4. Inspect and validate the .pat structure
uni2-mod-doc pat inspect "$WORK/sys_combo00.pat"
uni2-mod-doc pat validate "$WORK/sys_combo00.pat"

# 5. Extract atlas DDS payloads to the temporary directory
uni2-mod-doc pat extract-dds "$WORK/sys_combo00.pat" "$WORK/sys_combo00-dds"

# 6. When done, remove extracted assets
rm -rf "$WORK"
```

Um argumento de caminho explícito ainda funciona e substitui `UNI2_GAME_DIR`:

```bash
uni2-mod-doc archive scan "/path/to/game/d"
uni2-mod-doc archive extract-path "/path/to/game/d" 'grpdat/System/sys_combo00.pat' "$WORK/sys_combo00.pat"
```

Para um arquivo de índice explícito (nome visível em `scan --indexes`):

```bash
uni2-mod-doc archive info "$UNI2_GAME_DIR/<index-file>" --entries
uni2-mod-doc archive extract "$UNI2_GAME_DIR/<index-file>" 'grpdat\System' sys_combo00.pat "$WORK/sys_combo00.pat"
```

## Referência de comandos

| Comando | Lê | Grava | Observações |
|---|---|---|---|
| `archive scan [d_dir] [--json] [--indexes]` | todos os arquivos em `d/` até 32 MiB | nada | Valida índices, existência do arquivo e limites das entradas. `d_dir` padrão é `UNI2_GAME_DIR`. |
| `archive info <index_file> [--entries] [--json]` | um índice e os metadados de seu arquivo | nada | Mostra cabeçalho/pastas/entradas e problemas. |
| `archive list <index_file> [--folder F] [--json]` | um índice | nada | Lista pastas ou entradas de uma pasta. |
| `archive extract <index_file> <folder> <file> <output> [--force] [--json]` | índice + entrada do arquivo | `<output>` | Recusa sobrescrever sem `--force`; recusa sobrescrever a origem. |
| `archive extract-path [d_dir] <virtual_path> <output> [--force] [--json]` | índices válidos em ordem de nome ordenada | `<output>` | O caminho virtual deve ser relativo, com pasta e arquivo. `d_dir` padrão é `UNI2_GAME_DIR`. |
| `pat inspect <file.pat> [--json] [--no-details]` | `.pat` | nada | Imprime contagens, atlas, status RLE e problemas. |
| `pat validate <file.pat> [--json]` | `.pat` | nada | Encerra com código não zero se houver problemas de nível de erro. |
| `pat extract-dds <file.pat> <output_dir> [--force] [--json]` | `.pat` | arquivos `.dds` | Recusa documentos com erros; recusa sobrescrever sem `--force`. |

A saída `--json` são dados legíveis por máquina estáveis, destinados a scripts e evidence logs.

### Equivalentes MCP

O servidor MCP local expõe as mesmas operações de extração com as mesmas verificações de
segurança:

| Ferramenta MCP | Equivalente CLI | Observações |
|---|---|---|
| `archive_scan` | `archive scan --json` | `include_indexes: true` opcional acrescenta resumos por índice; `d_dir` padrão é o `UNI2_GAME_DIR` do servidor quando omitido. |
| `archive_index_info` | `archive info --json` | Apenas resumo; sem lista de entradas. |
| `archive_list_folders` | `archive list --json` | Paginado (`limit` 1–1000, padrão 200). |
| `archive_list_entries` | `archive list --folder F --json` | Paginado; filtro opcional por pasta exata. |
| `archive_extract_path` | `archive extract-path ... --json` | `d_dir` padrão é o `UNI2_GAME_DIR` do servidor quando omitido; grava somente em `output` explícito; `force` desligado por padrão. |
| `pat_inspect` | `pat inspect --json` | Detalhes limitados via `include_details` e `max_items` (1–500). |
| `pat_validate` | `pat validate --json` | Retorna problemas no payload; não falha a chamada do protocolo. |
| `pat_extract_dds` | `pat extract-dds ... --json` | Grava somente em `output_dir` explícito; `force` desligado por padrão. |

Veja [docs/mcp/README.md](../mcp/README.md) para configuração do cliente, esquemas e tratamento de
erros. O servidor MCP é stdio local, sem autenticação ou sandbox; as regras acima continuam
valendo.

## Propriedades de segurança implementadas

Extração de arquivos (`src/uni2_mod_doc/archive.py`):

- A entrada deve existir, ter nome não vazio e tamanho diferente de zero (o UNI2-IM ignora as
  demais).
- `offset + size` da entrada deve caber dentro do arquivo; o nome do arquivo deve ser um nome de
  arquivo simples e seguro.
- A saída é gravada em `<output>.part` em blocos de 1 MiB e renomeada atomicamente com
  `os.replace` em caso de sucesso; uma leitura com falha não deixa arquivo final parcial.
- A saída existente é recusada a menos que `--force` seja usado; o arquivo de origem nunca é
  sobrescrito, mesmo com `--force`.
- Caminhos virtuais são normalizados (`/` → `\`) e rejeitam caminhos absolutos, dois-pontos de
  unidade, caracteres de controle, segmentos vazios e segmentos `.`/`..`.
- O parsing de índice limita o índice a 32 MiB, pastas a 20,000 e entradas a 200,000; as contagens
  de pastas devem somar a contagem do cabeçalho e bytes excedentes são rejeitados.

Extração PAT (`src/uni2_mod_doc/pat.py`):

- O arquivo de entrada é limitado a 512 MiB; as superfícies de atlas a 64 MiB.
- `extract-dds` recusa documentos com problemas de nível de erro.
- Nomes de atlas são sanitizados para nomes de arquivo seguros (ou `atlas_<id>.dds`); colisões
  recebem o ID do atlas anexado; arquivos existentes são recusados a menos que `--force` seja
  usado.
- Os buffers extraídos são validados quanto a magic/tamanho/dimensões do DDS, como descrito em
  [formats/dds.md](../formats/dds.md).

## O que o evidence log deve conter

Ao publicar uma descoberta, registre:

- o caminho virtual da entrada de origem, nome do arquivo de índice, nome do arquivo, deslocamento
  e tamanho;
- o SHA-256 da entrada extraída;
- a versão da ferramenta e a linha de comando;
- contagens/valores de campos ou hashes de payloads derivados;
- limites e o que **não** foi verificado.

Nunca faça commit dos arquivos extraídos em si. `uni2-mod-doc docs check` rejeita extensões
comuns de assets e binários (`.pat`, `.dds`, `.wav`, `.ha6`, `.pal`, `.fbx`, `.png`, `.d`, `.dat`,
`.exe`, `.dll`, `.zip` e outras) em qualquer ponto do repositório.

## Limites

- Extrair um `.pat` ou DDS não implica que o jogo possa carregar uma versão modificada.
- Apenas os formatos documentados em [formats/README.md](../formats/README.md) têm leitores; as
  inspeções da 0.4.0 de DDS soltos, `.cg`, `.img`, `.ha6`, `.pal`, áudio, listas e replays
  adicionaram evidências, não extratores ou parsers.
- Sem reempacotamento de arquivos, sem escrita de PAT, sem codificação RLE, sem codificação DDS,
  sem conversão de áudio/modelo.
- `.env` nunca é carregado automaticamente; carregue-o explicitamente (`set -a; . ./.env; set +a`)
  e nunca faça commit de `.env` (ignorado por `.gitignore`).

## Fontes

- `src/uni2_mod_doc/archive.py`, `pat.py`, `cli.py`, `mcp.py`
- `docs/research/evidence-log.md` E-003, E-004, E-006, E-007, E-021
- [CONTRIBUTING.md](../../../CONTRIBUTING.pt-BR.md), [SECURITY.md](../../../SECURITY.pt-BR.md)
