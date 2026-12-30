# Estructura del juego

Esta página registra lo observado en la instalación de investigación de UNDER NIGHT IN-BIRTH II
Sys:Celes en Steam. Todas las observaciones son **CONFIRMED (game)** y se registran en
[evidence-log.md](../research/evidence-log.md) E-002 y E-003.

## Metadatos de la instalación

| Elemento | Valor |
|---|---|
| Steam app ID | `2076010` |
| Manifiesto | `appmanifest_2076010.acf` |
| `buildid` | `26038165` |
| `StateFlags` | `4` |
| `SizeOnDisk` | `16,468,879,529` bytes |
| Ejecutable del juego | `uni2.exe` |
| Tamaño de `uni2.exe` | `6,921,216` bytes |
| SHA-256 de `uni2.exe` | `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba` |
| PE machine | `0x14c` (x86, 32 bits) |
| PE TimeDateStamp | `0x6ad1f4af` |
| PE SizeOfImage | `0x44e5000` |

TimeDateStamp y SizeOfImage coinciden con las constantes de juego soportadas por UNI2-IM para
"Ver.0.10.0": `UNI2_IM_SUPPORTED_GAME_VERSION`, `UNI2_IM_SUPPORTED_GAME_STAMP 0x6ad1f4af` y
`UNI2_IM_SUPPORTED_GAME_IMAGE_SIZE 0x44e5000` (`src/Core/info.h:17-19`). Esto vincula la versión
fijada de UNI2-IM (1.1.4) con la build instalada del juego.

## Diseño de la raíz del juego

Listado de la raíz en el momento de la investigación:

```text
Movie/
Save/
UNI2-IM/                 UNI2-IM state folder (installed mod)
UNI2IMUpdater.exe
UNI2IMUpdater.exe.old
UNI2ModLoader.exe
d/                       data archives and index files
dinput8.dll              UNI2-IM core (DLL proxy)
opencode.json            research-tool artefact (not part of the game)
steam_api.dll
uni2.exe
```

- **No hay directorio `bg/` suelto** en la raíz del juego. Los archivos de escenario viven en los
  archivos `d/`.
- `uni2.exe` es pequeño porque los recursos del juego están en `d/`; esto es esperado, no es una
  instalación incompleta.
- `dinput8.dll`, `UNI2ModLoader.exe` y `UNI2IMUpdater.exe` son archivos de UNI2-IM, no del juego. El
  estado de UNI2-IM vive bajo `UNI2-IM/` (`Config/`, `Data/`, `Assets/`, `Addons/`, `Packs/`,
  `Shaders/`, `Cache/`, `Updater/` según su uso). Véase
  [improvement-mod/overview.md](../improvement-mod/overview.md).

## La carpeta `d/`

`d/` guarda los datos del juego. Contiene 27 **archivos de índice** y 27 archivos de datos
correspondientes con nombres ofuscados, más otros 84 archivos que el escáner omite (por ejemplo,
los archivos de datos no son índices; ambos conviven en `d/`). El diseño de un archivo de índice
está documentado en [formats/data-archive-index.md](../formats/data-archive-index.md).

Resumen del escaneo (`uni2-mod-doc archive scan <d_dir>`, E-003):

| Métrica | Valor |
|---|---|
| Archivos en `d/` | 111 |
| Bytes totales | 16,262,962,472 |
| Índices encontrados | 27 |
| Índices válidos | 27 |
| Archivos no índice omitidos | 84 |
| Carpetas | 1,126 |
| Entradas | 20,188 |
| Bytes de entrada declarados | 16,092,311,770 |
| Tamaños de registro de entrada | solo 80 bytes |
| Tamaños de archivo de índice | 272 – 574,128 bytes |
| Errores / advertencias | 0 / 0 |

Cada archivo referenciado existe, cada entrada queda dentro de su archivo y cada índice satisface
la ecuación exacta de tamaño. La línea de log de UNI2-IM ("1126 folder(s) across 27 archive(s)")
concuerda.

### Carpetas de nivel superior (primer segmento de la ruta)

| Carpeta | Entradas | Carpeta | Entradas |
|---|---:|---|---:|
| `se` | 11,908 | `___S_Chinese` | 318 |
| `grpdat` | 3,196 | `___T_Chinese` | 297 |
| `BattleRes` | 1,037 | `___Korean` | 289 |
| `bg` | 899 | `___German` | 264 |
| `data` | 773 | `___Spanish` | 264 |
| `___Italian` | 264 | `___French` | 264 |
| `System` | 98 | `Shader` | 25 |
| `script` | 17 | `DLC` | 14 |
| `Bgm` | 1 | `Movie` | 1 |

