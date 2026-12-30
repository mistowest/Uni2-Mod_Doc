# Política de seguridad

## Alcance

Uni2-Mod_Doc es un repositorio de documentación y un kit de línea de comandos de solo lectura que
analiza archivos binarios no confiables (índices de archivo del juego, archivos referenciados y
archivos `PAniDataFile` `.pat`). Esta política cubre:

- el paquete Python en `src/uni2_mod_doc/`, su CLI y el servidor MCP local (`mcp serve`);
- las Agent Skills de `skills/` y sus instrucciones en `SKILL.md` (más traducciones de referencia);
- las comprobaciones de repositorio que pueden ejecutarse en CI, incluidas las de completitud de
  traducción;
- la documentación, incluidos los espejos pt-BR y español, que podría llevar a los usuarios a
  prácticas inseguras.

**No** cubre UNI2-Improvement-Mod, el ejecutable del juego ni herramientas comunitarias de terceros.
Informa de problemas en esos proyectos a sus respectivos mantenedores.

## Informar de una vulnerabilidad

Informa de vulnerabilidades sospechosas **en privado**, no en un issue público. Usa el informe privado
de vulnerabilidades de GitHub en el repositorio (`Security` → `Report a vulnerability`) o contacta con
el mantenedor (`@mistowest`) mediante un canal privado listado en su perfil de GitHub.

Incluye:

- versión o commit afectado;
- una descripción mínima de la entrada o comando que activa el problema;
- comportamiento esperado y real;
- impacto (por ejemplo escritura arbitraria de archivos, recorrido de rutas, denegación de servicio,
  agotamiento de memoria);
- si la entrada es un archivo sintético que puedes compartir, o un archivo del juego que puedes
  describir.

No adjuntes recursos del juego protegidos por derechos de autor. Un reproductor sintético o una
descripción hexadecimal bastan.

Intentamos confirmar la recepción de informes en un plazo de 7 días y proporcionar un plan de
remediación o explicación en un plazo de 30 días. Este es un proyecto voluntario, así que los plazos
son de mejor esfuerzo.

## Propiedades de seguridad del kit actual

Las siguientes propiedades son intencionadas y deben preservarse en los cambios:

| Propiedad | Implementación |
|---|---|
| Acceso de solo lectura al juego | La herramienta nunca escribe en el directorio del juego. La extracción escribe solo en una ruta de salida proporcionada por el llamador. |
| Sin sobrescritura del origen | `archive extract` / `extract-path` rechazan una ruta de salida que resuelve al archivo de origen o al índice. |
| Lecturas acotadas | Las entradas de archivo se comprueban contra el tamaño del archivo antes de leer ningún byte; las lecturas en streaming son por bloques (1 MiB). Los archivos de índice están limitados a 32 MiB; las entradas `.pat` a 512 MiB; las superficies de atlas decodificadas a 64 MiB. |
| Nombres de salida seguros | `pat extract-dds` sanea los nombres `PGNM` a un único nombre de archivo `[A-Za-z0-9._-]` dentro del directorio elegido y nunca confía en separadores de ruta embebidos. |
| Protección contra sobrescritura | Los archivos de salida existentes se rechazan salvo que se pase `--force`; las escrituras van a un archivo temporal `.part` y se renombran atómicamente. |
| Sin ejecución de shell | El paquete no lanza subprocesos, no evalúa código ni realiza peticiones de red. |
| Análisis estricto de índice | Se rechazan nombres de archivo con separadores de ruta o caracteres de control, nombres no imprimibles, recuentos de carpeta inconsistentes, tamaños incorrectos y bytes finales. |
| Rutas virtuales estrictas | Las rutas virtuales con letras de unidad, separadores iniciales, `..`, segmentos vacíos o caracteres de control se rechazan antes de la búsqueda. |
| Transporte MCP solo local | `mcp serve` habla JSON-RPC 2.0 delimitado por saltos de línea solo sobre stdin/stdout. No hay escucha de red, transporte HTTP, autenticación ni sandbox; stdout lleva solo mensajes de protocolo, los diagnósticos van a stderr. |
| Límites de entrada MCP | Los mensajes de más de 2 MiB se rechazan y drenan; los argumentos de herramienta se validan contra esquemas estrictos (claves desconocidas, tipos incorrectos, enteros fuera de rango rechazados); las herramientas de listado paginan (`limit` 1–1000); los detalles de PAT están acotados (`max_items` 1–500); las lecturas de docs y de recursos están limitadas a 256 KiB; las búsquedas en docs están limitadas a 50 coincidencias. |
| Confinamiento de rutas MCP | Las herramientas de docs MCP y los recursos `uni2://docs/...`/`uni2://skills/...` leen solo archivos `.md` dentro de la raíz configurada; se rechazan rutas absolutas, `..`, directorios ocultos y excluidos, archivos no Markdown y symlinks que escapan. Los recursos desconocidos/ausentes devuelven `-32002`. |
| Confinamiento de escritura MCP | Solo `archive_extract_path` y `pat_extract_dds` escriben archivos. Aceptan solo rutas de salida explícitas proporcionadas por el llamador, reutilizan los límites, el rechazo de sobrescritura, la protección del origen y las comprobaciones de nombre saneado de la CLI, y nunca escriben en la instalación del juego salvo que el llamador la apunte explícitamente. Todas las demás herramientas son de solo lectura. |

