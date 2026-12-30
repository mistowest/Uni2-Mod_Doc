# Desarrollo de add-ons

Notas prácticas y fundamentadas en la fuente para escribir add-ons para **UNI2-Improvement-Mod
(UNI2-IM)** en el commit fijado `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). Esta página es
una guía de los puntos de integración verificados; los detalles autoritativos y las citas de línea están
en [addons.md](../improvement-mod/addons.md), [lua-api.md](../improvement-mod/lua-api.md),
[native-api.md](../improvement-mod/native-api.md), [modules.md](../improvement-mod/modules.md),
[asset-packs.md](../improvement-mod/asset-packs.md) y
[distribution-and-updates.md](../improvement-mod/distribution-and-updates.md).

**Confianza:** las claves de manifiesto, rutas, tokens de módulo, registros de API y reglas de carga
siguientes son **CONFIRMED (source)**. Ningún add-on de este repositorio se ha ejecutado en el juego; el
comportamiento en runtime, la mayoría de los contratos de argumento/retorno de Lua y el threading de
callbacks nativos son **UNKNOWN** y deben probarlos sus autores.

> **Frontera de licencia.** UNI2-IM es GPL-3.0. Este repositorio es MIT y no distribuye cabeceras ni
> código de UNI2-IM. Si compilas un add-on nativo contra `AddonApi.h`, obtén esa cabecera de UNI2-IM y
> cumple su licencia y cualquier obligación aplicable a tu add-on.

## Elige la forma del add-on

| Forma | Claves de manifiesto | Qué hace | Notas de runtime |
|---|---|---|---|
| Add-on Lua | `Entry` o `Script` | Ejecuta un script Lua 5.4 con la API global `uni2`. | El gestor puede recargar scripts Lua; la activación de módulos sigue ocurriendo solo antes del congelamiento al inicio. |
| Add-on nativo | `Native` o `Dll` | Carga una DLL x86 de 32 bits que exporta `UNI2_AddonInit` (y opcional `UNI2_AddonShutdown`). | Requiere reinicio; sin sandbox; la versión de API es 7. |
| Activador de módulo | `Modules`, `Module` o `EnablesModule` | Solicita uno o más de los 14 módulos de funciones antes del congelamiento. | Solo en memoria; no edita `Modules.ini`; reinicia para cambiar. |
| Asset pack | Carpetas convencionales (`BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`) | Aporta assets descubiertos en carpetas de add-ons habilitados. | La clave `Assets = ...` es solo visual (D-04). Reinicia tras cambiar assets. |
| Combinación | Cualquiera de las anteriores | Entrada Lua y/o nativa más módulos y/o assets. | Si se declaran `Entry` y `Native`, Lua carga primero y el nativo solo carga si Lua tuvo éxito. |

## Carpeta y manifiesto

Un add-on es una subcarpeta directa de `UNI2-IM\Addons\` que contiene `addon.ini`:

```text
UNI2-IM/Addons/my-addon/
  addon.ini
  main.lua              # if Entry = main.lua
  my-addon.dll          # if Native = my-addon.dll (x86)
  BasePals/             # optional
  Patches/              # optional
  StageIcons/           # optional
  Shaders/              # optional
