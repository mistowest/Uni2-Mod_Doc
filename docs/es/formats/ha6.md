# Archivos de datos HA6 (`.ha6`)

**Estado: UNKNOWN.** Existen archivos `.ha6` en los archivos del juego instalado, pero este
proyecto no ha verificado su diseño interno, propósito o relación con otros archivos.

- Metadatos del registro: [`ha6.json`](../../../schemas/resource-formats/ha6.json)
- Herramientas: ninguna (sin parser, validador, extractor ni escritor).

## Qué está confirmado

- El inventario instalado de `d/` cuenta **143** entradas de archivo cuyo nombre termina en `.ha6`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- La wiki de UNI2-IM usa `data\chr002\chr002.ha6` como ejemplo de ruta virtual que un File Mod
  puede sobrescribir (`wiki/Replacing-game-files.md`, afirmación documental).
- Las entradas viven dentro de los archivos de `d/` y pueden extraerse en modo de solo lectura con
  `uni2-mod-doc archive extract` una vez localizadas mediante un escaneo de índices. La extracción
  es una copia byte a byte; no interpreta el archivo.

## Qué no se sabe

- Si `.ha6` es un contenedor, bytecode, tabla, dato cifrado/comprimido o texto plano.
- Su cabecera/magic, endianness, estructura de secciones, versionado y checksums.
- Si es específico de personaje, compartido o referenciado por tablas de `data/` (`.csv`, `.txt`).
- Cómo los parches de UNI2-IM que tocan datos de personajes tratan los archivos `.ha6`.
- Si el juego aceptaría un `.ha6` modificado (no se afirma reconstrucción).

Proyectos de la comunidad (por ejemplo Fatih120/undernightinbirth y Zanaylo/Hantei-kun) se
enumeran solo como **pistas** en [sources.md](../research/sources.md). No se importó código ni
assets de ellos, y sus licencias no se confirmaron.

## Cómo investigar (planeado, solo lectura)

1. Extrae una pequeña muestra de entradas `.ha6` a un directorio temporal fuera del repositorio,
   registrando tamaños y hashes SHA-256 (solo estadísticas agregadas en el registro de evidencia).
2. Inspecciona los bytes de cabecera y las distribuciones de tamaño; compara archivos entre
   personajes e idiomas.
3. Revisa el código fuente de UNI2-IM por si hay lectores/escritores de estas rutas y cita las
   líneas exactas.
4. Solo si la estructura se verifica en varios archivos deben agregarse una página de formato, una
   actualización del registro y un parser.

Registrado como Q-06 en [open-questions.md](../research/open-questions.md).

## Fuentes

- `docs/research/evidence-log.md` E-003
- `wiki/Replacing-game-files.md` (afirmación documental)
- `schemas/resource-formats/ha6.json`
