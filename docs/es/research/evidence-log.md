# Registro de evidencia

Registro fechado de los experimentos detrás de las afirmaciones CONFIRMED y STRONGLY SUPPORTED de
este repositorio. Las entradas se identifican mediante hash; las salidas extraídas nunca se envían
al repositorio. Rutas como `/tmp/opencode/verify` son directorios de trabajo temporales en la máquina
de investigación.

Entorno: host Linux, Python 3.13.5, `uni2-mod-doc` 0.1.0 (E-001–E-006) / 0.2.0 (E-007–E-008) /
0.3.0 (E-009) / 0.4.0 (E-010–E-021), fuente de UNI2-IM en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4), instalación de Steam de la app `2076010`.
Los scripts de sondeo de solo lectura y los resultados JSON brutos de 0.4.0 viven fuera del
repositorio; aquí solo se registran recuentos agregados, hashes y rutas necesarias como evidencia.
No se envían al repositorio assets del juego ni identificadores de jugador.

---

## E-001 — Instantánea de la fuente de UNI2-IM (2026-12-30)

- Fuente: `Zanaylo/UNI2-Improvement-Mod`, commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
  (2026-12-27). Macros de versión: `UNI2_IM_VERSION_MAJOR 1`, `MINOR 1`, `PATCH 4`
  (`src/Core/info.h:4-8`).
- Licencia: GPL-3.0. Referencia de solo lectura; ningún código copiado a este repositorio MIT.
- Constantes de juego soportadas: `UNI2_IM_SUPPORTED_GAME_VERSION "Ver.0.10.0"`, stamp `0x6ad1f4af`,
  tamaño de imagen `0x44e5000` (`src/Core/info.h:17-19`).
- Hechos clave de código registrados con citas en
  [improvement-mod/overview.md](../improvement-mod/overview.md) y páginas relacionadas:
  - Lector de índice de archivo: `src/Game/Files/GameArchive.cpp:13-23` (tamaños y límites), `:62-74`
    (ecuación exacta de tamaño), `:130-200` (aceptación de índice y lectura de entrada), `:227-249`
    (búsqueda exacta y después por sufijo), `:284-322` (ruta de lectura).
  - Lector de PAT: `src/Screens/PatReader.cpp:7` (cuerpo `0x20`), `:14-17` (conjuntos de etiquetas),
    `:25-46` (resincronización), `:81-102` (tamaños de superficie), `:104-137` (RLE), `:139-211`
    (atlas), `:213-299` (partes), `:301-350` (etiquetas de sprite), `:352-409` (patrones),
    `:411-422` (bucle de patrones), `:436-461` (recorrido de nivel superior).
  - API nativa: `src/Addons/AddonApi.h:6-8` (versión 7, nombres de export), `:86-...` (struct del
    host); `src/Addons/AddonManager.cpp:784` (`host.apiVersion`), `:976-1013` (carga nativa),
    `:1017-1020` (raíz de Addons), `:1022-1044` (activación de módulos antes del congelamiento).
  - Módulos: `src/Core/Config/FeatureCatalog.cpp:5-20` (14 entradas);
    `src/Core/Config/settings.def:285-298` (valores predeterminados de reparación);
    `src/Core/Config/default_ini.h:208-223` (valores predeterminados limpios, todos 1);
    `src/Core/Config/Features.cpp:60-82` (congelamiento y activación transitoria).
  - Manifiestos: `src/Addons/AddonManifest.cpp:34-71,75-138`; `src/Game/Files/ModManifest.cpp:27-44`
    y siguientes.
  - Bindings Lua: `src/Addons/LuaBindingsCore.cpp:1355-1493`; `LuaBindingsMedia.cpp:730-813`;
    `LuaBindingsUi.cpp:569-623`; `LuaBindingsRml.cpp:257-282`; `LuaBindingsSocket.cpp:50-60`;
    `LuaBindingsMissions.cpp:169-181`; `LuaBindingsTraining.cpp:357-373`.
  - Consumidores de assets: `src/Game/Customize/BasePals.cpp:16-19,87-106`;
    `src/Game/Patches/BundledPack.cpp:38-50,107-123`; `src/Game/Stages/StageIcons.cpp:21-30,91-100`;
    `src/D3D9/Post/BundledShaders.cpp:39-50,110-124`; `src/Core/utils.cpp:133-156`.
  - Distribución: `src/Addons/AddonUpdateCheck.cpp:42-45,791-804,819-821`;
    `tools/package_addons.ps1:41-91`; `tools/package.ps1:65-118`; `addons/catalog.json`.
- **Confianza:** CONFIRMED (lectura de la fuente).

---

## E-002 — Metadatos de la instalación del juego (2026-12-30)

| Elemento | Valor |
|---|---|
| App / manifiesto de Steam | `2076010` / `appmanifest_2076010.acf` |
| `buildid` | `26038165` |
| `StateFlags` | `4` |
| `SizeOnDisk` | `16,468,879,529` bytes |
| Tamaño de `uni2.exe` | `6,921,216` bytes |
| SHA-256 de `uni2.exe` | `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba` |
| PE machine | `0x14c` (x86) |
| PE TimeDateStamp | `0x6ad1f4af` |
| PE SizeOfImage | `0x44e5000` |

TimeDateStamp y SizeOfImage coinciden con las constantes soportadas de UNI2-IM para "Ver.0.10.0"
(`src/Core/info.h:17-19`). El ejecutable en disco es pequeño porque los recursos del juego viven en
`d/`; esto no es una discrepancia.

Listado de la raíz del juego en el momento de la investigación: `Movie`, `Save`, `UNI2-IM` (estado
del mod instalado), `UNI2IMUpdater.exe`, `UNI2IMUpdater.exe.old`, `UNI2ModLoader.exe`, `d`,
`dinput8.dll`, `opencode.json`, `steam_api.dll`, `uni2.exe`. No hay un directorio `bg` suelto en la
raíz; los archivos de escenario son entradas de archivo (véase E-003).

**Confianza:** CONFIRMED (juego).

---

## E-003 — Inventario de `d/` y validación de índices (2026-12-30)

