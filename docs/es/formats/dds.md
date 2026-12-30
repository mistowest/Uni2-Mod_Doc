# Contenedor de textura DDS (salida de atlas PAT)

Los payloads de los atlas dentro de archivos `.pat` se almacenan directamente o se decodifican por
RLE a un payload **DDS**: una cabecera `DDS ` de 128 bytes seguida de la superficie de la textura.
También existen entradas `.dds` sueltas en los archivos. Esta página documenta lo observado en los
siete atlas de los tres archivos `.pat` verificados en profundidad (E-004), el censo completo de
atlas PAT (E-011), el sondeo de DDS sueltos (E-016) y lo que valida el kit.

**Confianza:** CONFIRMED para la cabecera de 128 bytes, los campos de cabecera observados, las
relaciones de tamaño del payload y el sondeo estructural completo de atlas PAT DDS (911/911
cabeceras válidas) y DDS sueltos (2,809/2,809 payloads coinciden con la superficie base o con la
cadena de mipmaps). **UNKNOWN** para la decodificación de píxeles, el significado de `NVT3`/dword 72
en DDS sueltos, el uso de mipmaps en runtime y el comportamiento de texturas del motor. El kit aún
solo parsea payloads DDS extraídos de atlas PAT.

- Metadatos del registro: [`dds.json`](../../../schemas/resource-formats/dds.json)
- Evidencia: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011, E-016
- Relacionado: [panidatafile-pat.md](panidatafile-pat.md)

## De dónde vienen los payloads DDS

`PatReader.cpp:81-102,139-211` calcula el tamaño de la superficie a partir de los bytes de formato
`PGT2` y las dimensiones, y luego copia un payload directo o decodifica un flujo RLE a un búfer de
`plainLen` bytes. Ambas rutas deben producir una cabecera DDS de 128 bytes más la superficie.

| Formato `PGT2` | Bytes de la superficie |
|---|---|
| `DXT5` | `ceil(w/4) * ceil(h/4) * 16` |
| `DXT1` | `ceil(w/4) * ceil(h/4) * 8` |
| numérico `21`, `22` | `w * h * 4` |
| numérico `23`, `25`, `26` | `w * h * 2` |
| cualquier otro | 0 — no se produce ningún DDS |

