# Status da pesquisa

Instantâneo da versão 0.3.0 (2026-12-30). Os fatos do UNI2-IM estão fixados no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); os fatos do jogo na build Steam `26038165`
(SHA-256 de `uni2.exe` `0c3e8642…ce4d2ba`). Os experimentos completos estão em
[evidence-log.md](evidence-log.md).

## Resumo por área

| Área | Confiança | O que está verificado | O que não está |
|---|---|---|---|
| Layout do índice de arquivo `d/` | **CONFIRMED** | Cabeçalho (64 B), pastas (128 B), entradas (80 B nos 27 índices instalados; variante de 64 B na fonte), equação exata de tamanho, verificação de existência do arquivo, regras de busca de pasta/entrada, deslocamentos de campos. | Significado do dword de cabeçalho em +8, dwords de pasta em +4/+8, dwords de entrada em +0/+4. |
| Scanner e extração de `d/` | **CONFIRMED** | Varredura completa do `d/` instalado no Linux e no Python 3.13.5 do Windows sob Wine 10: 27 índices, 1,126 pastas, 20,188 entradas, zero erros/avisos; extração de três entradas reproduz tamanhos e hashes declarados; exemplo e varredura MCP coincidem em ambos (E-003, E-004, E-008). | Casos extremos de sistema de arquivos insensível a maiúsculas do Windows nativo; arquivos diferentes da build instalada. |
| Estrutura de `PAniDataFile` (subconjunto PatReader) | **CONFIRMED** (subconjunto estrutural) | Assinatura, deslocamento do corpo `0x20`, `_STR`, patterns e tags de sprite `P_ST`/`PANA`, parts `PPST`, atlas `PGST`/`PGNM`/`PGT2`, `_END`. Três arquivos reais são analisados com zero problemas. | Tags desconhecidas puladas por ressincronização; significado de muitas tags de sprite/part; gramática completa; timing de animação; outras 588 entradas `.pat` não examinadas em profundidade. |
| RLE de atlas PAT | **CONFIRMED** | Decodificação de literais e de execuções `0x00 value count`; saída preenchida com zeros; todos os quatro atlas RLE da amostra decodificam exatamente para `plainLen` bytes e consomem todo o stream. | Codificador/round-trip; streams com bytes excedentes; comportamento para count 0 em todos os arquivos. |
| Payloads DDS de atlas PAT | **CONFIRMED** | Cabeçalho DDS de 128 bytes + superfície; ARGB (formato 21) e DXT5 observados; cabeçalhos coincidem com dimensões do atlas e tamanho esperado da superfície. | Decodificação de pixels, mipmaps, arquivos DDS soltos em pastas de palco, escrita de DDS. |
| `.ha6` | **UNKNOWN** | 143 entradas de arquivo terminam em `.ha6`. | Todo o resto: layout, relação com scripts/dados de personagem, se é um contêiner. |
| `.pal` | **UNKNOWN** | 114 entradas de arquivo terminam em `.pal`; o UNI2-IM tem recursos de paleta e assets `BasePals` baseados em PNG. | Layout binário, relação com `BasePals`, cores de efeitos, protocolo de compartilhamento de paletas. |
| Modelo de palco `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (existem afirmações da wiki do UNI2-IM) | Entradas de palco existem sob `bg\bgNNN` nos arquivos, incluindo `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `.pat` e `.dds`; 7 entradas `.fbx`. | Se a descrição do contêiner na wiki é precisa; conversão; comportamento em runtime. |
| Entradas de áudio e packs de som | **UNKNOWN** para formatos binários | 11,907 entradas `.wav` em `d/`; a wiki do UNI2-IM descreve substituição por Ogg Vorbis e packs de som. | Detalhes de contêiner/codec, regras exatas de substituição na fonte, pipeline de conversão. |
| API nativa de add-on do UNI2-IM | **CONFIRMED** (fonte) | `UNI2_ADDON_API_VERSION 7u`, exports, campos de `Uni2AddonHost`, sequência de carregamento, verificações de contenção. | Comportamento em runtime de callbacks individuais; testes de ABI no Windows. |
| API Lua do UNI2-IM | **CONFIRMED** (registros na fonte) | Tabela global `uni2`, funções raiz e subtabelas registradas nos arquivos `LuaBindings*.cpp`. | Semântica de cada função; argumentos/retornos além dos nomes; discrepâncias com o guia anotadas. |
| Módulos de recursos do UNI2-IM | **CONFIRMED** (fonte) | 14 chaves de módulo, resumos, padrões de reparo, padrões de instalação limpa, ativação por add-ons, semântica de congelamento. | Efeito em runtime de cada módulo além do resumo do catálogo. |
| Manifestos do UNI2-IM | **CONFIRMED** (fonte) | Chaves e regras de ID de `addon.ini`; chaves e campos de lista de `mod.ini`; nomes e papéis de arquivos de manifesto/catálogo. | Como todos os campos são usados em cada caminho de UI. |
| Camadas de file-mod do UNI2-IM | **CONFIRMED** (fonte) | Ordem das camadas em `ModFiles::Rebuild`; raízes para Mods, Packs, cache de zip, arquivos gerados. | Verificação em runtime de cada camada; casos extremos de normalização de caminhos do Windows. |
| Asset packs do UNI2-IM | **CONFIRMED** (fonte) | Convenções de diretório e ordem de busca de `BasePals`, `Patches`, `StageIcons`; semeadura/varredura em runtime de `Shaders`. | Resultados renderizados reais; formatos binários de arquivos `.pack`. |
| Distribuição/atualizações do UNI2-IM | **CONFIRMED** (fonte) | Formatos de manifesto, fluxo de catálogo, regras de host confiável e checksum, allowlist/rollback do atualizador, scripts de empacotamento. | Comportamento de rede (redirecionamentos WinINet/TLS), limites da API GitHub, bloqueio de arquivos do Windows, realidade da atestação de release. |
| Afirmações da comunidade | **UNSUPPORTED / UNKNOWN** | Pistas identificadas: Hantei-kun (`.pal`), inbirth.wiki.gg (galeria de retratos), notas de formato da wiki do UNI2-IM. | Não verificadas de forma independente; nenhum código ou asset usado. |
| Servidor MCP e Skills (este projeto) | **CONFIRMED** (este projeto) | Servidor MCP stdio local expondo 15 ferramentas e recursos somente leitura de `docs/`/`skills/`; quatro skills `SKILL.md` validadas por `docs check`; testes de protocolo, limites e travessia executados em subprocessos reais no Linux e no Python 3.13.5 do Windows sob Wine 10 (E-007, E-008). | Sem novo conhecimento de formato, sem escritores, sem pixels ou comportamento em runtime; não testado em sessão GUI de MCP/OpenCode, Windows nativo ou runtime do UNI2-IM no jogo; texto das skills não avaliado por modelo. |
| Documentação localizada (este projeto) | **CONFIRMED** (este projeto) | Espelhos completos em pt-BR e espanhol de cada página em `docs/`, documentos de política raiz localizados (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) e cópias de referência das skills (`SKILL.pt-BR.md`, `SKILL.es.md`); completude, texto não vazio e links verificados por `docs check` e testes (E-009). | Deriva de tradução após futuras edições em inglês; sem revisão externa por falante nativo ou verificação automática de equivalência semântica. |

