# Documentación de Uni2-Mod_Doc

**Idiomas:** [English](../README.md) · [Português (Brasil)](../pt-BR/README.md) · Español (esta página)

Este directorio es la base de conocimiento para la investigación de modding de UNDER NIGHT IN-BIRTH
II Sys:Celes. Acompaña al kit de solo lectura `uni2-mod-doc`, al servidor MCP local y a las Agent
Skills, y al registro de formatos de recursos en
[`schemas/resource-formats/`](../../schemas/resource-formats/registry.json).
Cada página en inglés de este directorio tiene un espejo en portugués de Brasil en
[`pt-BR/`](../pt-BR/README.md) y un espejo en español en [`es/`](../es/README.md); la tabla de
abajo enlaza los originales en inglés, y cada índice localizado lista sus propias páginas.

**¿Nuevo por aquí?** Lee [Introducción → Visión del proyecto](introduction/project-vision.md),
después [Estado de la investigación](research/research-status.md) para saber qué se conoce
realmente, y [Preparación para la reconstrucción](reconstruction/readiness-matrix.md) antes de
suponer que algún formato puede reconstruirse.

## Cómo leer una página

- Toda afirmación técnica lleva una etiqueta de confianza: **CONFIRMED**, **STRONGLY SUPPORTED**,
  **EXPERIMENTAL**, **UNKNOWN** o **UNSUPPORTED**. Las definiciones están en
  [research-methodology.md](research/research-methodology.md).
- Las fuentes se separan en **juego**, **UNI2-IM**, **comunidad** y **este proyecto**.
- Las citas del código fuente de UNI2-IM usan rutas relativas a su repositorio en el commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (versión 1.1.4), por ejemplo
  `src/Game/Files/GameArchive.cpp:13`. La documentación propia de UNI2-IM (`MODDING_GUIDE.md`,
  `wiki/`) se trata como una *afirmación*, no como prueba; las discrepancias con el código fuente
  se registran en [doc-source-discrepancies.md](research/doc-source-discrepancies.md).
- Los hechos del juego citan los experimentos de [evidence-log.md](research/evidence-log.md), que
  registran hashes, recuentos y comandos. Los archivos del juego nunca se versionan.
- "La extracción funciona" nunca significa "la reconstrucción funciona". Véase
  [reconstruction/README.md](reconstruction/README.md).
- La página en inglés es la autoritativa; si una traducción se retrasa o entra en conflicto, sigue
  el original en inglés y actualiza ambos espejos (`docs check` exige que los espejos existan y que
  los enlaces resuelvan).

## Mapa de la documentación

### Introducción

| Página | Qué cubre |
|---|---|
| [Visión del proyecto](introduction/project-vision.md) | Por qué existe este proyecto, principios, público, alcance y no objetivos. |
| [Arquitectura del proyecto](introduction/project-architecture.md) | Cómo encajan docs, kit de herramientas, registro, pruebas, CI y la frontera de integración con UNI2-IM. |

### Investigación

| Página | Qué cubre |
|---|---|
| [Metodología de investigación](research/research-methodology.md) | Etiquetas de confianza, protocolo de evidencias, reglas de solo lectura, limitaciones. |
| [Estado de la investigación](research/research-status.md) | Estado verificado actual por área y lo que sigue desconocido. |
| [Fuentes](research/sources.md) | Fuentes fijadas por commit, metadatos de la instalación del juego, pistas de la comunidad. |
| [Registro de evidencias](research/evidence-log.md) | Experimentos fechados con hashes, recuentos y comandos de reproducción. |
| [Discrepancias entre documentación y código fuente](research/doc-source-discrepancies.md) | Dónde la guía/wiki de UNI2-IM discrepa de su código fuente. |
| [Preguntas abiertas](research/open-questions.md) | El backlog de investigación, con por qué importa cada pregunta y cómo probarla. |

### Integración con UNI2-IM

| Página | Qué cubre |
|---|---|
| [Visión general](improvement-mod/overview.md) | Qué es UNI2-IM, cómo se carga, su licencia y la frontera de integración. |
| [File mods](improvement-mod/file-mods.md) | Sobrescrituras virtuales de archivos, precedencia de capas, `mod.ini`, paquetes y zips. |
| [Add-ons](improvement-mod/addons.md) | Carpetas de add-ons, `addon.ini`, descubrimiento, activación y semántica de recarga. |
| [API Lua](improvement-mod/lua-api.md) | Tabla global `uni2` verificada en el código fuente, subtablas y discrepancias con la guía. |
| [API nativa](improvement-mod/native-api.md) | `UNI2_ADDON_API_VERSION 7`, struct de host, exports, flujo de carga. |
| [Módulos](improvement-mod/modules.md) | Los 14 módulos de features, valores por defecto, activación y comportamiento de congelación. |
| [Paquetes de assets](improvement-mod/asset-packs.md) | Diseño y precedencia de `BasePals`, `Patches`, `StageIcons`, `Shaders`. |
| [Distribución y actualizaciones](improvement-mod/distribution-and-updates.md) | Manifiestos, catálogos, reglas de checksum, flujo del loader y del actualizador. |

