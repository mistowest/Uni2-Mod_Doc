# PAniDataFile (`.pat`)

`PAniDataFile` (`.pat`) é um contêiner baseado em tags usado para folhas de sprites, arte de tela e
camadas de objetos de palco. Ele armazena **patterns** (listas de sprites) nomeados, **parts**
(retângulos que referenciam um atlas) e **atlas** (payloads de textura, às vezes comprimidos por
RLE, que decodificam para DDS).

**Confiança:** CONFIRMED (subconjunto estrutural) para a assinatura, deslocamento do corpo,
varredura de tags, campos de pattern e sprite, campos de part, campos de atlas, decodificação RLE
e payloads DDS. Verificado em profundidade em três arquivos (E-004), depois analisado somente
leitura em **591/591** entradas `.pat` instaladas com 0 problemas (E-011), e conferido com
`src/Screens/PatReader.cpp` no commit do UNI2-IM `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`.
**UNKNOWN** para a gramática completa, tags desconhecidas, significado em runtime de
`PRAS`/`PPTE`/`PGTE`, semântica dos valores discrepantes de `PPSS`, timing de animação, semântica
de renderização e reconstrução em runtime.

- Metadados do registro: [`panidatafile-pat.json`](../../../schemas/resource-formats/panidatafile-pat.json)
- Metadados RLE: [`pat-rle-atlas.json`](../../../schemas/resource-formats/pat-rle-atlas.json)
- Kit: `src/uni2_mod_doc/pat.py`
- Evidência: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011

