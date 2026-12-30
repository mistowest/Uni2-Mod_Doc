# Arquitectura del proyecto

Esta página describe cómo está construido Uni2-Mod_Doc: la base de conocimiento, el kit de solo
lectura, el registro de formatos, las comprobaciones que los mantienen consistentes y la frontera con
UNI2-IM.

## Capas

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ docs/                        evidence-based knowledge base              │
│   introduction/ research/ improvement-mod/ formats/ game-structure/     │
│   extraction/ sprites/ palettes/ animation/ audio/ characters/ stages/   │
│   reconstruction/ addon-development/ troubleshooting/ glossary/          │
│   mcp/ skills/  pt-BR/ es/ (complete localized mirrors)                  │
├──────────────────────────────────────────────────────────────────────────┤
│ schemas/resource-formats/    machine-readable registry + metadata        │
│   registry.json              id, confidence, tooling, spec path         │
│   <format>.json              summary, evidence, limits, tooling flags   │
├──────────────────────────────────────────────────────────────────────────┤
│ src/uni2_mod_doc/            Python 3.11+ standard-library toolkit       │
│   archive.py  pat.py         read-only parsers / validators / extractors │
│   registry.py checks.py      registry validation, repository checks      │
│   docs.py  mcp.py            Markdown helpers, stdio MCP server          │
│   cli.py  issues.py errors.py                                            │
├──────────────────────────────────────────────────────────────────────────┤
│ skills/  opencode.json       four Agent Skills, OpenCode registration,   │
│                              SKILL.pt-BR.md / SKILL.es.md references     │
├──────────────────────────────────────────────────────────────────────────┤
│ tests/  examples/  .github/workflows/ci.yml                              │
│   synthetic fixtures, CLI/MCP tests, repo/skill checks, opt-in game tests│
└──────────────────────────────────────────────────────────────────────────┘
```

### 1. Base de conocimiento (`docs/`)

- **Introducción** explica el propósito y la estructura del proyecto.
- **Investigación** reúne metodología, estado, fuentes, el registro de evidencia fechado,
  discrepancias entre documentación y código fuente, y preguntas abiertas. Es la columna vertebral
  que citan las demás páginas.
- **Improvement-mod** documenta cómo se comporta realmente UNI2-IM, verificado contra su código
  fuente en un commit fijado, con las discrepancias de la guía señaladas.
- **Formatos** contiene una página de especificación por formato registrado. Los formatos verificados
  describen diseño, validación y límites; los desconocidos describen solo lo que se sabe que existe y
  lo que debe verificarse.
- **Estructura del juego / extracción** describen la instalación, el inventario y la extracción
  segura.
- **Páginas de dominio** (sprites, paletas, animación, audio, personajes, escenarios) resumen lo que
  se sabe y lo que no en cada área y remiten a formatos y preparación.
- **Reconstrucción** separa lectura de reconstrucción y proporciona la matriz de preparación.
- **Desarrollo de add-ons, solución de problemas, glosario** son referencias prácticas.
- **MCP y skills** documentan el servidor MCP local (herramientas, protocolo, límites, seguridad) y
  las cuatro Agent Skills en `skills/`, validadas por `docs check` y servidas como recursos MCP.
- **Espejos localizados** en `docs/pt-BR/` y `docs/es/` reproducen cada página en portugués de Brasil
  y español; los documentos de política raíz (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) y
  los archivos de referencia de skills (`SKILL.pt-BR.md`, `SKILL.es.md`) también se traducen. El
  inglés sigue siendo autoritativo si una traducción se retrasa o entra en conflicto.

Se espera que cada página no esté vacía y enlace a la evidencia que la respalda. `docs check` impone
presencia, estructura de skills, completitud de traducciones y validez de enlaces; la revisión humana
impone calidad de evidencia y precisión de traducciones.

### 2. Registro de formatos de recurso (`schemas/resource-formats/`)

`registry.json` es el índice único de formatos. Cada entrada lleva:

- `id`, `name`, `confidence` (una de las cinco etiquetas);
- `tooling`: una lista de capacidades de solo lectura como `inspect`, `validate`, `extract`,
  `extract-dds`, `decode`;
- `spec`: ruta a la página de especificación (debe existir);
- `metadata`: nombre del archivo JSON por formato junto al registro.

Los metadatos por formato registran `category`, `summary`, `specification`, un objeto `tooling` con
flags booleanos explícitos (`read`, `validate`, `extract`, `extract_dds`, `decode`, `write`,
`reconstruct`, …), `evidence`, `limits` y `reconstruction_implied`.

`registry.py` impone consistencia:

- claves obligatorias en el registro y los metadatos;
- ids únicos, etiquetas de confianza válidas, rutas de especificación existentes;
- `id`, `name`, `confidence` y `specification` de los metadatos coinciden con la entrada del registro;
- `reconstruction_implied` debe ser `false`;
- los flags `write` y `reconstruct` no pueden ser `true` en la versión base;
- `tooling` no vacío en el registro si y solo si al menos un flag de herramienta de los metadatos es
  `true`;
- `evidence` y `limits` no vacíos.

Los formatos desconocidos (`ha6`, `pal`, `fbxex-stage-model`) se registran con
`confidence: "unknown"`, listas de herramientas vacías y todos los flags de herramienta de los
metadatos en falso. Esto hace explícita la ausencia de soporte en lugar de implícita.

### 3. Kit de solo lectura (`src/uni2_mod_doc/`)

| Módulo | Responsabilidad |
|---|---|
| `errors.py` | Jerarquía de excepciones: `NotAnIndexError`, `ArchiveIntegrityError`, `ArchiveExtractionError`, `PatError`, `PatExtractionError`, `RegistryError`, `DocsCheckError`, `DocsToolError`. |
| `issues.py` | `Issue(severity, code, message)` con severidades `error`/`warning` y códigos estables legibles por máquina. |
| `archive.py` | Parser `ArchiveIndex`, `find`/`find_virtual`, `validate_entries`, `inspect_index_file`, `scan_game_dir`, `extract_entry`, `extract_virtual_path` y `resolve_game_dir` compartido (respaldo en `UNI2_GAME_DIR`). |
| `pat.py` | `parse_pat`/`load_pat`, estructuras de pattern/sprite/part/atlas, `rle_decode`, comprobaciones de cabecera DDS, `extract_dds`. |
| `registry.py` | `load_registry`, `validate_registry`, `list_formats`, `get_format`. |
| `checks.py` | `check_repository`: archivos/secciones obligatorios, skills, completitud de traducciones, enlaces, registro, extensiones prohibidas de assets. |
| `docs.py` | Helpers de listado, búsqueda y lectura de Markdown acotados y seguros para rutas, para herramientas y recursos MCP. |
| `mcp.py` | Servidor MCP solo stdlib sobre stdio: despacho JSON-RPC, 15 herramientas, recursos, validación de argumentos. |
| `cli.py` | Análisis de argumentos y salida JSON/texto para `archive`, `pat`, `registry`, `docs`, `mcp serve`. |

Decisiones de diseño:

- **Solo biblioteca estándar.** Sin dependencias de runtime; la CI no instala nada. Python 3.11+.
- **Separar análisis y validación.** Los parsers devuelven datos más listas de `Issue`.
  `ArchiveIndex.from_file` lanza excepción ante cabeceras estructuralmente inválidas; los problemas de
  integridad (archivo ausente, entrada fuera de límites) se informan como errores en
  `validate_entries` y en `scan`. Para PAT, `parse_pat` nunca lanza excepción ante contenido
  malformado; registra problemas y `ok` es falso si existe algún error.
- **Más estricto donde la seguridad o la claridad lo exigen.** `ArchiveIndex.from_bytes` rechaza
  nombres de archivo con separadores de ruta, nombres no imprimibles, sumas de recuentos de carpetas
  que no coinciden con el recuento de archivos de la cabecera y bytes sobrantes. El lector de UNI2-IM
  es más permisivo (deja de leer entradas cuando los recuentos de carpetas superan el recuento de
  archivos y no comprueba bytes sobrantes). Este rigor se documenta en
  [data-archive-index.md](../formats/data-archive-index.md).
- **Reflejar donde la compatibilidad importa.** El recorrido de etiquetas PAT, los desplazamientos de
  resincronización (`at + 4`), el límite de superficie de 64 MiB, la regla de payload directo
  (`packed == surface + 128`) y la semántica RLE reflejan `PatReader.cpp` para que recuentos y
  payloads puedan compararse con el objetivo de integración. Las comprobaciones extra (finalización de
  RLE, consumo del flujo, consistencia de cabecera DDS) son aditivas y se informan como problemas.
- **Extracción segura.** Las rutas de salida las aporta el llamador. La extracción de archivos
  transmite en bloques de 1 MiB a un archivo `.part`, valida límites de entrada, se niega a
  sobrescribir salida existente sin `force` y se niega a escribir sobre el archivo o índice de origen.
  Las rutas virtuales rechazan letras de unidad, rutas absolutas, `..`, segmentos vacíos y caracteres
  de control. La extracción DDS de PAT sanea nombres `PGNM` a un componente de nombre de archivo
  seguro dentro del directorio de destino y comprueba que toda salida prevista esté libre de colisiones
  y ausente antes de escribir nada.

Códigos de salida de la CLI: `0` éxito, `1` fallo de validación o extracción fallida, `2` error
esperado de la herramienta (archivo ausente, ruta insegura, sobrescritura rechazada, entrada de
registro malformada).

**Servidor MCP y Skills (0.2.0).** `mcp.py` expone las mismas funciones verificadas como 15
herramientas MCP: cinco de archivo (`scan`, `index_info`, `list_folders`, `list_entries`,
`extract_path`), tres de PAT (`inspect`, `validate`, `extract_dds`), tres de registro (`list`, `get`,
`validate`) y cuatro de docs (`list`, `search`, `read`, `check`). Trece son de solo lectura; las dos
herramientas de extracción escriben solo en rutas de salida explícitas aportadas por el llamador y
reutilizan las protecciones de sobrescritura, límites y ruta de la CLI. Los argumentos de las
herramientas se validan contra esquemas JSON declarados antes del despacho (claves desconocidas,
tipos incorrectos y valores fuera de rango producen JSON-RPC `-32602`); los fallos esperados de
ejecución devuelven `isError: true`. `resources/list` y `resources/read` exponen Markdown en `docs/` y
`skills/` como `uni2://docs/...` y `uni2://skills/...`, con contención de ruta y límite de lectura de
256 KiB. El servidor habla JSON-RPC 2.0 delimitado por saltos de línea sobre stdio y admite el
handshake clásico `initialize` para las revisiones de protocolo `2024-11-05`, `2025-03-26` y
`2025-06-18`. No tiene listener de red, autenticación ni sandbox. `skills/<id>/SKILL.md` contiene
cuatro guías de flujo de trabajo y `opencode.json` registra `./skills` para OpenCode; las skills son
instrucciones simples y no añaden capacidades. Detalles: [Servidor MCP](../mcp/README.md) y
[Skills](../skills/README.md).

