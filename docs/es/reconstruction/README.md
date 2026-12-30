# Visión general de la reconstrucción

**Reconstrucción** significa producir un archivo que el juego (o UNI2-IM) acepte en lugar de un
recurso original. Es un problema separado de la **extracción**: copiar bytes de un archivo o
decodificar un payload no demuestra nada sobre si un archivo modificado o reconstruido cargará,
renderizará o se comportará correctamente.

> **Estado actual (0.4.0): no se implementa ni se afirma ninguna reconstrucción.** El kit, el
> servidor MCP y las skills son de solo lectura salvo por la extracción a rutas explícitas elegidas
> por el llamador. No hay reempaquetador de archivos, escritor de PAT, codificador RLE, codificador
> DDS, escritor de paletas, conversor de modelos ni pipeline de audio. Véase
> [readiness-matrix.md](readiness-matrix.md) para el desglose por formato.

## Por qué la extracción no es reconstrucción

Para reconstruir un recurso hay que conocer al menos cinco cosas:

1. **Diseño completo.** Cada byte del original debe comprenderse o preservarse. Un parser que
   resincroniza en etiquetas conocidas puede extraer algunos campos mientras omite silenciosamente
   secciones desconocidas. Eso basta para inspección, pero no para una reescritura fiel.
2. **Semántica de los campos.** Las posiciones y tamaños no bastan: unidades de coordenada, modos
   de blend, prioridades, convenciones de UV, timing y referencias del motor determinan si un
   archivo reconstruido se comporta como el original.
3. **Codificación.** Leer un flujo RLE o una cabecera DDS no proporciona un codificador. La
   compatibilidad de ida y vuelta (decodificar → codificar → decodificar, e idealmente comparación
   byte a byte cuando el formato lo permita) debe probarse.
4. **Aceptación en runtime.** El juego debe cargar el archivo reconstruido sin bloquearse y mostrar
   el resultado buscado. Esto exige pruebas de runtime controladas con UNI2-IM o una copia del
   juego, que esta base no realizó.
5. **Distribución segura.** Incluso un archivo técnicamente válido debe respetar los derechos de
   autor y la política de no incluir assets del proyecto. Las herramientas pueden operar sobre
   archivos aportados por el usuario; el repositorio no debe contener recursos del juego.

## Qué está verificado hoy

