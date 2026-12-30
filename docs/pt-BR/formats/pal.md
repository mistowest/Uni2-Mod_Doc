# Arquivos de paleta (`.pal`)

**Status: UNKNOWN.** Arquivos `.pal` existem nos arquivos do jogo instalado, mas seu layout
binário não foi verificado por este projeto. O UNI2-IM possui recursos relacionados a paletas e
assets `BasePals` baseados em PNG; eles são separados do formato de arquivo `.pal` e não devem ser
usados para inferi-lo.

- Metadados do registro: [`pal.json`](../../../schemas/resource-formats/pal.json)
- Ferramentas: nenhuma (sem parser, validador, extrator ou escritor).

## O que está confirmado

- O inventário instalado de `d/` conta **114** entradas de arquivo terminadas em `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- O `FeatureCatalog` do UNI2-IM inclui um módulo `Palettes` descrito como "Custom palettes, the
  colour editor and sharing palettes online" (`src/Core/Config/FeatureCatalog.cpp:12`). É um
  recurso de mod em runtime, não uma especificação do formato binário `.pal`.
- O UNI2-IM carrega arquivos PNG de `BasePals\` usando nomenclatura de
  personagem/conjunto/revisão (`src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`); veja
  [asset-packs.md](../improvement-mod/asset-packs.md). Esses PNGs são uma convenção de asset de
  mod e não são evidência sobre `.pal`.
- `wiki/Palettes.md` afirma que `.pal` é o formato próprio do jogo "the one Hantei-kun writes"
  (afirmação documental, não verificada de forma independente).

## O que não se sabe

- Cabeçalho/magic, codificação das entradas de paleta (RGB/RGBA/profundidade de bits), ordenação,
  mapeamento por personagem, estrutura de bancos, compressão ou criptografia.
- Como o jogo associa arquivos `.pal` a personagens, trajes ou efeitos.
- Como o editor de paletas do UNI2-IM armazena e compartilha paletas em runtime (seu código-fonte
  não foi auditado para esta base).
- Se um `.pal` modificado seria aceito pelo jogo.

## Como investigar (planejado, somente leitura)

1. Extraia algumas entradas `.pal` em modo somente leitura para um diretório temporário; registre
   tamanhos e hashes (apenas agregados).
2. Compare arquivos entre personagens/paletas para encontrar registros de tamanho fixo, cabeçalhos
   e intervalos de valores.
3. Leia o código de paletas do UNI2-IM (`PaletteMemory` e arquivos relacionados) para ver o que
   ele realmente lê ou grava; cite as linhas exatas.
4. Trate o Hantei-kun apenas como pista até que sua licença seja confirmada; não importe seu código
   ou dados.

Registrado como Q-05 em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:12`
- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`
- `wiki/Palettes.md` (afirmação documental)
- `schemas/resource-formats/pal.json`
