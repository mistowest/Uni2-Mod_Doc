# Fuentes

Esta página enumera las fuentes usadas hasta la versión 0.3.0 y cómo se trata cada una. Para la
evidencia extraída de ellas, véase [evidence-log.md](evidence-log.md).

## 1. UNI2-Improvement-Mod (objetivo principal de integración)

- **Repositorio:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Commit fijado:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27)
- **Versión en el commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licencia:** GPL-3.0. Este repositorio es MIT y no contiene código de UNI2-IM. UNI2-IM se lee para
  entender su comportamiento y se cita por ruta y línea.
- **Cómo se trata:** el código fuente es evidencia primaria del comportamiento de UNI2-IM
  (**CONFIRMED (source)**); su documentación es una afirmación a verificar.

Principales archivos fuente referenciados en estos docs:

| Área | Archivos |
|---|---|
| Archivos de datos | `src/Game/Files/GameArchive.cpp`, `GameArchive.h` |
| Lectura de PAT | `src/Screens/PatReader.cpp` |
| Manifiestos y carga de add-ons | `src/Addons/AddonManifest.{h,cpp}`, `AddonPaths.cpp`, `AddonManager.cpp`, `AddonApi.h`, `AddonCatalog.h` |
| Bindings Lua | `src/Addons/LuaBindingsCore.cpp`, `LuaBindingsMedia.cpp`, `LuaBindingsUi.cpp`, `LuaBindingsRml.cpp`, `LuaBindingsSocket.cpp`, `LuaBindingsMissions.cpp`, `LuaBindingsTraining.cpp`, `LuaHost.cpp` |
| Módulos de funciones y configuración | `src/Core/Config/FeatureCatalog.cpp`, `Features.cpp`, `settings.def`, `default_ini.h`, `ConfigLayout.cpp`, `ConfigBoot.cpp`, `ConfigFiles.cpp`, `Settings.cpp`, `src/Core/Boot/dllmain.cpp` |
| File mods | `src/Game/Files/ModManifest.cpp`, `ModPacks.cpp`, `ModFiles.cpp` |
| Assets | `src/Game/Customize/BasePals.cpp`, `src/Game/Patches/BundledPack.cpp`, `src/Game/Stages/StageIcons.cpp`, `src/D3D9/Post/BundledShaders.cpp`, `ShaderPack.cpp`, `src/Core/utils.cpp` |
| Distribución y actualizaciones | `src/Addons/AddonUpdateCheck.cpp`, `src/ModLoader/AddonCatalog.cpp`, `AddonStore.cpp`, `AddonReleaseFetch.h`, `src/Core/Boot/StagedAssets.cpp`, `src/Web/ReleasePackage.cpp`, `src/Updater/Standalone.cpp`, `tools/package_addons.ps1`, `tools/package.ps1`, `addons/catalog.json` |
| Documentación auditada | `README.md`, `MODDING_GUIDE.md`, `wiki/Replacing-game-files.md`, `wiki/Stages.md`, `wiki/Stage-models.md`, `wiki/Palettes.md`, `wiki/Voices-and-sound.md`, `wiki/Patches.md`, `wiki/Portraits.md`, `wiki/Installing.md`, `wiki/The-ini-file.md` |

Afirmaciones de la documentación de UNI2-IM usadas en estos docs (siempre etiquetadas como
afirmaciones documentales salvo que se verifiquen de forma independiente):

- `wiki/Replacing-game-files.md` — sustitución de archivos virtuales, momento de carga, orden de mods,
  manejo de listas de escenarios y música.
- `wiki/Stage-models.md` — archivos de carpeta de escenario, descripción del contenedor `fbxex`,
  formatos DDS, archivos `.img`.
- `wiki/Stages.md` — escenarios ocultos, `BgList.txt`, carpetas de escenario y bloques `[bgNNN]` de
  `mod.ini`.
- `wiki/Palettes.md` — archivos `.pal` y "Hantei-kun" como herramienta que los escribe.
- `wiki/Voices-and-sound.md` — sustitución de voz/sonido, requisito de Ogg Vorbis, packs
  `UNI2-IM\Sounds`.
- `wiki/Patches.md` — parches de balance bajo `UNI2-IM\Patches`.
- `wiki/Portraits.md` — pack de retratos de inbirth.wiki.gg y archivos de pantalla pintados.
- `README.md` — instalación/desinstalación, lista de privacidad/red, afirmación de atestación de
  GitHub.

## 2. Juego instalado (solo lectura)

