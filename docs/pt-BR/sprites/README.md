# Sprites e partes

Sprites em UNI2 são armazenados dentro de arquivos `PAniDataFile` (`.pat`). Um arquivo `.pat`
guarda **padrões** nomeados (listas de sprites), **partes** (retângulos que referenciam um atlas) e
**atlas** (payloads de textura que decodificam para DDS).

**Confiança:** CONFIRMED (subconjunto estrutural) para a varredura de tags e posições de campos,
verificado em três arquivos `.pat` reais e comparado com `src/Screens/PatReader.cpp` no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` do UNI2-IM. **UNKNOWN** para semântica dos campos,
renderização, decodificação de pixels e as 588 entradas `.pat` restantes no jogo instalado.

- Referência de formato: [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)
- Saída de textura: [formats/dds.md](../formats/dds.md)
- Evidência: [evidence-log.md](../research/evidence-log.md) E-004, E-005

## O modelo até onde foi verificado

```text
PAniDataFile
  patterns[]          P_ST + PANA (name), sprite list ending at P_ED
    sprites[]         PRST (id), PRID (part), PRXY (x,y), PRZM (zoom),
                      PRCL (tint), PRPR (priority), PRAL (blend), PRA3 (angles)
  parts[id]           PPST + PPNA (name), PPUV (uv), PPCC (pivot), PPSS (size),
                      PPTP (atlas id), ..., PPED
  atlases[]           PGST + PGNM (name), PGT2 (dimensions, format, DDS or RLE), PGED
```

### Partes

- IDs de parte são inteiros de 32 bits do cabeçalho `PPST`. Uma parte posterior com o mesmo ID
  substitui a anterior (nosso parser avisa `duplicate_part_id`).
- `PPTP` fornece o ID do atlas; `PPUV` fornece `u, v, w, h`; `PPCC` fornece o pivô `x, y`; `PPSS`
  fornece `width, height`; `PPNA` fornece o nome.
- Nos três arquivos verificados: 198, 219 e 37 partes; 0, 3 e 1 nomes de parte vazios.
- Partes podem referenciar IDs de atlas que não têm bloco `PGST` no mesmo arquivo (9, 12 e 8
  partes nos três arquivos). O motivo é **UNKNOWN** (Q-03).

### Sprites

- Cada `PRST` inicia um sprite e define seu `id`. Tags subsequentes até o próximo `PRST` ou `P_ED`
  se aplicam ao sprite atual.
- Campos expostos pelo leitor: `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`,
  `blend`, `pitch`, `yaw`, `turns`.
- Padrões quando as tags estão ausentes: `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`.
- Nos três arquivos verificados, todo sprite referenciou um ID de parte existente; os totais de
  sprites foram 2,082, 5,391 e 639 em 795, 322 e 23 padrões.

### Atlas e texturas

- O armazenamento do atlas é **direto** quando `packed == surface + 128`; caso contrário, o atlas
  é um fluxo RLE (comprimento do fluxo em `PGT2+36`, comprimento simples em `PGT2+40`, dados em
  `PGT2+44`).
- Quatro atlas RLE nos três arquivos de amostra decodificaram exatamente para o comprimento
  simples declarado e consumiram todo o fluxo declarado.
- Os payloads extraídos são DDS (cabeçalho de 128 bytes + superfície). Formatos observados:
  numérico 21 (ARGB de 32 bits) e `DXT5`. Veja [formats/dds.md](../formats/dds.md).

## O que não está verificado

- O que coordenadas, zoom, tinta, mesclagem, prioridade, pivô, UV e valores de ângulo significam em
  runtime (Q-02).
- Como a engine resolve IDs de atlas que não estão definidos no mesmo arquivo (Q-03).
- Tags desconhecidas puladas por ressincronização nas outras 588 entradas `.pat` (Q-01).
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
- `docs/research/evidence-log.md` E-004, E-005
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`, `dds.json`
