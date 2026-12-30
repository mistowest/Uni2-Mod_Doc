# Servidor MCP

**Estado (desde 0.2.0; Python de Windows bajo Wine verificado en 0.3.0; respaldo `UNI2_GAME_DIR` en 0.4.0):**
`uni2-mod-doc mcp serve` ejecuta un servidor local de Model Context Protocol, solo biblioteca estándar,
sobre stdio. Expone únicamente capacidades que ya existen en el kit de solo lectura: escaneo, listado y
extracción de archivos, inspección/validación de PAT y extracción de DDS, inspección/validación de
registro y herramientas de documentación del repositorio.

**No** añade conocimiento nuevo de formato ni ninguna capacidad de escritura/reconstrucción. Aplican
las mismas limitaciones que en la CLI; véase
[preparación de reconstrucción](../reconstruction/readiness-matrix.md).

## Ejecución

Desde la raíz del repositorio:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

Tras `pip install -e .`, use `uni2-mod-doc mcp serve --root /path/to/Uni2-Mod_Doc`. Use `--root` para
apuntar las herramientas de documentación y registro a un checkout de este repositorio. Las herramientas
de archivo y PAT toman rutas explícitas de archivo/directorio en sus argumentos, así que funcionan
incluso cuando `--root` apunta a otro lugar.

`archive_scan` y `archive_extract_path` aceptan un `d_dir` omitido y recurren al `UNI2_GAME_DIR` del
proceso del servidor (documentado en `.env.example`); un argumento `d_dir` explícito lo anula. `.env`
no se carga automáticamente: cárgalo en el entorno que lanza el servidor. Las demás herramientas de
archivo siguen tomando una ruta explícita de archivo de índice.

El servidor habla JSON-RPC 2.0 delimitado por saltos de línea sobre stdin/stdout (el transporte stdio de
MCP). Los diagnósticos, si los hay, van a stderr; stdout lleva solo mensajes de protocolo. No tiene
listener de red ni realiza peticiones de red. Cierre stdin (EOF) para detenerlo.

### Ejemplo en OpenCode V2