El almacenamiento directo se detecta cuando `packed == surface + 128` (`PatReader.cpp:173-182`);
en caso contrario, el atlas usa el flujo RLE descrito en
[panidatafile-pat.md](panidatafile-pat.md#atlas-payloads).

## Diseño de cabecera estándar (128 bytes)

Los desplazamientos siguientes son los desplazamientos de la cabecera DDS estándar; los valores
son los registrados en evidence-log E-004 para el formato 21 y DXT5.

| Desplazamiento | Tamaño | Campo | Formato 21 (ARGB) observado | DXT5 observado |
|---:|---:|---|---|---|
| `0x00` | 4 | magic | `DDS ` | `DDS ` |
| `0x04` | 4 | `dwSize` | 124 | 124 |
| `0x08` | 4 | `dwFlags` | `0x1007` | no registrado en E-004 |
| `0x0C` | 4 | `dwHeight` | coincide con la altura del atlas | coincide con la altura del atlas |
| `0x10` | 4 | `dwWidth` | coincide con la anchura del atlas | coincide con la anchura del atlas |
| `0x14` | 4 | `dwPitchOrLinearSize` | igual a la anchura | no registrado |
| `0x18` | 4 | `dwDepth` | no registrado | no registrado |
| `0x1C` | 4 | `dwMipMapCount` | no registrado | no registrado |
| `0x20` | 44 | reservado | no registrado | no registrado |
| `0x4C` | 4 | `ddspf.dwSize` | 32 | no registrado |
| `0x50` | 4 | `ddspf.dwFlags` | `0x41` | `0x4` |
| `0x54` | 4 | `ddspf.dwFourCC` | no registrado | `DXT5` |
| `0x58` | 4 | `ddspf.dwRGBBitCount` | 32 | no registrado |
| `0x5C` | 4 | máscara de bit R | `0x00ff0000` | — |
| `0x60` | 4 | máscara de bit G | `0x0000ff00` | — |
| `0x64` | 4 | máscara de bit B | `0x000000ff` | — |
| `0x68` | 4 | máscara de bit A | `0xff000000` | — |
| `0x6C` | 4 | `dwCaps` | `0x1002` | `0x1000` |
| `0x70` | 16 | caps2–4, reserved2 | no registrado | no registrado |
| `0x80` | … | superficie | `w * h * 4` bytes | `ceil(w/4)*ceil(h/4)*16` bytes |

"no registrado" significa que el campo no se anotó en el registro de evidencia; no es una
afirmación de que el campo sea cero o esté ausente.

## Payloads observados

| PAT de origen | Atlas | Formato | Almacenamiento | Dimensiones | Bytes DDS | SHA-256 del DDS |
|---:|---|---|---|---|---:|---|
| `sys_combo00.pat` | 0 | 21 | RLE | 256×256 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | 21 | RLE | 256×256 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | 21 | RLE | 256×256 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | 21 | directo | 1024×1024 | 4,194,432 | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | 21 | directo | 1024×1024 | 4,194,432 | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | DXT5 | RLE | 256×256 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | 21 | directo | 512×512 | 1,048,704 | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Para todo atlas directo, `packed == 128 + surface` (por ejemplo, 4,194,432 = 128 + 4,194,304).
Para todo atlas RLE, la longitud decodificada del búfer es igual a `plainLen` (262,272 o 65,664).

## Censos completos de atlas PAT y DDS sueltos (E-011, E-016)

**Censo de atlas PAT (E-011):** los 911 atlas de los 591 archivos `.pat` instalados llevan una
cabecera `DDS ` válida; 480 son directos y 431 son RLE (los 431 flujos RLE están completos).
Formatos: numérico `21` = 583, `DXT5` = 318, `DXT1` = 10. Los 431 atlas RLE se decodificaron
exactamente a `plainLen` y consumieron su flujo.

**Entradas `.dds` sueltas (E-016):** 2,809 entradas de archivo (7,119,518,448 bytes; mín. 160, máx.
21,233,792). Las 2,809 empiezan con `DDS `, tienen tamaño de cabecera 124 y tamaño de formato de
píxel 32.

| Propiedad | Distribución observada |
|---|---|
| Formatos | ARGB32 sin comprimir 1,856; `DXT5` 488; `DXT1` 443; `DXT3` 22 |
| Flags | `0x100f` 1,833; `0x81007` 936; `0x1007` 25; `0xa1007` 15 |
| Depth | 1 en 2,070 archivos; 0 en 739 |
| Recuento de mipmaps | 1 en 2,056; 0 en 738; 10 en 11; 9 en 3; 7 en 1 |
| Caps | `0x1000` 2,790; `0x401008` 15; `0x1002` 4; caps2/3/4 todos 0 |
| Longitud del payload | superficie base en 2,794; cadena completa de mipmaps en 15; discrepancias 0 |
| Bytes 68–71 | ASCII `NVT3` en 2,070 archivos; otro/cero en 739 |
| Dword en 72 | 0 en 1,540 archivos; 1 en 530 |

Los **15** archivos con `mipmap_count > 1` son todos assets de UI/sistema/carpetas de idioma,
ninguno en `bg/`: nueve copias de `grpdat\MainMenuCS\option_list00.dds` (256×512, mip 10;
superficie base más 8 árboles de idioma), cinco bajo `grpdat\System`
(`system_button00_steam_keycap.dds` 512×512 mip 10, `system_button00_steam_type1.dds` 256×256
mip 9, `system_button00_steam_type2.dds` 256×256 mip 9, `sys_controller_steam.dds` 512×512 mip 10,
`sys_win_title0s_steam.dds` 256×256 mip 9), y
`grpdat\Network\new\network_icon_fpslevel_steam.dds` (64×64 mip 7). Ningún `.dds` de escenario
tiene una cadena de mipmaps de más de 1. Esto no establece si el motor usa mipmaps.

`src/Core/Formats/DdsImage.cpp` de UNI2-IM usa `kHeaderBytes = 128`, `kReservedBytes = 44`
(`:29`); `ReadSize :134-143` comprueba `DDS `, tamaño ≥ 128, altura en +12 y anchura en +16;
`DecodePlain :317-333` requiere 32 bpp en +88; `Decode :335+` lee flags en +80 y FourCC en +84 y
solo soporta ARGB32 sin comprimir más DXT1/DXT5. Nunca lee los bytes reservados 68–71 ni el dword
72; su escritor `Header()` emite 44 bytes reservados a cero en 32–75 (`:152-180`). El significado y
origen en el escritor de `NVT3`/dword 72 son **UNKNOWN** (Q-14).

## Qué valida nuestro kit

`_check_dds` de `pat.py` se ejecuta después de extraer el búfer DDS a memoria:

- Longitud del búfer ≥ 128, magic `DDS `, `dwSize == 124` — en caso contrario, un error
  (`atlas_dds_header_invalid`).
- `dwWidth`/`dwHeight` en los desplazamientos `0x10`/`0x0C` coinciden con las dimensiones de la
  cabecera del atlas — en caso contrario, una advertencia (`atlas_dds_dimension_mismatch`).
- La longitud del búfer es igual a `128 + surface` calculada a partir del formato y dimensiones
  del atlas — en caso contrario, una advertencia (`atlas_dds_size_mismatch`).

El parser **no** valida `dwFlags`, `ddspf`, máscaras, caps, recuentos de mipmap ni datos de
píxeles. Los valores de cabecera de la tabla anterior se registraron inspeccionando payloads
extraídos, no el validador.

## Comandos

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`extract-dds` escribe un `.dds` por atlas que produjo un payload DDS e informa los bytes y el
SHA-256 de cada archivo. Los archivos `.dds` extraídos son assets del juego: mantenlos fuera del
repositorio.

## Límites

- No se implementa decodificación de píxeles, conversión de color, manejo de mipmaps,
  transcodificación ni escritura de DDS.
- En los tres archivos PAT verificados en profundidad solo se observaron los formatos 21 y DXT5. El
  censo completo de PAT añade `DXT1` (10 atlas); los formatos numéricos 22/23/25/26 siguen
  contemplados solo por el cálculo de tamaño y no se observaron.
- Las entradas `.dds` sueltas se sondearon estructuralmente (E-016) con scripts externos de solo
  lectura; el kit no tiene parser, validador ni extractor de DDS sueltos más allá de la extracción
  genérica de archivos, y el `tooling` del registro sigue limitado a atlas PAT DDS.
- `NVT3`, el dword 72 y la semántica de mipmaps en runtime son **UNKNOWN**; los archivos `.dds` de
  escenario son DXT1/5/3 (735 archivos, ninguna cadena de mipmaps de más de 1). Véase
  [fbxex-stage-model.md](fbxex-stage-model.md).
- Una cabecera válida es solo una comprobación estructural; no demuestra que los píxeles sean
  correctos.

## Fuentes

- `src/Screens/PatReader.cpp:73-102,139-211`
- `src/Core/Formats/DdsImage.cpp:29,134-180,317-360`
- `docs/research/evidence-log.md` E-004, E-005, E-011, E-016
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/dds.json`
