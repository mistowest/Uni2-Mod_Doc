# Palcos

Arquivos de palco vivem nos arquivos `d/` sob `bg\bgNNN`. O UNI2-IM tem um módulo `Stages`, um
pacote de cards de palco e sobrescritas da lista de palcos. O contêiner de modelos 3D
(`fbxex` / `bg.fbx.bin`) é **UNKNOWN** aqui.

## O que está confirmado

### Inventário do jogo

De [evidence-log.md](../research/evidence-log.md) E-002, E-003:

- A pasta de nível superior `bg` contém **899** entradas de arquivo.
- **Não há diretório `bg/` solto** na raiz do jogo; arquivos de palco são entradas de arquivo.
- Nomes de entrada relacionados a palco observados: `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`,
  `object.txt`, `stage_color.img`, `BgList.txt`, `BgList_str.txt`.
- **7** entradas de arquivo terminam em `.fbx`: sob `bg\bg020`, `bg\bg021`, `bg\bg022`,
  `bg\bg023`, `bg\bg027`, `bg\bg028`, `bg\bg090`.
- Nenhum conteúdo de arquivo de palco foi analisado por este projeto; os layouts de `bg.fbx.bin` e
  `.fbx` são **UNKNOWN** (Q-07).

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
  contêiner `fbxex`, texturas `.dds`, `object.txt` e arquivos `.pat`. É apenas uma afirmação de
  documentação; veja [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md).

### Afirmações do wiki do UNI2-IM (apenas documentação)

De `wiki/Stages.md` e `wiki/Stage-models.md` no commit fixado:

- O seletor de palco é construído a partir de `BgSelectList` em `BgList.txt`; dois palcos
  distribuídos estão ocultos e podem ser ativados pelo mod.
- Ambas as abas gravam em `UNI2-IM\Mods\bg`; o jogo lê sua lista de palcos uma vez na inicialização,
  então mudanças exigem reinício.
- Um palco é uma pasta `bg\bgNNN` com arquivos soltos (`bg.fbx.bin`, `*.dds`, `object.txt`, `*.pat`,
  `stage_color.img`).

A expressão "pasta solta" conflita com o layout instalado (entradas de arquivo em `d/`); ela se
aplica no máximo a pastas de overlay de mod ou cópias extraídas (D-12). Essas afirmações não foram
testadas em runtime aqui.

## O que não se sabe

- O layout e a conversão do contêiner `fbxex` / `bg.fbx.bin` (Q-07).
- O que `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` e `BgList_str.txt`
  contêm e como se referenciam.
- Formatos de textura usados pelas entradas `.dds` de palco (o DDS de atlas de PAT é um conjunto
  de evidências separado).
- Se um modelo de palco ou lista de palcos reconstruído seria aceito pelo jogo.

## Trabalhando com arquivos de palco hoje

```bash
# Locate stage entries via the scan JSON
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json

# Extract one entry (example virtual path; verify against the scan first)
uni2-mod-doc archive extract-path "/path/to/game/d" 'bg/bg028/bg.fbx.bin' /tmp/uni2/bg.fbx.bin
```

A extração é uma cópia de bytes; mantenha assets de palco fora do repositório. Não há parser de
modelo de palco, conversor, editor de lista de palcos nem repacker neste kit de ferramentas.

## Fontes

- `docs/research/evidence-log.md` E-002, E-003
- `src/Core/Config/FeatureCatalog.cpp:13`; `src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`
- `src/Core/Config/Features.cpp:22`
- `src/Game/Files/ModFiles.cpp:484-530`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `wiki/Stages.md`, `wiki/Stage-models.md` (afirmações de documentação)
- [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