Configuración de proyecto o global (`opencode.jsonc`) usando el checkout del repositorio:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": [
          "python3",
          "-m",
          "uni2_mod_doc",
          "mcp",
          "serve",
          "--root",
          "/path/to/Uni2-Mod_Doc"
        ],
        "environment": {
          "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src"
        },
        "protocol": "legacy"
      }
    }
  }
}
```

`protocol: "legacy"` es opcional: omite la sonda más reciente `server/discover` y usa el handshake
clásico `initialize` descrito abajo. Las herramientas se exponen bajo nombres como
`uni2_mod_doc_archive_scan` (o agrupadas bajo `tools.uni2_mod_doc` en el Modo Código).

### Ejemplo genérico de cliente stdio

La mayoría de los clientes MCP aceptan una configuración de comando/args/env como:

```json
{
  "mcpServers": {
    "uni2-mod-doc": {
      "command": "python3",
      "args": ["-m", "uni2_mod_doc", "mcp", "serve", "--root", "/path/to/Uni2-Mod_Doc"],
      "env": {
        "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src"
      }
    }
  }
}
```

Si el paquete está instalado, `command` puede ser `"uni2-mod-doc"` con
`args: ["mcp", "serve", "--root", "..."]`.

## Soporte de protocolo

- **Transporte:** stdio, un objeto JSON UTF-8 por línea, sin saltos de línea embebidos. Los mensajes
  mayores de 2 MiB se rechazan con un error JSON-RPC.
- **Handshake:** solicitud clásica `initialize`, `notifications/initialized`, `ping`, luego operación
  normal. Las revisiones de protocolo soportadas son `2024-11-05`, `2025-03-26` y `2025-06-18`; un
  cliente que solicita una revisión soportada recibe esa revisión devuelta, de lo contrario el servidor
  responde `2025-06-18`.
- **Capacidades anunciadas:** `tools` (lista estática) y `resources` (lista estática, sin
  suscripciones). No hay capacidades de `prompts`, `completions`, `logging`, `sampling` ni
  `elicitation`. El flujo más reciente `server/discover` / 2026-07-28 no está implementado.
- **Identidad del servidor:** `serverInfo.name` es `uni2-mod-doc`; `serverInfo.version` coincide con la
  versión del paquete.
- **Errores:** los métodos desconocidos devuelven JSON-RPC `-32601`; las solicitudes malformadas
  `-32600`; los parámetros inválidos o herramientas desconocidas `-32602`; los fallos de análisis
  `-32700`; las URIs de recurso desconocidas `-32002`. Los fallos esperados de ejecución de herramientas
  (archivo ausente, sobrescritura rechazada, PAT inválido para extracción) devuelven un resultado normal
  con `isError: true` y un mensaje de texto. Las herramientas de validación como `pat_validate` devuelven
  sus hallazgos en el payload JSON en lugar de un error de protocolo.
- **Salida de herramientas:** cada resultado exitoso tiene un elemento de contenido `text` que contiene
  JSON con formato. Las respuestas son deterministas para las mismas entradas y archivos.

### Prueba rápida manual

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"shell","version":"0"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' |
  PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

## Herramientas

Se exponen quince herramientas. Trece son de solo lectura; las dos herramientas de extracción escriben
archivos solo en rutas explícitas proporcionadas por el llamador. Las anotaciones marcan las
herramientas de solo lectura con `readOnlyHint: true`; las herramientas de extracción anuncian
`readOnlyHint: false` y `destructiveHint: true` porque `force` puede reemplazar una salida existente.

| Herramienta | Acceso | Qué hace | Límites / notas |
|---|---|---|---|
| `archive_scan` | solo lectura | Escanea y valida cada índice de un directorio `d/` del juego; resúmenes opcionales por índice. | `d_dir` usa `UNI2_GAME_DIR` por defecto; por defecto omite el detalle por índice. Devuelve `ok`, recuentos, tamaños de entrada, errores, advertencias. |
| `archive_index_info` | solo lectura | Inspecciona un archivo de índice, su archivo referenciado y los límites de entrada. | Resumen más `valid` e `issues`. |
| `archive_list_folders` | solo lectura | Lista carpetas de un índice con recuentos declarados y campos desconocidos. | `limit` 1–1000 (predeterminado 200), `offset` ≥ 0. |
| `archive_list_entries` | solo lectura | Lista entradas de un índice, opcionalmente filtradas por carpeta exacta (sin distinguir mayúsculas/minúsculas). | `limit` 1–1000 (predeterminado 200), `offset` ≥ 0; devuelve `total` y `truncated`. |
| `archive_extract_path` | escribe archivo de salida | Extrae una entrada por ruta virtual de `d/` a un archivo de salida explícito. | `d_dir` usa `UNI2_GAME_DIR` por defecto; rechaza salida existente salvo `force=true`; rechaza sobrescribir el archivo de origen; devuelve SHA-256. |
| `pat_inspect` | solo lectura | Resumen estructural de PAT: recuentos, atlas, finalización de RLE, metadatos DDS, problemas. | `include_details=false` por defecto; los detalles están acotados por `max_items` 1–500 (predeterminado 50) con totales/flags de truncamiento. |
| `pat_validate` | solo lectura | Valida estructura de PAT, finalización de RLE y cabeceras DDS. | Devuelve `ok`, recuentos, problemas; los errores son datos del payload. |
| `pat_extract_dds` | escribe archivos de salida | Valida un PAT y escribe payloads DDS de atlas en `output_dir` con nombres saneados. | Rechaza PAT con errores y archivos `.dds` existentes salvo `force=true`. |
| `registry_list` | solo lectura | Lista formatos registrados con confianza, herramientas, spec y resumen. | Usa `--root` del servidor. |
| `registry_get` | solo lectura | Devuelve una entrada de registro y metadatos completos (evidencia, límites, flags). | `id` de `registry_list`. |
| `registry_validate` | solo lectura | Valida consistencia/contratos de registro y metadatos. | Devuelve `ok` y problemas. |
| `docs_list` | solo lectura | Lista archivos Markdown visibles con tamaños en bytes. | `path_prefix` relativo opcional; rutas ocultas/build/salida excluidas. |
| `docs_search` | solo lectura | Búsqueda de líneas sin distinguir mayúsculas/minúsculas; todos los términos deben aparecer en la misma línea. | `query` 1–200 caracteres; `limit` 1–50 (predeterminado 10); devuelve `total`/`truncated`. |
| `docs_read` | solo lectura | Lee un archivo Markdown del repositorio por ruta relativa. | `max_bytes` 256–262144 (predeterminado 131072); rechaza rutas no `.md`, ocultas, excluidas o que escapan. |
| `docs_check` | solo lectura | Ejecuta comprobaciones de archivos/secciones obligatorios, skills, enlaces, registro e higiene de assets. | Devuelve `ok` y problemas. |

Los esquemas de entrada de las herramientas usan `additionalProperties: false`; los argumentos
desconocidos o con tipo incorrecto se rechazan con JSON-RPC `-32602`. Todos los argumentos de ruta
aceptan rutas absolutas o relativas según las interprete el proceso del servidor; el llamador es
responsable de los permisos. Las herramientas de extracción nunca modifican la instalación del juego y
nunca borran archivos no relacionados.

## Recursos

El servidor expone recursos Markdown de solo lectura para clientes que soportan recursos MCP:

| Prefijo de URI | Contenido |
|---|---|
| `uni2://docs/...` | Archivos bajo `docs/` en la raíz de repositorio configurada, incluidos los espejos `pt-BR/` y `es/`. |
| `uni2://skills/...` | Archivos bajo `skills/` en la raíz de repositorio configurada, incluidas las copias de referencia localizadas. |

