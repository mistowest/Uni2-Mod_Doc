# Matriz de prontidão para reconstrução

Esta matriz é o resumo autoritativo do que o kit pode fazer por formato ou domínio. Ela separa
**ler/inspecionar**, **validar**, **extrair** (cópia de bytes), **decodificar** (transformar um
stream codificado em seu payload) e **escrever/reconstruir**. A prontidão para escrita é
condicionada aos critérios em [README.md](README.md).

**Snapshot:** `uni2-mod-doc` 0.4.0, 2026-12-30. Nenhuma flag `write` ou `reconstruct` é verdadeira
em qualquer arquivo de metadados do registro, `reconstruction_implied` é `false` em todos os
lugares, e as ferramentas MCP, skills e a documentação localizada não adicionam nenhuma superfície
de escrita/reconstrução. Os levantamentos somente leitura da 0.4.0 adicionaram evidências agregadas
e scripts externos, não ferramentas de registro.

## Formatos registrados

| Formato | Confiança | Ler | Validar | Extrair | Decodificar | Escrever / reconstruir | Aceitação em runtime | Principais bloqueios |
|---|---|---|---|---|---|---|---|---|
| Índice de arquivo `d/` (`data-archive-index`) | CONFIRMED | Sim | Sim (mais rigoroso que o UNI2-IM) | Sim, entradas individuais | n/a | **Não** | Não testado | Significado pretendido dos dwords de cabeçalho/pasta/entrada correlacionados; 210 grupos de colisão de sufixo; sem escritor de índice/arquivo; expectativas desconhecidas da engine; G1–G5. |
| `PAniDataFile` (`.pat`, `panidatafile-pat`) | CONFIRMED (subconjunto estrutural) | Sim, subconjunto de tags de `PatReader` mais campos opcionais PANA/PRAS/PPTE/PGTE | Sim (verificações estruturais + DDS/RLE) | Payloads DDS de atlas | Sim para atlas RLE | **Não** | Não testado | Q-01 frequência de tags desconhecidas; Q-02 semântica de campos; Q-03 IDs de atlas compartilhados (64.891/88.082 refs); 8 grupos discrepantes deduplicados de `PPSS`; sem codificador RLE; sem escritor; G1–G5. |
| RLE de atlas PAT (`pat-rle-atlas`) | CONFIRMED | Sim | Sim (conclusão/consumo) | n/a | Sim | **Não** (sem codificador) | Não testado | Codificador e round-trip não testados; casos extremos construídos sinteticamente mas não levantados exaustivamente; G2–G4. |
| Contêiner de textura DDS (`dds`) | CONFIRMED (cabeçalho + payloads observados) | Cabeçalho/metadados | Cabeçalho/dimensões/tamanho | Sim, bytes de payload de PAT | Sem decodificação de pixels | **Não** | Não testado | Sem codec de pixels, sem escritor DDS; DDS soltos levantados apenas estruturalmente (2.809 arquivos; 15 arquivos de UI com mipmaps); semântica de `NVT3`/dword 72 **UNKNOWN**; G1–G4. |
| HA6 (`ha6`) | UNKNOWN | Não | Não | Apenas cópia genérica de arquivo | Não | **Não** | Não testado | Apenas prefixo de 49 bytes e ocorrências brutas de tags observados; gramática/semântica completas **UNKNOWN**; Q-06. |
| PAL (`pal`) | UNKNOWN | Não | Não | Apenas cópia genérica de arquivo | Não | **Não** | Não testado | Apenas layout de 133.136 B e correlação bloco/PLTE observados; semântica de formato/slot **UNKNOWN**; não deve ser inferido dos PNGs `BasePals` nem do formato `.pal` do próprio UNI2-IM; Q-05. |
| Modelo de palco fbxex (`fbxex-stage-model`) | UNKNOWN | Não | Não | Apenas cópia genérica de arquivo | Não | **Não** | Não testado | Apenas 29 `bg.fbx.bin` comparados estruturalmente com `bg.fbx.json`; semântica de conversão/runtime e reconstrução byte a byte não testadas; Q-07. |

"Cópia genérica de arquivo apenas" significa que o comando `archive extract`, independente de
formato, pode copiar os bytes da entrada; ele não os interpreta nem valida.

## Outros domínios (não são formatos registrados)

| Domínio | O que se sabe | Ferramentas | Status de reconstrução |
|---|---|---|---|
| Áudio (entradas `.wav`, packs de som) | 11.907 entradas `.wav` todas RIFF/WAVE PCM tag 1, 48 kHz, 16 bits, 0 erros de parsing; 29 listas de áudio / 5.794 atributos `file=`; auditoria da fonte do UNI2-IM de listas/packs de som (E-020) | Nenhuma (apenas cópia de arquivo) | **Não**; regras de substituição/conversão/cache em runtime **UNKNOWN** (Q-08). |
| Replays | 918 arquivos `.rep` apenas agregados: wrapper `UNI2IMRP` v3, deflate OK 918/918, payload magic `MBTLReplayFile\0\0`; auditoria da fonte (E-015) | Nenhuma | **Não**; semântica do registro interno e comportamento em runtime **UNKNOWN** (Q-09). |
| Animação | Patterns/sprites em `.pat`; censo estrutural 591/591; nenhum dado de timing/keyframe verificado | Apenas inspeção estrutural de PAT | **Não**; semântica e reprodução **UNKNOWN**. |
| Paletas (runtime) | Módulo `Palettes` e busca de PNG `BasePals` confirmados na fonte; 30 PNGs distribuídos inspecionados estruturalmente; `.pal` levantado apenas estruturalmente | Nenhuma | **Não**; layout da folha `BasePals` (Q-10) e `.pal` (Q-05) **UNKNOWN**. |
| Personagens | Entradas em `data/` e 143 `.ha6`; 112 `.cg` e 113 manifestos de projeto levantados; convenção de nomes `BasePals` | Apenas cópia de arquivo | **Não**; formatos de dados de personagem **UNKNOWN** (Q-06). |
| Palcos | 29 diretórios de palco com `bg.fbx.bin` estruturalmente comparável a `bg.fbx.json`; cabeçalhos de 84 `.img`; 735 `.dds` de palco; formato do pack `StageIcons` lido pela fonte do UNI2-IM (não pelo nosso kit) | Apenas cópia de arquivo | **Não**; semântica de modelo/textura/lista **UNKNOWN** (Q-07, Q-15). |
| Listas, CSV, TXT, `.cg`, `.img` | Levantamentos agregados estruturais: 170 `.lst`, 1.785 `.csv`, 924 `.txt`, 112 `.cg`, 84 `.img` (E-012, E-013, E-018) | Apenas cópia de arquivo | **Não**; sem parsers ou escritores no kit. |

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
