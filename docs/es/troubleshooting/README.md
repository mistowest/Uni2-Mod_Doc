# Solución de problemas

Problemas comunes con el kit `uni2-mod-doc`, su servidor MCP local y Agent Skills, las comprobaciones de
repositorio y la integración con UNI2-IM. Cada entrada separa lo que es **CONFIRMED** a partir de la
fuente o del código de este proyecto de los problemas de runtime que **no** se reprodujeron en Windows
aquí.

## Kit y repositorio

### `python3 -m uni2_mod_doc` dice "No module named uni2_mod_doc"

El paquete vive bajo `src/`. Define `PYTHONPATH=src` o instálalo:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc --version
# or
python3 -m pip install -e .
uni2-mod-doc --version
```

Requiere Python 3.11 o superior; no hay dependencias de terceros.

### `archive scan` encuentra 0 índices

Pasa el directorio **`d/` del juego**, no la raíz del juego, o configura `UNI2_GAME_DIR`:

```bash
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
# or copy .env.example to .env, set UNI2_GAME_DIR, source it, then:
uni2-mod-doc archive scan
```

El escáner solo mira archivos regulares directamente en el directorio que pasas o que proporciona la
variable de entorno. Los archivos menores de
64 bytes o mayores de 32 MiB, y los archivos que no cumplen las reglas de cabecera/tamaño de índice, se
cuentan como archivos no índice omitidos (CONFIRMED: `src/uni2_mod_doc/archive.py`).

### `archive scan` dice `d/ directory not given`

No se proporcionó ni un argumento `d_dir` ni `UNI2_GAME_DIR`. Pasa el directorio `d/` del juego
explícitamente o define `UNI2_GAME_DIR` (copia `.env.example` a `.env`, edítalo y cárgalo con
`set -a; . ./.env; set +a`). `.env` nunca se carga automáticamente, y la CLI, el ejemplo y las
herramientas de archivo MCP devuelven un error cuando no está presente ninguna de las dos fuentes.

### `archive extract` se niega a sobrescribir

Las salidas existentes se rechazan salvo que se pase `--force`. La herramienta también se niega a
escribir sobre el archivo de origen o el índice incluso con `--force`. Elige una nueva ruta de salida o
pasa `--force` solo cuando reemplaces tu propia copia temporal.

### `archive extract-path` dice que la ruta es inválida o no se encuentra

- La ruta virtual debe ser relativa y contener una carpeta y un nombre de archivo, por ejemplo
  `grpdat/System/sys_combo00.pat`. `/` se normaliza a `\`.
- Las rutas absolutas, los dos puntos de unidad, los caracteres de control, los segmentos vacíos y los
  segmentos `.`/`..` se rechazan por diseño.
- La búsqueda prueba primero el nombre exacto de carpeta, luego el sufijo del nombre de carpeta, sin
  distinguir mayúsculas/minúsculas (reflejando UNI2-IM). Nuestro `extract-path` busca índices válidos en
  orden ordenado de nombre de archivo de índice y elige la primera coincidencia; no afirma reproducir el
  orden global de carpetas de UNI2-IM entre archivos.
- Ejecuta `archive scan <d_dir> --indexes --json` para ver qué índices y carpetas existen.

### `pat validate` informa errores

`pat validate` sale con código 1 cuando existen problemas de nivel error. Códigos comunes:

- `missing_signature` / `file_too_short` (errores): el archivo no empieza con `PAniDataFile` o es menor
  que el desplazamiento del cuerpo `0x20`. Nuestro analizador comprueba la firma en el desplazamiento 0
  y espera `_END`; el propio `PatReader.cpp` no comprueba la firma.
- `missing_end_marker` / `trailing_bytes_after_end` (advertencias): el escaneo de nivel superior se
  detuvo sin ver `_END`, o hay bytes tras `_END`. Se informan en el JSON de `pat inspect` y
  `pat validate`, pero por sí solos no hacen que `pat validate` salga con código distinto de cero. Las
  cabeceras truncadas de pattern/part/atlas son errores (`pattern_header_truncated`,
  `pattern_name_truncated`, `part_name_truncated`, `atlas_data_outside_file`).
- `rle_incomplete` (error) / `rle_stream_truncated` (advertencia): el flujo RLE terminó antes de escribir
  `plainLen` bytes, o la longitud declarada del flujo supera el final del archivo;
  `atlas_data_outside_file` (error) significa que el flujo comienza más allá del archivo. `pat inspect`
  muestra `rle_complete`, `rle_written`, `rle_consumed`, `stream_bytes` y `plain_bytes`.
- `atlas_dds_header_invalid` (error): un payload de atlas no empieza con una cabecera `DDS ` de 128 bytes
  con `dwSize == 124`.
- `atlas_dds_dimension_mismatch` / `atlas_dds_size_mismatch` (advertencias): las dimensiones de la
  cabecera DDS o la longitud del payload no concuerdan con la cabecera del atlas.

`pat inspect` siempre sale con 0 e imprime problemas; usa `pat validate` para salida distinta de cero en
errores. Comprueba la severidad del problema en la salida o el JSON, no solo la presencia de un problema.

### `pat extract-dds` se niega a ejecutarse o no extrae nada

- Se niega a procesar documentos con cualquier problema de nivel error. Ejecuta `pat validate` primero.
- Los atlas con formato no soportado (cualquier cosa distinta de DXT1, DXT5 o numérico 21/22/23/25/26) o
  payload vacío no producen DDS y se informan en `skipped`.
- Las salidas `.dds` existentes se rechazan salvo `--force`. Usa un directorio de salida nuevo bajo
  `/tmp` o `%TEMP%`.
- Los archivos `.dds` extraídos son assets del juego. No los coloques en este repositorio; `docs check`
  rechaza archivos `.dds`.

### `docs check` falla con `forbidden_asset_extension`

Existe un archivo con extensión de asset/binario (por ejemplo `.pat`, `.dds`, `.wav`, `.png`, `.dll`,
`.zip`, `.dat`, `.d`) en el árbol fuera de directorios de salida ignorados. Bórralo o muévelo fuera del
repositorio. La comprobación es intencionada; véase [SECURITY.md](../../../SECURITY.es.md).

### `docs check` falla con `broken_link`

Un enlace Markdown relativo apunta a una ruta que no existe. Los anclas (`#...`) y las URLs externas
`http(s)://` se ignoran. Ten en cuenta que los spans de código y los bloques de código se eliminan antes
de comprobar los enlaces.

