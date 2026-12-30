# Flujo de extracción

El kit `uni2-mod-doc` puede extraer entradas individuales de los archivos `d/` y payloads DDS de
atlas a partir de archivos `.pat`. La extracción es **de solo lectura respecto del juego** y
siempre escribe en una ruta que tú elijas.

**Confianza:** CONFIRMED (este proyecto) — los comportamientos siguientes están implementados en
`src/uni2_mod_doc/archive.py`, `src/uni2_mod_doc/pat.py`, `src/uni2_mod_doc/cli.py` y las
herramientas MCP en `src/uni2_mod_doc/mcp.py`, y están cubiertos por pruebas sintéticas más
ejecuciones con archivos reales en Linux y en Python 3.13.5 de Windows bajo Wine 10 (evidence-log
E-004, E-006, E-007, E-008).

> **Extracción no es reconstrucción.** Obtener un archivo o textura del juego no dice nada sobre si
> el juego aceptará una versión modificada o reconstruida. Véase
> [reconstruction/README.md](../reconstruction/README.md).

## Reglas

1. **Nunca extraigas dentro del repositorio.** Los archivos `.pat`, `.dds`, `.wav`, `.ha6`, `.pal`,
   `.fbx` y otros archivos del juego extraídos son assets protegidos por derechos de autor. Usa un
   directorio temporal como `/tmp/uni2-work` o `%TEMP%\uni2-work` y bórralo al terminar.
2. **Nunca escribas en la instalación del juego.** El kit solo lee `d/` y escribe en el argumento
   de ruta de salida. No pases una ruta dentro de `d/` como salida.
3. **Calcula el hash de lo que extraigas** al registrar evidencia. `archive extract` imprime el
   recuento de bytes y el SHA-256; `pat extract-dds` informa lo mismo por atlas.
4. **Registra solo metadatos** (recuentos, hashes, tamaños, valores de campos) en este repositorio,
   nunca payloads ni capturas de pantalla que contengan arte del juego.
5. **Respeta las licencias.** UNI2-IM es GPL-3.0; las herramientas de la comunidad son solo pistas
   hasta que se confirmen sus licencias.

## Paso a paso

```bash
# Optional convenience: copy .env.example to .env, set UNI2_GAME_DIR to the d/ path,
# then source it explicitly (the toolkit never loads .env automatically):
cp .env.example .env
# edit .env, then:
set -a; . ./.env; set +a
export WORK="/tmp/uni2-work"
mkdir -p "$WORK"

# 1. Validate the installation's indexes (read-only; d_dir defaults to UNI2_GAME_DIR)
uni2-mod-doc archive scan

# 2. Find an index and folder. Example: sys_combo00.pat lives in grpdat\System
#    (use `archive scan --indexes --json` or `archive list` to locate files)
uni2-mod-doc archive scan --indexes --json > "$WORK/scan.json"

# 3. Extract one entry by virtual path across indexes (d_dir omitted via UNI2_GAME_DIR)
uni2-mod-doc archive extract-path 'grpdat/System/sys_combo00.pat' "$WORK/sys_combo00.pat"

# 4. Inspect and validate the .pat structure
uni2-mod-doc pat inspect "$WORK/sys_combo00.pat"
uni2-mod-doc pat validate "$WORK/sys_combo00.pat"

# 5. Extract atlas DDS payloads to the temporary directory
uni2-mod-doc pat extract-dds "$WORK/sys_combo00.pat" "$WORK/sys_combo00-dds"

# 6. When done, remove extracted assets
rm -rf "$WORK"
```

Un argumento de ruta explícito sigue funcionando y anula `UNI2_GAME_DIR`:

```bash
uni2-mod-doc archive scan "/path/to/game/d"
uni2-mod-doc archive extract-path "/path/to/game/d" 'grpdat/System/sys_combo00.pat' "$WORK/sys_combo00.pat"
```

Para un archivo de índice explícito (nombre visible en `scan --indexes`):

```bash
uni2-mod-doc archive info "$UNI2_GAME_DIR/<index-file>" --entries
uni2-mod-doc archive extract "$UNI2_GAME_DIR/<index-file>" 'grpdat\System' sys_combo00.pat "$WORK/sys_combo00.pat"
```

## Referencia de comandos

| Comando | Lee | Escribe | Notas |
|---|---|---|---|
| `archive scan [d_dir] [--json] [--indexes]` | todos los archivos en `d/` hasta 32 MiB | nada | Valida índices, existencia del archivo y límites de las entradas. `d_dir` se toma de `UNI2_GAME_DIR` por defecto. |
| `archive info <index_file> [--entries] [--json]` | un índice y los metadatos de su archivo | nada | Muestra cabecera/carpetas/entradas y problemas. |
| `archive list <index_file> [--folder F] [--json]` | un índice | nada | Lista carpetas o entradas de una carpeta. |
| `archive extract <index_file> <folder> <file> <output> [--force] [--json]` | índice + entrada del archivo | `<output>` | Se niega a sobrescribir sin `--force`; se niega a sobrescribir el origen. |
| `archive extract-path [d_dir] <virtual_path> <output> [--force] [--json]` | índices válidos en orden de nombre ordenado | `<output>` | La ruta virtual debe ser relativa, con carpeta y archivo. `d_dir` se toma de `UNI2_GAME_DIR` por defecto. |
| `pat inspect <file.pat> [--json] [--no-details]` | `.pat` | nada | Imprime recuentos, atlas, estado RLE y problemas. |
| `pat validate <file.pat> [--json]` | `.pat` | nada | Termina con código distinto de cero si hay problemas de nivel de error. |
| `pat extract-dds <file.pat> <output_dir> [--force] [--json]` | `.pat` | archivos `.dds` | Rechaza documentos con problemas de nivel de error; se niega a sobrescribir sin `--force`. |

