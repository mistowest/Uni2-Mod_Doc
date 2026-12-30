# Matriz de preparación para la reconstrucción

Esta matriz es el resumen autoritativo de lo que el kit puede hacer por formato o dominio. Separa
**leer/inspeccionar**, **validar**, **extraer** (copia de bytes), **decodificar** (convertir un flujo
codificado en su payload) y **escribir/reconstruir**. La preparación para escribir está condicionada
por los criterios de [README.md](README.md).

**Instantánea:** `uni2-mod-doc` 0.4.0, 2026-12-30. Ningún flag `write` o `reconstruct` es verdadero
en ningún archivo de metadatos del registro, `reconstruction_implied` es `false` en todas partes, y
las herramientas MCP, skills y documentación localizada no añaden ninguna superficie de
escritura/reconstrucción. Los relevamientos de solo lectura de 0.4.0 añadieron evidencia agregada y
scripts externos, no herramientas del registro.

## Formatos registrados

| Formato | Confianza | Leer | Validar | Extraer | Decodificar | Escribir / reconstruir | Aceptación en runtime | Principales bloqueos |
|---|---|---|---|---|---|---|---|---|
| Índice de archivo `d/` (`data-archive-index`) | CONFIRMED | Sí | Sí (más estricto que UNI2-IM) | Sí, entradas individuales | n/a | **No** | No probado | Significado pretendido de los dwords correlacionados de cabecera/carpeta/entrada; 210 grupos de colisión de sufijo; sin escritor de índice/archivo; expectativas desconocidas del motor; G1–G5. |
| `PAniDataFile` (`.pat`, `panidatafile-pat`) | CONFIRMED (subconjunto estructural) | Sí, subconjunto de etiquetas de `PatReader` más campos opcionales PANA/PRAS/PPTE/PGTE | Sí (comprobaciones estructurales + DDS/RLE) | Payloads DDS de atlas | Sí para atlas RLE | **No** | No probado | Q-01 frecuencia de etiquetas desconocidas; Q-02 semántica de campos; Q-03 IDs de atlas compartidos (64,891/88,082 referencias); 8 grupos atípicos de `PPSS` deduplicados; sin codificador RLE; sin escritor; G1–G5. |
| RLE de atlas PAT (`pat-rle-atlas`) | CONFIRMED | Sí | Sí (finalización/consumo) | n/a | Sí | **No** (sin codificador) | No probado | Codificador e ida y vuelta no probados; casos extremos construidos sintéticamente pero no todos relevados exhaustivamente; G2–G4. |
| Contenedor de textura DDS (`dds`) | CONFIRMED (cabecera + payloads observados) | Cabecera/metadatos | Cabecera/dimensiones/tamaño | Sí, bytes de payload de PAT | Sin decodificación de píxeles | **No** | No probado | Sin códec de píxeles, sin escritor DDS; DDS sueltos relevados solo estructuralmente (2,809 archivos; 15 archivos de UI con mipmaps); semántica de `NVT3`/dword 72 UNKNOWN; G1–G4. |
| HA6 (`ha6`) | UNKNOWN | No | No | Solo copia genérica de archivo | No | **No** | No probado | Solo se observaron el prefijo de 49 bytes y ocurrencias de etiquetas sin procesar; gramática/semántica completas UNKNOWN; Q-06. |
| PAL (`pal`) | UNKNOWN | No | No | Solo copia genérica de archivo | No | **No** | No probado | Solo se observaron el diseño de 133,136 B y la correlación bloque/PLTE; semántica de formato/slot UNKNOWN; no debe inferirse de los PNG `BasePals` ni del formato `.pal` propio de UNI2-IM; Q-05. |
| Modelo de escenario fbxex (`fbxex-stage-model`) | UNKNOWN | No | No | Solo copia genérica de archivo | No | **No** | No probado | Solo 29 `bg.fbx.bin` comparados estructuralmente con `bg.fbx.json`; semántica de conversión/runtime y reconstrucción byte a byte no probadas; Q-07. |

"Copia genérica de archivo solo" significa que el comando `archive extract`, independiente de
formato, puede copiar los bytes de la entrada; no los interpreta ni valida.

## Otros dominios (no son formatos registrados)

