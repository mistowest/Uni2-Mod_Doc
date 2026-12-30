# PAniDataFile (`.pat`)

`PAniDataFile` (`.pat`) es un contenedor basado en etiquetas usado para hojas de sprites, arte de
pantalla y capas de objetos de escenario. Almacena **patterns** (listas de sprites) con nombre,
**parts** (rectángulos que referencian un atlas) y **atlas** (payloads de textura, a veces
comprimidos por RLE, que decodifican a DDS).

**Confianza:** CONFIRMED (subconjunto estructural) para la firma, el desplazamiento del cuerpo, el
recorrido de etiquetas, los campos de pattern y sprite, los campos de part, los campos de atlas,
la decodificación RLE y los payloads DDS. Verificado en profundidad en tres archivos (E-004), luego
en modo de solo lectura en **591/591** entradas `.pat` instaladas con 0 problemas (E-011), y
contrastado con `src/Screens/PatReader.cpp` en el commit de UNI2-IM
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. **UNKNOWN** para la gramática completa, las etiquetas
desconocidas, el significado en runtime de `PRAS`/`PPTE`/`PGTE`, la semántica de valores atípicos de
`PPSS`, el timing de animación, la semántica de renderizado y la reconstrucción en runtime.

- Metadatos del registro: [`panidatafile-pat.json`](../../../schemas/resource-formats/panidatafile-pat.json)
- Metadatos RLE: [`pat-rle-atlas.json`](../../../schemas/resource-formats/pat-rle-atlas.json)
- Kit: `src/uni2_mod_doc/pat.py`
- Evidencia: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011

