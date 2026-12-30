# Estado de la investigación

Instantánea de la versión 0.3.0 (2026-12-30). Los hechos de UNI2-IM están fijados en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); los del juego en la build de Steam `26038165`
(SHA-256 de `uni2.exe` `0c3e8642…ce4d2ba`). Los experimentos completos están en
[evidence-log.md](evidence-log.md).

## Resumen por área

| Área | Confianza | Qué está verificado | Qué no |
|---|---|---|---|
| Diseño del índice de archivo `d/` | **CONFIRMED** | Cabecera (64 B), carpetas (128 B), entradas (80 B en los 27 índices instalados; variante de 64 B en la fuente), ecuación exacta de tamaño, comprobación de existencia del archivo, reglas de búsqueda de carpeta/entrada, desplazamientos de campos. | Significado del dword de cabecera en +8, dwords de carpeta en +4/+8, dwords de entrada en +0/+4. |
| Escáner y extracción de `d/` | **CONFIRMED** | Escaneo completo del `d/` instalado en Linux y en Python 3.13.5 de Windows bajo Wine 10: 27 índices, 1,126 carpetas, 20,188 entradas, cero errores/advertencias; la extracción de tres entradas reproduce tamaños y hashes declarados; ejemplo y escaneo MCP coinciden en ambos (E-003, E-004, E-008). | Casos límite de sistemas de archivos insensibles a mayúsculas de Windows nativo; archivos distintos de la build instalada. |
| Estructura de `PAniDataFile` (subconjunto PatReader) | **CONFIRMED** (subconjunto estructural) | Firma, desplazamiento del cuerpo `0x20`, `_STR`, patterns y etiquetas de sprite `P_ST`/`PANA`, parts `PPST`, atlas `PGST`/`PGNM`/`PGT2`, `_END`. Tres archivos reales se analizan con cero problemas. | Etiquetas desconocidas omitidas por resincronización; significado de muchas etiquetas de sprite/part; gramática completa; timing de animación; otras 588 entradas `.pat` no examinadas en profundidad. |
| RLE de atlas PAT | **CONFIRMED** | Decodificación de literales y de secuencias `0x00 value count`; salida rellenada con ceros; los cuatro atlas RLE de la muestra decodifican exactamente a `plainLen` bytes y consumen todo su flujo. | Codificador/ida y vuelta; flujos con bytes sobrantes; comportamiento para count 0 en todos los archivos. |
| Payloads DDS de atlas PAT | **CONFIRMED** | Cabecera DDS de 128 bytes + superficie; ARGB (formato 21) y DXT5 observados; las cabeceras coinciden con las dimensiones del atlas y el tamaño esperado de superficie. | Decodificación de píxeles, mipmaps, archivos DDS sueltos en carpetas de escenario, escritura de DDS. |
| `.ha6` | **UNKNOWN** | 143 entradas de archivo terminan en `.ha6`. | Todo lo demás: diseño, relación con scripts/datos de personaje, si es un contenedor. |
| `.pal` | **UNKNOWN** | 114 entradas de archivo terminan en `.pal`; UNI2-IM tiene funciones de paleta y assets `BasePals` basados en PNG. | Diseño binario, relación con `BasePals`, colores de efectos, protocolo de compartición de paletas. |
| Modelo de escenario `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (existen afirmaciones de la wiki de UNI2-IM) | Existen entradas de escenario bajo `bg\bgNNN` en los archivos, incluidas `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `.pat` y `.dds`; 7 entradas `.fbx`. | Si la descripción del contenedor de la wiki es exacta; conversión; comportamiento en runtime. |
| Entradas de audio y packs de sonido | **UNKNOWN** para formatos binarios | 11,907 entradas `.wav` en `d/`; la wiki de UNI2-IM describe sustitución por Ogg Vorbis y packs de sonido. | Detalles de contenedor/códec, reglas exactas de sustitución en la fuente, pipeline de conversión. |
| API nativa de add-on de UNI2-IM | **CONFIRMED** (fuente) | `UNI2_ADDON_API_VERSION 7u`, exports, campos de `Uni2AddonHost`, secuencia de carga, comprobaciones de contención. | Comportamiento en runtime de callbacks individuales; pruebas de ABI en Windows. |
| API Lua de UNI2-IM | **CONFIRMED** (registros en la fuente) | Tabla global `uni2`, funciones raíz y subtablas registradas en los archivos `LuaBindings*.cpp`. | Semántica de cada función; argumentos/retornos más allá de los nombres; discrepancias con la guía anotadas. |
| Módulos de funciones de UNI2-IM | **CONFIRMED** (fuente) | 14 claves de módulo, resúmenes, valores predeterminados de reparación, valores predeterminados de instalación limpia, activación por add-ons, semántica de congelamiento. | Efecto en runtime de cada módulo más allá del resumen del catálogo. |
| Manifiestos de UNI2-IM | **CONFIRMED** (fuente) | Claves y reglas de ID de `addon.ini`; claves y campos de lista de `mod.ini`; nombres y roles de archivos de manifiesto/catálogo. | Cómo se usan todos los campos en cada ruta de UI. |
| Capas de file-mod de UNI2-IM | **CONFIRMED** (fuente) | Orden de capas en `ModFiles::Rebuild`; raíces para Mods, Packs, caché de zip, archivos generados. | Verificación en runtime de cada capa; casos límite de normalización de rutas de Windows. |
| Asset packs de UNI2-IM | **CONFIRMED** (fuente) | Convenciones de directorio y orden de búsqueda de `BasePals`, `Patches`, `StageIcons`; siembra/escaneo en runtime de `Shaders`. | Resultados renderizados reales; formatos binarios de archivos `.pack`. |
| Distribución/actualizaciones de UNI2-IM | **CONFIRMED** (fuente) | Formatos de manifiesto, flujo de catálogo, reglas de host confiable y checksum, allowlist/rollback del actualizador, scripts de empaquetado. | Comportamiento de red (redirecciones WinINet/TLS), límites de la API de GitHub, bloqueo de archivos de Windows, realidad de la atestación de release. |
| Afirmaciones de la comunidad | **UNSUPPORTED / UNKNOWN** | Pistas identificadas: Hantei-kun (`.pal`), inbirth.wiki.gg (galería de retratos), notas de formato de la wiki de UNI2-IM. | No verificadas de forma independiente; no se usó código ni assets. |
| Servidor MCP y Skills (este proyecto) | **CONFIRMED** (este proyecto) | Servidor MCP stdio local que expone 15 herramientas y recursos de solo lectura de `docs/`/`skills/`; cuatro skills `SKILL.md` validadas por `docs check`; pruebas de protocolo, límites y recorrido ejecutadas en subprocesos reales en Linux y en Python 3.13.5 de Windows bajo Wine 10 (E-007, E-008). | Sin conocimiento nuevo de formato, sin escritores, sin píxeles ni comportamiento en runtime; no probado en sesión GUI de MCP/OpenCode, Windows nativo ni runtime de UNI2-IM en el juego; texto de skills no evaluado por modelo. |
| Documentación localizada (este proyecto) | **CONFIRMED** (este proyecto) | Espejos completos en pt-BR y español de cada página bajo `docs/`, documentos de política raíz localizados (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) y copias de referencia de skills (`SKILL.pt-BR.md`, `SKILL.es.md`); completitud, texto no vacío y enlaces comprobados por `docs check` y pruebas (E-009). | Deriva de traducción tras futuras ediciones en inglés; sin revisión externa por hablante nativo ni comprobación automática de equivalencia semántica. |

