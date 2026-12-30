# Questões em aberto

O backlog de pesquisa por trás de [ROADMAP.md](../../../ROADMAP.pt-BR.md). Cada questão declara por
que importa, o que se sabe hoje e que evidência a resolveria. Nada aqui é um compromisso de
implementar um escritor ou conversor.

## Q-01 — Quais tags existem em todos os arquivos `.pat`, e o que o `PatReader` pula?

- **Por que importa:** o leitor estrutural espelha a varredura de bytes com ressincronização de
  `PatReader.cpp`. Tags desconhecidas são puladas buscando a próxima tag conhecida, o que pode ocultar
  campos ou seções inteiras. Um censo completo de tags nos diz quanto do formato é realmente
  compreendido.
- **Conhecido:** existem 591 entradas `.pat` nos arquivos instalados; 3 foram examinadas em
  profundidade (`sys_combo00.pat`, `round_d00.pat`, `round_tutorial00.pat`). Todas as três são
  analisadas sem problemas com o subconjunto de tags do `PatReader`.
- **Como resolver:** varredura somente leitura de cada entrada `.pat` (extraída para um diretório
  temporário uma de cada vez), agregando frequências de tags, saltos de ressincronização, contagens de
  problemas, formatos de atlas e modos de armazenamento. Publique apenas contagens agregadas. Depois,
  inspecione arquivos representativos com tags desconhecidas.
- **Critério de conclusão:** relatório de censo no evidence log; toda tag documentada ou listada como
  desconhecida com contagens.

## Q-02 — O que os campos de sprite e part significam em runtime?

- **Por que importa:** as posições dos campos são confirmadas na fonte (`PRXY`, `PRZM`, `PRCL`, `PRPR`,
  `PRAL`, `PRA3`, `PRFL`, `PRRV`, `PRSP`, `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`, `PPPP`,
  `PPJP`), mas seus efeitos (unidades de coordenada, semântica de zoom/rotação, modos de blend,
  prioridade, ordem de desenho, pivot) não foram verificados. Escrever um `.pat` válido exige isso.
- **Conhecido:** o `PatReader` lê e expõe esses campos; `PRA3` lê floats em +8/+12/+16; `PRAL` é um
  único byte; parts têm UV, pivot, tamanho e ID de atlas.
- **Como resolver:** experimentos controlados (alterar um campo em uma cópia de um `.pat` carregado
  pelo jogo via substituição de arquivo do UNI2-IM) com capturas de tela ou logs, ou verificação
  cruzada com outra documentação da engine French-Bread quando as licenças permitirem. Experimentos de
  runtime dentro do jogo permanecem fora do escopo do kit somente leitura deste repositório (execuções
  do Python do Windows sob Wine estão cobertas em E-008, mas nenhum comportamento dentro do jogo foi
  executado).
- **Critério de conclusão:** semântica documentada com evidência experimental por campo, ou status
  UNKNOWN explícito.

## Q-03 — Por que parts referenciam IDs de atlas sem bloco `PGST` no mesmo arquivo?

- **Conhecido:** 9/12/8 parts nos três arquivos amostrados referenciam IDs de atlas não definidos
  naquele arquivo (por exemplo IDs 1, 16, 46–49, 198). Nenhum nome de pattern duplicado; todos os
  sprites referenciam parts existentes.
- **Hipótese (não verificada):** IDs de atlas compartilhados/globais resolvidos em outro lugar pela
  engine.
- **Como resolver:** censo de intervalos de IDs de atlas em todos os arquivos `.pat` e correlação com
  IDs de atlas presentes em outros arquivos ou em código do jogo/patches do UNI2-IM.
- **Critério de conclusão:** explicado ou registrado como observação em aberto.

## Q-04 — Um `.pat` pode ser reconstruído e aceito pelo jogo?

- **Por que importa:** esta é a questão central de reconstrução para sprites e arte de tela.
- **Conhecido:** podemos analisar, decodificar RLE e extrair DDS para o subconjunto verificado. Não
  temos codificador RLE, escritor nem teste de runtime.
- **Pré-requisitos:** Q-01, Q-02, Q-03, mais um codificador RLE verificado contra streams reais, mais
  um teste de round-trip idêntico em bytes em uma amostra de arquivos reais, mais um teste de aceitação
  em runtime.
- **Status:** **não iniciado; condicionado.** Nenhuma reconstrução é afirmada.

## Q-05 — Qual é o layout binário de `.pal`?

- **Por que importa:** existem 114 entradas `.pal`; o UNI2-IM tem recursos de paleta, e sua wiki diz
  que `.pal` é o formato do jogo gravado pelo Hantei-kun.
- **Conhecido:** `.pal` existe nos arquivos; o UNI2-IM também usa folhas PNG `BasePals` (`chrNNN.png`,
  variantes) para seu editor/miniaturas de paletas, que são uma coisa diferente dos arquivos `.pal`.
- **Como resolver:** inspecionar arquivos `.pal` reais em modo somente leitura (tamanhos, cabeçalhos,
  entropia, comparação entre personagens/paletas), inspecionar o código de paletas do UNI2-IM para ver
  o que ele lê/grava e, se necessário, consultar o Hantei-kun após confirmar sua licença. Não inferir
  `.pal` a partir de assets PNG.
- **Critério de conclusão:** layout verificado ou UNKNOWN com observações documentadas.

## Q-06 — O que é `.ha6`?

- **Por que importa:** 143 entradas, muitas sob `data\chrNNN\...`; a wiki do UNI2-IM usa
  `data\chr002\chr002.ha6` como exemplo de arquivo do jogo substituído. Provavelmente são dados de
  personagem ou script, mas isso não foi verificado.
