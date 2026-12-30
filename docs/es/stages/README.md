# Escenarios

Los archivos de escenario viven en los archivos `d/` bajo `bg\bgNNN`. UNI2-IM tiene un módulo
`Stages`, un paquete de tarjetas de escenario y sobrescrituras de la lista de escenarios. El
contenedor de modelos 3D (`fbxex` / `bg.fbx.bin`) es **UNKNOWN** aquí.

## Qué está confirmado

### Inventario del juego

De [evidence-log.md](../research/evidence-log.md) E-002, E-003:

- La carpeta de nivel superior `bg` contiene **899** entradas de archivo.
- **No hay directorio `bg/` suelto** en la raíz del juego; los archivos de escenario son entradas
  de archivo.
- Nombres de entrada relacionados con escenarios observados: `bg.fbx.bin`, `bg.fbx`,
  `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt`, `BgList_str.txt`.
- **7** entradas de archivo terminan en `.fbx`: bajo `bg\bg020`, `bg\bg021`, `bg\bg022`,
  `bg\bg023`, `bg\bg027`, `bg\bg028`, `bg\bg090`.
- Ningún contenido de archivo de escenario fue analizado por este proyecto; los diseños de
  `bg.fbx.bin` y `.fbx` son **UNKNOWN** (Q-07).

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
  en un contenedor `fbxex`, texturas `.dds`, `object.txt` y archivos `.pat`. Es solo una afirmación
  de documentación; véase [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md).

### Afirmaciones del wiki de UNI2-IM (solo documentación)

De `wiki/Stages.md` y `wiki/Stage-models.md` en el commit fijado:

- El selector de escenario se construye a partir de `BgSelectList` en `BgList.txt`; dos escenarios
  distribuidos están ocultos y pueden activarse mediante el mod.
- Ambas pestañas escriben en `UNI2-IM\Mods\bg`; el juego lee su lista de escenarios una vez al
  iniciarse, así que los cambios requieren reinicio.
- Un escenario es una carpeta `bg\bgNNN` con archivos sueltos (`bg.fbx.bin`, `*.dds`,
  `object.txt`, `*.pat`, `stage_color.img`).

La frase "carpeta suelta" entra en conflicto con el diseño instalado (entradas de archivo en `d/`);
se aplica como mucho a carpetas de overlay de mod o copias extraídas (D-12). Estas afirmaciones no
se probaron en runtime aquí.

## Qué no se sabe

- El diseño y la conversión del contenedor `fbxex` / `bg.fbx.bin` (Q-07).
- Qué contienen `bg.fbx`, `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` y
  `BgList_str.txt` y cómo se referencian entre sí.
- Los formatos de textura usados por las entradas `.dds` de escenario (el DDS de atlas de PAT es
  un conjunto de evidencias aparte).
- Si el juego aceptaría un modelo de escenario o una lista de escenarios reconstruidos.

## Trabajar con archivos de escenario hoy

```bash
# Locate stage entries via the scan JSON
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json

# Extract one entry (example virtual path; verify against the scan first)
uni2-mod-doc archive extract-path "/path/to/game/d" 'bg/bg028/bg.fbx.bin' /tmp/uni2/bg.fbx.bin
```

La extracción es una copia de bytes; mantén los assets de escenario fuera del repositorio. No hay
parser de modelos de escenario, conversor, editor de listas de escenarios ni repaquetador en este
kit de herramientas.

## Fuentes

- `docs/research/evidence-log.md` E-002, E-003
- `src/Core/Config/FeatureCatalog.cpp:13`; `src/Core/Config/settings.def:292`; `src/Core/Config/default_ini.h:216`
- `src/Core/Config/Features.cpp:22`
- `src/Game/Files/ModFiles.cpp:484-530`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `wiki/Stages.md`, `wiki/Stage-models.md` (afirmaciones de documentación)
- [formats/fbxex-stage-model.md](../formats/fbxex-stage-model.md)
