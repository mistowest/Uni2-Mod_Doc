# Discrepancias entre documentación y código fuente

El `MODDING_GUIDE.md`, la carpeta `wiki/` y el `README.md` de UNI2-IM son útiles, pero van por detrás
del código fuente. Esta página registra desacuerdos encontrados al auditar el repositorio en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). **El código fuente se trata como autoritativo
para el comportamiento de UNI2-IM**; las afirmaciones documentales se enumeran para no inducir a error
a los lectores.

Al citar esta página en otro lugar, cita el ID de la discrepancia (D-01, D-02, …).

## D-01 — Versión de la API nativa de add-ons: la guía dice 2, la fuente define 7

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:238` dice usar `UNI2_ADDON_API_VERSION = 2`; `:255` comprueba `host->apiVersion < 2u`; `:269` la llama "`Uni2AddonHost` v2". |
| Fuente | `src/Addons/AddonApi.h:6` define `UNI2_ADDON_API_VERSION 7u`; `src/Addons/AddonManager.cpp:784` asigna `host.apiVersion = UNI2_ADDON_API_VERSION`; la struct de host abarca desde `AddonApi.h:86` con muchos callbacks más allá de la descripción v2. |

**Impacto:** los add-ons creados con el ejemplo de la guía siguen funcionando (comprueban `< 2u`, que
v7 satisface), pero desconocen campos más nuevos del host. La documentación de este repositorio
describe v7.

## D-02 — Omisiones e inexactitudes en la referencia de la API Lua

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:139-224` "Referência rápida da API `uni2`" enumera un subconjunto de funciones. `:147` enumera funciones de `uni2.mem` hasta `write_i32` y `read_rva_i32`/`write_rva_i32` sin `write_u16`/`write_u8`. `:144` enumera eventos `frame`, `hud`, `game_started`, `game_ended`, `shutdown`; la raíz `setting` y el estilo de registro `on` solo se representan parcialmente. |
| Fuente | `src/Addons/LuaBindingsCore.cpp:1357-1372` registra funciones raíz, incluidas `on` y `setting`; `:1393-1405` registra `mem.write_u16` y `mem.write_u8`; `:1448-1462` registra funciones compactas de replay `is_compact`, `pack_compact`, `unpack_compact`, `inspect_compact`; `LuaBindingsMedia.cpp:759-774` registra `ui.image`, `ui.draw_image`, `ui.image_button`, `ui.selectable`, `ui.progress_bar`, `ui.get_clipboard`, `ui.begin_child`, `ui.end_child`, `ui.push_id`, `ui.pop_id`, `ui.begin_group`, `ui.end_group`, `ui.input_text_multiline`, muchas ausentes de la fila `ui` de la guía. |

**Impacto:** los autores de add-ons que solo se apoyan en la guía pasan por alto funciones que existen.
La lista completa de registros verificados en la fuente está en
[lua-api.md](../improvement-mod/lua-api.md). Los nombres están confirmados en la fuente; las
semánticas individuales no se auditaron.

## D-03 — Lista de módulos: la guía enumera 7 de 14 claves

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:296-297` dice que los valores admitidos de `Modules =` son `Stages`, `Graphics`, `GamePatches`, `Music`, `Subtitles`, `VoicesAndSound`, `CharacterArt`. |
| Fuente | `src/Core/Config/FeatureCatalog.cpp:5-20` define 14 módulos: esos siete más `Privacy`, `NetcodePatches`, `NetplayWindow`, `Training`, `Palettes`, `Replays`, `ModPacks`. `src/Addons/AddonManager.cpp:960-974,1028-1042` resuelve cualquiera de las 14 claves sin distinguir mayúsculas/minúsculas. |

**Por qué la confusión:** los siete enumerados son los módulos "pesados" que tienen valor
predeterminado 0 en `src/Core/Config/settings.def:285-298`; los otros siete tienen valor predeterminado
1 allí. Las 14 son tokens válidos.

## D-04 — `Assets = ...` en `addon.ini` es solo visual

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:283-294` presenta `Modules = ...` y `Assets = ...` como activación de módulos y provisión de assets, y `:299-303` enumera carpetas de assets "reconhecidas automaticamente em add-ons ativados". |
| Fuente | `src/Addons/AddonManifest.cpp:131-132` guarda `Assets` como string; el loader solo lo muestra (`src/ModLoader/LoaderUi.cpp:613-614`). Los consumidores escanean `UNI2-IM\Assets\<Type>` y luego cada carpeta de add-on habilitado (`BasePals.cpp:96-105`, `BundledPack.cpp:114-117`, `StageIcons.cpp:93-99`, `BundledShaders.cpp:115-118`), independientemente del campo `Assets`. |

**Impacto:** las carpetas de assets funcionan por convención de directorio en cualquier add-on
habilitado; `Assets` es texto descriptivo, no una puerta.

