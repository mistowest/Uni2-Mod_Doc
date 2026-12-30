# Contêiner de textura DDS (saída de atlas PAT)

Os payloads dos atlas dentro de arquivos `.pat` são armazenados diretamente ou decodificados por
RLE para um payload **DDS**: um cabeçalho `DDS ` de 128 bytes seguido da superfície da textura.
Também existem entradas `.dds` soltas nos arquivos. Esta página documenta o que foi observado nos
sete atlas dos três arquivos `.pat` analisados em profundidade (E-004), o censo completo de atlas
PAT (E-011), o levantamento de DDS soltos (E-016) e o que o kit valida.

**Confiança:** CONFIRMED para o cabeçalho de 128 bytes, os campos de cabeçalho observados, as
relações de tamanho de payload e o levantamento estrutural completo dos DDS de atlas PAT (911/911
cabeçalhos válidos) e de DDS soltos (2,809/2,809 payloads correspondem à superfície base ou à
cadeia de mipmaps). **UNKNOWN** para a decodificação de pixels, o significado de `NVT3`/dword 72
dos DDS soltos, o uso de mipmaps em runtime e o comportamento de texturas da engine. O kit ainda
faz parsing apenas de payloads DDS extraídos de atlas PAT.

- Metadados do registro: [`dds.json`](../../../schemas/resource-formats/dds.json)
- Evidência: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011, E-016
- Relacionado: [panidatafile-pat.md](panidatafile-pat.md)

## De onde vêm os payloads DDS

`PatReader.cpp:81-102,139-211` calcula o tamanho da superfície a partir dos bytes de formato
`PGT2` e das dimensões, e então copia um payload direto ou decodifica um stream RLE para um
buffer de `plainLen` bytes. Ambos os caminhos devem produzir um cabeçalho DDS de 128 bytes mais a
superfície.

| Formato `PGT2` | Bytes da superfície |
|---|---|
| `DXT5` | `ceil(w/4) * ceil(h/4) * 16` |
| `DXT1` | `ceil(w/4) * ceil(h/4) * 8` |
| numérico `21`, `22` | `w * h * 4` |
| numérico `23`, `25`, `26` | `w * h * 2` |
| qualquer outro | 0 — nenhum DDS é produzido |