| Dominio | Qué se sabe | Herramientas | Estado de reconstrucción |
|---|---|---|---|
| Audio (entradas `.wav`, packs de sonido) | 11,907 entradas `.wav`, todas RIFF/WAVE PCM tag 1, 48 kHz, 16 bits, 0 errores de análisis; 29 listas de audio / 5,794 atributos `file=`; auditoría de fuente de UNI2-IM del código de listas/packs de sonido (E-020) | Ninguna (solo copia de archivo) | **No**; reglas de sustitución/conversión/caché en runtime UNKNOWN (Q-08). |
| Replays | Solo agregados de 918 archivos `.rep`: envoltorio `UNI2IMRP` v3, deflate OK 918/918, magic de payload `MBTLReplayFile\0\0`; auditoría de fuente (E-015) | Ninguna | **No**; semántica de registros internos y comportamiento en runtime UNKNOWN (Q-09). |
| Animación | Patrones/sprites en `.pat`; censo estructural 591/591; no se verificaron datos de timing/keyframe | Solo inspección estructural de PAT | **No**; semántica y reproducción UNKNOWN. |
| Paletas (runtime) | Módulo `Palettes` y búsqueda de PNG `BasePals` confirmados en la fuente; 30 PNG instalados inspeccionados estructuralmente; `.pal` relevado solo estructuralmente | Ninguna | **No**; diseño de la hoja `BasePals` (Q-10) y `.pal` (Q-05) UNKNOWN. |
| Personajes | Entradas en `data/` y 143 `.ha6`; 112 `.cg` y 113 manifiestos de proyecto relevados; convención de nombres `BasePals` | Solo copia de archivo | **No**; formatos de datos de personaje UNKNOWN (Q-06). |
| Escenarios | 29 directorios de escenario con `bg.fbx.bin` estructuralmente comparables con `bg.fbx.json`; 84 cabeceras `.img`; 735 `.dds` de escenario; formato del pack `StageIcons` leído por la fuente de UNI2-IM (no por nuestro kit) | Solo copia de archivo | **No**; semántica de modelo/textura/lista UNKNOWN (Q-07, Q-15). |
| Listas, CSV, TXT, `.cg`, `.img` | Relevamientos agregados estructurales: 170 `.lst`, 1,785 `.csv`, 924 `.txt`, 112 `.cg`, 84 `.img` (E-012, E-013, E-018) | Solo copia de archivo | **No**; sin analizadores ni escritores en el kit. |

## Lista de puertas para un futuro escritor

Úsala como plantilla de PR/revisión. Un escritor no se acepta hasta que cada casilla aplicable tenga
evidencia en [evidence-log.md](../research/evidence-log.md) y pruebas en `tests/`.

- [ ] **G1 Evidencia:** diseño/campos documentados con citas del juego + fuente; campos desconocidos
      enumerados y comprobadamente invariantes o preservados.
- [ ] **G2 Ida y vuelta sintética:** codificador probado en fixtures sintéticos; ida y vuelta idéntica
      en bytes cuando se espera.
- [ ] **G3 Ida y vuelta con archivos reales:** hashes de reconstrucción sin cambios coinciden en una
      muestra temporal fuera del repositorio (o las diferencias se explican).
- [ ] **G4 Aceptación en runtime:** probado en Windows con la build fijada del juego y la versión de
      UNI2-IM; observaciones registradas.
- [ ] **G5 Seguridad/higiene:** protecciones de sobrescritura/ruta probadas; ningún asset del juego en
      commit; docs y registro actualizados sin afirmar más de lo verificado.

## Cómo lo refleja el registro

- `schemas/resource-formats/registry.json` enumera solo herramientas de solo lectura para los cuatro
  formatos confirmados y herramientas vacías para los tres desconocidos.
- Cada archivo de metadatos tiene flags booleanos explícitos; `write` y `reconstruct` son `false`.
- `uni2-mod-doc registry validate` falla si los metadatos afirman `reconstruction_implied: true`, si
  se activa un flag de herramienta prohibido, o si las herramientas del registro y los flags de los
  metadatos no coinciden.
- `uni2-mod-doc docs check` además rechaza extensiones de assets del juego y binarios en el árbol.

## Véase también

- [Visión general de la reconstrucción](README.md)
- [Índice de formatos](../formats/README.md)
- [Estado de la investigación](../research/research-status.md)
- [Preguntas abiertas](../research/open-questions.md)
- [Roadmap](../../../ROADMAP.es.md)
