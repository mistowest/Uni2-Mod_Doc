# Estado de la investigación

Instantánea de la versión 0.4.0 (2026-12-30). Los hechos de UNI2-IM están fijados al commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); los hechos del juego al build de Steam
`26038165` (SHA-256 de `uni2.exe` `0c3e8642…ce4d2ba`). Los experimentos completos están en
[evidence-log.md](evidence-log.md).

## Resumen por área

| Área | Confianza | Qué está verificado | Qué no |
|---|---|---|---|
| Diseño del índice `d/` | **CONFIRMED** | Cabecera (64 B), carpetas (128 B), entradas (80 B en los 27 índices instalados; variante de 64 B en la fuente), ecuación exacta de tamaño, comprobación de existencia del archivo, reglas de búsqueda de nombre/entrada, desplazamientos de campo. Cabecera +8 iguala el tamaño del archivo/suma de entradas (27/27), carpeta +4 es recuento acumulado de entradas (1.126/1.126), carpeta +8 sigue la recurrencia de desplazamiento acumulado (1.126/1.126), las carpetas son contiguas desde el desplazamiento 0 (E-010). | Significado pretendido de esos campos, `field0`/`field4` de la entrada y por qué ocurren colisiones de sufijo. |
| Escáner y extracción de `d/` | **CONFIRMED** | Escaneo completo de `d/` instalado en Linux y en Python 3.13.5 de Windows bajo Wine 10: 27 índices, 1.126 carpetas, 20.188 entradas, cero errores/avisos; la extracción de tres entradas reproduce tamaños y hashes declarados; ejemplo y escaneo MCP coinciden en ambos (E-003, E-004, E-008). | Casos extremos de sistemas de archivos insensibles a mayúsculas en Windows nativo; archivos de otras builds. |
| Estructura `PAniDataFile` (subconjunto PatReader) | **CONFIRMED** (subconjunto estructural) | Firma, desplazamiento del cuerpo `0x20`, `_STR`, patrones `P_ST`/`PANA` y etiquetas de sprite, partes `PPST`, atlas `PGST`/`PGNM`/`PGT2`, `_END`. Las **591/591** entradas `.pat` instaladas analizadas en solo lectura con cero problemas: 78.422 patrones, 675.695 sprites, 93.938 partes, 911 atlas (E-011). `PANA` opcional (12 patrones sin nombre en 3 archivos), `PRAS` (1.772 apariciones), tamaños de referencia `PPTE`/`PGTE`, relación de tamaño `PPSS` (99,976%) y referencias de atlas sondeados. | Censo de frecuencia de etiquetas desconocidas; significado de etiquetas de sprite/parte y `PRAS`/`PPTE`/`PGTE`; temporización de animación; resolución compartida de atlas para 64.891/88.082 referencias `PPTP` no nulas; 8 grupos atípicos deduplicados de `PPSS`. |
| RLE de atlas PAT | **CONFIRMED** | Decodificación de secuencias literales y `0x00 value count`; salida rellena de ceros; los 431 atlas RLE de los 591 archivos decodifican exactamente a `plainLen` bytes y consumen su flujo completo. | Codificador/ida y vuelta; flujos con bytes sobrantes; comportamiento para recuento 0 en todos los archivos. |
| Payloads DDS de atlas PAT | **CONFIRMED** | Cabecera DDS de 128 bytes + superficie; 911/911 atlas PAT tienen cabeceras DDS válidas (480 directos, 431 RLE); formatos numérico 21 (583), DXT5 (318), DXT1 (10) (E-011). | Decodificación de píxeles, escritura de DDS, uso de texturas en runtime. |
| Entradas `.dds` sueltas | **CONFIRMED** (estructura de cabecera/payload) | 2.809 archivos, 7.119.518.448 B: todos `DDS ` con cabecera de 124 bytes, formatos ARGB32 (1.856), DXT5 (488), DXT1 (443), DXT3 (22); el payload coincide con base o cadena de mipmaps en 2.809/2.809; los 15 archivos con mipmaps son todos assets de UI/sistema/idioma, ninguno en carpetas de escenario; distribución de `NVT3`/dword 72 registrada (E-016). | Semántica de `NVT3`/dword 72, uso de mipmaps, decodificación de píxeles; ningún parser de DDS sueltos en el kit. |
| `.ha6` | **UNKNOWN** (solo observaciones estructurales) | 143 archivos (18.944.168 B) comparten el prefijo de 49 bytes `Hantei6DataFile` con `_STR` 1000 y `PSTR`; presencia bruta de etiquetas (`PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `AFOF`, `FEND`, `AFED`, `ASED`, etc.); `CgImage.cpp` de UNI2-IM escanea `edit_chrNNN.ha6` buscando `PSTR`/`AFGX`/`AFOF` (E-019). | Gramática completa, significados de campos, otras etiquetas, comportamiento en runtime; sin parser/herramientas. |
| `.pal` | **UNKNOWN** (solo observaciones estructurales) | 114 archivos, todos 133.136 B, cabecera `(65535,1,0,130)`, 130 bloques × 1.024 B, 256 entradas RGBA/bloque con alfa 255, 29 grupos SHA-256, RGB del bloque 0 coincide con las entradas `PLTE` de los 30 PNG `BasePals` (solo correlación); los PNG son indexados de 8 bits 1.500×1.300 (E-014). Rutas de código de paleta/PNG de UNI2-IM auditadas; `PaletteFile.cpp` es el formato `.pal` propio de UNI2-IM. | Mapeo de ranura/traje en runtime, protocolo de intercambio de paletas, uso por el motor; sin parser/herramientas. |
| Modelo de escenario `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (solo observaciones estructurales) | 29 directorios de escenario (`bg001`–`bg028`, `bg090`) contienen `bg.fbx.bin`; los 29 analizan como magic `fbxex` + 8 bytes cero de cabecera + 4 bloques sin bytes sobrantes; totales 691 texturas, 5.516 materiales, 6.634 nodos/registros de anime, 1.425.937 fotogramas de anime, 5.325 mallas, 2.562.679 vértices; recuentos/nombres/tipos/anime coinciden con `bg.fbx.json` en 29/29 (el hash de float de material difiere solo por el redondeo decimal del JSON en 6 escenarios); 7 `.fbx` son FBX ASCII, no Kaydara binario (E-017). | Comportamiento de conversión/runtime; "28 escenarios distribuidos" del wiki y reconstrucción byte a byte; sin parser/herramientas. |
| Entradas `.img` | **CONFIRMED** (estructura de cabecera/payload) | 84 archivos (2.197.160 B), todos cinco i32 LE `(0,7,2,dword3,dword4)`; tamaño de payload `20 + dword3*dword4*4` coincide en 84/84; 81 en 27 directorios de escenario, 3 en `bg\bg65535`; la fuente `StageArchive.cpp` valida los primeros 8 bytes como magic (E-018). | Significado en runtime de los dwords de tamaño e interpretación de píxeles; sin parser/herramientas. |
| Entradas `.cg` | **CONFIRMED** (estructura de cabecera/tabla) | 112 archivos (1.769.872.720 B), todos `BMP Cutter3`; 26.830 páginas, 22.628 imágenes (todas tipo 0, 8 bpp), 468.226 alineamientos (coordenadas/tamaños múltiplos de 32), 0 errores de análisis (E-012). | Significado en runtime/decodificación; sin parser/herramientas. |
| Listas, CSV, TXT, otros datos | **CONFIRMED** (sondeo) | 170 `.lst` (168/170 con recuento coincidente con ranuras de nombre `.bmp` de 32 bytes), 1.785 `.csv` (codificaciones/familias de idioma/registros), 924 `.txt` (113 manifiestos de proyecto con 347 referencias resueltas; 28 listas SE de personaje + 1 lista normal con 10.201 líneas / 5.794 atributos `file=`; solo claves agregadas de `bgm.txt`), 29 `bg.fbx.json`, 1.340 `.dat`, 56 `.bmp`, 12 `.png`, 43 `.ini`, 33 `.fnt` (E-013). | Semántica del cuerpo de `.lst`, campos de `.dat`/`.ini`, uso por el motor; sin parsers en el kit. |
| Entradas de audio y paquetes de sonido | **CONFIRMED** (contenedor/fuente) / **UNKNOWN** en runtime | 11.907 entradas `.wav`, todas RIFF/WAVE PCM tag 1, 48 kHz, 16 bits, mono 11.891 / estéreo 16, 0 errores de análisis, duración total 48.304,453 s (E-020). Auditoría de la fuente de UNI2-IM en `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` y `ModFiles.cpp`. | Reglas exactas de sustitución/conversión/caché en runtime, metadatos de bucle, mezcla/decodificación; sin parser/herramientas de audio. |
| Repeticiones | **CONFIRMED** (contenedor agregado) / **UNKNOWN** semántica interna | 918 archivos `.rep` (solo agregado): `UNI2IMRP` v3, tamaño de registro 31.368, bloque de nombre presente, deflate OK 918/918, versiones internas 101/100/0, magic de payload `MBTLReplayFile\0\0` 918/918; fuente `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` (E-015). | Semántica de los registros internos y comportamiento en runtime; sin parser/herramientas; no se almacenaron muestras de repeticiones ni identificadores de jugador. |
| API nativa de add-ons de UNI2-IM | **CONFIRMED** (fuente) | `UNI2_ADDON_API_VERSION 7u`, exportaciones, campos de `Uni2AddonHost`, secuencia de carga, comprobaciones de contención. | Comportamiento en runtime de callbacks individuales; pruebas de ABI de Windows. |
| API Lua de UNI2-IM | **CONFIRMED** (registros en la fuente) | Tabla global `uni2`, funciones raíz y subtablas registradas en los archivos `LuaBindings*.cpp`. | Semántica de cada función; argumentos/retornos más allá de nombres; discrepancias con la guía anotadas. |
| Módulos de recursos de UNI2-IM | **CONFIRMED** (fuente) | 14 claves de módulo, resúmenes, valores por defecto de reparación, valores por defecto de instalación nueva, activación por add-ons, semántica de congelación. | Efecto en runtime de cada módulo más allá del resumen del catálogo. |
| Manifiestos de UNI2-IM | **CONFIRMED** (fuente) | Claves y reglas de ID de `addon.ini`; claves y campos de lista de `mod.ini`; nombres y papeles de archivos de manifiesto/catálogo. | Cómo se usan todos los campos en cada ruta de UI. |
| Capas de File Mod de UNI2-IM | **CONFIRMED** (fuente) | Orden de capas en `ModFiles::Rebuild`; raíces de Mods, Packs, caché zip, archivos generados. | Verificación en runtime de cada capa; casos extremos de normalización de rutas de Windows. |
| Paquetes de assets de UNI2-IM | **CONFIRMED** (fuente) | Convenciones de directorio y orden de búsqueda de `BasePals`, `Patches`, `StageIcons`; siembra/escaneo en runtime de `Shaders`. PNG `BasePals` distribuidos inspeccionados estructuralmente (1.500×1.300 indexados, 30 archivos). | Resultados renderizados reales; formatos binarios de archivos `.pack`; semántica de paletas en runtime. |
| Distribución/actualizaciones de UNI2-IM | **CONFIRMED** (fuente) | Formatos de manifiesto, flujo de catálogo, reglas de host confiable y checksum, lista de permitidos/rollback del actualizador, scripts de empaquetado. | Comportamiento de red (redirecciones/TLS de WinINet), límites de la API de GitHub, bloqueo de archivos de Windows, realidad de la atestación de release. |
| Afirmaciones de la comunidad | **UNSUPPORTED / UNKNOWN** | Pistas identificadas: Hantei-kun (`.pal`), inbirth.wiki.gg (galería de retratos), notas de formato del wiki de UNI2-IM. Varias descripciones estructurales del wiki se comprobaron de forma independiente en E-011–E-020 (véase D-12). | Hantei-kun y otras herramientas de la comunidad no se inspeccionaron; las afirmaciones de runtime siguen sin verificar. |
| Servidor MCP y Skills (este proyecto) | **CONFIRMED** (este proyecto) | Servidor MCP local stdio que expone 15 herramientas y recursos de solo lectura de `docs/`/`skills/`; cuatro skills `SKILL.md` validadas por `docs check`; protocolo, límites y recorrido de rutas probados en subprocesos reales en Linux y en Python 3.13.5 de Windows bajo Wine 10 (E-007, E-008). | Ningún conocimiento nuevo de formato, ningún escritor, ningún píxel o comportamiento en runtime; no probado en sesión MCP/OpenCode con GUI, Windows nativo o runtime de UNI2-IM en el juego; texto de skill no evaluado por modelo. |
| Documentación localizada (este proyecto) | **CONFIRMED** (este proyecto) | Espejos completos en pt-BR y español de cada página bajo `docs/`, documentos de política raíz localizados (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) y copias de referencia de skills (`SKILL.pt-BR.md`, `SKILL.es.md`); completitud, texto no vacío y enlaces comprobados por `docs check` y pruebas (E-009). | Deriva de traducción tras futuras ediciones en inglés; sin revisión externa por hablantes nativos ni comprobación automatizada de equivalencia semántica. |

## Cobertura del kit (verificada por pruebas y archivos reales)

| Capacidad | Comando | Estado |
|---|---|---|
| Escanear índices de `d/` | `uni2-mod-doc archive scan <d_dir>` | Implementado; verificado en el juego instalado (0 errores, 0 avisos). |
| Inspeccionar un índice | `archive info`, `archive list` | Implementado; sintético + real. |
| Extraer una entrada de archivo | `archive extract`, `archive extract-path` | Implementado; verificado en 3 entradas reales; reglas seguras de sobrescritura/límites/rutas probadas. |
| Inspeccionar / validar `.pat` | `pat inspect`, `pat validate` | Implementado; verificado en 3 archivos reales y usado en solo lectura en los 591 archivos `.pat` instalados (0 problemas). Expone estado de `PANA` opcional, `PRAS` y `reference_size` de `PPTE`/`PGTE`. |
| Extraer DDS de atlas PAT | `pat extract-dds` | Implementado; verificado en 3 archivos reales (7 payloads DDS, 4 de RLE); 911/911 atlas PAT tenían cabeceras DDS válidas en el censo. |
| Decodificar RLE | `pat.rle_decode` | Implementado; probado con flujos sintéticos y reales; 431/431 atlas RLE completos en el censo. |
| Validación de registro | `registry list`, `registry validate` | Implementado; probado. |
| Comprobación de docs/higiene del repositorio | `docs check` | Implementado; probado; valida skills, presencia de `opencode.json` y traducciones pt-BR/español completas con enlaces válidos. |
| Servidor MCP por stdio | `mcp serve --root .` | Implementado (0.2.0); 15 herramientas + recursos `uni2://docs/` y `uni2://skills/`; pruebas de protocolo en subproceso; 13 de solo lectura, 2 extractores con salida explícita; verificado en Linux y en Python 3.13.5 de Windows vía Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Cuatro skills implementadas (0.2.0), con copias de referencia pt-BR/es (0.3.0); frontmatter/cuerpo validados por `docs check` y `tests/test_skills.py`; registradas mediante `opencode.json`. |
| Traducciones de documentación | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Espejos completos añadidos (0.3.0); completitud de traducciones y enlaces verificados por `docs check` y pruebas. |
| Sondeos estructurales (scripts externos) | fuera de la CLI | Sondeos de solo lectura 0.4.0 de todos los `.pat`, `.dds` sueltos, `.cg`, `.img`, `.ha6`, `.pal`, `.wav`, `.lst`/`.csv`/`.txt`, directorios de escenario fbxex, agregados de repeticiones y tokens de cadena de `uni2.exe`; scripts/resultados viven fuera del repositorio. |
| Escribir / reempaquetar / codificar / convertir | — | No implementado; condicionado (véase [ROADMAP.md](../../../ROADMAP.es.md)). |

## Cambios recientes de estado

- **2026-12-30 (0.4.0):** Pasada completa de verificación/documentación. Censo de solo lectura de las
  591 entradas `.pat` (0 problemas) y extensiones del parser para `PANA` opcional, `PRAS` y tamaños
  de referencia `PPTE`/`PGTE`; sondeos de DDS sueltos (2.809), `.cg` (112), `.img` (84), `.ha6`
  (143), `.pal` (114) con PNG `BasePals` (30), `.wav` (11.907), entradas de texto/lista, modelos de
  escenario fbxex (29 directorios), agregados de repeticiones (918) y tokens de `uni2.exe`;
  comprobaciones cruzadas en la fuente en `DdsImage.cpp`, `CgImage.cpp`, `BasePals.cpp`/
  `PngPalette.cpp`, `StageArchive.cpp`, escritores/lectores fbxex, código de listas de audio/paquetes
  de sonido y código de repeticiones. No se añadieron escritores ni afirmaciones de runtime; los
  formatos desconocidos siguen en UNKNOWN/herramientas vacías.
- **2026-12-30 (0.3.0):** Espejos completos de documentación en portugués de Brasil y español
  (`docs/pt-BR/`, `docs/es/`), documentos de política raíz localizados y traducciones de referencia
  de skills, más comprobaciones de completitud de traducción. La suite del kit/CLI/MCP/traducción (34
  pruebas en aquella versión) y las comprobaciones con el juego real también se ejecutaron con Python
  3.13.5 de Windows bajo Wine 10 (E-008); Windows nativo y el runtime de UNI2-IM en el juego siguen
  sin probar.
- **2026-12-30 (0.2.0):** Servidor MCP local stdio y cuatro Agent Skills añadidos sobre las
  funciones de solo lectura verificadas; ninguna afirmación nueva de formato. La lista de
  herramientas, recursos, handshake de protocolo, protecciones de límites/rutas y las 15 herramientas
  se ejercitan en `tests/test_mcp.py`; la estructura de las skills se comprueba con `docs check` y
  `tests/test_skills.py`.
- **2026-12-30 (0.1.0):** Fundación establecida. Lectores de archivo y PAT verificados contra el
  juego instalado; auditoría de la fuente de UNI2-IM completada para API v7, módulos, manifiestos,
  bindings Lua, paquetes de assets y distribución; discrepancias guía/fuente documentadas.
- Suposiciones de trabajo anteriores que resultaron erróneas (ahora corregidas en los docs):
  - La API nativa v2 de `MODDING_GUIDE.md` está desactualizada; la fuente define v7.
  - La lista de módulos de `MODDING_GUIDE.md` está incompleta (7 de 14 claves).
  - `Assets = ...` en `addon.ini` es solo de visualización; el descubrimiento de assets es por
    convención de directorio.

## Confianza en la propia fundación

El comportamiento del kit en el subconjunto verificado está cubierto por 35 pruebas
sintéticas/de repositorio más 3 pruebas opt-in con juego real (omitidas cuando `UNI2_GAME_DIR` no
está definido), totalizando 38 pruebas, y ejecuciones reales registradas; la misma suite 0.3.0
también pasó con Python 3.13.5 de Windows bajo Wine 10 (E-008, E-009), mientras que las adiciones
0.4.0 se verifican en Linux (E-021). La completitud de las traducciones se valida mecánicamente; la
exactitud de la prosa depende de la revisión contra la fuente en inglés. El servidor MCP reutiliza
las mismas funciones probadas y añade pruebas de protocolo/recorrido de rutas/límites; las skills
son instrucciones validadas estructuralmente, no ejecutadas de forma independiente por un modelo en
CI. El principal riesgo residual ahora es **semántica y runtime**: la estructura se ha sondeado en
todo el build instalado, pero el significado de sprite/parte/`PRAS`/`PPTE`/`PGTE`, el uso en runtime
de `.ha6`/`.pal`/`fbxex`/`.img`, la sustitución de audio, la reproducción de repeticiones y la
aceptación de reconstrucción siguen en UNKNOWN sin pruebas controladas en el juego. Véase
[open-questions.md](open-questions.md) para el backlog y
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) para lo que significa
cada laguna al reconstruir recursos.