## Cobertura do kit (verificada por testes e arquivos reais)

| Capacidade | Comando | Status |
|---|---|---|
| Varrer índices de `d/` | `uni2-mod-doc archive scan <d_dir>` | Implementado; verificado no jogo instalado (0 erros, 0 avisos). |
| Inspecionar um índice | `archive info`, `archive list` | Implementado; sintético + real. |
| Extrair uma entrada de arquivo | `archive extract`, `archive extract-path` | Implementado; verificado em 3 entradas reais; regras seguras de sobrescrita/limites/caminho testadas. |
| Inspecionar / validar `.pat` | `pat inspect`, `pat validate` | Implementado; verificado em 3 arquivos reais. |
| Extrair DDS de atlas PAT | `pat extract-dds` | Implementado; verificado em 3 arquivos reais (7 payloads DDS, 4 de RLE). |
| Decodificar RLE | `pat.rle_decode` | Implementado; testado com streams sintéticos e reais. |
| Validação de registro | `registry list`, `registry validate` | Implementado; testado. |
| Verificação de docs/higiene do repositório | `docs check` | Implementado; testado; agora também valida skills, presença de `opencode.json` e traduções completas em pt-BR/espanhol com links válidos. |
| Servidor MCP sobre stdio | `mcp serve --root .` | Implementado (0.2.0); 15 ferramentas + recursos `uni2://docs/` e `uni2://skills/`; testes de protocolo por subprocesso; 13 somente leitura, 2 extratores com saída explícita; verificado no Linux e no Python 3.13.5 do Windows via Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Quatro skills implementadas (0.2.0), com cópias de referência pt-BR/es (0.3.0); frontmatter/corpo validados por `docs check` e `tests/test_skills.py`; registradas via `opencode.json`. |
| Traduções de documentação | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Espelhos completos adicionados (0.3.0); completude de traduções e links verificados por `docs check` e testes. |
| Escrever / reempacotar / codificar / converter | — | Não implementado; condicionado (veja [ROADMAP.md](../../../ROADMAP.pt-BR.md)). |