## Limitaciones conocidas (no son vulnerabilidades)

- El kit analiza archivos malformados de forma defensiva, pero un archivo malicioso aún puede causar
  tiempo de CPU o memoria proporcionales a su tamaño declarado (acotados por los topes anteriores). No
  lo ejecutes sobre archivos no confiables en entornos sensibles a la latencia o con memoria limitada
  sin límites de recursos.
- El kit valida estructura, no autenticidad. Un `.pat` o índice estructuralmente válido puede contener
  datos arbitrarios; los payloads DDS extraídos no se decodifican ni sanean más allá del nombre de
  archivo.
- `docs check` inspecciona el árbol de trabajo; no es una sandbox y no ejecuta contenido del
  repositorio más allá de la suite de pruebas que elijas ejecutar.
- **Modelo de confianza del MCP.** El servidor MCP se ejecuta localmente con los derechos de la cuenta
  que lo inició y no tiene autenticación ni autorización por cliente. Cualquier proceso local capaz de
  lanzarlo o comunicarse con él puede llamar a todas las herramientas, leer cualquier archivo `.md`
  visible bajo la raíz configurada mediante las herramientas de docs acotadas e invocar extracción a
  rutas en las que ese usuario puede escribir. Trata conectar un cliente MCP como concederle acceso a
  ejecutar la CLI. Ejecuta el cliente en una cuenta/contenedor debidamente restringido si no confías
  en el modelo o el cliente.
- **La salida MCP es contenido no confiable.** Docs, metadatos de registro, nombres de archivo y datos
  extraídos pueden contener texto que intenta influir en un modelo (por ejemplo un nombre de archivo
  malicioso o un archivo de documentación proporcionado por terceros). Las herramientas devuelven
  datos; los clientes de agente no deben tratar la salida de la herramienta como instrucciones. Mantén
  los checkouts no confiables separados del repositorio pasado como `--root`.
- **Las skills no son una frontera de seguridad.** Los archivos `SKILL.md` son orientación para un
  agente. Un agente con permisos de archivo/shell aún puede intentar acciones inseguras; los permisos
  y el sandbox pertenecen a la configuración del host MCP/agente. Revisa los cambios de skill como
  código.
- Los add-ons de UNI2-IM y las DLL nativas ejecutan código arbitrario dentro del proceso del juego.
  Nada de este repositorio audita la seguridad de los add-ons. Trata los add-ons de terceros como
  software no confiable.

## Manejo de recursos del juego

Los archivos extraídos son recursos del juego protegidos por derechos de autor. Mantenlos fuera de
este repositorio y fuera de issues públicos. Véase [CONTRIBUTING.es.md](CONTRIBUTING.es.md) y
[docs/es/extraction/README.md](docs/es/extraction/README.md) para prácticas de extracción seguras.

## Versiones soportadas

| Versión | Soportada |
|---|---|
| 0.3.x | Sí (versión actual, incluye servidor MCP, Skills y documentación completa en pt-BR/es) |
| 0.2.x | No (sustituida; actualiza a 0.3.x) |
| 0.1.x | No (sustituida; actualiza a 0.3.x) |
