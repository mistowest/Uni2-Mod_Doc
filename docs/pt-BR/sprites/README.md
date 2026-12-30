# Sprites e partes

Sprites em UNI2 são armazenados dentro de arquivos `PAniDataFile` (`.pat`). Um arquivo `.pat`
guarda **padrões** nomeados (listas de sprites), **partes** (retângulos que referenciam um atlas) e
**atlas** (payloads de textura que decodificam para DDS).

**Confiança:** CONFIRMED (subconjunto estrutural) para a varredura de tags e posições de campos,
verificado em profundidade em três arquivos `.pat` reais, estruturalmente em **todas as 591**
entradas `.pat` instaladas com 0 problemas (E-004, E-011), e comparado com
`src/Screens/PatReader.cpp` no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` do UNI2-IM.
**UNKNOWN** para semântica dos campos, renderização, decodificação de pixels, frequência de tags
desconhecidas, resolução compartilhada de atlas e reconstrução.

- Referência de formato: [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)
- Saída de textura: [formats/dds.md](../formats/dds.md)
- Evidência: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011

## O modelo até onde foi verificado

```text
PAniDataFile
  patterns[]          P_ST + optional PANA (name), sprite list ending at P_ED
    sprites[]         PRST (id), PRID (part), PRXY (x,y), PRZM (zoom),
                      PRCL (tint), PRPR (priority), PRAL (blend), PRA3 (angles), PRAS
  parts[id]           PPST + PPNA (name), PPUV (uv), PPCC (pivot), PPSS (size),
                      PPTP (atlas id), PPTE (reference size), ..., PPED
  atlases[]           PGST + PGNM (name), PGT2 (dimensions, format, DDS or RLE),
                      PGTE (reference size), PGED
```

### Partes

- IDs de parte são inteiros de 32 bits do cabeçalho `PPST`. Uma parte posterior com o mesmo ID
  substitui a anterior (nosso parser avisa `duplicate_part_id`).
- `PPTP` fornece o ID do atlas; `PPUV` fornece `u, v, w, h`; `PPCC` fornece o pivô `x, y`; `PPSS`
  fornece `width, height`; `PPNA` fornece o nome. `PPTE` (dois u16 em +4) é exposto como
  `reference_size`; `PGTE` é a contraparte do atlas; os significados em runtime são **UNKNOWN**.
- Nos três arquivos verificados em profundidade: 198, 219 e 37 partes; 0, 3 e 1 nomes de parte
  vazios.
- Em todos os 591 arquivos: 93.938 partes, todas com `PPTE` (dimensões de 32 a 2.048, nenhum valor
  zero); `PPSS.width == (PPUV.w * PPTE.width) // 256` e o equivalente para altura valem para
  93.915/93.938 partes (99,976%); 23 partes discrepantes em 8 grupos deduplicados (apenas IDs em
  E-011).
- Partes podem referenciar IDs de atlas que não têm bloco `PGST` no mesmo arquivo: 9, 12 e 8
  partes nos três arquivos verificados em profundidade; em todos os arquivos, 64.891/88.082
  referências `PPTP` não zero (73,67%) apontam para um ID de atlas não embutido no mesmo arquivo
  (543 arquivos afetados; 44 arquivos resolvem internamente todas as referências; 121 IDs ausentes
  distintos e 20 IDs presentes observados). O motivo é **UNKNOWN** (Q-03).

### Sprites

- Cada `PRST` inicia um sprite e define seu `id`. Tags subsequentes até o próximo `PRST` ou `P_ED`
  se aplicam ao sprite atual.
- Campos expostos pelo leitor: `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`,
  `blend`, `pitch`, `yaw`, `turns`, `pras`.
- Padrões quando as tags estão ausentes: `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`.
- Nos três arquivos verificados em profundidade, todo sprite referenciou um ID de parte existente;
  os totais de sprites foram 2.082, 5.391 e 639 em 795, 322 e 23 padrões. Em todos os 591
  arquivos: 78.422 padrões, 675.695 sprites, 0 referências sprite→parte ausentes, 25 arquivos com
  nomes de padrão duplicados (150 ocorrências extras) e 12 padrões `P_ST` sem nome/sem `PANA` em 3
  arquivos (o parser continua estruturalmente com `has_pana=false`; o `PatReader` para ali). `PRAS`
  ocorre 1.772 vezes em 4 arquivos.

### Atlas e texturas

- O armazenamento do atlas é **direto** quando `packed == surface + 128`; caso contrário, o atlas
  é um fluxo RLE (comprimento do fluxo em `PGT2+36`, comprimento simples em `PGT2+40`, dados em
  `PGT2+44`).
- Nos três arquivos verificados em profundidade, quatro atlas RLE decodificaram exatamente para seu
  comprimento simples declarado e consumiram todo o fluxo declarado. Em todos os 591 arquivos: 911
  atlas, 911 cabeçalhos `DDS ` válidos, 480 diretos + 431 RLE, 431/431 RLE completos; formatos
  numérico 21 (583), `DXT5` (318), `DXT1` (10).
- Os payloads extraídos são DDS (cabeçalho de 128 bytes + superfície). Veja
  [formats/dds.md](../formats/dds.md); entradas DDS soltas foram levantadas separadamente (2.809
  arquivos; E-016).

## O que não está verificado

- O que coordenadas, zoom, tinta, mesclagem, prioridade, pivô, UV, ângulo e valores de `PRAS`
  significam em runtime (Q-02).
- Como a engine resolve IDs de atlas não definidos no mesmo arquivo (Q-03).
- Tags desconhecidas puladas por ressincronização nos 591 arquivos `.pat` (Q-01).
- Decodificação de pixels das superfícies DDS, transparência, espaços de cor e ordem de
  renderização.
- Se um `.pat` ou atlas modificado é aceito pelo jogo (Q-04).

## Trabalhando com sprites

```bash
# Structural summary of one .pat (no files written)
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat

# Dump full structural JSON for analysis
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json > /tmp/uni2/sys_combo00.json

# Extract atlas textures to a temp directory (game assets; never commit)
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

O kit de ferramentas é **somente leitura** para arquivos `.pat`: não há editor de sprites,
repacker de atlas, codificador RLE nem escritor DDS. Veja
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Fontes

- `src/Screens/PatReader.cpp:73-137,139-211,213-350,352-409,436-478`
- `docs/research/evidence-log.md` E-004, E-005, E-011, E-016
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`, `dds.json`