O armazenamento direto é detectado quando `packed == surface + 128` (`PatReader.cpp:173-182`);
caso contrário, o atlas usa o stream RLE descrito em
[panidatafile-pat.md](panidatafile-pat.md#atlas-payloads).

## Layout do cabeçalho padrão (128 bytes)

Os deslocamentos abaixo são os deslocamentos do cabeçalho DDS padrão; os valores são os
registrados em evidence-log E-004 para o formato 21 e DXT5.

| Deslocamento | Tamanho | Campo | Formato 21 (ARGB) observado | DXT5 observado |
|---:|---:|---|---|---|
| `0x00` | 4 | magic | `DDS ` | `DDS ` |
| `0x04` | 4 | `dwSize` | 124 | 124 |
| `0x08` | 4 | `dwFlags` | `0x1007` | não registrado em E-004 |
| `0x0C` | 4 | `dwHeight` | corresponde à altura do atlas | corresponde à altura do atlas |
| `0x10` | 4 | `dwWidth` | corresponde à largura do atlas | corresponde à largura do atlas |
| `0x14` | 4 | `dwPitchOrLinearSize` | igual à largura | não registrado |
| `0x18` | 4 | `dwDepth` | não registrado | não registrado |
| `0x1C` | 4 | `dwMipMapCount` | não registrado | não registrado |
| `0x20` | 44 | reservado | não registrado | não registrado |
| `0x4C` | 4 | `ddspf.dwSize` | 32 | não registrado |
| `0x50` | 4 | `ddspf.dwFlags` | `0x41` | `0x4` |
| `0x54` | 4 | `ddspf.dwFourCC` | não registrado | `DXT5` |
| `0x58` | 4 | `ddspf.dwRGBBitCount` | 32 | não registrado |
| `0x5C` | 4 | máscara do bit R | `0x00ff0000` | — |
| `0x60` | 4 | máscara do bit G | `0x0000ff00` | — |
| `0x64` | 4 | máscara do bit B | `0x000000ff` | — |
| `0x68` | 4 | máscara do bit A | `0xff000000` | — |
| `0x6C` | 4 | `dwCaps` | `0x1002` | `0x1000` |
| `0x70` | 16 | caps2–4, reserved2 | não registrado | não registrado |
| `0x80` | … | superfície | `w * h * 4` bytes | `ceil(w/4)*ceil(h/4)*16` bytes |

"não registrado" significa que o campo não foi anotado no evidence log; não é uma afirmação de que
o campo é zero ou está ausente.

## Payloads observados

| PAT de origem | Atlas | Formato | Armazenamento | Dimensões | Bytes DDS | SHA-256 do DDS |
|---:|---|---|---|---|---:|---|
| `sys_combo00.pat` | 0 | 21 | RLE | 256×256 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | 21 | RLE | 256×256 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | 21 | RLE | 256×256 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | 21 | direto | 1024×1024 | 4,194,432 | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | 21 | direto | 1024×1024 | 4,194,432 | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | DXT5 | RLE | 256×256 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | 21 | direto | 512×512 | 1,048,704 | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Para todo atlas direto, `packed == 128 + surface` (por exemplo, 4,194,432 = 128 + 4,194,304).
Para todo atlas RLE, o comprimento decodificado do buffer é igual a `plainLen` (262,272 ou
65,664).

## Levantamentos completos de atlas PAT e DDS soltos (E-011, E-016)

**Censo de atlas PAT (E-011):** todos os 911 atlas nos 591 arquivos `.pat` instalados carregam um
cabeçalho `DDS ` válido; 480 são diretos e 431 são RLE (todos os 431 streams RLE completos).
Formatos: numérico `21` = 583, `DXT5` = 318, `DXT1` = 10. Todos os 431 atlas RLE decodificaram
exatamente para `plainLen` e consumiram seu stream.

**Entradas `.dds` soltas (E-016):** 2,809 entradas de arquivo (7,119,518,448 bytes; mín. 160,
máx. 21,233,792). Todas as 2,809 começam com `DDS `, têm tamanho de cabeçalho 124 e tamanho de
formato de pixel 32.

| Propriedade | Distribuição observada |
|---|---|
| Formatos | ARGB32 não comprimido 1,856; `DXT5` 488; `DXT1` 443; `DXT3` 22 |
| Flags | `0x100f` 1,833; `0x81007` 936; `0x1007` 25; `0xa1007` 15 |
| Profundidade | 1 em 2,070 arquivos; 0 em 739 |
| Contagem de mipmaps | 1 em 2,056; 0 em 738; 10 em 11; 9 em 3; 7 em 1 |
| Caps | `0x1000` 2,790; `0x401008` 15; `0x1002` 4; caps2/3/4 todos 0 |
| Comprimento do payload | superfície base em 2,794; cadeia de mipmaps completa em 15; divergências 0 |
| Bytes 68–71 | ASCII `NVT3` em 2,070 arquivos; outro/zero em 739 |
| Dword em 72 | 0 em 1,540 arquivos; 1 em 530 |

Os **15** arquivos com `mipmap_count > 1` são todos assets de UI/sistema/pastas de idioma, nenhum
em `bg/`: nove cópias de `grpdat\MainMenuCS\option_list00.dds` (256×512, mip 10; base mais 8
árvores de idioma), cinco sob `grpdat\System` (`system_button00_steam_keycap.dds` 512×512 mip 10,
`system_button00_steam_type1.dds` 256×256 mip 9, `system_button00_steam_type2.dds` 256×256 mip 9,
`sys_controller_steam.dds` 512×512 mip 10, `sys_win_title0s_steam.dds` 256×256 mip 9), e
`grpdat\Network\new\network_icon_fpslevel_steam.dds` (64×64 mip 7). Nenhum `.dds` de palco tem
cadeia de mipmaps maior que 1. Isso não estabelece se a engine usa mipmaps.

O `src/Core/Formats/DdsImage.cpp` do UNI2-IM usa `kHeaderBytes = 128`, `kReservedBytes = 44`
(`:29`); `ReadSize :134-143` verifica `DDS `, tamanho ≥ 128, altura em +12 e largura em +16;
`DecodePlain :317-333` exige 32 bpp em +88; `Decode :335+` lê flags em +80 e FourCC em +84 e
suporta apenas ARGB32 não comprimido e DXT1/DXT5. Ele nunca lê os bytes reservados 68–71 nem o
dword 72; seu escritor `Header()` emite 44 bytes reservados zero em 32–75 (`:152-180`). O
significado e a origem no escritor de `NVT3`/dword 72 são **UNKNOWN** (Q-14).

## O que nosso kit valida

`_check_dds` de `pat.py` é executado após a extração do buffer DDS para a memória:

- Comprimento do buffer ≥ 128, magic `DDS `, `dwSize == 124` — caso contrário, um erro
  (`atlas_dds_header_invalid`).
- `dwWidth`/`dwHeight` nos deslocamentos `0x10`/`0x0C` correspondem às dimensões do cabeçalho do
  atlas — caso contrário, um aviso (`atlas_dds_dimension_mismatch`).
- O comprimento do buffer é igual a `128 + surface` calculado a partir do formato e dimensões do
  atlas — caso contrário, um aviso (`atlas_dds_size_mismatch`).

O parser **não** valida `dwFlags`, `ddspf`, máscaras, caps, contagens de mipmap ou dados de pixel.
Os valores de cabeçalho na tabela acima foram registrados inspecionando payloads extraídos, não
pelo validador.

## Comandos

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`extract-dds` grava um `.dds` por atlas que produziu um payload DDS e relata os bytes e o SHA-256
de cada arquivo. Arquivos `.dds` extraídos são assets do jogo: mantenha-os fora do repositório.

## Limites

- Não há implementação de decodificação de pixels, conversão de cor, tratamento de mipmap,
  transcodificação ou escrita de DDS.
- Nos três arquivos PAT analisados em profundidade, apenas os formatos 21 e DXT5 foram observados.
  O censo completo de PAT acrescenta `DXT1` (10 atlas); os formatos numéricos 22/23/25/26
  continuam tratados apenas pelo cálculo de tamanho e não foram observados.
- Entradas `.dds` soltas foram levantadas estruturalmente (E-016) com scripts externos somente
  leitura; o kit não tem parser, validador nem extrator de DDS soltos além da extração genérica de
  arquivo, e o `tooling` do registro continua limitado a DDS de atlas PAT.
- `NVT3`, dword 72 e a semântica de mipmaps em runtime são **UNKNOWN**; arquivos `.dds` de palco
  são DXT1/5/3 (735 arquivos, nenhuma cadeia de mipmaps maior que 1). Veja
  [fbxex-stage-model.md](fbxex-stage-model.md).
- Um cabeçalho válido é apenas uma verificação estrutural; não prova que os pixels estão corretos.

## Fontes

- `src/Screens/PatReader.cpp:73-102,139-211`
- `src/Core/Formats/DdsImage.cpp:29,134-180,317-360`
- `docs/research/evidence-log.md` E-004, E-005, E-011, E-016
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/dds.json`
