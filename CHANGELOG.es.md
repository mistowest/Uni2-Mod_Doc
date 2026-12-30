# Changelog

Todos los cambios notables de Uni2-Mod_Doc se documentan aquí. El formato sigue
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) y el proyecto usa versionado semántico
mientras está en la serie de base 0.x.

## [0.4.0] — 2026-12-30

Pasada completa de verificación y documentación de solo lectura. No se añaden escritores,
parcheadores, decodificadores de píxeles, conversores de modelos, hooks de runtime ni recursos del
juego; los formatos desconocidos siguen siendo UNKNOWN con herramientas vacías.

### Added

- **Censo completo de PAT y extensiones del analizador:** las 591 entradas `.pat` instaladas se
  analizaron en solo lectura (1.689.309.167 bytes) con 0 problemas, 78.422 patrones, 675.695
  sprites, 93.938 partes y 911 atlas (911 cabeceras DDS válidas: 480 directas + 431 RLE, 431/431
  completas). El analizador expone `PANA` opcional ausente (`has_pana=false`, nombre vacío,
  `counts.patterns_without_pana`, continuación intencionada donde `PatReader` se detiene; 12
  patrones en 3 archivos), payloads `PRAS` (1.772 apariciones en 4 archivos) y tamaños de
  referencia `PPTE`/`PGTE`; las salidas de resumen/JSON añaden `reference_size`, `pras` y el nuevo
  recuento. Se añadieron pruebas sintéticas y opcionales de juego real.
- **Encuestas agregadas de solo lectura (scripts/resultados externos mantenidos fuera del
  repositorio):** `.dds` sueltos (2.809), `.cg` (112), `.img` (84), `.ha6` (143), `.pal` (114) y
  PNG de BasePals (30), `.wav` (11.907), `.lst`/`.csv`/`.txt` y listas de audio, modelos de escenario
  fbxex (29 directorios) con una comprobación estructural binario-vs-JSON, agregados de envoltorio de
  replay (918) y escaneo de tokens ASCII/UTF-16LE de `uni2.exe`. Los hallazgos, hashes y límites
  están en E-010–E-020; ninguno de estos añade herramientas al registro.
- **Comprobaciones cruzadas con la fuente:** correlaciones de campos de archivo, `DdsImage.cpp`,
  manejo de `.cg`/`.ha6` en `CgImage.cpp`, separación de
  `BasePals.cpp`/`PngPalette.cpp`/`PaletteFile.cpp`, magia `.img` en `StageArchive.cpp`, campos de
  material de fbxex, código de listas de audio/paquetes de sonido y fuentes de replay en el commit
  fijado de UNI2-IM.
- **Comodidad de entorno:** `.env.example` documenta `UNI2_GAME_DIR`; `.env` está ignorado por
  `.gitignore` y nunca se carga automáticamente. Un fallback compartido
  `archive.resolve_game_dir` hace que `d_dir` sea opcional en la CLI
  `archive scan`/`archive extract-path`, el script de ejemplo y las herramientas MCP
  `archive_scan`/`archive_extract_path`;
  las rutas explícitas siguen anulando la variable de entorno y un valor ausente devuelve un
  error/salida 2 claros. Las pruebas cubren casos positivos y de entorno ausente en la CLI y en el
  protocolo MCP stdio.
- **Documentación y metadatos:** páginas de investigación, páginas de formatos y metadatos por
  formato actualizados (DDS/DDS suelto, censo PAT, correlaciones de campos de archivo,
  observaciones estructurales para formatos desconocidos), páginas de
  dominio/reconstrucción/estructura del juego/extracción/introducción/MCP/skills/solución de
  problemas, glosario, guía de `.env.example`, espejos completos pt-BR/es y las versiones 0.4.0.

### Changed

- Versión actualizada a `0.4.0` en `pyproject.toml` y `uni2_mod_doc.__version__`.
- Los formatos desconocidos (`ha6`, `pal`, `fbxex-stage-model`) permanecen `confidence: "unknown"`
  con todas las flags de herramienta en false y listas de CLI/herramientas vacías; las herramientas
  de registro DDS siguen limitadas a payloads de atlas PAT.
