# Escenarios

Los archivos de escenario viven en los archivos `d/` bajo `bg\bgNNN`. UNI2-IM tiene un módulo
`Stages`, un paquete de tarjetas de escenario y sobrescrituras de la lista de escenarios. El
contenedor de modelos 3D (`fbxex` / `bg.fbx.bin`) es **UNKNOWN** (solo observaciones estructurales;
sin parser/herramientas), y la semántica de runtime de `.img` no está verificada.

## Qué está confirmado

### Inventario del juego y sondeos estructurales

De [evidence-log.md](../research/evidence-log.md) E-002, E-003 y los sondeos de 0.4.0:

- La carpeta de nivel superior `bg` contiene **899** entradas de archivo.
- **No hay directorio `bg/` suelto** en la raíz del juego; los archivos de escenario son entradas
  de archivo.
- Nombres de entrada relacionados con escenarios observados: `bg.fbx.bin`, `bg.fbx`,
  `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt`, `BgList_str.txt`.
- **7** entradas de archivo terminan en `.fbx`: bajo `bg\bg020`, `bg\bg021`, `bg\bg022`,
  `bg\bg023`, `bg\bg027`, `bg\bg028`, `bg\bg090`. Las siete son FBX ASCII (prefijo
  `; FBX 6.0`/`7.0`), no FBX binario Kaydara (E-017).
- **29** directorios de escenario (`bg001`–`bg028`, `bg090`) contienen `bg.fbx.bin` y
  `bg.fbx.json`. Los 29 binarios empiezan con `fbxex\0\0\0` + 8 bytes cero, contienen 4 bloques y
  se analizan sin problemas en el sondeo externo; recuentos/orden/nombres de textura/tipos de
  nodo/blend/alfa/fotogramas de animación coinciden con el JSON en 29/29 (los valores float de
  material coinciden hasta el redondeo decimal del JSON en 6 escenarios). Totales: 691 texturas,
  5.516 materiales, 6.634 nodos, 1.425.937 fotogramas de animación, 5.325 mallas, 2.562.679
  vértices. Esta es una comprobación estructural, **no** una reconstrucción independiente byte a
  byte (E-017).
- Los archivos de los directorios de escenario incluyen 735 `.dds` (DXT1 443, DXT5 270, DXT3 22;
  ningún DDS de escenario tiene `mipmap_count > 1`), 81 `.img`, 4 `.pat`, 5 `.txt`, 2 `.png`
  (E-016, E-017).
- **84 entradas `.img`** (2.197.160 B) empiezan todas con cinco i32 LE `(0, 7, 2, dword3, dword4)`;
  la longitud del payload `20 + dword3*dword4*4` coincide en 84/84. 81 archivos están en 27
  directorios de escenario (tres por escenario: `stage_bokashi_alpha.img`, `stage_color.img`,
  `stage_specular.img`); `bg027` y `bg028` tienen `bg.fbx.bin` pero ningún `.img`; `bg\bg65535`
  tiene tres `.img` y ningún `bg.fbx.bin`/`bg.fbx.json`. `StageArchive.cpp:67-72` de UNI2-IM
  comprueba los primeros 8 bytes como magic (`"\0\0\0\0\x07\0\0\0"`); el significado en runtime de
  los dwords de tamaño y de los píxeles es **UNKNOWN** (E-018, Q-15).
- Este kit no proporciona ningún parser ni escritor de escenarios; los metadatos de registro de
  `bg.fbx.bin`/`fbxex` siguen en `unknown` con herramientas vacías (Q-07).

### Código fuente de UNI2-IM

- **Módulo `Stages`:** "Added and hidden stages, stage cards and the random stage pick."
  (`src/Core/Config/FeatureCatalog.cpp:13`). Valor por defecto de reparación 0; valor por defecto
  de instalación nueva 1 (`src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`).
  Suprimido por el modo streamer (`src/Core/Config/Features.cpp:22`).
