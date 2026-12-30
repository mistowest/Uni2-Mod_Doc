# Animação

`PAniDataFile` (`.pat`) é o contêiner que guarda **padrões** nomeados de sprites, e os padrões são
o mais próximo de dados de animação que este projeto verificou. O que os campos significam para
reprodução e temporização **não** foi verificado.

**Confiança:** CONFIRMED (subconjunto estrutural) para a varredura de tags de padrão/sprite/parte
em todas as 591 entradas `.pat` instaladas (E-011; veja
[formats/panidatafile-pat.md](../formats/panidatafile-pat.md)). **UNKNOWN** para temporização,
quadros-chave, interpolação, ordem de reprodução, repetição, mesclagem, semântica de `PRAS` e
renderização.

## O que está confirmado

- Um `.pat` começa com zero ou mais blocos de padrão (`P_ST` seguido de `PANA` com comprimento de
  1 byte e nome), depois partes de nível superior (`PPST`) e atlas (`PGST`) até `_END`
  (`src/Screens/PatReader.cpp:352-422,436-461`). `PANA` é opcional nos arquivos instalados: 12
  padrões `P_ST` sem nome ocorrem em 3 arquivos; nosso parser continua a varredura estrutural e
  registra `patterns_without_pana`, enquanto `PatReader` para (E-011).
- Cada padrão contém uma lista ordenada de sprites. Cada sprite começa com `PRST` e carrega tags
  para ID de parte (`PRID`), posição (`PRXY`), zoom (`PRZM`), matiz (`PRCL`), prioridade (`PRPR`),
  mesclagem (`PRAL`), ângulos (`PRA3`) e `PRAS` (dois i32, 1,772 ocorrências).
- `P_ED` encerra um padrão; `PPED` encerra uma parte; `PGED` encerra um atlas.
- A busca de padrão primeiro tenta um nome exato, depois um nome sem espaços e tabulações nas
  extremidades (`PatReader.cpp:424-432,463-478`).
- Contagens da amostra verificada (E-004):

| Arquivo | Padrões | Sprites | Média de sprites/padrão | Partes | Atlas |
|---|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 2.6 | 198 | 3 |
| `round_d00.pat` | 322 | 5,391 | 16.7 | 219 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 27.8 | 37 | 1 |

- Censo completo dos arquivos instalados (E-011): **591/591** arquivos analisados com 0 problemas;
  78,422 padrões, 675,695 sprites, 93,938 partes, 911 atlas; 0 referências sprite→parte ausentes;
  25 arquivos contêm nomes de padrão duplicados (150 ocorrências excedentes); 93,915/93,938 partes
  seguem a relação de tamanho `PPSS` a partir de `PPUV` e `PPTE` (99.976%; 23 partes atípicas em 8
  grupos deduplicados).
- Tags desconhecidas são puladas por ressincronização de bytes; tags desconhecidas dentro de um
  padrão são puladas um byte por vez (`PatReader.cpp:379-385`).

## O que não está verificado

- **Temporização e quadros-chave.** Nenhuma duração de quadro, tabela de quadros-chave ou curva de
  interpolação foi identificada. Não está estabelecido se cada padrão é um quadro, uma pose, uma
  linha do tempo ou outra coisa. O significado de `PRAS` em runtime é **UNKNOWN**.
- **Semântica dos campos.** Unidades e efeitos de `x/y`, `zoom`, `tint`, `priority`, `blend`,
  `pitch/yaw/turns`, `PRAS`, pivô, UV e tamanhos de referência `PPTE`/`PGTE` (Q-02).
- **Reprodução.** Como o jogo seleciona padrões, os sequencia, repete ou mescla sprites.
- **Gramática completa.** Tags desconhecidas puladas por ressincronização não foram enumeradas em
  todos os 591 arquivos (Q-01); 64,891/88,082 referências `PPTP` não zero apontam para IDs de atlas
  não embutidos no mesmo arquivo (Q-03).
- **Reconstrução.** Não há escritor, codificador RLE nem teste em runtime (Q-04).

## Uso prático hoje

Você pode inspecionar os dados estruturais de padrão/sprite e extrair as texturas dos atlas:

```bash
uni2-mod-doc pat inspect /tmp/uni2/round_d00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/round_d00.pat /tmp/uni2/round_d00-dds
```

O JSON inclui `counts.patterns_without_pana`, o nome, deslocamento, comprimento do nome,
`has_pana`, contagem de sprites de cada padrão e (no JSON completo) os campos de cada sprite
(incluindo `pras`). Cada parte inclui `reference_size` quando `PPTE` está presente, e cada atlas
inclui `reference_size` de `PGTE`. Mantenha as texturas extraídas fora do repositório.

## Fontes

- `src/Screens/PatReader.cpp:301-478`
- `docs/research/evidence-log.md` E-004, E-005, E-011
- [open-questions.md](../research/open-questions.md) Q-01, Q-02, Q-03, Q-04