> **Somente leitura.** O parser e o extrator nunca gravam arquivos `.pat`, nunca recodificam RLE
> e não afirmam que o jogo aceitará um `.pat` modificado ou reconstruído. Veja
> [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Layout geral

`PatReader.cpp` não verifica uma assinatura; começa a ler no byte `0x20` (`kBody`, linha 7). Nosso
parser verifica se os bytes 0–11 são `PAniDataFile` e relata um erro caso contrário.

```text
0x00  "PAniDataFile" signature (12 bytes)   [checked by our parser; not by PatReader]
...   bytes up to 0x20 not interpreted
0x20  optional "_STR" tag (4 bytes)
      zero or more pattern blocks, each starting with "P_ST"
      then a sequence of top-level blocks until "_END":
        "PPST" + id (i32) + part body
        "PGST" + id (i32) + atlas body
        other bytes skipped by tag resynchronisation
      "_END" (4 bytes)
```

`_STR` só é consumido se estiver em `0x20` (`PatReader.cpp:413-416`). Patterns são lidos somente
enquanto `P_ST` estiver no deslocamento atual e restarem pelo menos 8 bytes (`:418-419`). Após o
loop de patterns, o loop de nível superior exige `at + 8 <= size` e para em `_END` (`:442-460`).

### Ressincronização

Quando uma tag desconhecida é encontrada, `Resync` varre para frente byte a byte a partir de
`at + 4` em busca da próxima tag do conjunto relevante (`PatReader.cpp:24-41`):

| Contexto | Tags |
|---|---|
| Nível superior | `P_ST`, `PPST`, `PGST`, `VEST`, `_END` (`:14`) |
| Corpo de part | `PPNA`, `PPNM`, `PPUV`, `PPCC`, `PPSS`, `PPPA`, `PPTP`, `PPPP`, `PPTE`, `PPJP`, `PPED` (`:15-16`) |
| Fim de atlas | `PGST`, `PPST`, `P_ST`, `VEST`, `_END` (`:17`) |

Esta é uma varredura de bytes resiliente, não uma gramática: campos entre tags conhecidas podem
ser pulados silenciosamente. O conjunto completo de tags usadas em todas as 591 entradas `.pat` é
**UNKNOWN** (Q-01).

## Patterns e sprites

Bloco de pattern (`PatReader.cpp:352-409,418-419`):

- `P_ST` no deslocamento `N`; `ReadPattern` é chamado em `N + 8`, então os bytes `N + 4 .. N + 7`
  não são interpretados.
- `PANA` em `N + 8`; o byte em `PANA + 4` é o comprimento do nome; o nome segue em `+5` (CP932 em
  nosso parser, terminado em NUL no primeiro zero).
  - **Extensão intencional do parser:** o `PatReader` do UNI2-IM retorna fim de arquivo se `PANA`
    estiver ausente, interrompendo toda a varredura de patterns. Três arquivos instalados contêm
    **12** patterns `P_ST` sem `PANA`: `data\_coloredit\edit_chr024.pat` (6),
    `data\_csel\csel_chr007.pat` (3) e `grpdat\Network\new\avater\ava_chr007.pat` (3; os dois
    últimos são idênticos byte a byte, SHA-256
    `fb9803d4b4cf2e86aafdbddd4ade880c8a0f4743ac7729a8cf9423c7fa6d44fb`). Nosso parser registra
    um nome vazio, `has_pana=false` e `counts.patterns_without_pana`, e então continua a varredura
    estrutural (E-011).
- Tags de sprite seguem até `P_ED` (4 bytes, sem payload), que encerra o pattern.

As tags de sprite são tags de 4 bytes mais um payload fixo (`SpriteTagSize`, `:301-322`):

| Tag | Bytes de payload | Campo lido por `ReadSpriteTag` (`:324-350`) |
|---|---:|---|
| `PRST` | 4 | Inicia um novo sprite; o payload é o `id` do sprite (i32). Inicializa `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`. |
| `PRID` | 4 | ID da part (i32). |
| `PRXY` | 8 | `x`, `y` (dois i32). |
| `PRZM` | 8 | `zoomX`, `zoomY` (dois f32). |
| `PRAS` | 8 | Dois i32 em +4 e +8; exposto pelo nosso parser como `pras`; significado em runtime **UNKNOWN**. |
| `PRCL` | 4 | `tint` (u32). |
| `PRPR` | 4 | `priority` (i32). |
| `PRAL` | 1 | `blend` (u8). |
| `PRA3` | 16 | `pitch` em +8, `yaw` em +12, `turns` em +16 (f32); bytes +4..+7 não são lidos. |
| `PRSP` | 4 | Reconhecida pelo tamanho; valor não lido por `ReadSpriteTag`. |
| `PRFL`, `PRRV` | 1 | Reconhecidas pelo tamanho; valor não lido. |
| `PRED`, `APRC`, `LPRA` | 0 | Reconhecidas pelo tamanho. |

Qualquer outro byte avança o cursor do pattern em um byte (`:379-385`). Um `PRST` após o primeiro
inicia um novo sprite; tags antes do primeiro `PRST` são consumidas sem destino de sprite
(`:387-405`).

Nosso parser expõe `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`, `blend`,
`pitch`, `yaw`, `turns` e `pras` para cada sprite (`pat.py`). `PRAS` ocorreu 1.772 vezes em
quatro arquivos instalados (882 em cada um de `edit_chr027.pat`/`chr027.pat`, 4 em cada um de
`edit_chr020.pat`/`chr020.pat`), com pares de payload como `(0,-100)` e `(0,-200)`; todos os
primeiros valores observados são 0. O que esses valores significam em tempo de renderização
(unidades de coordenada, semântica de zoom/rotação, modo de blend, ordem de prioridade, `PRAS`) é
**UNKNOWN** (Q-02).

### Busca de pattern

`PatReader::Find` retorna uma correspondência exata de nome se presente; caso contrário, o
primeiro pattern cujo nome é igual à consulta após remover espaços/tabs de ambos os lados
(`PatReader.cpp:424-432,463-478`).

## Parts

Um bloco de part é `PPST` + ID da part (i32 em +4) + corpo em +8, terminando em `PPED`
(`PatReader.cpp:213-299,447-451`).

| Tag | Bytes totais | Campos (nosso parser) |
|---|---:|---|
| `PPNA` | 4 + 1 + comprimento | Nome da part: byte de comprimento em +4, bytes em +5 (terminado em NUL). |
| `PPNM` | 4 + 0x20 | Pulado. |
| `PPUV` | 20 | `u`, `v`, `w`, `h` (i32 em +4, +8, +12, +16). |
| `PPCC` | 12 | `pivot_x`, `pivot_y` (i32 em +4, +8). |
| `PPSS` | 12 | `width`, `height` (i32 em +4, +8). |
| `PPTP` | 8 | ID do `atlas` (i32 em +4). |
| `PPTE` | 8 | Dois u16 em +4 (`reference_size` no nosso parser: largura, altura); significado em runtime **UNKNOWN**. |
| `PPPA`, `PPPP` | 8 | Pulados. |
| `PPJP` | 12 | Pulado. |
| `PPED` | 4 | Encerra a part. |

Bytes desconhecidos disparam ressincronização para a próxima tag de part (`:293`). Uma part
posterior com o mesmo ID substitui a anterior (nosso parser emite um aviso `duplicate_part_id`,
espelhando a atribuição no map do UNI2-IM em `:296`).

As unidades de `PPUV`/`PPSS`/`PPCC` e o significado de `PPPA`/`PPTE`/`PPPP`/`PPJP` não foram
verificados. `PPTE` está presente em 93.938/93.938 parts analisadas, com dimensões de 32 a 2.048 e
nenhum valor zero (E-011). A relação `PPSS.width == (PPUV.w * PPTE.width) // 256` (e o equivalente
para altura) vale para 93.915/93.938 parts (99,976%); as exceções são 23 parts em 8 grupos
deduplicados (IDs 117, 120, 121, 123, 124, 175, 390, 393, 756; nomes de pattern/part não são
reproduzidos). Se `PPTE` é um tamanho de referência no mesmo sentido que `PGTE` é **UNKNOWN**.

## Payloads de atlas

Um bloco de atlas é `PGST` + ID do atlas (i32 em +4) + corpo em +8, terminando em `PGED`
(`PatReader.cpp:139-211,453-457`).

Tags do corpo:

- `PGNM`: nome, 4 + 0x20 bytes (`:149-153`). Nosso parser decodifica o campo de 32 bytes como
  ASCII.
- `PGT2`: cabeçalho e payload da textura (`:155-192`).
  - `+4`: `packed` (u32)
  - `+8`: `width` (i32)
  - `+12`: `height` (i32)
  - `+16`: 4 bytes de formato (`DXT5`, `DXT1`, ou um código numérico u32)
  - Se `packed == surface + 128`: DDS **direto** armazenado em `PGT2 + 28`, comprimento
    `surface + 128`.
  - Caso contrário: stream **RLE**; `streamLen` em `+36`, `plainLen` em `+40`, stream em `+44`.
    `PatReader` decodifica somente quando `128 < plainLen <= 64 MiB` (`:184-190`).
- `PGTE`: dois u16 em +4 (`reference_size` no nosso parser: largura, altura), presente em
  911/911 atlas analisados; significado em runtime **UNKNOWN** (E-011).
- Qualquer outra tag avança 8 bytes (`:155-159`); `PGED` encerra o corpo do atlas.

Regras de tamanho da superfície (`SurfaceBytes`, `PatReader.cpp:73-102`):

| Formato | Bytes por pixel/bloco |
|---|---|
| `DXT5` | 16 bytes por bloco 4×4: `ceil(w/4) * ceil(h/4) * 16` |
| `DXT1` | 8 bytes por bloco 4×4: `ceil(w/4) * ceil(h/4) * 8` |
| numérico `21`, `22` | 4 bytes por pixel |
| numérico `23`, `25`, `26` | 2 bytes por pixel |
| qualquer outro | 0 (nenhum DDS produzido) |

`surface + 128` deve ser no máximo 64 MiB (`kMaxSurface`, `:9,170-171`). O buffer DDS é mantido
somente se não estiver vazio (`:195-206`). Após o atlas, `PatReader` ressincroniza a partir de
`streamAt + streamLen` (ou do deslocamento atual se nenhum stream foi registrado) até a próxima tag
de atlas (`:208-210`). Nosso parser segue os mesmos deslocamentos.

### Decodificação RLE

`PatReader.cpp:104-137`; nosso `pat.rle_decode`:

- O buffer de saída é preenchido com zeros até `plainLen`.
- Um byte não zero é um byte literal de saída.
- `0x00` é seguido por `value` e `count` (u8 cada): grava `value` repetido `count` vezes.
  Se restarem menos de 2 bytes antes de `streamEnd` ou do fim do arquivo, a decodificação para.
- `count` é limitado ao espaço restante de saída.
- O loop para quando `write == plainLen` ou o stream termina.

Nossa implementação relata adicionalmente `rle_complete` (gravou exatamente `plainLen`),
`rle_consumed`, e se o stream declarado está dentro do arquivo. Não há **codificador RLE** aqui,
portanto não se afirma compatibilidade de round-trip.

## Saída DDS

Espera-se que payloads diretos e RLE comecem com um cabeçalho DDS de 128 bytes seguido da
superfície. Veja [dds.md](dds.md) para o layout de cabeçalho observado. Nosso parser valida o
magic `DDS `, `dwSize == 124`, as dimensões em relação ao cabeçalho do atlas e o comprimento total
em relação a `128 + surface`; essas verificações são adições além de `PatReader`.

## Amostras verificadas (E-004)

Três arquivos `.pat` reais extraídos em modo somente leitura do jogo instalado:

| Arquivo | Tamanho | SHA-256 | Patterns | Sprites | Parts | Atlas |
|---|---:|---|---:|---:|---:|---:|
| `sys_combo00.pat` | 550,550 | `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2` | 795 | 2,082 | 198 | 3 |
| `round_d00.pat` | 8,883,349 | `fdd166956752c036f3a66ac13310dc422df8be19a971af55bea1259646228cc0` | 322 | 5,391 | 219 | 3 |
| `round_tutorial00.pat` | 1,107,989 | `40dee8723cea1e6fa4ca966f9f216657b955e9c5eb8d958f3087794bb964ceed` | 23 | 639 | 37 | 1 |

Todos os três: assinatura em 0, `_STR` em `0x20`, `_END` como os últimos 4 bytes, zero bytes
excedentes, zero problemas. Nenhum nome de pattern duplicado; todo sprite referencia um ID de part
existente.

| Arquivo | ID do atlas | Nome `PGNM` | Tamanho | Formato | Armazenamento | Packed | Stream | Plain | SHA-256 do DDS |
|---:|---|---|---|---|---|---:|---:|---:|---|
| `sys_combo00.pat` | 0 | `sys_combo00.dds` | 256×256 | 21 | RLE | 111,339 | 111,323 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | `sys_combo03.dds` | 256×256 | 21 | RLE | 70,974 | 70,958 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | `sys_combo02.dds` | 256×256 | 21 | RLE | 200,902 | 200,886 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | `round_c00.dds` | 1024×1024 | 21 | direto | 4,194,432 | — | — | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | `round_c01.dds` | 1024×1024 | 21 | direto | 4,194,432 | — | — | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | `rc_tsubu00.dds` | 256×256 | DXT5 | RLE | 57,627 | 57,611 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | `round_t00.dds` | 512×512 | 21 | direto | 1,048,704 | — | — | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Observações:

- Em todos os quatro atlas RLE, `streamLen` (`PGT2+36`) é 16 bytes menor que `packed`
  (`PGT2+4`), e a decodificação consumiu exatamente `streamLen` bytes e gravou exatamente
  `plainLen` bytes.
- Nove parts em `sys_combo00.pat`, doze em `round_d00.pat` e oito em `round_tutorial00.pat`
  referenciam IDs de atlas que não têm bloco `PGST` no mesmo arquivo (Q-03). Três, três e uma
  parts respectivamente têm nomes vazios. Eles são registrados, não tratados como erros de parser.

## Censo completo do jogo instalado (E-011)

Todas as **591/591** entradas `.pat` instaladas (1.689.309.167 bytes) foram extraídas somente
leitura uma de cada vez e analisadas com o parser 0.4.0: **0 problemas**; 78.422 patterns, 675.695
sprites, 93.938 parts e 911 atlas.

| Medida | Resultado |
|---|---|
| Atlas com cabeçalho `DDS ` válido | 911/911 (480 diretos + 431 RLE) |
| Conclusão do RLE | 431/431 decodificados exatamente para `plainLen` e consumiram o stream |
| Formatos de atlas | numérico `21` = 583, `DXT5` = 318, `DXT1` = 10 |
| Patterns `P_ST` sem nome/sem `PANA` | 12 em 3 arquivos (veja acima) |
| Ocorrências de `PRAS` | 1.772 em 4 arquivos |
| `PPTE` presente | 93.938/93.938 parts; dimensões de 32 a 2.048 |
| `PGTE` presente | 911/911 atlas |
| Nomes de pattern duplicados | 25 arquivos, 150 ocorrências extras |
| Referências sprite → part ausentes | 0 |
| Referências de atlas `PPTP` não zero | 88.082 no total; 64.891 (73,67%) apontam para um ID de atlas não embutido no mesmo arquivo |
| Arquivos com ao menos um ID `PPTP` não resolvido | 543 (44 arquivos resolvem todas as referências não zero internamente; 121 IDs de atlas ausentes distintos, 20 IDs presentes distintos) |
| Relação de tamanho `PPSS` | 93.915/93.938 parts (99,976%); 23 parts discrepantes em 8 grupos deduplicados |

O censo é estrutural. Ele não enumera tags puladas por ressincronização e não estabelece o
significado em runtime de `PRAS`, `PPTE`/`PGTE`, da resolução compartilhada de atlas nem das
exceções de `PPSS` (Q-01, Q-02, Q-03).

## Comandos

```bash
# Structural summary: counts, atlases, RLE status, issues
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json --no-details

# Exit non-zero on error-level issues
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat

# Extract atlas DDS payloads (game assets; keep outside the repository)
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`pat extract-dds` se recusa a executar se o documento tiver problemas de nível de erro, grava cada
atlas usando seu nome `PGNM` sanitizado (ou `atlas_<id>.dds`), evita colisões de nome acrescentando
o ID do atlas e se recusa a sobrescrever sem `--force`. Limites: arquivo de entrada de 512 MiB,
superfície de 64 MiB.

## Limites e questões em aberto

- A varredura de tags não é uma gramática completa; tags desconhecidas puladas por
  ressincronização não foram enumeradas nos 591 arquivos (Q-01).
- A semântica dos campos (coordenadas, zoom, tint, blend, prioridade, pivot, UV, `PRAS`,
  tamanhos de referência `PPTE`/`PGTE`) não foi verificada (Q-02).
- 64.891/88.082 referências `PPTP` não zero apontam para IDs de atlas não embutidos no mesmo
  arquivo; o mecanismo de resolução não foi explicado (Q-03).
- 23 parts `PPSS` (8 grupos deduplicados) não seguem a relação de tamanho de 99,976%; a causa é
  **UNKNOWN**.
- Não existe escritor, codificador RLE nem teste de aceitação em runtime (Q-04).
- Os três arquivos de E-004 foram examinados em profundidade; todos os 591 arquivos são cobertos
  apenas pelo censo estrutural. O kit continua intencionalmente após `PANA` ausente onde o
  `PatReader` para.

## Fontes

- `src/Screens/PatReader.cpp:1-490` (commit do UNI2-IM `0fb16f9d...`)
- `docs/research/evidence-log.md` E-004, E-005, E-011
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`
