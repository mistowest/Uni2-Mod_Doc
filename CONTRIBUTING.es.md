# Contribuir a Uni2-Mod_Doc

Gracias por ayudar a mejorar la base de evidencia para el modding de UNDER NIGHT IN-BIRTH II
Sys:Celes. Este proyecto valora **evidencia rastreable por encima del volumen**: un hallazgo pequeño
y reproducible vale más que una afirmación grande sin verificar.

## Reglas fundamentales

1. **Nunca versiones recursos del juego.** Eso incluye archivos extraídos de los archivos de `d/`,
   archivos `.pat`, texturas `.dds`, audio, `.ha6`, `.pal`, `.fbx`, capturas de pantalla con arte del
   juego o binarios modificados del juego. Las pruebas deben usar fixtures sintéticas construidas en
   código. `uni2-mod-doc docs check` rechaza archivos con extensiones de recurso o binario.
2. **Mantén las instalaciones del juego en solo lectura.** Los scripts de investigación no deben
   escribir en el directorio del juego, modificar `d/` ni reemplazar ejecutables. Extrae a un
   directorio temporal fuera del repositorio.
3. **Respeta las licencias y no copies código GPL.** UNI2-IM es GPL-3.0. Este repositorio es MIT.
   Puedes leer el código de UNI2-IM para entender y citar comportamiento (ruta + línea + commit), pero
   no copies su código, comentarios, tablas o recursos a este repositorio. Las herramientas de la
   comunidad son pistas salvo que su licencia esté confirmada y sea compatible; pregunta antes de
   importar cualquier cosa.
4. **Etiqueta la confianza y separa las fuentes.** Cada afirmación técnica necesita una de las
   etiquetas de abajo y debe indicar si procede del **juego**, de **UNI2-IM** (código fuente o su
   documentación), de herramientas/wikis de la **comunidad** o de los **experimentos de este
   proyecto**. La propia documentación de UNI2-IM es una afirmación que verificar, no una prueba.
5. **Nunca afirmes que extraer implica reconstruir.** No describas un lector o extractor como prueba
   de que funciona un escritor, repaquetador, importador o reemplazo en runtime. Si la reconstrucción
   no está probada, dilo.
6. **Sin andamiaje vacío.** No añadas scripts, directorios, herramientas MCP, skills, esquemas ni
   comandos que no tengan detrás una implementación funcional y probada.

## Etiquetas de confianza

| Etiqueta | Úsala cuando |
|---|---|
| **CONFIRMED** | Verificado directamente contra archivos del juego instalado y/o código fuente primario, con evidencia reproducible registrada en el repositorio. |
| **STRONGLY SUPPORTED** | Varias observaciones independientes o fuentes primarias coinciden, pero no se comprobó cada variante. |
| **EXPERIMENTAL** | Observado en una muestra limitada o inferido de evidencia parcial; las herramientas y docs deben señalarlo. |
| **UNKNOWN** | Se conoce su existencia, pero el diseño o la semántica no están verificados aquí. |
| **UNSUPPORTED** | Afirmado en otro lugar, pero sin respaldo de evidencia disponible para este proyecto. |

Las definiciones autoritativas están en
[schemas/resource-formats/registry.json](schemas/resource-formats/registry.json) y
[docs/es/research/research-methodology.md](docs/es/research/research-methodology.md).

## Requisitos de evidencia

Para una afirmación de formato nueva o modificada, incluye:

- **Qué se observó:** nombres de archivo, tamaños y hashes SHA-256 de las entradas examinadas.
- **Cómo se observó:** el comando o código mínimo usado y la versión de la herramienta.
- **Qué dice la fuente primaria:** ruta y números de línea de UNI2-IM en un commit nombrado, o el
  archivo de documentación y líneas.
- **Límites:** qué *no* verificaste (otros archivos, variantes, plataformas, versiones del juego).
- **Una comprobación reproducible:** una prueba sintética si el diseño se puede modelar, o una
  prueba opcional de juego si necesita la instalación real.

Registra experimentos en [docs/es/research/evidence-log.md](docs/es/research/evidence-log.md) y
actualiza [docs/es/research/research-status.md](docs/es/research/research-status.md) cuando una
pregunta se resuelva o se abra.