## Cobertura del kit (verificada por pruebas y archivos reales)

| Capacidad | Comando | Estado |
|---|---|---|
| Escanear índices de `d/` | `uni2-mod-doc archive scan <d_dir>` | Implementado; verificado en el juego instalado (0 errores, 0 advertencias). |
| Inspeccionar un índice | `archive info`, `archive list` | Implementado; sintético + real. |
| Extraer una entrada de archivo | `archive extract`, `archive extract-path` | Implementado; verificado en 3 entradas reales; reglas seguras de sobrescritura/límites/ruta probadas. |
| Inspeccionar / validar `.pat` | `pat inspect`, `pat validate` | Implementado; verificado en 3 archivos reales. |
| Extraer DDS de atlas PAT | `pat extract-dds` | Implementado; verificado en 3 archivos reales (7 payloads DDS, 4 de RLE). |
| Decodificar RLE | `pat.rle_decode` | Implementado; probado con flujos sintéticos y reales. |
| Validación de registro | `registry list`, `registry validate` | Implementado; probado. |
| Comprobación de docs/higiene del repositorio | `docs check` | Implementado; probado; ahora también valida skills, presencia de `opencode.json` y traducciones completas en pt-BR/español con enlaces válidos. |
| Servidor MCP sobre stdio | `mcp serve --root .` | Implementado (0.2.0); 15 herramientas + recursos `uni2://docs/` y `uni2://skills/`; pruebas de protocolo por subproceso; 13 de solo lectura, 2 extractores con salida explícita; verificado en Linux y en Python 3.13.5 de Windows vía Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Cuatro skills implementadas (0.2.0), con copias de referencia pt-BR/es (0.3.0); frontmatter/cuerpo validados por `docs check` y `tests/test_skills.py`; registradas vía `opencode.json`. |
| Traducciones de documentación | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Espejos completos añadidos (0.3.0); completitud de traducciones y enlaces comprobados por `docs check` y pruebas. |
| Escribir / reempaquetar / codificar / convertir | — | No implementado; condicionado (véase [ROADMAP.md](../../../ROADMAP.es.md)). |

