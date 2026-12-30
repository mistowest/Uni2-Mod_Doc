# Uni2-Mod_Doc

Base de conocimiento técnico basada en evidencia y herramientas de investigación de **solo lectura**
para el modding de **UNDER NIGHT IN-BIRTH II Sys:Celes** (UNI2), construida a partir del
comportamiento real de [UNI2-Improvement-Mod](https://github.com/Zanaylo/UNI2-Improvement-Mod) (UNI2-IM).

**Idiomas:** [English](README.md) · [Português (Brasil)](README.pt-BR.md) · Español (este archivo) ·
**Documentación completa:** [Português (Brasil)](docs/pt-BR/README.md) · [Español](docs/es/README.md)

> **Estado: versión 0.4.0.** Una pasada completa de verificación y documentación de solo lectura: las
> 591 entradas `.pat` instaladas se analizaron sin problemas; encuestas agregadas de DDS sueltos,
> `.cg`, `.img`, `.ha6`, `.pal`/`BasePals`, audio, entradas de texto/lista, modelos de escenario
> fbxex, agregados de replay y tokens de `uni2.exe`; comprobaciones cruzadas con el código fuente;
> extensiones del analizador PAT para `PANA` opcional, `PRAS` y tamaños de referencia
> `PPTE`/`PGTE`; y configuración opcional de `UNI2_GAME_DIR` mediante `.env.example`.
> La documentación completa sigue disponible en inglés, portugués de Brasil y español, y el
> **servidor MCP** local por stdio y las cuatro **Agent Skills** exponen solo las capacidades
> verificadas de solo lectura descritas abajo. Todavía **no** hay escritor, parcheador, repaquetador,
> conversor de modelos, compilador de animación ni distribución de recursos del juego. Véase
> [ROADMAP.es.md](ROADMAP.es.md) y [docs/es/research/research-status.md](docs/es/research/research-status.md).

## Qué es este proyecto

- Una **base de documentación primero**, donde cada afirmación técnica lleva una etiqueta de
  confianza explícita y una fuente rastreable (ruta y línea del código, o experimento registrado).
- Un **kit de Python de solo lectura** (`uni2-mod-doc`, solo biblioteca estándar) que valida índices
  de archivo de `d/`, lista y extrae entradas individuales, inspecciona estructuralmente archivos
  `PAniDataFile` (`.pat`), decodifica sus flujos RLE de atlas, extrae payloads DDS de atlas y
  comprueba el registro y la documentación de este repositorio.
- Un **registro de formatos de recursos** (`schemas/resource-formats/`) que separa lo confirmado de
  lo que solo se sabe que existe.
- Un **servidor MCP (Model Context Protocol) local** (`uni2-mod-doc mcp serve`) y cuatro
  **Agent Skills** en `skills/` para investigar archivos, inspeccionar PAT, consultar add-ons de
  UNI2-IM y contribuir a este repositorio. Envuelven las mismas operaciones de solo lectura ya
  probadas; no añaden formatos nuevos ni capacidades de reconstrucción.
- **Traducciones completas de la documentación:** cada página de `docs/` tiene un espejo en portugués
  de Brasil en [`docs/pt-BR/`](docs/pt-BR/README.md) y en español en [`docs/es/`](docs/es/README.md);
  `CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG` y los textos de referencia de las skills también
  están traducidos.
- **Configuración de entorno opcional:** [`.env.example`](.env.example) documenta `UNI2_GAME_DIR`
  para el directorio `d/` del juego; `.env` está ignorado por git y nunca se carga automáticamente.
  La CLI `archive scan`/`archive extract-path`, el script de ejemplo y las herramientas MCP
  `archive_scan`/`archive_extract_path` omiten `d_dir` cuando está definido (las rutas explícitas
  siguen teniendo prioridad).

## Qué no es todavía

- **No** es un mod loader ni sustituye a UNI2-IM. UNI2-IM es el objetivo de integración en runtime y
  tiene licencia GPL-3.0; este repositorio es un proyecto MIT independiente sin código de UNI2-IM.
- **No** afirma que extraer implique reconstruir. Extraer un DDS de un `.pat` o un archivo de un
  archivo de `d/` no dice nada sobre si el juego aceptará una versión modificada o reconstruida en
  runtime.
- **No** distribuye recursos del juego, contenido descifrado, texturas extraídas, audio ni modelos
  convertidos. Toda salida de verificación queda fuera del control de versiones.
- **No** documenta formatos no verificados. `.ha6`, `.pal` y el contenedor de modelos de escenario
  `fbxex` están registrados como `unknown`, solo con observaciones estructurales y sin herramientas;
  véase [docs/es/formats/README.md](docs/es/formats/README.md).

## Verificado en resumen

Todo lo de esta tabla está respaldado por evidencia registrada en
[docs/es/research/evidence-log.md](docs/es/research/evidence-log.md) o por el código fuente de UNI2-IM
en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM versión 1.1.4).