### 4. Pruebas, ejemplos y CI

- `tests/fixtures.py` construye índices de archivo sintéticos (registros de 80 y 64 bytes) y blobs
  `PAniDataFile` mínimos (atlas directos y RLE, un pattern/sprite/part) sin ningún dato del juego.
- `tests/test_archive.py`, `tests/test_pat.py`, `tests/test_cli_repo.py` cubren análisis, validación,
  seguridad de extracción, comportamiento de la CLI, validación de registro y comprobaciones de
  repositorio.
- `tests/test_mcp.py` inicia `mcp serve` como subproceso y prueba el handshake stdio, códigos de
  error, validación de argumentos, límite de tamaño de mensaje, recursos, rechazo de path traversal y
  cada herramienta contra fixtures sintéticos de archivo/PAT y el repositorio.
- `tests/test_skills.py` verifica las cuatro skills, `opencode.json` y los rechazos del verificador de
  skills.
- `tests/test_translations.py` verifica las comprobaciones de completitud de traducciones y los
  enlaces de documentación/pruebas localizados.
- `tests/test_real_game.py` es opcional mediante `UNI2_GAME_DIR` (ruta a la carpeta `d/` del juego,
  documentada en `.env.example`) y se omite en caso contrario. Escanea la instalación y extrae a un
  directorio temporal el PAT de ejemplo más PATs de casos límite (`PANA` opcional, `PRAS`, tamaños
  de referencia `PPTE`/`PGTE`). La suite, la CLI y las comprobaciones stdio del MCP de 0.3.0
  también se ejecutaron con Python 3.13.5 de Windows bajo Wine 10 (E-008, E-009); las
  incorporaciones de 0.4.0, incluido el nuevo respaldo de entorno del MCP, se verificaron en Linux
  (E-021).
