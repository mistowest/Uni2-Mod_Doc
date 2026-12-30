# Visión del proyecto

## El problema

El modding de UNDER NIGHT IN-BIRTH II Sys:Celes se apoya en una base de conocimiento estrecha. La
mayor parte de lo que existe es código en un único mod para Windows (UNI2-Improvement-Mod, GPL-3.0),
una guía breve que se ha alejado de ese código, o notas de la comunidad que no distinguen observación
de suposición. Un recién llegado no puede distinguir fácilmente:

- qué formatos de archivo se entienden realmente y con qué completitud;
- qué afirmaciones vienen del juego, de UNI2-IM o de la memoria de alguien sobre un juego anterior;
- qué puede hacer una herramienta hoy frente a lo que alguien espera que haga;
- si extraer una textura significa que puede editarse y volver a colocar.

El resultado es ingeniería inversa repetida, herramientas rotas y afirmaciones exageradas ("soporte
total de sprites", "conversor de escenarios") que se derrumban al contacto con los archivos reales.

## La visión

**Uni2-Mod_Doc** es una base de conocimiento técnico duradera y basada en evidencia para el modding
de UNI2, acompañada de pequeñas herramientas de solo lectura que imponen el mismo estándar de
evidencia en código.

Debe convertirse en el lugar donde un modder pueda responder, con citas:

1. ¿Cómo almacena el juego un recurso determinado? (Páginas de formato, etiquetas de confianza.)
2. ¿Cómo lo carga, sobrescribe o extiende realmente UNI2-IM? (Páginas de integración, citas de
   código fuente.)
3. ¿Qué verifica o extrae el kit hoy, y qué se niega deliberadamente a afirmar?
4. ¿Qué requeriría la reconstrucción y qué requisitos previos siguen faltando?
   ([Matriz de preparación](../reconstruction/readiness-matrix.md).)
5. ¿Cómo informo un nuevo hallazgo para que se convierta en conocimiento duradero?

## Principios

1. **Evidencia por encima de suposiciones.** Toda afirmación técnica tiene una etiqueta de confianza
   y una fuente. Si algo no se verificó, la página lo dice.
2. **Separación de fuentes.** El juego, el código fuente de UNI2-IM, la propia documentación de
   UNI2-IM, las herramientas de la comunidad y los experimentos de este proyecto son clases de
   evidencia distintas. La documentación de UNI2-IM se audita contra su código fuente, y las
   discrepancias se registran, no se suavizan.
3. **Extracción no es reconstrucción.** El soporte de lectura, la validación, la extracción, la
   escritura y la compatibilidad en runtime son capacidades separadas, registradas por separado.
4. **Solo lectura hasta que se demuestre lo contrario.** Las herramientas leen archivos del juego y
   escriben solo en rutas de salida elegidas por el llamador. No se distribuye ningún escritor ni
   parcheador hasta que se verifiquen el formato y el comportamiento de ida y vuelta.
5. **Nunca incluir assets del juego.** El repositorio contiene fixtures sintéticos, hashes,
   recuentos y documentación. Los assets extraídos quedan fuera del control de versiones.
6. **Sin andamiaje vacío.** Una herramienta, comando, entrada de registro, herramienta MCP o skill
   existe solo cuando detrás hay implementación probada. Los formatos desconocidos se documentan como
   desconocidos y no tienen parser falso.
7. **Higiene de licencias.** UNI2-IM es GPL-3.0 y se estudia como objetivo de runtime; este proyecto
   es una implementación MIT independiente. No se copia código GPL.
8. **Estado honesto.** El README, el roadmap, el changelog y el registro declaran lo que existe
   ahora, no lo que está planificado como si ya funcionara.

## Público

- **Modders** que necesitan saber qué archivos sobrescribir y cómo los resuelve UNI2-IM.
- **Autores de herramientas** que necesitan detalles verificados de formato y un registro que separe
  lo confirmado de lo desconocido.
- **Investigadores** que quieren un registro de evidencia reproducible y una lista clara de preguntas
  abiertas.
- **Autores de add-ons** que necesitan el comportamiento real de manifiesto, módulos, Lua y API
  nativa, en lugar de texto de guía desactualizado.
- **Mantenedores de UNI2-IM** que quieren discrepancias entre su documentación y su código fuente
  documentadas con números de línea.

## Alcance entregado (0.1.0–0.4.0)

Dentro del alcance y entregado:

- documentación verificada del índice de archivo de datos `d/`, del subconjunto estructural de
  `PAniDataFile` (`.pat`) leído por UNI2-IM, de su flujo RLE de atlas y de los payloads DDS que
  producen los atlas PAT;
- documentación verificada de los manifiestos de add-on de UNI2-IM, versión de la API nativa,
  módulos de funciones, registros de binding Lua, orden de capas de file-mod, diseño de asset-pack y
  mecánicas de distribución/actualización;
- herramientas de solo lectura para esos formatos, un registro legible por máquina, pruebas, CI y
  comprobaciones de repositorio;
- en 0.2.0, un servidor MCP stdio local (15 herramientas, recursos de docs/skills de solo lectura) y
  cuatro Agent Skills en `skills/` que envuelven solo las capacidades probadas y conservan los mismos
  límites de evidencia;
- en 0.3.0, espejos completos de la documentación en portugués de Brasil y español, documentos de
  política raíz localizados y traducciones de referencia de las skills, exigidos por `docs check`;
  verificación del kit, CLI, pruebas con el juego real y comprobaciones stdio del MCP con Python
  3.13.5 de Windows bajo Wine 10 (E-008);
- en 0.4.0, una pasada completa de verificación/documentación de solo lectura: las 591 entradas
  `.pat` analizadas con 0 problemas y extensiones del parser PAT para `PANA`, `PRAS` y tamaños de
  referencia `PPTE`/`PGTE` opcionales; encuestas agregadas de DDS sueltos, `.cg`, `.img`, `.ha6`,
  `.pal`/`BasePals`, audio, listas, modelos de escenario fbxex, agregados de replays y presencia
  de tokens en `uni2.exe`; comprobaciones cruzadas de código fuente; y configuración opcional de
  `UNI2_GAME_DIR` mediante `.env.example` compartida por CLI, ejemplo y MCP.

Fuera del alcance de estas versiones (y condicionado a más investigación):

- escribir, parchear, reempaquetar, codificar RLE, decodificar píxeles, convertir modelos o
  animaciones;
- semántica de runtime verificada o escritores para `.ha6`, `.pal`, `fbxex`, `.img`, archivos de
  replay, contenedores de audio o scripts (las encuestas estructurales de 0.4.0 no son parsers ni
  especificaciones);
- prompts MCP, sampling, elicitation, suscripciones de recursos, la extensión
  `io.modelcontextprotocol/skills` o cualquier servicio de red;
- runtime nativo de Windows, pruebas de ejecución de add-ons de UNI2-IM dentro del juego o
  afirmaciones de compatibilidad en runtime de cualquier tipo.

## Cómo se ve el éxito

- Un modder puede señalar una etiqueta de confianza y una línea de código fuente o una entrada del
  registro de evidencia para cada afirmación en la que se basa.
- Un autor de herramientas puede saber por el registro, sin leer código, qué formatos tienen soporte
  de lectura verificado y cuáles no.
- Cuando UNI2-IM cambia, el commit fijado y la lista de discrepancias convierten la reverificación en
  una tarea acotada.
- Nadie es inducido a creer que extracción equivale a reconstrucción.

Véase [project-architecture.md](project-architecture.md) para cómo están organizadas las piezas, y
[ROADMAP.md](../../../ROADMAP.es.md) para la secuencia de trabajo futuro.
