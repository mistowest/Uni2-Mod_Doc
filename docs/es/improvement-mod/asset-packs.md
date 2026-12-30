# Asset packs (BasePals, Patches, StageIcons, Shaders)

Además de los add-ons Lua/nativos, UNI2-IM carga cuatro tipos de **asset packs** desde
`UNI2-IM\Assets\<Type>` y desde cada carpeta de add-on habilitada. El descubrimiento de assets es por
convención de directorio; la clave `Assets = ...` en `addon.ini` solo se almacena y se muestra y
**no** controla la carga (D-04; `src/Addons/AddonManifest.cpp:131-132`; `src/ModLoader/LoaderUi.cpp:613-614`).

**Confianza:** CONFIRMED (source) para rutas, reglas de nomenclatura, orden de búsqueda, validación y
caché en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. El formato interno de los archivos
`.pack`, el contenido de los PNG y los resultados renderizados reales no se verifican aquí.

## Orden de búsqueda y caché

`AddonManager::EnabledFolders()` devuelve cada carpeta de add-on habilitada en el orden persistido,
independientemente de los textos `Modules` o `Assets` del manifiesto
(`src/Addons/AddonManager.cpp:877-886,941-957,1324-1330`).

Cada consumidor prefiere primero la carpeta principal de assets, después los add-ons habilitados en
orden y luego los recursos integrados compilados en `dinput8.dll` (cuando `UNI2_IM_FULL_EMBEDS` está
habilitado):

| Consumidor | Orden de búsqueda |
|---|---|
| BasePals | `UNI2-IM\Assets\BasePals` → `BasePals` de cada add-on habilitado → `UNI2-IM\Packs\<folder>\BasePals` → RCDATA integrado |
| Patches | `UNI2-IM\Assets\Patches` → `Patches` de cada add-on habilitado → `PATCHPACK` integrado |
| StageIcons | `UNI2-IM\Assets\StageIcons\stage-icons.pack` → `StageIcons\stage-icons.pack` de cada add-on habilitado → `STAGEICONS` integrado |
| Shaders | `UNI2-IM\Assets\Shaders` + `Shaders` de cada add-on habilitado → copiados una vez a `UNI2-IM\Shaders`; el runtime escanea solo `UNI2-IM\Shaders` |

Caché:

- BasePals almacena en caché cada búsqueda por `(character, set, revision)` (`BasePals.cpp:143-176`).
- Patches y StageIcons escanean una vez por proceso (`BundledPack.cpp:107-123`; `StageIcons.cpp:173-177`).
- Los ejemplos de shaders se instalan una vez por stamp de versión (`ShaderPack.cpp:456-491`).

**Reinicia después de cambiar los archivos de assets.** La eliminación o sustitución en vivo no es
confiable debido a estas cachés. Solo los scripts Lua tienen una ruta de hot-reload.

## BasePals

Fuente: `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105,109-176`.

BasePals son imágenes PNG buscadas por número de personaje, conjunto y revisión. Límites:

| Dimensión | Rango | Notas |
|---|---|---|
| Personaje | 0–127 (`kMaxChara 128`) | Número de 3 dígitos con ceros a la izquierda. |
| Conjunto | 0–3 (`kMaxSets 4`) | El conjunto 0 es el conjunto base del personaje. |
| Revisión | 0–3 (`kMaxRevisions 4`) | La revisión 0 es la actual. |

Nomenclatura de archivos (minúsculas para archivos en disco):

| Conjunto | Revisión | Nombre de archivo |
|---:|---:|---|
| 0 | 0 | `chrNNN.png` |
| 0 | 1–3 | `chrNNN_v1.png` … `chrNNN_v3.png` |
| 1–3 | 0 | `chrNNN_p1.png` … `chrNNN_p3.png` |
| 1–3 | 1–3 | `chrNNN_p1_v1.png` … (sufijo de conjunto y luego sufijo de revisión) |

Ejemplos: `chr002.png`, `chr002_v2.png`, `chr002_p1.png`, `chr003_p2_v1.png`.

Los nombres de recursos integrados usan los mismos radicales en mayúsculas (`CHR002`, `CHR002_V2`,
`CHR002_P1`, `CHR003_P2_V1`) como `RT_RCDATA`.

Reglas y límites:

- Los archivos se leen completos; los archivos vacíos se ignoran (`:50`). **No hay validación de
  firma mágica PNG, dimensión o tamaño** en este código; se acepta cualquier byte no vacío.
- `UNI2-IM\Packs\<folder>\BasePals` se escanea con un nivel de profundidad de carpeta, omitiendo
  carpetas ocultas que empiezan por punto (`:58-85`).
- Gana la primera fuente existente; no hay fusión entre capas.
- Qué contiene el PNG (diseño de hoja, muestras de color, miniaturas) es **UNKNOWN** aquí; véase
  [open-questions.md](../research/open-questions.md) Q-10.

## Patches

Fuente: `src/Game/Patches/BundledPack.cpp:38-123`.

