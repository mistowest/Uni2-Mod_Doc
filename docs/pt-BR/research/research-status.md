# Status da pesquisa

Instantâneo da versão 0.4.0 (2026-12-30). Fatos do UNI2-IM estão fixados no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); fatos do jogo no build Steam `26038165`
(SHA-256 de `uni2.exe` `0c3e8642…ce4d2ba`). Experimentos completos estão em
[evidence-log.md](evidence-log.md).

## Resumo por área

| Área | Confiança | O que está verificado | O que não está |
|---|---|---|---|
| Layout do índice `d/` | **CONFIRMED** | Cabeçalho (64 B), pastas (128 B), entradas (80 B em todos os 27 índices instalados; variante de 64 B na fonte), equação exata de tamanho, verificação de existência do arquivo, regras de busca de nome/entrada, deslocamentos de campo. Cabeçalho +8 iguala tamanho do arquivo/soma das entradas (27/27), pasta +4 é contagem acumulada de entradas (1.126/1.126), pasta +8 segue recorrência de deslocamento acumulado (1.126/1.126), pastas são contíguas a partir do deslocamento 0 (E-010). | Significado pretendido desses campos, `field0`/`field4` da entrada e por que ocorrem colisões de sufixo. |
| Scanner e extração de `d/` | **CONFIRMED** | Varredura completa do `d/` instalado no Linux e no Python 3.13.5 do Windows sob Wine 10: 27 índices, 1.126 pastas, 20.188 entradas, zero erros/avisos; extração de três entradas reproduz tamanhos e hashes declarados; exemplo e varredura MCP coincidem em ambos (E-003, E-004, E-008). | Casos extremos de sistema de arquivos insensível a maiúsculas no Windows nativo; arquivos de outras builds. |
| Estrutura `PAniDataFile` (subconjunto PatReader) | **CONFIRMED** (subconjunto estrutural) | Assinatura, deslocamento do corpo `0x20`, `_STR`, padrões `P_ST`/`PANA` e tags de sprite, partes `PPST`, atlas `PGST`/`PGNM`/`PGT2`, `_END`. Todas as **591/591** entradas `.pat` instaladas analisadas somente leitura com zero problemas: 78.422 padrões, 675.695 sprites, 93.938 partes, 911 atlas (E-011). `PANA` opcional (12 padrões sem nome em 3 arquivos), `PRAS` (1.772 ocorrências), tamanhos de referência `PPTE`/`PGTE`, relação de tamanho `PPSS` (99,976%) e referências de atlas levantados. | Censo de frequência de tags desconhecidas; significado de tags de sprite/parte e `PRAS`/`PPTE`/`PGTE`; timing de animação; resolução compartilhada de atlas para 64.891/88.082 referências `PPTP` não zero; 8 grupos deduplicados discrepantes de `PPSS`. |
| RLE de atlas PAT | **CONFIRMED** | Decodificação de execuções literais e `0x00 value count`; saída preenchida com zero; todos os 431 atlas RLE nos 591 arquivos decodificam exatamente para `plainLen` bytes e consomem seu fluxo completo. | Codificador/round-trip; fluxos com bytes à direita; comportamento para contagem 0 em todos os arquivos. |
| Payloads DDS de atlas PAT | **CONFIRMED** | Cabeçalho DDS de 128 bytes + superfície; 911/911 atlas PAT têm cabeçalhos DDS válidos (480 diretos, 431 RLE); formatos numérico 21 (583), DXT5 (318), DXT1 (10) (E-011). | Decodificação de pixels, escrita de DDS, uso de texturas em runtime. |
| Entradas `.dds` soltas | **CONFIRMED** (estrutura de cabeçalho/payload) | 2.809 arquivos, 7.119.518.448 B: todos `DDS ` com cabeçalho de 124 bytes, formatos ARGB32 (1.856), DXT5 (488), DXT1 (443), DXT3 (22); payload coincide com base ou cadeia de mipmaps em 2.809/2.809; 15 arquivos com mipmaps são todos assets de UI/sistema/idioma, nenhum em pastas de palco; distribuição de `NVT3`/dword 72 registrada (E-016). | Semântica de `NVT3`/dword 72, uso de mipmaps, decodificação de pixels; nenhum parser de DDS solto no kit. |
| `.ha6` | **UNKNOWN** (apenas observações estruturais) | 143 arquivos (18.944.168 B) compartilham o prefixo de 49 bytes `Hantei6DataFile` com `_STR` 1000 e `PSTR`; presença bruta de tags (`PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `AFOF`, `FEND`, `AFED`, `ASED`, etc.); `CgImage.cpp` do UNI2-IM varre `edit_chrNNN.ha6` em busca de `PSTR`/`AFGX`/`AFOF` (E-019). | Gramática completa, significados de campos, outras tags, comportamento em runtime; sem parser/ferramenta. |
| `.pal` | **UNKNOWN** (apenas observações estruturais) | 114 arquivos, todos 133.136 B, cabeçalho `(65535,1,0,130)`, 130 blocos × 1.024 B, 256 entradas RGBA/bloco com alfa 255, 29 grupos SHA-256, RGB do bloco 0 coincide com as entradas `PLTE` dos 30 PNGs `BasePals` (apenas correlação); os PNGs são indexados de 8 bits 1.500×1.300 (E-014). Caminhos de código de paleta/PNG do UNI2-IM auditados; `PaletteFile.cpp` é o formato `.pal` próprio do UNI2-IM. | Mapeamento de slot/fantasia em runtime, protocolo de compartilhamento de paletas, uso pela engine; sem parser/ferramenta. |
| Modelo de palco `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (apenas observações estruturais) | 29 diretórios de palco (`bg001`–`bg028`, `bg090`) contêm `bg.fbx.bin`; todos os 29 analisam como magic `fbxex` + 8 bytes zero de cabeçalho + 4 blocos sem bytes restantes; totais 691 texturas, 5.516 materiais, 6.634 nós/registros de anime, 1.425.937 quadros de anime, 5.325 malhas, 2.562.679 vértices; contagens/nomes/tipos/anime coincidem com `bg.fbx.json` em 29/29 (hash de float de material difere apenas pelo arredondamento decimal do JSON em 6 palcos); 7 `.fbx` são FBX ASCII, não Kaydara binário (E-017). | Comportamento de conversão/runtime; "28 palcos distribuídos" da wiki e reconstrução byte a byte; sem parser/ferramenta. |
| Entradas `.img` | **CONFIRMED** (estrutura de cabeçalho/payload) | 84 arquivos (2.197.160 B), todos cinco i32 LE `(0,7,2,dword3,dword4)`; tamanho de payload `20 + dword3*dword4*4` coincide em 84/84; 81 em 27 diretórios de palco, 3 em `bg\bg65535`; a fonte `StageArchive.cpp` valida os primeiros 8 bytes como magic (E-018). | Significado em runtime dos dwords de tamanho e interpretação de pixels; sem parser/ferramenta. |
| Entradas `.cg` | **CONFIRMED** (estrutura de cabeçalho/tabela) | 112 arquivos (1.769.872.720 B), todos `BMP Cutter3`; 26.830 páginas, 22.628 imagens (todas tipo 0, 8 bpp), 468.226 alinhamentos (coordenadas/tamanhos múltiplos de 32), 0 erros de parsing (E-012). | Significado em runtime/decodificação; sem parser/ferramenta. |
| Listas, CSV, TXT, outros dados | **CONFIRMED** (levantamento) | 170 `.lst` (168/170 com contagem coincidindo com espaços de nome `.bmp` de 32 bytes), 1.785 `.csv` (codificações/famílias de idioma/registros), 924 `.txt` (113 manifestos de projeto com 347 referências resolvidas; 28 listas SE de personagem + 1 lista normal com 10.201 linhas / 5.794 atributos `file=`; apenas chaves agregadas de `bgm.txt`), 29 `bg.fbx.json`, 1.340 `.dat`, 56 `.bmp`, 12 `.png`, 43 `.ini`, 33 `.fnt` (E-013). | Semântica do corpo de `.lst`, campos de `.dat`/`.ini`, uso pela engine; sem parsers no kit. |
| Entradas de áudio e pacotes de som | **CONFIRMED** (contêiner/fonte) / **UNKNOWN** em runtime | 11.907 entradas `.wav`, todas RIFF/WAVE PCM tag 1, 48 kHz, 16 bits, mono 11.891 / estéreo 16, 0 erros de parsing, duração total 48.304,453 s (E-020). Auditoria da fonte do UNI2-IM em `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` e `ModFiles.cpp`. | Regras exatas de substituição/conversão/cache em runtime, metadados de loop, mixagem/decodificação; sem parser/ferramenta de áudio. |
| Replays | **CONFIRMED** (wrapper agregado) / **UNKNOWN** semântica interna | 918 arquivos `.rep` (apenas agregado): `UNI2IMRP` v3, tamanho de registro 31.368, bloco de nome presente, deflate OK 918/918, versões internas 101/100/0, magic de payload `MBTLReplayFile\0\0` 918/918; fonte `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` (E-015). | Semântica dos registros internos e comportamento em runtime; sem parser/ferramenta; nenhuma amostra de replay ou identificador de jogador armazenado. |
| API nativa de add-ons do UNI2-IM | **CONFIRMED** (fonte) | `UNI2_ADDON_API_VERSION 7u`, exportações, campos de `Uni2AddonHost`, sequência de carregamento, verificações de contenção. | Comportamento em runtime de callbacks individuais; teste de ABI do Windows. |
| API Lua do UNI2-IM | **CONFIRMED** (registros na fonte) | Tabela global `uni2`, funções raiz e subtabelas registradas nos arquivos `LuaBindings*.cpp`. | Semântica de cada função; argumentos/retornos além de nomes; discrepâncias com o guia anotadas. |
| Módulos de recursos do UNI2-IM | **CONFIRMED** (fonte) | 14 chaves de módulo, resumos, padrões de reparo, padrões de instalação nova, ativação por add-ons, semântica de congelamento. | Efeito em runtime de cada módulo além do resumo do catálogo. |
| Manifestos do UNI2-IM | **CONFIRMED** (fonte) | Chaves e regras de ID de `addon.ini`; chaves e campos de lista de `mod.ini`; nomes e papéis de arquivos de manifesto/catálogo. | Como todos os campos são usados em cada caminho de UI. |
| Camadas de File Mod do UNI2-IM | **CONFIRMED** (fonte) | Ordem das camadas em `ModFiles::Rebuild`; raízes de Mods, Packs, cache zip, arquivos gerados. | Verificação em runtime de cada camada; casos extremos de normalização de caminho do Windows. |
| Pacotes de assets do UNI2-IM | **CONFIRMED** (fonte) | Convenções de diretório e ordem de busca de `BasePals`, `Patches`, `StageIcons`; semeadura/varredura em runtime de `Shaders`. PNGs `BasePals` distribuídos inspecionados estruturalmente (1.500×1.300 indexados, 30 arquivos). | Resultados renderizados reais; formatos binários de arquivos `.pack`; semântica de paletas em runtime. |
| Distribuição/atualizações do UNI2-IM | **CONFIRMED** (fonte) | Formatos de manifesto, fluxo de catálogo, regras de host confiável e checksum, allowlist/rollback do atualizador, scripts de empacotamento. | Comportamento de rede (redirecionamentos/TLS WinINet), limites da API GitHub, bloqueio de arquivos do Windows, realidade da atestação de release. |
| Afirmações da comunidade | **UNSUPPORTED / UNKNOWN** | Pistas identificadas: Hantei-kun (`.pal`), inbirth.wiki.gg (galeria de retratos), notas de formato da wiki do UNI2-IM. Várias descrições estruturais da wiki foram conferidas independentemente em E-011–E-020 (veja D-12). | Hantei-kun e outras ferramentas da comunidade não foram inspecionados; afirmações de runtime permanecem não verificadas. |
| Servidor MCP e Skills (este projeto) | **CONFIRMED** (este projeto) | Servidor MCP local stdio expondo 15 ferramentas e recursos somente leitura de `docs/`/`skills/`; quatro skills `SKILL.md` validadas por `docs check`; protocolo, limites e travessia testados em subprocessos reais no Linux e no Python 3.13.5 do Windows sob Wine 10 (E-007, E-008). | Nenhum conhecimento novo de formato, nenhum escritor, nenhum pixel ou comportamento em runtime; não testado em sessão MCP/OpenCode com GUI, Windows nativo ou runtime do UNI2-IM no jogo; texto de skill não avaliado por modelo. |
| Documentação localizada (este projeto) | **CONFIRMED** (este projeto) | Espelhos completos em pt-BR e espanhol de toda página sob `docs/`, documentos de política raiz localizados (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) e cópias de referência de skills (`SKILL.pt-BR.md`, `SKILL.es.md`); completude, texto não vazio e links verificados por `docs check` e testes (E-009). | Deriva de tradução após futuras edições em inglês; sem revisão externa por falante nativo nem verificação automatizada de equivalência semântica. |

## Cobertura do kit (verificada por testes e arquivos reais)

| Capacidade | Comando | Status |
|---|---|---|
| Varrer índices de `d/` | `uni2-mod-doc archive scan <d_dir>` | Implementado; verificado no jogo instalado (0 erros, 0 avisos). |
| Inspecionar um índice | `archive info`, `archive list` | Implementado; sintético + real. |
| Extrair uma entrada de arquivo | `archive extract`, `archive extract-path` | Implementado; verificado em 3 entradas reais; regras de sobrescrita/limites/caminho seguras testadas. |
| Inspecionar / validar `.pat` | `pat inspect`, `pat validate` | Implementado; verificado em 3 arquivos reais e usado somente leitura em todos os 591 arquivos `.pat` instalados (0 problemas). Expõe status de `PANA` opcional, `PRAS` e `reference_size` de `PPTE`/`PGTE`. |
| Extrair DDS de atlas PAT | `pat extract-dds` | Implementado; verificado em 3 arquivos reais (7 payloads DDS, 4 de RLE); 911/911 atlas PAT tinham cabeçalhos DDS válidos no censo. |
| Decodificar RLE | `pat.rle_decode` | Implementado; testado com fluxos sintéticos e reais; 431/431 atlas RLE completos no censo. |
| Validação de registro | `registry list`, `registry validate` | Implementado; testado. |
| Verificação de docs/higiene do repositório | `docs check` | Implementado; testado; valida skills, presença de `opencode.json` e traduções pt-BR/espanhol completas com links válidos. |
| Servidor MCP via stdio | `mcp serve --root .` | Implementado (0.2.0); 15 ferramentas + recursos `uni2://docs/` e `uni2://skills/`; testes de protocolo em subprocesso; 13 somente leitura, 2 extratores com saída explícita; verificado no Linux e no Python 3.13.5 do Windows via Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Quatro skills implementadas (0.2.0), com cópias de referência pt-BR/es (0.3.0); frontmatter/corpo validados por `docs check` e `tests/test_skills.py`; registradas via `opencode.json`. |
| Traduções da documentação | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Espelhos completos adicionados (0.3.0); completude das traduções e links verificados por `docs check` e testes. |
| Levantamentos estruturais (scripts externos) | fora da CLI | Levantamentos somente leitura 0.4.0 de todos os `.pat`, `.dds` soltos, `.cg`, `.img`, `.ha6`, `.pal`, `.wav`, `.lst`/`.csv`/`.txt`, diretórios de palco fbxex, agregados de replay e tokens de string de `uni2.exe`; scripts/resultados vivem fora do repositório. |
| Escrever / reempacotar / codificar / converter | — | Não implementado; condicionado (veja [ROADMAP.md](../../../ROADMAP.pt-BR.md)). |

## Mudanças recentes de status

- **2026-12-30 (0.4.0):** Passagem completa de verificação/documentação. Censo somente leitura de
  todas as 591 entradas `.pat` (0 problemas) e extensões do parser para `PANA` opcional, `PRAS` e
  tamanhos de referência `PPTE`/`PGTE`; levantamentos de DDS soltos (2.809), `.cg` (112), `.img`
  (84), `.ha6` (143), `.pal` (114) com PNGs `BasePals` (30), `.wav` (11.907), entradas de
  texto/lista, modelos de palco fbxex (29 diretórios), agregados de replay (918) e tokens de
  `uni2.exe`; conferências na fonte em `DdsImage.cpp`, `CgImage.cpp`, `BasePals.cpp`/`PngPalette.cpp`,
  `StageArchive.cpp`, escritores/leitores fbxex, código de lista de áudio/pacote de som e código de
  replay. Nenhum escritor ou afirmação de runtime foi adicionado; formatos desconhecidos permanecem
  UNKNOWN/ferramentas vazias.
- **2026-12-30 (0.3.0):** Espelhos completos de documentação em português do Brasil e espanhol
  (`docs/pt-BR/`, `docs/es/`), documentos de política raiz localizados e traduções de referência de
  skills, mais verificações de completude de tradução. A suíte do kit/CLI/MCP/tradução (34 testes
  naquela versão) e verificações com jogo real também foram executadas com Python 3.13.5 do Windows
  sob Wine 10 (E-008); Windows nativo e runtime do UNI2-IM no jogo continuam não testados.
- **2026-12-30 (0.2.0):** Servidor MCP local stdio e quatro Agent Skills adicionados sobre as
  funções somente leitura verificadas; nenhuma nova afirmação de formato. Lista de ferramentas,
  recursos, handshake de protocolo, proteções de limites/caminho e todas as 15 ferramentas são
  exercitadas por `tests/test_mcp.py`; a estrutura das skills é verificada por `docs check` e
  `tests/test_skills.py`.
- **2026-12-30 (0.1.0):** Fundação estabelecida. Leitores de arquivo e PAT verificados contra o jogo
  instalado; auditoria da fonte do UNI2-IM concluída para API v7, módulos, manifestos, bindings Lua,
  pacotes de assets e distribuição; discrepâncias guia/fonte documentadas.
- Suposições de trabalho anteriores que se mostraram erradas (agora corrigidas nos docs):
  - A API nativa v2 do `MODDING_GUIDE.md` está desatualizada; a fonte define v7.
  - A lista de módulos do `MODDING_GUIDE.md` está incompleta (7 de 14 chaves).
  - `Assets = ...` em `addon.ini` é apenas exibição; a descoberta de assets é por convenção de
    diretório.

## Confiança na própria fundação

O comportamento do kit no subconjunto verificado é coberto por 35 testes sintéticos/repositório mais
3 testes opt-in com jogo real (pulados quando `UNI2_GAME_DIR` não está definido), totalizando 38
testes, e execuções reais registradas; a mesma suíte 0.3.0 também passou com Python 3.13.5 do
Windows sob Wine 10 (E-008, E-009), enquanto as adições 0.4.0 são verificadas no Linux (E-021). A
completude das traduções é validada mecanicamente; a precisão da prosa depende de revisão contra a
fonte em inglês. O servidor MCP reutiliza as mesmas funções testadas e adiciona testes de
protocolo/travessia/limites; as skills são instruções validadas estruturalmente, não executadas de
forma independente por um modelo na CI. O risco residual principal agora é **semântica e runtime**:
a estrutura é levantada em todo o build instalado, mas o significado de sprite/parte/`PRAS`/`PPTE`/
`PGTE`, o uso em runtime de `.ha6`/`.pal`/`fbxex`/`.img`, a substituição de áudio, a reprodução de
replay e a aceitação de reconstrução permanecem UNKNOWN sem testes controlados no jogo. Veja
[open-questions.md](open-questions.md) para o backlog e
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) para o que cada lacuna
significa para reconstruir recursos.
