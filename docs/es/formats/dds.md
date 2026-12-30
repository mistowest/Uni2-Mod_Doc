# Contenedor de textura DDS (salida de atlas PAT)

Los payloads de los atlas dentro de archivos `.pat` se almacenan directamente o se decodifican por
RLE a un payload **DDS**: una cabecera `DDS ` de 128 bytes seguida de la superficie de la textura.
Esta página documenta lo observado en los siete atlas de los tres archivos `.pat` verificados y lo
que valida el kit.

**Confianza:** CONFIRMED para la cabecera de 128 bytes, los campos de cabecera ARGB (formato 21)
y DXT5 observados, y la relación entre dimensiones del atlas y tamaño del payload. **UNKNOWN**
para decodificación de píxeles, mipmaps, archivos `.dds` sueltos de escenario y archivos DDS no
producidos por los atlas PAT verificados.

- Metadatos del registro: [`dds.json`](../../../schemas/resource-formats/dds.json)
- Evidencia: [evidence-log.md](../research/evidence-log.md) E-004, E-005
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
- Solo se observaron los formatos 21 y DXT5 en los tres archivos PAT verificados. `DXT1` y los
  formatos numéricos 22/23/25/26 se manejan en el cálculo de tamaño, pero no se observaron.
- Los archivos `.dds` sueltos en carpetas de escenario quedan fuera del conjunto de evidencia
  verificada; véase [fbxex-stage-model.md](fbxex-stage-model.md).
- Una cabecera válida es solo una comprobación estructural; no demuestra que los píxeles sean
  correctos.

## Fuentes

- `src/Screens/PatReader.cpp:73-102,139-211`
- `docs/research/evidence-log.md` E-004, E-005
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/dds.json`
