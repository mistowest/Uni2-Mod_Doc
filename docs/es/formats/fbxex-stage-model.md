# Contenedor de modelo de escenario (`bg.fbx.bin` / `fbxex`)

**Estado: UNKNOWN (solo observaciones estructurales).** La wiki de UNI2-IM describe los modelos de
escenario como archivos `bg.fbx.bin` en un contenedor French-Bread llamado `fbxex`. El sondeo de
solo lectura de 0.4.0 parseó estructuralmente las 29 entradas `bg.fbx.bin` instaladas y las comparó
con `bg.fbx.json` (E-017), y sondeó todas las entradas `.img` (E-018), pero la conversión, el
comportamiento en runtime y la reconstrucción byte a byte **no** están verificados. No hay
parser/herramientas registrados y la entrada del registro sigue siendo `unknown`.

- Metadatos del registro: [`fbxex-stage-model.json`](../../../schemas/resource-formats/fbxex-stage-model.json)
- Herramientas: ninguna (sin parser, validador, extractor ni conversor).

## Qué afirma la wiki de UNI2-IM (solo afirmación documental)

De `wiki/Stage-models.md` en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`:

- Un escenario es una carpeta `bg\bgNNN` con archivos sueltos: `bg.fbx.bin` (modelo 3D en el
  contenedor `fbxex`), texturas `*.dds` (DXT1/DXT3/DXT5, sin mipmaps), `object.txt` (capa de
  objetos 2D), `*.pat` (hoja de sprites), `stage_color.img` y archivos relacionados.
- La página describe bloques `fbxex` (textura, material, nodo, anime), un formato de vértice y
  pistas de animación, y dice que el mod puede reconstruir los escenarios distribuidos byte a byte.

El sondeo estructural confirma parte de esta descripción y deja el resto sin verificar (D-12).

## Observaciones estructurales (E-017, E-018)

- **29** directorios de escenario contienen `bg.fbx.bin`: `bg001`–`bg028` y `bg090` (229,909,212 B
  en total; mín. 549,192, máx. 16,314,292), junto con 29 archivos `bg.fbx.json` (400,797,525 B).
- Todos los `bg.fbx.bin` empiezan con el magic `fbxex\0\0\0` seguido de 8 bytes a cero (cabecera de
  16 bytes `66627865780000000000000000000000` en 29/29), contienen 4 bloques y no tienen bytes
  sobrantes; los 29 se parsean limpiamente en el script de sondeo externo.
- Totales agregados: 691 texturas, 5,516 materiales, 6,634 nodos, 6,634 registros de anime,
  1,425,937 fotogramas de anime, 1,600 registros multi-fotograma, 5,325 mallas, 5,516 submeshes,
  5,516 referencias de material de submesh, 2,562,679 vértices, 3,455,685 índices y 93,772 floats
  de material (17 por material). Tipos de nodo 0 = 1,309 / 1 = 5,325; modo de mezcla 0 = 3,868 /
  1 = 1,457; flag alfa 0 = 5,299 / 1 = 26.
- El código fuente de UNI2-IM define los 17 floats de material como `DiffuseColor[0..3]`,
  `AmbientColor[4..7]`, `SpecularColor[8..11]`, `EmissiveColor[12..15]` y `Shininess[16]`
  (`src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`, `FbxExReader.cpp:150-166`,
  `FbxExWriter.cpp:109-117`, `FbxExWriter.h:10,31-36`). En el sondeo, los slots 3/7/11/15 contienen
  solo 0.0/1.0; los slots 0–2 van de 0.0699782–1; 4–6 son 0 en 3,352 y 1 en 4; 8–10 son 0 en 4,178
  y 1 en 80; 12–14 son 0 en 5,483 con máximo 0.125193; el slot 16 es 0 en 1,880 con máximo 50.
- Comprobación binario frente a JSON: en 29/29 coinciden los recuentos, el orden de bloques, los
  nombres de textura, los tipos de nodo, los histogramas de mezcla/alfa y las listas de fotogramas
  por anime con `bg.fbx.json`. Los hashes de valores de material difieren en 6 escenarios (`bg010`,
  `bg013`, `bg014`, `bg019`, `bg023`, `bg028`) solo porque el JSON guarda decimales redondeados
  mientras el binario guarda float32; la diferencia absoluta máxima es ≈3.6×10⁻⁸ (efectivamente
  iguales). Esto es una **comparación estructural, no una reconstrucción independiente byte a
  byte**.
- 39 entradas de textura referencian nombres que no existen como archivos de escenario (incluidos
  dos nombres vacíos en `bg010`/`bg025`); 204 referencias de textura de material no son archivos de
  escenario (199 en `bg020`, 3 en `bg010`, 2 en `bg025`).
- Archivos de directorios de escenario: `.dds` 735 (DXT1 443, DXT5 270, DXT3 22), `.bin` 29,
  `.json` 29, `.img` 81, `.pat` 4, `.txt` 5, `.png` 2, `.fbx` 7. Las siete entradas `.fbx` son FBX
  ASCII (prefijo `; FBX 6.0` o `; FBX 7.0`), no FBX binario de Kaydara.
- **Entradas `.img` (E-018):** las 84 entradas `.img` instaladas (2,197,160 B; mín. 24, máx.
  32,788) empiezan con cinco i32 LE `(0, 7, 2, dword3, dword4)`; el tamaño del payload
  `20 + dword3*dword4*4` coincide en 84/84. 81 archivos están en 27 directorios de escenario (tres
  por escenario: `stage_bokashi_alpha.img`, `stage_color.img`, `stage_specular.img`); `bg027` y
  `bg028` tienen `bg.fbx.bin` pero no `.img`; `bg\bg65535` tiene tres `.img`
  (`stage_bokashi_alpha.img` 24 B `(1,1)`, `stage_color.img` 32,788 B `(4096,2)`,
  `stage_specular.img` 28 B `(1,2)`) y no `bg.fbx.bin`/`bg.fbx.json`. El código
  `src/Game/Stages/StageArchive.cpp:67-72` de UNI2-IM indica el magic de `.img` como
  `"\0\0\0\0\x07\0\0\0"` (longitud 8), comprobado por `MagicFor :101-112` y `MagicOk :1879-1893`;
  `Take`/`MbtlSource :270-315`; `StageMbtlIndex.inc` lista tres `.img` por escenario.

## Discrepancia e incógnitas restantes

**Nota de discrepancia:** la afirmación de la wiki de que "un escenario es una carpeta suelta
`bg\bgNNN`" describe como máximo un diseño de sustitución de mod (`UNI2-IM\Mods\bg\bgNNN` o un
pack) o una copia de trabajo extraída; en el juego instalado los archivos son entradas de archivo
dentro de `d/`. Además, 29 directorios llevan `bg.fbx.bin` (incluido `bg090`), mientras la wiki
afirma "28 escenarios distribuidos". Véase D-12 en
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

Sigue siendo **UNKNOWN**:

- El comportamiento de conversión/runtime, el renderizado y la reproducción de animación de los
  bloques del contenedor.
- El significado de los 39 nombres de textura ausentes y de las 204 referencias de textura de
  material que no son de escenario, y de los nombres de textura vacíos.
- El significado de `dword3`/`dword4` de `.img`, la interpretación de píxeles y su uso en el motor
  (Q-15).
- Si un `bg.fbx.bin` reconstruido es aceptado o coincide byte a byte con el original.
- Qué contienen/significan `object.txt`, `bg.fbx`, `bg.fbx.json` y otros archivos de escenario más
  allá de la coincidencia estructural con el JSON.

## Trabajo restante (primero solo lectura)

1. Auditar los lectores/escritores de escenarios de UNI2-IM (`FbxExReader.cpp`, `FbxExWriter.cpp`,
   `FbxToFbxEx.cpp`, `StageArchive.cpp`) y documentar solo campos confirmados en la fuente.
2. Construir un parser/prueba independiente solo después de que el diseño esté totalmente
   especificado y sean posibles fixtures sintéticos; mantener la confianza del registro `unknown`
   hasta entonces.
3. La reconstrucción byte a byte y la aceptación en runtime requieren pruebas explícitas y
   ejecuciones controladas en el juego fuera del kit de solo lectura de este repositorio.

Registrado como Q-07 y Q-15 en [open-questions.md](../research/open-questions.md). Para el manejo
propio de escenarios en UNI2-IM, véase [stages/README.md](../stages/README.md).

## Fuentes

- `wiki/Stage-models.md` (afirmación documental)
- `src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`
- `src/Game/Stages/FbxExReader.cpp:150-166`; `FbxExWriter.cpp:109-117`; `FbxExWriter.h:10,31-36`
- `src/Game/Stages/StageArchive.cpp:67-72,101-112,270-315,1879-1893`
- `docs/research/evidence-log.md` E-002, E-003, E-017, E-018, E-020
- `schemas/resource-formats/fbxex-stage-model.json`
