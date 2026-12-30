# Hoja de ruta

Esta hoja de ruta describe la evolución prevista de Uni2-Mod_Doc. Es deliberadamente conservadora:
cada fase comienza solo cuando existen la evidencia y las pruebas de la fase anterior. Los elementos
no son promesas de fechas, y nada que no esté respaldado por evidencia verificada se publicará como
si lo estuviera.

Leyenda de estado: **done** · **in progress** · **planned** · **not started / gated on research**.

## Fase 1 — Metodología de investigación y verificación de fuentes (done)

- [x] Establecer etiquetas de confianza y separación de fuentes (juego, UNI2-IM, comunidad, experimentos).
- [x] Fijar la fuente de UNI2-IM en un commit específico (`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, v1.1.4).
- [x] Verificar el diseño del índice de archivo contra `src/Game/Files/GameArchive.cpp` y el juego instalado.
- [x] Verificar el comportamiento del lector estructural de `PAniDataFile` contra `src/Screens/PatReader.cpp`.
- [x] Verificar versión, exports, struct del host y flujo de carga de la API nativa de add-ons.
- [x] Verificar el catálogo de módulos de funciones, manifiestos, bindings Lua, diseño de paquetes de
      assets y flujo de actualización.
- [x] Registrar evidencia y discrepancias entre documentación y fuente.

## Fase 2 — Registro de formatos y herramientas de archivo de datos (done)

- [x] `schemas/resource-formats/registry.json` más metadatos por formato.
- [x] Analizador de solo lectura de índices de archivo con soporte para registros de entrada de 80 y
      64 bytes.
- [x] Escáner de `d/` que refleja el descubrimiento de índices de UNI2-IM, con informes de integridad
      más estrictos.
- [x] Extracción en streaming acotada con protección contra sobrescritura y sobrescritura del origen.
- [x] Pruebas sintéticas que cubren reglas de cabecera, semántica de búsqueda, límites y rutas inseguras.
- [x] Verificación en la instalación real: 27 índices, 1.126 carpetas, 20.188 entradas, cero errores.

## Fase 3 — Herramientas estructurales de PAT (done para el subconjunto verificado)

- [x] Analizador estructural de patrón/sprite/parte/atlas que refleja `PatReader.cpp`.
- [x] Decodificador RLE sin escape con seguimiento de finalización y consumo del flujo.
- [x] Validación de cabecera DDS y extracción de DDS de atlas con nombres de archivo saneados.
- [x] Verificación en archivos reales de tres archivos `.pat` (recuentos, cuatro atlas RLE, hashes DDS).
- [x] Pruebas sintéticas para atlas directos/RLE, entrada truncada, cabeceras DDS incorrectas, RLE
      incompleto.

## Fase 4 — Base de la documentación (done)

- [x] Páginas de introducción, investigación, integración con UNI2-IM, formatos, estructura del juego,
      extracción y dominios con contenido real y citas.
- [x] Matriz de preparación de reconstrucción que separa "puede leer" de "puede reconstruir".
- [x] Puntos de entrada README en portugués (Brasil) y español.
- [x] `docs check` y validación de registro conectados a las pruebas y a CI.

## Fase 5 — Puertas de calidad y distribución de la base (done)

- [x] Suite `unittest` de biblioteca estándar; pruebas opcionales de juego real mediante `UNI2_GAME_DIR`.
- [x] GitHub Actions CI en Python 3.11, 3.12 y 3.13.
- [x] Ejemplo de solo lectura ejecutable (`examples/inspect_installation.py`).
- [x] Licencia MIT, changelog, políticas de contribución y seguridad.

## Fase 6 — Publicación y revisión (in progress)

- [x] Inicializar repositorio, commit y push a `mistowest/Uni2-Mod_Doc`.
- [x] Confirmar que CI está en verde en GitHub para todas las versiones de Python soportadas (3.11, 3.12, 3.13).
- [ ] Triar issues y preguntas de investigación de la primera revisión pública.

## Fase 7 — Servidor MCP y Agent Skills (done en 0.2.0)

- [x] Servidor MCP local stdio de biblioteca estándar (`uni2-mod-doc mcp serve --root .`) que expone 15
      herramientas que envuelven funciones de solo lectura/extracción ya implementadas y probadas.
- [x] Recursos de solo lectura `uni2://docs/...` y `uni2://skills/...` con confinamiento de rutas y
      límites de lectura; handshake clásico `initialize` en las revisiones de protocolo 2024-11-05,
      2025-03-26 y 2025-06-18.
- [x] Cuatro Agent Skills en `skills/` (investigación de archivos, inspección de PAT, referencia de
      add-ons de UNI2-IM, contribuidor del repositorio) y registro en `opencode.json`.
- [x] Pruebas de subproceso/protocolo stdio, validación de argumentos, límites, recorrido y de extremo a
      extremo para cada herramienta MCP; validación de skills en `docs check` y `tests/test_skills.py`.
- [x] Prueba rápida MCP stdio en CI y documentación (`docs/es/mcp/`, `docs/es/skills/`, inicios rápidos
      del README).
- [x] CI en verde en Python 3.11, 3.12 y 3.13 (ejecución 52792298162 para el commit `19d1bc4`).

## Fase 8 — Documentación completa en pt-BR y español (done en 0.3.0)

- [x] Traducir cada página en inglés de `docs/` a portugués de Brasil (`docs/pt-BR/`) y español
      (`docs/es/`), preservando estructura, bloques de código y etiquetas de confianza.
- [x] Añadir documentos de política localizados de la raíz (`*.pt-BR.md`, `*.es.md` para `CONTRIBUTING`,
      `SECURITY`, `ROADMAP`, `CHANGELOG`) y actualizar `README.pt-BR.md`/`README.es.md`.
- [x] Añadir copias de referencia `SKILL.pt-BR.md` y `SKILL.es.md` para las cuatro skills.
- [x] Exigir completitud de traducción, espejos no vacíos/no idénticos, detección de huérfanos y copias
      de traducción de skills en `docs check`; añadir `tests/test_translations.py`.
- [x] Registrar la verificación en Python 3.13.5 de Windows bajo Wine 10 (E-008) y la ejecución de
      traducción/comprobaciones (E-009).

## Siguiente: profundizar la cobertura verificada (planned)

Estos elementos están ordenados por cuán directamente desbloquean trabajo de reconstrucción, pero cada
uno exige nueva evidencia primero.

1. **Censo completo de etiquetas de PAT.** Recorrer cada `.pat` del juego instalado en solo lectura,
   contar etiquetas desconocidas y eventos de resincronización y documentar qué omite `PatReader`.
   Criterio de salida: un informe de censo (solo recuentos agregados, sin assets) y una lista de
   etiquetas sin resolver.
2. **Semántica de sprite/parte.** Verificar qué significan realmente `PPUV`, `PPCC`, `PPSS`, `PPTP`,
   `PPPA`, `PPTE`, `PPPP`, `PPJP`, las flags de sprite (`PRFL`, `PRRV`, `PRSP`, `APRC`, `LPRA`) y
   `PRA3` en runtime. Requiere experimentos dirigidos en runtime o una comprobación cruzada con el
   comportamiento del juego.
3. **Decodificación de píxeles DDS.** Decodificar payloads ARGB y DXT5 para validar superficies y
   producir diagnósticos (por ejemplo comprobaciones de tile) sin publicar assets decodificados.
   Necesita texturas de referencia sintéticas.
4. **Investigación de escritor PAT.** Solo después de entender el censo de etiquetas y la semántica de
   sprites: diseñar un codificador para el subconjunto verificado y probar idas y vueltas de forma
   sintética. **No iniciado; bloqueado.**
5. **Formato de paleta (`.pal`).** Inspeccionar archivos `.pal` reales, comparar con el código de
   paletas de UNI2-IM y la pista comunitaria Hantei-kun (si la licencia lo permite), y verificar si
   `.pal` puede analizarse con independencia de los assets `BasePals` basados en PNG.
6. **Datos de personaje (`.ha6`, `data/`, `script/`).** Establecer si `.ha6` es un contenedor o datos
   de script compilado, y documentar solo lo verificado. Ningún analizador hasta entonces.
7. **Contenedor de modelos de escenario (`fbxex`).** Verificar de forma independiente el diseño
   descrito en `wiki/Stage-models.md` de UNI2-IM contra entradas `bg.fbx.bin` reales y registrarlo como
   CONFIRMED o corregir la wiki. Ningún conversor hasta verificarlo.
8. **Ruta de sustitución de audio.** La wiki de UNI2-IM describe la sustitución y conversión a Ogg
   Vorbis; verificar la nomenclatura exacta de archivos, las entradas aceptadas y el comportamiento de
   caché a partir de la fuente y de experimentos.
9. **Formato de replay.** Investigar las funciones compactas de `uni2.replay` y los archivos de replay;
   documentar solo el diseño verificado.
10. **Semántica de animación.** Investigar cómo se relacionan patrones, sprites y temporización del
    juego. No hay compilador de animación planificado hasta que se confirme la semántica de `.pat`.

## Más adelante: herramientas y ecosistema (planned, gated)

- **Ayudantes de desarrollo de add-ons** (linter de manifiesto, referencia de API generada a partir de
  bindings verificados) una vez que la superficie Lua/nativa se vuelva a verificar contra la versión
  objetivo.
- **Biblioteca auxiliar en C++** solo para operaciones con pruebas y una frontera de licencia clara;
  ningún código GPL copiado.
- **Herramientas MCP y skills adicionales** solo cuando estén respaldadas por capacidades nuevas
  verificadas y probadas con límites de entrada explícitos. No se publicará ninguna herramienta sin
  probar. (El servidor MCP y las cuatro skills de 0.2.0 están listos; véase la Fase 7.)
- **Ejemplos y empaquetado** para flujos verificados; ningún asset binario.
- **Mantenimiento de traducciones:** mantener los espejos completos pt-BR y español sincronizados con
  cada cambio en inglés; la revisión por hablantes nativos es bienvenida.

## Explícitamente fuera de alcance por ahora

- Redistribuir o empaquetar recursos del juego, contenido descifrado del juego o texturas/audio
  extraídos.
- Modificar el ejecutable del juego o eludir expectativas de anti-cheat/integridad en línea.
- Soportar juego en línea con datos del juego modificados cuando ambos lados no están parcheados de
  forma idéntica.
- Afirmar compatibilidad en runtime para cualquier archivo reconstruido sin una prueba de runtime
  aparte.

Véase [docs/es/research/open-questions.md](docs/es/research/open-questions.md) para el backlog de
investigación detrás de estos elementos y [docs/es/research/research-status.md](docs/es/research/research-status.md)
para el estado actual.
