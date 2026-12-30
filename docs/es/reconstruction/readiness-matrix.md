# Matriz de preparación para la reconstrucción

Esta matriz es el resumen autoritativo de lo que el kit puede hacer por formato o dominio. Separa
**leer/inspeccionar**, **validar**, **extraer** (copia de bytes), **decodificar** (convertir un flujo
codificado en su payload) y **escribir/reconstruir**. La preparación para escribir está condicionada
por los criterios de [README.md](README.md).

**Instantánea:** `uni2-mod-doc` 0.3.0, 2026-12-30. Ningún flag `write` o `reconstruct` es verdadero
en ningún archivo de metadatos del registro, `reconstruction_implied` es `false` en todas partes, y
las herramientas MCP, skills de 0.2.0 y la documentación localizada de 0.3.0 no añaden ninguna
superficie de escritura/reconstrucción.

## Formatos registrados

| Formato | Confianza | Leer | Validar | Extraer | Decodificar | Escribir / reconstruir | Aceptación en runtime | Principales bloqueos |
|---|---|---|---|---|---|---|---|---|
| Índice de archivo `d/` (`data-archive-index`) | CONFIRMED | Sí | Sí (más estricto que UNI2-IM) | Sí, entradas individuales | n/a | **No** | No probado | Dwords desconocidos de cabecera/carpeta/entrada; sin escritor de índice/archivo; expectativas desconocidas del motor; G1–G5. |
| `PAniDataFile` (`.pat`, `panidatafile-pat`) | CONFIRMED (subconjunto estructural) | Sí, subconjunto de etiquetas de `PatReader` | Sí (comprobaciones estructurales + DDS/RLE) | Payloads DDS de atlas | Sí para atlas RLE | **No** | No probado | Q-01 etiquetas desconocidas; Q-02 semántica de campos; Q-03 IDs de atlas compartidos; sin codificador RLE; sin escritor; solo 3 de 591 archivos examinados; G1–G5. |
| RLE de atlas PAT (`pat-rle-atlas`) | CONFIRMED | Sí | Sí (finalización/consumo) | n/a | Sí | **No** (sin codificador) | No probado | Codificador e ida y vuelta no probados; casos extremos (por ejemplo count 0, bytes sobrantes del flujo) no se relevaron en todos los archivos; G2–G4. |
| Contenedor de textura DDS (`dds`) | CONFIRMED (cabecera + payloads observados) | Cabecera/metadatos | Cabecera/dimensiones/tamaño | Sí, bytes de payload de PAT | Sin decodificación de píxeles | **No** | No probado | Sin códec de píxeles, sin escritor DDS, mipmaps/otros formatos no verificados; DDS sueltos de escenario no examinados; G1–G4. |
| HA6 (`ha6`) | UNKNOWN | No | No | Solo copia genérica de archivo | No | **No** | No probado | Diseño totalmente desconocido; Q-06. |
| PAL (`pal`) | UNKNOWN | No | No | Solo copia genérica de archivo | No | **No** | No probado | Diseño desconocido; no debe inferirse de los PNG `BasePals`; Q-05. |
| Modelo de escenario fbxex (`fbxex-stage-model`) | UNKNOWN | No | No | Solo copia genérica de archivo | No | **No** | No probado | Afirmaciones de la wiki sin verificar; diseño del contenedor desconocido; Q-07. |

"Copia genérica de archivo solo" significa que el comando `archive extract`, independiente de
formato, puede copiar los bytes de la entrada; no los interpreta ni valida.

## Otros dominios (no son formatos registrados)

| Dominio | Qué se sabe | Herramientas | Estado de reconstrucción |
|---|---|---|---|
| Audio (entradas `.wav`, packs de sonido) | 11,907 entradas `.wav`; módulos `Music`/`VoicesAndSound` de UNI2-IM; afirmaciones de la wiki sobre sustitución por Ogg Vorbis | Ninguna (solo copia de archivo) | **No**; formatos y reglas de sustitución no verificados (Q-08). |
| Replays | Funciones `uni2.replay` registradas, incluidos helpers de replay compacto; los archivos viven fuera de `d/` | Ninguna | **No**; diseño desconocido (Q-09). |
| Animación | Hay patterns/sprites en `.pat`; no se verificaron datos de timing/keyframe | Solo inspección estructural de PAT | **No**; semántica y reproducción desconocidas. |
| Paletas (runtime) | Módulo `Palettes` y búsqueda de PNG `BasePals` confirmados en la fuente | Ninguna | **No**; diseño de la hoja `BasePals` desconocido (Q-10), `.pal` desconocido (Q-05). |
| Personajes | Entradas en `data/` y recuento de `.ha6`; convención de nombres `BasePals` | Solo copia de archivo | **No**; formatos de datos de personaje desconocidos (Q-06). |
| Escenarios | Entradas `bg`, nombres de archivos de escenario, formato del pack `StageIcons` analizado por la fuente de UNI2-IM (no por nuestro kit) | Solo copia de archivo | **No**; formatos de modelo/textura/lista no verificados (Q-07). |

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
