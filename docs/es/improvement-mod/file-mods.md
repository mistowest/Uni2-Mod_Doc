# File mods (sustitución virtual de archivos)

UNI2-IM permite que los mods sustituyan archivos que el juego abre por nombre sin tocar `d/`.
Intercepta las APIs de archivo de Win32 (`CreateFileA/W`, `GetFileAttributesA/W`) y sirve archivos
coincidentes desde un índice virtual construido a partir de varias capas. Esta página describe el
comportamiento verificado en la fuente en el commit `0fb16f9d...`.

**Confianza:** CONFIRMED (source) para raíces, búsqueda, orden de capas y análisis de `mod.ini`. El
momento de carga en runtime (por ejemplo "captado en alrededor de medio segundo") es una afirmación
de la wiki de UNI2-IM y se etiqueta como tal donde se menciona.

## Raíces de sustitución

| Raíz | Fuente |
|---|---|
| `UNI2-IM\Mods` | Carpeta personal de sustituciones; `g_root = GetModRootPath("Mods")` (`src/Game/Files/ModFiles.cpp:615`). |
| `UNI2-IM\Packs` | Mod packs, como carpetas o archivos `.zip` (`src/Game/Files/ModPacks.cpp:26,1039`). |
| `<game>\mods` | Mods instalados en la carpeta del juego (`ModPacks.cpp:259-267`; también vigilada en `ModFiles.cpp:640-645`). |
| `UNI2-IM\Generated\ZipMods\<id>` | Caché de mods ZIP descomprimidos (`ModPacks.cpp:292-297`). |

`GetModRootPath(name)` resuelve a `<game>\UNI2-IM\<name>` (`src/Core/utils.cpp:84,133-136`).

## Orden de capas

`ModFiles::Rebuild` (`src/Game/Files/ModFiles.cpp:484-530`) construye el índice final. Como
`FileIndex::Add` usa la última escritura ganadora (`src/Core/FileIndex.cpp:113-116`), las capas
posteriores sustituyen a las anteriores para la misma clave. En orden:

1. **Mod packs** (si el módulo `ModPacks` está cargado): `ModPacks::Layer` recorre packs
   habilitados de abajo hacia arriba de la lista, así que los packs más arriba en el orden del
   usuario ganan (`ModPacks.cpp:846-856`; `ModFiles.cpp:497-498`).
2. **Capa de retratos** (si `CharacterArt` está cargado): `PortraitLayer::Layer`
   (`ModFiles.cpp:500-501`).
3. **Mods del usuario** (`UNI2-IM\Mods`), filtrados por `ModFileFilter::Keeps`
   (`ModFiles.cpp:503-509`). Esta capa gana a los mod packs.
4. **Sustitución de la lista de escenarios** (si `Stages` cargado): `BgListOverride::Layer`
   (`ModFiles.cpp:511-512`).
5. **Sustitución de BGM y plantilla de personajes** (si `ModPacks` cargado)
   (`ModFiles.cpp:514-518`).
6. **Selector de BGM** (si `Music` cargado) (`ModFiles.cpp:520-521`).
7. **Misiones** (`ModFiles.cpp:522`).
8. **Índice de música del usuario** (si `Music` cargado) y **packs de sonido** (si `VoicesAndSound`
   cargado) (`ModFiles.cpp:526-529`).

La wiki de UNI2-IM describe el orden efectivo para un usuario como: `UNI2-IM\Mods` personal fijado
arriba, luego packs habilitados en orden de lista, luego el archivo `d/` del juego; un parche de juego
cargado queda por encima de todos (`wiki/Replacing-game-files.md`). El apilamiento de la fuente
anterior es coherente con esa descripción para archivos comunes. El resultado exacto en runtime para
capas sintéticas superpuestas no se ejecutó aquí; trata las sustituciones combinadas (por ejemplo
selector de BGM vs. música del usuario) como STRONGLY SUPPORTED en lugar de probadas
independientemente en runtime.

