---
name: uni2-improvement-mod-addons
description: Responder preguntas y orientar la autoría de add-ons, módulos, File Mods, paquetes de assets, APIs Lua/nativa, empaquetado y actualizaciones de UNI2-Improvement-Mod (UNI2-IM) usando documentación verificada en la fuente fijada en v1.1.4. Usar al trabajar con internos de UNI2-IM, addon.ini, Modules.ini, llamadas Lua uni2 o API nativa de add-ons; nunca inventes contratos de API no probados.
---

# Referencia de add-ons e integración de UNI2-IM

Usa esta skill cuando una tarea implique UNI2-Improvement-Mod: manifiestos de add-on, add-ons Lua o
nativos, los 14 módulos de funciones, paquetes de assets (`BasePals`, `Patches`, `StageIcons`,
`Shaders`), File Mods, `repo.txt`, actualizaciones o empaquetado de releases.

## Reglas de evidencia

- La fuente de verdad fijada es `Zanaylo/UNI2-Improvement-Mod` en el commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). Las citas en los docs usan rutas relativas a
  ese repositorio.
- El `MODDING_GUIDE.md` y la `wiki/` de UNI2-IM son **afirmaciones**, no prueba. Los docs registran
  discrepancias en
  [doc-source-discrepancies.md](../../docs/es/research/doc-source-discrepancies.md) — por ejemplo, la
  API nativa es **versión 7** en la fuente, no la v2 mostrada en la guía (D-01), y la referencia Lua
  omite varias funciones registradas (D-02).
- Los nombres y la pertenencia a tablas de los bindings Lua están auditados; los tipos de argumento,
  los contratos de retorno, el threading y parte de la semántica de eventos son **UNKNOWN** salvo que
  los docs digan lo contrario. No presentes firmas adivinadas como hechos.
- UNI2-IM es **GPL-3.0**; este repositorio es MIT y no copia código ni cabeceras GPL. Al hablar de
  add-ons nativos, indica al usuario que obtenga `AddonApi.h` de UNI2-IM y respete su licencia.
- El comportamiento en runtime se auditó en la fuente, no se reprodujo aquí en Windows. Etiqueta
  claramente las afirmaciones de runtime específicas de Windows.

## Flujo de trabajo

1. **Identifica el área** y busca/lee la página relevante con las herramientas MCP `docs_search` /
   `docs_read` o en `docs/es/improvement-mod/`:
   - Carpeta de add-on, claves de `addon.ini`, reglas de carga y recarga:
     [addons.md](../../docs/es/improvement-mod/addons.md).
   - Claves de módulo, valores predeterminados limpios frente a reparados, modo streamer y activación
     transitoria:
     [modules.md](../../docs/es/improvement-mod/modules.md).
   - Raíces/capas de File Mods, `mod.ini` y descubrimiento de paquetes:
     [file-mods.md](../../docs/es/improvement-mod/file-mods.md).
   - Carpetas de assets y validación:
     [asset-packs.md](../../docs/es/improvement-mod/asset-packs.md).
   - Tablas globales `uni2` de Lua y advertencias:
     [lua-api.md](../../docs/es/improvement-mod/lua-api.md).
   - Exports/struct del host de la API nativa v7 y esqueleto ilustrativo:
     [native-api.md](../../docs/es/improvement-mod/native-api.md).
   - Store, `repo.txt`, manifiestos, checksums, actualizaciones y empaquetado:
     [distribution-and-updates.md](../../docs/es/improvement-mod/distribution-and-updates.md).
   - Lista de verificación práctica para autores y tabla de discrepancias:
     [addon-development/README.md](../../docs/es/addon-development/README.md).
2. **Responde con detalles fundamentados en la fuente**: cita claves de manifiesto, tokens de módulo,
   rutas, límites y referencias de línea de la fuente a partir de los docs. Si un detalle no está
   documentado o no se auditó, di **UNKNOWN** y explica cómo verificarlo contra la fuente fijada o una
   prueba controlada en Windows.
3. **Señala de forma proactiva las trampas conocidas**: `Assets = ...` es solo visual (D-04);
   desactivar un add-on no reescribe `Modules.ini` (D-05); las instalaciones desde GitHub necesitan un
   manifiesto de release y un ZIP, no un zipball de rama (D-06); `addons/catalog.json` es una entrada
   de empaquetado, no el catálogo activo de la store (D-07); las descargas directas exigen ZIP y
   muestran una advertencia de no firmado (D-11); la activación de módulos ocurre antes del
   congelamiento en el inicio; el modo streamer suprime ocho módulos.
4. **Para solicitudes de autoría**, sigue
   [la guía de desarrollo de add-ons](../../docs/es/addon-development/README.md): manifiesto mínimo,
   diseño de carpeta, requisitos de DLL x86, límites de seguridad de Lua y lista de verificación de
   pruebas. No afirmes que un add-on funciona sin una prueba en runtime. No generes ni pidas recursos
   del juego para empaquetar.

## Mapa de referencia

- [Visión general de UNI2-IM](../../docs/es/improvement-mod/overview.md)
- [Discrepancias documentación/fuente](../../docs/es/research/doc-source-discrepancies.md)
- [Estado de investigación del proyecto](../../docs/es/research/research-status.md)
- [Servidor MCP](../../docs/es/mcp/README.md)
