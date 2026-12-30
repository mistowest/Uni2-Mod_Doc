# Paletas

O material relacionado a paletas em UNI2 se divide em dois tópicos separados: os arquivos `.pal`
do jogo (formato **UNKNOWN**) e os recursos de paleta do UNI2-IM e os assets `BasePals` baseados
em PNG (comportamento de mod confirmado no código-fonte, com observações estruturais dos PNGs
distribuídos). Não use um para inferir o outro.

## Arquivos `.pal` no jogo

- **Status:** UNKNOWN (apenas observações estruturais; E-014).
- O inventário instalado de `d/` conta **114** entradas de arquivo terminando em `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003). Todo arquivo tem **133.136 B** com
  cabeçalho `(65535, 1, 0, 130)` e **130 blocos de 1.024 B**; 14.820/14.820 blocos são não zero,
  cada bloco tem 256 entradas de quatro bytes com alfa 255, e há 29 grupos SHA-256 únicos. O
  layout comum da cauda (blocos 0, 1–39, 0) vale em 106/114 arquivos; as 8 exceções são os
  arquivos `chr008` (67 blocos únicos) e `chr010` (79), em quatro pastas cada.
- O RGB do bloco 0 coincide com o RGB de `PLTE` dos 30 PNGs `BasePals` distribuídos. É apenas uma
  correlação observada, não prova de como o motor usa `.pal`.
- Não existe parser, extrator ou escritor neste kit de ferramentas; a entrada do registro continua
  `unknown` com ferramentas vazias.
- Esboço de formato: [formats/pal.md](../formats/pal.md).

O wiki do UNI2-IM diz que `.pal` é o formato do jogo escrito pelo Hantei-kun
(`wiki/Palettes.md`, afirmação de documentação). O Hantei-kun é tratado apenas como pista da
comunidade; sua licença não foi confirmada e nenhum código ou dado foi importado.
`src/Palette/PaletteFile.cpp` é o **formato `.pal` do próprio UNI2-IM**, não as entradas `.pal` do
jogo.

## Recursos de paleta do UNI2-IM (confirmados no código-fonte)

- **Módulo:** `Palettes` é um dos 14 módulos de recursos, resumido como "Custom palettes, the
  colour editor and sharing palettes online" (`src/Core/Config/FeatureCatalog.cpp:12`). Seu padrão
  de reparo é `1`; o padrão de instalação nova é `1` (`settings.def:291`; `default_ini.h:215`). Ele
  é suprimido pelo modo streamer (`Features.cpp:21`). Veja
  [modules.md](../improvement-mod/modules.md).
- **Assets BasePals:** o UNI2-IM carrega arquivos PNG de `BasePals\` por número de personagem,
  conjunto e revisão (`src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`):
  - personagem 0–127, conjunto 0–3, revisão 0–3;
  - nomes de arquivo `chrNNN.png`, `chrNNN_v1.png`…, `chrNNN_p1.png`…, `chrNNN_p1_v1.png`…;
  - ordem de busca: `UNI2-IM\Assets\BasePals` → `BasePals` dos add-ons ativados →
    `UNI2-IM\Packs\<folder>\BasePals` → recursos embutidos;
  - nenhuma validação de PNG; os bytes são aceitos como estão e armazenados em cache por busca.
  Os detalhes estão em [asset-packs.md](../improvement-mod/asset-packs.md).
- **Estrutura dos PNGs BasePals distribuídos (E-014):** 30 arquivos (`chr000`–`chr027`,
  `chr027_p1`, `chr027_p1_v1`), 88.769–163.665 B, todos 1.500×1.300 indexados de 8 bits (tipo de
  cor PNG 3), `PLTE` 768 B, `tRNS` 1 B (`00`), 256 índices distintos, zero erros de CRC. Os 29
  chunks `pHYs` são 3780×3780 unidade 1; `sBIT` é `(8,8,8)` em 26; `iTXt` aparece em
  `chr000`/`chr007`/`chr020`; `eXIf` tem 14 B em 3 arquivos.
- **Auditoria da fonte:** `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`.
  `PngPalette::Write` não tem chamadores na árvore fixada; `Recolour` é chamado apenas em
  `PaletteWindow.cpp:105` e `Read` em `PaletteWindow.cpp:1238`.
- **O que os PNGs de BasePals significam** (layout da folha, amostras de cor, miniaturas, efeitos
  em runtime) continua **UNKNOWN** (Q-10); a memória/editor de paletas em runtime e o protocolo de
  compartilhamento online não foram totalmente auditados.

## Questões abertas

- Q-05: Qual é o layout binário de `.pal` e o mapeamento de slot/fantasia em runtime?
- Q-10: O que são as folhas PNG de `BasePals` e como se relacionam com as paletas?
- Como funciona o compartilhamento online de paletas (protocolo, formato de dados, quais caminhos
  de código do módulo)?

Todas são acompanhadas em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003, E-014
- `src/Core/Config/FeatureCatalog.cpp:12`; `src/Core/Config/settings.def:291`; `src/Core/Config/default_ini.h:215`
- `src/Core/Config/Features.cpp:21`
- `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`
- `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`
- `src/Palette/PaletteFile.cpp:1-60,115-180,193-270`
- `wiki/Palettes.md` (afirmação de documentação)
- `schemas/resource-formats/pal.json`