## Cambios recientes en el estado

- **2026-12-30 (0.3.0):** Espejos completos de la documentación en portugués de Brasil y español
  (`docs/pt-BR/`, `docs/es/`), documentos de política raíz localizados y traducciones de referencia de
  skills, más comprobaciones de completitud de traducciones. La suite del kit/CLI/MCP/traducciones (34
  pruebas) y las comprobaciones con el juego real también se ejecutaron con Python 3.13.5 de Windows
  bajo Wine 10 (E-008); Windows nativo y el runtime de UNI2-IM en el juego siguen sin probarse.
- **2026-12-30 (0.2.0):** Servidor MCP stdio local y cuatro Agent Skills añadidos sobre las funciones
  verificadas de solo lectura; ninguna nueva afirmación de formato. Lista de herramientas, recursos,
  handshake de protocolo, protecciones de límites/ruta y las 15 herramientas se ejercitan en
  `tests/test_mcp.py`; la estructura de las skills se comprueba en `docs check` y
  `tests/test_skills.py`.
- **2026-12-30 (0.1.0):** Base establecida. Lectores de archivo y PAT verificados contra el juego
  instalado; auditoría del código fuente de UNI2-IM completada para API v7, módulos, manifiestos,
  bindings Lua, asset packs y distribución; discrepancias guía/fuente documentadas.
- Suposiciones de trabajo anteriores que resultaron erróneas (ahora corregidas en los docs):
  - La API nativa v2 de `MODDING_GUIDE.md` está desactualizada; la fuente define v7.
  - La lista de módulos en `MODDING_GUIDE.md` está incompleta (7 de 14 claves).
  - `Assets = ...` en `addon.ini` es solo visual; el descubrimiento de assets es por convención de
    directorio.

## Confianza en la propia base

El comportamiento del kit en el subconjunto verificado está cubierto por pruebas sintéticas/de
repositorio más 2 pruebas opcionales con el juego real (omitidas cuando `UNI2_GAME_DIR` no está
definido) y ejecuciones registradas con archivos reales; la misma suite también pasa con Python 3.13.5
de Windows bajo Wine 10 (E-008). La completitud de las traducciones se valida mecánicamente; la
exactitud del texto depende de revisión contra la fuente en inglés. El servidor MCP reutiliza las
mismas funciones probadas y añade pruebas de protocolo/recorrido/límites; las skills son instrucciones
validadas estructuralmente, no ejecutadas de forma independiente por un modelo en la CI. El principal
riesgo residual es la **cobertura**: solo 3 de 591 entradas `.pat` y ninguno de los formatos no
verificados se examinaron en profundidad. El siguiente paso de investigación es un censo de etiquetas
PAT de solo lectura en todas las entradas `.pat` para encontrar etiquetas y casos límite fuera del
subconjunto de `PatReader`.

Véase [open-questions.md](open-questions.md) para el backlog y
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) para lo que cada carencia
significa al reconstruir recursos.