- Los esquemas MCP `archive_scan` y `archive_extract_path` ya no exigen `d_dir` cuando
  `UNI2_GAME_DIR` está presente; la semántica de protocolo/errores no cambia.

### Verified in this release

- Suite de Linux: 38 pruebas en total; con `UNI2_GAME_DIR` pasan las 38; sin él pasan 35 y se
  omiten 3 pruebas de juego real (E-021). `docs check`, `registry validate`, `compileall`, pruebas
  rápidas de fallback de entorno de CLI/ejemplo y una prueba rápida MCP stdio pasan.
- Invariante de solo lectura: el hash del listado de `d/` posterior a la ejecución coincide con la
  línea base previa (`e518ec586144bd9fcdf0357a895918194756eab67582227ce058833c61b0bde3`).
- La verificación de Python 3.13.5 de Windows bajo Wine 10 sigue siendo la suite de 0.3.0 (E-008,
  E-009); las adiciones de 0.4.0 se verificaron solo en Linux.

### Known limitations

- Las encuestas estructurales no son gramáticas completas ni pruebas de runtime:
  `PRAS`/`PPTE`/`PGTE`, resolución compartida de atlas (64.891/88.082 refs), 8 grupos atípicos
  `PPSS`, frecuencia de etiquetas desconocidas, gramática de `.ha6`, semántica de slots/compartición
  de `.pal`, significado de `.img`/`NVT3`/dword 72, conversión/reconstrucción de fbxex, sustitución
  de audio y semántica de registros de replay siguen UNKNOWN.
- La frase de la wiki "28 shipped stages" y la afirmación de reconstrucción byte a byte siguen sin
  verificar (29 directorios de escenario contienen `bg.fbx.bin`); la comparación binario-vs-JSON es
  solo estructural.
- Sin escritores, codificadores, decodificadores de píxeles, conversores ni hooks de runtime. No se
  realizaron pruebas en Windows nativo, clientes MCP con GUI ni pruebas en runtime de UNI2-IM en el
  juego.

## [0.3.0] — 2026-12-30

Completa el conjunto de documentación en portugués de Brasil y español y registra la verificación de
Python de Windows bajo Wine. No se añaden nuevos conocimientos de formato, escritores, decodificación
de píxeles, integración en runtime con UNI2-IM ni recursos del juego.

### Added

- **Espejos completos de la documentación:** las 39 páginas en inglés de `docs/` ahora tienen copias
  en portugués de Brasil en `docs/pt-BR/` y copias en español en `docs/es/`, preservando encabezados,
  bloques de código, comandos, rutas, hashes y etiquetas de confianza.
- **Documentos de política localizados:** `CONTRIBUTING.pt-BR.md`, `CONTRIBUTING.es.md`,
  `SECURITY.pt-BR.md`, `SECURITY.es.md`, `ROADMAP.pt-BR.md`, `ROADMAP.es.md`,
  `CHANGELOG.pt-BR.md`, `CHANGELOG.es.md`, más `README.pt-BR.md` y `README.es.md` actualizados para
  coincidir con el README inglés de 0.3.0.
- **Traducciones de referencia de las skills:** `SKILL.pt-BR.md` y `SKILL.es.md` junto a `SKILL.md`
  en las cuatro skills; el `SKILL.md` en inglés sigue siendo el archivo canónico cargado por los
  agentes.
- **Comprobaciones y pruebas de traducción:** `checks.check_translations` y las comprobaciones de
  traducción de skills en `docs check` informan de espejos ausentes, vacíos, sin traducir o huérfanos
  (`missing_translation`, `empty_translation`, `untranslated_translation`, `orphan_translation`,
  `missing_skill_translation`, `empty_skill_translation`, `untranslated_skill_translation`). El nuevo
  `tests/test_translations.py` añade cuatro pruebas; la suite crece a 34 pruebas (32
  sintéticas/de repositorio + 2 opcionales de juego real).
- **Registro de verificación Windows/Wine (E-008):** Python 3.13.5 de Windows bajo Wine 10 ejecutó el
  kit, las pruebas de juego real, las comprobaciones de CLI, el script de ejemplo y la prueba rápida
  MCP stdio contra el `d/` instalado en solo lectura; los resultados de traducción y comprobaciones
  locales se registran en E-009.