Comando:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc archive scan "/path/to/game/d" --json
```

Resultado en la instalación de investigación:

| Métrica | Valor |
|---|---|
| Archivos en `d/` | 111 |
| Bytes totales en `d/` | 16,262,962,472 |
| Índices encontrados | 27 |
| Índices válidos | 27 |
| Archivos que no son índice omitidos | 84 |
| Carpetas | 1,126 |
| Entradas | 20,188 |
| Bytes declarados de las entradas | 16,092,311,770 |
| Tamaños de registro de entrada observados | `[80]` |
| Rango de tamaño de archivo de índice | 272 – 574,128 bytes |
| Errores | ninguno |
| Advertencias | ninguna |

Todos los archivos referenciados existen, cada entrada está dentro de los límites de su archivo y
cada índice satisface la ecuación exacta de tamaño `64 + folders*128 + files*entry_size`. El formato
de línea de log de UNI2-IM ("GameArchive: 1126 folder(s) across 27 archive(s)") concuerda con estos
recuentos.

Recuentos de entradas por carpeta de nivel superior (primer segmento de ruta):

| Carpeta | Entradas | Carpeta | Entradas |
|---|---:|---|---:|
| `se` | 11,908 | `___S_Chinese` | 318 |
| `grpdat` | 3,196 | `___T_Chinese` | 297 |
| `BattleRes` | 1,037 | `___Korean` | 289 |
| `bg` | 899 | `___German` | 264 |
| `data` | 773 | `___Spanish` | 264 |
| `___Italian` | 264 | `___French` | 264 |

Otras carpetas de nivel superior vistas: árboles de idioma (`___*`), `System` (98), `Shader` (25),
`script` (17), `DLC` (14), `Bgm` (1), `Movie` (1).

Entradas por extensión (sin distinguir mayúsculas/minúsculas, minúsculas):

| Extensión | Recuento | Extensión | Recuento | Extensión | Recuento |
|---|---:|---|---:|---|---:|
| `.wav` | 11,907 | `.pat` | 591 | `.bin` | 29 |
| `.dds` | 2,809 | `.lst` | 170 | `.json` | 29 |
| `.csv` | 1,785 | `.ha6` | 143 | `.png` | 12 |
| `.dat` | 1,340 | `.pal` | 114 | `.fbx` | 7 |
| `.txt` | 924 | `.cg` | 112 | | |
| | | `.img` | 84 | | |
| | | `.bmp` | 56 | | |
| | | `.ini` | 43 | | |
| | | `.fnt` | 33 | | |

Observaciones registradas sin interpretación:

- Cada registro de entrada en los índices instalados tiene su primer campo de 32 bits (`field0`)
  igual a 0.
- El segundo campo (`field4`) suele ser igual a un tamaño de superficie DDS (por ejemplo
  `4,194,432` aparece 706 veces, `262,272` aparece 180 veces). Su significado no está verificado.
- El tercer dword de la cabecera y los dos dwords desconocidos de cada registro de carpeta varían;
  no se interpretan.
- Los nombres de entrada relacionados con escenarios encontrados en los archivos incluyen
  `bg.fbx.bin`, `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` y
  `BgList_str.txt`. Las siete entradas `.fbx` están en `bg\bg020`, `bg\bg021`, `bg\bg022`,
  `bg\bg023`, `bg\bg027`, `bg\bg028` y `bg\bg090`.

**Confianza:** CONFIRMED (juego) para diseño y recuentos; UNKNOWN para los campos no interpretados.

---

## E-004 — Tres archivos `PAniDataFile` (`.pat`) reales (2026-12-30)

Las entradas se localizaron mediante el escaneo de `d/` se extrajeron en solo lectura a
`/tmp/opencode/verify`:

| Archivo | Archivo de índice | Archivo referenciado | Carpeta | Desplazamiento | Tamaño |
|---|---|---|---|---|---:|---:|
| `sys_combo00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\System` | `0x376d1143` | 550,550 |
| `round_d00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\Announce` | `0x0` | 8,883,349 |
| `round_tutorial00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\Announce` | `0x8f8d15` | 1,107,989 |

La extracción (`archive extract-path ... --force`) reprodujo cada tamaño declarado; SHA-256 de los
archivos extraídos:

| Archivo | SHA-256 |
|---|---|
| `sys_combo00.pat` | `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2` |
| `round_d00.pat` | `fdd166956752c036f3a66ac13310dc422df8be19a971af55bea1259646228cc0` |
| `round_tutorial00.pat` | `40dee8723cea1e6fa4ca966f9f216657b955e9c5eb8d958f3087794bb964ceed` |

Validación estructural (`pat validate` y `pat inspect --json`): los tres archivos tienen la firma
`PAniDataFile` en 0, `_STR` en `0x20`, `_END` como últimos 4 bytes, cero bytes finales y cero
problemas.

| Archivo | Patrones | Sprites | Partes | Atlas | Partes que referencian un ID de atlas ausente como `PGST` en el archivo | Nombres de parte vacíos |
|---|---:|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 198 | 3 | 9 | 0 |
| `round_d00.pat` | 322 | 5,391 | 219 | 3 | 12 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 37 | 1 | 8 | 1 |

No se encontraron nombres de patrón duplicados; todos los sprites referencian IDs de parte
existentes. La observación de atlas ausente se registra, no se trata como advertencia: las partes
pueden referenciar IDs de atlas que no están definidos como bloques `PGST` en el mismo archivo
(probablemente IDs de atlas compartidos/globales, no verificado).

Detalles de los atlas:

| Archivo | ID del atlas | Nombre `PGNM` | Dimensiones | Formato | Almacenamiento | Empaquetado | Simple / flujo | Bytes DDS | SHA-256 DDS |
|---:|---|---|---|---|---|---:|---:|---:|---|
| `sys_combo00.pat` | 0 | `sys_combo00.dds` | 256×256 | 21 | RLE | 111,339 | 262,272 / 111,323 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | `sys_combo03.dds` | 256×256 | 21 | RLE | 70,974 | 262,272 / 70,958 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | `sys_combo02.dds` | 256×256 | 21 | RLE | 200,902 | 262,272 / 200,886 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | `round_c00.dds` | 1024×1024 | 21 | directo | 4,194,432 | 4,194,432 / — | 4,194,432 | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | `round_c01.dds` | 1024×1024 | 21 | directo | 4,194,432 | 4,194,432 / — | 4,194,432 | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | `rc_tsubu00.dds` | 256×256 | DXT5 | RLE | 57,627 | 65,664 / 57,611 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | `round_t00.dds` | 512×512 | 21 | directo | 1,048,704 | 1,048,704 / — | 1,048,704 | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Notas:

- "Empaquetado" es el dword en `PGT2+4`. Para atlas directos es igual a `surface + 128` (por
  ejemplo 4,194,432 = 128 + 4,194,304). Para atlas RLE, la longitud de flujo declarada en `PGT2+36`
  es 16 bytes menor que el valor empaquetado en los cuatro casos observados (por ejemplo 111,323
  frente a 111,339); `PatReader` lee `PGT2+36` como longitud del flujo. Esto se registra como
  observado.
- Resultados de decodificación RLE: los cuatro flujos produjeron exactamente `plainLen` bytes
  (262,272 o 65,664), consumieron todo el flujo declarado (consumido == longitud declarada) y
  comenzaron con una cabecera DDS válida. No se encontró ningún flujo RLE incompleto.
- Campos de cabecera DDS observados:
  - Formato 21 (ARGB): bytes 0–3 `DDS `, `dwSize` 124, `dwFlags` `0x1007`, `dwHeight`/`dwWidth`
    iguales a los del atlas, pitch igual al ancho, `ddspf.dwSize` 32, `ddspf.dwFlags` `0x41`,
    `dwRGBBitCount` 32, máscaras R `0x00ff0000`, G `0x0000ff00`, B `0x000000ff`, A `0xff000000`,
    `dwCaps` `0x1002`.
  - DXT5: `ddspf.dwFlags` `0x4`, fourCC `DXT5`, `dwCaps` `0x1000`.
- `pat extract-dds` también se ejecutó en directorios `/tmp/opencode/...`; los archivos extraídos
  son assets del juego y no se envían al repositorio.

**Confianza:** CONFIRMED (juego + fuente) para el subconjunto estructural y payloads RLE/DDS.

---

## E-005 — Comprobación cruzada del comportamiento de `PatReader.cpp` (2026-12-30)

Lectura de la fuente de `src/Screens/PatReader.cpp` en el commit fijado, comparada con E-004:

- El cuerpo comienza en `0x20` (`kBody`, línea 7). Etiquetas de nivel superior `P_ST`, `PPST`,
  `PGST`, `VEST`, `_END` (línea 14); etiquetas de recorte líneas 15–16; etiquetas de atlas línea 17.
- Tamaños de superficie (líneas 81–102): tamaños de bloque `DXT5` y `DXT1`; formatos numéricos
  21/22 → 4 bytes por píxel; 23/25/26 → 2 bytes por píxel; cualquier otro → 0 (sin DDS).
- RLE (líneas 104–137): salida rellenada con ceros hasta `size`; byte distinto de cero es literal;
  `0x00` exige dos bytes más dentro tanto del flujo como del archivo (`value`, `count`), si no el
  bucle se rompe; count se limita al espacio restante.
- Atlas (líneas 139–211): `PGNM` omitido como `4 + 0x20`; etiquetas desconocidas omitidas con
  `+= 8`; `PGT2` lee empaquetado en +4, ancho en +8, alto en +12, formato en +16; directo cuando
  `packed == surface + 128`, datos en `PGT2 + 28`; si no, longitud de flujo en +36, longitud simple
  en +40, datos en +44; RLE decodificado solo cuando `128 < plainLen <= 64 MiB`; el atlas se añade
  al documento solo si el buffer DDS decodificado no está vacío; la resincronización empieza en
  `streamAt + streamLen` (o la posición actual) usando el conjunto de etiquetas de atlas.
- Nuestro analizador añade comprobaciones ausentes en `PatReader`: seguimiento de finalización/
  consumo de RLE, validación de cabecera DDS, consistencia de dimensión y tamaño, `_END` ausente,
  bytes finales y la lista de problemas estructurales. Estas adiciones no cambian qué bytes se
  decodifican o extraen.

**Confianza:** CONFIRMED (fuente).

---

## E-006 — Suite de pruebas del kit en 0.1.0 (2026-12-30)

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` ejecuta 23 pruebas: 21 pruebas
  sintéticas de archivo/PAT/RLE/CLI/registro/docs pasan y 2 pruebas opcionales de juego real se
  omiten cuando `UNI2_GAME_DIR` no está definido.
- Las fixtures sintéticas en `tests/fixtures.py` construyen índices con registros de 80 y 64 bytes y
  archivos PAT mínimos con atlas directos y RLE; no se usan datos del juego en la suite versionada.
- Las pruebas opcionales de juego real (`tests/test_real_game.py`) solo se ejecutan cuando
  `UNI2_GAME_DIR` apunta a un directorio `d/`. Ejecutadas contra la instalación de investigación con
  `UNI2_GAME_DIR=".../d" PYTHONPATH=src python3 -m unittest tests.test_real_game -v`, ambas pasan:
  el escaneo informa 27 índices / 1,126 carpetas / 20,188 entradas sin errores, y
  `grpdat\System\sys_combo00.pat` se extrae a un directorio temporal, se valida y sus tres payloads
  DDS de atlas se extraen y eliminan junto con el directorio temporal.
- `examples/inspect_installation.py <d_dir>` realiza el mismo escaneo de solo lectura, extracción
  temporal de `.pat` y resumen de PAT, y elimina el directorio temporal.
- `PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .` y
  `PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .` pasan en el árbol publicado.
