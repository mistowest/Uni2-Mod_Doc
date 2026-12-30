# Questões em aberto

O backlog de pesquisa por trás de [ROADMAP.md](../../../ROADMAP.pt-BR.md). Cada questão declara por
que importa, o que se sabe hoje e que evidência a resolveria. Nada aqui é um compromisso de
implementar um escritor ou conversor.

## Q-01 — Quais tags existem em todos os arquivos `.pat`, e o que o `PatReader` pula?

- **Por que importa:** o leitor estrutural espelha a varredura de bytes com ressincronização de
  `PatReader.cpp`. Tags desconhecidas são puladas buscando a próxima tag conhecida, o que pode ocultar
  campos ou seções inteiras. Um censo completo de tags nos diz quanto do formato é realmente
  compreendido.
- **Conhecido (0.4.0):** todas as **591/591** entradas `.pat` instaladas (1.689.309.167 bytes)
  analisam com zero problemas: 78.422 padrões, 675.695 sprites, 93.938 partes e 911 atlas (911
  cabeçalhos DDS válidos; 480 diretos, 431 RLE, todos os 431 fluxos RLE completos). Três arquivos
  contêm 12 padrões `P_ST` sem nome sem `PANA`; nosso parser continua estruturalmente de forma
  intencional enquanto o `PatReader` interrompe a varredura de padrões. `PRAS` ocorre 1.772 vezes em
  4 arquivos; `PPTE` está presente em todas as partes e `PGTE` em todos os atlas (E-011).
- **Ainda em aberto:** tags desconhecidas puladas por ressincronização não foram enumeradas nem
  contadas em todos os arquivos; a gramática completa, o significado de `PRAS`, a semântica dos
  tamanhos de referência `PPTE`/`PGTE` e os 8 grupos deduplicados discrepantes de `PPSS` permanecem
  **UNKNOWN**.
- **Como resolver:** instrumentar a varredura de tags para contar cada tag reconhecida e pulada por
  contexto em todos os 591 arquivos (apenas contagens agregadas), depois inspecionar arquivos
  representativos com bytes pulados.
- **Critério de saída:** relatório de censo com cada tag documentada ou listada como desconhecida
  com contagens.

## Q-02 — O que os campos de sprite e parte significam em runtime?

- **Por que importa:** as posições dos campos são confirmadas na fonte (`PRXY`, `PRZM`, `PRCL`,
  `PRPR`, `PRAL`, `PRA3`, `PRFL`, `PRRV`, `PRSP`, `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`,
  `PPPP`, `PPJP`), mas seus efeitos (unidades de coordenada, semântica de zoom/rotação, modos de
  blend, prioridade, ordem de desenho, pivô) não são verificados. Escrever um `.pat` válido exige
  isso.
- **Conhecido:** o `PatReader` lê e expõe esses campos; `PRA3` lê floats em +8/+12/+16; `PRAL` é um
  único byte; partes têm UV, pivô, tamanho e ID de atlas. A 0.4.0 adiciona `PRAS` (dois i32) e
  tamanhos de referência low-u16 `PPTE`/`PGTE`; a relação `PPSS`
  `size == (PPUV * reference_size) // 256` vale para 99,976% das partes (E-011). Nenhum dos
  significados em runtime é conhecido.
- **Como resolver:** experimentos controlados (alterando um campo em uma cópia de um `.pat`
  carregado pelo jogo via override de arquivo do UNI2-IM) com capturas de tela ou logs, ou
  conferência cruzada com outra documentação da engine French-Bread onde as licenças permitirem.
  Experimentos de runtime dentro do jogo continuam fora do escopo do kit somente leitura deste
  repositório (execuções de Python do Windows sob Wine são cobertas em E-008, mas nenhum
  comportamento no jogo foi executado).
- **Critério de saída:** semântica documentada com evidência experimental por campo, ou status
  UNKNOWN explícito.

## Q-03 — Por que partes referenciam IDs de atlas sem bloco `PGST` no mesmo arquivo?

- **Conhecido (0.4.0):** existem 88.082 referências `PPTP` não zero em todos os 591 arquivos;
  64.891 (73,67%) apontam para um ID de atlas não embutido no mesmo arquivo. 543 arquivos têm ao
  menos uma dessas referências e 44 resolvem todas internamente; 121 IDs de atlas ausentes distintos
  e 20 IDs presentes distintos foram observados. Os três arquivos de amostra iniciais mostraram o
  mesmo padrão (9/12/8 partes).
