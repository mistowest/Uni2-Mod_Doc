# Animación

`PAniDataFile` (`.pat`) es el contenedor que guarda **patrones** nombrados de sprites, y los
patrones son lo más cercano a datos de animación que este proyecto ha verificado. Lo que
significan los campos para la reproducción y la temporización **no** está verificado.

**Confianza:** CONFIRMED (subconjunto estructural) para el recorrido de etiquetas de
patrón/sprite/parte (véase [formats/panidatafile-pat.md](../formats/panidatafile-pat.md)).
**UNKNOWN** para temporización, fotogramas clave, interpolación, orden de reproducción, bucle,
mezcla y renderizado.

## Qué está confirmado

- Un `.pat` empieza con cero o más bloques de patrón (`P_ST` seguido de `PANA` con longitud de 1
  byte y nombre), después partes de nivel superior (`PPST`) y atlas (`PGST`) hasta `_END`
  (`src/Screens/PatReader.cpp:352-422,436-461`).
- Cada patrón contiene una lista ordenada de sprites. Cada sprite empieza con `PRST` y lleva
  etiquetas para ID de parte (`PRID`), posición (`PRXY`), zoom (`PRZM`), tinte (`PRCL`),
  prioridad (`PRPR`), mezcla (`PRAL`) y ángulos (`PRA3`).
- `P_ED` termina un patrón; `PPED` termina una parte; `PGED` termina un atlas.
- La búsqueda de patrón primero coincide con un nombre exacto, después con un nombre recortado de
  espacios y tabulaciones al principio y al final (`PatReader.cpp:424-432,463-478`).
- Recuentos de la muestra verificada:

| Archivo | Patrones | Sprites | Media de sprites/patrón | Partes | Atlas |
|---|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 2.6 | 198 | 3 |
| `round_d00.pat` | 322 | 5,391 | 16.7 | 219 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 27.8 | 37 | 1 |

- No se encontraron nombres de patrón duplicados en los tres archivos; cada sprite referenciaba un
  ID de parte existente.
- Las etiquetas desconocidas se omiten por resincronización de bytes; las etiquetas desconocidas
  dentro de un patrón se omiten byte a byte (`PatReader.cpp:379-385`).

## Qué no está verificado

- **Temporización y fotogramas clave.** No se ha identificado ninguna duración de fotograma, tabla
  de fotogramas clave ni curva de interpolación. No está establecido si cada patrón es un
  fotograma, una pose, una línea de tiempo u otra cosa.
- **Semántica de campos.** Unidades y efectos de `x/y`, `zoom`, `tint`, `priority`, `blend`,
  `pitch/yaw/turns`, pivote y valores UV (Q-02).
- **Reproducción.** Cómo el juego selecciona patrones, los secuencia, los repite o mezcla sprites.
- **Gramática completa.** El subconjunto de etiquetas usado por `PatReader` no es una gramática
  completa; un censo de todas las 591 entradas `.pat` está pendiente (Q-01).
- **Reconstrucción.** No hay escritor, codificador RLE ni prueba en runtime (Q-04).

## Uso práctico hoy

Puedes inspeccionar los datos estructurales de patrón/sprite y extraer las texturas de los atlas:

```bash
uni2-mod-doc pat inspect /tmp/uni2/round_d00.pat --json
uni2-mod-doc pat extract-dds /tmp/uni2/round_d00.pat /tmp/uni2/round_d00-dds
```

El JSON incluye el nombre, desplazamiento, longitud del nombre y recuento de sprites de cada
patrón y (en el JSON completo) los campos de cada sprite. Mantén las texturas extraídas fuera del
repositorio.

## Fuentes

- `src/Screens/PatReader.cpp:301-478`
- `docs/research/evidence-log.md` E-004, E-005
- [open-questions.md](../research/open-questions.md) Q-01, Q-02, Q-04
