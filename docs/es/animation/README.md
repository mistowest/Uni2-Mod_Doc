# Animación

`PAniDataFile` (`.pat`) es el contenedor que guarda **patrones** nombrados de sprites, y los
patrones son lo más cercano a datos de animación que este proyecto ha verificado. Lo que
significan los campos para la reproducción y la temporización **no** está verificado.

**Confianza:** CONFIRMED (subconjunto estructural) para el recorrido de etiquetas de
patrón/sprite/parte en todas las 591 entradas `.pat` instaladas (E-011; véase
[formats/panidatafile-pat.md](../formats/panidatafile-pat.md)).
**UNKNOWN** para temporización, fotogramas clave, interpolación, orden de reproducción, bucle,
mezcla, semántica de `PRAS` y renderizado.

## Qué está confirmado

- Un `.pat` empieza con cero o más bloques de patrón (`P_ST` seguido de `PANA` con longitud de 1
  byte y nombre), después partes de nivel superior (`PPST`) y atlas (`PGST`) hasta `_END`
  (`src/Screens/PatReader.cpp:352-422,436-461`). `PANA` es opcional en los archivos instalados:
  12 patrones `P_ST` sin nombre aparecen en 3 archivos; nuestro parser continúa el recorrido
  estructural y registra `patterns_without_pana`, mientras que `PatReader` se detiene (E-011).
- Cada patrón contiene una lista ordenada de sprites. Cada sprite empieza con `PRST` y lleva
  etiquetas para ID de parte (`PRID`), posición (`PRXY`), zoom (`PRZM`), tinte (`PRCL`),
  prioridad (`PRPR`), mezcla (`PRAL`), ángulos (`PRA3`) y `PRAS` (dos i32, 1,772 apariciones).
- `P_ED` termina un patrón; `PPED` termina una parte; `PGED` termina un atlas.
- La búsqueda de patrón primero coincide con un nombre exacto, después con un nombre recortado de
  espacios y tabulaciones al principio y al final (`PatReader.cpp:424-432,463-478`).
- Recuentos de la muestra verificada (E-004):

| Archivo | Patrones | Sprites | Media de sprites/patrón | Partes | Atlas |
|---|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 2.6 | 198 | 3 |
| `round_d00.pat` | 322 | 5,391 | 16.7 | 219 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 27.8 | 37 | 1 |

- Censo completo de lo instalado (E-011): **591/591** archivos se analizan con 0 problemas;
  78,422 patrones, 675,695 sprites, 93,938 partes, 911 atlas; 0 referencias sprite→parte
  faltantes; 25 archivos contienen nombres de patrón duplicados (150 ocurrencias sobrantes);
  93,915/93,938 partes siguen la relación de tamaño `PPSS` a partir de `PPUV` y `PPTE`
  (99.976%; 23 partes atípicas en 8 grupos deduplicados).
- Las etiquetas desconocidas se omiten por resincronización de bytes; las etiquetas desconocidas
  dentro de un patrón se omiten byte a byte (`PatReader.cpp:379-385`).

## Qué no está verificado

- **Temporización y fotogramas clave.** No se ha identificado ninguna duración de fotograma, tabla
  de fotogramas clave ni curva de interpolación. No está establecido si cada patrón es un
  fotograma, una pose, una línea de tiempo u otra cosa. El significado en runtime de `PRAS` es
  **UNKNOWN**.
- **Semántica de campos.** Unidades y efectos de `x/y`, `zoom`, `tint`, `priority`, `blend`,
  `pitch/yaw/turns`, `PRAS`, pivote, UV y tamaños de referencia `PPTE`/`PGTE` (Q-02).
- **Reproducción.** Cómo el juego selecciona patrones, los secuencia, los repite o mezcla sprites.
- **Gramática completa.** Las etiquetas desconocidas omitidas por resincronización no se
  enumeraron en todos los 591 archivos (Q-01); 64,891/88,082 referencias `PPTP` no nulas apuntan
  a IDs de atlas no embebidos en el mismo archivo (Q-03).
- **Reconstrucción.** No hay escritor, codificador RLE ni prueba en runtime (Q-04).

## Uso práctico hoy

Puedes inspeccionar los datos estructurales de patrón/sprite y extraer las texturas de los atlas:

```bash
uni2-mod-doc pat inspect /tmp/uni2/round_d00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/round_d00.pat /tmp/uni2/round_d00-dds
```

El JSON incluye `counts.patterns_without_pana`, el nombre, desplazamiento, longitud del nombre,
`has_pana` y recuento de sprites de cada patrón y (en el JSON completo) los campos de cada sprite
(incluido `pras`). Cada parte incluye `reference_size` cuando `PPTE` está presente, y cada atlas
incluye `reference_size` de `PGTE`. Mantén las texturas extraídas fuera del repositorio.

## Fuentes

- `src/Screens/PatReader.cpp:301-478`
- `docs/research/evidence-log.md` E-004, E-005, E-011
- [open-questions.md](../research/open-questions.md) Q-01, Q-02, Q-03, Q-04
