# Arquivos de paleta (`.pal`)

**Status: UNKNOWN.** Arquivos `.pal` existem nos arquivos do jogo instalado. Um levantamento
somente leitura da 0.4.0 registrou tamanhos fixos, valores de cabeçalho, estrutura de blocos e uma
correlação com as paletas PNG `BasePals` distribuídas (E-014), mas o formato completo e a semântica
de runtime **não** foram verificados. Os recursos de paleta do UNI2-IM e os assets `BasePals`
baseados em PNG são separados do formato `.pal` do jogo e não devem ser usados para inferi-lo. A
entrada do registro permanece `unknown` sem ferramentas.

- Metadados do registro: [`pal.json`](../../../schemas/resource-formats/pal.json)
- Ferramentas: nenhuma (sem parser, validador, extrator ou escritor).

## Observações estruturais (E-014)

- **114** entradas de arquivo terminam em `.pal`; todo arquivo tem **133,136 bytes** com cabeçalho
  `(65535, 1, 0, 130)` (quatro u32/valores little-endian conforme observado) e **130 blocos de
  1,024 bytes**; 14,820/14,820 blocos são não zero.
- Cada bloco contém 256 entradas de quatro bytes; o alpha é 255 em todas as entradas.
- Existem 29 grupos únicos de SHA-256 (28 grupos de 4 cópias mais `chr027_p1` em 2 cópias).
  Contagens de blocos únicos por arquivo: 40 blocos em 106 arquivos, 67 nos quatro arquivos
  `chr008`, 79 nos quatro arquivos `chr010`. O layout comum da cauda (blocos 0, 1–39, 0) vale em
  106/114 arquivos; as 8 divergências são exatamente os arquivos `chr008`/`chr010` em quatro
  pastas cada.
- **PNGs BasePals:** 30 arquivos (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`),
  88,769–163,665 B, todos 1,500×1,300 indexados de 8 bits (tipo de cor PNG 3), `PLTE` 768 B,
  `tRNS` 1 B (`00`), 256 índices distintos, zero erros de CRC. Chunks: `IHDR` 30, `sBIT` 26,
  `PLTE` 30, `tRNS` 30, `pHYs` 29, `iTXt` 3, `IDAT` 429, `eXIf` 3, `IEND` 30; `pHYs` 3780×3780
  unidade 1 em 29 arquivos, `sBIT` `(8,8,8)` em 26, `iTXt` em `chr000`/`chr007`/`chr020`, `eXIf`
  14 B em 3.
- O RGB do bloco 0 coincide com as entradas RGB de `PLTE` do PNG em todos os 30 PNGs. Esta é
  apenas uma **correlação observada**; não prova como a engine ou o UNI2-IM usa qualquer dos
  arquivos.
- Código-fonte do UNI2-IM: `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`;
  `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`.
  `PngPalette::Write` não tem chamadores na árvore fixada; `Recolour` é chamado apenas de
  `PaletteWindow.cpp:105` e `Read` de `PaletteWindow.cpp:1238`. O módulo `Palettes` é descrito
  como "Custom palettes, the colour editor and sharing palettes online"
  (`src/Core/Config/FeatureCatalog.cpp:12`).
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270` define o **formato `.pal` próprio do
  UNI2-IM** e não deve ser equiparado às entradas `.pal` do jogo.
- `wiki/Palettes.md` afirma que `.pal` é o formato do próprio jogo "the one Hantei-kun writes"
  (afirmação documental, não verificada de forma independente).

## O que não se sabe

- Revisão, mapeamento de traje/slot, o que cada bloco/entrada codifica e como o jogo associa
  arquivos `.pal` a personagens, trajes ou efeitos; se algum valor além do alpha é opaco.
- O protocolo de compartilhamento de paletas e como o editor de paletas do UNI2-IM
  armazena/carrega/compartilha dados em runtime.
- Se as diferenças de layout de cauda de `chr008`/`chr010` refletem blocos adicionais ou outra
  variante de layout.
- Se um `.pal` modificado seria aceito pelo jogo.

## Trabalho restante (somente leitura)

1. Auditar os chamadores de `PaletteMemory`, `PaletteFile.cpp` e `PaletteWindow.cpp`, citando
   linhas exatas; manter o formato `.pal` próprio do UNI2-IM separado das entradas `.pal` do jogo.
2. Correlacionar grupos `.pal` com outros recursos de personagem sem commitar payloads.
3. Tratar o Hantei-kun apenas como pista até sua licença ser confirmada; não importar seu código
   ou dados.
4. Questões de slot/traje em runtime e aceitação de modificações exigem testes controlados no
   jogo fora do kit somente leitura deste repositório.

Acompanhado como Q-05 e Q-10 em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003, E-014
- `src/Core/Config/FeatureCatalog.cpp:12`
- `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`
- `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270`
- `wiki/Palettes.md` (afirmação documental)
- `schemas/resource-formats/pal.json`