- GitHub Actions CI (`https://github.com/mistowest/Uni2-Mod_Doc/actions/runs/52789483616`) terminó
  correctamente en Python 3.11, 3.12 y 3.13 (suite de pruebas, validación de registro, docs check
  y prueba rápida de CLI). `tests/test_real_game.py` se omite en CI porque `UNI2_GAME_DIR` no está
  definido; se ejecutó con éxito en la instalación de investigación como se indica arriba.

**Confianza:** CONFIRMED (este proyecto).

---

## E-007 — Servidor MCP y Agent Skills en 0.2.0 (2026-12-30)

Alcance: solo nuevas superficies de integración de agentes. No se añadieron nuevos formatos de
juego, comportamiento de UNI2-IM ni afirmaciones de compatibilidad en runtime.

Comandos y resultados en el árbol de investigación:

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **30 pruebas**: 28 pruebas
  sintéticas y de repositorio pasan; 2 pruebas opcionales de juego real se omiten cuando
  `UNI2_GAME_DIR` no está definido.
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → las
  **30 pruebas pasan**, confirmando que la refactorización compartida de `inspect_index_file` no
  cambió `archive info` ni los resultados de escaneo/extracción del juego real de E-003/E-004.
- `PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .` → `docs check OK` (ahora también
  valida la presencia de `opencode.json` y las cuatro skills).
- `PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .` → `registry OK`.
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.2.0`.

Prueba rápida MCP stdio (JSON-RPC delimitado por líneas por tubería, `mcp serve --root .`):

- `initialize` con protocolo `2025-06-18` devolvió `serverInfo` `{"name":"uni2-mod-doc",
  "version":"0.2.0"}`, `capabilities.tools.listChanged=false`,
  `capabilities.resources.subscribe=false` e instrucciones de solo lectura/manejo de assets.
- `ping` devolvió `{}`; `tools/call` para `docs_search` devolvió `isError: false` con contenido de
  texto JSON; stdout contenía solo líneas de protocolo y ningún diagnóstico.
- `tools/list` devuelve 15 herramientas: `archive_scan`, `archive_index_info`, `archive_list_folders`,
  `archive_list_entries`, `archive_extract_path`, `pat_inspect`, `pat_validate`,
  `pat_extract_dds`, `registry_list`, `registry_get`, `registry_validate`, `docs_list`,
  `docs_search`, `docs_read`, `docs_check`.

Cobertura automatizada añadida (`tests/test_mcp.py`, `tests/test_skills.py`):

- Handshake real de subproceso `mcp serve`, notificaciones (sin respuesta), `ping`, fallback de
  protocolo a `2025-06-18` para una revisión solicitada no soportada, esquemas/anotaciones de
  `tools/list`, `resources/list` y `resources/read`, `resources/templates/list` vacío.
- Errores de protocolo: método desconocido `-32601`, JSON malformado `-32700`, herramienta/argumento/
  tipo/fuera de rango/argumento ausente desconocido `-32602`, recurso desconocido/excluido `-32002`.
- Las 15 herramientas ejecutadas de extremo a extremo: fixture sintética de archivo (1 índice,
  2 carpetas, 2 entradas) para scan/index_info/listado paginado de carpetas+entradas/extract_path;
  PAT sintético extraído para validate/inspect con límites de detalles/extract_dds; herramientas de
  registro y docs del repositorio; `docs_check` devuelve `ok: true`.
- Seguridad: salida existente rechazada salvo `force: true`; PAT inválido rechazado para extracción
  de DDS; recorrido en docs/recurso, rutas no Markdown y ocultas/excluidas rechazadas; mensaje stdio
  demasiado grande rechazado con `-32600` y el mensaje siguiente aún procesado; stderr vacío en las
  pruebas de subproceso.
- Skills: cuatro directorios en `skills/` con `SKILL.md`, IDs kebab-case derivados de la ruta,
  frontmatter `name`/`description`, cuerpos no vacíos, enlaces relativos comprobados; `opencode.json`
  declara `"skills": ["./skills"]`; skills sintéticas malformadas producen los códigos de error
  esperados.

Convenciones de protocolo/agente comprobadas en `https://opencode.ai/docs/skills` (consultado el
2026-12-30): los IDs de skill se derivan de la ruta y se recomiendan en kebab-case minúsculo; el
`description` del frontmatter es lo que hace descubrible una skill; las skills en formato de
directorio usan `<source>/<id>/SKILL.md`; las fuentes adicionales se añaden mediante el array
`skills` en `opencode.json`. La configuración MCP de OpenCode (`mcp.servers`, `type: "local"`, array
de comando, `cwd` opcional, `environment`, `protocol: "legacy"`) se usó en los ejemplos
documentados; `protocol: "legacy"` selecciona el handshake clásico implementado aquí.

Límites: no se ejecutó ningún cliente MCP con GUI ni sesión de OpenCode; el texto de las skills no se
evaluó contra un modelo en CI; las rutas y el comportamiento de runtime específicos de Windows siguen
sin probar; el servidor no añade conocimiento de formato, escritores ni decodificación de píxeles.

GitHub Actions CI (`https://github.com/mistowest/Uni2-Mod_Doc/actions/runs/52792298162`, commit
`19d1bc4`) terminó correctamente en Python 3.11, 3.12 y 3.13 (suite de 30 pruebas con pruebas de
juego real omitidas porque `UNI2_GAME_DIR` no está definido, `registry validate`, `docs check`,
prueba rápida de CLI y prueba rápida MCP stdio comprobando `serverInfo.name == "uni2-mod-doc"` y 15
herramientas).

**Confianza:** CONFIRMED (este proyecto) para ejecuciones locales; la interoperabilidad de cliente de
agente con GUI es **EXPERIMENTAL/UNKNOWN** más allá de las pruebas de protocolo anteriores.

---

## E-008 — Verificación de Python de Windows bajo Wine (2026-12-30)

Alcance: ejecutar el mismo kit, CLI, pruebas de juego real y comprobaciones MCP stdio desde un
intérprete Python de Windows bajo Wine, sin iniciar ni modificar el juego.

Entorno:

- Host: Linux (misma máquina que E-001–E-007), Wine 10.0 del sistema (`wine-10.0`, Debian
  `10.0~repack-6`), prefijo temporal de 64 bits `WINEPREFIX=/tmp/opencode/wineprefix`,
  `WINEARCH=win64`, `WINEDEBUG=-all`. La sesión Steam/GE-Proton en ejecución y los archivos del juego
  quedaron intactos.
- Intérprete: ZIP embebible oficial de Python 3.13.5 amd64 de python.org, descomprimido en
  `/tmp/opencode/winpy/py313` (SHA-256 del archivo
  `7d2650fd9d1b9d002d4a315d5f354247fd6a44f30517c7ef577b08f57a0fb6d9`). Versión informada:
  `3.13.5 (tags/v3.13.5:6cb20a2, Jun 11 2025, 16:15:46) [MSC v.1943 64 bit (AMD64)]`;
  plataforma `win32` / `Windows 10`.
- Se accedió a los archivos del juego en solo lectura mediante la unidad `Z:` de Wine:
  `Z:\home\mrwest\.local\share\Steam\steamapps\common\UNDER NIGHT IN-BIRTH II Sys Celes\d`.

Comandos y resultados (ejecutados desde la raíz del repositorio):

- `wine python.exe -m unittest discover -s tests -t . -v` (sin `UNI2_GAME_DIR`) → **30 pruebas**,
  28 pruebas sintéticas/de repositorio pasan, 2 pruebas opcionales de juego real se omiten, `OK`
  (3.887 s).