- Solo se consideran archivos de nivel superior que coinciden con `*.pack` directamente dentro de
  `Patches\` (sin recursión).
- El ID del paquete es el nombre completo del archivo, incluido `.pack`. IDs duplicados: gana el
  primero, sin distinguir mayúsculas/minúsculas (`:27-36,51-54`).
- Los archivos vacíos se omiten (`:58-59`).
- Los paquetes integrados se enumeran del tipo de recurso `RT_RCDATA` `PATCHPACK` (`:72-105`).
- El escaneo ocurre una vez (`g_scanned`); el formato interno del paquete no se audita aquí.

Lo que estos paquetes modifican en el juego queda fuera de la evidencia verificada de este proyecto;
véase el resumen del módulo `GamePatches` en [modules.md](modules.md).

## StageIcons

Fuente: `src/Game/Stages/StageIcons.cpp:21-30,91-177`.

- Exactamente un archivo: `StageIcons\stage-icons.pack` (primero assets principales, luego add-ons
  habilitados, luego el recurso integrado `STAGEICONS` llamado `"stage-icons"`).
- El archivo debe tener al menos 16 bytes y comenzar con la firma mágica `SICN` y la versión
  little-endian `1` (`:138-143`). La cabecera tiene un stamp en el desplazamiento 8 y un recuento de
  tarjetas en el desplazamiento 12 (`:145,166`).
- Las entradas de tarjeta después de la cabecera de 16 bytes son: longitud de clave de 1 byte, bytes
  de la clave, desplazamiento `uint32` little-endian, tamaño `uint32` little-endian (`:148-164`). Las
  entradas fuera de límites se omiten; los directorios truncados detienen el análisis.
- Se carga una vez por proceso (`:173-177`).
- Cómo se asignan las claves a los escenarios (el informe describe `"<game-key>/<source>"` en
  minúsculas) y cómo se dibujan las tarjetas no se probaron en runtime aquí.

## Shaders

Fuentes: `src/D3D9/Post/BundledShaders.cpp:39-124`; `src/D3D9/Post/ShaderPack.cpp:21-28,109-154,456-499`;
`src/D3D9/Post/ShaderSource.cpp:17-27`.

Dos etapas:

1. **Siembra.** `BundledShaders::Scan` recopila archivos no vacíos de nivel superior de
   `UNI2-IM\Assets\Shaders` y de la carpeta `Shaders` de cada add-on habilitado (además de recursos
   `SHADERS` integrados). Al actualizar, `ShaderPack::InstallBundled` los copia a `UNI2-IM\Shaders`
   solo si `UNI2-IM\Shaders\installed.txt` no coincide con el stamp `"<UNI2_IM_VERSION> packs 3"`, sin
   sobrescribir nunca archivos existentes (`ShaderPack.cpp:463-487`).
2. **Runtime.** `ShaderPack` escanea solo `UNI2-IM\Shaders`, sin subcarpetas, con las extensiones
   `.hlsl`, `.ps`, `.fx`, `.slang`, `.glsl`, `.frag`, `.fsh`, ordenadas, con un máximo de 64 paquetes
   (`kMaxPacks 64`; `ShaderPack.cpp:21,109-154`; `ShaderSource.cpp:17-25`). `.hlsl`/`.ps` son pixel
   shaders HLSL, `.fx` se analiza como fuente al estilo ReShade y `.slang`/`.glsl`/`.frag`/`.fsh` se
   traducen (`ShaderSource.cpp:17-25`).

La carpeta `Shaders\` de un add-on es, por tanto, una **semilla**, no un directorio de runtime activo.
Editar un archivo en la carpeta `Shaders` de un add-on después de la primera instalación no
reemplazará la copia que ya está en `UNI2-IM\Shaders`.

## `Assets` en `addon.ini` es solo de visualización

`AddonManifest::Parse` almacena `Assets` como una cadena de formato libre (`AddonManifest.cpp:131-132`).
El loader la muestra en los detalles del add-on (`LoaderUi.cpp:613-614`), pero ningún consumidor de
assets la lee. Coloca los archivos en las carpetas convencionales `BasePals\`, `Patches\`,
`StageIcons\` o `Shaders\` dentro de la carpeta del add-on; se cargan mientras el add-on esté
habilitado.

## Assets oficiales y actualizaciones preparadas

- El loader puede inicializar el paquete oficial de assets en `UNI2-IM\Assets` (véase
  [distribution-and-updates.md](distribution-and-updates.md)).
- Una actualización del núcleo prepara los assets en `UNI2-IM\Updater\stage\UNI2-IM\Assets`. En el
  siguiente inicio, `StagedAssets::Install` los mueve a `UNI2-IM\Assets` solo si el `dinput8.dll`
  preparado coincide con el tamaño y la hora de última escritura de la DLL instalada
  (`src/Core/Boot/StagedAssets.cpp:20-34,57-74`).

## Higiene de assets

No copies a este repositorio PNG derivados del juego, archivos `.pack`, volcados de shaders u otros
assets extraídos. `uni2-mod-doc docs check` rechaza las extensiones comunes de assets. Véase
[CONTRIBUTING.md](../../../CONTRIBUTING.es.md) y [SECURITY.md](../../../SECURITY.es.md).

## Fuentes

- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105,109-176`
- `src/Game/Patches/BundledPack.cpp:38-123`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `src/D3D9/Post/BundledShaders.cpp:39-124`
- `src/D3D9/Post/ShaderPack.cpp:21-28,109-154,456-499`
- `src/D3D9/Post/ShaderSource.cpp:17-27`
- `src/Core/Boot/StagedAssets.cpp:20-34,57-74`
- `src/Addons/AddonManifest.cpp:131-132`; `src/ModLoader/LoaderUi.cpp:613-614`
- `MODDING_GUIDE.md:283-303` (afirmación documental, simplificada; D-04)
