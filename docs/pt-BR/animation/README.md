# Animação

`PAniDataFile` (`.pat`) é o contêiner que guarda **padrões** nomeados de sprites, e os padrões são
o mais próximo de dados de animação que este projeto verificou. O que os campos significam para
reprodução e temporização **não** foi verificado.

**Confiança:** CONFIRMED (subconjunto estrutural) para a varredura de tags de
padrão/sprite/parte (veja [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)).
**UNKNOWN** para temporização, quadros-chave, interpolação, ordem de reprodução, repetição,
mesclagem e renderização.

## O que está confirmado

- Um `.pat` começa com zero ou mais blocos de padrão (`P_ST` seguido de `PANA` com comprimento de
  1 byte e nome), depois partes de nível superior (`PPST`) e atlas (`PGST`) até `_END`
  (`src/Screens/PatReader.cpp:352-422,436-461`).
- Cada padrão contém uma lista ordenada de sprites. Cada sprite começa com `PRST` e carrega tags
  para ID de parte (`PRID`), posição (`PRXY`), zoom (`PRZM`), matiz (`PRCL`), prioridade (`PRPR`),
  mesclagem (`PRAL`) e ângulos (`PRA3`).
- `P_ED` encerra um padrão; `PPED` encerra uma parte; `PGED` encerra um atlas.
- A busca de padrão primeiro tenta um nome exato, depois um nome sem espaços e tabulações nas
  extremidades (`PatReader.cpp:424-432,463-478`).
- Contagens da amostra verificada:

| Arquivo | Padrões | Sprites | Média de sprites/padrão | Partes | Atlas |
|---|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 2.6 | 198 | 3 |
| `round_d00.pat` | 322 | 5,391 | 16.7 | 219 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 27.8 | 37 | 1 |

- Nenhum nome de padrão duplicado foi encontrado nos três arquivos; todo sprite referenciou um ID
  de parte existente.
- Tags desconhecidas são puladas por ressincronização de bytes; tags desconhecidas dentro de um
  padrão são puladas um byte por vez (`PatReader.cpp:379-385`).

## O que não está verificado

- **Temporização e quadros-chave.** Nenhuma duração de quadro, tabela de quadros-chave ou curva de
  interpolação foi identificada. Não está estabelecido se cada padrão é um quadro, uma pose, uma
  linha do tempo ou outra coisa.
- **Semântica dos campos.** Unidades e efeitos de `x/y`, `zoom`, `tint`, `priority`, `blend`,
  `pitch/yaw/turns`, pivô e valores UV (Q-02).
- **Reprodução.** Como o jogo seleciona padrões, os sequencia, repete ou mescla sprites.
- **Gramática completa.** O subconjunto de tags usado por `PatReader` não é uma gramática completa;
  um censo de todas as 591 entradas `.pat` está pendente (Q-01).
- **Reconstrução.** Não há escritor, codificador RLE nem teste em runtime (Q-04).

## Uso prático hoje

Você pode inspecionar os dados estruturais de padrão/sprite e extrair as texturas dos atlas:

```bash
uni2-mod-doc pat inspect /tmp/uni2/round_d00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/round_d00.pat /tmp/uni2/round_d00-dds
```

O JSON inclui o nome, deslocamento, comprimento do nome, contagem de sprites de cada padrão e (no
JSON completo) os campos de cada sprite. Mantenha as texturas extraídas fora do repositório.

## Fontes

- `src/Screens/PatReader.cpp:301-478`
- `docs/research/evidence-log.md` E-004, E-005
- [open-questions.md](../research/open-questions.md) Q-01, Q-02, Q-04