### Formatos

| Página | Estado | Qué cubre |
|---|---|---|
| [Índice de formatos](formats/README.md) | — | Visión general del registro y cómo añadir un formato. |
| [Índice de archivo de datos](formats/data-archive-index.md) | CONFIRMED | Diseño del índice de `d/`, reglas de búsqueda, validación, extracción. |
| [PAniDataFile (.pat)](formats/panidatafile-pat.md) | CONFIRMED (subconjunto) | Firma, patrones, sprites, partes, atlas, RLE, DDS, límites. |
| [Salida DDS](formats/dds.md) | CONFIRMED | Diseño de la cabecera producida por los atlas de PAT, censo de atlas PAT (911/911 válidos) y encuesta estructural de DDS sueltos (2,809), límites. |
| [HA6](formats/ha6.md) | UNKNOWN | Solo observaciones estructurales (prefijo compartido, apariciones de etiquetas brutas); sin gramática ni herramientas. |
| [Paleta (.pal)](formats/pal.md) | UNKNOWN | Solo observaciones de tamaño fijo/cabecera/bloque y correlación con BasePals; sin parser ni herramientas. |
| [Modelo de escenario fbxex](formats/fbxex-stage-model.md) | UNKNOWN | Comparación estructural de 29 archivos/JSON y observaciones de `.img`; conversión/reconstrucción no verificadas, sin herramientas. |

### MCP y Skills

| Página | Qué cubre |
|---|---|
| [Servidor MCP](mcp/README.md) | Servidor stdio local, soporte de protocolo, 15 herramientas, recursos, configuración de cliente, límites y seguridad. |
| [Skills](skills/README.md) | Las cuatro Agent Skills, descubrimiento/instalación, uso con MCP y reglas de autoría. |

### Estructura del juego, extracción y dominios

| Página | Qué cubre |
|---|---|
| [Estructura del juego](game-structure/README.md) | Diseño de la instalación, inventario de `d/`, ejecutables, metadatos de build, correlaciones de campos de índice. |
| [Extracción](extraction/README.md) | Flujo seguro de extracción, comodidad que ofrece `UNI2_GAME_DIR`, higiene de salida, reglas legales y de assets. |
| [Sprites](sprites/README.md) | Modelo de sprite/parte/atlas de PAT hasta donde se verificó; límites. |
| [Paletas](palettes/README.md) | Features de paleta de UNI2-IM frente al diseño binario no verificado de `.pal`. |
| [Animación](animation/README.md) | Patrones y campos de sprite; qué es "animación" y qué no está verificado. |
| [Audio](audio/README.md) | Entradas de audio en los archivos, paquetes de sonido de UNI2-IM y afirmaciones de sustitución. |
| [Personajes](characters/README.md) | Carpetas indexadas por personaje, pistas sobre `.ha6`, lagunas. |
| [Escenarios](stages/README.md) | Entradas de escenario, `BgList`, modelos/texturas, afirmaciones sobre manejo de escenarios en UNI2-IM. |
| [Visión general de la reconstrucción](reconstruction/README.md) | Qué exigiría la reconstrucción y por qué está bloqueada. |
| [Matriz de preparación](reconstruction/readiness-matrix.md) | Estado por formato de lectura/validación/extracción/escritura/reconstrucción. |
| [Desarrollo de add-ons](addon-development/README.md) | Notas prácticas basadas en el código fuente para autores de add-ons (con advertencias). |
| [Solución de problemas](troubleshooting/README.md) | Problemas comunes de herramientas y flujos de trabajo. |
| [Glosario](glossary/README.md) | Términos usados en la documentación. |

## Comprobaciones de la documentación

`uni2-mod-doc docs check --root .` verifica que los archivos y secciones obligatorios existan y no
estén vacíos, que las skills tengan IDs, frontmatter, instrucciones y copias de referencia
traducidas válidos, que cada página en inglés de `docs/` tenga espejos no vacíos en pt-BR y español
(y que no existan traducciones huérfanas), que existan los documentos de política localizados en la
raíz, que los enlaces Markdown relativos resuelvan, que el registro y los metadatos por formato
sean consistentes y que no se haya cometido ningún archivo con extensión de asset de juego o
binaria. Se ejecuta en CI y en la suite de pruebas.

## Contribuir a la documentación

Véase [CONTRIBUTING.md](../../CONTRIBUTING.es.md) ([English](../../CONTRIBUTING.md) ·
[pt-BR](../../CONTRIBUTING.pt-BR.md)). En resumen: cita una fuente con número de línea o una
entrada del registro de evidencias, asigna una etiqueta de confianza, declara los límites y nunca
incluyas assets del juego ni grandes volúmenes de datos extraídos. El inglés es el idioma canónico
de la documentación; cada página en inglés debe mantener sincronizados sus espejos en portugués de
Brasil (`docs/pt-BR/`) y español (`docs/es/`), junto con los documentos de política localizados en
la raíz y las traducciones de referencia de las skills.
