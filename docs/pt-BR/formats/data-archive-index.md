# Índice de arquivo de dados (`d/`)

O jogo mantém a maior parte dos recursos em uma pasta chamada `d/`. Ela contém arquivos grandes de
arquivo com nomes embaralhados e pequenos **arquivos de índice** que descrevem quais pastas e
arquivos vivem dentro de cada arquivo, com deslocamentos de bytes e tamanhos. O UNI2-IM lê esses
índices em `src/Game/Files/GameArchive.cpp`; o `archive.py` deste projeto é uma implementação
independente do mesmo layout com validação mais rigorosa.

**Confiança:** CONFIRMED para o layout, a equação de tamanho, as regras de busca, as contagens do
jogo instalado e as correlações de campos registradas (veja
[evidence-log.md](../research/evidence-log.md) E-003, E-010).
**UNKNOWN** para o significado pretendido dos dwords correlacionados, dos campos `field0`/`field4`
das entradas e do motivo de existirem colisões de sufixo de pasta.

- Metadados do registro: [`data-archive-index.json`](../../../schemas/resource-formats/data-archive-index.json)
- Fonte: `src/Game/Files/GameArchive.cpp:13-331` no commit do UNI2-IM
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`

## Layout

Todos os inteiros são little-endian. Nomes são campos de bytes de largura fixa preenchidos com
NUL; o jogo instalado usa ASCII imprimível.

### Cabeçalho (64 bytes)

| Deslocamento | Tamanho | Campo | Observações |
|---:|---:|---|---|
| 0 | 4 | `folder_count` | Deve ser 1..20,000 no UNI2-IM (`GameArchive.cpp:135-139`). |
| 4 | 4 | `file_count` | Deve ser 1..200,000 (`:136-139`). |
| 8 | 4 | `dword8` (semântica desconhecida) | Igual ao tamanho do arquivo referenciado e à soma dos tamanhos das entradas em 27/27 índices; significado pretendido **UNKNOWN** (E-010). |
| 12 | 52 | `archive_name` | Nome simples do arquivo correspondente ao lado do índice; preenchido com NUL; deve ser imprimível (`:146-152`). |

### Registros de pasta (`folder_count` × 128 bytes)

| Deslocamento (relativo) | Tamanho | Campo | Observações |
|---:|---:|---|---|
| 0 | 4 | `entry_count` | Número de registros de entrada que seguem para esta pasta. |
| 4 | 4 | `dword4` (semântica desconhecida) | Igual à contagem acumulada de entradas antes desta pasta em 1,126/1,126 pastas (E-010). |
| 8 | 4 | `dword8` (semântica desconhecida) | Segue `u8[0] = 0; u8[i] = (u8[i-1] + start_offset_i) mod 2^32`, onde `start_offset_i` é a soma dos tamanhos das entradas em pastas anteriores, em 1,126/1,126 pastas (E-010). |
| 12 | 116 | `name` | Caminho da pasta, por exemplo `grpdat\System`; preenchido com NUL. |

### Registros de entrada (`file_count` × 80 ou 64 bytes)

O UNI2-IM aceita tamanhos de registro de entrada 80 e 64 (`kEntrySizes`, `:19`); o tamanho do
registro é inferido da equação exata de tamanho do arquivo, não armazenado no arquivo. O campo de
nome tem 64 bytes para registros de 80 bytes e 48 bytes para registros de 64 bytes
(`nameBytes = entryBytes - 16`, `:17,154`).

| Deslocamento (relativo) | Tamanho | Campo | Observações |
|---:|---:|---|---|
| 0 | 4 | `field0` | Sempre 0 nas 20,188 entradas do jogo instalado; não interpretado. |
| 4 | 4 | `field4` | Frequentemente igual ao tamanho da superfície DDS (por exemplo 4,194,432 ou 262,272); não interpretado. |
| 8 | 4 | `size` | Tamanho do payload em bytes. |
| 12 | 4 | `offset` | Deslocamento do payload no arquivo referenciado. |
| 16 | 64 ou 48 | `name` | Nome do arquivo dentro da pasta; preenchido com NUL. |

As entradas são armazenadas agrupadas por pasta: `entry_count` registros para a pasta 0, depois
para a pasta 1, e assim por diante.

### Equação exata de tamanho

Um arquivo de índice é aceito somente se seu comprimento em bytes for exatamente um dos:

```text
64 + folder_count * 128 + file_count * 80
64 + folder_count * 128 + file_count * 64
```

Esta é `EntrySizeFor` em `GameArchive.cpp:62-74`, verificada em `:141-144`. O jogo instalado tem
apenas registros de 80 bytes nos 27 índices.

## O que o UNI2-IM faz ao ler

Fonte: `src/Game/Files/GameArchive.cpp:78-200`.

- Ele varre todo arquivo que não seja diretório em `d/` com no máximo 32 MiB, lê pelo menos 64
  bytes e o oferece a `TakeIndex`; arquivos que falham nas verificações são silenciosamente
  ignorados (`:95-108`).
- Um índice é aceito quando: tamanho ≥ 64; contagens de pastas/arquivos estão dentro dos limites; a
  equação exata de tamanho é satisfeita; `archive_name` é ASCII imprimível não vazio; e o arquivo
  referenciado existe em `d/` (`:130-152`).
- O UNI2-IM lê o `entry_count` de cada pasta e então lê essa quantidade de registros de entrada,
  limitando o total ao `file_count` do cabeçalho (`:179-197`). Ele **não** verifica se as contagens
  de pastas somam `file_count`, se o parsing consome o arquivo inteiro, ou se as entradas ficam
  dentro do arquivo.
- Entradas com `size == 0` ou nome vazio são ignoradas (`:192-193`).
- O terceiro dword da pasta (`unknown` em +8 do registro de pasta) e o dword de cabeçalho em +8
  não são lidos em nenhum ponto do caminho de parsing e não são interpretados aqui.

### Semântica de busca

`GameArchive::Find` (`GameArchive.cpp:227-249`):

1. Tenta pastas cujo nome é igual à pasta solicitada **sem diferenciar maiúsculas/minúsculas**;
   dentro da pasta, compara nomes de arquivo sem diferenciar maiúsculas/minúsculas
   (`:213-225,230-237`).
2. Se nenhuma pasta exata corresponder, tenta pastas cujo nome **termina com** o texto da pasta
   solicitada, sem diferenciar maiúsculas/minúsculas, na ordem dos índices (`EndsWithNoCase`,
   `:202-211,239-246`).
3. Retorna a primeira correspondência.

`FolderFor` (usado por `List`) usa apenas o teste de sufixo (`:202-211,260-276`). `ReadHead` busca
até `entry.offset`, lê `min(entry.size, limit)` bytes e informa o tamanho total da entrada
(`:284-322`). O caminho de leitura não valida se `offset + size` cabe no arquivo; uma leitura de
arquivo truncada falha via `fread`.

## Evidência do jogo instalado (E-003)

Varredura do `d/` da instalação de pesquisa com `archive scan`:

| Métrica | Valor |
|---|---|
| Arquivos em `d/` | 111 |
| Total de bytes | 16,262,962,472 |
| Índices encontrados / válidos | 27 / 27 |
| Arquivos não-índice ignorados | 84 |
| Pastas | 1,126 |
| Entradas | 20,188 |
| Bytes de entrada declarados | 16,092,311,770 |
| Tamanhos de registro de entrada observados | apenas `[80]` |
| Tamanhos de arquivo de índice | 272 – 574,128 bytes |
| Erros / avisos | 0 / 0 |

As contagens de entradas por pasta de nível superior e por extensão estão tabeladas em
[evidence-log.md](../research/evidence-log.md) E-003. As sete entradas `.fbx` estão sob
`bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` e `bg\bg090`.

## Correlações de campos extras (E-010)

Análise estatística somente leitura de todos os 27 índices instalados (1,126 pastas, 20,188
entradas) estabeleceu estas relações aritméticas; o significado pretendido dos campos permanece
**UNKNOWN**:

- O dword de cabeçalho em +8 é igual ao tamanho do arquivo referenciado e à soma dos tamanhos das
  entradas em 27/27 índices (intervalo 124 – 2,046,465,225 bytes).
- O dword de pasta em +4 é igual à contagem acumulada de entradas antes daquela pasta em
  1,126/1,126 pastas.
- O dword de pasta em +8 segue a recorrência de deslocamento acumulado acima em 1,126/1,126
  pastas.
- As regiões de entradas das pastas são contíguas, com zero lacunas e sem sobreposições em todos
  os índices; a primeira pasta começa no deslocamento 0 do arquivo em 27/27 índices.
- Grupos de pastas duplicadas exatas: 0. Grupos de colisão de sufixo: 210 (tamanhos de grupo 2→4,
  9→147, 10→2, 18→29, 29→28). Oito árvores com prefixo de idioma (`___English` … `___T_Chinese`)
  têm 73 pastas cada. 1,239 nomes de arquivo ocorrem em mais de uma pasta (o mais frequente
  `winmes.csv`, 224).
- O `field0` das entradas (sempre 0) e o `field4` (frequentemente um tamanho de superfície DDS)
  permanecem não interpretados.

## Nosso leitor e suas verificações extras

`src/uni2_mod_doc/archive.py` implementa o mesmo layout de cabeçalho, pasta e entrada, mais
verificações que o UNI2-IM não realiza:

- Limite de índice de 32 MiB, limite de pastas de 20,000, limite de arquivos de 200,000 (mesmas
  constantes da fonte).
- Os valores `entry_count` das pastas devem somar o `file_count` do cabeçalho (caso contrário,
  erro `archive_integrity`).
- O parsing deve consumir o arquivo exatamente; bytes excedentes são rejeitados.
- O arquivo referenciado deve existir; toda entrada deve satisfazer
  `offset + size <= archive_size` (caso contrário, erro `entry_out_of_bounds`).
- Nomes de arquivo e de índice devem ser nomes ASCII imprimíveis simples, sem separadores,
  dois-pontos de unidade ou `.`/`..`; isso é mais rigoroso que a verificação de nome imprimível do
  UNI2-IM.
- A extração recusa entradas com nome vazio ou tamanho zero (o UNI2-IM as ignora), recusa
  sobrescrever sem `--force`, recusa gravar sobre o arquivo de origem e grava por um arquivo
  temporário `.part` com `os.replace`.
- `extract-path` normaliza `/` para `\`, rejeita caminhos absolutos, dois-pontos de unidade,
  caracteres de controle, segmentos vazios e segmentos `.`/`..`, e busca índices válidos em ordem
  alfabética de nome de arquivo de índice. Não afirma reproduzir a ordem global de pastas do
  UNI2-IM entre arquivos.

## Comandos

```bash
# Validate every index in a d/ directory (read-only)
uni2-mod-doc archive scan "/path/to/game/d"
uni2-mod-doc archive scan "/path/to/game/d" --json --indexes