- **Capas de File Mod:** cuando `Stages` está cargado, `BgListOverride::Layer` aporta una
  sobrescritura de la lista de escenarios, y `ModPacks` añade una capa de sobrescritura de
  BGM/elenco de personajes (`src/Game/Files/ModFiles.cpp:511-518`). El `UNI2-IM\Mods` del usuario
  se sitúa por encima de los paquetes de mod (`ModFiles.cpp:484-530`).
- **Paquete de assets StageIcons:** `src/Game/Stages/StageIcons.cpp:21-30,91-177` carga
  exactamente `StageIcons\stage-icons.pack` de `UNI2-IM\Assets` o de los add-ons activados (si no,
  un recurso `STAGEICONS` embebido). El archivo empieza con el magic `SICN`, versión 1, un stamp en
  +8, un recuento en +12 y entradas de tarjeta con longitud de clave de 1 byte + clave + offset
  `uint32` + tamaño `uint32`. Véase [asset-packs.md](../improvement-mod/asset-packs.md).
- **Descripción del wiki para modelos de escenario:** `wiki/Stage-models.md` describe `bg.fbx.bin`
  en un contenedor `fbxex`, texturas `.dds`, `object.txt` y archivos `.pat`. Las partes
  estructurales están confirmadas arriba; el comportamiento de conversión/runtime sigue siendo una
  afirmación de documentación. Véase [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
  y D-12.

### Afirmaciones del wiki de UNI2-IM (solo documentación)

De `wiki/Stages.md` y `wiki/Stage-models.md` en el commit fijado:

- El selector de escenario se construye a partir de `BgSelectList` en `BgList.txt`; dos escenarios
  distribuidos están ocultos y pueden activarse mediante el mod.
- Ambas pestañas escriben en `UNI2-IM\Mods\bg`; el juego lee su lista de escenarios una vez al
  iniciarse, así que los cambios requieren reinicio.
- Un escenario es una carpeta `bg\bgNNN` con archivos sueltos (`bg.fbx.bin`, `*.dds`,
  `object.txt`, `*.pat`, `stage_color.img`).

La frase "carpeta suelta" entra en conflicto con el diseño instalado (entradas de archivo en `d/`);
se aplica como mucho a carpetas de overlay de mod o copias extraídas (D-12). La afirmación del wiki
de "28 escenarios distribuidos" tampoco coincide con los 29 directorios con `bg.fbx.bin` (incluido
`bg090`). Estas afirmaciones no se probaron en runtime aquí.

## Qué no se sabe

- El comportamiento de conversión/runtime de `fbxex` / `bg.fbx.bin` (Q-07), incluidas 39 entradas
  de textura y 204 referencias de textura de material que no nombran archivos de escenario.
- Qué significan `bg.fbx`, `bg.fbx.json`, `object.txt`, `BgList.txt` y `BgList_str.txt` más allá de
  la concordancia estructural del JSON; semántica de tamaño/píxel de `.img` (Q-15).
- Si el juego aceptaría un modelo de escenario o una lista de escenarios reconstruidos.

## Trabajar con archivos de escenario hoy

```bash
# Locate stage entries via the scan JSON
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json

# Extract one entry (example virtual path; verify against the scan first)
uni2-mod-doc archive extract-path "/path/to/game/d" 'bg/bg028/bg.fbx.bin' /tmp/uni2/bg.fbx.bin
```

Con `UNI2_GAME_DIR` definido (véase `.env.example`), omite el argumento `d/`. La extracción es una
copia de bytes; mantén los assets de escenario fuera del repositorio. No hay parser de modelos de
escenario, conversor, editor de listas de escenarios ni repaquetador en este kit de herramientas.

## Fuentes

- `docs/research/evidence-log.md` E-002, E-003, E-016, E-017, E-018, E-020
- `src/Core/Config/FeatureCatalog.cpp:13`; `src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`
- `src/Core/Config/Features.cpp:22`
- `src/Game/Files/ModFiles.cpp:484-530`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `src/Game/Stages/StageArchive.cpp:67-72,101-112,270-315,1879-1893`
- `wiki/Stages.md`, `wiki/Stage-models.md` (afirmaciones de documentación)
- [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