## Añadir o cambiar un formato en el registro

1. Edita `schemas/resource-formats/registry.json` (versión 1 del esquema).
2. Añade o actualiza el JSON de metadatos por formato junto a él. Claves obligatorias: `id`, `name`,
   `category`, `confidence`, `summary`, `specification`, `tooling`, `evidence`, `limits`,
   `reconstruction_implied`.
3. Escribe la especificación en `docs/formats/`. Toda ruta `spec` del registro debe existir.
4. `reconstruction_implied` debe ser `false`. La línea 0.x no soporta flags de herramienta `write` o
   `reconstruct`; no los pongas a `true` sin un escritor implementado y probado y una revisión de
   diseño aparte.
5. El `tooling` del registro debe concordar con los metadatos: lista de herramientas no vacía cuando
   cualquier flag de herramienta de los metadatos sea `true`, vacía cuando ninguno lo sea.
6. Ejecuta `uni2-mod-doc registry validate --root .` y `uni2-mod-doc docs check --root .`.

## Flujo de trabajo de desarrollo

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -t . -v
uni2-mod-doc docs check --root .
uni2-mod-doc registry validate --root .

# Optional: copy .env.example to .env, set UNI2_GAME_DIR to the game's d/ directory,
# source it explicitly (set -a; . ./.env; set +a), then run real-game/CLI/MCP checks
# without repeating the path. Never commit .env.
```

- Versiones de Python soportadas: 3.11, 3.12, 3.13. Usa solo la biblioteca estándar; CI no instala
  paquetes de terceros.
- Mantén las herramientas de solo lectura como de solo lectura. Las nuevas rutas de extracción deben
  validar límites, rechazar sobrescrituras sin una flag de fuerza explícita, sanear nombres de salida
  y escribir mediante un archivo temporal.
- Añade pruebas para cada cambio de comportamiento. Usa fixtures sintéticas en `tests/fixtures.py`.
- Los cambios de MCP necesitan pruebas de protocolo stdio en `tests/test_mcp.py`; los cambios de
  skills se comprueban con `docs check` y `tests/test_skills.py`; los cambios de traducción se
  comprueban con `docs check` y `tests/test_translations.py`.
- Las pruebas dependientes del juego son opcionales: define `UNI2_GAME_DIR` al directorio `d/` del
  juego para habilitarlas (véase `.env.example` y `tests/test_real_game.py`). Deben omitirse
  limpiamente cuando la variable no está definida. La CLI `archive scan`/`archive extract-path`, el
  ejemplo y las herramientas de archivo MCP recurren a la misma variable cuando se omite `d_dir`;
  las rutas explícitas siguen teniendo prioridad.
- Mantén los enlaces de documentación relativos y válidos; `docs check` comprueba enlaces internos y
  traducciones completas en pt-BR/español. Cada cambio en docs en inglés necesita actualizaciones
  correspondientes en los espejos.

## Servidor MCP y skills

- **Las herramientas MCP deben envolver funciones ya implementadas y probadas.** No expongas una
  operación de formato por MCP antes de que exista en la biblioteca y tenga pruebas. Mantén los
  esquemas de herramienta estrictos (`additionalProperties: false`), límites explícitos y anotaciones
  precisas: las herramientas de solo lectura usan `readOnlyHint: true`; las de extracción que pueden
  escribir o reemplazar archivos no deben hacerlo.
- Los fallos de ejecución de herramientas (archivo ausente, sobrescritura rechazada, PAT inválido) se
  devuelven como resultados normales de herramienta con `isError: true`; los argumentos inválidos/
  herramientas desconocidas devuelven JSON-RPC `-32602`. Mantén el bucle stdio limpio: stdout es solo
  protocolo, los diagnósticos van a stderr.
- Añade o amplía pruebas de subproceso en `tests/test_mcp.py` para cada herramienta, recurso o regla
  de argumento nueva/cambiada, incluidos casos negativos (recorrido, rechazo de sobrescritura, errores
  de tipo/rango). Actualiza [docs/es/mcp/README.md](docs/es/mcp/README.md) y el recuento/descripción
  de herramientas en los READMEs.
- **Skills** viven en `skills/<id>/SKILL.md`; los IDs son kebab-case en minúsculas, 1–64 caracteres,
  y coinciden con el nombre del directorio. Empieza con frontmatter que contenga `name` y un
  `description` de una línea (como máximo 1024 caracteres). Las instrucciones deben ser accionables,
  nombrar los comandos MCP/CLI y enlazar a docs existentes con rutas relativas. Nunca incluyas
  recursos del juego, código GPL, secretos ni instrucciones para eludir comprobaciones de seguridad.
  Cada skill también exige copias de referencia traducidas `SKILL.pt-BR.md` y `SKILL.es.md` de las
  instrucciones (manteniendo los mismos enlaces relativos válidos desde el directorio de la skill).
- Añade una skill solo cuando codifique un flujo de trabajo verificado; actualiza
  [docs/es/skills/README.md](docs/es/skills/README.md) y `REQUIRED_SKILLS` en
  `src/uni2_mod_doc/checks.py` cuando cambie el conjunto esperado. Añade o actualiza pruebas en
  `tests/test_skills.py`.
- Las skills son instrucciones simples, no permisos. Mantén el `opencode.json` del repositorio
  (`"skills": ["./skills"]`) y menciona que otros clientes pueden apuntar al mismo directorio.

## Estilo de documentación

- La documentación primaria está en **inglés**. Cada página de `docs/` exige un espejo en portugués
  de Brasil en `docs/pt-BR/` y un espejo en español en `docs/es/`; los documentos de política de la
  raíz (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) tienen espejos `*.pt-BR.md` y `*.es.md`,
  los READMEs usan `README.pt-BR.md`/`README.es.md`, y cada skill tiene `SKILL.pt-BR.md`/
  `SKILL.es.md`. El inglés sigue siendo autoritativo si una traducción se retrasa o entra en
  conflicto. `docs check` comprueba presencia, que no estén vacías, texto no idéntico, ausencia de
  traducciones huérfanas y resolución de enlaces; la precisión semántica aún requiere revisión humana.
- En las traducciones, mantén intactos títulos, bloques de código, comandos, rutas de archivo, hashes,
  identificadores y etiquetas de confianza (`CONFIRMED`, `STRONGLY SUPPORTED`, `EXPERIMENTAL`,
  `UNKNOWN`, `UNSUPPORTED`). Adapta los enlaces a archivos de política localizados de la raíz cuando
  corresponda (por ejemplo `../../CONTRIBUTING.es.md` desde una página es) y mantén válido todo enlace
  relativo.
- Cita la fuente de UNI2-IM como `src/Path/File.cpp:line` en el commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, salvo que documentes otro commit (indícalo).
- Cita la documentación de UNI2-IM explícitamente como `MODDING_GUIDE.md` o `wiki/<Page>.md`, y
  etiquétala como afirmación documental.
- Prefiere tablas y secciones breves. Indica los límites justo debajo de la afirmación que califican.
- No pegues contenidos de archivos del juego, código descompilado extenso ni grandes tablas de datos
  extraídos.

## Informar de discrepancias entre documentación y fuente

Si la guía o la wiki de UNI2-IM discrepan de su código fuente, añade una entrada en
[docs/es/research/doc-source-discrepancies.md](docs/es/research/doc-source-discrepancies.md) con
ambos lados y números de línea, y corrige las páginas afectadas aquí. No elijas un lado en silencio.

## Pull requests

- Mantén los cambios centrados y describe la evidencia que los respalda.
- Anota los comandos que ejecutaste y sus resultados.
- Para cambios de documentación, actualiza la página en inglés y ambos espejos localizados en el mismo
  cambio; ejecuta `docs check` y la suite de pruebas.
- Confirma que no hay recursos del juego ni salidas extraídas en stage (`git status`).
- Al contribuir, aceptas que tus cambios se licencian bajo la [licencia MIT](LICENSE) del repositorio.

## Preguntas y seguridad

- Abre un issue para preguntas de investigación o lagunas de documentación.
- Informa en privado de comportamiento de extracción inseguro, recorrido de rutas o evasiones de
  validación, como se describe en [SECURITY.es.md](SECURITY.es.md).
