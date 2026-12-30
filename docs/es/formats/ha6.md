# Archivos de datos HA6 (`.ha6`)

**Estado: UNKNOWN.** Existen archivos `.ha6` en los archivos del juego instalado, y un sondeo de
solo lectura de 0.4.0 registró un prefijo compartido y apariciones de bytes de etiquetas en bruto
(E-019). El diseño completo, el propósito, el significado de los campos y la relación en runtime con
otros archivos **no** están verificados, así que la entrada del registro sigue siendo `unknown` sin
herramientas.

- Metadatos del registro: [`ha6.json`](../../../schemas/resource-formats/ha6.json)
- Herramientas: ninguna (sin parser, validador, extractor ni escritor).

## Observaciones estructurales (E-019)

- **143** entradas de archivo terminan en `.ha6` (18,944,168 bytes; mín. 14,304, máx. 664,080;
  extensiones tal como se almacenan: `HA6` 2, `ha6` 141); las 143 tienen hashes SHA-256 únicos.
- Familias: `data` 3 archivos (515,293 B), `edit_chr` 28 (405,640), `csel_chr` 28 (447,968), `chr`
  28 (14,346,605), `chr_temp` 28 (2,731,498), `ava_chr` 28 (497,164).
- Las 143 comparten un prefijo exacto de 49 bytes: ASCII `Hantei6DataFile` (15 bytes) + 17 bytes NUL
  hasta el desplazamiento 32, `_STR` + u32 LE `1000` en 32–40, `PSTR` + u32 `0` en 40–48, seguidos
  del byte `P`.
- Presencia de subcadenas de bytes en bruto (no es una gramática; `PSTR` también aparece dentro de
  `PENDPSTR`): las 143 contienen `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`,
  `AFED`, `ASED`; `AFOF` 142; `ASSM` 116, `AFF1` 116, `ASVX` 71, `AFD3` 62, `HRNM` 60, `FSNH` 60,
  `HRNS` 57, `AFJC` 57, `AFJH` 57. Los 28 archivos `edit_chr` contienen `PSTR`, `AFGX` y `AFOF`.
- El código `src/Game/Customize/CgImage.cpp:380-459` de UNI2-IM escanea bytes de
  `edit_chrNNN.ha6` en busca de `PSTR` (omite 8 bytes), `AFGX` (omite 16 bytes, lee tres campos i32)
  y `AFOF` (omite 12 bytes, lee dos valores i32 de desplazamiento). `PatchLibrary.cpp:25-37,270`,
  `PatchDigest.cpp:14`, `AddedCharacters.cpp:18` y `ModLayout.cpp:18` también referencian rutas
  `.ha6`.
- `uni2.exe` contiene el token ASCII `Hantei6DataFile` una vez y varios tokens de etiqueta (E-020).
  La presencia de tokens es solo evidencia de cadenas del binario y no demuestra uso en runtime.

Las entradas viven dentro de los archivos de `d/` y pueden extraerse en modo de solo lectura con
`uni2-mod-doc archive extract` una vez localizadas mediante un escaneo de índices. La extracción es una copia byte a byte;
no interpreta el archivo.

## Qué no se sabe

- La gramática completa, la estructura de secciones, el endianness (más allá de los campos LE
  observados), el versionado y los checksums.
- Si `.ha6` es un contenedor, bytecode, tabla, dato cifrado/comprimido o una mezcla; qué significan
  las cadenas de etiquetas en bruto y cómo se usan en runtime los campos escaneados por
  `CgImage.cpp`.
- Si es específico de personaje, compartido o referenciado por tablas de `data/` (`.csv`, `.txt`).
- Cómo los parches de UNI2-IM que tocan datos de personajes tratan los archivos `.ha6` más allá del
  escaneo de `CgImage.cpp`.
- Si el juego aceptaría un `.ha6` modificado (no se afirma reconstrucción).

Proyectos de la comunidad (por ejemplo Fatih120/undernightinbirth y Zanaylo/Hantei-kun) se
enumeran solo como **pistas** en [sources.md](../research/sources.md). No se importó código ni
assets de ellos, y sus licencias no se confirmaron.

## Trabajo restante (solo lectura)

1. Instrumentar la estructura de etiquetas/saltos de línea solo si se puede fundamentar un modelo
   de parser en la fuente o en experimentos controlados; mantener solo estadísticas agregadas en el
   registro de evidencia.
2. Auditar los llamadores de rutas `.ha6` en UNI2-IM y las tablas de datos del juego, citando líneas
   exactas.
3. Solo si la estructura se verifica en varios archivos deben cambiar la confianza de una página de
   formato/registro o agregarse un parser; la semántica en runtime requiere pruebas controladas en
   el juego.

Registrado como Q-06 en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003, E-019, E-020
- `src/Game/Customize/CgImage.cpp:380-459`
- `wiki/Replacing-game-files.md` (afirmación documental)
- `schemas/resource-formats/ha6.json`