| Área | Hallazgo | Confianza |
|---|---|---|
| Índices de archivo de `d/` | Cabecera de 64 bytes + carpetas de 128 bytes + entradas de 80 o 64 bytes; ecuación exacta de tamaño; juego instalado: 27 índices, 1.126 carpetas, 20.188 entradas, todos los registros de 80 bytes; correlaciones de campos de cabecera/carpeta 27/27 y 1.126/1.126 | CONFIRMED |
| `PAniDataFile` (`.pat`) | Contenedor basado en etiquetas con patrones `P_ST`/`PANA`, partes `PPST` y atlas `PGST`/`PGT2`; **591/591** archivos instalados se analizan con 0 problemas; `PANA` opcional (12 patrones), `PRAS` y tamaños de referencia `PPTE`/`PGTE` expuestos estructuralmente | CONFIRMED (subconjunto estructural) |
| RLE de atlas PAT | Byte distinto de cero = literal; `0x00 value count` = repetición; **431/431** atlas RLE instalados se decodifican al tamaño declarado exacto | CONFIRMED |
| Payloads DDS de atlas | Cabecera `DDS ` de 128 bytes + superficie; 911/911 atlas PAT válidos (480 directos, 431 RLE); formatos numéricos 21 (583), DXT5 (318), DXT1 (10) | CONFIRMED |
| Entradas `.dds` sueltas | 2.809 archivos encuestados estructuralmente: ARGB32/DXT5/DXT1/DXT3; el payload coincide con la base o la cadena de mips 2.809/2.809; 15 archivos con mipmaps son solo recursos de UI/sistema/idioma; semántica de `NVT3`/dword 72 desconocida | CONFIRMED (estructura de cabecera/payload) |
| Otras encuestas de 0.4.0 | 112 `.cg` (`BMP Cutter3`), 84 `.img` (cabecera de cinco i32), 143 `.ha6` (prefijo compartido de 49 bytes + etiquetas sin procesar), 114 `.pal` (133.136 B; correlación PLTE de BasePals), 11.907 `.wav` (RIFF PCM 48 kHz/16 bits), 29 directorios de escenario con concordancia estructural fbxex/JSON, 918 agregados de envoltorio de replay | CONFIRMED (observaciones estructurales) / UNKNOWN en runtime |
| API nativa de add-ons de UNI2-IM | `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit` / `UNI2_AddonShutdown`; `MODDING_GUIDE.md` aún dice v2 | CONFIRMED (fuente) |
| Módulos de funciones de UNI2-IM | 14 entradas en `FeatureCatalog.cpp` | CONFIRMED (fuente) |
| API Lua de UNI2-IM | Tabla global `uni2` con funciones raíz y subtablas; `MODDING_GUIDE.md` omite o describe mal algunas entradas | CONFIRMED (fuente) |
| Manifiestos de UNI2-IM | Claves y reglas de validación de `addon.ini` (`[Addon]`) y `mod.ini` (`[mod]`) | CONFIRMED (fuente) |
| `.ha6`, `.pal`, `fbxex` | Existen en el juego; solo observaciones estructurales (prefijo/etiquetas compartidos, bloques fijos/correlación PLTE, coincidencia binario-vs-JSON de fbxex); sin gramática/herramientas y runtime/reconstrucción sin verificar | UNKNOWN |

