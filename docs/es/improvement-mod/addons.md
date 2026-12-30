# Add-ons

Los add-ons de UNI2-IM son carpetas bajo `UNI2-IM\Addons\`. Una carpeta se convierte en add-on cuando
contiene `addon.ini`. Según el manifiesto, un add-on puede ser un add-on de script Lua, un add-on de
DLL nativa, un activador de módulo, un asset pack o una combinación.

**Confianza:** CONFIRMED (source) en el commit `0fb16f9d...` para descubrimiento, análisis de
manifiesto, activación y carga; el comportamiento en runtime de los scripts queda fuera de esta
auditoría.

## Diseño de carpetas

```text
UNI2-IM/
  Addons/
    <folder>/
      addon.ini              required manifest
      <scripts>.lua          referenced by Entry/Script
      <native>.dll           referenced by Native/Dll
      BasePals/...           optional asset folders (see asset-packs.md)
      Patches/...
      StageIcons/...
      Shaders/...
      .addon-source.json     written by loader/updaters for installed add-ons
  Config/
    Addons.ini               [Addons] Order/Off (pipe-separated IDs)
```

- Raíz: `AddonManager::Root()` devuelve `GetModRootPath("Addons")`
  (`src/Addons/AddonManager.cpp:63,1017-1020`).
- Descubrimiento (`AddonManager.cpp:907-958`): enumera subcarpetas directas, omite entradas que
  empiezan por punto y archivos, exige un `addon.ini` legible, lo analiza y guarda un registro con ID
  de manifiesto saneado. Las listas persistidas de orden/desactivados se indexan por ID de manifiesto,
  no por nombre de carpeta (`:931-935`).
- `[Addons] Order` y `[Addons] Off` son listas separadas por pipe guardadas en `Config\Addons.ini`
  (`AddonManager.cpp:63-67,888-905`; enrutamiento en `src/Core/Config/ConfigLayout.cpp:27`).

## `addon.ini`

Analizado por `AddonManifest::Parse` (`src/Addons/AddonManifest.cpp:75-138`). Reglas:

- Solo se lee la sección `[Addon]` (sin distinguir mayúsculas/minúsculas; el texto previo a cualquier
  sección cuenta como dentro). Las demás secciones se ignoran (`:81-103`). Las líneas que empiezan por
  `;` o `#` son comentarios (`:92-93`). Las claves se dividen en el primer `=`; claves y valores se
  recortan (`:105-111`).
- `Id`: se usa solo si es válido; en caso contrario, el nombre de la carpeta contenedora se usa como
  fallback (`:77-78,113-114`). Los IDs válidos tienen 1–64 caracteres, no son `.` ni `..` y no pueden
  contener bytes `<= 0x20` o `>= 0x7f` ni ninguno de `| [ ] / \ :` (`:57-71`).
- `Name`: se usa si no está vacío; en caso contrario, fallback al ID (`:78-79,115-116`).
- `Version`, `Author`: strings simples (`:117-120`).
- `Description` o `Note`: string simple (`:121-122`).
- `Entry` o `Script`: script de entrada Lua (`:123-124`). `IsLua()` es verdadero cuando no está vacío.
- `Native` o `Dll`: nombre de la DLL nativa (`:125-126`). `IsNative()` es verdadero cuando no está
  vacío.
- `Url`: se guarda (`:127-128`); el loader lo usa como URL de origen de fallback cuando
  `.addon-source.json` carece de una.
- `Modules`, `Module` o `EnablesModule`: listas de tokens concatenadas (`:129-130`); los tokens se
  separan por espacio, coma, `|` o `;` (`:34-55`). `IsModule()` es verdadero cuando no está vacío.
- `Assets`: se guarda como string libre (`:131-132`). **No controla la carga de assets**; véase D-04
  en [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).
- Las configuraciones al estilo `[AddonSettings]` se analizan por separado con
  `AddonSettings::Parse` (`:135`).

Los predicados de tipo de manifiesto se declaran en `src/Addons/AddonManifest.h:8-27`.

### Ejemplo (sintético)

```ini
[Addon]
Id = example-lua-addon
Name = Example Lua Add-on
Version = 1.0.0
Author = Example Author
Description = Minimal example.
Entry = main.lua
Url = https://github.com/example/example-lua-addon
```

## Activación al inicio