### `registry validate` falla

Comprueba que `schemas/resource-formats/registry.json` y cada JSON de metadatos concuerdan en `id`,
`name`, `confidence` y `spec`/`specification`, que `reconstruction_implied` es `false`, que ningún flag
`write`/`reconstruct` es verdadero, y que el `tooling` del registro no está vacío exactamente cuando un
flag de herramienta de los metadatos es verdadero. Véase [formats/README.md](../formats/README.md).

### El cliente MCP no puede iniciar o conectar con `uni2-mod-doc`

- `mcp serve` es un proceso **stdio**, no un servidor de red: escribe mensajes de protocolo en stdout y
  lee JSON-RPC delimitado por saltos de línea desde stdin, luego sale con EOF. No hay puerto ni URL a la
  que conectar.
- Inícialo con `PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root /path/to/Uni2-Mod_Doc` desde la
  raíz del repositorio, o instala el paquete (`pip install -e .`) y usa
  `uni2-mod-doc mcp serve --root ...`. El `--root` debe apuntar a un checkout que contenga `docs/` y
  `schemas/resource-formats/` para las herramientas de docs/registro; las herramientas de archivo/PAT
  toman rutas explícitas.
- El servidor implementa el handshake clásico `initialize` (`2024-11-05`, `2025-03-26`, `2025-06-18`).
  No implementa `server/discover` ni el borrador 2026-07-28. Si un cliente lo sondea primero, configura
  el handshake clásico; para OpenCode V2 añade `"protocol": "legacy"` a la entrada del servidor en
  `mcp.servers`. Véase [Servidor MCP](../mcp/README.md) para configuraciones.