Verificación del kit: la suite de 38 pruebas (35 pruebas sintéticas/de repositorio incluidas las
comprobaciones de traducción y de fallback de entorno de CLI/MCP, más tres pruebas opcionales de
juego real contra el `d/` instalado), las comprobaciones de la CLI, el script de ejemplo y una
prueba rápida MCP stdio pasan en Linux (la suite, la CLI, el ejemplo y las comprobaciones MCP de
0.3.0 también pasaron en Python 3.13.5 de Windows bajo Wine 10; E-008, E-009, E-021). Sin
`UNI2_GAME_DIR`, 35 pasan y 3 se omiten. La CI se ejecuta en Python 3.11, 3.12 y 3.13 en Linux.
Windows nativo y el comportamiento del runtime de UNI2-IM en el juego no fueron probados por este
proyecto.

## Inicio rápido

Requisitos: Python 3.11 o superior. No se necesita ningún paquete de terceros.

```bash
# Run without installing
PYTHONPATH=src python3 -m uni2_mod_doc --version

# Or install in editable mode (provides the uni2-mod-doc command)
python3 -m pip install -e .
uni2-mod-doc --version
```

### Inspeccionar una instalación del juego (solo lectura)

Apunta la herramienta al directorio `d/` del juego, o configúralo una vez con `.env.example`. No se
escribe nada junto a los archivos del juego.

```bash
# Option A: copy .env.example to .env, edit UNI2_GAME_DIR, then source it explicitly:
#   set -a; . ./.env; set +a
uni2-mod-doc archive scan
uni2-mod-doc archive scan --json
uni2-mod-doc archive scan --indexes

# Option B: pass the d/ path explicitly (overrides UNI2_GAME_DIR)
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" --json
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" --indexes
```

En la instalación de investigación esto informa 27 índices válidos, 1.126 carpetas, 20.188 entradas,
16.092.311.770 bytes declarados, sin errores ni advertencias (84 archivos que no son índices en `d/`
se omiten, exactamente como los omite el escáner de UNI2-IM).

### Extraer una entrada a una ubicación que elijas

```bash
# Using an explicit index file (folder, file and output path)
uni2-mod-doc archive info  "/path/to/d/<index-file>" --entries
uni2-mod-doc archive extract "/path/to/d/<index-file>" "grpdat\\System" sys_combo00.pat /tmp/uni2/sys_combo00.pat

# Or resolve a virtual path across every valid index in d/
uni2-mod-doc archive extract-path "/path/to/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat

# With UNI2_GAME_DIR set (see .env.example), omit the d/ path:
uni2-mod-doc archive extract-path "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat
```

La extracción se hace en streaming, escribe en un archivo temporal `.part` y renombra al tener éxito,
se niega a sobrescribir sin `--force`, se niega a escribir sobre el archivo de origen y comprueba los
límites de la entrada antes de leer. Las rutas de salida siempre las eliges tú; la herramienta nunca
escribe en `d/`.

### Inspeccionar un archivo `.pat` y extraer sus payloads DDS de atlas

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

`pat inspect` imprime patrones, sprites, partes, almacenamiento de los atlas (directo o RLE),
finalización del RLE y problemas estructurales. `pat validate` sale con código distinto de cero si
encuentra algún problema de nivel error. `pat extract-dds` se niega a ejecutarse sobre un documento
con errores y escribe cada atlas como `atlas_<id>.dds` (o su nombre `PGNM` saneado) con hashes
informados.

> Los archivos `.dds` extraídos son recursos del juego. Mantenlos fuera de este repositorio.

### Validar este repositorio

```bash
uni2-mod-doc registry list --root .
uni2-mod-doc registry validate --root .
uni2-mod-doc docs check --root .
```

`docs check` comprueba archivos y secciones obligatorios, las cuatro skills, traducciones completas
de la documentación en pt-BR y español, enlaces Markdown internos, el registro de formatos y sus
metadatos por formato, y rechaza archivos versionados con extensiones de recursos del juego o
binarios.

### Usar el servidor MCP y las Skills

