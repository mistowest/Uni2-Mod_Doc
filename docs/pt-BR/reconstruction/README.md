# Visão geral da reconstrução

**Reconstrução** significa produzir um arquivo que o jogo (ou o UNI2-IM) aceite no lugar de um
recurso original. É um problema separado da **extração**: copiar bytes de um arquivo ou decodificar
um payload não prova nada sobre se um arquivo modificado ou reconstruído carregará, renderizará ou
se comportará corretamente.

> **Status atual (0.3.0): nenhuma reconstrução está implementada ou é afirmada.** O kit, o servidor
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
   resultado pretendido. Isso exige testes de runtime no Windows com UNI2-IM ou uma cópia do jogo,
   o que esta base não realizou.
5. **Distribuição segura.** Mesmo um arquivo tecnicamente válido deve respeitar direitos autorais e
   a política de não incluir assets do projeto. Ferramentas podem operar sobre arquivos fornecidos
   pelo usuário; o repositório não deve conter recursos do jogo.

## O que está verificado hoje

| Área | Ler | Gravar / reconstruir | Evidência |
|---|---|---|---|
| Índice de arquivo `d/` | Analisado, validado, entradas extraídas | Nenhum | [data-archive-index.md](../formats/data-archive-index.md), E-003 |
| `PAniDataFile` (`.pat`) | Subconjunto estrutural analisado e validado | Nenhum | [panidatafile-pat.md](../formats/panidatafile-pat.md), E-004/E-005 |
| RLE de atlas PAT | Decodificado; conclusão e consumo registrados | Sem codificador | [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads) |
| Payloads DDS de atlas PAT | Cabeçalho validado, extraído byte a byte | Sem escritor DDS ou codec de pixels | [dds.md](../formats/dds.md) |
| `.ha6`, `.pal`, modelos de palco `fbxex` | Não analisados | Nenhum | [ha6.md](../formats/ha6.md), [pal.md](../formats/pal.md), [fbxex-stage-model.md](../formats/fbxex-stage-model.md) |
| Áudio, replays | Não analisados | Nenhum | [audio/README.md](../audio/README.md), [open-questions.md](../research/open-questions.md) Q-08/Q-09 |

O fato de três arquivos `.pat` serem analisados sem problemas, quatro atlas RLE decodificarem para
o comprimento declarado e sete payloads DDS terem cabeçalhos válidos **não** estabelece que um
`.pat`, atlas ou DDS modificado seja aceito pelo jogo.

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

1. Censo completo de tags em modo somente leitura em todas as 591 entradas `.pat` (Q-01).
2. Semântica de campos de sprite/part (Q-02) e referências compartilhadas de atlas (Q-03).
3. Pesquisa de codificador RLE e escritor `.pat` (Q-04) somente depois de 1–2.
4. Investigações separadas de `.pal` (Q-05), `.ha6` (Q-06), modelos de palco `fbxex` (Q-07),
   áudio (Q-08) e replays (Q-09).

Até então, as ferramentas podem inspecionar, validar e extrair; não podem reconstruir.

## Fronteira legal e ética

- Recursos do jogo são protegidos por direitos autorais. A extração é apenas para pesquisa local;
  as saídas ficam fora do repositório e são apagadas quando não forem mais necessárias.
- Não distribua ferramentas que empacotem ou baixem assets do jogo.
- Jogo online com dados modificados do jogo está fora do escopo, a menos que ambos os lados rodem
  alterações idênticas; a própria documentação do UNI2-IM observa efeitos de versão de host para
  `GamePatches`.
- Veja [SECURITY.md](../../../SECURITY.pt-BR.md) e [CONTRIBUTING.md](../../../CONTRIBUTING.pt-BR.md).
