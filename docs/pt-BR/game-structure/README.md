# Estrutura do jogo

Esta página registra o que foi observado na instalação de pesquisa de UNDER NIGHT IN-BIRTH II
Sys:Celes na Steam. Todas as observações são **CONFIRMED (game)** e estão registradas em
[evidence-log.md](../research/evidence-log.md) E-002 e E-003.

## Metadados da instalação

| Item | Valor |
|---|---|
| Steam app ID | `2076010` |
| Manifesto | `appmanifest_2076010.acf` |
| `buildid` | `26038165` |
| `StateFlags` | `4` |
| `SizeOnDisk` | `16,468,879,529` bytes |
| Executável do jogo | `uni2.exe` |
| Tamanho de `uni2.exe` | `6,921,216` bytes |
| SHA-256 de `uni2.exe` | `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba` |
| PE machine | `0x14c` (x86, 32 bits) |
| PE TimeDateStamp | `0x6ad1f4af` |
| PE SizeOfImage | `0x44e5000` |

O TimeDateStamp e o SizeOfImage correspondem às constantes de jogo suportadas pelo UNI2-IM para
"Ver.0.10.0": `UNI2_IM_SUPPORTED_GAME_VERSION`, `UNI2_IM_SUPPORTED_GAME_STAMP 0x6ad1f4af` e
`UNI2_IM_SUPPORTED_GAME_IMAGE_SIZE 0x44e5000` (`src/Core/info.h:17-19`). Isso vincula a versão fixada
do UNI2-IM (1.1.4) à build instalada do jogo.

## Layout da raiz do jogo

Listagem da raiz no momento da pesquisa:

```text
Movie/
Save/
UNI2-IM/                 UNI2-IM state folder (installed mod)
UNI2IMUpdater.exe
UNI2IMUpdater.exe.old
UNI2ModLoader.exe
d/                       data archives and index files
dinput8.dll              UNI2-IM core (DLL proxy)
opencode.json            research-tool artefact (not part of the game)
steam_api.dll
uni2.exe
```

- **Não há diretório `bg/` solto** na raiz do jogo. Arquivos de palco vivem nos arquivos `d/`.
- `uni2.exe` é pequeno porque os recursos do jogo estão em `d/`; isso é esperado, não é uma
  instalação incompleta.
- `dinput8.dll`, `UNI2ModLoader.exe` e `UNI2IMUpdater.exe` são arquivos do UNI2-IM, não do jogo. O
  estado do UNI2-IM vive sob `UNI2-IM/` (`Config/`, `Data/`, `Assets/`, `Addons/`, `Packs/`,
  `Shaders/`, `Cache/`, `Updater/` conforme usados). Veja
  [improvement-mod/overview.md](../improvement-mod/overview.md).

## A pasta `d/`

`d/` guarda os dados do jogo. Ela contém 27 **arquivos de índice** e 27 arquivos de dados
correspondentes com names embaralhados, além de 84 outros arquivos que o scanner pula (por exemplo,
arquivos de dados não são índices; ambos vivem lado a lado em `d/`). O layout de um arquivo de
índice está documentado em [formats/data-archive-index.md](../formats/data-archive-index.md).

Resumo da varredura (`uni2-mod-doc archive scan <d_dir>`, E-003):

| Métrica | Valor |
|---|---|
| Arquivos em `d/` | 111 |
| Total de bytes | 16,262,962,472 |
| Índices encontrados | 27 |
| Índices válidos | 27 |
| Arquivos não-índice ignorados | 84 |
| Pastas | 1,126 |
| Entradas | 20,188 |
| Bytes de entrada declarados | 16,092,311,770 |
| Tamanhos de registro de entrada | somente 80 bytes |
| Tamanhos de arquivo de índice | 272 – 574,128 bytes |
| Erros / avisos | 0 / 0 |

Todo arquivo referenciado existe, toda entrada está dentro de seu arquivo e todo índice satisfaz a
equação exata de tamanho. A linha de log do UNI2-IM ("1126 folder(s) across 27 archive(s)")
concorda.

### Pastas de nível superior (primeiro segmento do caminho)

| Pasta | Entradas | Pasta | Entradas |
|---|---:|---|---:|
| `se` | 11,908 | `___S_Chinese` | 318 |
| `grpdat` | 3,196 | `___T_Chinese` | 297 |
| `BattleRes` | 1,037 | `___Korean` | 289 |
| `bg` | 899 | `___German` | 264 |
| `data` | 773 | `___Spanish` | 264 |
| `___Italian` | 264 | `___French` | 264 |
| `System` | 98 | `Shader` | 25 |
| `script` | 17 | `DLC` | 14 |
| `Bgm` | 1 | `Movie` | 1 |