### Changed

- `docs/` y los READMEs de la raíz describen el diseño de traducción de 0.3.0,
  `tests/test_translations.py`, las copias localizadas de skills y la verificación Wine.
- `src/uni2_mod_doc/checks.py` valida traducciones y copias de traducción de skills junto con las
  comprobaciones existentes de docs, registro, enlaces e higiene de assets.
- La descripción de la herramienta MCP `docs_check` menciona la validación de traducción y copias de
  skill; los recursos MCP ahora incluyen docs localizados y copias de referencia de skills porque
  enumeran archivos Markdown.
- Versión actualizada a `0.3.0` en `pyproject.toml` y `uni2_mod_doc.__version__`.

### Verified in this release

- Las 34 pruebas pasan localmente con `UNI2_GAME_DIR` definido; 32 pasan y 2 se omiten sin él
  (E-009).
- `registry validate`, `docs check`, validación JSON, compileall y la prueba rápida MCP stdio pasan;
  CI se ejecuta en Python 3.11, 3.12 y 3.13.
- Python 3.13.5 de Windows bajo Wine 10 pasó la suite de 30 pruebas del kit 0.2.0 y las comprobaciones
  de juego real (E-008), después la suite de 34 pruebas de 0.3.0 con y sin `UNI2_GAME_DIR`, además de
  comprobaciones de CLI, ejemplo y MCP stdio (E-009); nombres, tamaños y mtimes de los archivos de
  `d/` quedaron sin cambios antes y después de las ejecuciones.

### Known limitations

- Las comprobaciones de traducción son mecánicas (presencia, que no estén vacías, no identidad,
  resolución de enlaces); no hay comprobación automatizada de equivalencia semántica ni revisión
  externa por hablantes nativos.
- Los traductores deben mantener los espejos sincronizados cuando cambien las páginas en inglés; el
  inglés sigue siendo autoritativo.
- La verificación de Windows usó Wine, no Windows nativo; no se realizó ningún cliente MCP/OpenCode
  con GUI, lanzamiento del juego ni prueba en runtime de add-on/File Mod de UNI2-IM.
- Ningún escritor, parcheador, repaquetador, codificador RLE/DDS, decodificador de píxeles, conversor
  ni hook de runtime.
- `.ha6`, `.pal` y `fbxex` siguen UNKNOWN sin herramientas.

## [0.2.0] — 2026-12-30

Añade un servidor MCP local stdio y cuatro Agent Skills sobre la base 0.1.0. No se añaden nuevos
conocimientos de formato, escritores, decodificación de píxeles, integración en runtime con UNI2-IM ni
recursos del juego.

### Added

- **Servidor MCP** (`uni2-mod-doc mcp serve [--root .]`, módulo `src/uni2_mod_doc/mcp.py`):
  - JSON-RPC 2.0 delimitado por saltos de línea sobre stdio con el handshake clásico `initialize`;
    revisiones de protocolo soportadas `2024-11-05`, `2025-03-26`, `2025-06-18` (fallback `2025-06-18`).
  - 15 herramientas: `archive_scan`, `archive_index_info`, `archive_list_folders`,
    `archive_list_entries`, `archive_extract_path`; `pat_inspect`, `pat_validate`,
    `pat_extract_dds`; `registry_list`, `registry_get`, `registry_validate`; `docs_list`,
    `docs_search`, `docs_read`, `docs_check`.
  - Validación estricta de esquema de entrada, paginación/detalles/lecturas acotadas, ayudantes de
    documentación con confinamiento de rutas (`src/uni2_mod_doc/docs.py`), códigos de error JSON-RPC e
    `isError: true` para fallos de ejecución. Las herramientas de solo lectura llevan anotaciones de
    solo lectura; las dos de extracción escriben solo en rutas explícitas del llamador con las
    protecciones existentes de sobrescritura/origen.
  - Recursos MCP de solo lectura en `uni2://docs/...` y `uni2://skills/...`; `resources/templates/list`
    vacío. Sin prompts, sampling, elicitation, suscripciones ni escucha de red.
