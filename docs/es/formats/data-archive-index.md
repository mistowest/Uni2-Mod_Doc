# Índice de archivo de datos (`d/`)

El juego guarda la mayor parte de sus recursos en una carpeta llamada `d/`. Contiene archivos
grandes con nombres ofuscados y pequeños **archivos de índice** que describen qué carpetas y
archivos viven dentro de cada archivo, con desplazamientos de bytes y tamaños. UNI2-IM lee estos
índices en `src/Game/Files/GameArchive.cpp`; el `archive.py` de este proyecto es una
implementación independiente del mismo diseño con una validación más estricta.

**Confianza:** CONFIRMED para el diseño, la ecuación de tamaño, las reglas de búsqueda y los
recuentos del juego instalado (véase [evidence-log.md](../research/evidence-log.md) E-003).
**UNKNOWN** para el significado de tres campos de 32 bits sin interpretar.

- Metadatos del registro: [`data-archive-index.json`](../../../schemas/resource-formats/data-archive-index.json)
- Fuente: `src/Game/Files/GameArchive.cpp:13-331` en el commit de UNI2-IM
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`

## Diseño

Todos los enteros son little-endian. Los nombres son campos de bytes de ancho fijo rellenos con
NUL; el juego instalado usa ASCII imprimible.

### Cabecera (64 bytes)

| Desplazamiento | Tamaño | Campo | Notas |
|---:|---:|---|---|
| 0 | 4 | `folder_count` | Debe ser 1..20,000 en UNI2-IM (`GameArchive.cpp:135-139`). |
| 4 | 4 | `file_count` | Debe ser 1..200,000 (`:136-139`). |
| 8 | 4 | desconocido | Varía; no interpretado. |
| 12 | 52 | `archive_name` | Nombre simple del archivo junto al índice; relleno con NUL; debe ser imprimible (`:146-152`). |

### Registros de carpeta (`folder_count` × 128 bytes)

| Desplazamiento (relativo) | Tamaño | Campo | Notas |
|---:|---:|---|---|
| 0 | 4 | `entry_count` | Número de registros de entrada que siguen para esta carpeta. |
| 4 | 4 | desconocido | No interpretado. |
| 8 | 4 | desconocido | No interpretado. |
| 12 | 116 | `name` | Ruta de carpeta, por ejemplo `grpdat\System`; rellena con NUL. |

### Registros de entrada (`file_count` × 80 o 64 bytes)

UNI2-IM acepta tamaños de registro de entrada 80 y 64 (`kEntrySizes`, `:19`); el tamaño del
registro se infiere de la ecuación exacta de tamaño del archivo, no se almacena en él. El campo de
nombre tiene 64 bytes para registros de 80 bytes y 48 bytes para registros de 64 bytes
(`nameBytes = entryBytes - 16`, `:17,154`).

| Desplazamiento (relativo) | Tamaño | Campo | Notas |
|---:|---:|---|---|
| 0 | 4 | `field0` | Siempre 0 en las 20,188 entradas del juego instalado; no interpretado. |
| 4 | 4 | `field4` | A menudo igual al tamaño de la superficie DDS (por ejemplo 4,194,432 o 262,272); no interpretado. |
| 8 | 4 | `size` | Tamaño del payload en bytes. |
| 12 | 4 | `offset` | Desplazamiento del payload en el archivo referenciado. |
| 16 | 64 o 48 | `name` | Nombre de archivo dentro de la carpeta; relleno con NUL. |

Las entradas se almacenan agrupadas por carpeta: `entry_count` registros para la carpeta 0, luego
para la carpeta 1, y así sucesivamente.

### Ecuación exacta de tamaño

Un archivo de índice se acepta solo si su longitud en bytes es exactamente una de:

```text
64 + folder_count * 128 + file_count * 80
64 + folder_count * 128 + file_count * 64
```

Esta es `EntrySizeFor` en `GameArchive.cpp:62-74`, comprobada en `:141-144`. El juego instalado
tiene solo registros de 80 bytes en los 27 índices.

## Qué hace UNI2-IM al leer

Fuente: `src/Game/Files/GameArchive.cpp:78-200`.

- Escanea cada archivo que no sea directorio en `d/` de como máximo 32 MiB, lee al menos 64 bytes
  y lo ofrece a `TakeIndex`; los archivos que fallan las comprobaciones se omiten silenciosamente
  (`:95-108`).
- Un índice se acepta cuando: tamaño ≥ 64; los recuentos de carpetas/archivos están dentro de
  rango; se cumple la ecuación exacta de tamaño; `archive_name` es ASCII imprimible no vacío; y el
  archivo referenciado existe en `d/` (`:130-152`).
- UNI2-IM lee el `entry_count` de cada carpeta y luego lee esa cantidad de registros de entrada,
  limitando el total al `file_count` de la cabecera (`:179-197`). **No** comprueba que los
  recuentos de carpetas sumen `file_count`, que el parsing consuma todo el archivo o que las
  entradas queden dentro del archivo.
- Las entradas con `size == 0` o nombre vacío se ignoran (`:192-193`).
- El tercer dword de la carpeta (`unknown` en +8 del registro de carpeta) y el dword de cabecera
  en +8 no se leen en ningún punto de la ruta de parsing y no se interpretan aquí.

### Semántica de búsqueda

`GameArchive::Find` (`GameArchive.cpp:227-249`):

1. Prueba carpetas cuyo nombre sea igual a la carpeta solicitada **sin distinguir
   mayúsculas/minúsculas**; dentro de la carpeta, compara nombres de archivo sin distinguir
   mayúsculas/minúsculas (`:213-225,230-237`).
2. Si ninguna carpeta exacta coincide, prueba carpetas cuyo nombre **termina con** el texto de la
   carpeta solicitada, sin distinguir mayúsculas/minúsculas, en el orden de los índices
   (`EndsWithNoCase`, `:202-211,239-246`).
3. Devuelve la primera coincidencia.

`FolderFor` (usado por `List`) usa solo la prueba de sufijo (`:202-211,260-276`). `ReadHead` busca
hasta `entry.offset`, lee `min(entry.size, limit)` bytes e informa el tamaño total de la entrada
(`:284-322`). La ruta de lectura no valida que `offset + size` quepa en el archivo; una lectura
truncada del archivo falla mediante `fread`.

## Evidencia del juego instalado (E-003)

Escaneo del `d/` de la instalación de investigación con `archive scan`:

| Métrica | Valor |
|---|---|
| Archivos en `d/` | 111 |
| Bytes totales | 16,262,962,472 |
| Índices encontrados / válidos | 27 / 27 |
| Archivos no índice omitidos | 84 |
| Carpetas | 1,126 |
| Entradas | 20,188 |
| Bytes de entrada declarados | 16,092,311,770 |
| Tamaños de registro de entrada observados | solo `[80]` |
| Tamaños de archivo de índice | 272 – 574,128 bytes |
| Errores / advertencias | 0 / 0 |

Los recuentos de entradas por carpeta de nivel superior y por extensión están tabulados en
[evidence-log.md](../research/evidence-log.md) E-003. Las siete entradas `.fbx` están bajo
`bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` y `bg\bg090`.

## Nuestro lector y sus comprobaciones extra

`src/uni2_mod_doc/archive.py` implementa el mismo diseño de cabecera, carpeta y entrada, además de
comprobaciones que UNI2-IM no realiza:

- Límite de índice de 32 MiB, límite de carpetas de 20,000, límite de archivos de 200,000 (las
  mismas constantes de la fuente).
- Los valores `entry_count` de las carpetas deben sumar el `file_count` de la cabecera (de lo
  contrario, error `archive_integrity`).
- El parsing debe consumir el archivo exactamente; los bytes sobrantes se rechazan.
- El archivo referenciado debe existir; toda entrada debe cumplir `offset + size <= archive_size`
  (de lo contrario, error `entry_out_of_bounds`).
- Los nombres de archivo y de índice deben ser nombres ASCII imprimibles simples, sin separadores,
  dos puntos de unidad ni `.`/`..`; esto es más estricto que la comprobación de nombre imprimible
  de UNI2-IM.
- La extracción rechaza entradas con nombre vacío o tamaño cero (UNI2-IM las ignora), se niega a
  sobrescribir sin `--force`, se niega a escribir sobre el archivo de origen y escribe mediante un
  archivo temporal `.part` con `os.replace`.
- `extract-path` normaliza `/` a `\`, rechaza rutas absolutas, dos puntos de unidad, caracteres de
  control, segmentos vacíos y segmentos `.`/`..`, y busca índices válidos en orden alfabético de
  nombre de archivo de índice. No afirma reproducir el orden global de carpetas de UNI2-IM entre
  archivos.

## Comandos

```bash
# Validate every index in a d/ directory (read-only)
uni2-mod-doc archive scan "/path/to/game/d"
uni2-mod-doc archive scan "/path/to/game/d" --json --indexes

