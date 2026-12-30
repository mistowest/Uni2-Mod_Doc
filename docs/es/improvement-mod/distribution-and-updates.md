# Distribución, catálogos y actualizaciones

UNI2-IM distribuye tres ejecutables, dos scripts de empaquetado y varios manifiestos JSON/INI
distintos. Esta página los separa, describe el flujo de instalación/actualización verificado en la
fuente y enumera los controles de seguridad y sus límites.

**Confianza:** CONFIRMED (source) para formatos de manifiesto, comprobaciones de host, reglas de
checksum, límites de archivo, salida de empaquetado y flujo de actualización en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. El comportamiento de red (redirecciones WinINet/TLS,
límites de la API de GitHub), el bloqueo de archivos de Windows y los flujos de GUI en runtime **no se
ejecutaron** aquí y siguen UNKNOWN.

## Los manifiestos y quién lee cada uno

Cinco archivos de nombre parecido tienen dueños y consumidores distintos:

| Archivo | Escrito por | Leído por | Papel |
|---|---|---|---|
| `UNI2-IM\Addons\<folder>\addon.ini` | Autor del add-on | Juego, loader | Manifiesto de add-on instalado (sección `[Addon]`). |
| `UNI2-IM\Addons\<folder>\.addon-source.json` | Loader/store/actualizador | Store, actualizador en el juego | Metadatos de origen: `url`, `tag`, `version`, `sha256`, `source`, `id` (`src/ModLoader/AddonStore.cpp:29-44,333-347`). |
| `addons/catalog.json` (repositorio upstream) | Mantenedores | Solo `tools/package_addons.ps1` | Entrada de empaquetado `{"schemaVersion":1,"externalAddons":[...]}`; versionado vacío (`addons/catalog.json:1-4`). **No** es el catálogo de runtime. |
| `addons-manifest.json` (asset de release oficial) | `tools/package_addons.ps1` | Loader/store, actualizador en el juego | Esquema v2: paquete oficial de assets más catálogo (`modVersion`, `assetsName`, `assetsBytes`, `assetsSha256`, `addonCount`, `addons[]`). |
| `addon-manifest.json` (fallback `manifest.json`) en la release de GitHub de un add-on | Autor externo del add-on | `AddonReleaseFetch` | Metadatos de la última release por add-on + nombre/SHA-256 del asset ZIP. |
| `manifest.json` en una release del núcleo | `tools/package.ps1` | `UNI2IMUpdater.exe` | Manifiesto de checksum del núcleo con esquema v1: `version`, `tag`, `channel`, `os`, `arch`, `assetName`, `sha256`, nombres de entrada, `variants`. |

`addons/catalog.json` **no** es el catálogo activo de la store (D-07): los clientes obtienen
`addons-manifest.json` de la última release oficial (fallback copias locales) y añaden entradas de
`repo.txt` (`src/ModLoader/AddonStore.cpp:1302-1391`).

## Empaquetado

### Núcleo (`tools/package.ps1:65-118`)

- Compila `UNI2_IM.vcxproj`, `UNI2ModLoader.vcxproj`, `UNI2IMUpdater.vcxproj`, salvo `-SkipBuild`.
- Prepara exactamente `dinput8.dll`, `UNI2ModLoader.exe`, `UNI2IMUpdater.exe`; elimina
  `steam_appid.txt`; comprime en `export/UNI2-Improvement-Mod-<version>-dll-only.zip`.
- Escribe `export/manifest.json` (esquema 1) con el SHA-256 en minúsculas del ZIP, los tres nombres de
  entrada y un array `variants` (`dll-only`).

### Paquete de assets (`tools/package_addons.ps1:37-87`)

- Copia `resource/basepals`, `resource/patches`, `resource/stageicons` y
  `resource/shaders/examples` (excluyendo `examples.zip`) a `export/UNI2-IM-Assets-<version>/` en
  `BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`.
- Comprime en `UNI2-IM-Assets-<version>.zip`, calcula tamaño y SHA-256 en minúsculas.
- Convierte entradas de `addons/catalog.json` en elementos de catálogo con `source: "github"`, `repo` y
  `url = repo`; aquí no se emite ninguna URL de descarga ni checksum por add-on (`:56-75`).
- Escribe `export/addons-manifest.json` (esquema 2).

### Automatización del repositorio