- **Hipótese (não verificada):** IDs de atlas compartilhados/globais resolvidos em outro lugar pela
  engine.
- **Como resolver:** correlacionar IDs ausentes com IDs de atlas definidos em outros arquivos `.pat`
  e inspecionar caminhos de código da engine/UNI2-IM que carregam atlas compartilhados.
- **Critério de saída:** explicado ou registrado como observação em aberto.

## Q-04 — Um `.pat` pode ser reconstruído e aceito pelo jogo?

- **Por que importa:** esta é a questão central de reconstrução para sprites e arte de tela.
- **Conhecido:** podemos analisar, decodificar RLE e extrair DDS para o subconjunto verificado, e o
  censo estrutural cobre todos os 591 arquivos instalados. Não temos codificador RLE, escritor nem
  teste em runtime.
- **Pré-requisitos:** Q-01, Q-02, Q-03, mais um codificador RLE verificado contra fluxos reais, mais
  um teste de round-trip byte a byte em uma amostra de arquivos reais, mais um teste de aceitação em
  runtime.
- **Status:** **não iniciado; condicionado.** Nenhuma reconstrução é afirmada.

## Q-05 — Qual é o layout binário de `.pal`?

- **Por que importa:** existem 114 entradas `.pal`; o UNI2-IM tem recursos de paleta, e sua wiki diz
  que `.pal` é o formato do jogo escrito pelo Hantei-kun.
- **Conhecido (0.4.0):** todos os 114 arquivos `.pal` têm 133.136 B com cabeçalho `(65535,1,0,130)`,
  130 blocos de 1.024 B, 256 entradas de 4 bytes por bloco com alfa 255 em todas as entradas e 29
  grupos SHA-256 únicos. O layout comum da cauda (blocos 0, 1–39, 0) vale em 106/114 arquivos; as 8
  exceções são os arquivos `chr008` (67 blocos únicos) e `chr010` (79). O RGB do bloco 0 coincide
  com o RGB de `PLTE` dos 30 PNGs `BasePals` distribuídos (apenas correlação). O `BasePals.cpp` e o
  `PngPalette.cpp` do UNI2-IM foram auditados; `src/Palette/PaletteFile.cpp` é o formato `.pal`
  próprio do UNI2-IM e não o formato do jogo (E-014).
- **Ainda em aberto:** mapeamento de slot/fantasia em runtime, o que os blocos não zero significam,
  protocolo de compartilhamento de paletas e se arquivos `.pal` modificados são aceitos. O
  Hantei-kun não foi inspecionado.
- **Como resolver:** experimentos controlados em runtime e análise de fonte/xref; não inferir o
  formato a partir dos assets PNG.
- **Critério de saída:** layout/mapeamento de runtime verificado ou UNKNOWN com observações
  documentadas.

## Q-06 — O que é `.ha6`?

- **Por que importa:** 143 entradas, muitas sob `data\chrNNN\...`; a wiki do UNI2-IM usa
  `data\chr002\chr002.ha6` como exemplo de arquivo do jogo substituído.
- **Conhecido (0.4.0):** todos os 143 arquivos (18.944.168 B) compartilham um prefixo exato de 49
  bytes: ASCII `Hantei6DataFile` + 17 bytes NUL, `_STR` + u32 LE 1000, `PSTR` + u32 0, depois o byte
  `P`. Varreduras de bytes brutos encontram `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`,
  `AFGX`, `FEND`, `AFED`, `ASED` em todos os 143, e outras tags em subconjuntos (`AFOF` 142,
  `ASSM`/`AFF1` 116, etc.). `CgImage.cpp:380-459` do UNI2-IM varre bytes de `edit_chrNNN.ha6` em
  busca de `PSTR`, `AFGX` e `AFOF`; outros arquivos de patch referenciam caminhos `.ha6` (E-019).
- **Ainda em aberto:** gramática completa, significados de campos, se é um contêiner/script/tabela e
  comportamento em runtime.
- **Critério de saída:** contêiner/formato documentado ou UNKNOWN explícito.

## Q-07 — A descrição do modelo de palco `fbxex` na wiki do UNI2-IM está correta?

- **Por que importa:** `wiki/Stage-models.md` dá um layout detalhado do contêiner e afirma
  reconstruções byte a byte dos palcos distribuídos.