| Área | Leer | Escribir / reconstruir | Evidencia |
|---|---|---|---|
| Índice de archivo `d/` | Analizado, validado, entradas extraídas; correlaciones de campos registradas | Ninguno | [data-archive-index.md](../formats/data-archive-index.md), E-003/E-010 |
| `PAniDataFile` (`.pat`) | Subconjunto estructural analizado y validado en los 591 archivos instalados (0 problemas) | Ninguno | [panidatafile-pat.md](../formats/panidatafile-pat.md), E-004/E-005/E-011 |
| RLE de atlas PAT | Decodificado; 431/431 atlas RLE instalados completos | Sin codificador | [panidatafile-pat.md](../formats/panidatafile-pat.md#atlas-payloads) |
| Payloads DDS de atlas PAT | Cabecera validada, extraído byte a byte; 911/911 atlas PAT válidos | Sin escritor DDS ni codec de píxeles | [dds.md](../formats/dds.md) |
| Entradas `.dds` sueltas | Relevadas estructuralmente (2,809); sin analizador del kit | Ninguno | [dds.md](../formats/dds.md), E-016 |
| `.ha6`, `.pal`, modelos de escenario `fbxex` | Solo observaciones estructurales; no analizados | Ninguno | [ha6.md](../formats/ha6.md), [pal.md](../formats/pal.md), [fbxex-stage-model.md](../formats/fbxex-stage-model.md) |
| `.cg`, `.img`, listas/CSV/TXT/audio/replays | Relevamientos agregados de solo lectura; sin analizador del kit | Ninguno | [audio/README.md](../audio/README.md), [open-questions.md](../research/open-questions.md) |

Que los 591 archivos `.pat` se analicen sin problemas, que 431 atlas RLE se decodifiquen a su
longitud declarada y que 911 payloads de atlas PAT tengan cabeceras DDS válidas **no** establece que
el juego acepte un `.pat`, atlas o DDS modificado. Los relevamientos estructurales de otras
extensiones tampoco proporcionan lectores, escritores ni aceptación en runtime.

## Puertas para cualquier futuro escritor o conversor

Toda futura capacidad de escritura debe superar todas las puertas siguientes, documentadas en el
registro de evidencia y cubiertas por pruebas, antes de exponerse en la CLI, el registro o cualquier
superficie de Skill/MCP:

| Puerta | Requisito |
|---|---|
| **G1 — Evidencia completa** | El diseño y todas las etiquetas/campos necesarios para la operación están documentados con evidencia del juego + código fuente; los campos aún desconocidos son comprobadamente invariantes o se preservan byte a byte. |
| **G2 — Ida y vuelta sintética** | El codificador se prueba con fixtures sintéticos de bytes conocidos; decode(encode(x)) coincide con x y, cuando el formato lo permite, encode(decode(original)) coincide con el original byte a byte. |
| **G3 — Ida y vuelta con archivos reales** | En una muestra de archivos reales mantenida fuera del repositorio, una reconstrucción sin cambios reproduce el hash original (o una diferencia documentada y acotada). Se registran hashes y recuentos, nunca los assets. |
| **G4 — Aceptación en runtime** | El juego con UNI2-IM carga el archivo reconstruido en una prueba controlada; el resultado se registra con build del juego, commit de UNI2-IM y observaciones. Sin esta puerta, el estado queda como EXPERIMENTAL en el mejor caso. |
| **G5 — Seguridad e higiene** | Los escritores rechazan rutas/sobrescrituras inseguras por defecto, nunca modifican el juego en su lugar sin rutas de salida explícitas y mantienen toda salida derivada del juego fuera del repositorio. |

El registro ya impone dos invariantes estáticas: `reconstruction_implied` debe ser `false`, y los
flags de herramienta `write`/`reconstruct` no pueden ser `true` en la línea 0.x. El servidor MCP y
las skills no exponen ninguna herramienta de escritura o reconstrucción; añadir una tendría que
superar primero las puertas anteriores.

## Orden de investigación

El roadmap en [ROADMAP.md](../../../ROADMAP.es.md) ordena los requisitos previos:

1. Censo de frecuencia de etiquetas desconocidas y auditoría de resincronización en las 591
   entradas `.pat` (Q-01); el censo estructural de análisis de archivos completos está hecho
   (E-011).
2. Semántica de campos de sprite/part (Q-02) y referencias compartidas de atlas (Q-03), incluidas
   las 64,891 referencias `PPTP` no nulas sin resolver y los 8 grupos atípicos de `PPSS`.
3. Investigación de codificador RLE y escritor `.pat` (Q-04) solo después de 1–2.
4. Más relevamientos de solo lectura o pruebas de runtime controladas para `.pal` (Q-05), `.ha6`
   (Q-06), modelos de escenario `fbxex` (Q-07), sustitución de audio (Q-08), replays (Q-09), paletas
   compartidas (Q-10) y las demás preguntas abiertas Q-11–Q-15. Los relevamientos estructurales de
   estas áreas se registran en E-012–E-020, pero no constituyen analizadores ni pruebas de
   aceptación.

Hasta entonces, las herramientas pueden inspeccionar, validar y extraer; no pueden reconstruir.

## Frontera legal y ética

- Los recursos del juego están protegidos por derechos de autor. La extracción es solo para
  investigación local; las salidas permanecen fuera del repositorio y se borran cuando ya no se
  necesitan.
- No distribuyas herramientas que empaqueten o descarguen assets del juego.
- El juego en línea con datos modificados del juego queda fuera de alcance salvo que ambos lados
  ejecuten cambios idénticos; la propia documentación de UNI2-IM señala efectos de versión de host
  para `GamePatches`.
- Véase [SECURITY.md](../../../SECURITY.es.md) y [CONTRIBUTING.md](../../../CONTRIBUTING.es.md).
