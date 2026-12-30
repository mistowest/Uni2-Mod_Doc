# Uni2-Mod_Doc

Base de conocimiento técnico basada en evidencia y herramientas de investigación de **solo lectura**
para el modding de **UNDER NIGHT IN-BIRTH II Sys:Celes** (UNI2), construida a partir del
comportamiento real de [UNI2-Improvement-Mod](https://github.com/Zanaylo/UNI2-Improvement-Mod) (UNI2-IM).

**Idiomas:** [English](README.md) · [Português (Brasil)](README.pt-BR.md) · Español

> **Estado: versión fundacional 0.1.0 (fases 1–6).** Este repositorio documenta y valida lo que se
> verificó directamente contra el juego instalado y el código fuente de UNI2-IM, y ofrece
> herramientas de solo lectura para los formatos realmente verificados. Todavía **no** hay escritor,
> parcheador, repaquetador, conversor de modelos, compilador de animación, servidor MCP ni
> distribución de recursos del juego. Véase [ROADMAP.md](ROADMAP.md) y
> [docs/research/research-status.md](docs/research/research-status.md).

## Qué es este proyecto

- Una **base de documentación primero**, donde cada afirmación técnica lleva una etiqueta de
  confianza explícita y una fuente rastreable (ruta y línea del código, o experimento registrado).
- Un **kit de Python de solo lectura** (`uni2-mod-doc`, solo biblioteca estándar) que valida los
  índices de `d/`, lista y extrae entradas individuales, inspecciona estructuralmente archivos
  `PAniDataFile` (`.pat`), decodifica sus flujos RLE de atlas, extrae los DDS y comprueba el
  registro de formatos y la documentación del repositorio.
- Un **registro de formatos de recursos** (`schemas/resource-formats/`) que separa lo confirmado de
  lo que solo se sabe que existe.

## Qué no es todavía

- **No** es un mod loader ni sustituye a UNI2-IM. UNI2-IM es el objetivo de integración en runtime y
  tiene licencia GPL-3.0; este repositorio es un proyecto MIT independiente sin código de UNI2-IM.
- **No** afirma que extraer implique reconstruir. Extraer un DDS de un `.pat` o un archivo de un
  índice de `d/` no dice nada sobre si el juego aceptará una versión modificada en runtime.
- **No** distribuye recursos del juego, contenido extraído, texturas, audio ni modelos convertidos.
  Toda salida de verificación queda fuera del control de versiones.
- **No** documenta formatos no verificados. `.ha6`, `.pal` y el contenedor de modelos de escenario
  `fbxex` figuran como `unknown`; véase [docs/formats/README.md](docs/formats/README.md).

## Verificado en resumen

| Área | Hallazgo | Confianza |
|---|---|---|
| Índices de `d/` | Cabecera de 64 bytes + carpetas de 128 + entradas de 80 o 64 bytes; ecuación exacta de tamaño; juego instalado: 27 índices, 1126 carpetas, 20188 entradas, todas de 80 bytes | CONFIRMED |
| `PAniDataFile` (`.pat`) | Contenedor de etiquetas con patrones `P_ST`/`PANA`, partes `PPST` y atlas `PGST`/`PGT2`; lectura estructural equivalente a `PatReader.cpp` | CONFIRMED (subconjunto estructural) |
| RLE de atlas | Byte distinto de cero = literal; `0x00 valor cuenta` = repetición; cuatro atlas RLE reales se decodificaron al tamaño declarado exacto | CONFIRMED |
| Carga DDS de atlas | Cabecera `DDS ` de 128 bytes + superficie; se observaron ARGB (formato 21) y DXT5 | CONFIRMED |
| API nativa de add-ons | `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit` / `UNI2_AddonShutdown`; `MODDING_GUIDE.md` aún dice v2 | CONFIRMED (fuente) |
| Módulos de UNI2-IM | 14 entradas en `FeatureCatalog.cpp` | CONFIRMED (fuente) |
| API Lua de UNI2-IM | Tabla global `uni2` con funciones raíz y subtablas; `MODDING_GUIDE.md` omite o describe mal algunas | CONFIRMED (fuente) |
| Manifiestos | Claves y reglas de `addon.ini` (`[Addon]`) y `mod.ini` (`[mod]`) | CONFIRMED (fuente) |
| `.ha6`, `.pal`, `fbxex` | Existen en el juego; su estructura interna no está verificada aquí | UNKNOWN |

Evidencia detallada en [docs/research/evidence-log.md](docs/research/evidence-log.md), con el
código de UNI2-IM en el commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (versión 1.1.4).

## Inicio rápido

Requisitos: Python 3.11 o superior. Sin dependencias externas.

```bash
PYTHONPATH=src python3 -m uni2_mod_doc --version
# o bien
python3 -m pip install -e .
uni2-mod-doc --version
```

### Inspeccionar una instalación (solo lectura)

```bash
uni2-mod-doc archive scan "/ruta/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive info  "/ruta/d/<archivo-de-indice>" --entries
uni2-mod-doc archive extract "/ruta/d/<archivo-de-indice>" "grpdat\\System" sys_combo00.pat /tmp/uni2/sys_combo00.pat
uni2-mod-doc archive extract-path "/ruta/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat
```

La extracción se hace en streaming, escribe en un archivo temporal `.part`, se niega a sobrescribir
sin `--force`, nunca escribe dentro de `d/` y valida los límites antes de leer.

### Inspeccionar un `.pat` y extraer sus DDS

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

> Los `.dds` extraídos son recursos del juego. Manténgalos fuera de este repositorio.

### Validar el repositorio

```bash
uni2-mod-doc registry validate --root .
uni2-mod-doc docs check --root .
```

## Documentación

Empiece en [docs/README.md](docs/README.md). Los documentos técnicos están en inglés.

- **Introducción:** [visión](docs/introduction/project-vision.md) ·
  [arquitectura](docs/introduction/project-architecture.md)
- **Investigación:** [metodología](docs/research/research-methodology.md) ·
  [estado](docs/research/research-status.md) · [fuentes](docs/research/sources.md) ·
  [registro de evidencia](docs/research/evidence-log.md) ·
  [discrepancias doc × fuente](docs/research/doc-source-discrepancies.md) ·
  [preguntas abiertas](docs/research/open-questions.md)
- **UNI2-IM:** [visión general](docs/improvement-mod/overview.md) ·
  [file mods](docs/improvement-mod/file-mods.md) · [add-ons](docs/improvement-mod/addons.md) ·
  [API Lua](docs/improvement-mod/lua-api.md) · [API nativa](docs/improvement-mod/native-api.md) ·
  [módulos](docs/improvement-mod/modules.md) · [paquetes de recursos](docs/improvement-mod/asset-packs.md) ·
  [distribución y actualizaciones](docs/improvement-mod/distribution-and-updates.md)
- **Formatos:** [índice](docs/formats/README.md) ·
  [índice de archivo](docs/formats/data-archive-index.md) ·
  [PAniDataFile](docs/formats/panidatafile-pat.md) · [DDS](docs/formats/dds.md) ·
  [`.ha6`](docs/formats/ha6.md) · [`.pal`](docs/formats/pal.md) ·
  [modelo de escenario](docs/formats/fbxex-stage-model.md)
- **Estructura y extracción:** [estructura del juego](docs/game-structure/README.md) ·
  [extracción](docs/extraction/README.md)
- **Dominios:** [sprites](docs/sprites/README.md) · [paletas](docs/palettes/README.md) ·
  [animación](docs/animation/README.md) · [audio](docs/audio/README.md) ·
  [personajes](docs/characters/README.md) · [escenarios](docs/stages/README.md)
- **Reconstrucción:** [visión general](docs/reconstruction/README.md) ·
  [matriz de preparación](docs/reconstruction/readiness-matrix.md)
- **Ecosistema:** [desarrollo de add-ons](docs/addon-development/README.md) ·
  [solución de problemas](docs/troubleshooting/README.md) · [glosario](docs/glossary/README.md)

## Evidencia, seguridad y licencia

Etiquetas: **CONFIRMED**, **STRONGLY SUPPORTED**, **EXPERIMENTAL**, **UNKNOWN**, **UNSUPPORTED**
(definidas en [docs/research/research-methodology.md](docs/research/research-methodology.md)).
Las fuentes se separan en juego, UNI2-IM, comunidad y experimentos propios.

- **Solo lectura por defecto**; los recursos del juego nunca se modifican.
- **Sin recursos del juego en el repositorio**; las pruebas usan fixtures sintéticos.
- **Licencia [MIT](LICENSE)** para este repositorio. UNI2-IM es GPL-3.0 y solo se referencia.
- **Seguridad:** [SECURITY.md](SECURITY.md) · **Contribución:** [CONTRIBUTING.md](CONTRIBUTING.md).
