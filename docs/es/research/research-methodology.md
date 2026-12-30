# Metodología de investigación

Esta página define cómo se reúne, etiqueta y registra la evidencia en Uni2-Mod_Doc. El objetivo es
que cualquier lector pueda saber *cómo* se conoce una afirmación y *hasta dónde* se puede confiar en
ella.

## 1. Etiquetas de confianza

Las cinco etiquetas se definen en
[`schemas/resource-formats/registry.json`](../../../schemas/resource-formats/registry.json) y se usan
de forma consistente en la documentación y los metadatos.

| Etiqueta | Definición | Evidencia típica |
|---|---|---|
| **CONFIRMED** | Verificado directamente contra archivos del juego instalado y/o código fuente primario, con evidencia reproducible registrada en [evidence-log.md](evidence-log.md). | Diseños exactos de bytes comprobados contra archivos reales; ruta + línea de código fuente; recuentos y hashes reproducidos por una herramienta de este repositorio. |
| **STRONGLY SUPPORTED** | Respaldado por múltiples observaciones independientes o fuentes primarias, pero no verificado exhaustivamente en todas las variantes. | Dos archivos reales más código fuente, sin un censo completo; o una observación bien corroborada de la comunidad más una comprobación local. |
| **EXPERIMENTAL** | Observado en casos limitados o inferido de evidencia parcial; las herramientas deben etiquetar los resultados como experimentales. | Una muestra; una hipótesis que encaja con las observaciones actuales; comportamiento que depende de condiciones de runtime aún no aisladas. |
| **UNKNOWN** | Se sabe que existe (por ejemplo por la extensión de archivo), pero el diseño o la semántica no están verificados por este proyecto. | El inventario muestra 143 entradas `.ha6`; sin análisis de diseño. |
| **UNSUPPORTED** | Afirmado en otro lugar, pero sin respaldo en la evidencia disponible para este proyecto; no implementado. | Una afirmación de guía o de la comunidad contradicha por la fuente o no verificable con la evidencia actual. |

Reglas:

- Una etiqueta se aplica a una **afirmación específica**, no a un formato entero. Por ejemplo, el
  subconjunto estructural de PAT leído por `PatReader.cpp` es CONFIRMED, mientras que el significado de
  los flags de sprite es UNKNOWN.
- "CONFIRMED" en una página de formato nunca implica que se hayan comprobado todas las variantes o
  todos los archivos. La página debe indicar la muestra y los límites.
- Las afirmaciones sobre herramientas siguen la misma regla: `tooling` en el registro enumera solo lo
  que el código de este repositorio implementa y prueba realmente.

## 2. Clases de fuentes

La evidencia siempre se atribuye a una de cuatro clases:

1. **Juego** — los archivos del juego instalado (`uni2.exe`, índices y archivos de `d/`, archivos
   sueltos) tal como los instaló Steam en la máquina de investigación. La evidencia del juego se
   registra como hashes, tamaños, recuentos y salida de comandos; los archivos en sí nunca se hacen
   commit.
2. **UNI2-IM** — el código fuente de `Zanaylo/UNI2-Improvement-Mod` en un commit fijado, más su propia
   documentación (`README.md`, `MODDING_GUIDE.md`, `wiki/`). Código fuente y documentación se mantienen
   separados: la documentación es una *afirmación sobre* la fuente o el juego, y se comprueba contra la
   fuente. Las discrepancias van a
   [doc-source-discrepancies.md](doc-source-discrepancies.md).
3. **Comunidad** — herramientas, wikis, vídeos o publicaciones de terceros. Son pistas, no evidencia.
   Podemos citar que una afirmación existe, pero una afirmación de la comunidad nunca recibe la
   etiqueta CONFIRMED sin verificación directa. No se copian código ni assets de la comunidad.
4. **Este proyecto** — experimentos ejecutados con el kit de este repositorio o scripts de solo
   lectura ad-hoc, registrados en [evidence-log.md](evidence-log.md).

Un hallazgo puede combinar clases (por ejemplo, código fuente más una comprobación en archivo real). La
entrada del registro de evidencia enumera cada clase usada.

## 3. Fijación de versiones

- **UNI2-IM** está fijado en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27,
  versión 1.1.4 según `src/Core/info.h:4-8`). Toda cita de UNI2-IM usa rutas y números de línea de ese
  commit. Si upstream cambia, las páginas afectadas y la lista de discrepancias deben reverificarse.