Fuente: `src/Addons/AddonManager.cpp:1022-1044`, `src/Core/Config/Features.cpp:60-82`,
`src/Core/Boot/dllmain.cpp:145-160`.

1. Antes de congelar los módulos, `AddonManager::PrepareBeforeFreeze()` crea la raíz de add-ons,
   descubre add-ons y, para cada add-on **habilitado** con tokens de módulo, resuelve cada token sin
   distinguir mayúsculas/minúsculas contra las 14 claves de `FeatureCatalog`
   (`AddonManager.cpp:960-974`) y llama a `Features::EnableTransient(id)`.
2. `Features::Freeze()` toma una instantánea del estado habilitado (menos las supresiones del modo
   streamer) para el proceso. Tras el congelamiento, `IsLoaded` devuelve la instantánea congelada.
3. Más tarde, `AddonManager::Initialize()` carga scripts Lua y DLL nativas habilitados e inicia el
   comprobador de actualizaciones.

Consecuencias (CONFIRMED source):

- La activación de módulos por add-ons es **solo en memoria**; no escribe `Modules.ini`.
- Los tokens de módulo desconocidos se ignoran.
- Los add-ons desactivados no aportan nada. Habilitar/deshabilitar un add-on surte efecto en el
  siguiente inicio para módulos y código nativo; los scripts Lua pueden recargarse en runtime
  (`AddonManager.cpp:1097-1138,1332-1361`).
- El modo streamer suprime un conjunto fijo de módulos al congelar (`Features.cpp:15-31`), incluidos
  los habilitados por add-ons.

## Add-ons Lua

- El script de entrada se resuelve mediante `AddonPaths::ResolveContained`, que rechaza rutas
  absolutas, formas con unidad/dos puntos, caracteres de control, segmentos `..` y rutas que escapan de
  la carpeta del add-on (incluidos destinos de reparse point) (`src/Addons/AddonPaths.cpp:69-129`;
  usado en `src/Addons/LuaHost.cpp:489-496`).
- Lua 5.4 está embebido; la API se expone mediante la tabla global `uni2`. Véase
  [lua-api.md](lua-api.md) para la lista de registros verificados en la fuente.
- La recarga en runtime (`ReloadLua`) descarga y recarga scripts Lua habilitados; no descarga plugins
  nativos ni vuelve a ejecutar la activación de módulos.

## Add-ons nativos

- El nombre de la DLL se resuelve con la misma comprobación de contención (`AddonManager.cpp:976-984`),
  se carga con `LoadLibraryA`, y se llama a `UNI2_AddonInit` con la tabla del host y la carpeta del
  add-on. `UNI2_AddonShutdown` es opcional en la carga y se guarda si está presente (`:986-1012`).
- Véase [native-api.md](native-api.md) para la versión 7 de la API, exports y campos del host.

## Add-ons solo de assets / solo de módulos

Un add-on puede tener solo `Modules = ...` y/o carpetas de assets. Sin `Entry` ni `Native`, activa
módulos (si los hay) antes del congelamiento y aporta carpetas de assets porque está habilitado. No
hay carga de Lua ni DLL. La clave `Assets` no es necesaria para el descubrimiento de assets.

## Eliminación y desactivación

- `AddonManager::SetEnabled` persiste el nuevo estado. Los add-ons nativos (incluidos add-ons solo de
  assets o solo de módulos sin Lua) establecen `g_needsRestart`. Los add-ons Lua disparan `ReloadLua`;
  si además declaran `Modules`, también se requiere reinicio (`AddonManager.cpp:1097-1138`).
- El loader escribe las mismas listas `Order`/`Off`; eliminar un add-on en el loader lo envía a la
  Papelera (`src/ModLoader/AddonStore.cpp:1794-1811`).
- Los consumidores de assets guardan en caché/escanean una vez (`BasePals.cpp:143-176`,
  `BundledPack.cpp:107-123`, `StageIcons.cpp:173-176`), así que la eliminación de assets en vivo no es
  fiable. Reinicia tras los cambios.

## Metadatos de publicación

Los add-ons instalados pueden llevar `.addon-source.json` con campos `url`, `tag`, `version`, `sha256`,
`source` e `id` (`src/ModLoader/AddonStore.cpp:29-44,333-347`). El actualizador en el juego y el loader
usan esto más los manifiestos de release para decidir si existe una actualización. Véase
[distribution-and-updates.md](distribution-and-updates.md).