- **Conhecido (0.4.0):** 29 diretórios de palco (`bg001`–`bg028`, `bg090`) contêm `bg.fbx.bin` e
  `bg.fbx.json`. Todos os 29 binários analisam como magic `fbxex\0\0\0` + 8 bytes zero + 4 blocos
  sem bytes restantes; contagens/ordem/nomes de textura/tipos de nó/blend/alfa/quadros de anime
  coincidem com o JSON em 29/29 (valores float de material coincidem até o arredondamento decimal
  do JSON em 6 palcos). Os totais incluem 691 texturas, 5.516 materiais, 6.634 nós, 1.425.937
  quadros de anime, 5.325 malhas e 2.562.679 vértices. As sete entradas `.fbx` são FBX ASCII
  (`; FBX 6.0`/`7.0`), não Kaydara binário. Diretórios de palco também contêm 735 `.dds`
  (DXT1/5/3) e 81 arquivos `.img` em 27 diretórios, enquanto `bg027` e `bg028` não têm `.img`;
  `bg\bg65535` tem três `.img` e nenhum `bg.fbx.bin` (E-017, E-018).
- **Ainda em aberto:** comportamento de conversão/runtime, os "28 palcos distribuídos" da wiki
  contra os 29 diretórios observados, e a aceitação de reconstrução byte a byte.
- **Critério de saída:** descrição da wiki verificada (CONFIRMED) ou corrigida com evidência.

## Q-08 — Como funciona a substituição de áudio no UNI2-IM, e quais são os contêineres de áudio?

- **Por que importa:** 11.907 entradas `.wav`; a wiki do UNI2-IM descreve pacotes de voz/som e
  substituição por Ogg Vorbis com conversão de WAV/MP3.
- **Conhecido (0.4.0):** todos os 11.907 arquivos `.wav` são RIFF/WAVE PCM tag 1, 48 kHz, 16 bits,
  mono 11.891 / estéreo 16, com 0 erros de parsing e duração total 48.304,453 s. As 28 listas SE de
  personagem e a lista SE normal contêm 10.201 linhas e 5.794 atributos `file=`; `Bgm\bgm.txt` tem
  52 chaves `File`/`IsLoop`/`LoopPos`, 1 chave `Volume` e 16 linhas de comentário (conteúdo não
  reproduzido). `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` e `ModFiles.cpp`
  do UNI2-IM foram auditados (E-013, E-020).
- **Ainda em aberto:** regras exatas de substituição/conversão/cache em runtime, metadados de loop,
  comportamento de mixagem e decodificação; não existe parser/ferramenta de áudio.
- **Critério de saída:** fatos de contêiner e regras de substituição verificados com testes
  controlados em runtime; uma página de formato só se um contêiner for compreendido.

## Q-09 — Quais são os formatos de arquivo de replay e replay compacto?

- **Por que importa:** o UNI2-IM expõe `uni2.replay.*` incluindo `is_compact`, `pack_compact`,
  `unpack_compact`, `inspect_compact` (`LuaBindingsCore.cpp:1448-1462`). Replays são um alvo comum
  de modding.
- **Conhecido (0.4.0):** levantamento apenas agregado de 918 arquivos `.rep` sob `UNI2-IM/Replays`:
  wrapper `UNI2IMRP` v3, tamanho de registro 31.368, bloco de nome de 128 bytes, deflate OK 918/918,
  versões internas 101/100/0, magic do payload `MBTLReplayFile\0\0`, bloqueado 0, vencedor 0/1.
  Fonte lida em `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp` e `ReplayArchive.cpp`
  (E-015). Amostras podem conter identificadores de jogador e não foram armazenadas nem commitadas.
- **Como resolver:** análise estrutural guiada pela fonte com apenas redação/agregação, mais testes
  controlados em runtime; nunca commitar amostras de replay ou identificadores.
- **Critério de saída:** layout verificado documentado com salvaguardas de PII, ou UNKNOWN explícito.

## Q-10 — O que são as folhas PNG `BasePals` e como se relacionam com as paletas?

- **Por que importa:** `BasePals.cpp:16-19,87-106` carrega `BasePals\<name>.png` com conjuntos e
  revisões (até 128 personagens × 4 conjuntos × 4 revisões).