- La evidencia del **juego** está ligada a la build instalada en la máquina de investigación: Steam app
  `2076010`, `appmanifest_2076010.acf` buildid `26038165`, y SHA-256 de `uni2.exe`
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`. Una actualización del juego puede
  cambiar recuentos y contenidos; se espera reverificar el diseño contra la nueva build.
- La evidencia del **kit** indica la versión (0.3.0 en esta versión) y el comando usado.

## 4. Protocolo de evidencia

Para cada experimento:

1. **Trabaja en modo de solo lectura.** Nunca modifiques archivos en la instalación del juego. Extrae a
   un directorio temporal fuera del repositorio (por ejemplo `/tmp/opencode/verify`).
2. **Registra las entradas.** Nombres de archivo, tamaños en bytes y hashes SHA-256. Para entradas de
   archivo, registra el archivo de índice, nombre del archivo, carpeta, nombre de la entrada,
   desplazamiento y tamaño.
3. **Registra el procedimiento.** El comando exacto o una descripción mínima del script, y la versión
   del kit.
4. **Registra el resultado.** Recuentos, campos estructurales, tamaños decodificados, hashes de salidas
   extraídas, problemas de validación.
5. **Declara qué no se comprobó.** Tamaño de la muestra, otros archivos no examinados, campos no
   interpretados.
6. **Nunca hagas commit de contenido extraído.** Solo los metadatos y hashes van al registro de
   evidencia.

Regla de verificación cruzada: cuando el código fuente y los archivos reales discrepan, o cuando un
lector más estricto rechaza algo que UNI2-IM acepta, registra ambos comportamientos. No ajustes uno en
silencio para que coincida con el otro. Las diferencias intencionadas del kit respecto de
`PatReader.cpp` y `GameArchive.cpp` se enumeran en las páginas de formato y en
[project-architecture.md](../introduction/project-architecture.md).

## 5. Evidencia vs. interpretación

Algunos campos son visibles en los archivos pero no se entienden. Ejemplo: cada registro de entrada en
los índices del juego instalado tiene un primer campo de 32 bits que es cero y un segundo campo que a
menudo coincide con un tamaño de superficie DDS. Los registramos como **observaciones** y explícitamente
no les asignamos significado. Del mismo modo, el tercer dword de la cabecera y los dos dwords
desconocidos de los registros de carpeta se registran pero no se interpretan.

Cuando el significado de un campo se infiere solo del código fuente (por ejemplo, campos de sprite
leídos por `PatReader.cpp`), la *existencia y posición* del campo pueden ser CONFIRMED mientras su
*efecto en runtime* sigue siendo UNKNOWN o STRONGLY SUPPORTED.

## 6. Documentación vs. código fuente

El `MODDING_GUIDE.md` y la carpeta `wiki/` de UNI2-IM son útiles pero van por detrás del código.
Nuestra regla:

- Verifica toda afirmación accionable (versión de API, claves de manifiesto, funciones Lua, lista de
  módulos, carga de assets, flujo de actualización) contra la fuente.
- Cuando difieran, documenta el comportamiento de la fuente como CONFIRMED (source) y registra la
  discrepancia con ambos rangos de línea.
- No edites ni "arregles" los docs de UNI2-IM en este repositorio; informa las discrepancias upstream
  cuando corresponda.

## 7. Disciplina de seguridad y licenciamiento

- No se copia código GPL de UNI2-IM. El comportamiento se describe e implementa de forma independiente.
- No se hace commit de assets del juego. Las pruebas usan fixtures sintéticos; `docs check` rechaza
  archivos con extensiones de assets o binarios.
- Las herramientas de la comunidad no se ejecutan ni se incorporan al repositorio. Una pista es solo un
  puntero para verificación futura.
- Las funciones de extracción validan límites, sanean nombres, rechazan sobrescrituras sin una flag
  explícita y escriben solo en ubicaciones elegidas por el llamador. Véase
  [SECURITY.md](../../../SECURITY.es.md).
- El servidor MCP es un proceso stdio local sin listener de red ni autenticación; sus herramientas y
  recursos reutilizan las mismas comprobaciones y siguen siendo de solo lectura salvo por salidas de
  extracción explícitas. Las skills son instrucciones, no evidencia ni permisos; las afirmaciones siguen
  necesitando fuentes citadas.
- **Documentación localizada.** Cada página en inglés bajo `docs/` está reflejada en portugués de
  Brasil (`docs/pt-BR/`) y español (`docs/es/`), con documentos de política raíz localizados y copias de
  referencia de skills. `docs check` impone completitud y validez de enlaces, pero la página en inglés
  sigue siendo autoritativa si una traducción se retrasa o entra en conflicto.

## 8. Limitaciones de esta metodología

- **Sesgo de muestra.** Las comprobaciones con archivos reales hasta 0.3.0 cubren 3 archivos `.pat` y
  todo el conjunto de índices `d/` instalado de una build en una máquina. Otros escenarios, personajes,
  idiomas o versiones del juego pueden usar variantes no vistas aquí.
- **Fuente ≠ runtime.** Leer el código fuente de UNI2-IM confirma lo que el código pretende e
  implementa en C++; no prueba cómo se comporta el juego en runtime en Windows, ni que un mod concreto
  funcione. El comportamiento en runtime que no se ejecutó se etiqueta como confirmado en la fuente o
  UNKNOWN, según corresponda.
- **Aún sin censo automatizado de archivos `.pat`.** Existen 591 entradas `.pat` en el juego instalado;
  solo 3 se examinaron en profundidad. Un censo completo de solo lectura es un elemento del roadmap.
- **Plataforma.** El kit se prueba en Linux y con Python 3.13.5 de Windows bajo Wine 10 (E-008), leyendo
  la instalación Steam de Linux del juego para Windows. Windows nativo, macOS, runtime de UNI2-IM dentro
  del juego y ejecución de add-ons no se probaron. El manejo de rutas en UNI2-IM es específico de
  Windows; las reglas de ruta de nuestra herramienta se documentan por separado y no se afirma que
  coincidan exactamente con la semántica de Windows.

## 9. Reproducir una verificación

```bash
# 1. Scan the installation (read-only)
PYTHONPATH=src python3 -m uni2_mod_doc archive scan "/path/to/game/d"

# 2. Extract one PAT file to a temporary directory
PYTHONPATH=src python3 -m uni2_mod_doc archive extract-path \
  "/path/to/game/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat

# 3. Validate and inspect it
PYTHONPATH=src python3 -m uni2_mod_doc pat validate /tmp/uni2/sys_combo00.pat
PYTHONPATH=src python3 -m uni2_mod_doc pat inspect /tmp/uni2/sys_combo00.pat --json

# 4. Extract DDS payloads (game assets: keep outside the repository)
PYTHONPATH=src python3 -m uni2_mod_doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/dds
```

Los resultados esperados para la build de investigación están en [evidence-log.md](evidence-log.md).
