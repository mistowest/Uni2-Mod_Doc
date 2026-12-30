# Glosario

Términos usados a lo largo de la documentación. Cada entrada enlaza a la página con la evidencia.
Las etiquetas de confianza siguen [research-methodology.md](../research/research-methodology.md).

## Términos de evidencia y proyecto

| Término | Significado |
|---|---|
| **CONFIRMED** | Verificado directamente contra archivos del juego instalado y/o código fuente primario, con evidencia reproducible en [evidence-log.md](../research/evidence-log.md). |
| **STRONGLY SUPPORTED** | Respaldado por múltiples observaciones independientes o fuentes primarias, pero no verificado exhaustivamente en todas las variantes. |
| **EXPERIMENTAL** | Observado en casos limitados o inferido de evidencia parcial; las herramientas deben etiquetar los resultados como experimentales. |
| **UNKNOWN** | Se sabe que existe (por ejemplo, por la extensión), pero el diseño o la semántica no están verificados aquí. |
| **UNSUPPORTED** | Afirmado en otro lugar pero sin respaldo en la evidencia disponible; no implementado. |
| **E-XXX** | Una entrada de experimento en [evidence-log.md](../research/evidence-log.md). |
| **D-XX** | Una discrepancia documentación-versus-fuente en [doc-source-discrepancies.md](../research/doc-source-discrepancies.md). |
| **Q-XX** | Una pregunta abierta de investigación en [open-questions.md](../research/open-questions.md). |
| **Extracción** | Copiar bytes de un archivo o decodificar un payload a un archivo. No dice nada sobre si el juego acepta una versión reconstruida. |
| **Reconstrucción** | Producir un archivo que el juego acepta en lugar de un recurso original. Bloqueada; véase [readiness-matrix.md](../reconstruction/readiness-matrix.md). |
| **MCP** | Model Context Protocol; aquí, un servidor JSON-RPC 2.0 stdio local (`uni2-mod-doc mcp serve`) que expone las funciones verificadas del kit como herramientas y recursos de solo lectura. Véase [docs/mcp/README.md](../mcp/README.md). |
| **Herramienta MCP** | Una de las 15 operaciones invocables (`archive_*`, `pat_*`, `registry_*`, `docs_*`). Trece son de solo lectura; `archive_extract_path` y `pat_extract_dds` escriben solo en rutas de salida explícitas. |
| **Recurso MCP** | Un documento Markdown de solo lectura direccionado por URI: `uni2://docs/<path>` o `uni2://skills/<path>`. |
| **Stdio JSON-RPC** | Mensajes JSON-RPC 2.0 delimitados por líneas sobre stdin/stdout; stdout lleva solo datos del protocolo y los diagnósticos van a stderr. |
| **Agent Skill** | Un directorio `skills/<id>/SKILL.md` con frontmatter `name`/`description` e instrucciones de flujo de trabajo cargadas bajo demanda por un agente. Instrucciones, no permisos ni código ejecutable. Cada skill también tiene copias de referencia traducidas `SKILL.pt-BR.md` y `SKILL.es.md` junto al `SKILL.md` canónico. Véase [docs/skills/README.md](../skills/README.md). |
| **`opencode.json`** | Configuración de OpenCode en el repositorio; su array `skills` registra `./skills` para el descubrimiento de skills. |
| **Espejos localizados** | Traducciones completas de cada página en inglés de `docs/`, almacenadas en `docs/pt-BR/` (portugués de Brasil) y `docs/es/` (español), además de documentos de política localizados en la raíz y copias de referencia de las skills. Comprobados por `docs check`; el inglés es autoritativo. |
| **`UNI2_GAME_DIR` / `.env.example`** | Variable de entorno opcional que apunta al directorio `d/` del juego, documentada en `.env.example`, con `.env` ignorado. Se usa cuando `d_dir` se omite en `archive scan`, `archive extract-path`, el script de ejemplo y las herramientas MCP correspondientes. `.env` nunca se carga automáticamente. |
| **Verificación en Wine (E-008)** | La suite de pruebas del kit/CLI/MCP y las comprobaciones del juego real ejecutadas con Windows Python 3.13.5 bajo Wine 10. No representa Windows nativo ni pruebas de runtime de UNI2-IM en el juego. |

## Recursos y formatos del juego