```

### Manifiesto mínimo de add-on Lua (sintético)

```ini
[Addon]
Id = my-lua-addon
Name = My Lua Add-on
Version = 1.0.0
Author = Your Name
Description = What it does.
Entry = main.lua
```

### Manifiesto mínimo de add-on nativo (sintético)

```ini
[Addon]
Id = my-native-addon
Name = My Native Add-on
Version = 1.0.0
Native = my-native-addon.dll
```

### Manifiesto mínimo de add-on de módulo/asset (sintético)

```ini
[Addon]
Id = my-stage-pack
Name = My Stage Pack
Version = 1.0.0
Modules = Stages
Assets = StageIcons
```

Recuerda que `Assets` es solo descriptivo: los archivos se encuentran por convención de directorio en
cualquier add-on habilitado. `Modules = Stages` solicita el módulo `Stages` en memoria para ese
lanzamiento.

### Reglas de manifiesto que respetar

- `AddonManifest::Parse` solo lee la sección `[Addon]` (`src/Addons/AddonManifest.cpp:75-138`). Otras
  secciones se ignoran allí; `[AddonSettings]` se maneja por separado.
- `Id` debe tener 1–64 caracteres, no ser `.`/`..`, sin bytes ≤ 0x20 o ≥ 0x7f y sin ninguno de
  `| [ ] / \ :`. Un id inválido o ausente cae al nombre de la carpeta.
- `Entry`/`Script` y `Native`/`Dll` se resuelven relativos a la carpeta del add-on con comprobaciones de
  contención que rechazan rutas absolutas, segmentos `..` y destinos de reparse que escapan
  (`src/Addons/AddonPaths.cpp:69-129`).
- Los tokens de módulo se dividen por espacio, coma, `|` o `;` y se comparan sin distinguir
  mayúsculas/minúsculas contra las 14 claves del catálogo. Nombres de enum estilo `Id_Training` no son
  tokens válidos.
- Un `Name` ausente cae al id.

## Reglas de activación de módulos

- La activación de módulos por add-on se ejecuta **antes** de congelar los módulos;
  `Features::EnableTransient` solo cambia el flag en memoria y nunca escribe `Modules.ini`
  (`Features.cpp:60-82`).
- Tras el congelamiento, `IsLoaded` devuelve la instantánea congelada; alternar un módulo en runtime
  requiere reinicio para afectar el comportamiento cargado (`Features.cpp:98-145`).
- El modo streamer suprime ocho módulos al congelar, incluidos los habilitados por add-ons: `Music`,
  `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`.
- Desactivar un add-on no apaga módulos en `Modules.ini`; trata el reinicio como obligatorio (D-05).
- Los tokens de módulo desconocidos se ignoran.

## Add-ons Lua

- Lua 5.4 está embebido. Los archivos de binding registran una tabla global `uni2` con funciones raíz y
  las subtablas enumeradas en [lua-api.md](../improvement-mod/lua-api.md): `config`, `fs`, `mem`,
  `game`, `steam`, `replay`, `http`, `draw`, `music`, `image`, `ui`, `drop`, `codec`, `sound`,
  `rml`, `ws`, `missions`, `training` y `offsets`.
- La auditoría confirma **nombres y pertenencia a tabla** a partir de las tablas de registro. **No**
  auditó tipos de argumento, valores de retorno, comportamiento de error ni threading de cada función.
  No trates la lista corta de la guía como completa: `MODDING_GUIDE.md` omite funciones como
  `mem.write_u16`/`write_u8`, auxiliares de replay compacto y muchas funciones de `ui` (D-02).
- Las funciones de `uni2.mem` leen y escriben memoria del proceso y `uni2.http` realiza peticiones de
  red; ambos son potentes e inseguros si se usan mal. No hay sandbox.
- `uni2.fs.write` escribe archivos como el proceso del juego; mantén las ejecuciones de prueba aisladas
  y nunca apuntes a los archivos originales del juego.
- Los nombres de evento de `uni2.on` en la guía (`frame`, `hud`, `game_started`, `game_ended`,
  `shutdown`) son afirmaciones documentales; la semántica de los handlers no se auditó.

Esta base no distribuye un ejemplo de add-on Lua probado porque los contratos por función no se
verificaron. Al escribir uno, inspecciona la implementación correspondiente en `LuaBindings*.cpp` en el
commit fijado y pruébalo en una instalación controlada del juego.

## Add-ons nativos

- El juego es x86 de 32 bits (`uni2.exe` PE machine `0x14c`). La DLL debe corresponder a esa arquitectura
  y a la convención de llamada `__stdcall`.
- Exports: obligatorio `UNI2_AddonInit(const Uni2AddonHost*, const char* addonDir)` que devuelve `bool`;
  opcional `UNI2_AddonShutdown()`.
- La tabla del host es la versión **7** de la API, no la v2 descrita en `MODDING_GUIDE.md` (D-01).
  Comprueba `host->apiVersion` frente a la versión que tu add-on necesita realmente.
- El loader llama a `LoadLibraryA` y luego a `UNI2_AddonInit`; no precomprueba tu versión requerida. Si
  `UNI2_AddonInit` falta o devuelve `false`, el add-on falla y el módulo se libera.
- La struct del host tiene 66 campos que cubren logging, handles de renderizado, memoria/firmas,
  callbacks, auxiliares de UI, hooks, estado del juego, Steam/replay, config, netplay/espectador y
  display/entrada. Véase [native-api.md](../improvement-mod/native-api.md) para la lista de campos y el
  esqueleto ilustrativo (no probado).
- El threading de callbacks, el tiempo de vida de punteros, el momento del shutdown y la seguridad de
  hooks **no** se auditaron ni probaron. Los hooks y las escrituras de memoria pueden bloquear el juego o
  corromper el estado.

## Carpetas de assets

Coloca los archivos en la carpeta convencional dentro del directorio del add-on; se cargan de cada
add-on habilitado en el orden persistido:

| Carpeta | Contenido esperado | Límites y notas |
|---|---|---|
| `BasePals/` | `chrNNN.png`, `chrNNN_v1.png`…, `chrNNN_p1.png`…, `chrNNN_p1_v1.png`… | Personajes 0–127, conjuntos 0–3, revisiones 0–3. Sin validación de PNG; gana la primera fuente; en caché por búsqueda. |
| `Patches/` | Archivos `*.pack` de nivel superior | El id del pack es el nombre completo del archivo; duplicados: gana el primero; escaneado una vez; formato interno no auditado. |
| `StageIcons/` | Exactamente `stage-icons.pack` | Magic `SICN`, versión 1, stamp/recuento en cabecera y directorio de tarjetas; escaneado una vez. |
| `Shaders/` | `.hlsl`, `.ps`, `.fx`, `.slang`, `.glsl`, `.frag`, `.fsh` | La carpeta del add-on es una **semilla**: se copia una vez a `UNI2-IM\Shaders` y nunca se sobrescribe; el runtime escanea solo `UNI2-IM\Shaders`. |

Véase [asset-packs.md](../improvement-mod/asset-packs.md) para el orden de búsqueda exacto y la
validación.

## Empaquetado y publicación

1. Coloca `addon.ini` en la raíz de la carpeta del add-on (o una carpeta ZIP de nivel superior
   compartida; el loader la elimina y busca hasta profundidad 2).
2. Publica una GitHub Release con un asset ZIP y un `addon-manifest.json` (o fallback `manifest.json`)
   que describa el asset de release y el SHA-256. Las instalaciones GitHub resuelven el manifiesto de la
   última release y un ZIP de release; **no hay fallback de zipball de la rama `main`** (D-06).
3. Las URLs directas y los enlaces de Google Drive funcionan solo para archivos ZIP y siempre disparan
   la advertencia `"Direct archive download without a signed release manifest or SHA-256 checksum."` y
   una confirmación del usuario (D-11).
4. Listar en el `addons/catalog.json` upstream es una entrada de empaquetado para futuros paquetes
   oficiales de assets, no el catálogo activo de la store (D-07).
5. Los add-ons instalados pueden recibir `.addon-source.json` (`url`, `tag`, `version`, `sha256`,
   `source`, `id`) del loader/store. No lo edites a mano salvo que sepas cómo lo comparará el
   actualizador.
6. La higiene de archivos importa: las rutas de entrada inseguras (absolutas, dos puntos de unidad, `..`,
   caracteres de control, nombres de dispositivo reservados de Windows) son errores duros; los archivos
   de ejecutable/script/nativo disparan advertencias de confirmación. No hay firma de código.

## Lista de verificación de pruebas para autores

- Prueba en una copia o con respaldos; nunca edites archivos en `d/` y mantén los assets extraídos del
  juego fuera de cualquier repositorio que publiques.
- Reinicia el juego tras cambiar módulos, DLL nativas, `addon.ini` o carpetas de assets; la recarga Lua
  no vuelve a ejecutar la activación de módulos ni descarga plugins nativos.
- Comprueba que un módulo del que dependes está realmente habilitado en `UNI2-IM\Config\Modules.ini`
  (los valores predeterminados limpios vs. reparados difieren; D-10) y no suprimido por el modo
  streamer.
- Para add-ons nativos, verifica que la DLL es x86, exporta `UNI2_AddonInit`, comprueba `apiVersion` y
  devuelve `false` limpiamente en hosts no soportados.
- Para add-ons Lua, verifica cada llamada `uni2` contra la fuente fijada y la versión objetivo de
  UNI2-IM; los nombres pueden cambiar entre versiones.
- Nunca incluyas assets del juego o datos extraídos en un add-on publicado a menos que tengas el derecho
  a distribuirlos.

## Discrepancias conocidas entre guía y fuente relevantes para autores

| ID | Resumen |
|---|---|
| D-01 | La API nativa es versión 7 en la fuente; la guía dice v2. |
| D-02 | La referencia Lua de la guía omite/describe incorrectamente funciones. |
| D-03 | La guía enumera 7 de 14 claves de módulo. |
| D-04 | `Assets = ...` en `addon.ini` es solo visual. |
| D-05 | Desactivar un add-on no apaga módulos ni descarga assets inmediatamente. |
| D-06 | Las instalaciones GitHub requieren manifiesto/ZIP de release; sin fallback de zipball de `main`. |
| D-07 | `addons/catalog.json` es una entrada de empaquetado, no el catálogo activo de la store. |
| D-11 | Las descargas directas/Drive requieren ZIP y muestran una advertencia de descarga sin firma. |

Detalles completos y referencias de línea:
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).
