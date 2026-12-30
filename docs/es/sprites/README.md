# Sprites y partes

Los sprites en UNI2 se almacenan dentro de archivos `PAniDataFile` (`.pat`). Un archivo `.pat`
guarda **patrones** nombrados (listas de sprites), **partes** (rectángulos que referencian un
atlas) y **atlas** (payloads de textura que decodifican a DDS).

**Confianza:** CONFIRMED (subconjunto estructural) para el recorrido de etiquetas y las posiciones
de campos, verificado en profundidad en tres archivos `.pat` reales, estructuralmente en **las 591**
entradas `.pat` instaladas con 0 problemas (E-004, E-011), y contrastado con
`src/Screens/PatReader.cpp` en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` de UNI2-IM.
**UNKNOWN** para la semántica de campos, renderizado, decodificación de píxeles, frecuencia de
etiquetas desconocidas, resolución compartida de atlas y reconstrucción.

- Referencia de formato: [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)
- Salida de textura: [formats/dds.md](../formats/dds.md)
- Evidencia: [evidence-log.md](../research/evidence-log.md) E-004, E-005, E-011

## El modelo hasta donde se verificó

```text
PAniDataFile
  patterns[]          P_ST + optional PANA (name), sprite list ending at P_ED
    sprites[]         PRST (id), PRID (part), PRXY (x,y), PRZM (zoom),
                      PRCL (tint), PRPR (priority), PRAL (blend), PRA3 (angles), PRAS
  parts[id]           PPST + PPNA (name), PPUV (uv), PPCC (pivot), PPSS (size),
                      PPTP (atlas id), PPTE (reference size), ..., PPED
  atlases[]           PGST + PGNM (name), PGT2 (dimensions, format, DDS or RLE),
                      PGTE (reference size), PGED
```

### Partes

- Los IDs de parte son enteros de 32 bits de la cabecera `PPST`. Una parte posterior con el mismo
  ID reemplaza a la anterior (nuestro parser avisa `duplicate_part_id`).
- `PPTP` da el ID del atlas; `PPUV` da `u, v, w, h`; `PPCC` da el pivote `x, y`; `PPSS` da
  `width, height`; `PPNA` da el nombre. `PPTE` (dos u16 en +4) se expone como `reference_size`;
  `PGTE` es la contraparte del atlas; los significados en runtime son **UNKNOWN**.
- En los tres archivos verificados en profundidad: 198, 219 y 37 partes; 0, 3 y 1 nombres de parte
  vacíos.
- En los 591 archivos: 93.938 partes, todas con `PPTE` (dimensiones de 32 a 2.048, ningún valor
  cero); `PPSS.width == (PPUV.w * PPTE.width) // 256` y el equivalente para la altura se cumplen
  para 93.915/93.938 partes (99,976%); 23 partes atípicas en 8 grupos deduplicados (solo IDs en
  E-011).
- Las partes pueden referenciar IDs de atlas que no tienen bloque `PGST` en el mismo archivo: 9,
  12 y 8 partes en los tres archivos verificados en profundidad; en todos los archivos, 64.891/88.082
  referencias `PPTP` no nulas (73,67%) apuntan a un ID de atlas no embebido en el mismo archivo
  (543 archivos afectados; 44 archivos resuelven internamente todas las referencias; 121 IDs
  ausentes distintos y 20 IDs presentes observados). El motivo es **UNKNOWN** (Q-03).

### Sprites

- Cada `PRST` inicia un sprite y fija su `id`. Las etiquetas posteriores hasta el siguiente `PRST`
  o `P_ED` se aplican al sprite actual.
- Campos expuestos por el lector: `id`, `part`, `x`, `y`, `zoom_x`, `zoom_y`, `tint`, `priority`,
  `blend`, `pitch`, `yaw`, `turns`, `pras`.
- Valores por defecto cuando faltan etiquetas: `part = -1`, `zoom = 1.0`, `tint = 0xFFFFFFFF`.
- En los tres archivos verificados en profundidad, cada sprite referenciaba un ID de parte
  existente; los totales de sprites fueron 2.082, 5.391 y 639 en 795, 322 y 23 patrones. En los 591
  archivos: 78.422 patrones, 675.695 sprites, 0 referencias sprite→parte ausentes, 25 archivos con
  nombres de patrón duplicados (150 ocurrencias extra) y 12 patrones `P_ST` sin nombre/sin `PANA` en
  3 archivos (el parser continúa estructuralmente con `has_pana=false`; `PatReader` se detiene
  allí). `PRAS` aparece 1.772 veces en 4 archivos.

### Atlas y texturas

- El almacenamiento del atlas es **directo** cuando `packed == surface + 128`; en caso contrario,
  el atlas es un flujo RLE (longitud del flujo en `PGT2+36`, longitud plana en `PGT2+40`, datos en
  `PGT2+44`).
- En los tres archivos verificados en profundidad, cuatro atlas RLE decodificaron exactamente a su
  longitud plana declarada y consumieron todo el flujo declarado. En los 591 archivos: 911 atlas,
  911 cabeceras `DDS ` válidas, 480 directos + 431 RLE, 431/431 RLE completos; formatos numérico 21
  (583), `DXT5` (318), `DXT1` (10).
- Los payloads extraídos son DDS (cabecera de 128 bytes + superficie). Véase
  [formats/dds.md](../formats/dds.md); las entradas DDS sueltas se sondearon por separado (2.809
  archivos; E-016).

## Qué no está verificado

- Qué significan en runtime las coordenadas, zoom, tinte, mezcla, prioridad, pivote, UV, ángulo y
  valores de `PRAS` (Q-02).
- Cómo el motor resuelve IDs de atlas que no están definidos en el mismo archivo (Q-03).
- Las etiquetas desconocidas omitidas por resincronización en los 591 archivos `.pat` (Q-01).
- Decodificación de píxeles de superficies DDS, transparencia, espacios de color y orden de
  renderizado.
- Si el juego acepta un `.pat` o atlas modificado (Q-04).

## Trabajar con sprites

```bash
# Structural summary of one .pat (no files written)
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat

# Dump full structural JSON for analysis
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat --json > /tmp/uni2/sys_combo00.json

# Extract atlas textures to a temp directory (game assets; never commit)
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

El kit de herramientas es de **solo lectura** para archivos `.pat`: no hay editor de sprites,
repaquetador de atlas, codificador RLE ni escritor DDS. Véase
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Fuentes

- `src/Screens/PatReader.cpp:73-137,139-211,213-350,352-409,436-478`
- `docs/research/evidence-log.md` E-004, E-005, E-011, E-016
- `schemas/resource-formats/panidatafile-pat.json`, `pat-rle-atlas.json`, `dds.json`