> **Solo lectura.** El parser y el extractor nunca escriben archivos `.pat`, nunca recodifican
> RLE y no afirman que el juego acepte un `.pat` modificado o reconstruido. Véase
> [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Diseño general

`PatReader.cpp` no verifica una firma; comienza a leer en el byte `0x20` (`kBody`, línea 7).
Nuestro parser comprueba que los bytes 0–11 sean `PAniDataFile` e informa un error en caso
contrario.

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

`_STR` solo se consume si está en `0x20` (`PatReader.cpp:413-416`). Los patterns se leen solo
mientras `P_ST` esté en el desplazamiento actual y queden al menos 8 bytes (`:418-419`). Después
del bucle de patterns, el bucle de nivel superior exige `at + 8 <= size` y se detiene en `_END`
(`:442-460`).

### Resincronización

Cuando se encuentra una etiqueta desconocida, `Resync` escanea hacia delante byte a byte desde
`at + 4` buscando la siguiente etiqueta del conjunto correspondiente (`PatReader.cpp:24-41`):

| Contexto | Etiquetas |
|---|---|
| Nivel superior | `P_ST`, `PPST`, `PGST`, `VEST`, `_END` (`:14`) |
| Cuerpo de part | `PPNA`, `PPNM`, `PPUV`, `PPCC`, `PPSS`, `PPPA`, `PPTP`, `PPPP`, `PPTE`, `PPJP`, `PPED` (`:15-16`) |
| Fin de atlas | `PGST`, `PPST`, `P_ST`, `VEST`, `_END` (`:17`) |

Es un escaneo de bytes resiliente, no una gramática: los campos entre etiquetas conocidas pueden
omitirse silenciosamente. El conjunto completo de etiquetas usadas en las 591 entradas `.pat` es
**UNKNOWN** (Q-01).

## Patterns y sprites

Bloque de pattern (`PatReader.cpp:352-409,418-419`):

- `P_ST` en el desplazamiento `N`; `ReadPattern` se llama en `N + 8`, así que los bytes
  `N + 4 .. N + 7` no se interpretan.
- `PANA` en `N + 8`; el byte en `PANA + 4` es la longitud del nombre; el nombre sigue en `+5`
  (CP932 en nuestro parser, terminado en NUL en el primer cero).
  - **Extensión intencional del parser:** el `PatReader` de UNI2-IM devuelve fin de archivo si
    falta `PANA`, deteniendo todo el recorrido de patterns. Tres archivos instalados contienen **12**
    patterns `P_ST` sin `PANA`: `data\_coloredit\edit_chr024.pat` (6),
    `data\_csel\csel_chr007.pat` (3) y `grpdat\Network\new\avater\ava_chr007.pat` (3; los dos
    últimos son idénticos byte a byte, SHA-256
    `fb9803d4b4cf2e86aafdbddd4ade880c8a0f4743ac7729a8cf9423c7fa6d44fb`). Nuestro parser registra
    un nombre vacío, `has_pana=false` y `counts.patterns_without_pana`, y luego continúa el
    recorrido estructural (E-011).
- Las etiquetas de sprite siguen hasta `P_ED` (4 bytes, sin payload), que termina el pattern.

Las etiquetas de sprite son etiquetas de 4 bytes más un payload fijo (`SpriteTagSize`, `:301-322`):

| Etiqueta | Bytes de payload | Campo leído por `ReadSpriteTag` (`:324-350`) |
|---|---:|---|
| `PRST` | 4 | Inicia un nuevo sprite; el payload es el `id` del sprite (i32). Inicializa `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`. |
| `PRID` | 4 | ID de la part (i32). |
| `PRXY` | 8 | `x`, `y` (dos i32). |
| `PRZM` | 8 | `zoomX`, `zoomY` (dos f32). |
| `PRAS` | 8 | Dos i32 en +4 y +8; expuestos por nuestro parser como `pras`; significado en runtime **UNKNOWN**. |
| `PRCL` | 4 | `tint` (u32). |
| `PRPR` | 4 | `priority` (i32). |
| `PRAL` | 1 | `blend` (u8). |
| `PRA3` | 16 | `pitch` en +8, `yaw` en +12, `turns` en +16 (f32); los bytes +4..+7 no se leen. |
| `PRSP` | 4 | Reconocida por tamaño; valor no leído por `ReadSpriteTag`. |
| `PRFL`, `PRRV` | 1 | Reconocidas por tamaño; valor no leído. |
| `PRED`, `APRC`, `LPRA` | 0 | Reconocidas por tamaño. |

Cualquier otro byte avanza el cursor del pattern un byte (`:379-385`). Un `PRST` después del
primero inicia un nuevo sprite; las etiquetas anteriores al primer `PRST` se consumen sin destino
de sprite (`:387-405`).

Nuestro parser expone `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`, `blend`,
`pitch`, `yaw`, `turns` y `pras` para cada sprite (`pat.py`). `PRAS` apareció 1,772 veces en cuatro
archivos instalados (882 en cada uno de `edit_chr027.pat`/`chr027.pat`, 4 en cada uno de
`edit_chr020.pat`/`chr020.pat`), con pares de payload como `(0,-100)` y `(0,-200)`; todos los
primeros valores observados son 0. Qué significan estos valores en tiempo de renderizado (unidades
de coordenada, semántica de zoom/rotación, modo de blend, orden de prioridad, `PRAS`) es
**UNKNOWN** (Q-02).

### Búsqueda de pattern

`PatReader::Find` devuelve una coincidencia exacta de nombre si existe; en caso contrario, el
primer pattern cuyo nombre coincide con la consulta tras recortar espacios/tabulaciones de ambos
lados (`PatReader.cpp:424-432,463-478`).

## Parts

Un bloque de part es `PPST` + ID de la part (i32 en +4) + cuerpo en +8, que termina en `PPED`
(`PatReader.cpp:213-299,447-451`).

| Etiqueta | Bytes totales | Campos (nuestro parser) |
|---|---:|---|
| `PPNA` | 4 + 1 + longitud | Nombre de la part: byte de longitud en +4, bytes en +5 (terminado en NUL). |
| `PPNM` | 4 + 0x20 | Omitido. |
| `PPUV` | 20 | `u`, `v`, `w`, `h` (i32 en +4, +8, +12, +16). |
| `PPCC` | 12 | `pivot_x`, `pivot_y` (i32 en +4, +8). |
| `PPSS` | 12 | `width`, `height` (i32 en +4, +8). |
| `PPTP` | 8 | ID del `atlas` (i32 en +4). |
| `PPTE` | 8 | Dos u16 en +4 (`reference_size` en nuestro parser: ancho, alto); significado en runtime **UNKNOWN**. |
| `PPPA`, `PPPP` | 8 | Omitidos. |
| `PPJP` | 12 | Omitido. |
| `PPED` | 4 | Termina la part. |

Los bytes desconocidos provocan resincronización a la siguiente etiqueta de part (`:293`). Una part
posterior con el mismo ID reemplaza a la anterior (nuestro parser emite una advertencia
`duplicate_part_id`, reflejando la asignación en el map de UNI2-IM en `:296`).

Las unidades de `PPUV`/`PPSS`/`PPCC` y el significado de `PPPA`/`PPTE`/`PPPP`/`PPJP` no están
verificados. `PPTE` está presente en 93,938/93,938 parts sondeadas, con dimensiones 32–2,048 y sin
valores cero (E-011). La relación `PPSS.width == (PPUV.w * PPTE.width) // 256` (y la misma para la
altura) se cumple en 93,915/93,938 parts (99.976%); los valores atípicos son 23 parts en 8 grupos
deduplicados (IDs 117, 120, 121, 123, 124, 175, 390, 393, 756; nombres de pattern/part no
reproducidos). Si `PPTE` es un tamaño de referencia con el mismo sentido que `PGTE` es **UNKNOWN**.

## Payloads de atlas

Un bloque de atlas es `PGST` + ID del atlas (i32 en +4) + cuerpo en +8, que termina en `PGED`
(`PatReader.cpp:139-211,453-457`).

Etiquetas del cuerpo:

- `PGNM`: nombre, 4 + 0x20 bytes (`:149-153`). Nuestro parser decodifica el campo de 32 bytes como
  ASCII.
- `PGT2`: cabecera y payload de textura (`:155-192`).
  - `+4`: `packed` (u32)
  - `+8`: `width` (i32)
  - `+12`: `height` (i32)
  - `+16`: 4 bytes de formato (`DXT5`, `DXT1` o un código numérico u32)
  - Si `packed == surface + 128`: DDS **directo** almacenado en `PGT2 + 28`, longitud
    `surface + 128`.
  - En caso contrario: flujo **RLE**; `streamLen` en `+36`, `plainLen` en `+40`, flujo en `+44`.
    `PatReader` decodifica solo cuando `128 < plainLen <= 64 MiB` (`:184-190`).
- `PGTE`: dos u16 en +4 (`reference_size` en nuestro parser: ancho, alto), presente en 911/911
  atlas sondeados; significado en runtime **UNKNOWN** (E-011).
- Cualquier otra etiqueta avanza 8 bytes (`:155-159`); `PGED` termina el cuerpo del atlas.

Reglas de tamaño de superficie (`SurfaceBytes`, `PatReader.cpp:73-102`):

| Formato | Bytes por píxel/bloque |
|---|---|
| `DXT5` | 16 bytes por bloque 4×4: `ceil(w/4) * ceil(h/4) * 16` |
| `DXT1` | 8 bytes por bloque 4×4: `ceil(w/4) * ceil(h/4) * 8` |
| numérico `21`, `22` | 4 bytes por píxel |
| numérico `23`, `25`, `26` | 2 bytes por píxel |
| cualquier otro | 0 (no se produce ningún DDS) |

`surface + 128` debe ser como máximo 64 MiB (`kMaxSurface`, `:9,170-171`). El búfer DDS se conserva
solo si no está vacío (`:195-206`). Después del atlas, `PatReader` resincroniza desde
`streamAt + streamLen` (o el desplazamiento actual si no se registró ningún flujo) hasta la
siguiente etiqueta de atlas (`:208-210`). Nuestro parser sigue los mismos desplazamientos.

### Decodificación RLE

`PatReader.cpp:104-137`; nuestro `pat.rle_decode`:

- El búfer de salida se rellena con ceros hasta `plainLen`.
- Un byte distinto de cero es un byte literal de salida.
- `0x00` va seguido de `value` y `count` (u8 cada uno): escribe `value` repetido `count` veces.
  Si quedan menos de 2 bytes antes de `streamEnd` o del fin del archivo, la decodificación se
  detiene.
- `count` se limita al espacio restante de salida.
- El bucle se detiene cuando `write == plainLen` o el flujo termina.

Nuestra implementación informa además `rle_complete` (escribió exactamente `plainLen`),
`rle_consumed`, y si el flujo declarado queda dentro del archivo. No hay **codificador RLE** aquí,
por lo que no se afirma compatibilidad de ida y vuelta.

## Salida DDS

Se espera que tanto los payloads directos como los RLE comiencen con una cabecera DDS de 128 bytes
seguida de la superficie. Véase [dds.md](dds.md) para el diseño de cabecera observado. Nuestro
parser valida el magic `DDS `, `dwSize == 124`, las dimensiones contra la cabecera del atlas y la
longitud total contra `128 + surface`; estas comprobaciones son adiciones más allá de `PatReader`.

## Muestras verificadas (E-004)

Tres archivos `.pat` reales extraídos en modo de solo lectura del juego instalado:

| Archivo | Tamaño | SHA-256 | Patterns | Sprites | Parts | Atlas |
|---|---:|---|---:|---:|---:|---:|
| `sys_combo00.pat` | 550,550 | `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2` | 795 | 2,082 | 198 | 3 |
| `round_d00.pat` | 8,883,349 | `fdd166956752c036f3a66ac13310dc422df8be19a971af55bea1259646228cc0` | 322 | 5,391 | 219 | 3 |
| `round_tutorial00.pat` | 1,107,989 | `40dee8723cea1e6fa4ca966f9f216657b955e9c5eb8d958f3087794bb964ceed` | 23 | 639 | 37 | 1 |

Los tres: firma en 0, `_STR` en `0x20`, `_END` como los últimos 4 bytes, cero bytes sobrantes,
cero problemas. Ningún nombre de pattern duplicado; cada sprite referencia un ID de part existente.

| Archivo | ID del atlas | Nombre `PGNM` | Tamaño | Formato | Almacenamiento | Packed | Stream | Plain | SHA-256 del DDS |
|---:|---|---|---|---|---|---:|---:|---:|---|
| `sys_combo00.pat` | 0 | `sys_combo00.dds` | 256×256 | 21 | RLE | 111,339 | 111,323 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | `sys_combo03.dds` | 256×256 | 21 | RLE | 70,974 | 70,958 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | `sys_combo02.dds` | 256×256 | 21 | RLE | 200,902 | 200,886 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | `round_c00.dds` | 1024×1024 | 21 | directo | 4,194,432 | — | — | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | `round_c01.dds` | 1024×1024 | 21 | directo | 4,194,432 | — | — | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | `rc_tsubu00.dds` | 256×256 | DXT5 | RLE | 57,627 | 57,611 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | `round_t00.dds` | 512×512 | 21 | directo | 1,048,704 | — | — | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Observaciones:

- En los cuatro atlas RLE, `streamLen` (`PGT2+36`) es 16 bytes menor que `packed` (`PGT2+4`), y la
  decodificación consumió exactamente `streamLen` bytes y escribió exactamente `plainLen` bytes.
- Nueve parts en `sys_combo00.pat`, doce en `round_d00.pat` y ocho en `round_tutorial00.pat`
  referencian IDs de atlas que no tienen bloque `PGST` en el mismo archivo (Q-03). Tres, tres y una
  parts respectivamente tienen nombres vacíos. Se registran, no se tratan como errores de parser.

## Censo completo del juego instalado (E-011)

Las **591/591** entradas `.pat` instaladas (1,689,309,167 bytes) se extrajeron en modo de solo
lectura una a una y se parsearon con el parser de 0.4.0: **0 problemas**; 78,422 patterns, 675,695
sprites, 93,938 parts y 911 atlas.

| Medida | Resultado |
|---|---|
| Atlas con cabecera `DDS ` válida | 911/911 (480 directos + 431 RLE) |
| Finalización RLE | 431/431 decodificados exactamente a `plainLen` y consumieron el flujo |
| Formatos de atlas | numérico `21` = 583, `DXT5` = 318, `DXT1` = 10 |
| Patterns `P_ST` sin nombre y sin `PANA` | 12 en 3 archivos (véase arriba) |
| Apariciones de `PRAS` | 1,772 en 4 archivos |
| `PPTE` presente | 93,938/93,938 parts; dimensiones 32–2,048 |
| `PGTE` presente | 911/911 atlas |
| Nombres de pattern duplicados | 25 archivos, 150 apariciones en exceso |
| Referencias sprite → part ausentes | 0 |
| Referencias de atlas `PPTP` distintas de cero | 88,082 en total; 64,891 (73.67%) apuntan a un ID de atlas no embebido en el mismo archivo |
| Archivos con al menos un ID `PPTP` sin resolver | 543 (44 archivos resuelven todas las referencias distintas de cero internamente; 121 IDs de atlas ausentes distintos, 20 IDs presentes distintos) |
| Relación de tamaño `PPSS` | 93,915/93,938 parts (99.976%); 23 parts atípicas en 8 grupos deduplicados |

El censo es estructural. No enumera las etiquetas omitidas por resincronización, y no establece el
significado en runtime de `PRAS`, `PPTE`/`PGTE`, la resolución de atlas compartidos ni los valores
atípicos de `PPSS` (Q-01, Q-02, Q-03).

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

`pat extract-dds` se niega a ejecutarse si el documento tiene problemas de nivel de error, escribe
cada atlas usando su nombre `PGNM` saneado (o `atlas_<id>.dds`), evita colisiones de nombre
añadiendo el ID del atlas y se niega a sobrescribir sin `--force`. Límites: archivo de entrada de
512 MiB, superficie de 64 MiB.

## Límites y preguntas abiertas

- El escaneo de etiquetas no es una gramática completa; las etiquetas desconocidas omitidas por
  resincronización no se enumeraron en los 591 archivos (Q-01).
- La semántica de los campos (coordenadas, zoom, tint, blend, prioridad, pivot, UV, `PRAS`,
  tamaños de referencia `PPTE`/`PGTE`) no está verificada (Q-02).
- 64,891/88,082 referencias `PPTP` distintas de cero apuntan a IDs de atlas no embebidos en el mismo
  archivo; el mecanismo de resolución no está explicado (Q-03).
- 23 parts `PPSS` (8 grupos deduplicados) no siguen la relación de tamaño del 99.976%; la causa es
  **UNKNOWN**.
- No existe escritor, codificador RLE ni prueba de aceptación en runtime (Q-04).
- Los tres archivos de E-004 se examinaron en profundidad; los 591 archivos están cubiertos solo por
  el censo estructural. El kit continúa intencionalmente más allá de un `PANA` ausente donde
  `PatReader` se detiene.

## Fuentes

- `src/Screens/PatReader.cpp:1-490` (commit de UNI2-IM `0fb16f9d...`)
- `docs/research/evidence-log.md` E-004, E-005, E-011
- `src/uni2_mod_doc/pat.py`
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`