- `examples/inspect_installation.py` demuestra un escaneo de solo lectura, extracción de un `.pat` a
  un directorio temporal y resumen de PAT; comparte el respaldo `UNI2_GAME_DIR` con la CLI y las
  herramientas MCP.
- `.env.example` documenta `UNI2_GAME_DIR`; `.env` es ignorado por `.gitignore` y nunca se carga
  automáticamente. La CLI `archive scan`/`archive extract-path`, el script de ejemplo y las
  herramientas MCP `archive_scan`/`archive_extract_path` aceptan un `d_dir` omitido y recurren a
  `UNI2_GAME_DIR`; un argumento explícito lo anula.
- `.github/workflows/ci.yml` ejecuta la suite de pruebas (38 pruebas en total: 35
  sintéticas/repositorio más 3 opcionales con el juego real; sin `UNI2_GAME_DIR`, 35 pasan y 3 se
  omiten), `registry validate`, `docs check`, pruebas rápidas de la CLI y una prueba rápida stdio
  del MCP en Python 3.11, 3.12 y 3.13.

### 5. Comprobaciones de repositorio (`checks.py`)

`check_repository(root)` informa:

- archivos obligatorios ausentes o vacíos (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`,
  `CHANGELOG.md`, `LICENSE`, `pyproject.toml`, `opencode.json`, el registro, `docs/README.md`,
  `docs/mcp/README.md`, `docs/skills/README.md` y docs principales);
- secciones de documentación obligatorias ausentes o vacías;
- problemas de skills: directorio `skills/` o skill obligatoria ausente, IDs kebab-case inválidos,
  directorios de skill sin `SKILL.md`, frontmatter `name`/`description` ausente, descripciones
  demasiado largas o cuerpos de instrucciones vacíos;
- problemas de traducción: espejos pt-BR/español ausentes o vacíos para cualquier página en inglés bajo
  `docs/`, documentos de política raíz localizados ausentes, páginas traducidas huérfanas, o archivos
  `SKILL.pt-BR.md` y `SKILL.es.md` ausentes/vacíos;
- problemas de validación del registro;
- enlaces Markdown relativos rotos (código en bloque, código inline y enlaces externos se ignoran);
- archivos comprometidos con extensiones de assets del juego o binarios (`.pat`, `.dds`, `.wav`,
  `.ogg`, `.ha6`, `.pal`, `.fbx`, `.exe`, `.dll`, `.zip`, `.d`, `.dat`, `.cg`, `.bmp`, `.png`,
  `.jpg`, …) fuera de directorios de build/salida ignorados.

## La frontera con UNI2-IM

UNI2-IM es el objetivo de integración en runtime, no una dependencia. La frontera es:

- **Solo referencia.** Leemos el código fuente de UNI2-IM (commit `0fb16f9d...`) para documentar
  comportamiento y comparar nuestros parsers de solo lectura. No copiamos código, y este repositorio
  es MIT mientras UNI2-IM es GPL-3.0.
- **Sin acoplamiento de runtime.** El kit nunca carga UNI2-IM, inyecta en el juego ni lee la
  configuración de UNI2-IM para cambiarla. Solo lee archivos del juego y archivos PAT.
- **Docs de integración explícitas.** Las páginas de `docs/improvement-mod/` describen dónde
  encajaría una futura herramienta o add-on en UNI2-IM (rutas virtuales de file-mod, `addon.ini`,
  módulos, APIs Lua/nativa, asset packs, manifiestos de actualización), con hechos verificados y
  advertencias conocidas.
- **Fijación de versión.** Los hechos sobre UNI2-IM se fijan a un commit y versión (1.1.4). Cuando el
  proyecto upstream cambia, el commit fijado, el registro de evidencia y la lista de discrepancias
  indican qué debe reverificarse.

## Puntos de extensión

Para añadir un formato verificado:

1. Reúne evidencia y regístrala en [research/evidence-log.md](../research/evidence-log.md).
2. Escribe una página de especificación en `docs/formats/` y registra el formato con metadatos.
3. Implementa un parser/validador/extractor de solo lectura en `src/uni2_mod_doc/` con códigos
   `Issue`.
4. Añade pruebas sintéticas y, si es útil, una prueba opcional con el juego.
5. Expón un subcomando CLI solo si tiene una implementación real; actualiza docs y `ROADMAP.md`.
6. Añade una herramienta MCP solo cuando existan la función subyacente, los límites, las pruebas y la
   documentación; añade o actualiza una skill solo cuando su flujo de trabajo esté respaldado por
   herramientas/docs verificados. Ejecuta la suite completa:
   `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v`.
7. Al cambiar o añadir una página de documentación en inglés, actualiza los espejos correspondientes
   en `docs/pt-BR/` y `docs/es/` (y docs raíz localizados/referencias de skill cuando cambien);
   `docs check` impone completitud y enlaces válidos.

Los escritores, reempaquetadores y hooks de runtime intencionadamente no son puntos de extensión de
la línea 0.x; requieren un diseño separado que primero demuestre compatibilidad de ida y vuelta.

## Qué evita esta arquitectura

- **Capacidades fantasma:** el registro y los docs no pueden afirmar herramientas que el código no
  tiene, porque `registry validate` cruza los flags de los metadatos con la lista del registro.
- **Fugas de assets:** `docs check` rechaza extensiones de assets/binarios en el árbol de trabajo, y
  las pruebas nunca requieren archivos del juego.
- **Deriva silenciosa:** las discrepancias documentación/código fuente y el commit fijado hacen
  visibles los cambios de UNI2-IM; el registro de evidencia anota entradas exactas (hashes, tamaños)
  para poder recomprobar resultados.
- **Extracción insegura:** validación de rutas, comprobaciones de límites, rechazo de sobrescritura y
  protección del origen están probados y documentados en [SECURITY.md](../../../SECURITY.es.md).
