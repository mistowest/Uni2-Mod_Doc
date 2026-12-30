# Registro e índice de formatos

El registro legible por máquina se encuentra en
[`schemas/resource-formats/registry.json`](../../../schemas/resource-formats/registry.json). Cada
formato tiene un archivo de metadatos en el mismo directorio, y cada página de especificación
siguiente es validada por `uni2-mod-doc registry validate` y `uni2-mod-doc docs check`.

Las etiquetas de confianza describen **evidencia**, no permiso para redistribuir assets. Véase
[research-methodology.md](../research/research-methodology.md) para las definiciones.

## Formatos registrados

| ID | Formato | Confianza | Leer | Validar | Extraer / decodificar | Escribir / reconstruir | Especificación |
|---|---|---|---|---|---|---|---|
| `data-archive-index` | índice de archivo de datos `d/` | **CONFIRMED** | sí | sí | extraer entradas | no | [data-archive-index.md](data-archive-index.md) |
| `panidatafile-pat` | `PAniDataFile` (`.pat`) | **CONFIRMED** (subconjunto estructural) | sí | sí | extraer atlas DDS | no | [panidatafile-pat.md](panidatafile-pat.md) |
| `pat-rle-atlas` | flujo RLE con escape cero de atlas PAT | **CONFIRMED** | sí | sí | decodificar | no | [panidatafile-pat.md](panidatafile-pat.md#atlas-payloads) |
| `dds` | contenedor de textura DDS (salida de atlas PAT) | **CONFIRMED** | cabecera | cabecera | extraer DDS | no | [dds.md](dds.md) |
| `ha6` | archivos de datos HA6 (`.ha6`) | **UNKNOWN** (solo observaciones estructurales) | no | no | no | no | [ha6.md](ha6.md) |
| `pal` | archivos de paleta (`.pal`) | **UNKNOWN** (solo observaciones estructurales) | no | no | no | no | [pal.md](pal.md) |
| `fbxex-stage-model` | contenedor de modelo de escenario (`bg.fbx.bin` / `fbxex`) | **UNKNOWN** (solo observaciones estructurales) | no | no | no | no | [fbxex-stage-model.md](fbxex-stage-model.md) |

Todos los archivos de metadatos definen `"reconstruction_implied": false`. Ningún formato tiene
herramientas de `write` o `reconstruct`.

## Archivos de metadatos

| Formato | Metadatos |
|---|---|
| `data-archive-index` | [`data-archive-index.json`](../../../schemas/resource-formats/data-archive-index.json) |
| `panidatafile-pat` | [`panidatafile-pat.json`](../../../schemas/resource-formats/panidatafile-pat.json) |
| `pat-rle-atlas` | [`pat-rle-atlas.json`](../../../schemas/resource-formats/pat-rle-atlas.json) |
| `dds` | [`dds.json`](../../../schemas/resource-formats/dds.json) |
| `ha6` | [`ha6.json`](../../../schemas/resource-formats/ha6.json) |
| `pal` | [`pal.json`](../../../schemas/resource-formats/pal.json) |
| `fbxex-stage-model` | [`fbxex-stage-model.json`](../../../schemas/resource-formats/fbxex-stage-model.json) |

## Qué significa "verificado" aquí

- Los formatos **CONFIRMED** se analizaron a partir de archivos reales del juego instalado (hashes
  y recuentos en [evidence-log.md](../research/evidence-log.md)) y se verificaron de forma cruzada
  con el código fuente de UNI2-IM cuando corresponde.
- **CONFIRMED (structural subset)** para `.pat` significa que el subconjunto de etiquetas y campos
  leídos por `PatReader.cpp` de UNI2-IM está verificado en tres archivos en profundidad (E-004) y
  estructuralmente en las 591 entradas instaladas con cero problemas (E-011). **No** es una
  gramática completa: las etiquetas desconocidas se omiten mediante resincronización, y la
  semántica de animación/render no está verificada.
- Los formatos **UNKNOWN** (`ha6`, `pal`, `fbxex-stage-model`) tienen observaciones estructurales
  registradas en sus páginas y en el registro de evidencia, pero no una gramática verificada ni
  parser/herramientas. No se afirma ningún diseño ni semántica. Otras extensiones encuestadas
  (`.wav`, `.cg`, `.img`, `.lst`, `.csv`, `.txt`, repeticiones) están documentadas en páginas de
  dominio/evidencia, pero no son formatos registrados y no tienen parsers en el kit.

La extracción nunca implica reconstrucción. Véase
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Agregar o modificar una entrada de formato

1. Agrega o actualiza el JSON de metadatos en `schemas/resource-formats/`.
2. Regístralo en `registry.json` (`id`, `name`, `metadata`, `confidence`, `tooling`, `spec`).
3. Escribe o actualiza la página de especificación en `docs/formats/` con etiquetas de confianza,
   evidencia exacta (líneas de código o entradas del registro de evidencia) y límites explícitos.
4. Define solo flags de herramientas que correspondan a código implementado y probado. Mantén
   `write` y `reconstruct` en falso salvo que un escritor haya superado evidencia de ida y vuelta y
   de aceptación en runtime.
5. Ejecuta:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .
PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .
```

`registry validate` comprueba que las entradas del registro y los metadatos coincidan en `id`,
`name`, `confidence` y `spec`, que la evidencia y los límites no estén vacíos, que
`reconstruction_implied` sea falso y que los flags de herramientas de los metadatos sean
consistentes con la lista de herramientas del registro.