# Inspect one index
uni2-mod-doc archive info "/path/to/game/d/<index-file>"
uni2-mod-doc archive info "/path/to/game/d/<index-file>" --entries --json
uni2-mod-doc archive list "/path/to/game/d/<index-file>" --folder 'grpdat\System'

# Extract one entry to an explicit path outside the repository
uni2-mod-doc archive extract "/path/to/game/d/<index-file>" 'grpdat\System' sys_combo00.pat /tmp/uni2/sys_combo00.pat
uni2-mod-doc archive extract-path "/path/to/game/d" 'grpdat/Announce/round_d00.pat' /tmp/uni2/round_d00.pat
```

La extracción imprime los bytes escritos y el SHA-256 de la entrada extraída. Las salidas son assets
del juego: mantenlas fuera del repositorio.

## Límites y preguntas abiertas

- El significado del dword de cabecera en +8, de los dwords de carpeta en +4/+8 y de los campos de
  entrada `field0`/`field4` es **UNKNOWN** (Q-12).
- La variante de entrada de 64 bytes se acepta en la fuente, pero no se observó en el juego
  instalado.
- La búsqueda de carpeta por sufijo puede coincidir con una carpeta distinta si el nombre de una
  carpeta es sufijo de otra; el impacto práctico es **UNKNOWN** (Q-13).
- Los casos límite del sistema de archivos insensible a mayúsculas/minúsculas de Windows y otras
  builds del juego no se probaron.

## Fuentes

- `src/Game/Files/GameArchive.cpp:13-331` (commit de UNI2-IM `0fb16f9d...`)
- `docs/research/evidence-log.md` E-002, E-003
- `schemas/resource-formats/data-archive-index.json`
