# Visión general de UNI2-Improvement-Mod

**UNI2-Improvement-Mod (UNI2-IM)** es un mod para Windows de UNDER NIGHT IN-BIRTH II Sys:Celes que se
carga como `dinput8.dll` junto a `uni2.exe`, intercepta APIs de archivo para servir archivos
reemplazados, añade un overlay en el juego y proporciona un sistema de módulos/add-ons. Es el objetivo
de integración en runtime de Uni2-Mod_Doc.

- **Upstream:** <https://github.com/Zanaylo/UNI2-Improvement-Mod>
- **Commit fijado para esta documentación:** `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
  (2026-12-27)
- **Versión en ese commit:** 1.1.4 (`src/Core/info.h:4-8`)
- **Licencia:** GPL-3.0. Este repositorio es MIT; UNI2-IM se cita y se reimplementa de forma
  independiente donde el comportamiento se solapa, nunca se copia.
- **Juego soportado en ese commit:** "Ver.0.10.0", stamp `0x6ad1f4af`, tamaño de imagen `0x44e5000`
  (`src/Core/info.h:17-19`). El `uni2.exe` de la instalación de investigación coincide con esos valores
  (véase [evidence-log.md](../research/evidence-log.md) E-002).

Salvo indicación contraria, las afirmaciones de las páginas de UNI2-IM son **CONFIRMED (source)**:
provienen de leer el C++/PowerShell/JSON en el commit fijado. Describen lo que hace el código, no una
prueba de runtime en Windows. La propia guía y wiki de UNI2-IM se tratan como afirmaciones
documentales y se auditan en
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Componentes

`tools/package.ps1:65-118` compila y empaqueta tres ejecutables en el ZIP de release:

| Archivo | Papel |
|---|---|
| `dinput8.dll` | El mod central cargado por el juego (proxy de DLL). Contiene hooks, overlay, módulos, host de add-ons Lua/nativos y manejo de assets. |
| `UNI2ModLoader.exe` | Loader/gestor independiente: add-ons, File Mods, alternancia de módulos, catálogo/actualización, lanzamiento del juego (`src/ModLoader/`). |
| `UNI2IMUpdater.exe` | Actualizador independiente que descarga una release, verifica su SHA-256 contra el `manifest.json` de la release, prepara y sustituye los ejecutables, y puede hacer rollback (`src/Updater/`). |

El ZIP de release también lleva `manifest.json` (versión de esquema 1: `version`, `tag`, `channel`,
`os`, `arch`, `assetName`, `sha256`, nombres de entrada y `variants`). Los asset packs (BasePals,
Patches, StageIcons, ejemplos de shaders) se empaquetan por separado con `tools/package_addons.ps1`
en `UNI2-IM-Assets-<version>.zip` con un catálogo `addons-manifest.json` (véase
[asset-packs.md](asset-packs.md) y [distribution-and-updates.md](distribution-and-updates.md)).

## Cómo encaja en el juego

```text
uni2.exe
  └─ loads dinput8.dll (proxy DLL in the game folder)
       ├─ hooks kernel32 file APIs (CreateFileA/W, GetFileAttributesA/W)
       │    └─ ModFiles: virtual file index → serves replacement files from disk
       ├─ GameArchive reader: reads d/ index files and referenced archives
       ├─ Feature modules (14): frozen once at startup
       ├─ Overlay (F1): ImGui/RmlUi UI
       ├─ Addons: Lua 5.4 scripts and native x86 DLLs under UNI2-IM\Addons
       └─ Assets: BasePals, Patches, StageIcons, Shaders under UNI2-IM\Assets
```

Anclajes principales en el código fuente:

- Hooks de archivo instalados en `src/Game/Files/ModFiles.cpp:651-657`; la raíz de Mods del usuario es
  `UNI2-IM\Mods` (`:615`), raíz de packs `UNI2-IM\Packs`
  (`src/Game/Files/ModPacks.cpp:26,1039`), raíz de mods del juego `<game>\mods`
  (`ModPacks.cpp:259-267`), caché de zip `UNI2-IM\Generated\ZipMods` (`ModPacks.cpp:292`).
- Lector de archivos en `src/Game/Files/GameArchive.cpp` (documentado en
  [data-archive-index.md](../formats/data-archive-index.md)).
- Catálogo de módulos `src/Core/Config/FeatureCatalog.cpp:5-20`; congelamiento en
  `src/Core/Config/Features.cpp:60-74`; activación de módulos por add-ons antes del congelamiento en
  `src/Addons/AddonManager.cpp:1022-1044`.
- Tabla del host de add-ons `src/Addons/AddonManager.cpp:778-...`; carga nativa `:976-1013`.
- Configuración dividida entre `UNI2-IM\Config\*.ini` y `UNI2-IM\Data\*.ini`
  (`src/Core/Config/ConfigLayout.cpp:17-53`).

## Qué no es UNI2-IM

- No forma parte del juego; quitar `dinput8.dll` y los dos ejecutables elimina el mod (aunque las
  carpetas de estado `UNI2-IM\` permanecen salvo que se borren). Véase D-08 en
  [doc-source-discrepancies.md](../research/doc-source-discrepancies.md) para la inconsistencia de
  "dos archivos" de la guía.
- No es código abierto bajo licencia permisiva; es GPL-3.0. No copies su código en proyectos MIT.
- No es un conversor de formato. Reemplaza archivos y expone APIs de runtime; la conversión la hacen
  herramientas externas o no se hace.

## Mapa de la documentación

| Página | Contenido |
|---|---|
| [File mods](file-mods.md) | Raíces de sustitución, orden de capas, `mod.ini`, carpetas y ZIP. |
| [Add-ons](addons.md) | Diseño de carpetas, `addon.ini`, descubrimiento, activación/desactivación y recarga. |
| [API Lua](lua-api.md) | Global `uni2`, funciones raíz y subtablas verificados en la fuente. |
| [API nativa](native-api.md) | Versión 7 de la API, exports, struct del host y flujo de carga. |
| [Módulos](modules.md) | Los 14 módulos de funciones, valores predeterminados, activación y congelamiento. |
| [Asset packs](asset-packs.md) | BasePals, Patches, StageIcons, Shaders: diseño y precedencia. |
| [Distribución y actualizaciones](distribution-and-updates.md) | Tipos de manifiesto, catálogos, checksums, loader y actualizador. |

## Frontera de integración de este repositorio

El kit, el servidor MCP y las skills de 0.4.0 **no** cargan, parchean, interceptan ni configuran
UNI2-IM. Solo leen archivos del juego, archivos `.pat` y la documentación de este repositorio. La
documentación de UNI2-IM aquí existe para que futuras herramientas y add-ons puedan apuntar al
comportamiento real (rutas virtuales, manifiestos, módulos, APIs) sin repetir la auditoría.

Cuando una futura herramienta quiera producir un archivo que UNI2-IM servirá, los hechos relevantes
son:

1. la ruta virtual que abre el juego (por ejemplo `grpdat\Announce\round_d00.pat`);
2. dónde busca UNI2-IM sustituciones (Mods del usuario, packs, add-ons) y en qué orden;
3. qué debe contener el formato objetivo para que el juego lo acepte — lo que, para la mayoría de los
   formatos, sigue siendo **UNKNOWN** y se sigue en
   [reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).