- Si ejecutas el servidor manualmente, recuerda que espera entrada y no produce nada hasta recibir una
  línea; cierra stdin (Ctrl-D) para detenerlo. Los logs o tracebacks van solo a stderr.

### La herramienta MCP devuelve `isError: true` o un error JSON-RPC

- `isError: true` es un **fallo esperado de ejecución de herramienta**: archivo ausente, `.pat` inválido
  que rechaza la extracción de DDS, sobrescritura rechazada (pasa `force: true` solo para tu propia
  salida temporal), ruta insegura, entrada demasiado grande o una ruta de docs que no es un archivo `.md`
  visible. El contenido de texto empieza por `error:` y explica la causa.
- `-32602` (parámetros inválidos) significa que la forma de la solicitud es incorrecta: herramienta
  desconocida, argumento obligatorio ausente, argumento extra desconocido, tipo incorrecto o entero fuera
  de rango. Comprueba la tabla de herramientas y los límites en [Servidor MCP](../mcp/README.md).
- `-32002` significa un recurso `uni2://docs/...` / `uni2://skills/...` desconocido, ausente o excluido.
- `-32601` significa que el método no está implementado (por ejemplo prompts o completions); solo se
  soportan `initialize`, `ping`, `tools/*` y `resources/*`.
- `pat_validate` y `registry_validate` devuelven sus hallazgos en el payload JSON (`ok: false` e
  `issues`) con `isError: false`; una validación fallida no es un fallo de protocolo.

### `docs_read`, `docs_search` o un recurso se comporta de forma inesperada

- Las rutas de `docs_read` son relativas al repositorio, deben terminar en `.md` y no pueden ser
  absolutas, contener `..` ni apuntar a directorios ocultos o `out/`, `extracted/`, `build/`, `dist/`.
  Las lecturas están acotadas a `max_bytes` (predeterminado 128 KiB, máximo 256 KiB) e informan
  `truncated`.
- `docs_search` exige que **cada** término separado por espacios aparezca en la **misma línea** (sin
  distinguir mayúsculas/minúsculas), devuelve como máximo `limit` coincidencias (predeterminado 10,
  máximo 50) e informa `total` y `truncated`. Usa `path_prefix` para restringir a una carpeta como
  `docs/formats`.
- Los recursos MCP cubren solo `docs/` y `skills/`. `resources/list` muestra las URIs exactas; usa
  `resources/read` con una de ellas en lugar de construir una ruta.

### Una Agent Skill no la descubre OpenCode

- Los IDs de skill vienen de la ruta, no del `name` del frontmatter: `skills/uni2-pat-inspection/SKILL.md`
  tiene ID `uni2-pat-inspection`. Los archivos deben llamarse exactamente `SKILL.md` dentro del
  directorio de la skill (o ser un `.md` de nivel raíz en una fuente configurada).
- Un `description` ausente o vacío impide que OpenCode anuncie la skill. `docs check` exige `name`,
  `description` (≤1024 caracteres) y un cuerpo no vacío.
- OpenCode resuelve la entrada relativa `"./skills"` en `opencode.json` desde el **directorio de trabajo
  activo**, no desde el archivo de configuración. Inicia OpenCode en la raíz del repositorio o usa una
  ruta absoluta en una configuración global. Comprueba permisos de `skill` y busca una fuente posterior
  que sobrescriba el mismo ID. Véase [Skills](../skills/README.md).

### `docs check` falla con errores de skill