As árvores `___*` são recursos específicos de idioma. As contagens acima são entradas, não bytes.

### Entradas por extensão

| Extensão | Contagem | Extensão | Contagem | Extensão | Contagem |
|---|---:|---|---:|---|---:|
| `.wav` | 11,907 | `.pat` | 591 | `.bin` | 29 |
| `.dds` | 2,809 | `.lst` | 170 | `.json` | 29 |
| `.csv` | 1,785 | `.ha6` | 143 | `.png` | 12 |
| `.dat` | 1,340 | `.pal` | 114 | `.fbx` | 7 |
| `.txt` | 924 | `.cg` | 112 | | |
| | | `.img` | 84 | | |
| | | `.bmp` | 56 | | |
| | | `.ini` | 43 | | |
| | | `.fnt` | 33 | | |

As extensões descrevem apenas nomes; elas não estabelecem o formato interno de um arquivo. As
inspeções somente leitura da 0.4.0 registraram estrutura agregada para `.wav` (11,907 arquivos
RIFF/WAVE PCM), `.dds` (2,809 arquivos soltos), `.pat` (todos os 591 analisados com 0 problemas),
`.cg` (112 arquivos `BMP Cutter3`), `.img` (84 cabeçalhos de cinco i32), `.ha6` (143 arquivos que
compartilham um prefixo de 49 bytes), `.pal` (114 arquivos de 133,136 B), `.lst`/`.csv`/`.txt` e
diretórios de palco fbxex (E-010–E-020). Entradas `.dds` incluem atlas PAT e texturas soltas; sete
entradas `.fbx` são FBX ASCII, não Kaydara binário. Essas observações não são parsers nem
afirmações de runtime; veja [research-status.md](../research/research-status.md).

### Entradas de palco

Nomes de entrada relacionados a palco encontrados sob `bg` incluem `bg.fbx.bin`, `bg.fbx`,
`bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` e `BgList_str.txt`. As sete entradas
`.fbx` estão sob `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` e
`bg\bg090`. Veja [stages/README.md](../stages/README.md) e
[formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md).

### Correlações de campos de índice

Registradas a partir de todos os 27 índices (E-003, E-010):

- Dword do cabeçalho em +8 é igual ao tamanho do arquivo referenciado e à soma dos tamanhos das
  entradas em 27/27 índices.
- Dword de pasta em +4 é igual à contagem cumulativa de entradas antes da pasta em 1,126/1,126
  pastas.
- Dword de pasta em +8 segue a recorrência de deslocamento cumulativo em 1,126/1,126 pastas.
- Regiões de entradas de pasta são contíguas a partir do deslocamento 0 do arquivo sem
  lacunas/sobreposições; há 0 grupos de pastas duplicadas exatas, 210 grupos de colisão de sufixo
  e 1,239 nomes de arquivo repetidos entre pastas (mais frequente `winmes.csv`, 224 ocorrências).
  Oito árvores com prefixo de idioma têm 73 pastas cada.
- `field0` da entrada é sempre 0 nas 20,188 entradas do jogo instalado; `field4` muitas vezes é o
  tamanho da superfície DDS (por exemplo 4,194,432 aparece 706 vezes e 262,272 aparece 180 vezes).

A semântica pretendida desses campos e por que existem colisões de sufixo é **UNKNOWN** (Q-12,
Q-13). A ferramenta de arquivos os preserva na saída JSON para correlação futura.

## Lendo o jogo com segurança

Use o kit somente leitura para inspecionar a instalação:

```bash
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive list "/path/to/game/d/<index-file>" --folder 'grpdat\System'

# Optional: copy .env.example to .env, set UNI2_GAME_DIR, source it, then omit d_dir
uni2-mod-doc archive scan --json
```

Nunca grave na pasta do jogo durante a pesquisa. Arquivos extraídos são assets do jogo e devem
ficar fora deste repositório; veja [extraction/README.md](../extraction/README.md).

## O que não é coberto

- Outras builds, plataformas ou idiomas do jogo (apenas uma instalação da Steam foi examinada).
- Comportamento de runtime específico do Windows, arquivos de save e arquivos de replay.
- Significado de `.ha6`, `.pal`, `.cg`, `.dat`, `.img` ou outros formatos não listados no registro.
- Como a engine do jogo carrega ou renderiza esses recursos.

## Fontes

- `docs/research/evidence-log.md` E-002, E-003
- `src/Core/info.h:17-19` (UNI2-IM)
- `src/Game/Files/GameArchive.cpp:13-331` (UNI2-IM)