El servidor se ejecuta por stdio (JSON-RPC 2.0 delimitado por saltos de línea, sin escucha de red y
solo con la biblioteca estándar) y expone 15 herramientas: archive scan/info/list/extract, PAT
inspect/validate/extract-DDS, registry list/get/validate y docs list/search/read/check. También sirve
recursos `uni2://docs/...` y `uni2://skills/...`.

```bash
# Run from the repository root; stdout carries only protocol messages
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

Ejemplo de configuración de OpenCode (`opencode.jsonc`) para el checkout del repositorio:

```jsonc
{
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": ["python3", "-m", "uni2_mod_doc", "mcp", "serve", "--root", "/path/to/Uni2-Mod_Doc"],
        "environment": { "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src" },
        "protocol": "legacy"
      }
    }
  }
}
```

El [`opencode.json`](opencode.json) del repositorio registra [`skills/`](skills) para OpenCode; otros
clientes pueden apuntar a los mismos archivos `skills/<id>/SKILL.md`. Véase
[docs/es/mcp/README.md](docs/es/mcp/README.md) para esquemas de herramientas, límites, detalles del
protocolo y ejemplos de cliente, y [docs/es/skills/README.md](docs/es/skills/README.md) para las
skills y las reglas de autoría. Las herramientas de extracción siguen escribiendo solo en rutas
explícitas indicadas por quien las llama; mantén los recursos extraídos fuera del repositorio.

## Mapa del repositorio

```text
README.md, README.pt-BR.md, README.es.md   entry points (English, pt-BR, Spanish)
CONTRIBUTING/SECURITY/ROADMAP/CHANGELOG    English policy docs + .pt-BR.md and .es.md mirrors
LICENSE                                    MIT licence
pyproject.toml                             package metadata (uni2-mod-doc 0.4.0)
opencode.json                              registers ./skills for OpenCode
src/uni2_mod_doc/                          read-only toolkit + MCP server (stdlib only)
  archive.py                               d/ index parser, scanner, safe extractor
  pat.py                                   PAniDataFile structural reader, RLE decoder, DDS extractor
  registry.py                              format registry loader and validator
  checks.py                                docs, skills, translation and hygiene checks
  docs.py                                  path-safe Markdown list/search/read helpers
  mcp.py                                   stdio MCP server (JSON-RPC 2.0)
  cli.py, errors.py, issues.py             command line, exceptions, Issue model
skills/                                    four Agent Skills (SKILL.md + pt-BR/es reference copies)
schemas/resource-formats/                  registry.json + per-format metadata
tests/                                     synthetic unit tests + opt-in game tests
examples/                                  runnable read-only walkthrough
.env.example                               optional UNI2_GAME_DIR template (.env is ignored)
docs/                                      English knowledge base (start at docs/README.md)
  pt-BR/, es/                              complete Brazilian Portuguese and Spanish mirrors
