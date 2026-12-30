# Palcos

Arquivos de palco vivem nos arquivos `d/` sob `bg\bgNNN`. O UNI2-IM tem um módulo `Stages`, um
pacote de cards de palco e sobrescritas da lista de palcos. O contêiner de modelos 3D
(`fbxex` / `bg.fbx.bin`) é **UNKNOWN** (apenas observações estruturais; sem parser/ferramentas), e
a semântica de runtime de `.img` não foi verificada.

## O que está confirmado

### Inventário do jogo e levantamentos estruturais

De [evidence-log.md](../research/evidence-log.md) E-002, E-003 e dos levantamentos 0.4.0:

- A pasta de nível superior `bg` contém **899** entradas de arquivo.
- **Não há diretório `bg/` solto** na raiz do jogo; arquivos de palco são entradas de arquivo.
- Nomes de entrada relacionados a palco observados: `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`,
  `object.txt`, `stage_color.img`, `BgList.txt`, `BgList_str.txt`.
- **7** entradas de arquivo terminam em `.fbx`: sob `bg\bg020`, `bg\bg021`, `bg\bg022`,
  `bg\bg023`, `bg\bg027`, `bg\bg028`, `bg\bg090`. Todos os sete são FBX ASCII (prefixo
  `; FBX 6.0`/`7.0`), não FBX binário Kaydara (E-017).
- **29** diretórios de palco (`bg001`–`bg028`, `bg090`) contêm `bg.fbx.bin` e `bg.fbx.json`.
  Todos os 29 binários começam com `fbxex\0\0\0` + 8 bytes zero, contêm 4 blocos e são analisados
  sem problemas no levantamento externo; contagens/ordem/nomes de textura/tipos de nó/blend/alfa/
  quadros de animação coincidem com o JSON em 29/29 (valores float de material coincidem até o
  arredondamento decimal do JSON em 6 palcos). Totais: 691 texturas, 5.516 materiais, 6.634 nós,
  1.425.937 quadros de animação, 5.325 malhas, 2.562.679 vértices. Esta é uma verificação
  estrutural, **não** uma reconstrução independente byte a byte (E-017).
- Arquivos de diretórios de palco incluem 735 `.dds` (DXT1 443, DXT5 270, DXT3 22; nenhum DDS de
  palco tem `mipmap_count > 1`), 81 `.img`, 4 `.pat`, 5 `.txt`, 2 `.png` (E-016, E-017).
- **84 entradas `.img`** (2.197.160 B) começam todas com cinco i32 LE `(0, 7, 2, dword3, dword4)`;
  o comprimento do payload `20 + dword3*dword4*4` coincide em 84/84. 81 arquivos estão em 27
  diretórios de palco (três por palco: `stage_bokashi_alpha.img`, `stage_color.img`,
  `stage_specular.img`); `bg027` e `bg028` têm `bg.fbx.bin` mas nenhum `.img`; `bg\bg65535` tem
  três `.img` e nenhum `bg.fbx.bin`/`bg.fbx.json`. O `StageArchive.cpp:67-72` do UNI2-IM verifica
  os primeiros 8 bytes como magic (`"\0\0\0\0\x07\0\0\0"`); o significado em runtime dos dwords de
  tamanho e dos pixels é **UNKNOWN** (E-018, Q-15).
- Nenhum parser ou escritor de palco é fornecido por este kit; os metadados de registro de
  `bg.fbx.bin`/`fbxex` continuam `unknown` com ferramentas vazias (Q-07).

### Código-fonte do UNI2-IM

- **Módulo `Stages`:** "Added and hidden stages, stage cards and the random stage pick."
  (`src/Core/Config/FeatureCatalog.cpp:13`). Padrão de reparo 0; padrão de instalação nova 1
  (`src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`). Suprimido pelo modo
  streamer (`src/Core/Config/Features.cpp:22`).
