# Fuentes

Esta página enumera las fuentes usadas hasta la versión 0.4.0 y cómo se trata cada una. Para la
evidencia extraída de ellas, véase [evidence-log.md](evidence-log.md).

## 1. UNI2-Improvement-Mod (objetivo de integración principal)

- **Repositorio:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Commit fijado:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27)
- **Versión en el commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licencia:** GPL-3.0. Este repositorio es MIT y no contiene código de UNI2-IM. UNI2-IM se lee
  por su comportamiento y se cita por ruta y línea.
- **Cómo se trata:** el código fuente es evidencia primaria del comportamiento de UNI2-IM
  (**CONFIRMED (source)**); su documentación es una afirmación a verificar.

Archivos fuente principales referenciados en estos docs:

| Área | Archivos |
|---|---|
| Archivos de datos | `src/Game/Files/GameArchive.cpp`, `GameArchive.h` |
| Lectura de PAT | `src/Screens/PatReader.cpp` |
| Cabeceras/decodificación DDS | `src/Core/Formats/DdsImage.cpp` |
| Personalización, `.cg` y escaneo `.ha6` | `src/Game/Customize/CgImage.cpp`, `BasePals.cpp`, `PngPalette.cpp`, `src/Palette/PaletteFile.cpp` (formato `.pal` propio de UNI2-IM, no el formato del juego) |
| Modelos de escenario y `.img` | `src/Game/Stages/FbxToFbxEx.cpp`, `FbxExReader.cpp`, `FbxExWriter.cpp`, `FbxExWriter.h`, `StageArchive.cpp`, `StageMbtlIndex.inc` |
| Listas de audio y paquetes de sonido | `src/Game/Audio/SeList.cpp`, `SeListFile.cpp`, `SoundPacks.cpp`, `AudioFile.cpp`, `src/Game/Files/ModFiles.cpp` |
| Repeticiones | `src/Game/Replays/ReplayRecord.h`, `ReplayFiles.cpp`, `CompactReplay.cpp`, `ReplayArchive.cpp` |
| Manifiestos y carga de add-ons | `src/Addons/AddonManifest.{h,cpp}`, `AddonPaths.cpp`, `AddonManager.cpp`, `AddonApi.h`, `AddonCatalog.h` |
| Bindings Lua | `src/Addons/LuaBindingsCore.cpp`, `LuaBindingsMedia.cpp`, `LuaBindingsUi.cpp`, `LuaBindingsRml.cpp`, `LuaBindingsSocket.cpp`, `LuaBindingsMissions.cpp`, `LuaBindingsTraining.cpp`, `LuaHost.cpp` |
| Módulos de recursos y configuración | `src/Core/Config/FeatureCatalog.cpp`, `Features.cpp`, `settings.def`, `default_ini.h`, `ConfigLayout.cpp`, `ConfigBoot.cpp`, `ConfigFiles.cpp`, `Settings.cpp`, `src/Core/Boot/dllmain.cpp` |
| File mods | `src/Game/Files/ModManifest.cpp`, `ModPacks.cpp`, `ModFiles.cpp` |
| Assets | `src/Game/Customize/BasePals.cpp`, `src/Game/Patches/BundledPack.cpp`, `src/Game/Stages/StageIcons.cpp`, `src/D3D9/Post/BundledShaders.cpp`, `ShaderPack.cpp`, `src/Core/utils.cpp` |
| Distribución y actualizaciones | `src/Addons/AddonUpdateCheck.cpp`, `src/ModLoader/AddonCatalog.cpp`, `AddonStore.cpp`, `AddonReleaseFetch.h`, `src/Core/Boot/StagedAssets.cpp`, `src/Web/ReleasePackage.cpp`, `src/Updater/Standalone.cpp`, `tools/package_addons.ps1`, `tools/package.ps1`, `addons/catalog.json` |
| Documentación auditada | `README.md`, `MODDING_GUIDE.md`, `wiki/Replacing-game-files.md`, `wiki/Stages.md`, `wiki/Stage-models.md`, `wiki/Palettes.md`, `wiki/Voices-and-sound.md`, `wiki/Patches.md`, `wiki/Portraits.md`, `wiki/Installing.md`, `wiki/The-ini-file.md` |

Afirmaciones de la documentación de UNI2-IM usadas en estos docs (siempre etiquetadas como
afirmaciones de documentación salvo cuando se verifican de forma independiente):

- `wiki/Replacing-game-files.md` — sustitución virtual de archivos, tiempo de carga, orden de mods,
  manejo de listas de escenarios y música.
- `wiki/Stage-models.md` — archivos de la carpeta de escenario, descripción del contenedor `fbxex`,
  formatos DDS, archivos `.img`.
- `wiki/Stages.md` — escenarios ocultos, `BgList.txt`, carpetas de escenario y bloques `[bgNNN]` de
  `mod.ini`.
- `wiki/Palettes.md` — archivos `.pal` y "Hantei-kun" como herramienta que los escribe.
- `wiki/Voices-and-sound.md` — sustitución de voz/sonido, requisito de Ogg Vorbis, paquetes
  `UNI2-IM\Sounds`.
- `wiki/Patches.md` — parches de equilibrio bajo `UNI2-IM\Patches`.
- `wiki/Portraits.md` — paquete de retratos de inbirth.wiki.gg y archivos de pantalla pintados.
- `README.md` — instalación/desinstalación, lista de privacidad/red, afirmación de atestación de
  GitHub.

