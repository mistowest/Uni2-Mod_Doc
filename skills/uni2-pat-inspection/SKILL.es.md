---
name: uni2-pat-inspection
description: Inspeccionar y validar archivos PAniDataFile (.pat) en solo lectura, resumir patrones, sprites, partes y atlas, y extraer payloads DDS embebidos a un directorio temporal. Usar para investigación de sprites/atlas; nunca para reconstruir o parchear archivos .pat.
---

# Inspección de PAT de UNI2

Usa esta skill para la inspección estructural de un archivo `.pat` (`PAniDataFile`) extraído de un
archivo `d/` de Sys:Celes o proporcionado por el usuario. El analizador refleja el recorrido de
etiquetas de `PatReader.cpp` de UNI2-IM para el subconjunto verificado, valida cabeceras DDS de atlas
y decodifica el flujo RLE sin escape del PAT para comprobar su finalización.

## Qué puede y qué no puede hacer esta skill

- **Puede:** informar del estado de la firma/marcador de fin, recuentos de patrón/sprite/parte/atlas,
  dimensiones/formato/almacenamiento de atlas, finalización del RLE, hashes DDS, problemas de
  validación y extraer payloads DDS de atlas byte a byte.
- **No puede:** decodificar píxeles, editar o escribir archivos `.pat`, recodificar RLE, reempaquetar
  archivos ni demostrar compatibilidad en runtime. No hay compilador de animación. Véase
  [la matriz de preparación](../../docs/es/reconstruction/readiness-matrix.md).

## Flujo de trabajo

1. **Obtén un archivo en una ubicación temporal** (normalmente mediante la skill
   `uni2-archive-research`). Nunca apuntes la extracción al repositorio ni al directorio del juego.
2. **Valida primero** con la herramienta MCP `pat_validate` (`{"file": "..."}`) o la CLI:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc pat validate "/tmp/uni2-research/sample.pat" --json
   ```
   Separa **errores** de **advertencias**. Los problemas de nivel de error hacen fallar la validación
   del documento y bloquean la extracción de DDS. Las advertencias incluyen `missing_end_marker`,
   `trailing_bytes_after_end`, `atlas_without_dds` y discrepancias de dimensión/tamaño de DDS.
3. **Inspecciona la estructura** con `pat_inspect`: mantén el resumen predeterminado
   (`include_details` false) para archivos grandes; con `include_details=true`, `max_items` limita
   las muestras devueltas de partes y patrones (predeterminado 50, máx. 500) y un bloque `details`
   informa de los totales y el truncamiento.
4. **Extrae atlas DDS solo cuando sea necesario**, a un directorio temporal:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc pat extract-dds \
     "/tmp/uni2-research/sample.pat" "/tmp/uni2-research/dds"
   ```
   `pat_extract_dds` rechaza documentos con errores y archivos `.dds` existentes salvo que
   `force=true`; los nombres de archivo se sanean. Los archivos DDS extraídos son recursos del juego
   protegidos por derechos de autor: mantenlos fuera del repositorio y bórralos al terminar.
5. **Interpreta con cuidado.** Se han observado y validado dos formatos de atlas (ARGB numérico
   formato 21 y DXT5), y aparecen tanto almacenamiento directo como RLE; `packed == surface + 128`
   distingue el almacenamiento directo. Las referencias de atlas ausentes en partes, las etiquetas
   desconocidas y la semántica de animación son preguntas abiertas de investigación. Informa de
   recuentos/hashes y cita los docs de formato; no infieras significado de juego solo por los nombres.

## Mapa de referencia

- [Formato PAniDataFile](../../docs/es/formats/panidatafile-pat.md) — etiquetas, payloads de atlas,
  reglas RLE, límites y preguntas abiertas.
- [Salida DDS](../../docs/es/formats/dds.md) — cabeceras observadas, validación y límites.
- [Guía de extracción](../../docs/es/extraction/README.md) — opciones CLI/MCP y reglas de rechazo.
- [Registro de evidencia](../../docs/es/research/evidence-log.md) — comprobaciones verificadas en
  archivos reales y sus hashes/recuentos exactos.
- [Servidor MCP](../../docs/es/mcp/README.md) — esquemas de herramientas y configuración de cliente.