## D-05 — Desactivar un add-on no apaga módulos ni descarga assets

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:305`: "Quando o add-on é desativado no `UNI2ModLoader.exe`, o módulo volta a ficar desligado e seus assets não são carregados." |
| Fuente | La activación de módulos ocurre una vez antes del congelamiento (`AddonManager.cpp:1022-1044`, `Features.cpp:60-82`). `AddonManager::SetEnabled` solo reescribe la configuración y recarga Lua cuando corresponde; los add-ons nativos requieren reinicio, y los módulos declarados por un add-on establecen `g_needsRestart` (`AddonManager.cpp:1097-1138`). Desactivar no reescribe `Modules.ini` ni limpia flags congelados. Las cachés/escaneos únicos de assets persisten (`BasePals.cpp:143-176`, `BundledPack.cpp:107-123`, `StageIcons.cpp:173-176`). |

**Impacto:** trata el reinicio como obligatorio tras alternar módulos o add-ons nativos, y no esperes
que `Modules.ini` cambie automáticamente.

## D-06 — La instalación desde repositorio de GitHub no tiene fallback de zipball de `main`

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:313`: "Publique um `.zip` na aba **Releases** (ou deixe apenas o branch `main` — o Mod Loader também sabe baixar o zipball automaticamente!)". |
| Fuente | Las instalaciones por GitHub resuelven el manifiesto de la última release (`addon-manifest.json`, fallback `manifest.json`) y un asset ZIP de release (`src/ModLoader/AddonReleaseFetch.cpp:8-82`, `src/ModLoader/AddonStore.cpp:1161-1203`). No se encontró ninguna ruta de branch/zipball. |