## 2. Juego instalado (solo lectura)

- **Plataforma:** app de Steam `2076010` (UNDER NIGHT IN-BIRTH II Sys:Celes), biblioteca de Steam de
  Linux.
- **Manifiesto:** `appmanifest_2076010.acf` — `buildid 26038165`, `StateFlags 4`,
  `SizeOnDisk 16,468,879,529`.
- **Ejecutable:** `uni2.exe` — 6,921,216 bytes, SHA-256
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`, PE machine `0x14c` (x86),
  TimeDateStamp `0x6ad1f4af`, SizeOfImage `0x44e5000`. Estos valores de sello y tamaño de imagen
  coinciden con las constantes de versión soportadas de UNI2-IM (`src/Core/info.h:17-19`,
  "Ver.0.10.0").
- **Directorio de datos `d/`:** 111 archivos, 16,262,962,472 bytes; 27 archivos de índice válidos que
  referencian 27 archivos. Véase [evidence-log.md](evidence-log.md) E-002/E-003 y
  [data-archive-index.md](../formats/data-archive-index.md).
- **Cómo se trata:** evidencia primaria para hechos del juego. Aquí solo se registran hashes,
  recuentos y metadatos; no se envía al repositorio ningún archivo del juego ni asset extraído.

## 3. Este proyecto

- `uni2-mod-doc` 0.2.0/0.3.0/0.4.0, commits registrados en el historial del repositorio.
- Fixtures sintéticas en `tests/fixtures.py` (construidas a partir de diseños documentados, no de
  datos del juego).
- Salidas de verificación con archivos reales mantenidas fuera del repositorio en
  `/tmp/opencode/verify` en la máquina de investigación; hashes registrados en
  [evidence-log.md](evidence-log.md).
- Scripts de sondeo de solo lectura y resultados JSON agregados de 0.4.0 en
  `/home/mrwest/uni2-research/` (externos al repositorio); en el registro de evidencia solo se
  registran recuentos agregados y hashes.
- `uni2.exe` se escaneó como bytes sin procesar buscando tokens de etiqueta ASCII/UTF-16LE (E-020).
  Esto es solo evidencia de cadenas en el binario: no se realizó desensamblado ni descompilación, y
  la presencia de un token no prueba su uso en runtime.

## 4. Convenciones de protocolo y agentes (0.2.0)

Estas fuentes definen solo convenciones de interoperabilidad; no son evidencia sobre el juego ni
sobre UNI2-IM.

- **Model Context Protocol (MCP):** el transporte stdio y las formas JSON-RPC 2.0 de
  handshake/herramienta/recurso implementadas en `src/uni2_mod_doc/mcp.py`, usando las revisiones de
  protocolo `2024-11-05`, `2025-03-26` y `2025-06-18` (handshake clásico `initialize`; sin
  `server/discover` de 2026-07-28). El servidor se implementa sin SDK de MCP y se prueba sobre stdio
  de subproceso.
- **Documentación de OpenCode V2:** <https://opencode.ai/docs/skills> y
  <https://opencode.ai/docs/mcp-servers>, consultadas para convenciones de directorio de skill/
  `SKILL.md`, el array de configuración `skills` y la configuración de servidor MCP local
  (`mcp.servers`, `type: "local"`, `protocol: "legacy"` opcional). Estas convenciones no son
  evidencia de juego y el comportamiento en runtime de clientes de agente concretos no se prueba
  aquí.

## 5. Pistas de la comunidad (no usadas como evidencia)

Son punteros para verificación futura. No se importó ninguno de sus códigos, datos o assets, y sus
licencias no se confirmaron.

| Pista | Referenciada por | Estado |
|---|---|---|
| **Hantei-kun** (herramienta de paleta de la comunidad) | El `wiki/Palettes.md` de UNI2-IM dice que `.pal` es "the one Hantei-kun writes". | No inspeccionada. Las observaciones estructurales de `.pal` están registradas (E-014), pero el formato sigue en **UNKNOWN**. |
| **inbirth.wiki.gg** galería | `wiki/Portraits.md` de UNI2-IM como origen de un paquete de retratos. | No inspeccionada; contiene arte del juego. No es fuente de formato técnico. |
| **Fatih120/undernightinbirth** | Proyecto comunitario de investigación/herramientas de UNI2 notado en el alcance inicial. | No inspeccionado; licencia sin confirmar; no usado para ninguna afirmación. |
| **Zanaylo/Hantei-kun** | Nombre de repositorio comunitario asociado con la herramienta de paleta. | No inspeccionado; licencia sin confirmar. |

Si más adelante se usa alguna fuente comunitaria, su licencia deberá confirmarse y ser compatible, y
sus afirmaciones deberán verificarse contra archivos del juego antes de recibir una etiqueta
CONFIRMED.

## 6. Fuentes explícitamente no usadas

- Descompilación o desensamblado de `uni2.exe`: no realizados en esta versión. Los metadatos PE se
  leyeron solo para compararlos con las constantes de versión de UNI2-IM.
- Inspección de memoria en runtime, inyección de DLL o lanzamiento del juego: no realizados.
- Mods o paquetes de assets de terceros: no descargados ni examinados.
- Wikis no oficiales salvo como pistas: no usadas.
