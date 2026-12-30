# Contêiner de modelo de palco (`bg.fbx.bin` / `fbxex`)

**Status: UNKNOWN.** A wiki do UNI2-IM descreve modelos de palco como arquivos `bg.fbx.bin` em um
contêiner French-Bread chamado `fbxex`. Este projeto observou os nomes de entradas relacionados a
palcos nos arquivos instalados, mas **não** verificou de forma independente o layout do contêiner
nem qualquer caminho de conversão.

- Metadados do registro: [`fbxex-stage-model.json`](../../../schemas/resource-formats/fbxex-stage-model.json)
- Ferramentas: nenhuma (sem parser, validador, extrator ou conversor).

## O que a wiki do UNI2-IM afirma (apenas afirmação documental)

De `wiki/Stage-models.md` no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`:

- Um palco é uma pasta `bg\bgNNN` com arquivos soltos: `bg.fbx.bin` (modelo 3D no contêiner
  `fbxex`), texturas `*.dds` (DXT1/DXT3/DXT5, sem mipmaps), `object.txt` (camada de objetos 2D),
  `*.pat` (folha de sprites), `stage_color.img` e arquivos relacionados.
- A página descreve blocos `fbxex` (textura, material, nó, anime), um formato de vértice e trilhas
  de animação, e diz que o mod consegue reconstruir os palcos distribuídos byte a byte.

Nenhum desses detalhes foi verificado por este projeto. Eles são registrados como pistas e como
uma questão de pesquisa (Q-07), não como fatos.

## O que está confirmado no jogo instalado

Do inventário de `d/` ([evidence-log.md](../research/evidence-log.md) E-002, E-003):

- **Não há diretório `bg/` solto** na raiz do jogo; arquivos de palco são entradas dentro dos
  arquivos de `d/`.
- A pasta de nível superior `bg` contém **899** entradas de arquivo.
- Nomes de entradas relacionados a palcos encontrados nos arquivos incluem `bg.fbx.bin`, `bg.fbx`,
  `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` e `BgList_str.txt`.
- **7** entradas de arquivo terminam em `.fbx`, sob `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`,
  `bg\bg027`, `bg\bg028` e `bg\bg090`.

**Nota de discrepância:** a afirmação da wiki de que "palco é uma pasta solta `bg\bgNNN`" descreve,
no máximo, um layout de substituição de mod (`UNI2-IM\Mods\bg\bgNNN` ou um pack) ou uma cópia de
trabalho extraída; no jogo instalado os arquivos são entradas de arquivo. Veja D-12 em
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## O que não se sabe

- Se a descrição de `fbxex` na wiki corresponde aos bytes reais de `bg.fbx.bin`.
- Cabeçalho/magic do contêiner, diretório de blocos, versionamento, endianness, compressão.
- Layouts de vértice/índice/material/textura/animação e como `bg.fbx`, `bg.fbx.json` e `object.txt`
  se relacionam com `bg.fbx.bin`.
- Se as entradas `.fbx` são FBX padrão ou outro formato da engine.
- Formatos de textura das entradas `.dds` de palco (os atlas PAT documentados em [dds.md](dds.md)
  são um conjunto de evidências diferente).
- Qualquer aceitação em runtime de um modelo reconstruído.

## Como investigar (planejado, somente leitura)

1. Extraia algumas entradas `bg.fbx.bin` e `.fbx` em modo somente leitura para um diretório
   temporário; registre tamanhos e hashes (apenas agregados).
2. Verifique os primeiros bytes em busca do magic `fbxex` e compare contagens/tamanhos de blocos
   com a descrição da wiki.
3. Inspecione `object.txt` e `bg.fbx.json` como texto para entender referências a `.pat` e `.dds`.
4. Somente se o layout for verificado em vários palcos devem ser atualizados uma página de formato,
   a confiança no registro e um parser.

Registrado como Q-07 em [open-questions.md](../research/open-questions.md). Para o tratamento
próprio de palcos no UNI2-IM, veja [stages/README.md](../stages/README.md).

## Fontes

- `wiki/Stage-models.md` (afirmação documental)
- `docs/research/evidence-log.md` E-002, E-003
- `schemas/resource-formats/fbxex-stage-model.json`
