# Registro de evidencia

Registro fechado de los experimentos detrás de las afirmaciones CONFIRMED y STRONGLY SUPPORTED de
este repositorio. Las entradas se identifican mediante hash; las salidas extraídas nunca se envían
al repositorio. Rutas como `/tmp/opencode/verify` son directorios de trabajo temporales en la máquina
de investigación.

Entorno: host Linux, Python 3.13.5, `uni2-mod-doc` 0.1.0 (E-001–E-006) / 0.2.0 (E-007–E-008) /
0.3.0 (E-009), fuente de UNI2-IM en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4),
instalación de Steam de la app `2076010`.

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
  bucle se rompe; `count` se limita al espacio restante.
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
  correctamente en Python 3.11, 3.12 y 3.13 (suite de pruebas, validación de registro, `docs check`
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
  sintéticas/de repositorio pasan, 2 pruebas opcionales de juego real se omiten, `OK` (0,623 s).
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34
  pruebas, todas pasan**, `OK` (0,916 s).
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`;
  `python3 -m compileall -q src tests examples` sin errores; los 9 archivos JSON de
  `schemas/resource-formats/` más `opencode.json` se analizan correctamente.
- Prueba rápida MCP stdio (`mcp serve --root .`): `initialize` devolvió versión `0.3.0` y 15
  herramientas; `archive_scan` en el `d/` real devolvió 27/27 índices válidos, 1.126 carpetas,
  20.188 entradas y sin errores/avisos; `docs_search`/`docs_read` resolvieron docs en inglés y
  localizados; `resources/read` devolvió `uni2://docs/es/README.md` y
  `uni2://skills/uni2-pat-inspection/SKILL.es.md`; `docs_check` y `registry_validate` devolvieron
  `ok: true`; `ping` devolvió `{}`; stderr vacío.

Python 3.13.5 de Windows bajo Wine 10 (mismo entorno que E-008):

- `wine python.exe -m unittest discover -s tests -t . -v` sin `UNI2_GAME_DIR` → **34 pruebas**, 32
  pruebas sintéticas/de repositorio pasan, 2 pruebas de juego real se omiten, `OK` (6,887 s).
- El mismo comando con `UNI2_GAME_DIR` apuntando al `d/` del juego en `Z:` de solo lectura → **34
  pruebas, todas pasan**, `OK` (8,080 s), incluidas MCP stdio en subproceso real de Windows,
  comprobaciones de traducción/skills y las dos pruebas de juego real.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`; `docs check --root .` →
  `docs check OK`; `registry validate --root .` → `registry OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 archivos, 27/27 índices
  válidos, 1.126 carpetas, 20.188 entradas; extraído `grpdat\System\sys_combo00.pat` (550.550 bytes,
  SHA-256 `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 patrones, 2.082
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

## Experimentos pendientes

Registrados en [open-questions.md](open-questions.md). El próximo experimento planificado es un censo
de etiquetas de solo lectura en las 591 entradas `.pat` (solo recuentos agregados), seguido de la
verificación independiente de la descripción del contenedor `fbxex` en la wiki de UNI2-IM.