- **Agent Skills** en `skills/`: `uni2-archive-research`, `uni2-pat-inspection`,
  `uni2-improvement-mod-addons`, `uni2-mod-doc-contributor`. `opencode.json` registra `./skills` para
  OpenCode V2; las skills usan `SKILL.md` con frontmatter `name`/`description` y solo referencian
  docs/herramientas verificadas.
- **Documentación**: `docs/mcp/README.md` y `docs/skills/README.md`, más inicios rápidos de MCP/skills
  en `README.md`, `README.pt-BR.md` y `README.es.md`; actualizaciones de arquitectura, estado y
  metodología de investigación, fuentes, extracción, preparación de reconstrucción, solución de
  problemas, glosario y registro de evidencia (E-007).
- **Comprobaciones y pruebas**: `docs check` ahora exige `opencode.json`, las páginas de docs de
  MCP/skills y las cuatro skills, y valida IDs/frontmatter/descripciones/cuerpos de skills. Nuevos
  `tests/test_mcp.py` (handshake real de subproceso stdio, errores, las 15 herramientas, recursos,
  recorrido, límite de tamaño de mensaje) y `tests/test_skills.py`; la suite crece a 30 pruebas (28
  sintéticas/de repositorio + 2 opcionales de juego real). CI añade pruebas rápidas de CLI y MCP stdio.

### Changed

- `archive info` y la herramienta MCP `archive_index_info` comparten `archive.inspect_index_file`.
- La búsqueda en el registro añade `registry.get_format`; las comprobaciones de páginas de docs y
  skills amplían `checks.py`.
- Versión actualizada a `0.2.0` en `pyproject.toml` y `uni2_mod_doc.__version__`.

### Verified in this release

- Las 30 pruebas pasan localmente con `UNI2_GAME_DIR` definido; 28 pasan y 2 se omiten sin él.
- Las pruebas de subproceso MCP stdio verifican handshake, notificaciones, `ping`, `tools/list`,
  `resources/list`/`read`, las 15 herramientas contra fixtures sintéticas y el repositorio, códigos de
  error, rechazo de recorrido y rechazo de sobrescritura.
- `registry validate` y `docs check` pasan; el ayudante compartido de índice no cambia recuentos de
  escaneo del juego real ni resultados de extracción (E-003/E-004).

### Known limitations

- Ningún escritor, parcheador, repaquetador, codificador RLE/DDS, decodificador de píxeles, conversor
  ni hook de runtime.
- MCP es solo stdio local: sin autenticación, sandbox, transporte de red ni flujo `server/discover` de
  2026-07-28; probado mediante pruebas de protocolo de subproceso, no dentro de un cliente con GUI.
- Las skills son instrucciones validadas estructuralmente; sin harness de evaluación de modelos y sin
  pruebas de runtime en Windows.
- `.ha6`, `.pal` y `fbxex` siguen UNKNOWN sin herramientas.

## [0.1.0] — 2026-12-30

Primera versión pública de base (Fases 1–6): investigación verificada, kit de solo lectura, registro,
pruebas, CI y documentación. No se incluye ningún recurso del juego.

### Added

- **Kit de archivo de datos de solo lectura** (`uni2-mod-doc archive`):
  - `scan` valida cada índice de un directorio `d/`, reflejando las reglas de descubrimiento de
    UNI2-IM e informando de hallazgos de integridad más estrictos (suma de recuentos de carpeta, bytes
    finales, archivos ausentes, entradas fuera de límites, nombres de archivo inseguros).
  - `info` y `list` inspeccionan un archivo de índice, carpetas y entradas.
  - `extract` y `extract-path` transmiten una sola entrada en streaming a una ruta de salida elegida
    por el llamador, usando un archivo temporal `.part`, rechazando sobrescrituras sin `--force`,
    rechazando sobrescribir el archivo de origen o el índice, y validando límites y rutas virtuales.
  - Soporta los registros de entrada de 80 bytes presentes en el juego instalado y la variante de
    64 bytes aceptada por la fuente de UNI2-IM.
