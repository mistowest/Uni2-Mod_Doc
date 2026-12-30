# Paletas

O material relacionado a paletas em UNI2 se divide em dois tópicos separados: os arquivos `.pal`
do jogo (formato **UNKNOWN**) e os recursos de paleta do UNI2-IM e os assets `BasePals` baseados
em PNG (comportamento de mod confirmado no código-fonte). Não use um para inferir o outro.

## Arquivos `.pal` no jogo

- **Status:** UNKNOWN.
- O inventário instalado de `d/` conta **114** entradas de arquivo terminando em `.pal`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- Nenhum layout, cabeçalho, codificação de entrada ou relação com personagens/fantasias foi
  verificado.
- Não existe parser, extrator ou escritor neste kit de ferramentas.
- Esboço de formato: [formats/pal.md](../formats/pal.md).

O wiki do UNI2-IM diz que `.pal` é o formato do jogo escrito pelo Hantei-kun
(`wiki/Palettes.md`, afirmação de documentação). O Hantei-kun é tratado apenas como pista da
comunidade; sua licença não foi confirmada e nenhum código ou dado foi importado.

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
- **O que os PNGs de BasePals contêm** (layout da folha, amostras de cor, miniaturas) é
  **UNKNOWN** (Q-10).
- **O código de memória/editor de paletas em runtime** não foi auditado para esta fundação; apenas
  a entrada do catálogo de módulos e o consumidor de BasePals foram verificados.

## Questões abertas

- Q-05: Qual é o layout binário de `.pal`?
- Q-10: O que são as folhas PNG de `BasePals` e como se relacionam com as paletas?
- Como funciona o compartilhamento online de paletas (protocolo, formato de dados, quais caminhos
  de código do módulo)?

Ambas são acompanhadas em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:12`; `src/Core/Config/settings.def:291`; `src/Core/Config/default_ini.h:215`
- `src/Core/Config/Features.cpp:21`
- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105`
- `wiki/Palettes.md` (afirmação de documentação)
- `schemas/resource-formats/pal.json`