En el commit fijado, `.github/workflows/` contiene solo `wiki.yml` (publica `wiki/*.md` en la wiki de
GitHub). No hay workflow de compilación de release, firma o atestación versionado. `README.md:85-88`
dice que cada release se construye en GitHub con una atestación verificable; esa afirmación es una
declaración documental no demostrada por la automatización versionada (el propio proceso de release no
se observó). Véase [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Rutas de instalación del loader y la store

`UNI2ModLoader.exe` gestiona add-ons, File Mods, alternancia de módulos, actualización de catálogo e
inicio del juego (`src/ModLoader/`). Encuentra el juego por su propio directorio,
`UNI2ModLoader.ini [Loader] GameDir`, o por la biblioteca de Steam de la app `2076010`
(`src/ModLoader/LoaderConfig.cpp:61-95`; `src/Core/info.h:31-34`).

`AddonStore` acepta:

- carpetas locales y ZIP,
- URLs HTTPS y enlaces de Google Drive,
- URLs de repositorio GitHub (`https://github.com/<owner>/<repo>`),
- elementos del catálogo oficial y assets de release,
- entradas de `repo.txt`.

Arrastrar y soltar va a `AddonStore` solo si la carpeta soltada, un hijo directo o cualquier entrada ZIP
contiene `addon.ini`; en caso contrario va a `PackStore` como File Mod
(`src/ModLoader/LoaderUi.cpp:1554-1606,1686-1700`; `src/ModLoader/Main.cpp:80-94`).

### Instalación desde repositorio GitHub

- Las URLs de repositorio deben analizarse como `https://github.com/<owner>/<repo>` (owner/repo de
  1–100 caracteres de `[A-Za-z0-9._-]`, no `.`/`..`) (`src/ModLoader/AddonCatalog.cpp:281-338`).
- La resolución usa el `addon-manifest.json` de la última release (fallback `manifest.json`) y un asset
  ZIP de release (`src/ModLoader/AddonReleaseFetch.cpp:8-82`;
  `src/ModLoader/AddonStore.cpp:1161-1203`). **No hay fallback de branch ni de zipball de `main`**
  (D-06), pese a `MODDING_GUIDE.md:313`.

### Instalación por URL directa y Google Drive

- Las URLs directas deben ser HTTPS, host no vacío, sin caracteres de control y sin userinfo `@`
  (`AddonCatalog.cpp:110-174`). El soporte de host de Google Drive se limita a `drive.google.com` y
  `drive.usercontent.google.com` con IDs de archivo de 1–128 caracteres `[A-Za-z0-9_-]`
  (`AddonStore.cpp:356-408`); las descargas reintentan una vez mediante el formulario HTML de
  confirmación (`:733-782`).
- Todo archivo directo/de Drive recibe la advertencia `"Direct archive download without a signed release
  manifest or SHA-256 checksum."`, no tiene verificación de checksum y exige confirmación del usuario
  (`AddonStore.cpp:1248-1287`). Debe ser un ZIP.

### Instalación por asset de release

- Las URLs de descarga deben pasar `IsTrustedGitHubUrl` (`https://`, host exacto `github.com` /
  `api.github.com` o un host de más de 22 caracteres terminado en `.githubusercontent.com`, sin userinfo
  `@`) (`AddonCatalog.cpp:161-187`). El análisis de asset de release usa una allowlist de host aún más
  estricta (`github.com`, `api.github.com`, `objects.githubusercontent.com`,
  `release-assets.githubusercontent.com`) (`src/Web/GitHubRelease.cpp:59-86,88-135`).
- Manejo de SHA-256 (`AddonStore.cpp:1055-1159`): una discrepancia es fallo duro; un checksum ausente o
  malformado en una instalación normal de add-on es advertencia y exige confirmación. Durante la
  **inicialización oficial de assets**, cualquier advertencia de inspección aborta la instalación
  (`AddonStore.cpp:2280-2397`).

### Inspección de archivos y carpetas

Fuentes: `src/ModLoader/AddonCatalog.cpp:203-279`; `src/ModLoader/AddonStore.cpp:419-672`;
`src/Core/Formats/ZipArchive.cpp:19-22`; `src/Web/Http.cpp:19-25`.

- Los ZIP deben tener magic `PK`, listado no vacío y solo rutas de entrada seguras (sin barra inicial,
  `:`, caracteres de control, `.`/`..`, segmentos con punto/espacio final o nombres de dispositivo
  reservados de Windows). Cualquier ruta insegura es error duro.
- Los ZIP de 500 MiB o más reciben una advertencia de archivo grande.
- Las extensiones bloqueadas de ejecutable/script (`.exe .com .bat .cmd .ps1 .psm1 .vbs .vbe .js .jse
  .wsf .wsh .msi .msp .scr .pif .hta .lnk .reg .inf .cpl .jar .sys .drv .ocx .url`) y las extensiones
  de binario nativo (`.dll .asi .pyd .node`) producen **advertencias que exigen confirmación**, no
  rechazo incondicional.
- Las instalaciones por carpeta rechazan cualquier reparse point (`FILE_ATTRIBUTE_REPARSE_POINT`) como
  error duro y escanean el contenido recursivamente.
- La extracción prepara en `%TEMP%\uni2_addon_stage_<tick>`. Límites de ZIP: directorio central de
  32 MiB, 16.384 entradas, 64 MiB por entrada, 256 MiB extraídos en total; los CRC se verifican y los
  destinos de reparse se rechazan.
- Límites HTTP: timeout de conexión de 20 s, timeout de recepción de 60 s, tope de texto de 4 MiB, tope
  de descarga de 512 MiB, flags no-cache/no-UI, estado HTTP ≥ 400 falla. SHA-256 usa CryptoAPI.

### Diseño instalado y metadatos

- Se elimina una única raíz ZIP compartida de nivel superior; el descubrimiento de `addon.ini` llega
  hasta profundidad 2. Varios add-ons en un ZIP se instalan en carpetas individuales; una carpeta única
  se actualiza en el sitio. Los archivos sin manifiesto se copian como árbol a una carpeta de add-on, o
  a `<game>\mods\<fallback>.zip` cuando la ruta es una instalación de pack
  (`AddonStore.cpp:784-1053,1128-1158,1259-1286`).
- `.addon-source.json` se escribe solo para instalaciones de carpeta única y guarda el SHA esperado si
  se suministra; en caso contrario, el SHA calculado cuando está disponible
  (`AddonStore.cpp:1042-1048,1211-1218`).
- Los nombres de carpeta de add-on se sanean a alfanuméricos más `- _ . space`, se recortan, máximo 64
  caracteres, se rechazan radicales de dispositivo reservados, con fallback `addon`
  (`AddonStore.cpp:194-256`).
- Los iconos se descargan solo desde URLs de GitHub confiables a `UNI2-IM\Cache\AddonIcons\`, deben
  tener de 8 bytes a 2 MiB con magic PNG; si no, se eliminan/omiten
  (`AddonStore.cpp:435-454,1393-1419`).

### Inicialización oficial de assets

Al inicio del loader, si un directorio de juego es válido, `HasImAssets` es falso (carpetas
BasePals/Patches/StageIcons ausentes), `OfficialAssetsInstalled` no está definido y la store está
ociosa, el loader inicia la inicialización del paquete oficial
(`src/ModLoader/LoaderUi.cpp:1078-1118`; `src/ModLoader/LoaderConfig.cpp:221-240`). Obtiene la última
release, analiza `addons-manifest.json`, recurre a escanear assets de release buscando un `.zip` cuyo
nombre contenga `IM-Assets`, descarga a `%TEMP%`, verifica SHA-256 cuando está presente, inspecciona el
ZIP, extrae a un directorio temporal, comprueba reparse points, copia a `UNI2-IM\Assets` y define
`[Loader] OfficialAssetsInstalled=1` (`AddonStore.cpp:2218-2397`).

## Actualizaciones de add-ons en el juego y `repo.txt`

- `AddonUpdateCheck::Start` se ejecuta durante `AddonManager::Initialize`. Arranca cuando el directorio
  del juego tiene un `repo.txt` no vacío, o cuando `[Mod] CheckAddonUpdates` (predeterminado `1`) está
  habilitado y hay al menos un add-on instalado (`src/Addons/AddonUpdateCheck.cpp:1472-1479`;
  `src/Core/Config/settings.def:29`).
- `repo.txt` acepta `owner/repo`, `https://github.com/owner/repo`, URLs directas `http(s)://` y enlaces
  de archivo de Google Drive/GitHub directo; los comentarios empiezan por `#` o `;`, las entradas se
  deduplican (`src/ModLoader/RepoList.cpp:15-122,177-238`). El analizador acepta URLs directas
  `http://`, pero las rutas de instalación exigen HTTPS, así que esas entradas son efectivamente
  inutilizables (`RepoList.cpp:201-220`; `AddonUpdateCheck.cpp:897-898`;
  `AddonStore.cpp:1215-1218`).
- El loader lee `repo.txt` del directorio del juego y del directorio del loader y los combina; la
  comprobación en el juego lee solo el directorio del juego (`AddonStore.cpp:1289-1300`;
  `AddonUpdateCheck.cpp:869-873`).
- Las instantáneas instaladas provienen de `addon.ini` más `.addon-source.json`. Los add-ons sin URL de
  origen (o que coinciden con el repositorio oficial) consultan el `addons-manifest.json` oficial; los
  demás repositorios GitHub consultan su propio manifiesto de última release
  (`AddonUpdateCheck.cpp:1003-1027,1056-1170`).
- **Aplicar:** exige una URL de descarga GitHub confiable; verifica el checksum cuando está presente
  (ausente/malformado advierte, discrepancia falla); inspecciona el ZIP; las advertencias de contenido
  se suprimen solo cuando no hay advertencias y el dueño del repositorio coincide con el dueño del
  repositorio oficial; de lo contrario exigen confirmación (`AddonUpdateCheck.cpp:783-806,1243-1318`).
- La extracción prepara en `%TEMP%\uni2_ingame_addon_<tick>` y copia sobre el objetivo **sin borrar
  archivos obsoletos** (`AddonUpdateCheck.cpp:955-1001`). Los add-ons puramente Lua programan
  `ReloadLua`; todos los demás requieren reinicio (`:1220-1240`).
- Los archivos sin manifiesto sincronizados desde `repo.txt` se convierten en File Mods en
  `<game>\mods` y se rastrean en `UNI2-IM\Config\RepoSync.ini [Packs]`
  (`AddonUpdateCheck.cpp:682-747,808-953`; `RepoList.cpp:124-147,277-310`).

### Comparación de versiones

`AddonCatalog::NeedsUpdate` elimina una `v` inicial. Si ambas versiones son numéricas, compara hasta
cuatro enteros (`sscanf("%d.%d.%d.%d")`): mayor actualiza, menor omite, igual recurre a discrepancia de
SHA solo cuando ambos SHAs están presentes. En caso contrario compara tags sin distinguir
mayúsculas/minúsculas, luego SHA, luego trata cualquier versión/tag remoto no vacío como actualización
(`src/ModLoader/AddonCatalog.cpp:363-378,645-683`; `src/Web/GitHubRelease.cpp:14-28,167-186`).
Los sufijos de pre-release o no numéricos **no** se ordenan con reglas semver.

## Comprobación de actualización del núcleo y actualizador

- **Comprobación:** se ejecuta cuando `[Mod] CheckForUpdates` (predeterminado `1`) está habilitado.
  Solicita `https://api.github.com/repos/Zanaylo/UNI2-Improvement-Mod/releases?per_page=30`, filtra
  borradores y pre-releases, ordena por versión numérica descendente y compara con `UNI2_IM_VERSION`
  (`src/Core/info.h:23-25`; `src/Web/UpdateCheck.cpp:20-135,230-247`;
  `src/Core/Config/settings.def:28`). Omitir una actualización guarda `[Mod] SkippedUpdate`.
- **Traspaso en el juego:** `UpdateInstall` espera hasta 15 s a que los datos de guardado queden ociosos,
  lanza `UNI2IMUpdater.exe --update --parent <pid>`, vuelca el INI y sale. Exige el actualizador junto a
  `uni2.exe` (`src/Web/UpdateInstall.cpp:16-133`).
- **Actualizador independiente:** localiza la carpeta del juego/Steam y lee la versión del DLL
  instalado en los metadatos de versión PE (`src/Updater/Standalone.cpp:179-218,235-315`). Selecciona un
  ZIP de release no mínimo (exacto `UNI2-Improvement-Mod-<version>.zip`, si no el primero no
  `-minimal.zip`, si no cualquier `.zip`) (`src/Web/ReleasePackage.cpp:27-41,184-195`), descarga el ZIP
  y el `manifest.json` de la release, exige un SHA-256 exacto de 64 hex que coincida con el archivo y
  rechaza manifiestos ausentes/divergentes (`ReleasePackage.cpp:43-56,147-180,197-274`).
- **Entradas ZIP permitidas:** solo `dinput8.dll`, `UNI2IMUpdater.exe`, `UNI2ModLoader.exe` y archivos
  bajo `UNI2-IM/Assets/` o `UNI2-IM\Assets\`; `dinput8.dll` es obligatorio
  (`ReleasePackage.cpp:107-180,276-298`).
- **Aplicar/rollback:** prepara en `UNI2-IM\Updater\stage`, respalda los tres ejecutables en
  `UNI2-IM\Updater\backups\<tag>-<UTCstamp>`, copia los ejecutables preparados y hace rollback de los
  archivos tocados en caso de fallo (`src/Updater/Standalone.cpp:220-233,317-378`;
  `src/Updater/Install.cpp:229-283`). El relanzamiento prueba `steam://rungameid/2076010`, después
  `uni2.exe` (`src/Updater/Install.cpp:285-317`).
- **Assets preparados:** el actualizador no sustituye `UNI2-IM\Assets` directamente. En el siguiente
  inicio, `StagedAssets::Install` mueve `UNI2-IM\Updater\stage\UNI2-IM\Assets` a su sitio solo si el
  `dinput8.dll` preparado coincide con el tamaño y la hora de última escritura del DLL instalado
  (`src/Core/Boot/StagedAssets.cpp:20-34,57-74`).

## Evaluación de seguridad

**Controles presentes (confirmados en la fuente):**

- Requisito de HTTPS y allowlists de host para descargas de add-on/actualización.
- Topes estructurales de ZIP, comprobaciones de CRC, rechazo de recorrido de rutas y nombres reservados.
- Rechazo de reparse point durante la inspección de carpeta/ZIP y la instalación de assets preparados.
- Validación SHA-256 con rechazo duro en discrepancia para assets de release y actualizaciones del
  núcleo.
- Allowlist del actualizador del núcleo, respaldo de ejecutables y rollback.
- Prompts de confirmación del usuario para contenido de ejecutable/script/nativo y descargas
  directas/Drive.

**Límites (confirmados en la fuente):**

- **Sin firma de código ni verificación de firmas** de archivos. El actualizador verifica SHA-256 contra
  `manifest.json` obtenido por HTTPS/GitHub, no una firma criptográfica.
- Los checksums ausentes o malformados en instalaciones normales de add-on son advertencias, no fallos.
- Los archivos directos y de Drive no tienen checksum alguno.
- Los archivos de ejecutable, script y DLL nativa son advertencias que los usuarios pueden confirmar, no
  bloqueos. Una vez instalados, las DLL nativas y los scripts Lua se ejecutan con privilegios del
  juego/usuario.
- `repo.txt` puede disparar descargas/instalaciones automáticas. Las entradas directas/Drive siempre
  advierten y exigen confirmación; las entradas GitHub con checksum válido y sin advertencias pueden
  finalizar en algunas rutas sin confirmación.
- Las comprobaciones de host confiable difieren entre `AddonCatalog` y el análisis de asset de release
  (véase arriba).
- La lista de red/privacidad en el `README.md:90-102` upstream omite las comprobaciones de actualización
  de add-ons y la sincronización de `repo.txt` (predeterminado `CheckAddonUpdates=1`), las descargas de
  catálogo/manifiesto/icono/ZIP del loader y el `UpdateOnStart` opcional (D-09). No se encontró
  telemetría en el código auditado, pero el inventario del README está incompleto.

## Comportamiento de runtime no verificado

No probado en Windows aquí: redirecciones/TLS/proxy WinINet, límites de tasa de la API de GitHub sin
autenticación, resultados de la Papelera de reciclaje, relanzamiento por URI de Steam, carreras de
bloqueo de archivos entre el juego, `UNI2IMUpdater.exe --update` y `StagedAssets::Install`, semántica de
insensibilidad a mayúsculas/reparse de Windows, flujos de confirmación GUI y empaquetado PowerShell.

## Fuentes

- `src/Addons/AddonUpdateCheck.cpp:42-45,783-806,869-1001,1056-1170,1210-1250,1465-1490`
- `src/ModLoader/AddonCatalog.cpp:110-338,363-378,380-476,478-643,645-683`
- `src/ModLoader/AddonStore.cpp:29-44,194-256,333-454,493-672,733-782,784-1287,1289-1300,1336-1468,2218-2397`
- `src/ModLoader/AddonReleaseFetch.cpp:8-82`
- `src/ModLoader/RepoList.cpp:15-147,177-238,277-310`
- `src/ModLoader/LoaderConfig.cpp:43-115,172-240`
- `src/ModLoader/PackStore.cpp:94-158,219-374`
- `src/Core/Formats/ZipArchive.cpp:19-22`; `src/Web/Http.cpp:19-25`
- `src/Web/GitHubRelease.cpp:14-28,59-135,167-186`; `src/Web/UpdateCheck.cpp:20-135,230-247`
- `src/Web/UpdateInstall.cpp:16-133`; `src/Web/ReleasePackage.cpp:13-56,107-180,197-300`
- `src/Updater/Standalone.cpp:179-233,235-378`; `src/Updater/Install.cpp:184-317`
- `src/Core/Boot/StagedAssets.cpp:20-34,57-74`
- `tools/package.ps1:65-118`; `tools/package_addons.ps1:37-87`; `addons/catalog.json`
- `src/Core/info.h:3-34`; `src/Core/Config/settings.def:28-29`
- `README.md:85-102`; `MODDING_GUIDE.md:277,313,317-320` (afirmaciones documentales)