Las claves no distinguen mayúsculas/minúsculas y `/` se normaliza a `\` (`FileIndex::Key`,
`src/Core/FileIndex.cpp:32-45`).

## `mod.ini`

Un pack (carpeta o ZIP) puede contener un `mod.ini` con una sección `[mod]`. El análisis está en
`src/Game/Files/ModManifest.cpp`:

- El encabezado de sección `[mod]` se compara sin distinguir mayúsculas/minúsculas (`:9,99-103`); se
  elimina un BOM UTF-8 (`:11,81-84,94`).
- Los comentarios empiezan por `;` o `#` (`:48-51`). Las claves no distinguen mayúsculas/minúsculas
  (`:58-79`).
- Campos de texto (`:26-35`): `id`, `name`, `author`, `version`, `description`, `url` (alias
  `website`), `category`.
- `note` es fallback para un `description` vacío (`:44,114-115,120-...`).
- Campos de lista (`:37-42`), divididos en `,`, `;` o `|` (`:10,69-76`): `requires`, `conflicts`,
  `above`, `below`.
- Valores predeterminados: `id` cae al nombre de la carpeta y `name` al id (líneas finales de
  `ModManifest::Parse`).

`requires`, `conflicts`, `above` y `below` gobiernan el orden de packs y el informe de problemas en
la UI de Mods; `ModPacks::SortByRules` rechaza reglas contradictorias (`ModPacks.cpp:803-822`). El
estado de habilitación y el orden se guardan en `[Mods]` `Order`/`Off` (separados por pipe) en
`UNI2-IM\Config\ModOptions.ini` (`ModPacks.cpp:28-34`).

## Packs ZIP

- Un pack ZIP se identifica por su nombre de archivo; el contenido descomprimido se guarda en caché
  en `UNI2-IM\Generated\ZipMods\<id>\files` con un archivo `.zipstamp` derivado del timestamp y
  tamaño del archivo (`ModPacks.cpp:269-297`). Si el stamp no cambió, la caché se reutiliza.
- El `PackStore` del loader acepta carpetas y archivos `.zip` en `UNI2-IM\Packs` y `<game>\mods`, y
  lee `mod.ini` de una carpeta o de la primera entrada `mod.ini` de un ZIP
  (`src/ModLoader/PackStore.cpp:94-158`).
- El manejo de ZIP en el loader está sujeto a los límites de seguridad de archivo descritos en
  [distribution-and-updates.md](distribution-and-updates.md) (comprobaciones de ruta de entrada,
  límites de tamaño, comprobaciones de reparse point).

## Comportamiento de selección de archivos (afirmaciones de la wiki)

Lo siguiente proviene de `wiki/Replacing-game-files.md` y no se probó de forma independiente aquí:

- Los archivos colocados en `UNI2-IM\Mods` se detectan sin reiniciar y se usan la próxima vez que el
  juego abre esa ruta; las tablas de batalla y la lista de escenarios se leen una vez al inicio y
  necesitan reinicio.
- Eliminar una sustitución restaura el archivo propio del juego.
- `UNI2-IM\Mods` está siempre habilitado y fijado por encima de los packs.
- Para música, `Bgm\bgm.txt` se lee una vez al inicio y las pistas de mods se añaden a la lista del
  juego en lugar de sustituir la copia más alta.

Trata esto como **STRONGLY SUPPORTED (documentation)** hasta la verificación en runtime.

## Relación con extracción y reconstrucción

Conocer la ruta virtual es el primer requisito para sustituir un archivo. Por ejemplo, las tres
entradas `.pat` verificadas tienen rutas virtuales:

- `grpdat\System\sys_combo00.pat`
- `grpdat\Announce\round_d00.pat`
- `grpdat\Announce\round_tutorial00.pat`

Para sustituir una de ellas, un mod colocaría un archivo en la misma ruta relativa bajo `UNI2-IM\Mods`
(o un pack). Si un `.pat` *modificado o reconstruido* es aceptado por el juego es una cuestión separada
y **no** está verificada — véase
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).