- **Plataforma:** Steam app `2076010` (UNDER NIGHT IN-BIRTH II Sys:Celes), biblioteca de Steam en
  Linux.
- **Manifiesto:** `appmanifest_2076010.acf` — `buildid 26038165`, `StateFlags 4`,
  `SizeOnDisk 16,468,879,529`.
- **Ejecutable:** `uni2.exe` — 6,921,216 bytes, SHA-256
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`, PE machine `0x14c` (x86),
  TimeDateStamp `0x6ad1f4af`, SizeOfImage `0x44e5000`. Esos valores de stamp y tamaño de imagen
  coinciden con las constantes de versión soportada de UNI2-IM (`src/Core/info.h:17-19`,
  "Ver.0.10.0").
- **Directorio de datos `d/`:** 111 archivos, 16,262,962,472 bytes; 27 archivos de índice válidos que
  referencian 27 archivos de datos. Véase [evidence-log.md](evidence-log.md) E-002/E-003 y
  [data-archive-index.md](../formats/data-archive-index.md).
- **Cómo se trata:** evidencia primaria de hechos del juego. Aquí solo se registran hashes, recuentos
  y metadatos; no se hace commit de archivos del juego ni de assets extraídos.

## 3. Este proyecto

- `uni2-mod-doc` 0.2.0/0.3.0, commits registrados en el historial del repositorio.
- Fixtures sintéticos en `tests/fixtures.py` (construidos a partir de diseños documentados, no de
  datos del juego).
- Salidas de verificación con archivos reales mantenidas fuera del repositorio en
  `/tmp/opencode/verify` en la máquina de investigación; hashes registrados en
  [evidence-log.md](evidence-log.md).

## 4. Convenciones de protocolo y agentes (0.2.0)

Estas fuentes definen solo convenciones de interoperabilidad; no son evidencia sobre el juego ni
UNI2-IM.

- **Model Context Protocol (MCP):** el transporte stdio y las formas de handshake/herramienta/recurso
  JSON-RPC 2.0 implementadas en `src/uni2_mod_doc/mcp.py`, usando las revisiones de protocolo
  `2024-11-05`, `2025-03-26` y `2025-06-18` (handshake clásico `initialize`; sin `server/discover`
  de 2026-07-28). El servidor se implementa sin SDK de MCP y se prueba por stdio de subproceso.
- **Documentación de OpenCode V2:** <https://opencode.ai/docs/skills> y
  <https://opencode.ai/docs/mcp-servers>, consultadas para las convenciones de directorio de
  skill/`SKILL.md`, el array `skills` de configuración y la configuración de servidor MCP local
  (`mcp.servers`, `type: "local"`, `protocol: "legacy"` opcional). Esas convenciones no son evidencia
  del juego y el comportamiento en runtime de clientes de agente específicos no se prueba aquí.

## 5. Pistas de la comunidad (no usadas como evidencia)

Son punteros para verificación futura. No se importó código, datos ni assets de ellas, y sus licencias
no se confirmaron.

| Pista | Referenciada por | Estado |
|---|---|---|
| **Hantei-kun** (herramienta de paletas de la comunidad) | La wiki `wiki/Palettes.md` de UNI2-IM dice que `.pal` es "the one Hantei-kun writes". | No inspeccionada. `.pal` sigue siendo **UNKNOWN**. |
| Galería **inbirth.wiki.gg** | `wiki/Portraits.md` de UNI2-IM como fuente de un pack de retratos. | No inspeccionada; contiene arte del juego. No es fuente de formato técnico. |
| **Fatih120/undernightinbirth** | Proyecto de investigación/herramientas de la comunidad para UNI2 señalado en el alcance inicial. | No inspeccionado; licencia no confirmada; no usado para ninguna afirmación. |
| **Zanaylo/Hantei-kun** | Nombre de repositorio de la comunidad asociado a la herramienta de paletas. | No inspeccionado; licencia no confirmada. |

Si alguna fuente de la comunidad se usa más adelante, su licencia debe confirmarse y ser compatible, y
sus afirmaciones deben verificarse contra archivos del juego antes de recibir la etiqueta CONFIRMED.

## 6. Fuentes explícitamente no usadas

- Descompilación o desensamblaje de `uni2.exe`: no realizado en esta versión. Los metadatos PE se
  leyeron solo para compararlos con las constantes de versión de UNI2-IM.
- Inspección de memoria en runtime, inyección de DLL o ejecución del juego: no realizadas.
- Mods o asset packs de terceros: no descargados ni examinados.
- Wikis no oficiales más allá de pistas: no usadas.
