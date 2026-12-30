# Skills

**Estado (desde 0.2.0; traducciones de referencia en 0.3.0; guía de `UNI2_GAME_DIR` en 0.4.0):** el repositorio distribuye cuatro
Agent Skills locales en [`skills/`](../../../skills). Codifican flujos de trabajo respaldados por la
implementación verificada de solo lectura: investigación de archivos, inspección de PAT, referencia
de add-ons de UNI2-IM y contribución a este repositorio. Ninguna skill promete reconstrucción,
pruebas de runtime de add-ons ni capacidades que no existan.

Las skills son instrucciones Markdown simples (`SKILL.md`) que un agente carga bajo demanda. No
ejecutan código, no otorgan permisos ni sustituyen a las herramientas: cada skill nombra las
herramientas MCP correspondientes y los comandos CLI.

## Skills disponibles

| ID de skill | Úsala para | Capacidades respaldadas en la fuente |
|---|---|---|
| [`uni2-archive-research`](../../../skills/uni2-archive-research/SKILL.es.md) | Localizar, validar y extraer entradas de un directorio `d/`; planificar la ubicación de File Mods de UNI2-IM. | `archive scan/info/list/extract/extract-path` (respaldo de entorno vía `UNI2_GAME_DIR`), MCP `archive_*`, docs del formato de índice. |
| [`uni2-pat-inspection`](../../../skills/uni2-pat-inspection/SKILL.es.md) | Inspección estructural de `.pat`, validación, resumen RLE/DDS y extracción temporal de DDS. | `pat inspect/validate/extract-dds`, MCP `pat_*`, docs de PAT/DDS. |
| [`uni2-improvement-mod-addons`](../../../skills/uni2-improvement-mod-addons/SKILL.es.md) | Responder preguntas sobre manifiesto/módulo/Lua/nativo/asset-pack/distribución de UNI2-IM y orientar la autoría de add-ons. | Docs de UNI2-IM verificados en la fuente y fijados en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, registro de discrepancias. |
| [`uni2-mod-doc-contributor`](../../../skills/uni2-mod-doc-contributor/SKILL.es.md) | Modificar este repositorio: evidencia, registro, docs, pruebas, herramientas MCP, skills. | Metodología de investigación, contrato del registro, comprobaciones/pruebas, registro de evidencia. |

Cada directorio de skill también contiene copias de referencia en portugués de Brasil y español
(`SKILL.pt-BR.md`, `SKILL.es.md`) para lectores humanos; el cargador de agentes lee el `SKILL.md`
canónico (en inglés). `docs check` exige ambos archivos traducidos y comprueba sus enlaces.
Las mismas skills se describen en la documentación localizada:
[Português (Brasil)](../../pt-BR/skills/README.md) y [Español](README.md).

## Descubrimiento e instalación

El [`opencode.json`](../../../opencode.json) del repositorio registra el directorio canónico
`skills/` para OpenCode:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["./skills"]
}
```

OpenCode V2 resuelve esa ruta relativa `./skills` desde el **directorio de trabajo activo de
OpenCode**, no desde el archivo de configuración, así que inicia OpenCode en la raíz del repositorio
o usa una ruta absoluta en una configuración global. Otros clientes de Agent Skills que buscan en
`.claude/skills`, `.agents/skills` o en un directorio configurado pueden copiar o crear enlaces
simbólicos a las carpetas `skills/<id>` allí. Se usa la forma de directorio para que cada skill pueda
referenciar docs del repositorio mediante rutas relativas.

Los IDs de skill derivan de la ruta, en kebab-case minúscula y sensible a mayúsculas (por ejemplo
`uni2-pat-inspection`). El frontmatter lleva `name` y `description` para visualización y
coincidencia automática de relevancia; `docs check` exige ambos campos, instrucciones no vacías e
IDs de directorio válidos.

## Usar una skill con el servidor MCP

1. Conecta el servidor MCP local descrito en [docs/mcp/README.md](../mcp/README.md).
2. Deja que el agente cargue la skill relevante por ID o menciónala explícitamente.
3. La skill indica al agente qué herramientas MCP llamar y qué página de documentación fundamenta
   cada afirmación. Si MCP no está disponible, recurre a los comandos CLI equivalentes de
   `uni2-mod-doc` desde la raíz del repositorio.

El servidor MCP también lista el Markdown de las skills como recursos de solo lectura en
`uni2://skills/<id>/SKILL.md`, para que los clientes sin descubrimiento local de skills puedan
leerlas.

## Reglas de autoría

- Coloca una skill en `skills/<id>/SKILL.md`; mantén el ID en kebab-case minúsculo, de 1–64
  caracteres, alineado con el nombre del directorio.
- Empieza con frontmatter que contenga `name` y `description` de una línea (descripción de como
  máximo 1024 caracteres) que indique cuándo debe usarse la skill.
- Mantén las instrucciones accionables: reglas, flujo de trabajo, nombres de herramientas,
  alternativas CLI, enlaces de referencia. Usa enlaces Markdown relativos a docs existentes; `docs
  check` los verifica.
- Describe solo capacidades verificadas y conserva las etiquetas de confianza. Nunca incluyas assets
  del juego, datos extraídos, código GPL, secretos ni instrucciones para eludir comprobaciones de
  seguridad.
- Fomenta directorios temporales de extracción y la eliminación de los assets extraídos. No sugieras
  editar la instalación del juego, los archivos `d/` ni configuraciones de UNI2-IM como parte de
  investigación de solo lectura.
- Añade o actualiza pruebas cuando una skill añada un flujo de trabajo que dependa de nuevas
  herramientas; mantén
  [docs/skills/README.md](README.md), [docs/mcp/README.md](../mcp/README.md) y los README raíz
  sincronizados.

## Validación y limitaciones

`uni2-mod-doc docs check` ejecuta las comprobaciones de skills (`missing_skills_dir`, `missing_skill`,
`skill_id_invalid`, `skill_frontmatter_missing`, `skill_description_missing`,
`skill_body_empty`, `missing_skill_translation` y códigos relacionados) junto con comprobaciones de
enlaces, completitud de traducciones e higiene de assets. `tests/test_skills.py` verifica las skills
del repositorio, la configuración de OpenCode y el rechazo de skills malformadas por el verificador.

Las skills son orientación, no una frontera de seguridad: un agente con acceso a archivos o shell
todavía puede intentar acciones inseguras. Los permisos y el sandbox pertenecen a la configuración
del MCP/cliente. El comportamiento en runtime y el rendimiento de clientes de IA específicos no se
probaron en esta versión.

## Véase también

- [Servidor MCP](../mcp/README.md)
- [Metodología de investigación](../research/research-methodology.md)
- [Contribución](../../../CONTRIBUTING.es.md)
- [Política de seguridad](../../../SECURITY.es.md)