La comprobación exige `opencode.json`, `docs/mcp/README.md`, `docs/skills/README.md` y las cuatro skills
en `REQUIRED_SKILLS`. Códigos típicos: `missing_skills_dir`, `missing_skill`,
`missing_skill_manifest`, `skill_id_invalid` (debe ser kebab-case en minúsculas, 1–64 caracteres),
`skill_frontmatter_missing` (debe empezar por `---`), `skill_name_missing`,
`skill_description_missing`, `skill_description_too_long`, `skill_body_empty`. Corrige el archivo
`skills/<id>/SKILL.md` o consulta [Reglas de autoría de skills](../skills/README.md).

### La prueba del juego real se omite

`tests/test_real_game.py` solo se ejecuta cuando `UNI2_GAME_DIR` está definido al directorio `d/` del
juego:

```bash
UNI2_GAME_DIR="/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" \
  PYTHONPATH=src python3 -m unittest tests.test_real_game -v
```

La misma variable puede guardarse en `.env` (ignorado por git) y cargarse antes de ejecutar. Las tres
pruebas opcionales son de solo lectura, extraen archivos `.pat` de muestra/casos extremos a directorios
temporales y los eliminan. Sin la variable, se omiten limpiamente para que la CI nunca necesite archivos
del juego.

## Comportamiento de UNI2-IM

Estos elementos provienen de leer la fuente de UNI2-IM en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`; véase
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md). Los síntomas de runtime en
Windows no se reprodujeron aquí.

### Un módulo habilitado por un add-on no está activo

- La activación de módulos ocurre antes del congelamiento al inicio. Habilitar un add-on tras el
  lanzamiento requiere reinicio para la activación de módulo.
- La activación de add-on es en memoria: no escribe `Modules.ini`. Comprueba el valor `[Modules]` del
  propio módulo en `UNI2-IM\Config\Modules.ini`.
- Los tokens de módulo desconocidos se ignoran. Usa una de las 14 claves del catálogo; los nombres
  internos de enum como `Id_Training` no se aceptan.
- El modo streamer suprime `Music`, `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`,
  `CharacterArt` y `ModPacks` al congelar, incluso si los solicita un add-on.
- Las instalaciones limpias y las configuraciones reparadas pueden tener valores predeterminados
  distintos (los 14 activados vs. 7 activados/7 desactivados); no supongas que un `Modules.ini` reparado
  coincide con uno limpio (D-10).

### Desactivar un add-on no apagó su módulo

`AddonManager::SetEnabled` actualiza la configuración y recarga Lua cuando corresponde, pero no
reescribe `Modules.ini` ni limpia flags congelados; desactivar un add-on con módulos establece un
requisito de reinicio (D-05). Tras reiniciar, el módulo sigue `Modules.ini` a menos que otro add-on
habilitado lo solicite.

### Un asset de la lista `Assets = ...` de un add-on no se carga

`Assets` en `addon.ini` solo se guarda y se muestra; ningún consumidor lo lee (D-04). Coloca archivos en
la carpeta convencional (`BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`) dentro de un add-on
habilitado. Los consumidores de assets guardan en caché o escanean una vez por proceso, así que reinicia
tras cambiar assets.

### Los cambios de shader en un add-on no surten efecto

La carpeta `Shaders/` de un add-on es solo una semilla. `ShaderPack::InstallBundled` copia archivos a
`UNI2-IM\Shaders` una vez por stamp de versión y nunca sobrescribe archivos existentes. Edita archivos en
`UNI2-IM\Shaders` o elimina/renombra la copia instalada, luego reinicia.

### Un add-on nativo no carga

Rutas de fallo confirmadas en la fuente (`src/Addons/AddonManager.cpp:976-1013`):

- La ruta de la DLL escapa de la carpeta del add-on o es absoluta (`AddonPaths::ResolveContained` la
  rechaza).
- `LoadLibraryA` falla (arquitectura incorrecta, dependencia ausente, archivo corrupto). El juego es x86;
  la DLL debe ser x86 de 32 bits.
- Falta el export `UNI2_AddonInit`, o la función devuelve `false`.
- `addon.ini` carece de una sección `[Addon]` legible o no tiene clave `Native`/`Dll`.
- El add-on está desactivado en `Config\Addons.ini`.
- Si se declaran `Entry` y `Native`, la carga nativa ocurre solo si la entrada Lua se cargó
  correctamente.

Ten en cuenta que el loader no precomprueba la versión de la API; el add-on debe inspeccionar
`host->apiVersion` por sí mismo. La fuente dice versión 7; el ejemplo v2 de la guía está obsoleto (D-01).

### Instalar desde un repositorio GitHub falla

Las instalaciones GitHub exigen que la última release exponga un `addon-manifest.json` analizable (o
fallback `manifest.json`) y un asset ZIP de release. No hay fallback de branch/zipball de `main` (D-06).
Publica una release con el manifiesto y el ZIP. Las URLs directas y los enlaces de Google Drive exigen un
ZIP y siempre muestran la advertencia de descarga sin firma y confirmación (D-11).

### `repo.txt` / actualizaciones de add-on se comportan de forma inesperada

- La comprobación en el juego arranca cuando el directorio del juego tiene un `repo.txt` no vacío o
  cuando `[Mod] CheckAddonUpdates` (predeterminado `1`) está habilitado y hay al menos un add-on
  instalado.
- `repo.txt` acepta `owner/repo`, URLs de GitHub y enlaces directos; los comentarios empiezan por `#` o
  `;`. El analizador acepta URLs directas `http://`, pero las rutas de instalación exigen HTTPS, así que
  las entradas HTTP simples son efectivamente inutilizables.