- **Camadas de File Mod:** quando `Stages` está carregado, `BgListOverride::Layer` contribui com
  uma sobrescrita da lista de palcos, e `ModPacks` adiciona uma camada de sobrescrita de BGM/elenco
  de personagens (`src/Game/Files/ModFiles.cpp:511-518`). O `UNI2-IM\Mods` do usuário fica acima
  dos pacotes de mod (`ModFiles.cpp:484-530`).
- **Pacote de assets StageIcons:** `src/Game/Stages/StageIcons.cpp:21-30,91-177` carrega
  exatamente `StageIcons\stage-icons.pack` de `UNI2-IM\Assets` ou dos add-ons ativados (senão um
  recurso `STAGEICONS` embutido). O arquivo começa com magic `SICN`, versão 1, um stamp em +8, uma
  contagem em +12, e entradas de card com comprimento de chave de 1 byte + chave + offset `uint32`
  + tamanho `uint32`. Veja [asset-packs.md](../improvement-mod/asset-packs.md).
- **Descrição do wiki para modelos de palco:** `wiki/Stage-models.md` descreve `bg.fbx.bin` em um
  contêiner `fbxex`, texturas `.dds`, `object.txt` e arquivos `.pat`. As partes estruturais estão
  confirmadas acima; o comportamento de conversão/runtime continua sendo uma afirmação de
  documentação. Veja [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md) e D-12.

### Afirmações do wiki do UNI2-IM (apenas documentação)

De `wiki/Stages.md` e `wiki/Stage-models.md` no commit fixado:

- O seletor de palco é construído a partir de `BgSelectList` em `BgList.txt`; dois palcos
  distribuídos estão ocultos e podem ser ativados pelo mod.
- Ambas as abas gravam em `UNI2-IM\Mods\bg`; o jogo lê sua lista de palcos uma vez na inicialização,
  então mudanças exigem reinício.
- Um palco é uma pasta `bg\bgNNN` com arquivos soltos (`bg.fbx.bin`, `*.dds`, `object.txt`, `*.pat`,
  `stage_color.img`).

A expressão "pasta solta" conflita com o layout instalado (entradas de arquivo em `d/`); ela se
aplica no máximo a pastas de overlay de mod ou cópias extraídas (D-12). A afirmação do wiki de
"28 palcos distribuídos" também não coincide com os 29 diretórios com `bg.fbx.bin` (incluindo
`bg090`). Essas afirmações não foram testadas em runtime aqui.

## O que não se sabe

- O comportamento de conversão/runtime de `fbxex` / `bg.fbx.bin` (Q-07), incluindo 39 entradas de
  textura e 204 referências de textura de material que não nomeiam arquivos de palco.
- O que `bg.fbx`, `bg.fbx.json`, `object.txt`, `BgList.txt` e `BgList_str.txt` significam além da
  concordância estrutural do JSON; semântica de tamanho/pixel de `.img` (Q-15).
- Se um modelo de palco ou lista de palcos reconstruído seria aceito pelo jogo.

## Trabalhando com arquivos de palco hoje

```bash
# Locate stage entries via the scan JSON
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json

# Extract one entry (example virtual path; verify against the scan first)
uni2-mod-doc archive extract-path "/path/to/game/d" 'bg/bg028/bg.fbx.bin' /tmp/uni2/bg.fbx.bin
```

Com `UNI2_GAME_DIR` definido (veja `.env.example`), omita o argumento `d/`. A extração é uma cópia
de bytes; mantenha assets de palco fora do repositório. Não há parser de modelo de palco,
conversor, editor de lista de palcos nem repacker neste kit de ferramentas.

## Fontes

- `docs/research/evidence-log.md` E-002, E-003, E-016, E-017, E-018, E-020
- `src/Core/Config/FeatureCatalog.cpp:13`; `src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`
- `src/Core/Config/Features.cpp:22`
- `src/Game/Files/ModFiles.cpp:484-530`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `src/Game/Stages/StageArchive.cpp:67-72,101-112,270-315,1879-1893`
- `wiki/Stages.md`, `wiki/Stage-models.md` (afirmações de documentação)
- [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
