# Visão geral da reconstrução

**Reconstrução** significa produzir um arquivo que o jogo (ou o UNI2-IM) aceite no lugar de um
recurso original. É um problema separado da **extração**: copiar bytes de um arquivo ou decodificar
um payload não prova nada sobre se um arquivo modificado ou reconstruído carregará, renderizará ou
se comportará corretamente.

> **Status atual (0.4.0): nenhuma reconstrução está implementada ou é afirmada.** O kit, o servidor
> MCP e as skills são somente leitura, exceto pela extração para caminhos explícitos escolhidos pelo
> chamador. Não há reempacotador de arquivos, escritor de PAT, codificador RLE, codificador DDS,
> escritor de paletas, conversor de modelos ou pipeline de áudio. Veja
> [readiness-matrix.md](readiness-matrix.md) para o detalhamento por formato.

## Por que extração não é reconstrução

Para que um recurso seja reconstruído, pelo menos cinco coisas precisam ser conhecidas:

1. **Layout completo.** Todo byte do original deve ser compreendido ou preservado. Um parser que
   ressincroniza em tags conhecidas pode extrair alguns campos enquanto pula silenciosamente seções
   desconhecidas. Isso é suficiente para inspeção, mas não para reescrita fiel.
2. **Semântica dos campos.** Posições e tamanhos não bastam: unidades de coordenada, modos de
   blend, prioridades, convenções de UV, timing e referências da engine determinam se um arquivo
   reconstruído se comporta como o original.
3. **Codificação.** Ler um stream RLE ou um cabeçalho DDS não fornece um codificador. A
   compatibilidade de round-trip (decodificar → codificar → decodificar, e idealmente comparação
   byte a byte quando o formato permitir) deve ser testada.
4. **Aceitação em runtime.** O jogo deve carregar o arquivo reconstruído sem travar e mostrar o
   resultado pretendido. Isso exige testes de runtime controlados com UNI2-IM ou uma cópia do jogo,
   o que este projeto não realizou.
5. **Distribuição segura.** Mesmo um arquivo tecnicamente válido deve respeitar direitos autorais e
   a política de não incluir assets do projeto. Ferramentas podem operar sobre arquivos fornecidos
   pelo usuário; o repositório não deve conter recursos do jogo.

## O que está verificado hoje

| Área | Ler | Gravar / reconstruir | Evidência |
|---|---|---|---|
| Índice de arquivo `d/` | Analisado, validado, entradas extraídas; correlações de campos registradas | Nenhum | [data-archive-index.md](../formats/data-archive-index.md), E-003/E-010 |
| `PAniDataFile` (`.pat`) | Subconjunto estrutural analisado e validado em todos os 591 arquivos instalados (0 problemas) | Nenhum | [panidatafile-pat.md](../formats/panidatafile-pat.md), E-004/E-005/E-011 |
| RLE de atlas PAT | Decodificado; 431/431 atlas RLE instalados completos | Sem codificador | [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads) |
| Payloads DDS de atlas PAT | Cabeçalho validado, extraído byte a byte; 911/911 atlas PAT válidos | Sem escritor DDS ou codec de pixels | [dds.md](../formats/dds.md) |
| Entradas `.dds` soltas | Levantadas estruturalmente (2,809); sem parser no kit | Nenhum | [dds.md](../formats/dds.md), E-016 |
| `.ha6`, `.pal`, modelos de palco `fbxex` | Apenas observações estruturais; não analisados | Nenhum | [ha6.md](../formats/ha6.md), [pal.md](../formats/pal.md), [fbxex-stage-model.md](../formats/fbxex-stage-model.md) |
| `.cg`, `.img`, listas/CSV/TXT/áudio/replays | Levantamentos agregados somente leitura; sem parser no kit | Nenhum | [audio/README.md](../audio/README.md), [open-questions.md](../research/open-questions.md) |