- El loader combina `repo.txt` del directorio del juego y del directorio del loader; la comprobación en
  el juego lee solo el directorio del juego.
- La comparación de versiones es numérica hasta cuatro enteros o comparación de tag sin distinguir
  mayúsculas/minúsculas, no semver completo con ordenación de pre-release. Una versión/tag remoto no
  vacío puede tratarse como actualización.
- La extracción de actualización copia sobre el objetivo sin borrar archivos obsoletos; los add-ons
  puramente Lua pueden recargar, otros necesitan reinicio.
- Los checksums ausentes/malformados en instalaciones normales de add-on advierten y piden confirmación;
  las discrepancias fallan. La inicialización oficial de assets aborta ante cualquier advertencia de
  inspección.

### Comprobación de actualización o expectativas de privacidad

La lista de red del README de UNI2-IM está incompleta (D-09). La fuente muestra actividad de red para
actualizaciones del núcleo, comprobaciones de actualización de add-ons (`CheckAddonUpdates` predeterminado
`1`), sincronización de `repo.txt`, descargas de catálogo/manifiesto/icono/ZIP del loader y
`UpdateOnStart` opcional. No se encontró telemetría en el código auditado, pero esto es una auditoría de
fuente, no una captura de red. No hay firma de código; el SHA-256 se comprueba contra manifiestos
obtenidos por HTTPS/GitHub.

### Seguridad general

- UNI2-IM es una modificación del juego con hooks y ejecución nativa/Lua; no hay sandbox. Mantén
  respaldos y prueba en una copia si es posible.
- Nunca edites archivos de `d/` directamente para investigación. Usa extracción a un directorio temporal
  y deja la instalación en solo lectura.
- Véase [SECURITY.md](../../../SECURITY.es.md) para informar vulnerabilidades de herramientas.

## ¿Sigues atascado?

Consulta [research/open-questions.md](../research/open-questions.md) para incógnitas conocidas, luego
abre un issue con el comando exacto, la versión de la herramienta, la versión de Python y la salida. No
adjuntes assets del juego ni archivos extraídos; los hashes y recuentos bastan.
