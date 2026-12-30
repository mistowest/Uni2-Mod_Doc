# Estado de la investigación

Instantánea de la versión 0.4.0 (2026-12-30). Los hechos de UNI2-IM están fijados en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4); los del juego en la build de Steam `26038165`
(SHA-256 de `uni2.exe` `0c3e8642…ce4d2ba`). Los experimentos completos están en
[evidence-log.md](evidence-log.md).

## Resumen por área

| Área | Confianza | Qué está verificado | Qué no |
|---|---|---|---|
| Diseño del índice de archivo `d/` | **CONFIRMED** | Cabecera (64 B), carpetas (128 B), entradas (80 B en los 27 índices instalados; variante de 64 B en la fuente), ecuación exacta de tamaño, comprobación de existencia del archivo, reglas de búsqueda de nombre/entrada, desplazamientos de campos. Cabecera +8 es igual al tamaño del archivo/la suma de las entradas (27/27), carpeta +4 es el recuento acumulado de entradas (1,126/1,126), carpeta +8 sigue una recurrencia de desplazamiento acumulado (1,126/1,126), las carpetas son contiguas desde el desplazamiento 0 (E-010). | Significado pretendido de esos campos, `field0`/`field4` de entrada, y por qué ocurren las colisiones de sufijo. |
| Escáner y extracción de `d/` | **CONFIRMED** | Escaneo completo del `d/` instalado en Linux y en Python 3.13.5 de Windows bajo Wine 10: 27 índices, 1,126 carpetas, 20,188 entradas, cero errores/advertencias; la extracción de tres entradas reproduce tamaños y hashes declarados; ejemplo y escaneo MCP coinciden en ambos (E-003, E-004, E-008). | Casos límite de sistemas de archivos insensibles a mayúsculas de Windows nativo; archivos distintos de la build instalada. |
| Estructura de `PAniDataFile` (subconjunto PatReader) | **CONFIRMED** (subconjunto estructural) | Firma, desplazamiento del cuerpo `0x20`, `_STR`, patterns y etiquetas de sprite `P_ST`/`PANA`, parts `PPST`, atlas `PGST`/`PGNM`/`PGT2`, `_END`. Las **591/591** entradas `.pat` instaladas se analizaron en solo lectura con cero problemas: 78,422 patrones, 675,695 sprites, 93,938 partes, 911 atlas (E-011). Se relevaron `PANA` opcional (12 patrones sin nombre en 3 archivos), `PRAS` (1,772 apariciones), tamaños de referencia `PPTE`/`PGTE`, relación de tamaños `PPSS` (99.976%) y referencias de atlas. | Censo de frecuencia de etiquetas desconocidas; significado de etiquetas de sprite/part y `PRAS`/`PPTE`/`PGTE`; timing de animación; resolución de atlas compartidos para 64,891/88,082 referencias `PPTP` no nulas; 8 grupos atípicos de `PPSS` deduplicados. |
| RLE de atlas PAT | **CONFIRMED** | Decodificación de literales y de secuencias `0x00 value count`; salida rellenada con ceros; los 431 atlas RLE de los 591 archivos decodifican exactamente a `plainLen` bytes y consumen todo su flujo. | Codificador/ida y vuelta; flujos con bytes sobrantes; comportamiento para count 0 en todos los archivos. |
| Payloads DDS de atlas PAT | **CONFIRMED** | Cabecera DDS de 128 bytes + superficie; 911/911 atlas PAT tienen cabeceras DDS válidas (480 directos, 431 RLE); formatos numérico 21 (583), DXT5 (318), DXT1 (10) (E-011). | Decodificación de píxeles, escritura de DDS, uso de texturas en runtime. |
| Entradas `.dds` sueltas | **CONFIRMED** (estructura de cabecera/payload) | 2,809 archivos, 7,119,518,448 B: todos `DDS ` con cabecera de 124 bytes, formatos ARGB32 (1,856), DXT5 (488), DXT1 (443), DXT3 (22); el payload coincide con la superficie base o la cadena de mips en 2,809/2,809; los 15 archivos con mipmaps son todos assets de UI/sistema/idioma, ninguno en carpetas de escenario; distribución de `NVT3`/dword 72 registrada (E-016). | Semántica de `NVT3`/dword 72, uso de mipmaps, decodificación de píxeles; sin analizador de DDS sueltos en el kit. |
| `.ha6` | **UNKNOWN** (solo observaciones estructurales) | 143 archivos (18,944,168 B) comparten el prefijo de 49 bytes `Hantei6DataFile` con `_STR` 1000 y `PSTR`; presencia de etiquetas sin procesar (`PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `AFOF`, `FEND`, `AFED`, `ASED`, etc.); `CgImage.cpp` de UNI2-IM escanea `edit_chrNNN.ha6` buscando `PSTR`/`AFGX`/`AFOF` (E-019). | Gramática completa, significados de campos, otras etiquetas, comportamiento en runtime; sin analizador/herramientas. |
| `.pal` | **UNKNOWN** (solo observaciones estructurales) | 114 archivos, todos de 133,136 B, cabecera `(65535,1,0,130)`, 130 bloques × 1,024 B, 256 entradas RGBA/bloque con alfa 255, 29 grupos SHA-256, el RGB del bloque 0 coincide con las entradas `PLTE` de los 30 PNG `BasePals` (solo correlación); los PNG son indexados de 8 bits de 1,500×1,300 (E-014). Se auditaron las rutas de fuente de paletas/PNG de UNI2-IM; `PaletteFile.cpp` es el formato `.pal` propio de UNI2-IM. | Mapeo de slot/disfraz en runtime, protocolo de compartición de paletas, uso por el motor; sin analizador/herramientas. |
| Modelo de escenario `fbxex` (`bg.fbx.bin`) | **UNKNOWN** (solo observaciones estructurales) | 29 directorios de escenario (`bg001`–`bg028`, `bg090`) contienen `bg.fbx.bin`; los 29 se analizan con magic `fbxex` + 8 bytes de cabecera a cero + 4 bloques sin bytes finales; totales 691 texturas, 5,516 materiales, 6,634 nodos/registros de anime, 1,425,937 fotogramas de anime, 5,325 mallas, 2,562,679 vértices; recuentos/nombres/tipos/anime coinciden con `bg.fbx.json` en 29/29 (el hash float de material difiere solo por el redondeo decimal del JSON en 6 escenarios); 7 `.fbx` son FBX ASCII, no Kaydara binario (E-017). | Comportamiento de conversión/runtime; "28 escenarios instalados" de la wiki y reconstrucción byte a byte; sin analizador/herramientas. |
| Entradas `.img` | **CONFIRMED** (estructura de cabecera/payload) | 84 archivos (2,197,160 B), todos con cinco i32 LE `(0,7,2,dword3,dword4)`; el tamaño de payload `20 + dword3*dword4*4` coincide en 84/84; 81 en 27 directorios de escenario, 3 en `bg\bg65535`; la fuente `StageArchive.cpp` valida los primeros 8 bytes como magic (E-018). | Significado en runtime de los dwords de tamaño e interpretación de píxeles; sin analizador/herramientas. |
| Entradas `.cg` | **CONFIRMED** (estructura de cabecera/tabla) | 112 archivos (1,769,872,720 B), todos `BMP Cutter3`; 26,830 páginas, 22,628 imágenes (todas tipo 0, 8 bpp), 468,226 alineaciones (coordenadas/tamaños múltiplos de 32), 0 errores de análisis (E-012). | Significado/decodificación en runtime; sin analizador/herramientas. |
| Listas, CSV, TXT, otros datos | **CONFIRMED** (relevamiento) | 170 `.lst` (el recuento coincide con ranuras de nombre de 32 bytes para `.bmp` en 168/170), 1,785 `.csv` (codificaciones/familias de idioma/registros), 924 `.txt` (113 manifiestos de proyecto con 347 referencias que resuelven; 28 listas SE de personaje + 1 lista normal con 10,201 líneas / 5,794 atributos `file=`; solo claves agregadas de `bgm.txt`), 29 `bg.fbx.json`, 1,340 `.dat`, 56 `.bmp`, 12 `.png`, 43 `.ini`, 33 `.fnt` (E-013). | Semántica del cuerpo de `.lst`, campos de `.dat`/`.ini`, uso por el motor; sin analizadores del kit. |
| Entradas de audio y packs de sonido | **CONFIRMED** (contenedor/fuente) / **UNKNOWN** en runtime | 11,907 entradas `.wav`, todas RIFF/WAVE PCM tag 1, 48 kHz, 16 bits, mono 11,891 / estéreo 16, 0 errores de análisis, duración total 48,304.453 s (E-020). Auditoría de fuente de UNI2-IM de `SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp` y `ModFiles.cpp`. | Reglas exactas de sustitución/conversión/caché en runtime, metadatos de bucle, mezcla/decodificación; sin analizador/herramientas de audio. |
| Replays | **CONFIRMED** (envoltorio agregado) / **UNKNOWN** semántica interna | 918 archivos `.rep` (solo agregado): `UNI2IMRP` v3, tamaño de registro 31,368, bloque de nombre presente, deflate OK 918/918, versiones internas 101/100/0, magic de payload `MBTLReplayFile\0\0` 918/918; fuente `ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` (E-015). | Semántica de registros internos y comportamiento en runtime; sin analizador/herramientas; no se almacenaron muestras de replay ni identificadores de jugadores. |
| API nativa de add-on de UNI2-IM | **CONFIRMED** (fuente) | `UNI2_ADDON_API_VERSION 7u`, exports, campos de `Uni2AddonHost`, secuencia de carga, comprobaciones de contención. | Comportamiento en runtime de callbacks individuales; pruebas de ABI en Windows. |
| API Lua de UNI2-IM | **CONFIRMED** (registros en la fuente) | Tabla global `uni2`, funciones raíz y subtablas registradas en los archivos `LuaBindings*.cpp`. | Semántica de cada función; argumentos/retornos más allá de los nombres; discrepancias con la guía anotadas. |
| Módulos de funciones de UNI2-IM | **CONFIRMED** (fuente) | 14 claves de módulo, resúmenes, valores predeterminados de reparación, valores predeterminados de instalación limpia, activación por add-ons, semántica de congelamiento. | Efecto en runtime de cada módulo más allá del resumen del catálogo. |
| Manifiestos de UNI2-IM | **CONFIRMED** (fuente) | Claves y reglas de ID de `addon.ini`; claves y campos de lista de `mod.ini`; nombres y roles de archivos de manifiesto/catálogo. | Cómo se usan todos los campos en cada ruta de UI. |
| Capas de file-mod de UNI2-IM | **CONFIRMED** (fuente) | Orden de capas en `ModFiles::Rebuild`; raíces para Mods, Packs, caché de zip, archivos generados. | Verificación en runtime de cada capa; casos límite de normalización de rutas de Windows. |
| Asset packs de UNI2-IM | **CONFIRMED** (fuente) | Convenciones de directorio y orden de búsqueda de `BasePals`, `Patches`, `StageIcons`; siembra/escaneo en runtime de `Shaders`. PNG `BasePals` instalados inspeccionados estructuralmente (30 archivos indexados de 1,500×1,300). | Resultados renderizados reales; formatos binarios de archivos `.pack`; semántica de paletas en runtime. |
| Distribución/actualizaciones de UNI2-IM | **CONFIRMED** (fuente) | Formatos de manifiesto, flujo de catálogo, reglas de host confiable y checksum, allowlist/rollback del actualizador, scripts de empaquetado. | Comportamiento de red (redirecciones WinINet/TLS), límites de la API de GitHub, bloqueo de archivos de Windows, realidad de la atestación de release. |
| Afirmaciones de la comunidad | **UNSUPPORTED / UNKNOWN** | Pistas identificadas: Hantei-kun (`.pal`), inbirth.wiki.gg (galería de retratos), notas de formato de la wiki de UNI2-IM. Varias descripciones estructurales de la wiki se comprobaron de forma independiente en E-011–E-020 (véase D-12). | Hantei-kun y otras herramientas de la comunidad no se inspeccionaron; las afirmaciones de runtime siguen sin verificar. |
| Servidor MCP y Skills (este proyecto) | **CONFIRMED** (este proyecto) | Servidor MCP stdio local que expone 15 herramientas y recursos de solo lectura de `docs/`/`skills/`; cuatro skills `SKILL.md` validadas por `docs check`; pruebas de protocolo, límites y recorrido ejecutadas en subprocesos reales en Linux y en Python 3.13.5 de Windows bajo Wine 10 (E-007, E-008). | Sin conocimiento nuevo de formato, sin escritores, sin píxeles ni comportamiento en runtime; no probado en sesión GUI de MCP/OpenCode, Windows nativo ni runtime de UNI2-IM en el juego; texto de skills no evaluado por modelo. |
| Documentación localizada (este proyecto) | **CONFIRMED** (este proyecto) | Espejos completos en pt-BR y español de cada página bajo `docs/`, documentos de política raíz localizados (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) y copias de referencia de skills (`SKILL.pt-BR.md`, `SKILL.es.md`); completitud, texto no vacío y enlaces comprobados por `docs check` y pruebas (E-009). | Deriva de traducción tras futuras ediciones en inglés; sin revisión externa por hablante nativo ni comprobación automática de equivalencia semántica. |

## Cobertura del kit (verificada por pruebas y archivos reales)

| Capacidad | Comando | Estado |
|---|---|---|
| Escanear índices de `d/` | `uni2-mod-doc archive scan <d_dir>` | Implementado; verificado en el juego instalado (0 errores, 0 advertencias). |
| Inspeccionar un índice | `archive info`, `archive list` | Implementado; sintético + real. |
| Extraer una entrada de archivo | `archive extract`, `archive extract-path` | Implementado; verificado en 3 entradas reales; reglas seguras de sobrescritura/límites/ruta probadas. |
| Inspeccionar / validar `.pat` | `pat inspect`, `pat validate` | Implementado; verificado en 3 archivos reales y usado en solo lectura en los 591 archivos `.pat` instalados (0 problemas). Expone estado de `PANA` opcional, `PRAS` y `reference_size` de `PPTE`/`PGTE`. |
| Extraer DDS de atlas PAT | `pat extract-dds` | Implementado; verificado en 3 archivos reales (7 payloads DDS, 4 de RLE); 911/911 atlas PAT tenían cabeceras DDS válidas en el censo. |
| Decodificar RLE | `pat.rle_decode` | Implementado; probado con flujos sintéticos y reales; 431/431 atlas RLE completos en el censo. |
| Validación de registro | `registry list`, `registry validate` | Implementado; probado. |
| Comprobación de docs/higiene del repositorio | `docs check` | Implementado; probado; ahora también valida skills, presencia de `opencode.json` y traducciones completas en pt-BR/español con enlaces válidos. |
| Servidor MCP sobre stdio | `mcp serve --root .` | Implementado (0.2.0); 15 herramientas + recursos `uni2://docs/` y `uni2://skills/`; pruebas de protocolo por subproceso; 13 de solo lectura, 2 extractores con salida explícita; verificado en Linux y en Python 3.13.5 de Windows vía Wine 10 (E-008). |
| Agent Skills | `skills/<id>/SKILL.md` | Cuatro skills implementadas (0.2.0), con copias de referencia pt-BR/es (0.3.0); frontmatter/cuerpo validados por `docs check` y `tests/test_skills.py`; registradas vía `opencode.json`. |
| Traducciones de documentación | `docs/pt-BR/`, `docs/es/`, `*.pt-BR.md`, `*.es.md`, `SKILL.pt-BR.md`, `SKILL.es.md` | Espejos completos añadidos (0.3.0); completitud de traducciones y enlaces comprobados por `docs check` y pruebas. |
| Relevamientos estructurales (scripts externos) | no forman parte de la CLI | Relevamientos de solo lectura de 0.4.0 de todos los `.pat`, `.dds` sueltos, `.cg`, `.img`, `.ha6`, `.pal`, `.wav`, `.lst`/`.csv`/`.txt`, directorios de escenario fbxex, agregados de replays y tokens de cadena de `uni2.exe`; los scripts/resultados viven fuera del repositorio. |
| Escribir / reempaquetar / codificar / convertir | — | No implementado; condicionado (véase [ROADMAP.md](../../../ROADMAP.es.md)). |

## Cambios recientes en el estado

- **2026-12-30 (0.4.0):** Pasada completa de verificación/documentación. Censo de solo lectura de las
  591 entradas `.pat` (0 problemas) y extensiones del analizador para `PANA` opcional, `PRAS` y
  tamaños de referencia `PPTE`/`PGTE`; relevamientos de DDS sueltos (2,809), `.cg` (112), `.img` (84),
  `.ha6` (143), `.pal` (114) con PNG `BasePals` (30), `.wav` (11,907), entradas de texto/lista,
  modelos de escenario fbxex (29 directorios), agregados de replays (918) y tokens de `uni2.exe`;
  comprobaciones cruzadas de fuente en `DdsImage.cpp`, `CgImage.cpp`, `BasePals.cpp`/`PngPalette.cpp`,
  `StageArchive.cpp`, escritores/lectores de fbxex, código de listas de audio/packs de sonido y
  código de replay. No se añadieron escritores ni afirmaciones de runtime; los formatos desconocidos
  siguen siendo UNKNOWN/sin herramientas.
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

El comportamiento del kit en el subconjunto verificado está cubierto por 35 pruebas sintéticas/de
repositorio más 3 pruebas opcionales con el juego real (omitidas cuando `UNI2_GAME_DIR` no está
definido), para 38 pruebas en total, y ejecuciones registradas con archivos reales; la misma suite de
0.3.0 también pasó con Python 3.13.5 de Windows bajo Wine 10 (E-008, E-009), mientras que las
adiciones de 0.4.0 se verifican en Linux (E-021). La completitud de las traducciones se valida
mecánicamente; la exactitud del texto depende de revisión contra la fuente en inglés. El servidor MCP
reutiliza las mismas funciones probadas y añade pruebas de protocolo/recorrido/límites; las skills son
instrucciones validadas estructuralmente, no ejecutadas de forma independiente por un modelo en la CI.
El principal riesgo residual es ahora la **semántica y el runtime**: la estructura se relevó en la
build instalada, pero el significado de sprite/part/`PRAS`/`PPTE`/`PGTE`, el uso en runtime de
`.ha6`/`.pal`/`fbxex`/`.img`, la sustitución de audio, la reproducción de replays y la aceptación de
reconstrucción siguen siendo UNKNOWN sin pruebas controladas en el juego. Véase
[open-questions.md](open-questions.md) para el backlog y
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md) para lo que cada carencia
significa al reconstruir recursos.