- **Como resolver:** examinar arquivos `.ha6` reais em modo somente leitura (bytes de cabeçalho,
  distribuição de tamanhos, estrutura repetida, relação com tabelas `.csv`/`.txt` e entradas de
  `script\`) e inspecionar patches do UNI2-IM que afetam dados de personagem.
- **Critério de conclusão:** contêiner/formato documentado ou UNKNOWN explícito.

## Q-07 — A descrição de modelo de palco `fbxex` na wiki do UNI2-IM está correta?

- **Por que importa:** `wiki/Stage-models.md` fornece um layout detalhado de contêiner (magic `fbxex`,
  blocos de textura/material/nó/anime, formato de vértice, trilhas de animação) e afirma
  reconstruções byte a byte. Se for exato, é um ativo importante para a pesquisa de palcos; se não,
  os leitores precisam saber.
- **Conhecido:** `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt`
  e entradas `.pat`/`.dds` existem sob `bg\bgNNN` nos arquivos; existem 7 entradas `.fbx`.
- **Como resolver:** analisar em modo somente leitura algumas entradas `bg.fbx.bin` contra a estrutura
  descrita pela wiki; verificar magic, tamanhos de bloco, contagens, deslocamentos, contagens de
  vértices e formatos de matriz. Não commitar dados de modelo extraídos.
- **Critério de conclusão:** descrição da wiki verificada (CONFIRMED) ou corrigida com evidências.

## Q-08 — Como funciona a substituição de áudio no UNI2-IM, e quais são os contêineres de áudio?

- **Por que importa:** 11,907 entradas `.wav`; a wiki do UNI2-IM descreve packs de voz/som sob
  `UNI2-IM\Sounds` e substituição por Ogg Vorbis com conversão de WAV/MP3.
- **Conhecido:** afirmações documentais da wiki; a pasta `se` domina o inventário dos arquivos. Nosso
  kit não analisa áudio.
- **Como resolver:** auditoria do código-fonte de packs de som e carregamento de áudio no UNI2-IM, mais
  inspeção somente leitura de alguns cabeçalhos `.wav` (RIFF/WAVE, codec, taxa de amostragem, canais)
  e entradas de lista de sons (`se` `.lst`/`.csv`?). Mantenha áudio extraído fora do repositório.
- **Critério de conclusão:** fatos de contêiner e regras de substituição verificados; uma página de
  formato se um contêiner for compreendido.

## Q-09 — Quais são os formatos de arquivo de replay e de replay compacto?

- **Por que importa:** o UNI2-IM expõe `uni2.replay.*`, incluindo `is_compact`, `pack_compact`,
  `unpack_compact`, `inspect_compact` (`LuaBindingsCore.cpp:1448-1462`). Replays são um alvo comum de
  modding.
- **Como resolver:** inspecionar arquivos de replay na área de save do jogo (não em `d/`), ler o código
  de replay do UNI2-IM, documentar o layout somente quando verificado. Replays podem conter
  identificadores de jogadores; trate amostras como privadas e nunca as commite.

## Q-10 — O que são as folhas PNG `BasePals` e como se relacionam com paletas?

- **Por que importa:** `BasePals.cpp:16-19,87-106` carrega `BasePals\<name>.png` com conjuntos e
  revisões (até 128 personagens × 4 conjuntos × 4 revisões). Seu layout de imagem (dimensões da folha,
  amostras de paleta ou miniaturas de personagem) não foi verificado aqui.
- **Como resolver:** leitura do código-fonte de consumidores do editor/miniaturas de paletas e
  inspeção somente leitura das dimensões de um PNG sintético ou real (sem commitar o asset).

## Q-11 — Quais versões do jogo/UNI2-IM mudam os fatos verificados?

- **Por que importa:** o jogo é atualizado; a API e os módulos do UNI2-IM mudam. O commit e o build ID
  fixados tornam a reverificação limitada.
- **Como resolver:** quando uma nova build for observada, execute novamente `archive scan`, recheque o
  stamp PE contra `info.h` e compare `AddonApi.h`, `FeatureCatalog.cpp`, parsers de manifesto e
  tabelas de registro Lua do UNI2-IM com o commit fixado.

## Q-12 — Os dwords de cabeçalho/pasta/entrada do índice de arquivo têm significado?

- **Conhecido:** o dword de cabeçalho em +8, os dwords de pasta em +4/+8, os dwords de entrada em +0
  (sempre 0 no jogo instalado) e +4 (muitas vezes um tamanho de superfície DDS) foram observados, mas
  não interpretados.
- **Como resolver:** correlação estatística em todas as 20,188 entradas e leitura do código-fonte de
  outros leitores (o UNI2-IM só lê deslocamento/tamanho/nome para entradas e a contagem para pastas).
  Até então, registre-os como campos não interpretados.

## Q-13 — O que a busca de pasta `EndsWithNoCase` do arquivo significa na prática?

- **Conhecido:** `GameArchive.cpp:202-211,227-249` corresponde pastas primeiro de forma exata, depois
  por sufixo (`EndsWithNoCase`), e nomes sem diferenciar maiúsculas/minúsculas. Nosso
  `ArchiveIndex.find` espelha isso.
- **Questão:** se a correspondência por sufixo é intencional para aliases de caminho virtual ou uma
  conveniência de implementação, e se pode retornar a pasta errada quando nomes colidem.
- **Como resolver:** censo de nomes de pasta em que um é sufixo de outro; leitura dos chamadores na
  fonte. Nosso `extract_virtual_path` escolhe o primeiro índice válido em ordem de nome de índice
  ordenada e documenta isso; não afirma corresponder à ordem global de pastas do UNI2-IM.
