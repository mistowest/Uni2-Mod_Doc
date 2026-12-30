---
name: uni2-archive-research
description: Inspeccionar índices de archivo d/ de UNDER NIGHT IN-BIRTH II Sys:Celes y extraer entradas individuales en solo lectura. Usar al localizar archivos del juego, validar índices de d/, planificar File Mods de UNI2-IM o investigar el contenido de los archivos sin modificar la instalación.
---

# Investigación de archivos de UNI2

Usa esta skill para inspeccionar un directorio `d/` de Sys:Celes y extraer una sola entrada para
investigación. Todas las operaciones son de solo lectura respecto al juego; la extracción escribe
solo en una ruta de salida explícita.

## Reglas

- Nunca edites, renombres ni elimines nada del directorio del juego. Ejecuta la extracción a un
  directorio temporal fuera del repositorio.
- Nunca envíes al repositorio archivos extraídos (`.pat`, `.dds`, `.wav`, `.ha6`, `.pal`, `.dat`,
  `.fbx`, etc.); el repositorio rechaza extensiones de recursos del juego. Registra hashes y
  recuentos en su lugar.
- Extraer no es reconstruir. No afirmes que un recurso extraído o editado puede ser cargado por el
  juego; consulta
  [la matriz de preparación de reconstrucción](../../docs/es/reconstruction/readiness-matrix.md).
- Informa de los hallazgos del índice con la ruta exacta, los recuentos y cualquier error/advertencia.
  Un índice inválido no es evidencia utilizable.

## Flujo de trabajo

1. **Localiza `d/`**. Es el directorio que contiene los índices de archivo del juego y los archivos
   referenciados, no la raíz del juego. No lo adivines: pregunta la ruta al usuario si no está clara.
   La CLI, el ejemplo y las herramientas de archivo MCP aceptan `UNI2_GAME_DIR` (véase
   `.env.example`) cuando se omite `d_dir`; una ruta explícita lo anula. El kit nunca carga `.env`
   automáticamente, así que cárgalo en el entorno del shell o del servidor MCP.
2. **Escanea los índices** con la herramienta MCP `archive_scan` (`{"include_indexes": true}`, con
   `d_dir` opcional cuando `UNI2_GAME_DIR` está definido) o la CLI:
   ```bash
   # After setting UNI2_GAME_DIR (or pass "<game>/d" as the first argument)
   PYTHONPATH=src python3 -m uni2_mod_doc archive scan --indexes
   ```
   Comprueba `indexes_found == indexes_valid`, `errors == []`, los recuentos de carpetas/entradas y
   los tamaños de registro de entrada (la instalación verificada usa registros de 80 bytes).
3. **Inspecciona un índice** con `archive_index_info`, luego lista carpetas con
   `archive_list_folders` y entradas con `archive_list_entries`. Ambas herramientas de listado están
   paginadas: `limit` tiene como valor predeterminado 200 (máx. 1000); usa `offset` para paginar. El
   filtro de carpeta es exacto y no distingue mayúsculas/minúsculas; se acepta `/`.
4. **Encuentra una ruta virtual** como `grpdat\System\sys_combo00.pat` listando la carpeta. Cuando la
   misma ruta pueda existir en varios índices, identifica el archivo de índice específico y usa la CLI
   `archive extract <index_file> <folder> <file> <output>` para una selección determinista.
   `archive_extract_path` busca índices válidos en orden de nombre de archivo y elige la primera
   coincidencia.
5. **Extrae a un directorio temporal** con `archive_extract_path` o:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc archive extract-path \
     "grpdat/System/sys_combo00.pat" "/tmp/uni2-research/sys_combo00.pat"
   ```
   Aquí se omite `d_dir` porque `UNI2_GAME_DIR` está definido; pásalo explícitamente para anularlo.
   Las salidas existentes se rechazan salvo que `force=true`; nunca fuerces sobre un archivo de
   origen. Verifica el `bytes_written` informado y el SHA-256.
6. **Deriva según el contenido**. Para archivos `.pat` usa la skill `uni2-pat-inspection`. Para otras
   extensiones, informa solo lo que esté verificado; los diseños de `.ha6`, `.pal`, `fbxex`, audio y
   replay no son analizados por este kit.

## Mapa de referencia

- [Formato del índice de archivo de datos](../../docs/es/formats/data-archive-index.md) — cabecera,
  carpeta, registros de entrada y reglas de validación.
- [Estructura del juego](../../docs/es/game-structure/README.md) — inventario observado de `d/` y
  diseño de archivos.
- [Guía de extracción](../../docs/es/extraction/README.md) — comandos CLI y MCP, comportamiento de
  seguridad e higiene de salida.
- [File Mods de UNI2-IM](../../docs/es/improvement-mod/file-mods.md) — cómo se relacionan las rutas
  virtuales y las capas de sustitución con los mods (contexto de integración, no un escritor).
- [Servidor MCP](../../docs/es/mcp/README.md) y
  [solución de problemas](../../docs/es/troubleshooting/README.md) — configuración de herramientas y
  errores comunes.