| Término | Significado |
|---|---|
| **Directorio `d/`** | La carpeta de datos del juego que contiene 27 archivos de índice y 27 archivos referenciados (más 84 archivos no índice en la instalación de investigación). Véase [game-structure/README.md](../game-structure/README.md). |
| **Índice de archivo** | Archivo pequeño en `d/` que describe carpetas y entradas dentro de un archivo: cabecera de 64 bytes, registros de carpeta de 128 bytes, registros de entrada de 80 o 64 bytes. Véase [data-archive-index.md](../formats/data-archive-index.md). |
| **Ruta virtual** | Una ruta de archivo del juego como `grpdat\System\sys_combo00.pat`, formada por carpeta + nombre de entrada. UNI2-IM también la usa para sobrescrituras de file-mod. |
| **`PAniDataFile` (`.pat`)** | Contenedor de sprites/pantallas basado en etiquetas con patrones, partes y atlas. El parser de 0.4.0 expone estructuralmente `PANA`, `PRAS` y tamaños de referencia `PPTE`/`PGTE` opcionales; significados en runtime **UNKNOWN**. Véase [panidatafile-pat.md](../formats/panidatafile-pat.md). |
| **Patrón** | Lista nombrada de sprites en un `.pat` (`P_ST` + `PANA`), terminada por `P_ED`. |
| **Sprite** | Entrada de un patrón (`PRST`), con referencia de parte, posición, zoom, tinte, prioridad, mezcla y etiquetas de ángulo. |
| **Parte** | Rectángulo en un `.pat` (`PPST`) con nombre, UV, pivote, tamaño e ID de atlas; terminado por `PPED`. |
| **Atlas** | Bloque de textura en un `.pat` (`PGST`) con nombre (`PGNM`) y payload (`PGT2`); terminado por `PGED`. |
| **Flujo RLE** | Compresión de atlas PAT: byte distinto de cero = literal; `0x00 value count` = repetición de `value`. Véase [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads). |
| **Atlas directo** | Atlas almacenado como payload DDS crudo; detectado cuando `packed == surface + 128`. |
| **DDS** | Contenedor de textura: cabecera `DDS ` de 128 bytes más superficie. Atlas PAT: 911/911 cabeceras válidas (numérico 21, `DXT5`, `DXT1`); `.dds` sueltos (2,809) encuestados estructuralmente; semántica de `NVT3`/dword 72 **UNKNOWN**. Véase [dds.md](../formats/dds.md). |
| **DXT1 / DXT3 / DXT5** | Formatos de textura con compresión en bloques (8 o 16 bytes por bloque 4×4). Los atlas PAT incluyen DXT5 (318) y DXT1 (10); los `.dds` sueltos incluyen DXT1/DXT5/DXT3; los `.dds` de escenario (735) incluyen los tres. Sin decodificación de píxeles. |
| **`.ha6`** | 143 entradas de archivo que comparten un prefijo de 49 bytes y apariciones de etiquetas brutas; gramática/semántica completas **UNKNOWN**. Véase [ha6.md](../formats/ha6.md). |
| **`.pal`** | 114 entradas de archivo, cada una de 133,136 B con cabecera fija y 130 bloques; el RGB del bloque 0 coincide con el PLTE de los PNG de BasePals (solo correlación). Formato/semántica **UNKNOWN**; distinta de los PNG de `BasePals` y del formato `.pal` propio de UNI2-IM. Véase [pal.md](../formats/pal.md). |
| **`fbxex` / `bg.fbx.bin`** | Contenedor de modelos de escenario en 29 directorios de escenario; comparado estructuralmente con `bg.fbx.json` en una encuesta externa; conversión/runtime/reconstrucción **UNKNOWN**, sin parser en el kit. Véase [fbxex-stage-model.md](../formats/fbxex-stage-model.md). |
| **Entradas `.fbx`** | Siete entradas de escenario en formato FBX ASCII (`; FBX 6.0`/`7.0`), no Kaydara binario. |
| **`.img`** | 84 entradas de archivo con cabecera de cinco i32 LE `(0,7,2,dword3,dword4)` y payload `20+dword3*dword4*4`; semántica en runtime **UNKNOWN**. |
| **`BasePals`** | Carpeta de assets de UNI2-IM con PNG llamados `chrNNN[_pS][_vR].png` para personaje/conjunto/revisión. Véase [asset-packs.md](../improvement-mod/asset-packs.md). |
| **`stage-icons.pack`** | Paquete de tarjetas de escenario con magic `SICN`, versión 1, stamp/recuento en la cabecera y directorio de tarjetas. |
| **`PATCHPACK`** | Tipo de asset embebido/`.pack` usado por el cargador `Patches` de UNI2-IM; formato interno no auditado. |

## Términos de UNI2-IM