- **Kit PAniDataFile de solo lectura** (`uni2-mod-doc pat`):
  - `inspect`, `validate` y `extract-dds` para archivos `.pat`.
  - Lector estructural para patrones `P_ST`/`PANA`, sprites, partes `PPST` y atlas `PGST`/`PGT2`,
    siguiendo el recorrido de etiquetas y la resincronización de `PatReader.cpp`.
  - Decodificador RLE sin escape con informe de finalización y consumo del flujo.
  - Validación de cabecera DDS (cabecera de 128 bytes, dimensiones, tamaño frente a la superficie del
    atlas) y extracción DDS saneada.
- **Registro de formatos de recursos** (`schemas/resource-formats/`): registro de versión 1 del
  esquema con metadatos para `data-archive-index`, `panidatafile-pat`, `pat-rle-atlas` y `dds`
  (CONFIRMED, herramientas de solo lectura) y `ha6`, `pal`, `fbxex-stage-model` (UNKNOWN, sin
  herramientas). Validación de registro y metadatos mediante `uni2-mod-doc registry validate`.
- **Comprobaciones de repositorio** (`uni2-mod-doc docs check`): archivos y secciones obligatorios,
  comprobación de enlaces Markdown internos, consistencia del registro y rechazo de extensiones de
  recursos del juego o binarias versionadas.
- **Documentación** en `docs/`:
  - Introducción (visión, arquitectura).
  - Metodología, estado, fuentes, registro de evidencia, discrepancias documentación/fuente y
    preguntas abiertas.
  - Integración con UNI2-IM: visión general, file mods, add-ons, API Lua, API nativa, módulos, paquetes
    de assets, distribución y actualizaciones.
  - Especificaciones de formatos verificados: índice de archivo de datos, PAniDataFile (patrones,
    sprites, partes, atlas), salida DDS, más páginas de formatos UNKNOWN para `.ha6`, `.pal` y
    `fbxex`.
  - Estructura del juego, extracción, sprites, paletas, animación, audio, personajes, escenarios,
    matriz de preparación de reconstrucción, desarrollo de add-ons, solución de problemas y glosario.
  - Puntos de entrada README en portugués (Brasil) y español.
- **Pruebas**: suite `unittest` de biblioteca estándar con fixtures sintéticas de archivo y PAT,
  pruebas de CLI, comprobaciones de registro/docs y pruebas opcionales de juego real habilitadas con
  `UNI2_GAME_DIR`.
- **Ejemplo**: `examples/inspect_installation.py` (escaneo de solo lectura, extracción a directorio
  temporal, resumen de PAT).
- **CI**: workflow de GitHub Actions que ejecuta pruebas y comprobaciones de repositorio en Python
  3.11, 3.12 y 3.13.
- **Archivos del proyecto**: `LICENSE` MIT, `CONTRIBUTING.md`, `SECURITY.md`, `ROADMAP.md`, este
  changelog, `pyproject.toml`.

### Verified evidence recorded in this release

- `d/` del juego instalado: 27 índices válidos, 1.126 carpetas, 20.188 entradas, todos los registros
  de 80 bytes, 16.092.311.770 bytes declarados, cero errores de validación.
- `sys_combo00.pat`, `round_d00.pat`, `round_tutorial00.pat`: recuentos estructurales y cuatro
  decodificaciones de atlas RLE iguales a los tamaños declarados, los tres validando con cero
  problemas.
- UNI2-IM (commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, v1.1.4): API nativa de add-ons v7,
  14 módulos de funciones, análisis de manifiestos, registros de bindings Lua, diseño de paquetes de
  assets y formato de manifiesto de actualización.
- Discrepancias de documentación registradas (por ejemplo `MODDING_GUIDE.md` afirmando API nativa v2 y
  omitiendo varias funciones Lua presentes en la fuente).

### Known limitations

- Ningún escritor, parcheador, repaquetador, codificador RLE, decodificador de píxeles, conversor ni
  hook de runtime.
- Los diseños de `.ha6`, `.pal` y `fbxex` no están verificados y no tienen herramientas.
- El análisis de PAT refleja el escaneo con resincronización de `PatReader.cpp` y no es una gramática
  completa.
- No se publica ningún servidor MCP ni Skills en esta versión.

[0.1.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.1.0
[0.2.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.2.0
[0.3.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.3.0
[0.4.0]: https://github.com/mistowest/Uni2-Mod_Doc/releases/tag/v0.4.0