Ejemplos: `uni2://docs/README.md`, `uni2://docs/pt-BR/README.md`,
`uni2://docs/es/formats/panidatafile-pat.md`,
`uni2://skills/uni2-pat-inspection/SKILL.md`.

`resources/list` devuelve URI, nombre relativo al repositorio, tipo MIME `text/markdown` y tamaño en
bytes de cada archivo. `resources/read` devuelve un elemento de contenido `text` (hasta 262.144 bytes) y
rechaza rutas fuera de esos directorios, archivos no Markdown y archivos ausentes con `-32002`.
`resources/templates/list` devuelve una lista vacía; no hay suscripciones de recursos. Las skills también
están disponibles como archivos locales de skill normales (véase [Skills](../skills/README.md)); el
servidor MCP no reclama la extensión `io.modelcontextprotocol/skills`.

## Seguridad y limitaciones

- **Solo confianza local.** No hay autenticación, autorización ni aislamiento multiusuario. Cualquier
  proceso local que pueda lanzar el servidor puede llamar a sus herramientas con los derechos de la
  cuenta que lo ejecuta. Trátalo como una CLI local.
- **No es una sandbox.** Las lecturas/escrituras de archivo usan permisos normales del SO y las
  comprobaciones de ruta del kit. Nunca apuntes la extracción al directorio del juego o del repositorio;
  usa un directorio temporal.
- **Los assets quedan fuera del repositorio.** Los archivos `.pat`/`.dds` extraídos son datos del juego
  protegidos por derechos de autor. `docs check` y la política del repositorio rechazan extensiones de
  assets.
- **Sin reconstrucción.** Ninguna herramienta escribe archivos o archivos PAT, codifica RLE, decodifica
  píxeles, modifica el juego o UNI2-IM, ejecuta add-ons ni accede a la red.
- **Probado en Wine (0.3.0), no en Windows nativo ni en el juego.** La suite de 0.3.0, la CLI y este
  servidor MCP stdio pasaron con Python 3.13.5 de Windows vía Wine 10 (E-008), incluido un
  `archive_scan` con el juego real; las adiciones PAT/MCP/respaldo de entorno de 0.4.0 se verificaron
  en Linux (E-021).
  Windows nativo, clientes MCP con GUI y el comportamiento del runtime/add-ons de UNI2-IM en el juego no
  se probaron aquí.
- **Las herramientas de documentación/registro necesitan `--root`.** Si el paquete está instalado fuera
  de un checkout del repositorio, apunta `--root` a un checkout que contenga `docs/` y
  `schemas/resource-formats/`.

## Pruebas

`tests/test_mcp.py` inicia el servidor real sobre stdio como subproceso y verifica el handshake
`initialize`, `ping`, listados de herramientas/recursos, errores de protocolo y argumento, lectura de
recursos y rechazo de recorrido, respaldo de `UNI2_GAME_DIR` (y su error de variable ausente), y
llamadas de extremo a extremo de cada clase de herramienta contra fixtures sintéticos de archivo/PAT y
este repositorio. No se requiere ningún SDK MCP de terceros; la matriz de CI ejecuta las pruebas en
Python 3.11, 3.12 y 3.13 en Linux. Las mismas pruebas, más una prueba rápida de MCP que inicia
`mcp serve` y escanea el `d/` real, también se ejecutaron con Python 3.13.5 de Windows bajo Wine 10
(E-008).

## Véase también

- [Guía de skills](../skills/README.md)
- [Guía de extracción](../extraction/README.md)
- [Solución de problemas](../troubleshooting/README.md)
- [Arquitectura del proyecto](../introduction/project-architecture.md)
- [Política de seguridad](../../../SECURITY.es.md)