| Término | Significado |
|---|---|
| **UNI2-IM** | UNI2-Improvement-Mod, un mod de Windows GPL-3.0 cargado como `dinput8.dll`, fijado aquí al commit v1.1.4 `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. Véase [overview.md](../improvement-mod/overview.md). |
| **`dinput8.dll`** | Proxy DLL central de UNI2-IM cargado por el juego; contiene hooks, overlay, módulos y host de add-ons. |
| **`UNI2ModLoader.exe`** | Loader/gestor autónomo para add-ons, File Mods, módulos, catálogo e inicio del juego. |
| **`UNI2IMUpdater.exe`** | Actualizador autónomo que verifica un ZIP de release contra `manifest.json`, prepara/reemplaza ejecutables y puede hacer rollback. |
| **File Mod** | Un archivo que sobrescribe una ruta virtual del juego mediante `UNI2-IM\Mods`, paquetes (`UNI2-IM\Packs`, `<game>\mods`) o capas generadas. Véase [file-mods.md](../improvement-mod/file-mods.md). |
| **Mod Pack** | Carpeta o ZIP de archivos de sobrescritura, opcionalmente con `mod.ini` (sección `[mod]`: id, name, requires, conflicts, above, below, …). |
| **Add-on** | Carpeta bajo `UNI2-IM\Addons\` con `addon.ini`; puede contener Lua, DLL nativa, solicitudes de módulos y/o carpetas de assets. Véase [addons.md](../improvement-mod/addons.md). |
| **`addon.ini`** | Manifiesto de add-on con claves `[Addon]` (`Id`, `Name`, `Entry`, `Native`, `Modules`, `Assets`, …). |
| **Módulo** | Uno de los 14 toggles de features en `FeatureCatalog.cpp` (por ejemplo `Stages`, `Training`, `ModPacks`). Véase [modules.md](../improvement-mod/modules.md). |
| **Freeze** | Punto de inicio en que el estado activado/desactivado de los módulos (menos la supresión del modo streamer) se congela para el proceso; `IsLoaded` devuelve la instantánea. |
| **Activación transitoria** | `Features::EnableTransient` en memoria llamado para tokens de módulo de add-on antes del freeze; nunca escribe `Modules.ini`. |
| **Modo streamer** | Ajuste que suprime 8 de los 14 módulos en el freeze (`Music`, `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`). |
| **`uni2`** | Tabla global de Lua 5.4 que expone la API de add-ons (funciones raíz y subtablas). Véase [lua-api.md](../improvement-mod/lua-api.md). |
| **API nativa de add-on v7** | ABI C en `src/Addons/AddonApi.h`: `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit`/`UNI2_AddonShutdown`, struct de host de 66 campos. Véase [native-api.md](../improvement-mod/native-api.md). |
| **`Uni2AddonHost`** | Struct de callbacks del host pasado al init de add-ons nativos; versión de API 7 en el commit fijado. |
| **`repo.txt`** | Lista opcional de repositorios/enlaces directos de add-ons para comprobaciones de actualización en el juego y sincronización del loader. |
| **`addons/catalog.json`** | Entrada de empaquetado upstream leída solo por `tools/package_addons.ps1`; no es el catálogo de la tienda en vivo (D-07). |
| **`addons-manifest.json`** | Esquema de catálogo de assets de release oficial v2 emitido por `package_addons.ps1` y leído por el loader/tienda/actualizador en el juego. |
| **`addon-manifest.json`** | Manifiesto de release de GitHub por add-on (fallback `manifest.json`) que describe el asset de release y el SHA-256. |
| **`manifest.json` central** | Manifiesto de release de esquema v1 leído por `UNI2IMUpdater.exe` para verificar el SHA-256 del ZIP central. |
| **Paquete de assets oficial** | `UNI2-IM-Assets-<version>.zip` que contiene `BasePals`, `Patches`, `StageIcons` y ejemplos de shaders. |
| **Assets preparados (staged)** | Assets de actualización central dejados en `UNI2-IM\Updater\stage\UNI2-IM\Assets`; se instalan en el siguiente inicio solo si la DLL preparada coincide con el tamaño y la última escritura de la DLL instalada. |
| **`.addon-source.json`** | Metadatos de add-on instalado (`url`, `tag`, `version`, `sha256`, `source`, `id`) usados por la tienda/actualizador. |
| **URL de GitHub confiable** | URL HTTPS en `github.com`/`api.github.com` o un host `*.githubusercontent.com` (allowlist más estricta para assets de release), sin userinfo `@`. |