## Mudanças recentes no status

- **2026-12-30 (0.3.0):** Espelhos completos da documentação em português do Brasil e espanhol
  (`docs/pt-BR/`, `docs/es/`), documentos de política raiz localizados e traduções de referência das
  skills, mais verificações de completude de traduções. A suíte do kit/CLI/MCP/traduções (34 testes) e
  as verificações com o jogo real também foram executadas com Python 3.13.5 do Windows sob Wine 10
  (E-008); Windows nativo e runtime do UNI2-IM no jogo continuam não testados.
- **2026-12-30 (0.2.0):** Servidor MCP stdio local e quatro Agent Skills adicionados sobre as
  funções somente leitura verificadas; nenhuma nova afirmação de formato. Lista de ferramentas,
  recursos, handshake de protocolo, proteções de limites/caminho e todas as 15 ferramentas são
  exercitadas por `tests/test_mcp.py`; a estrutura das skills é verificada por `docs check` e
  `tests/test_skills.py`.
- **2026-12-30 (0.1.0):** Base estabelecida. Leitores de arquivo e PAT verificados contra o jogo
  instalado; auditoria do código-fonte do UNI2-IM concluída para API v7, módulos, manifestos,
  bindings Lua, asset packs e distribuição; discrepâncias guia/fonte documentadas.
- Suposições de trabalho anteriores que se revelaram erradas (agora corrigidas nos docs):
  - A API nativa v2 de `MODDING_GUIDE.md` está desatualizada; a fonte define v7.
  - A lista de módulos em `MODDING_GUIDE.md` está incompleta (7 de 14 chaves).
  - `Assets = ...` em `addon.ini` é apenas exibição; a descoberta de assets é por convenção de
    diretório.

## Confiança na própria base

O comportamento do kit no subconjunto verificado é coberto por testes sintéticos/de repositório mais
2 testes opcionais com o jogo real (ignorados quando `UNI2_GAME_DIR` não está definido) e execuções
registradas com arquivos reais; a mesma suíte também passa com Python 3.13.5 do Windows sob Wine 10
(E-008). A completude das traduções é validada mecanicamente; a precisão do texto depende de revisão
contra a fonte em inglês. O servidor MCP reutiliza as mesmas funções testadas e adiciona testes de
protocolo/travessia/limites; as skills são instruções validadas estruturalmente, não executadas
independentemente por um modelo na CI. O principal risco residual é a **cobertura**: apenas 3 de 591
entradas `.pat` e nenhum dos formatos não verificados foram examinados em profundidade. O próximo
passo de pesquisa é um censo de tags PAT somente leitura em todas as entradas `.pat` para encontrar
tags e casos extremos fora do subconjunto do `PatReader`.

Veja [open-questions.md](open-questions.md) para o backlog e
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) para o que cada lacuna
significa na reconstrução de recursos.