La salida `--json` son datos legibles por máquina estables, destinados a scripts y registros de
evidencia.

### Equivalentes MCP

El servidor MCP local expone las mismas operaciones de extracción con las mismas comprobaciones de
seguridad:

| Herramienta MCP | Equivalente CLI | Notas |
|---|---|---|
| `archive_scan` | `archive scan --json` | `include_indexes: true` opcional añade resúmenes por índice; `d_dir` usa por defecto el `UNI2_GAME_DIR` del servidor cuando se omite. |
| `archive_index_info` | `archive info --json` | Solo resumen; sin lista de entradas. |
| `archive_list_folders` | `archive list --json` | Paginado (`limit` 1–1000, predeterminado 200). |
| `archive_list_entries` | `archive list --folder F --json` | Paginado; filtro opcional por carpeta exacta. |
| `archive_extract_path` | `archive extract-path ... --json` | `d_dir` usa por defecto el `UNI2_GAME_DIR` del servidor cuando se omite; escribe solo en `output` explícito; `force` desactivado por defecto. |
| `pat_inspect` | `pat inspect --json` | Detalles acotados mediante `include_details` y `max_items` (1–500). |
| `pat_validate` | `pat validate --json` | Devuelve problemas en el payload; no hace fallar la llamada del protocolo. |
| `pat_extract_dds` | `pat extract-dds ... --json` | Escribe solo en `output_dir` explícito; `force` desactivado por defecto. |

Véase [docs/mcp/README.md](../mcp/README.md) para configuración del cliente, esquemas y manejo de
errores. El servidor MCP es stdio local, sin autenticación ni sandbox; las reglas anteriores siguen
aplicando.

## Propiedades de seguridad implementadas

Extracción de archivos (`src/uni2_mod_doc/archive.py`):

- La entrada debe existir, tener nombre no vacío y tamaño distinto de cero (UNI2-IM ignora las
  demás).
- `offset + size` de la entrada debe caber dentro del archivo; el nombre del archivo debe ser un
  nombre de archivo simple y seguro.
- La salida se escribe en `<output>.part` en bloques de 1 MiB y se renombra atómicamente con
  `os.replace` al tener éxito; una lectura fallida no deja un archivo final parcial.
- La salida existente se rechaza salvo que se use `--force`; el archivo de origen nunca se
  sobrescribe, ni siquiera con `--force`.
- Las rutas virtuales se normalizan (`/` → `\`) y rechazan rutas absolutas, dos puntos de unidad,
  caracteres de control, segmentos vacíos y segmentos `.`/`..`.
- El parsing de índice limita el índice a 32 MiB, las carpetas a 20,000 y las entradas a 200,000;
  los recuentos de carpetas deben sumar el recuento de la cabecera y los bytes sobrantes se
  rechazan.

Extracción PAT (`src/uni2_mod_doc/pat.py`):

- El archivo de entrada está limitado a 512 MiB; las superficies de atlas a 64 MiB.
- `extract-dds` rechaza documentos con problemas de nivel de error.
- Los nombres de atlas se sanean a nombres de archivo seguros (o `atlas_<id>.dds`); las colisiones
  reciben el ID del atlas añadido; los archivos existentes se rechazan salvo que se use `--force`.
- Los búferes extraídos se validan en cuanto a magic/tamaño/dimensiones del DDS, como se describe
  en [formats/dds.md](../formats/dds.md).

## Qué debe contener el registro de evidencia

Al publicar un hallazgo, registra:

- la ruta virtual de la entrada de origen, nombre del archivo de índice, nombre del archivo de
  datos, desplazamiento y tamaño;
- el SHA-256 de la entrada extraída;
- la versión de la herramienta y la línea de comandos;
- recuentos/valores de campos o hashes de payloads derivados;
- límites y lo que **no** se comprobó.

Nunca hagas commit de los archivos extraídos en sí. `uni2-mod-doc docs check` rechaza extensiones
comunes de assets y binarios (`.pat`, `.dds`, `.wav`, `.ha6`, `.pal`, `.fbx`, `.png`, `.d`, `.dat`,
`.exe`, `.dll`, `.zip` y otras) en cualquier punto del repositorio.

## Límites

- Extraer un `.pat` o un DDS no implica que el juego pueda cargar una versión modificada.
- Solo los formatos documentados en [formats/README.md](../formats/README.md) tienen lectores; las
  encuestas de 0.4.0 de DDS sueltos, `.cg`, `.img`, `.ha6`, `.pal`, audio, listas y replays
  añadieron evidencia, no extractores ni parsers.
- Sin reempaquetado de archivos, sin escritura de PAT, sin codificación RLE, sin codificación DDS,
  sin conversión de audio/modelo.
- `.env` nunca se carga automáticamente; cárgalo explícitamente (`set -a; . ./.env; set +a`) y
  nunca hagas commit de `.env` (ignorado por `.gitignore`).

## Fuentes

- `src/uni2_mod_doc/archive.py`, `pat.py`, `cli.py`, `mcp.py`
- `docs/research/evidence-log.md` E-003, E-004, E-006, E-007, E-021
- [CONTRIBUTING.md](../../../CONTRIBUTING.es.md), [SECURITY.md](../../../SECURITY.es.md)
