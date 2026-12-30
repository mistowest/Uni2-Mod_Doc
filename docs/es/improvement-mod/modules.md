# Módulos de funciones

UNI2-IM organiza el comportamiento opcional en **14 módulos de funciones**. Un módulo puede alternarse
en `UNI2-IM\Config\Modules.ini` bajo `[Modules]`, habilitarse en memoria por un add-on antes del
congelamiento al inicio, o alternarse en la UI del loader (aplicado en el siguiente lanzamiento). El
catálogo vive en `src/Core/Config/FeatureCatalog.cpp:5-20` en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`.

**Confianza:** CONFIRMED (source) para claves de módulo, títulos/resúmenes del catálogo, valores
predeterminados, activación y semántica de congelamiento. El comportamiento en runtime de cada módulo
más allá del resumen del catálogo queda fuera de esta auditoría.

> `MODDING_GUIDE.md:296-297` enumera solo 7 de las 14 claves como tokens válidos de `Modules =` (D-03).
> Las 14 claves del catálogo las resuelve sin distinguir mayúsculas/minúsculas `ResolveFeatureKey`
> (`src/Addons/AddonManager.cpp:960-974`); los nombres internos de enum como `Id_Training` **no** se
> aceptan.

## Los 14 módulos

Fuente: `src/Core/Config/FeatureCatalog.cpp:5-20`; valores predeterminados de reparación:
`src/Core/Config/settings.def:285-298`; valores predeterminados de instalación limpia:
`src/Core/Config/default_ini.h:208-223`.

| Clave | Título del catálogo | Resumen del catálogo | Predeterminado reparación | Predeterminado limpio |
|---|---|---|---:|---:|
| `Music` | Music | Soundpacks, tus pistas y las reglas de qué suena dónde. | 0 | 1 |
| `Subtitles` | Subtitles | Líneas en pantalla para lo que dice cada personaje. | 0 | 1 |
| `Privacy` | Privacy | Oculta nombres de oponentes, nombres de salas e IR. | 1 | 1 |
| `NetcodePatches` | Netcode patches | El ajuste de sincronía temporal e ida y vuelta del mod para partidas online. | 1 | 1 |
| `NetplayWindow` | Netplay window | Rollback, ping, la sala y tu historial de partidas. | 1 | 1 |
| `Training` | Training | Hitboxes, el medidor de frames, avance de frames, el dummy y el HUD de entrenamiento. | 1 | 1 |
| `Palettes` | Palettes | Paletas personalizadas, el editor de color y compartir paletas online. | 1 | 1 |
| `Stages` | Stages | Escenarios añadidos y ocultos, tarjetas de escenario y elección aleatoria de escenario. | 0 | 1 |
| `Replays` | Replays | Archivos de replay, Start Replay y conservar el replay al cerrar el juego. | 1 | 1 |
| `VoicesAndSound` | Voices and sound | Cambios de voz y packs de efectos de sonido. | 0 | 1 |
| `GamePatches` | Game patches | Jugar datos de batalla de una versión anterior. Online sigue valiendo la versión del host. | 0 | 1 |
| `CharacterArt` | Character art and announcers | Arte alternativo de personajes y los narradores de MELTY BLOOD TYPE LUMINA. | 0 | 1 |
| `ModPacks` | Mod packs | Carpetas en `UNI2-IM\Packs` que sustituyen archivos del juego. | 1 | 1 |
| `Graphics` | Graphics | Resolución de salida y de escenario, shaders, POTATO MODE y ritmo de frames. | 0 | 1 |

`TrainingHidden` es un ajuste entero de `[Modules]`, no una clave de módulo
(`src/Core/Config/settings.def:299`).

## Dos conjuntos distintos de valores predeterminados

Este es un comportamiento no documentado de la fuente (D-10):

- **División realmente limpia** (sin `Config\Mod.ini` y sin `UNI2_IM.ini` heredado): `ConfigBoot`
  construye valores predeterminados desde `default_ini.h`, y `ConfigFiles::SplitFirstTime` escribe los
  archivos divididos (`src/Core/Config/ConfigBoot.cpp:22-46`;
  `src/Core/Config/ConfigFiles.cpp:135-174`). Las 14 claves de `[Modules]` son `1`
  (`src/Core/Config/default_ini.h:208-223`; la plantilla heredada `resource/UNI2_IM.ini:205-220` está
  de acuerdo).
- **Reparación posterior / claves ausentes / archivo satélite borrado**:
  `Settings::LoadSettingsFile` y `CompleteIniFile` añaden claves ausentes desde `settings.def`
  (`src/Core/Config/Settings.cpp:202-218,348-369`), lo que produce la división 7 activados/7
  desactivados de la tabla anterior. Como las escrituras están enrutadas, borrar `Modules.ini`
  mientras existe `Config\Mod.ini` lo recrea mediante reparación con la división de 7 activados.
- `IsCoreModule` / `ResetCleanBaseModules` ("base limpia") del loader refleja la división de 7
  activados (`src/ModLoader/LoaderConfig.cpp:132-170`).

No supongas que una configuración reparada tiene los mismos valores predeterminados de módulos que una
instalación limpia.

## Enrutamiento de configuración

- `[Modules]` y `[Mods]` se enrutan a `UNI2-IM\Config\Modules.ini`.
- `[Addons]` se enruta a `UNI2-IM\Config\Addons.ini`.
- Las secciones desconocidas se enrutan a `UNI2-IM\Config\Mod.ini`.

Fuente: `src/Core/Config/ConfigLayout.cpp:17-53,84-98`. El estado exclusivo del loader
(`[Loader] UpdateOnStart`, `OfficialAssetsInstalled`) vive en `Config\ModLoader.ini`, y el directorio
del juego/idioma guardados por el loader viven en `UNI2ModLoader.ini` junto al ejecutable del loader
(`src/ModLoader/LoaderConfig.cpp:43-57,102-115,172-230`).

## Activación y congelamiento

Orden de inicio (`src/Core/Boot/dllmain.cpp:145-160,400-401,443-448`):

1. Se tratan los assets preparados (staged).
2. Se cargan las configuraciones (`Stage_Settings`: `LoadSettingsFile`, `ApplySettings`,
   idioma/atajos de teclado).
3. `AddonManager::PrepareBeforeFreeze()` crea la raíz de add-ons, descubre add-ons y, para cada add-on
   **habilitado** con tokens de módulo, resuelve cada token a un ID del catálogo y llama a
   `Features::EnableTransient(id)` (`src/Addons/AddonManager.cpp:1022-1044`).
4. `Features::Freeze()` toma una instantánea de `IsOn(id) && !(streamerMode && suppressed(id))` en
   `g_loaded` para el proceso (`src/Core/Config/Features.cpp:60-74`).
5. Más tarde, `AddonManager::Initialize()` carga add-ons Lua/nativos e inicia las comprobaciones de
   actualización (`src/Addons/AddonManager.cpp:1046-1095`).

Consecuencias (CONFIRMED source):

- **La activación de módulos por add-on es solo en memoria.** `EnableTransient` establece el flag y no
  escribe `Modules.ini` (`src/Core/Config/Features.cpp:76-82`).
- **Los tokens de módulo desconocidos se ignoran** (`AddonManager.cpp:1035-1040`).
- **Tras el congelamiento, `IsLoaded` devuelve la instantánea congelada** (`Features.cpp:98-107`).
- **Cambiar un módulo en runtime requiere reinicio** para afectar el comportamiento cargado.
  `Features::Set` escribe el ajuste de inmediato; `Features::NeedsRestart` compara el estado deseado
  actual (incluida la supresión del modo streamer) con el estado congelado (`Features.cpp:119-145`).
- **El modo streamer suprime 8 módulos al congelar**: `Music`, `Subtitles`, `Palettes`, `Stages`,
  `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`. No suprime `Privacy`,
  `NetcodePatches`, `NetplayWindow`, `Training`, `Replays` ni `Graphics` (`Features.cpp:15-31`). Esto
  se aplica también a módulos habilitados por add-ons.

## Desactivar un add-on no apaga un módulo

`AddonManager::SetEnabled` persiste `[Addons] Off`/`Order` y, cuando corresponde, recarga scripts Lua;
**no** reescribe `Modules.ini` ni limpia flags congelados. Los add-ons que declaran módulos establecen
un requisito de reinicio (`src/Addons/AddonManager.cpp:1097-1138`). Si un módulo fue habilitado por un
add-on en una sesión anterior, la siguiente sesión depende del valor del módulo en `Modules.ini` y de
si algún add-on habilitado todavía lo solicita. Véase D-05.

## Add-ons solo de módulo y de módulo+asset

Un add-on con `Modules = ...` y sin `Entry`/`Native` es válido: habilita los módulos antes del
congelamiento y aporta sus carpetas de assets (el descubrimiento de assets es por convención de
directorio; véase [asset-packs.md](asset-packs.md)). Desactivarlo surte efecto en el siguiente
lanzamiento.

Ejemplo (sintético):

```ini
[Addon]
Id = example-stage-enabler
Name = Example Stage Enabler
Version = 1.0.0
Modules = Stages, ModPacks
```

## Tokens de módulo aceptados en `addon.ini`

- Claves: `Modules`, `Module`, `EnablesModule` (todas acumuladas)
  (`src/Addons/AddonManifest.cpp:129-130`).
- Los tokens se dividen por espacio, coma, `|` o `;`; los tokens vacíos se omiten
  (`AddonManifest.cpp:34-55`).
- La coincidencia no distingue mayúsculas/minúsculas contra las 14 claves del catálogo
  (`AddonManager.cpp:960-974`).

## Fuentes

- `src/Core/Config/FeatureCatalog.cpp:5-20`
- `src/Core/Config/settings.def:28-29,285-299`
- `src/Core/Config/default_ini.h:208-223`
- `src/Core/Config/Features.cpp:15-145`
- `src/Core/Config/ConfigLayout.cpp:17-53,84-98`
- `src/Core/Boot/dllmain.cpp:145-160,400-401,443-448`
- `src/Addons/AddonManager.cpp:960-974,1022-1138`
- `src/ModLoader/LoaderConfig.cpp:43-57,102-115,132-170,172-230`
- `MODDING_GUIDE.md:296-298` (afirmación documental, incompleta)
