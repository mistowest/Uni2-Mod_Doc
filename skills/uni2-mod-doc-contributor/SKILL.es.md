---
name: uni2-mod-doc-contributor
description: Contribuir documentación respaldada por evidencia, metadatos de registro, herramientas, herramientas MCP o skills al repositorio Uni2-Mod_Doc. Usar al modificar este repositorio, añadir un formato o hallazgo de investigación o ejecutar sus comprobaciones; exige etiquetas de confianza, citas de fuente, higiene de assets y pruebas.
---

# Flujo de trabajo del contribuidor de Uni2-Mod_Doc

Usa esta skill al cambiar el propio repositorio Uni2-Mod_Doc: docs, registro de formatos, código de
CLI/biblioteca, herramientas del servidor MCP, skills, pruebas o CI.

## Reglas no negociables

- **Evidencia por encima de suposiciones.** Etiqueta las afirmaciones como CONFIRMED, STRONGLY
  SUPPORTED, EXPERIMENTAL, UNKNOWN o UNSUPPORTED y cita la fuente (archivo del juego, ruta y línea de
  UNI2-IM en el commit fijado, o un experimento). Lee
  [research-methodology.md](../../docs/es/research/research-methodology.md).
- **Nunca afirmes que extraer es reconstruir.** Ninguna herramienta/afirmación de escritor o
  reconstrucción sin pasar las puertas de
  [readiness-matrix.md](../../docs/es/reconstruction/readiness-matrix.md) y registrar evidencia en
  [evidence-log.md](../../docs/es/research/evidence-log.md).
- **Sin assets del juego ni código GPL.** No envíes al repositorio `.pat`, `.dds`, `.wav`, `.ha6`,
  `.pal`, `.fbx`, `.exe`, `.dll`, `.zip`, `.dat`, `.d`, imágenes ni datos extraídos, y no copies
  código fuente GPL de UNI2-IM a este repositorio MIT. Usa fixtures sintéticas y mantén las muestras
  extraídas en `/tmp` o `%TEMP%`.
- **Respeta el contrato del registro.** Cada archivo de metadatos de formato necesita evidencia,
  límites, `reconstruction_implied: false` y flags de herramienta que coincidan con las entradas del
  registro; véase [CONTRIBUTING.es.md](../../CONTRIBUTING.es.md) y
  [SECURITY.es.md](../../SECURITY.es.md).
- **Registra discrepancias** entre los docs y la fuente de UNI2-IM en
  [doc-source-discrepancies.md](../../docs/es/research/doc-source-discrepancies.md), y las preguntas
  abiertas en [open-questions.md](../../docs/es/research/open-questions.md).

## Flujo de trabajo

1. **Inspecciona el estado actual** (`git status`, docs/fuente/pruebas relevantes) y lee el registro
   de evidencia. No sobrescribas trabajo no relacionado.
2. **Añade o actualiza evidencia** antes de sacar conclusiones. Para citas de fuente, verifica el
   commit fijado de UNI2-IM `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`; para observaciones del juego,
   registra solo recuentos y hashes, nunca assets.
3. **Actualiza el registro y la matriz de preparación** si cambian las capacidades de formato. Una
   nueva herramienta MCP debe envolver una función implementada y probada; nunca anuncies capacidades
   no implementadas.
4. **Añade pruebas junto con la implementación**:
   - pruebas de biblioteca/CLI: `tests/test_*.py`, solo `unittest` de la biblioteca estándar;
   - las comprobaciones de juego real deben ser opcionales mediante `UNI2_GAME_DIR` (véase
     `.env.example`) y omitirse limpiamente;
   - los cambios de MCP necesitan pruebas de protocolo stdio en `tests/test_mcp.py`;
   - las skills necesitan frontmatter/descripción válidos en `skills/<id>/SKILL.md` (comprobado por
     `docs check`) y enlaces relativos útiles.
5. **Ejecuta todas las comprobaciones** desde la raíz del repositorio:
   ```bash
   PYTHONPATH=src python3 -m unittest discover -s tests -t . -v
   PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .
   PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .
   ```
   Opcionalmente carga `.env` con `UNI2_GAME_DIR` definido y ejecuta las pruebas de juego real o
   `python3 examples/inspect_installation.py` sin repetir la ruta del juego (un argumento de ruta
   explícito sigue funcionando y anula la variable de entorno).
6. **Documenta los cambios**: actualiza las páginas afectadas en `docs/`, la skill relevante si cambia
   el flujo de trabajo, [CHANGELOG.es.md](../../CHANGELOG.es.md), [ROADMAP.es.md](../../ROADMAP.es.md)
   y el registro de evidencia para nuevas ejecuciones verificadas. Actualiza las páginas de MCP/skills
   al añadir herramientas o skills: [servidor MCP](../../docs/es/mcp/README.md),
   [skills](../../docs/es/skills/README.md).

## Mapa de referencia

- [Metodología de investigación](../../docs/es/research/research-methodology.md)
- [Estado de la investigación](../../docs/es/research/research-status.md)
- [Registro de evidencia](../../docs/es/research/evidence-log.md)
- [Guía del servidor MCP](../../docs/es/mcp/README.md)
- [Guía de skills](../../docs/es/skills/README.md)
- [Solución de problemas](../../docs/es/troubleshooting/README.md)