- **Conhecido (0.4.0):** os 30 PNGs distribuídos (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`)
  são imagens indexadas de 8 bits 1.500×1.300 com `PLTE` de 768 bytes, `tRNS` de 1 byte `00`, 256
  índices distintos e nenhum erro de CRC. Seu RGB de `PLTE` coincide com o bloco 0 de `.pal` nos 30
  arquivos (apenas correlação observada). O `Write` de `PngPalette.cpp` do UNI2-IM não tem
  chamadores; `Read` e `Recolour` têm chamadores em `PaletteWindow.cpp` (E-014).
- **Ainda em aberto:** a semântica do layout da folha (amostras vs miniaturas), como o jogo ou o
  UNI2-IM as renderiza e o comportamento de paletas em runtime.
- **Como resolver:** leitura da fonte de consumidores do editor de paletas/miniaturas e testes
  controlados em runtime sem commitar assets.

## Q-11 — Quais versões do jogo/UNI2-IM alteram os fatos verificados?

- **Por que importa:** o jogo é atualizado; a API e os módulos do UNI2-IM mudam. O commit e o build
  ID fixados tornam a reverificação delimitada.
- **Como resolver:** quando um novo build for observado, reexecutar `archive scan`, reconferir o
  carimbo PE contra `info.h` e comparar `AddonApi.h`, `FeatureCatalog.cpp`, parsers de manifesto e
  tabelas de registro Lua do UNI2-IM contra o commit fixado.

## Q-12 — Os dwords de cabeçalho/pasta/entrada do índice de arquivos têm significado?

- **Conhecido (0.4.0):** o dword de cabeçalho em +8 é igual ao tamanho do arquivo de arquivo e à
  soma dos tamanhos de entrada (27/27); o dword de pasta em +4 é igual à contagem acumulada de
  entradas antes daquela pasta (1.126/1.126); o dword de pasta em +8 segue uma recorrência de
  deslocamento acumulado (`u2[i] = (u2[i-1] + start_offset_i) mod 2^32`, 1.126/1.126); as pastas são
  contíguas a partir do deslocamento 0 do arquivo. `field0` da entrada (sempre 0) e `field4` (muitas
  vezes um tamanho de superfície DDS) continuam sem interpretação (E-010).
- **Como resolver:** correlação estatística de `field4` da entrada com tipos de payload e leitura
  da fonte de outros leitores. Até então, registrar a semântica como UNKNOWN.

## Q-13 — O que a busca de pasta `EndsWithNoCase` do arquivo significa na prática?

- **Conhecido:** `GameArchive.cpp:202-211,227-249` casa pastas exatamente primeiro, depois por
  sufixo (`EndsWithNoCase`), e nomes sem diferenciar maiúsculas. Nosso `ArchiveIndex.find` espelha
  isso. E-010 encontrou 210 grupos de colisão de sufixo (tamanhos de grupo 2, 9, 10, 18 e 29 pastas;
  o grupo de 29 pastas se repete nas árvores de idioma) e 1.239 nomes de arquivo duplicados entre
  pastas.
- **Questão:** se o casamento por sufixo é intencional para aliases de caminho virtual ou uma
  conveniência de implementação, e se pode retornar a pasta errada quando nomes colidem.
- **Como resolver:** leitura da fonte de chamadores e testes de resolução de caminho em runtime.
  Nosso `extract_virtual_path` escolhe o primeiro índice válido em ordem de nome de índice ordenado
  e documenta isso; não afirma coincidir com a ordem global de pastas do UNI2-IM.

## Q-14 — O que significam os bytes `NVT3` e o dword 72 dos DDS soltos?

- **Conhecido (0.4.0):** os bytes 68–71 são ASCII `NVT3` em 2.070 de 2.809 arquivos DDS soltos; o
  dword em 72 é 0 em 1.540 e 1 em 530 arquivos. O `DdsImage.cpp` do UNI2-IM nunca lê nenhum dos dois
  campos e seu escritor emite 44 bytes reservados zero. Todos os 2.809 comprimentos de payload
  coincidem com a superfície base ou a cadeia de mipmaps (E-016).
- **Como resolver:** código/xref da engine ou experimentos controlados de carregamento de textura; a
  ausência do token na varredura de strings de `uni2.exe` não é prova.

## Q-15 — Quais são os campos de tamanho de `.img` e a semântica de pixels?

- **Conhecido (0.4.0):** todas as 84 entradas `.img` compartilham cinco i32 LE `(0,7,2,dword3,dword4)`
  e comprimento de payload `20 + dword3*dword4*4`; o `StageArchive.cpp` valida apenas os primeiros 8
  bytes como magic (E-018). A maioria dos arquivos tem `dword3=4096` e `dword4` 1 ou 2;
  `bg\bg65535` tem pequenas variantes `(1,1)`/`(1,2)`.
- **Como resolver:** leitura/xref da engine ou testes controlados de palco; o formato de pixel e o
  significado dos dois campos de tamanho são UNKNOWN.