.github/workflows/ci.yml                   tests, checks and MCP smoke test
```

## Documentación

Empieza en [docs/es/README.md](docs/es/README.md) (español),
[docs/pt-BR/README.md](docs/pt-BR/README.md) (portugués de Brasil) o
[docs/README.md](docs/README.md) (inglés). Cada página enumerada abajo tiene espejo en ambos árboles
localizados. Destacados:

- **Introducción:** [visión del proyecto](docs/es/introduction/project-vision.md) ·
  [arquitectura](docs/es/introduction/project-architecture.md)
- **Investigación:** [metodología](docs/es/research/research-methodology.md) ·
  [estado](docs/es/research/research-status.md) · [fuentes](docs/es/research/sources.md) ·
  [registro de evidencia](docs/es/research/evidence-log.md) ·
  [discrepancias documentación × fuente](docs/es/research/doc-source-discrepancies.md) ·
  [preguntas abiertas](docs/es/research/open-questions.md)
- **Integración con UNI2-IM:** [visión general](docs/es/improvement-mod/overview.md) ·
  [file mods](docs/es/improvement-mod/file-mods.md) · [add-ons](docs/es/improvement-mod/addons.md) ·
  [API Lua](docs/es/improvement-mod/lua-api.md) · [API nativa](docs/es/improvement-mod/native-api.md) ·
  [módulos](docs/es/improvement-mod/modules.md) · [paquetes de assets](docs/es/improvement-mod/asset-packs.md) ·
  [distribución y actualizaciones](docs/es/improvement-mod/distribution-and-updates.md)
- **Formatos:** [índice](docs/es/formats/README.md) · [índice de archivo](docs/es/formats/data-archive-index.md) ·
  [PAniDataFile](docs/es/formats/panidatafile-pat.md) · [DDS](docs/es/formats/dds.md) ·
  [`.ha6`](docs/es/formats/ha6.md) · [`.pal`](docs/es/formats/pal.md) ·
  [contenedor de modelos de escenario](docs/es/formats/fbxex-stage-model.md)
- **Estructura del juego y extracción:** [estructura del juego](docs/es/game-structure/README.md) ·
  [extracción](docs/es/extraction/README.md)
- **Dominios:** [sprites](docs/es/sprites/README.md) · [paletas](docs/es/palettes/README.md) ·
  [animación](docs/es/animation/README.md) · [audio](docs/es/audio/README.md) ·
  [personajes](docs/es/characters/README.md) · [escenarios](docs/es/stages/README.md)
- **Reconstrucción:** [visión general](docs/es/reconstruction/README.md) ·
  [matriz de preparación](docs/es/reconstruction/readiness-matrix.md)
- **MCP y Skills:** [servidor MCP](docs/es/mcp/README.md) · [Skills](docs/es/skills/README.md)
- **Ecosistema:** [desarrollo de add-ons](docs/es/addon-development/README.md) ·
  [solución de problemas](docs/es/troubleshooting/README.md) · [glosario](docs/es/glossary/README.md)

## Modelo de evidencia

Cada afirmación de este repositorio usa una de cinco etiquetas:

| Etiqueta | Significado |
|---|---|
| **CONFIRMED** | Verificado directamente contra archivos del juego instalado y/o código fuente primario, con evidencia reproducible registrada en el repositorio. |
| **STRONGLY SUPPORTED** | Respaldado por múltiples observaciones independientes o fuentes primarias, pero no verificado exhaustivamente en todas las variantes. |
| **EXPERIMENTAL** | Observado en casos limitados o inferido de evidencia parcial; las herramientas deben etiquetar los resultados como experimentales. |
| **UNKNOWN** | Se sabe que existe (por ejemplo por la extensión del archivo), pero el diseño o la semántica no están verificados por este proyecto. |
| **UNSUPPORTED** | Afirmado en otro lugar, pero sin respaldo de evidencia disponible para este proyecto; no implementado. |

Las fuentes siempre se separan: **juego** (archivos instalados), **UNI2-IM** (código fuente o su
propia documentación), **comunidad** (herramientas y wikis de terceros) y **experimentos de este
proyecto**. Véase [docs/es/research/research-methodology.md](docs/es/research/research-methodology.md).

## Seguridad, assets y licencias

- **Solo lectura por defecto.** Las herramientas leen archivos del juego y escriben solo en las rutas
  de salida que indicas explícitamente. Los recursos del juego nunca se modifican. El servidor MCP es
  local por stdio, sin autenticación ni sandbox; ejecútalo como ejecutarías la CLI. Las skills son
  instrucciones, no permisos.
- **Sin assets del juego en este repositorio.** Las pruebas usan fixtures sintéticas construidas a
  partir de los diseños documentados. `docs check` falla si se versionan archivos con extensiones de
  asset o binario.
- **Licencia:** [MIT](LICENSE) para este repositorio. UNI2-IM es GPL-3.0 y se referencia, no se
  copia. Las herramientas de la comunidad se citan solo como pistas; su código y licencias no se
  importaron.
- **Seguridad:** véase [SECURITY.es.md](SECURITY.es.md) ([pt-BR](SECURITY.pt-BR.md) ·
  [es](SECURITY.es.md)). Informa en privado de rutas de extracción inseguras o evasiones de
  validación.
- **Contribución:** véase [CONTRIBUTING.es.md](CONTRIBUTING.es.md) ([pt-BR](CONTRIBUTING.pt-BR.md) ·
  [es](CONTRIBUTING.es.md)). Se exigen evidencia, etiquetas de confianza y comandos reproducibles
  para cada afirmación técnica.
