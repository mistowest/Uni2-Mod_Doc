# Matriz de prontidão para reconstrução

Esta matriz é o resumo autoritativo do que o kit pode fazer por formato ou domínio. Ela separa
**ler/inspecionar**, **validar**, **extrair** (cópia de bytes), **decodificar** (transformar um
stream codificado em seu payload) e **escrever/reconstruir**. A prontidão para escrita é
condicionada aos critérios em [README.md](README.md).

**Snapshot:** `uni2-mod-doc` 0.3.0, 2026-12-30. Nenhuma flag `write` ou `reconstruct` é verdadeira
em qualquer arquivo de metadados do registro, `reconstruction_implied` é `false` em todos os
lugares, e as ferramentas MCP, skills da 0.2.0 e a documentação localizada da 0.3.0 não adicionam
nenhuma superfície de escrita/reconstrução.

## Formatos registrados

| Formato | Confiança | Ler | Validar | Extrair | Decodificar | Escrever / reconstruir | Aceitação em runtime | Principais bloqueios |
|---|---|---|---|---|---|---|---|---|
| Índice de arquivo `d/` (`data-archive-index`) | CONFIRMED | Sim | Sim (mais rigoroso que o UNI2-IM) | Sim, entradas individuais | n/a | **Não** | Não testado | Dwords desconhecidos de cabeçalho/pasta/entrada; sem escritor de índice/arquivo; expectativas desconhecidas da engine; G1–G5. |
| `PAniDataFile` (`.pat`, `panidatafile-pat`) | CONFIRMED (subconjunto estrutural) | Sim, subconjunto de tags de `PatReader` | Sim (verificações estruturais + DDS/RLE) | Payloads DDS de atlas | Sim para atlas RLE | **Não** | Não testado | Q-01 tags desconhecidas; Q-02 semântica de campos; Q-03 IDs de atlas compartilhados; sem codificador RLE; sem escritor; apenas 3 de 591 arquivos examinados; G1–G5. |
| RLE de atlas PAT (`pat-rle-atlas`) | CONFIRMED | Sim | Sim (conclusão/consumo) | n/a | Sim | **Não** (sem codificador) | Não testado | Codificador e round-trip não testados; casos extremos (por exemplo count 0, bytes excedentes no stream) não foram levantados em todos os arquivos; G2–G4. |
| Contêiner de textura DDS (`dds`) | CONFIRMED (cabeçalho + payloads observados) | Cabeçalho/metadados | Cabeçalho/dimensões/tamanho | Sim, bytes de payload de PAT | Sem decodificação de pixels | **Não** | Não testado | Sem codec de pixels, sem escritor DDS, mipmaps/outros formatos não verificados; DDS soltos de palco não examinados; G1–G4. |
| HA6 (`ha6`) | UNKNOWN | Não | Não | Apenas cópia genérica de arquivo | Não | **Não** | Não testado | Layout totalmente desconhecido; Q-06. |
| PAL (`pal`) | UNKNOWN | Não | Não | Apenas cópia genérica de arquivo | Não | **Não** | Não testado | Layout desconhecido; não deve ser inferido dos PNGs `BasePals`; Q-05. |
| Modelo de palco fbxex (`fbxex-stage-model`) | UNKNOWN | Não | Não | Apenas cópia genérica de arquivo | Não | **Não** | Não testado | Afirmações da wiki não verificadas; layout do contêiner desconhecido; Q-07. |

"Cópia genérica de arquivo apenas" significa que o comando `archive extract`, independente de
formato, pode copiar os bytes da entrada; ele não os interpreta nem valida.

## Outros domínios (não são formatos registrados)

| Domínio | O que se sabe | Ferramentas | Status de reconstrução |
|---|---|---|---|
| Áudio (entradas `.wav`, packs de som) | 11,907 entradas `.wav`; módulos `Music`/`VoicesAndSound` do UNI2-IM; afirmações da wiki sobre substituição por Ogg Vorbis | Nenhuma (apenas cópia de arquivo) | **Não**; formatos e regras de substituição não verificados (Q-08). |
| Replays | Funções `uni2.replay` registradas, incluindo helpers de replay compacto; arquivos ficam fora de `d/` | Nenhuma | **Não**; layout desconhecido (Q-09). |
| Animação | Patterns/sprites existem em `.pat`; nenhum dado de timing/keyframe verificado | Apenas inspeção estrutural de PAT | **Não**; semântica e reprodução desconhecidas. |
| Paletas (runtime) | Módulo `Palettes` e busca de PNG `BasePals` confirmados na fonte | Nenhuma | **Não**; layout da folha `BasePals` desconhecido (Q-10), `.pal` desconhecido (Q-05). |
| Personagens | Entradas em `data/` e contagem de `.ha6`; convenção de nomes `BasePals` | Apenas cópia de arquivo | **Não**; formatos de dados de personagem desconhecidos (Q-06). |
| Palcos | Entradas `bg`, nomes de arquivos de palco, formato do pack `StageIcons` analisado pela fonte do UNI2-IM (não pelo nosso kit) | Apenas cópia de arquivo | **Não**; formatos de modelo/textura/lista não verificados (Q-07). |

## Checklist de portões para um futuro escritor

Use isto como modelo de PR/revisão. Um escritor não é aceito até que cada caixa aplicável tenha
evidência em [evidence-log.md](../research/evidence-log.md) e testes em `tests/`.

- [ ] **G1 Evidência:** layout/campos documentados com citações do jogo + fonte; campos desconhecidos
      listados e comprovadamente invariantes ou preservados.
- [ ] **G2 Round-trip sintético:** codificador testado em fixtures sintéticos; round-trip idêntico em
      bytes quando esperado.
- [ ] **G3 Round-trip com arquivos reais:** hashes de reconstrução sem alterações coincidem em uma
      amostra temporária fora do repositório (ou diferenças são explicadas).
- [ ] **G4 Aceitação em runtime:** testado no Windows com a build fixada do jogo e a versão do
      UNI2-IM; observações registradas.
- [ ] **G5 Segurança/higiene:** proteções de sobrescrita/caminho testadas; nenhum asset do jogo em
      commit; docs e registro atualizados sem afirmar mais do que foi verificado.

## Como o registro reflete isto

- `schemas/resource-formats/registry.json` lista apenas ferramentas somente leitura para os quatro
  formatos confirmados e ferramentas vazias para os três desconhecidos.
- Cada arquivo de metadados tem flags booleanas explícitas; `write` e `reconstruct` são `false`.
- `uni2-mod-doc registry validate` falha se os metadados afirmarem `reconstruction_implied: true`,
  se uma flag de ferramenta proibida estiver definida, ou se as ferramentas do registro e as flags
  dos metadados discordarem.
- `uni2-mod-doc docs check` também rejeita extensões de assets do jogo e binários na árvore.

## Veja também

- [Visão geral da reconstrução](README.md)
- [Índice de formatos](../formats/README.md)
- [Status da pesquisa](../research/research-status.md)
- [Questões em aberto](../research/open-questions.md)
- [Roadmap](../../../ROADMAP.pt-BR.md)