## D-07 — `addons/catalog.json` es una entrada de empaquetado, no el catálogo activo

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:277` dice que un add-on puede adjuntar `addon-manifest.json` a su GitHub Release y "ser listado em `addons/catalog.json` para aparecer na loja do UNI2 Mod Loader". |
| Fuente | `addons/catalog.json` solo lo lee `tools/package_addons.ps1:56-75` para emitir entradas en el asset de release `addons-manifest.json`; los clientes obtienen `addons-manifest.json` de la última release oficial (fallback archivo local) y/o `repo.txt` (`AddonStore.cpp:1302-1391`). El `addons/catalog.json` versionado es `{"schemaVersion":1,"externalAddons":[]}`. |

**Impacto:** el `addon-manifest.json` de la release es lo que leen los clientes para un add-on
externo; listar en `catalog.json` solo afecta a futuros paquetes oficiales.

## D-08 — Recuento de archivos de instalación/desinstalación y ubicación de configuración

| Lado | Evidencia |
|---|---|
| Docs | `README.md:19` enumera tres ejecutables (`dinput8.dll`, `UNI2ModLoader.exe`, `UNI2IMUpdater.exe`), pero `README.md:27,29` dice "delete those files"/"Same two files"; `wiki/Installing.md:9,17` dice "two files" y "delete both files". `README.md:60` dice que toda configuración vive en el ini junto a la DLL; `wiki/The-ini-file.md:9-24` omite `Addons.ini`, `ModLoader.ini` y `RepoSync.ini`. |
| Fuente | `tools/package.ps1:77-91` empaqueta tres ejecutables. La configuración está dividida entre `UNI2-IM\Config\*.ini` y `Data\*.ini` (`src/Core/Config/ConfigLayout.cpp:17-53`), incluido `Config\Addons.ini` (`:27`); el loader también guarda `Config\ModLoader.ini` y `UNI2ModLoader.ini` junto al loader. |

## D-09 — La lista de red/privacidad está incompleta

| Lado | Evidencia |
|---|---|
| Docs | `README.md:90-102` dice "This is everything it does over the network" y enumera comprobación de actualizaciones, actualizaciones, compartición de paletas y subida de replays. |
| Fuente | También activos en red: comprobaciones de actualización de add-ons y sincronización de `repo.txt` (`CheckAddonUpdates=1` por defecto, `src/Core/Config/settings.def:29`; `AddonUpdateCheck.cpp:1472-1479`), descargas de catálogo/manifiesto/icono/ZIP del loader (`AddonStore.cpp:1336-1468`) y `UpdateOnStart` opcional (`LoaderConfig.cpp:196-205`). |

**Impacto:** no se encontró evidencia de telemetría, pero el inventario de red documentado no es
exhaustivo.

## D-10 — Valores predeterminados de módulos de instalación limpia vs. reparación sin documentar

| Lado | Evidencia |
|---|---|
| Docs | Ningún doc revisado de UNI2-IM explica la diferencia. |
| Fuente | Una división realmente limpia escribe `default_ini.h:208-223` con las 14 claves de `[Modules]` = 1; la reparación posterior/claves ausentes usan `settings.def:285-298`, donde 7 son 1 y 7 son 0 (`ConfigBoot.cpp:22-46`, `ConfigFiles.cpp:135-174`, `Settings.cpp:202-218,348-369`). La base limpia del loader refleja la división de 7 activos (`LoaderConfig.cpp:132-170`). |

## D-11 — "Fallback de branch" del manifiesto de release externa y paquetes de Drive

| Lado | Evidencia |
|---|---|
| Guía | `MODDING_GUIDE.md:317-320` dice que pegar un enlace de Google Drive instala un paquete de varios add-ons "de uma só vez". |
| Fuente | Las descargas directas/de Drive están soportadas (`AddonStore.cpp:733-782,1205-1287`) y los ZIP de varios add-ons se detectan, pero todo archivo directo/de Drive dispara la advertencia "Direct archive download without a signed release manifest or SHA-256 checksum" y exige confirmación del usuario; el archivo debe ser un ZIP. |

## D-12 — Afirmaciones de formato de la wiki de UNI2-IM: partes verificadas e incógnitas restantes

No son contradicciones con la fuente; son afirmaciones documentales comprobadas contra el juego
instalado y la fuente cuando fue posible. Los relevamientos de solo lectura de 0.4.0 (E-010–E-020)
cambiaron el estado de varios elementos:

- `wiki/Stage-models.md` describe el contenedor `fbxex`, formatos DDS (DXT1/3/5, sin mipmaps),
  cabeceras `.img`, y afirma que los escenarios son carpetas sueltas bajo `bg\bgNNN`.
  - **Verificado estructuralmente (CONFIRMED para los bytes observados):** 29 directorios de
    escenario (`bg001`–`bg028`, `bg090`) contienen `bg.fbx.bin`; los 29 empiezan por `fbxex\0\0\0` +
    8 bytes de cabecera a cero, contienen 4 bloques y se analizan sin problemas; los
    recuentos/orden/nombres/tipos/fotogramas de anime coinciden con `bg.fbx.json` en 29/29 (los
    valores de material coinciden salvo el redondeo decimal del JSON en 6 escenarios). Los
    directorios de escenario contienen 735 `.dds` (DXT1 443, DXT5 270, DXT3 22; ningún DDS de
    escenario tiene `mipmap_count > 1`). Las 84 entradas `.img` tienen una cabecera de cinco i32
    `(0, 7, 2, dword3, dword4)`, y `StageArchive.cpp:67-72` comprueba los primeros 8 bytes como magic.
    Véase [fbxex-stage-model.md](../formats/fbxex-stage-model.md), E-017 y E-018.
  - **No verificado / corregido:** en la instalación inspeccionada, los archivos de escenario son
    entradas de archivo dentro de `d/`, no un directorio `bg\` suelto; la descripción de "carpeta
    suelta" se aplica como máximo a carpetas de overlay de mods (`UNI2-IM\Mods\bg\...`). La
    afirmación de que el mod "rebuilds all 28 shipped stages byte for byte" no se verificó aquí: 29
    directorios llevan `bg.fbx.bin` (incluido `bg090`), y este proyecto no tiene escritor de modelos
    ni prueba independiente de reconstrucción byte a byte. La semántica de conversión/renderizado en
    runtime sigue siendo **UNKNOWN**.
- `wiki/Voices-and-sound.md` afirma que el motor solo lee WAV de su propio archivo, que un WAV suelto
  suena en silencio y que se requiere Ogg Vorbis (WAV/MP3 se convierten y almacenan en caché).
  - **Observado (CONFIRMED solo el contenedor):** las 11,907 entradas `.wav` son RIFF/WAVE PCM, tag 1,
    48 kHz, 16 bits, 0 errores de análisis (E-020). Las afirmaciones de sustitución en
    runtime/archivos sueltos no se verifican aquí; nuestro kit no procesa audio.
- `wiki/Palettes.md` afirma que `.pal` es el formato propio del juego "the one Hantei-kun writes".
  - **Observado (CONFIRMED solo la estructura):** los 114 archivos `.pal` miden 133,136 B cada uno con
    cabecera `(65535, 1, 0, 130)` y 130 bloques de 1,024 B; el RGB del bloque 0 coincide con las
    entradas RGB `PLTE` de los 30 PNG `BasePals` instalados (solo correlación observada). El formato
    binario `.pal` y la semántica de slot/disfraz en runtime siguen siendo **UNKNOWN**; el registro
    sigue en `unknown` sin herramientas. Véase E-014.

## Informar nuevas discrepancias

Añade una entrada con ID, ambos lados, referencias de línea y el impacto. Verifica primero contra el
commit fijado; si upstream ha cambiado, anota el nuevo commit.