Los árboles `___*` son recursos específicos de idioma. Los recuentos anteriores son entradas, no
bytes.

### Entradas por extensión

| Extensión | Recuento | Extensión | Recuento | Extensión | Recuento |
|---|---:|---|---:|---|---:|
| `.wav` | 11,907 | `.pat` | 591 | `.bin` | 29 |
| `.dds` | 2,809 | `.lst` | 170 | `.json` | 29 |
| `.csv` | 1,785 | `.ha6` | 143 | `.png` | 12 |
| `.dat` | 1,340 | `.pal` | 114 | `.fbx` | 7 |
| `.txt` | 924 | `.cg` | 112 | | |
| | | `.img` | 84 | | |
| | | `.bmp` | 56 | | |
| | | `.ini` | 43 | | |
| | | `.fnt` | 33 | | |

Las extensiones describen solo nombres; no establecen el formato interno de un archivo. Las
encuestas de solo lectura de 0.4.0 registraron la estructura agregada de `.wav` (11,907 archivos
RIFF/WAVE PCM), `.dds` (2,809 archivos sueltos), `.pat` (los 591 analizados con 0 problemas),
`.cg` (112 archivos `BMP Cutter3`), `.img` (84 cabeceras de cinco i32), `.ha6` (143 archivos que
comparten un prefijo de 49 bytes), `.pal` (114 archivos de 133,136 B), `.lst`/`.csv`/`.txt` y
directorios de escenario fbxex (E-010–E-020). Las entradas `.dds` incluyen atlas PAT y texturas
sueltas; las siete entradas `.fbx` son FBX ASCII, no Kaydara binario. Estas observaciones no son
parsers ni afirmaciones de runtime; véase [research-status.md](../research/research-status.md).

### Entradas de escenario

Los nombres de entrada relacionados con escenarios encontrados bajo `bg` incluyen `bg.fbx.bin`,
`bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` y `BgList_str.txt`. Las
siete entradas `.fbx` están bajo `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`,
`bg\bg028` y `bg\bg090`. Véanse [stages/README.md](../stages/README.md) y
[formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md).

### Correlaciones de campos de índice

Registrados a partir de los 27 índices (E-003, E-010):

- El dword de cabecera en +8 es igual al tamaño del archivo referenciado y a la suma de los
  tamaños de entrada en 27/27 índices.
- El dword de carpeta en +4 es igual al recuento acumulado de entradas antes de la carpeta en
  1,126/1,126 carpetas.
- El dword de carpeta en +8 sigue la recurrencia de desplazamiento acumulado en 1,126/1,126
  carpetas.
- Las regiones de entradas de carpeta son contiguas desde el desplazamiento 0 del archivo, sin
  huecos ni solapamientos; hay 0 grupos de carpetas con duplicados exactos, 210 grupos con
  colisión de sufijo y 1,239 nombres de archivo repetidos entre carpetas (el más frecuente
  `winmes.csv`, 224 apariciones). Cada uno de los ocho árboles con prefijo de idioma tiene 73
  carpetas.
- El `field0` de entrada es siempre 0 en las 20,188 entradas del juego instalado; `field4` suele
  ser un tamaño de superficie DDS (por ejemplo, 4,194,432 aparece 706 veces y 262,272 aparece
  180 veces).

La semántica prevista de estos campos y por qué existen las colisiones de sufijo son **UNKNOWN**
(Q-12, Q-13). La herramienta de archivos los preserva en la salida JSON para una correlación
futura.

## Leer el juego con seguridad

Usa el kit de solo lectura para inspeccionar la instalación:

```bash
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive list "/path/to/game/d/<index-file>" --folder 'grpdat\System'

# Optional: copy .env.example to .env, set UNI2_GAME_DIR, source it, then omit d_dir
uni2-mod-doc archive scan --json
```

Nunca escribas en la carpeta del juego durante la investigación. Los archivos extraídos son assets
del juego y deben quedar fuera de este repositorio; véase [extraction/README.md](../extraction/README.md).

## Qué no se cubre

- Otras builds, plataformas o idiomas del juego (solo se examinó una instalación de Steam).
- Comportamiento de runtime específico de Windows, archivos de guardado y archivos de replay.
- Significado de `.ha6`, `.pal`, `.cg`, `.dat`, `.img` u otros formatos no listados en el registro.
- Cómo el motor del juego carga o renderiza estos recursos.

## Fuentes

- `docs/research/evidence-log.md` E-002, E-003
- `src/Core/info.h:17-19` (UNI2-IM)
- `src/Game/Files/GameArchive.cpp:13-331` (UNI2-IM)