- `UNI2_GAME_DIR='Z:\home\mrwest\...\UNDER NIGHT IN-BIRTH II Sys Celes\d' wine python.exe -m
  unittest discover -s tests -t . -v` → **30 pruebas, todas pasan**, `OK` (5.175 s). Esto cubre
  `test_mcp.py` (subproceso stdio real de Windows), `test_skills.py`, pruebas sintéticas de
  archivo/PAT y las dos pruebas de juego real (escaneo de la instalación y extracción/validación/
  extracción DDS de `sys_combo00.pat`) usando API de rutas de Windows bajo Wine.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.2.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 archivos, 27/27 índices
  válidos, 1,126 carpetas, 20,188 entradas; extraído `grpdat\System\sys_combo00.pat` (550,550 bytes,
  SHA-256 `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 patrones, 2,082
  sprites, 198 partes, 3 atlas RLE, 0 problemas — idéntico a los resultados Linux.
- Driver Python de Windows lanzando `sys.executable -m uni2_mod_doc mcp serve --root Z:\...\Uni2-Mod_Doc`:
  `initialize` devolvió `serverInfo` `{"name":"uni2-mod-doc","version":"0.2.0"}`, 15 herramientas,
  `archive_scan` en el `d/` real devolvió `ok`, 27 índices, 1,126 carpetas, 20,188 entradas, sin
  errores/avisos; `docs_check` y `registry_validate` devolvieron `ok: true`; `ping` devolvió `{}`;
  stderr vacío.
- Observación de solo lectura durante la verificación: el último log de la sesión de UNI2-IM en esta
  máquina informa `UNI2 Improvement Mod 1.1.4 starting, loaded as DINPUT8.dll`, entorno
  `Wine/Proton 11.0 on Linux`, y `CodeSignatures: 306 of 306 game functions verified`. Esto es una
  observación de la sesión del juego en ejecución del usuario, **no** una prueba controlada de
  add-ons, File Mods o comportamiento de módulos.

Seguridad: el listado de archivos con nombre, tamaño y mtime del `d/` del juego (111 archivos) fue
idéntico antes y después de las ejecuciones Linux y Wine; todas las pruebas de extracción escribieron
en directorios temporales del prefijo Wine o en `/tmp` del host, y el árbol de trabajo del repositorio
permaneció limpio.

Límites: Wine no es Windows nativo; no se realizó ninguna ejecución en Windows nativo, ningún cliente
MCP/OpenCode con GUI, ningún lanzamiento del juego, ninguna prueba en juego de add-on/File Mod de
UNI2-IM y ninguna ejecución en Python de Windows de 32 bits. `test_real_game.py` y la prueba rápida
MCP solo leen archivos del juego.

**Confianza:** CONFIRMED (este proyecto, Python 3.13.5 de Windows en Wine 10) para las ejecuciones
de kit/CLI/MCP anteriores; Windows nativo y el comportamiento del runtime de UNI2-IM en el juego siguen
**UNKNOWN/untested**.

---

## E-009 — Espejos completos de documentación en pt-BR y español (2026-12-30)

Alcance: documentación localizada completa, documentos de política de la raíz, copias de referencia
de skills, comprobaciones automatizadas de traducción y verificación en Linux y Windows/Wine. No se
añaden nuevos conocimientos de formato ni de runtime.

Contenido completado:

- Las 39 páginas en inglés de `docs/` tienen espejo en la misma ruta relativa bajo `docs/pt-BR/` y
  `docs/es/` (39 páginas por idioma), preservando encabezados, bloques de código, comandos, rutas,
  hashes y etiquetas de confianza.
- Diez archivos localizados en la raíz: `README.pt-BR.md` / `README.es.md` correspondientes al
  README inglés de 0.3.0, más copias `.pt-BR.md` y `.es.md` de `CONTRIBUTING`, `SECURITY`,
  `ROADMAP` y `CHANGELOG`.
- Ocho traducciones de referencia de skills: `SKILL.pt-BR.md` y `SKILL.es.md` para cada una de las
  cuatro skills; el `SKILL.md` en inglés sigue siendo el archivo canónico cargado por los agentes.
- `check_translations`, `check_skills` y `check_links` exigen espejos de la raíz, espejo de cada
  página en inglés, ausencia de docs localizados huérfanos, texto traducido no vacío/no idéntico,
  copias de skills y enlaces relativos. `tests/test_translations.py` añade cuatro pruebas; las rutas
  de diagnóstico se normalizan con separadores POSIX `/` para que los resultados de Windows
  coincidan con Linux.

Comandos y resultados en Linux (Python 3.13.5):

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34 pruebas**: 32 pruebas
  sintéticas/de repositorio pasan, 2 pruebas opcionales de juego real se omiten, `OK` (0.623 s).
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34
  pruebas, todas pasan**, `OK` (0.916 s).
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`;
  `python3 -m compileall -q src tests examples` sin errores; los 9 archivos JSON de
  `schemas/resource-formats/` más `opencode.json` se analizan correctamente.
- Prueba rápida MCP stdio (`mcp serve --root .`): `initialize` devolvió versión `0.3.0` y 15
  herramientas; `archive_scan` en el `d/` real devolvió 27/27 índices válidos, 1,126 carpetas,
  20,188 entradas y sin errores/avisos; `docs_search`/`docs_read` resolvieron docs en inglés y
  localizados; `resources/read` devolvió `uni2://docs/es/README.md` y
  `uni2://skills/uni2-pat-inspection/SKILL.es.md`; `docs_check` y `registry_validate` devolvieron
  `ok: true`; `ping` devolvió `{}`; stderr vacío.

Python 3.13.5 de Windows bajo Wine 10 (mismo entorno que E-008):

- `wine python.exe -m unittest discover -s tests -t . -v` sin `UNI2_GAME_DIR` → **34 pruebas**, 32
  pruebas sintéticas/de repositorio pasan, 2 pruebas de juego real se omiten, `OK` (6.887 s).
- El mismo comando con `UNI2_GAME_DIR` apuntando al `d/` del juego en `Z:` de solo lectura → **34
  pruebas, todas pasan**, `OK` (8.080 s), incluidas MCP stdio en subproceso real de Windows,
  comprobaciones de traducción/skills y las dos pruebas de juego real.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`; `docs check --root .` →
  `docs check OK`; `registry validate --root .` → `registry OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 archivos, 27/27 índices
  válidos, 1,126 carpetas, 20,188 entradas; extraído `grpdat\System\sys_combo00.pat` (550,550 bytes,
  SHA-256 `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 patrones, 2,082
  sprites, 198 partes, 3 atlas RLE, 0 problemas.
- La prueba rápida MCP stdio de Windows devolvió versión `0.3.0`, 15 herramientas, los mismos
  recuentos de `archive_scan` real 27/27, resultados localizados de `docs_read` y `resources/read`,
  `docs_check`/`registry_validate` `ok: true`, `ping` `{}` y stderr vacío.

Seguridad: el listado ordenado de los archivos de `d/` del juego (nombre, tamaño, mtime; 111
archivos) tuvo el mismo SHA-256
(`7f39e7253bed521e671fd4ebdf81585fe564a0936678ea7c4c3b48ed0889694f`) antes y después de las
ejecuciones Linux y Wine. Todas las pruebas de extracción escribieron en directorios temporales
fuera del repositorio y del directorio del juego.

Límites: las comprobaciones de traducción son mecánicas; no se realizó ninguna comprobación
automatizada de equivalencia semántica ni revisión externa por hablantes nativos, y el inglés sigue
siendo autoritativo. Wine no es Windows nativo; no se realizó ningún cliente MCP/OpenCode con GUI,
lanzamiento del juego ni prueba en runtime de UNI2-IM dentro del juego.

**Confianza:** CONFIRMED (este proyecto) para espejos completos, comprobaciones y ejecuciones de
prueba Linux/Windows-Wine anteriores; la equivalencia semántica de las traducciones más allá de las
comprobaciones estructurales/de enlaces no está verificada de forma independiente.

---

## E-010 — Correlaciones de los campos extra del índice de archivos (2026-12-30)

Alcance: análisis estadístico de solo lectura de los 27 archivos de índice instalados (1,126
carpetas, 20,188 entradas; véase E-003) mediante un script de investigación externo. Solo se
registraron relaciones agregadas; no se modificó ningún archivo del juego.

- El dword de cabecera en +8 es igual tanto al tamaño del archivo de archivo referenciado como a la
  suma de tamaños de entrada en 27/27 índices (rango 124 – 2,046,465,225 bytes).
- El dword de carpeta en +4 es igual al recuento acumulado de entradas anterior a esa carpeta en
  1,126/1,126 carpetas.
- El dword de carpeta en +8 sigue `u2[0] = 0; u2[i] = (u2[i-1] + start_offset_i) mod 2^32`, donde
  `start_offset_i` es la suma de tamaños de entrada en carpetas anteriores, en 1,126/1,126
  carpetas.
- Las regiones de entrada de carpeta son contiguas, sin huecos ni solapamientos en todos los
  índices; la primera carpeta empieza en el desplazamiento 0 del archivo en 27/27 índices.
- Grupos de carpetas exactamente duplicadas: 0. Grupos de colisión de sufijo: 210 (tamaños de grupo:
  2→4, 9→147, 10→2, 18→29, 29→28). Ocho árboles con prefijo de idioma (`___English` …
  `___T_Chinese`) tienen 73 carpetas cada uno. 1,239 nombres de archivo aparecen en más de una
  carpeta (más frecuente: `winmes.csv`, 224).
- `field0` de la entrada (siempre 0) y `field4` (a menudo un tamaño de superficie DDS) siguen sin
  interpretar.

**Confianza:** CONFIRMED (este proyecto) para las relaciones aritméticas y recuentos anteriores;
**UNKNOWN** para la semántica pretendida de los campos y el motivo de las colisiones de sufijo
(Q-12, Q-13).

---

## E-011 — Censo completo de `.pat` y extensiones del parser (2026-12-30)

Alcance: las 591 entradas `.pat` de archivo (1,689,309,167 bytes) se extrajeron de una en una a
memoria/almacenamiento temporal y se analizaron en solo lectura con el parser PAT del kit más las
extensiones 0.4.0 (`PANA` opcional, payload `PRAS`, tamaños de referencia `PPTE`/`PGTE`). Solo
recuentos agregados; no se envía contenido `.pat` al repositorio.

Totales del censo:

- 591/591 archivos analizados con **0 problemas**; 78,422 patrones, 675,695 sprites, 93,938 partes y
  911 atlas; 911/911 atlas tienen cabecera DDS válida; 480 atlas directos + 431 RLE; los 431 atlas
  RLE decodificaron exactamente a `plainLen` y consumieron su flujo.
- Formatos de atlas: numérico `21` = 583, `DXT5` = 318, `DXT1` = 10.
- 12 patrones sin nombre (sin `PANA`) en 3 archivos:
  - `data\_coloredit\edit_chr024.pat` (SHA-256
    `27efc5a85876c5efb6be0ce1c343131f7e9a13e12cafde1b07a772e77a5088dd`): 6 sin nombre de 728
    patrones, 556 partes, 2 atlas.
  - `data\_csel\csel_chr007.pat` y `grpdat\Network\new\avater\ava_chr007.pat` (idénticos byte a
    byte, SHA-256 `fb9803d4b4cf2e86aafdbddd4ade880c8a0f4743ac7729a8cf9423c7fa6d44fb`): 3 sin nombre
    cada uno de 725 patrones, 600 partes, 1 atlas.
- Payload `PRAS` (dos i32 en +4/+8): 1,772 apariciones — 882 en cada uno de
  `data\_coloredit\edit_chr027.pat` y `data\chr027\chr027.pat`, 4 en cada uno de
  `data\_coloredit\edit_chr020.pat` y `data\chr020\chr020.pat`. Pares de payload: `(0,-100)` 868,
  `(0,-200)` 852, `(0,-110)` 16, `(0,-10)` 8, `(0,-114)` 8, `(0,-115)` 8, `(0,-50)` 4,
  `(0,-55)` 4, `(0,-57)` 4.
- `PPTE` (tamaño de referencia de la parte, dos u16 en +4) presente en 93,938/93,938 partes; rango
  de dimensión 32–2,048, ninguna dimensión cero. Pares más frecuentes: 1024×1024 (56,672), 2048×2048
  (19,545), 512×512 (8,137), 2048×1024 (5,842), 512×256 (1,295), 1024×2048 (908), 1024×512 (733),
  256×256 (543), 128×128 (228). `PGTE` presente en 911/911 atlas; más frecuentes: 1024×1024 (298),
  512×256 (253), 512×512 (177), 256×256 (57), 2048×2048 (55), 128×128 (38), 2048×1024 (26).
- Nombres de patrón duplicados: 25 archivos, 150 apariciones extra. Referencias sprite→parte
  ausentes: 0. Referencias de atlas `PPTP` no nulas: 88,082, de las cuales 64,891 (73.67%) apuntan a
  un ID de atlas no embebido en el mismo archivo; 543 archivos tienen al menos una de esas
  referencias, 44 archivos tienen todas las referencias embebidas; se observaron 121 IDs de atlas
  ausentes distintos y 20 IDs presentes distintos.
- Relación de tamaño `PPSS`: `width == (PPUV.w * PPTE.width) // 256` y la fórmula equivalente para
  altura se cumplen para 93,915/93,938 partes (99.976%). Discrepancias: 14 anchura, 21 altura, 12
  ambas (23 partes en la unión; 8 grupos deduplicados). Solo IDs de parte afectados: 117, 120, 121,
  123, 124, 175, 390, 393, 756; rutas en `grpdat\CSel\csel00.pat` en los 8 árboles de idioma y base,
  archivos `data\_coloredit` / `data` para `chr012` (6 partes cada uno) y `chr019` (1 parte cada
  uno). Los nombres de patrón/parte no se reproducen intencionalmente.

Extensión del parser y pruebas:

- El parser del repositorio trata ahora `PANA` como opcional: cuando falta, registra un nombre
  vacío, `has_pana=false` y `counts.patterns_without_pana`, y continúa el recorrido estructural. El
  `PatReader.cpp` de UNI2-IM detiene todo el recorrido de patrones cuando falta `PANA`; esta es una
  extensión intencional, registrada en
  [doc-source-discrepancies.md](doc-source-discrepancies.md).
- `PRAS` se expone como `pras` (dos i32); los pares de 16 bits bajos de `PPTE`/`PGTE` se exponen como
  `reference_size` para partes y atlas. El significado en runtime de estos campos es **UNKNOWN**.
- Prueba sintética `test_optional_pana_pras_ppte_and_pgte`; prueba opt-in con juego real
  `test_edge_file_unnamed_patterns_and_reference_sizes` cubre `edit_chr024.pat`,
  `csel_chr007.pat`/`ava_chr007.pat` y `edit_chr027.pat` (882 `PRAS` con primer int 0).

**Confianza:** CONFIRMED (este proyecto) para el censo estructural y el comportamiento del parser;
**UNKNOWN** para el significado en runtime de `PRAS`, tamaños de referencia `PPTE`/`PGTE`, resolución
compartida de atlas y los 8 grupos atípicos de `PPSS`.

---

## E-012 — Sondeo `.cg` BMP Cutter3 (2026-12-30)

Alcance: las 112 entradas `.cg` de archivo (1,769,872,720 bytes; mín. 465,712, máx. 143,221,416),
análisis agregado de solo lectura; ninguna imagen ni paleta exportada al repositorio.

- Las 112 empiezan con la firma `BMP Cutter3`. El desplazamiento de la tabla de cabecera es
  `0x2014`; el recuento de páginas es `u32@0x2014`, el recuento de alineamientos `u32@0x201c`, el
  recuento de imágenes `u32@0x2020` (8212 decimal = `0x2014`).
- Familias: `_coloredit`/otras 28 archivos (19,959,448 B; 309 páginas, 133 imágenes, 4,394
  alineamientos), `_csel` 28 (34,572,440 B; 528/495/9,004), `chr` 28 (1,636,933,352 B;
  24,801/20,819/434,158), `avater` 28 (78,407,480 B; 1,192/1,181/20,670). Totales: 26,830 páginas,
  22,628 imágenes, 468,226 alineamientos.
- Las 22,628 imágenes tienen `typeId 0` y 8 bpp; todos los valores de anchura, altura, X de origen y
  Y de origen del alineamiento son múltiplos de 32 (y 16); colisiones de celda de 16 píxeles = 0;
  errores de análisis = 0; la paleta embebida es no nula en 112/112 archivos.
- Fuente UNI2-IM: `src/Game/Customize/CgImage.cpp:15-25,70-135,380-459,470-505,546+` (estructuras de
  lector y el escaneo dirigido de `edit_chrNNN.ha6` anotado en E-019).

**Confianza:** CONFIRMED (este proyecto) para recuentos estructurales y rangos de campos;
**UNKNOWN** para el significado en runtime y la semántica de decodificación. No se añade ningún
parser al kit.

---

## E-013 — Listas, CSV, TXT, manifiestos de proyecto y otras entradas de texto/datos (2026-12-30)

Alcance: sondeo agregado de solo lectura de entradas `.lst`, `.csv`, `.txt`, `.json`, `.dat`,
`.bmp`, `.png`, `.ini` y `.fnt`. Los contenidos no se reproducen en el repositorio.

- **`.lst`**: 170 archivos, 17,673,872 B (mín. 328, máx. 179,144); familias `data_effect` 2,
  `_coloredit` 28, `_csel` 28, `data_chr` 84, `avater` 28. En 168/170 archivos el primer u32 LE es
  igual al número de ranuras de nombre `.bmp` de 32 bytes rellenas de NUL (64,266 ranuras en
  total). Dos archivos de recuento cero (`data\effect.LST`, `data\effect_temp.LST`, 128,008 B cada
  uno) tienen cuerpos distintos. El resto del diseño del cuerpo es **UNKNOWN**.
- **`.csv`**: 1,785 archivos, 6,756,633 B (mín. 5, máx. 510,662); familias de idioma `jp` 145 más
  8 idiomas × 205. Codificaciones: ASCII 290, cp932 76, cp1252 805, cp949 204, cp950 204, gb18030
  205, UTF-8 1 (`System\str_jp\Utf8.csv`). 12 archivos en carpetas de idioma no JP recurren a cp932
  (inglés 6; alemán, coreano, español, italiano, francés y T_Chinese 1 cada uno; rutas registradas
  en el JSON de investigación externo). Finales de línea CRLF 1,778 / ninguno 7; 70,475 registros y
  372,968 campos; 1,618 archivos contienen comillas y 1,587 saltos de línea embebidos.
- **`.txt`**: 924 archivos, 8,794,192 B; categorías otras 781, `bgm.txt` 1, manifiestos de proyecto
  113, listas SE de personaje 28, lista SE normal 1. Codificaciones cp932 687 / ASCII 198 / UTF-8
  39; CRLF 895 / sin EOL 29. Los 113 manifiestos de proyecto (112 archivos por personaje más
  `data\effect.txt`) contienen 347 referencias de archivo, todas resolviendo sin distinguir
  mayúsculas: `.ha6` 170, `.pat` 65, `.cg` 112; 319 directas y 28 relativas al padre.
- **Listas de audio**: 28 archivos `chrNNN_se_list.txt` (9,972 líneas) contienen 84 llamadas
  `Path.append(` (3 por archivo, todas asociadas a `Status.resize`) y 5,791 atributos `file=`;
  `se\normal_se_list.txt` tiene 14,619 B, 229 líneas, 0 `Path.append(`, 3 atributos `file=` y 11
  líneas de comentario. Combinado: 29 listas, 10,201 líneas, 5,794 atributos `file=`.
- **`Bgm\bgm.txt`**: 4,865 B, 291 líneas CRLF, cp932; apariciones de claves `File` 52, `IsLoop` 52,
  `LoopPos` 52, `Volume` 1; 16 líneas de comentario; ninguna mención a `.ogg` o `.wav`. Los
  comentarios y valores en japonés no se reproducen aquí ni en ninguna página del repositorio.
- **`.json`**: 29 archivos, todos llamados `bg.fbx.json`, 400,797,525 B (mín. 798,352, máx.
  27,205,095); clave de nivel superior `fbxex` en 29/29; todos analizan como JSON (detalles en
  E-017).
- **`.dat`**: 1,340 archivos, 1,388,078 B (270–2,988 B), todos bajo `grpdat\tutorial\chrNNN`;
  primeros 8 bytes `0100000008000000` en 1,340/1,340.
- **`.bmp`**: 56 archivos, todos 3,382 B, 48×48 8 bpp, bajo `grpdat\Network\dot_face`.
- **`.png`**: 12 archivos, 9,460,411 B; 9 bajo `BattleRes\talk\st_bg`, 1 en cada uno de `bg\bg007`,
  `bg\bg012`, `grpdat\System`.
- **`.ini`**: 43 archivos, 359,342 B; **`.fnt`**: 33 archivos, 4,590,230 B, todos empezando con
  `BMF`.

**Confianza:** CONFIRMED (este proyecto) para recuentos, codificaciones, finales de línea y
resolución de referencias; **UNKNOWN** para la semántica de campos y el uso por el motor. No se
añade ningún parser al kit para estas extensiones.

---

## E-014 — Sondeo de `.pal` y PNG `BasePals` (2026-12-30)

Alcance: las 114 entradas `.pal` (133,136 B cada una) y los 30 PNG `BasePals` distribuidos
(análisis agregado de solo lectura; assets no copiados al repositorio).

- `.pal`: cada archivo tiene 133,136 B con cabecera `(65535, 1, 0, 130)` y 130 bloques de 1,024 B
  (14,820/14,820 bloques no nulos). Cada bloque tiene 256 entradas de 4 bytes; alfa es 255 en todas
  las entradas. Hay 29 grupos SHA-256 únicos (28 grupos de 4 copias más `chr027_p1` en 2 copias).
  Recuentos de bloques únicos por archivo: 40 bloques en 106 archivos, 67 en 4 archivos `chr008`, 79
  en 4 archivos `chr010`. El diseño común de la cola (bloques 0, 1–39, 0) se cumple en 106/114
  archivos; las 8 discrepancias son exactamente los archivos `chr008`/`chr010` en cuatro carpetas
  cada uno.
- PNG `BasePals`: 30 archivos (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`), 88,769–163,665 B,
  todos 1,500×1,300 indexados de 8 bits (tipo de color 3), `PLTE` 768 B, `tRNS` 1 B (`00`), 256
  índices distintos, fracción de píxeles cero 0.3139–0.6444, 0 errores de CRC. Recuentos de chunks:
  `IHDR` 30, `sBIT` 26, `PLTE` 30, `tRNS` 30, `pHYs` 29, `iTXt` 3, `IDAT` 429, `eXIf` 3, `IEND`
  30. Los 29 chunks `pHYs` son 3780×3780 unidad 1; `sBIT` es `(8,8,8)` en 26; `iTXt` aparece en
  `chr000`, `chr007`, `chr020` (marcador de Photoshop en XMP de `chr007`/`chr020`); `eXIf` tiene
  14 B en 3 archivos.
- El RGB del bloque 0 coincide con las entradas RGB de `PLTE` del PNG en los 30 PNG (solo
  correlación observada; no prueba cómo usa el motor ninguno de los archivos).
- Fuente UNI2-IM: `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`;
  `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`. `PngPalette::Write`
  no tiene llamadores en el árbol fijado; `Recolour` se llama solo desde `PaletteWindow.cpp:105` y
  `Read` desde `PaletteWindow.cpp:1238`. `src/Palette/PaletteFile.cpp:1-60,115-180,193-270` define
  el formato `.pal` propio de UNI2-IM y no debe equipararse a las entradas `.pal` del juego.

**Confianza:** CONFIRMED (este proyecto) para tamaños de archivo, estructura de bloques, metadatos
PNG y llamadas en la fuente; **UNKNOWN** para el mapeo de ranura/traje en runtime, el protocolo de
intercambio de paletas y cómo consume el motor `.pal` o PNG. Los metadatos de registro siguen en
`unknown` sin herramientas.

---

## E-015 — Sondeo agregado de repeticiones (2026-12-30)

Alcance: 918 archivos `.rep` bajo `UNI2-IM/Replays` (908 en la raíz, 3 y 7 en subdirectorios
fechados), 3,232,240 B en total (mín. 1,693, máx. 9,750). Solo se registraron contadores agregados;
no se almacenaron nombres, identificadores de jugador ni registros.

- Magic del contenedor `UNI2IMRP` versión 3 en 918/918; tamaño de registro 31,368 en 918/918; bloque
  de nombre de 128 bytes presente en 918/918; descompresión zlib/deflate correcta 918/918 y tamaño
  descomprimido coincidente 918/918; errores de decodificación de registro = 0.
- Histograma de versión interna: 101 = 895, 100 = 8, 0 = 15. Tamaños de payload 7,584–26,752 B, total
  10,327,920 B. Indicador bloqueado 0 en 918/918; ganador 0 = 489, 1 = 429. Magic del payload
  `MBTLReplayFile\0\0` en 918/918; inicio de registro compacto U2CR = 0. El histograma de personajes
  cubrió IDs 0–27 solo en agregado.
- Fuente UNI2-IM: `src/Game/Replays/ReplayRecord.h:8-35`,
  `src/Game/Replays/ReplayFiles.cpp:30-210,686-716,850-1085`,
  `src/Game/Replays/CompactReplay.cpp:1-200`, `src/Game/Replays/ReplayArchive.cpp`.

**Confianza:** CONFIRMED (este proyecto) para recuentos agregados de contenedor/decodificación;
**UNKNOWN** para la semántica de los registros internos y el comportamiento en runtime. No se añade
ningún parser ni extractor de repeticiones.

---

## E-016 — Sondeo de DDS sueltos y comprobación de `DdsImage.cpp` (2026-12-30)

Alcance: las 2,809 entradas `.dds` sueltas de archivo (7,119,518,448 B; mín. 160, máx. 21,233,792),
sondeo de solo lectura de cabecera/payload; solo agregado.

- 2,809/2,809 empiezan con `DDS `, tamaño de cabecera 124 y tamaño de pixel-format 32. Formatos:
  ARGB32 sin comprimir 1,856, `DXT5` 488, `DXT1` 443, `DXT3` 22. Flags: `0x100f` 1,833, `0x81007`
  936, `0x1007` 25, `0xa1007` 15. Profundidad: 1 en 2,070, 0 en 739. Recuentos de mipmap: 1 en
  2,056, 0 en 738, 10 en 11, 9 en 3, 7 en 1. Caps: `0x1000` 2,790, `0x401008` 15, `0x1002` 4;
  caps2/3/4 todos 0.
- La longitud del payload coincide con la superficie base (2,794) o con la cadena completa de
  mipmaps (15) en los 2,809 archivos; discrepancias = 0.
- Los 15 archivos con `mipmap_count > 1` están todos fuera de `bg/`: nueve copias de
  `grpdat\MainMenuCS\option_list00.dds` (256×512, mip 10; base + 8 árboles de idioma), cinco en
  `grpdat\System` (`system_button00_steam_keycap.dds` 512×512 mip 10,
  `system_button00_steam_type1.dds` 256×256 mip 9, `system_button00_steam_type2.dds` 256×256 mip 9,
  `sys_controller_steam.dds` 512×512 mip 10, `sys_win_title0s_steam.dds` 256×256 mip 9), y
  `grpdat\Network\new\network_icon_fpslevel_steam.dds` (64×64 mip 7). Ningún `.dds` de escenario
  tiene cadena de mipmaps mayor que 1.
- Los bytes 68–71 son ASCII `NVT3` en 2,070 archivos; el dword en 72 es 0 en 1,540 y 1 en 530.
  `NVT3` por formato/dword72: ARGB32|0 1,347, ARGB32|1 447, DXT1|1 38, DXT5|0 193, DXT5|1 45.
- `src/Core/Formats/DdsImage.cpp` de UNI2-IM: `kHeaderBytes = 128`, `kReservedBytes = 44` (`:29`);
  `ReadSize :134-143` comprueba `DDS `, tamaño ≥ 128, altura en +12 y anchura en +16;
  `DecodePlain :317-333` exige 32 bpp en +88; `Decode :335+` lee flags en +80 y FourCC en +84 y
  solo soporta ARGB32 sin comprimir más DXT1/DXT5. Nunca lee los bytes reservados 68–71 ni el
  dword 72; su escritor `Header()` emite 44 bytes reservados cero en 32–75 (`:152-180`).
- Los 911 payloads de atlas PAT (E-011) también tienen cabeceras `DDS ` válidas; el validador de
  extracción PAT permanece sin cambios. No se añadió ningún parser de DDS sueltos al kit.

**Confianza:** CONFIRMED (este proyecto) para recuentos de cabecera/payload y lectura de la fuente;
**UNKNOWN** para el significado de `NVT3`/dword 72, el uso de mipmaps en runtime y la decodificación
de píxeles. Los 15 archivos sueltos con mipmaps son todos assets de UI/sistema/carpeta de idioma, no
texturas de escenario.

---

## E-017 — Sondeo `fbxex` de escenarios y verificación binario-vs-JSON (2026-12-30)

Alcance: los 29 directorios de escenario con `bg.fbx.bin` (`bg001`–`bg028` y `bg090`; 229,909,212 B,
mín. 549,192, máx. 16,314,292) y sus 29 archivos `bg.fbx.json` (400,797,525 B). Análisis de solo
lectura; ningún dato de modelo/textura enviado al repositorio.

- Cada `bg.fbx.bin` empieza con el magic `fbxex\0\0\0` seguido de 8 bytes cero (cabecera de 16 bytes
  `66627865780000000000000000000000` en 29/29), contiene 4 bloques y no tiene bytes sobrantes; los
  29 analizan sin problemas.
- Totales agregados: 691 texturas, 5,516 materiales, 6,634 nodos, 6,634 registros de anime, 1,425,937
  fotogramas de anime, 1,600 registros multifotograma, 5,325 mallas, 5,516 submalas, 5,516
  referencias de material de submalla, 2,562,679 vértices, 3,455,685 índices y 93,772 floats de
  material (17 por material). Tipos de nodo: 0 = 1,309, 1 = 5,325. Modo blend: 0 = 3,868, 1 = 1,457.
  Indicador alfa: 0 = 5,299, 1 = 26. Presencia de ranura de material: 1.0 = 20,178, 0.0 = 1,886.
- La fuente de UNI2-IM define los 17 floats de material como `DiffuseColor[0..3]`,
  `AmbientColor[4..7]`, `SpecularColor[8..11]`, `EmissiveColor[12..15]` y `Shininess[16]`
  (`src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`, `FbxExReader.cpp:150-166`,
  `FbxExWriter.cpp:109-117`, `FbxExWriter.h:10,31-36`). Las ranuras 3/7/11/15 contienen solo 0.0/1.0;
  las ranuras 0–2 varían de 0.0699782–1 (5,511 unos); 4–6 son 0 en 3,352 y 1 en 4; 8–10 son 0 en
  4,178 y 1 en 80; 12–14 son 0 en 5,483 con máx. 0.125193; la ranura 16 es 0 en 1,880 con máx. 50.
- Normales varían de 0–1.0000008619446286, colores 0–1, UV −31.411–52.3398.
- 39 entradas de textura referencian nombres que no están presentes como archivos de escenario
  (incluidos dos nombres vacíos en `bg010`/`bg025`); 204 referencias de textura de material no son
  archivos de escenario (199 en `bg020`, 3 en `bg010`, 2 en `bg025`).
- Extensiones de archivo de los directorios de escenario: `.dds` 735 (DXT1 443, DXT5 270, DXT3 22),
  `.bin` 29, `.json` 29, `.img` 81, `.pat` 4, `.txt` 5, `.png` 2, `.fbx` 7. Las siete entradas
  `.fbx` son FBX ASCII (prefijo `; FBX 6.0` o `; FBX 7.0`), no FBX binario Kaydara.
- Comprobación binario-vs-JSON: recuentos, orden de bloques, nombres de textura, tipos de nodo,
  histogramas de blend/alfa y listas de fotogramas por anime coinciden con el JSON en 29/29. Los
  hashes de valores de material difieren en 6 escenarios (`bg010`, `bg013`, `bg014`, `bg019`,
  `bg023`, `bg028`) solo porque el JSON guarda decimales redondeados mientras el binario guarda
  float32; la diferencia absoluta máxima es ≈3.6×10⁻⁸ (efectivamente iguales). Esta es una
  comparación estructural, **no** una reconstrucción independiente byte a byte.

**Confianza:** CONFIRMED (este proyecto) para concordancia estructural contenedor/JSON y nombres de
campos de la fuente; **UNKNOWN** para el comportamiento de conversión/runtime. La afirmación del
wiki de UNI2-IM de "28 escenarios distribuidos" y la reconstrucción byte a byte siguen sin
verificarse: 29 directorios llevan `bg.fbx.bin`, incluido `bg090`. Los metadatos de registro siguen
en `unknown` sin herramientas.

---

## E-018 — Todas las entradas `.img` y comprobación de `StageArchive.cpp` (2026-12-30)

Alcance: las 84 entradas `.img` de archivo (2,197,160 B; mín. 24, máx. 32,788), comprobación de solo
lectura de cabecera/payload.

- Cada archivo empieza con cinco i32 LE: `(0, 7, 2, dword3, dword4)`. Histograma: `(4096,2)` ×54,
  `(4096,1)` ×26, `(1,1)` ×2, `(1,2)` ×2. El tamaño de payload `20 + dword3 * dword4 * 4` coincide
  en 84/84.
- 28 directorios contienen `.img`: 81 archivos en 27 directorios de escenario (tres por escenario:
  `stage_bokashi_alpha.img`, `stage_color.img`, `stage_specular.img`, 28 apariciones de cada
  nombre); `bg027` y `bg028` tienen `bg.fbx.bin` pero ningún `.img`. `bg\bg65535` tiene 3 entradas
  `.img` y ningún `bg.fbx.bin`/`bg.fbx.json`: `stage_bokashi_alpha.img` 24 B `(1,1)`,
  `stage_color.img` 32,788 B `(4096,2)`, `stage_specular.img` 28 B `(1,2)`.
- `src/Game/Stages/StageArchive.cpp:67-72` de UNI2-IM lista el magic de `.img`
  `"\0\0\0\0\x07\0\0\0"` (longitud 8), comprobado por `MagicFor :101-112` y `MagicOk :1879-1893`;
  `Take`/`MbtlSource :270-315`; `StageMbtlIndex.inc` lista tres archivos `.img` por escenario.

**Confianza:** CONFIRMED (este proyecto) para diseño de cabecera, ecuación de payload y recuentos;
**UNKNOWN** para el significado en runtime de los dos dwords de tamaño, la interpretación de píxeles
y el uso por el motor. No se añade ningún parser al kit.

---

## E-019 — Sondeo `.ha6` y escaneo dirigido de `CgImage.cpp` (2026-12-30)

Alcance: las 143 entradas `.ha6` (18,944,168 B; mín. 14,304, máx. 664,080), escaneo de solo lectura
de cabecera/etiquetas sin procesar; ningún dato de personaje ni script reproducido.

- Extensiones tal como se almacenan: `HA6` 2, `ha6` 141. Las 143 tienen hashes SHA-256 únicos.
  Familias: `data` 3 archivos (515,293 B), `edit_chr` 28 (405,640), `csel_chr` 28 (447,968), `chr` 28
  (14,346,605), `chr_temp` 28 (2,731,498), `ava_chr` 28 (497,164).
- Las 143 comparten un prefijo exacto de 49 bytes: ASCII `Hantei6DataFile` (15 bytes) + 17 bytes NUL
  hasta el desplazamiento 32, `_STR` + u32 LE 1000 en 32–40, `PSTR` + u32 0 en 40–48, seguido del
  byte `P`.
- Presencia de etiquetas en bytes sin procesar (escaneo de subcadenas, no una gramática): las 143
  contienen `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED`;
  `AFOF` 142; `ASSM` 116, `AFF1` 116, `ASVX` 71, `AFD3` 62, `HRNM` 60, `FSNH` 60, `HRNS` 57,
  `AFJC` 57, `AFJH` 57. Los 28 archivos `edit_chr` contienen `PSTR`, `AFGX` y `AFOF`.
- `src/Game/Customize/CgImage.cpp:380-459` de UNI2-IM escanea bytes de `edit_chrNNN.ha6` buscando
  `PSTR` (salta 8 bytes), `AFGX` (salta 16 bytes, lee tres campos i32) y `AFOF` (salta 12 bytes, lee
  dos valores i32 de desplazamiento). `PatchLibrary.cpp:25-37,270`, `PatchDigest.cpp:14`,
  `AddedCharacters.cpp:18` y `ModLayout.cpp:18` también referencian rutas `.ha6`.

**Confianza:** CONFIRMED (este proyecto) para bytes de prefijo, recuentos de familia y presencia
bruta de etiquetas; **UNKNOWN** para la gramática completa, significados de campos, otras etiquetas
y comportamiento en runtime. El registro sigue en `unknown` sin parser/herramientas.

---

## E-020 — Sondeo `.wav`, listas de audio y escaneo de tokens de `uni2.exe` (2026-12-30)

Alcance: las 11,907 entradas `.wav` (4,641,533,038 B), los archivos de lista de audio y un escaneo
de subcadenas ASCII/UTF-16LE en `uni2.exe` (6,921,216 B, SHA-256
`0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`). No se reproduce ningún dato
de audio ni cadena del juego más allá de tokens de etiqueta.

- Los 11,907 archivos son RIFF/WAVE con `riff_size + 8 == file size`; etiqueta PCM 1, 48,000 Hz,
  16 bits, tamaño de `fmt ` 16; mono 11,891, estéreo 16; la fórmula de block-align coincide en
  11,907/11,907; chunks de datos pares; 0 errores. Secuencias de chunks: `fmt+data` 11,873;
  `fmt+data+LIST+id3 ` 17; `fmt+data+LIST+iXML` 16; `fmt+data+_PMX+DISP` 1. El chunk de datos es el
  último en 11,873 y no lo es en 34. Bytes de datos 4,640,988,498; fotogramas totales 2,318,613,765;
  duración total 48,304.453 s.
- Directorios de nivel superior: `se\battle_se` 5,499 archivos / 730,889,750 B / 7,592.137 s;
  `se\talk` 2,253 / 2,521,775,546 B / 26,267.463 s; `se\normal_se` 2,117 / 290,940,878 B /
  3,009.049 s; `se\gallery` 677 / 180,510,522 B / 1,880.008 s; `se\winner_message` 578 /
  736,835,246 B / 7,675.102 s; `se\mainmenu_se` 470 / 57,536,244 B / 599.12 s; `se\chat_se` 112 /
  25,424,356 B / 264.786 s; `se\charaselect_se` 85 / 40,217,034 B / 418.888 s; `se\rannyuu_dst` 60
  / 34,570,052 B / 360.077 s; `se\continue_se` 56 / 22,833,410 B / 237.822 s (suma 11,907).
- Listas de audio: 28 listas de personaje contienen 9,972 líneas, 84 llamadas `Path.append(` (3 por
  archivo, todas con `Status.resize`) y 5,791 atributos `file=`; `se\normal_se_list.txt` tiene 229
  líneas, 0 llamadas `Path.append(`, 3 atributos `file=` y 11 líneas de comentario. Totales
  combinados: 10,201 líneas y 5,794 atributos `file=`. Los recuentos agregados de `Bgm\bgm.txt`
  están en E-013 (contenido no citado).
- Fuente UNI2-IM: `src/Game/Audio/SeList.cpp:12-15` define `Path.append(`, `file=`, `path=` y `};`;
  `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`;
  `AudioFile.cpp:517-536,617-663`; `ModFiles.cpp:413-431,524-531`.
- Apariciones de tokens ASCII en `uni2.exe`: `Hantei6DataFile` 1, `_STR` 4, `PSTR` 1, `PTT2` 1,
  `PDS2` 1, `AFST` 3, `AFGX` 1, `AFOF` 1, `AFED` 1, `AFJC` 1, `AFJH` 1, `AFD3` 1, `AFF1` 1,
  `ASSM` 3, `ASVX` 1, `ASED` 2, `HRNS` 5, `HRNM` 5, `FSNH` 3, `FEND` 3, `PAniDataFile` 1,
  `PPTP`/`PPTE`/`PGTE`/`PPSS`/`PPUV`/`PANA`/`PRAS` 1 cada uno, `stage_specular.img` 1,
  `stage_bokashi_alpha.img` 1, `fbxex` 5, `BMP Cutter3` 1, `RIFF` 2, `chr%03d` 16. Sin apariciones
  ASCII para `PENDPSTR`, `FSTR`, `NVT3`, `stage_color.img`, `bg.fbx.json`, `bg.fbx.bin`, `DDS `,
  `BasePals`, `BaseData.HA6`, `edit_chr`; todos los recuentos UTF-16LE fueron 0. La presencia de
  tokens es solo evidencia de cadena en el binario, no prueba de comportamiento en runtime; la
  ausencia en este escaneo no es prueba de ausencia en el binario.

**Confianza:** CONFIRMED (este proyecto) para estadísticas de contenedor/flujo, recuentos de listas
y recuentos de tokens; **UNKNOWN** para reglas de sustitución en runtime, metadatos de bucle,
mezcla/decodificación y uso por el motor. No se añade ningún parser de audio.

---

## E-021 — Verificación Linux 0.4.0, pruebas y respaldo de entorno (2026-12-30)

Alcance: host Linux, Python 3.13.5, `uni2-mod-doc` 0.4.0, juego instalado `d/` en
`/home/mrwest/.local/share/Steam/steamapps/common/UNDER NIGHT IN-BIRTH II Sys Celes/d`. No se
escribió ningún archivo del juego; no se tocó la sesión del juego.

- Suite de pruebas: **38 pruebas en total** = 35 pruebas sintéticas/de repositorio + 3 pruebas opt-in
  con juego real. Sin `UNI2_GAME_DIR`: 35 pasan, 3 se omiten. Con `UNI2_GAME_DIR` definido: 38
  pasan, 0 se omiten. Cobertura nueva: campos PAT sintéticos opcionales `PANA`/`PRAS`/`PPTE`/`PGTE`;
  PAT de borde reales (`edit_chr024.pat`, `csel_chr007.pat`/`ava_chr007.pat` idénticos byte a byte,
  `edit_chr027.pat`); CLI `archive scan`/`extract-path` con `UNI2_GAME_DIR` y error de variable
  ausente (salida 2); respaldo de entorno de MCP `archive_scan`/`archive_extract_path` y error de
  herramienta por variable ausente.
- Comprobaciones del repositorio: `python -m uni2_mod_doc docs check --root .` → `docs check OK`;
  `registry validate --root .` → `registry OK`; `python -m compileall -q src examples` pasó.
- Humo de CLI/ejemplo: `archive scan --json` con `d_dir` omitido y `UNI2_GAME_DIR` definido
  coincidió con el resultado de ruta explícita (27 índices, 1,126 carpetas, 20,188 entradas, 0
  errores); `examples/inspect_installation.py` se ejecutó con `UNI2_GAME_DIR`; la variable ausente
  produjo un error claro/salida 2. Las variables de entorno solo se leen del entorno del proceso;
  `.env` está ignorado por git y el kit nunca lo carga automáticamente.
- Humo MCP stdio: el handshake de `mcp serve` informa de 0.4.0 y 15 herramientas; `archive_scan`
  real devuelve 27 índices, 1,126 carpetas, 20,188 entradas con 0 errores; `docs_check` y
  `registry_validate` pasan; las llamadas con `d_dir` omitido funcionan con `UNI2_GAME_DIR`.
- Invariante de solo lectura: el listado de `d/` (111 archivos de nivel superior;
  `name<TAB>size<TAB>mtime_ns` ordenados más LF final) tuvo hash antes y después de los sondeos y
  pruebas 0.4.0 de `e518ec586144bd9fcdf0357a895918194756eab67582227ce058833c61b0bde3` (sin cambios).
- La verificación Windows de 0.4.0 no se volvió a ejecutar: las comprobaciones 0.3.0 de suite/CLI/MCP
  bajo Python 3.13.5 de Windows vía Wine 10 siguen registradas en E-008/E-009; el intérprete Wine no
  estaba presente en esta pasada. Windows nativo, clientes MCP con GUI y runtime de UNI2-IM dentro
  del juego no se probaron.

**Confianza:** CONFIRMED (este proyecto) para la suite Linux, comprobaciones del repositorio, humos
de CLI/ejemplo/MCP y listado de solo lectura sin cambios; el comportamiento Windows nativo y en el
juego sigue UNTESTED.

---

## Experimentos pendientes

Registrados en [open-questions.md](open-questions.md). El trabajo restante requiere pruebas
controladas de runtime/en el juego (semántica de sprite/parte, aceptación de reconstrucción PAT,
sustitución de audio, reproducción de repeticiones, mapeo de ranura de `.pal`) o trabajo más
profundo de parser (censo de frecuencia de etiquetas desconocidas, gramática completa de `.ha6`,
cuerpo de `.lst`, semántica de runtime de `.img`, semántica de `NVT3`/dword-72, reconstrucción
independiente de `fbxex`).