# Optional: omit d_dir after setting UNI2_GAME_DIR (see .env.example)
uni2-mod-doc archive scan --json --indexes
uni2-mod-doc archive extract-path 'grpdat/Announce/round_d00.pat' /tmp/uni2/round_d00.pat

# Inspect one index
uni2-mod-doc archive info "/path/to/game/d/<index-file>"
uni2-mod-doc archive info "/path/to/game/d/<index-file>" --entries --json
uni2-mod-doc archive list "/path/to/game/d/<index-file>" --folder 'grpdat\System'

# Extract one entry to an explicit path outside the repository
uni2-mod-doc archive extract "/path/to/game/d/<index-file>" 'grpdat\System' sys_combo00.pat /tmp/uni2/sys_combo00.pat
uni2-mod-doc archive extract-path "/path/to/game/d" 'grpdat/Announce/round_d00.pat' /tmp/uni2/round_d00.pat
```

A extração imprime os bytes gravados e o SHA-256 da entrada extraída. As saídas são assets do jogo:
mantenha-as fora do repositório.

## Limites e questões em aberto

- As relações aritméticas para o dword de cabeçalho +8 e os dwords de pasta +4/+8 são
  **CONFIRMED** para os 27 índices instalados; seus significados pretendidos permanecem **UNKNOWN**
  (Q-12). Os campos `field0`/`field4` das entradas permanecem não interpretados.
- A variante de entrada de 64 bytes é aceita pela fonte, mas não foi observada no jogo instalado.
- A busca de pasta por sufixo pode corresponder a uma pasta diferente se o nome de uma pasta for
  sufixo de outra; 210 grupos de colisão de sufixo foram observados e o impacto prático é
  **UNKNOWN** (Q-13).
- Casos extremos do sistema de arquivos insensível a maiúsculas/minúsculas do Windows e outras
  builds do jogo não foram testados.

## Fontes

- `src/Game/Files/GameArchive.cpp:13-331` (commit do UNI2-IM `0fb16f9d...`)
- `docs/research/evidence-log.md` E-002, E-003, E-010
- `schemas/resource-formats/data-archive-index.json`