O fato de todos os 591 arquivos `.pat` serem analisados sem problemas, 431 atlas RLE decodificarem
para o comprimento declarado e 911 payloads de atlas PAT terem cabeçalhos DDS válidos **não**
estabelece que um `.pat`, atlas ou DDS modificado seja aceito pelo jogo. Levantamentos estruturais
de outras extensões também não fornecem leitores, escritores ou aceitação em runtime.

## Portões para qualquer futuro escritor ou conversor

Toda futura capacidade de escrita deve passar por todos os portões abaixo, documentados no
evidence log e cobertos por testes, antes de ser exposta na CLI, no registro ou em qualquer
superfície de Skill/MCP:

| Portão | Requisito |
|---|---|
| **G1 — Evidência completa** | Layout e todas as tags/campos necessários para a operação estão documentados com evidência do jogo + código-fonte; campos ainda desconhecidos são comprovadamente invariantes ou preservados byte a byte. |
| **G2 — Round-trip sintético** | O codificador é testado em fixtures sintéticos com bytes conhecidos; decode(encode(x)) coincide com x e, quando o formato permite, encode(decode(original)) coincide com o original byte a byte. |
| **G3 — Round-trip com arquivos reais** | Em uma amostra de arquivos reais mantida fora do repositório, uma reconstrução sem alterações reproduz o hash original (ou uma diferença documentada e limitada). Hashes e contagens são registrados, nunca os assets. |
| **G4 — Aceitação em runtime** | O jogo com UNI2-IM carrega o arquivo reconstruído em um teste controlado; o resultado é registrado com build do jogo, commit do UNI2-IM e observações. Sem esse portão, o status permanece EXPERIMENTAL no melhor caso. |
| **G5 — Segurança e higiene** | Escritores recusam caminhos/sobrescritas inseguras por padrão, nunca modificam o jogo no local sem caminhos de saída explícitos e mantêm qualquer saída derivada do jogo fora do repositório. |

O registro já impõe duas invariantes estáticas: `reconstruction_implied` deve ser `false`, e as
flags de ferramenta `write`/`reconstruct` não podem ser `true` na linha 0.x. O servidor MCP e as
skills não expõem nenhuma ferramenta de escrita ou reconstrução; adicionar uma teria que passar
primeiro pelos portões acima.

## Ordem de pesquisa

O roadmap em [ROADMAP.md](../../../ROADMAP.pt-BR.md) ordena os pré-requisitos:

1. Censo de frequência de tags desconhecidas e auditoria de ressincronização em todas as 591 entradas
   `.pat` (Q-01); o censo estrutural de análise do arquivo inteiro está concluído (E-011).
2. Semântica de campos de sprite/part (Q-02) e referências compartilhadas de atlas (Q-03), incluindo
   as 64,891 referências `PPTP` não zero não resolvidas e 8 grupos discrepantes de `PPSS`.
3. Pesquisa de codificador RLE e escritor `.pat` (Q-04) somente depois de 1–2.
4. Novos levantamentos somente leitura ou testes de runtime controlados para `.pal` (Q-05), `.ha6`
   (Q-06), modelos de palco `fbxex` (Q-07), substituição de áudio (Q-08), replays (Q-09), paletas
   compartilhadas (Q-10) e as demais questões em aberto Q-11–Q-15. Levantamentos estruturais dessas
   áreas estão registrados em E-012–E-020, mas não constituem parsers nem testes de aceitação.

Até então, as ferramentas podem inspecionar, validar e extrair; não podem reconstruir.

## Fronteira legal e ética

- Recursos do jogo são protegidos por direitos autorais. A extração é apenas para pesquisa local;
  as saídas ficam fora do repositório e são apagadas quando não forem mais necessárias.
- Não distribua ferramentas que empacotem ou baixem assets do jogo.
- Jogo online com dados modificados do jogo está fora do escopo, a menos que ambos os lados rodem
  alterações idênticas; a própria documentação do UNI2-IM observa efeitos de versão de host para
  `GamePatches`.
- Veja [SECURITY.md](../../../SECURITY.pt-BR.md) e [CONTRIBUTING.md](../../../CONTRIBUTING.pt-BR.md).
