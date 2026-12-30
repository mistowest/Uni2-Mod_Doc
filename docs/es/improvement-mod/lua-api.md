# API Lua (`uni2`)

UNI2-IM embebe Lua 5.4 para add-ons y expone una tabla global llamada `uni2`. Esta página enumera las
funciones y subtablas que **realmente se registran** en los archivos de binding C++ en el commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM 1.1.4).

**Confianza:** CONFIRMED (source) para cada nombre, pertenencia a tabla y ubicación en la fuente
enumerados abajo. **UNKNOWN** para la mayoría de contratos de argumento/retorno y semánticas en
runtime: este proyecto auditó las tablas de registro, no la implementación de cada función. El
`MODDING_GUIDE.md` de UNI2-IM documenta un subconjunto y discrepa de la fuente en algunos puntos (véase
[D-02](../research/doc-source-discrepancies.md)).

## Cómo se construye la tabla

- `LuaHost::RegisterCoreBindings` (`src/Addons/LuaBindingsCore.cpp:1355-1493`) crea la tabla global
  `uni2`, registra las funciones raíz y las subtablas `config`, `fs`, `mem`, `game`, `steam`, `replay`,
  `http`, `draw`, luego llama a `RegisterOffsets` (`:1330-1350`), que añade una tabla `offsets` de
  desplazamientos del juego.
- `LuaHost::RegisterMediaBindings` (`src/Addons/LuaBindingsMedia.cpp:730-813`) añade `music`, `image`,
  `ui`, y **extiende** `fs` con `open_file` y `take_file`, más `drop`, `codec`, `sound`.
- Archivos de binding adicionales extienden `ui` (`src/Addons/LuaBindingsUi.cpp:567-625`) y añaden
  `rml` (`src/Addons/LuaBindingsRml.cpp:255-283`), `ws` (`src/Addons/LuaBindingsSocket.cpp:48-61`),
  `missions` (`src/Addons/LuaBindingsMissions.cpp:167-182`) y `training`
  (`src/Addons/LuaBindingsTraining.cpp:355-374`).
- El propio script de entrada se resuelve con `AddonPaths::ResolveContained`
  (`src/Addons/LuaHost.cpp:489-496`; `src/Addons/AddonPaths.cpp:69-129`), que rechaza rutas absolutas,
  segmentos `..` y cualquier cosa que escape de la carpeta del add-on.

## Funciones raíz (`uni2.*`)

Fuente: `src/Addons/LuaBindingsCore.cpp:1357-1372`.

| Función | Función | Función |
|---|---|---|
| `log` | `warn` | `error` |
| `time` | `clock` | `version` |
| `language` | `im_update` | `tr` |
| `toast` | `notify` | `on` |
| `setting` | | |

`MODDING_GUIDE.md:139-145` describe eventos para `uni2.on` como `frame`, `hud`, `game_started`,
`game_ended` y `shutdown` (afirmación documental; las implementaciones de los handlers no se auditaron
aquí).

## `uni2.config` (5 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1374-1381`.

`get_string`, `get_int`, `set_string`, `set_int`, `command_line`.

## `uni2.fs` (8 funciones)

Núcleo: `src/Addons/LuaBindingsCore.cpp:1383-1391` — `read`, `write`, `exists`, `mkdir`,
`addon_dir`, `mod_root`.

Extensión de medios: `src/Addons/LuaBindingsMedia.cpp:776-780,809` — `open_file`, `take_file`.

## `uni2.mem` (11 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1393-1406`.

`rva`, `sig`, `read_i32`, `read_u32`, `read_u16`, `read_u8`, `write_i32`, `write_u16`,
`write_u8`, `read_rva_i32`, `write_rva_i32`.

> `MODDING_GUIDE.md:147` omite `write_u16` y `write_u8` (D-02). Esas funciones leen y escriben memoria
> del proceso; véase la nota de seguridad siguiente.

## `uni2.game` (22 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1408-1432`.

| Grupo | Funciones |
|---|---|
| Estado | `scene`, `scene_frames`, `in_match`, `is_training`, `is_online`, `is_spectating`, `local_side` |
| Personajes / movimientos | `character`, `character_name`, `moves` |
| Entrada / flujo | `claim_pad`, `request_scene`, `enter_network`, `leave_training` |
| Salas | `can_join_room`, `join_room`, `room_create_start`, `room_create_set_first_to`, `room_create_stop`, `room_create_step`, `room_create_stage`, `room_create_timed_out` |

## `uni2.steam` (10 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1434-1446`.

`is_ready`, `own_id`, `lobby`, `lobby_owner`, `lobby_limit`, `launch_command_line`,
`launch_query`, `set_rich_presence_note`, `auth_ticket`, `cancel_auth_ticket`.

## `uni2.replay` (12 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1448-1462`.

`folder`, `can_play`, `is_loading_patch`, `refresh`, `save_record`, `describe_header`,
`matchup_of`, `request_playback`, `is_compact`, `pack_compact`, `unpack_compact`,
`inspect_compact`.

`MODDING_GUIDE.md:139-224` no enumera las funciones de replay compacto (D-02). El diseño del archivo
de replay en sí es **UNKNOWN** aquí (véase [open-questions.md](../research/open-questions.md) Q-09).

## `uni2.http` (3 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1464-1469`.

`request`, `json_decode`, `json_encode`.

## `uni2.draw` (3 funciones)

Fuente: `src/Addons/LuaBindingsCore.cpp:1471-1476`.

`fill`, `frame`, `text`.

## `uni2.music` (14 funciones)

Fuente: `src/Addons/LuaBindingsMedia.cpp:732-748`.

`is_ready`, `tracks`, `tags`, `user_tracks`, `soundpacks`, `apply_soundpack`, `play`, `stop`,
`now_playing`, `import`, `rescan`, `cover`, `set_cover`, `clear_cover`.

## `uni2.image` (5 funciones)

Fuente: `src/Addons/LuaBindingsMedia.cpp:750-757`.

`load`, `size`, `failed`, `reload`, `release`.

## `uni2.ui` (60 funciones)

`ui` se construye en dos pasadas.

**Pasada de medios** (`src/Addons/LuaBindingsMedia.cpp:759-774,806-808`): `image`, `draw_image`,
`image_button`, `selectable`, `progress_bar`, `get_clipboard`, `begin_child`, `end_child`,
`push_id`, `pop_id`, `begin_group`, `end_group`, `input_text_multiline`.

**Pasada de UI** (`src/Addons/LuaBindingsUi.cpp:567-625`), que añade:
`register_window`, `set_open`, `is_open`, `scaled`, `avail_width`, `reserve`, `dummy`,
`separator`, `same_line`, `text`, `text_wrapped`, `text_muted`, `text_warn`, `text_good`,
`button`, `small_button`, `checkbox`, `input_text`, `slider_int`, `collapsing_header`,
`set_next_item_width`, `begin_disabled`, `begin_tab_bar`, `end_tab_bar`, `begin_tab_item`,
`end_tab_item`, `end_disabled`, `is_item_hovered`, `set_tooltip`, `set_clipboard`, `set_modal`,
`is_key_down`, `begin_child_card`, `end_child_card`, `push_button_color`, `pop_style_color`,
`draw_rect_filled`, `draw_rect_filled_multi`, `draw_rect`, `draw_circle`, `draw_circle_filled`,
`draw_line`, `draw_text`, `draw_text_centered`, `calc_text_size`, `push_clip_rect`,
`pop_clip_rect`.

Muchas de ellas faltan en la fila `ui` de la guía (D-02).

## `uni2.drop` (1 función)

Fuente: `src/Addons/LuaBindingsMedia.cpp:782-785,810`: `accept`.

## `uni2.codec` (5 funciones)

Fuente: `src/Addons/LuaBindingsMedia.cpp:787-794,811`: `base64_encode`, `base64_decode`,
`deflate`, `inflate`, `crc32`.

## `uni2.sound` (6 funciones)

Fuente: `src/Addons/LuaBindingsMedia.cpp:796-804,812`: `play_file`, `play_archive`, `stop`,
`is_playing`, `game_volume`, `supported_formats`.

## `uni2.rml` (18 funciones)

Fuente: `src/Addons/LuaBindingsRml.cpp:257-283`: `load`, `load_font`, `show`, `hide`,
`is_visible`, `set_interactive`, `close`, `reload`, `on`, `set_text`, `set_rml`, `set_attribute`,
`get_attribute`, `set_class`, `set_property`, `remove_property`, `get_value`, `set_value`.

## `uni2.ws` (3 funciones)

Fuente: `src/Addons/LuaBindingsSocket.cpp:50-61`: `connect`, `send`, `close`.

## `uni2.missions` (5 funciones)

Fuente: `src/Addons/LuaBindingsMissions.cpp:169-182`: `add`, `remove`, `clear`, `cleared`, `list`.

## `uni2.training` (9 funciones)

Fuente: `src/Addons/LuaBindingsTraining.cpp:357-374`: `blocked`, `home_side`, `start`, `stop`,
`status`, `drain`, `drain_inputs`, `combo`, `player`.

## `uni2.offsets`

`RegisterOffsets` (`src/Addons/LuaBindingsCore.cpp:1330-1350`) llena una subtabla `offsets` con
desplazamientos con nombre del juego usados por el mod. La tabla está presente en el código de registro;
la lista completa de constantes no se reproduce aquí intencionadamente porque los desplazamientos son
específicos de versión y este proyecto no los verificó contra el `uni2.exe` instalado.

## Qué no está verificado

- **Contratos de argumento y retorno.** Las tablas anteriores son nombres de registro. Tipos, argumentos
  opcionales, valores de retorno, comportamiento de error y reglas de threading requieren leer el cuerpo
  de cada función `Lua*` y, idealmente, pruebas en runtime en Windows.
- **Eventos.** Los nombres de evento de `uni2.on` enumerados en la guía son afirmaciones documentales
  aquí.
- **Desplazamientos.** Existen desplazamientos con nombre; sus valores están ligados a la build soportada
  del juego y este repositorio no los valida.
- **Detalles de Lua 5.4.** El comentario/README de la fuente describe Lua 5.4 embebido; la sandbox
  exacta, las bibliotecas estándar expuestas y los límites de instrucciones no se auditaron.

## Notas de seguridad para autores de add-ons

- Los add-ons Lua se ejecutan con los privilegios del juego y del usuario. Este documento no implica
  ninguna sandbox.
- `uni2.mem` lee y escribe memoria del proceso; `uni2.fs` lee/escribe archivos; `uni2.http` realiza
  peticiones de red; `uni2.ws` abre conexiones WebSocket. Trata cualquier add-on que los use como código
  no confiable y revísalo antes de instalar.
- Usa `uni2.fs.addon_dir` / `uni2.fs.mod_root` en lugar de rutas absolutas fijas, y mantén los datos
  dentro de la carpeta del add-on o de las carpetas de estado `UNI2-IM`.
- El loader y el actualizador en el juego de UNI2-IM advierten sobre DLL nativas y scripts, pero no los
  bloquean; véase [distribution-and-updates.md](distribution-and-updates.md).

## Fuentes

- `src/Addons/LuaBindingsCore.cpp:1330-1493`
- `src/Addons/LuaBindingsMedia.cpp:730-813`
- `src/Addons/LuaBindingsUi.cpp:567-625`
- `src/Addons/LuaBindingsRml.cpp:255-283`
- `src/Addons/LuaBindingsSocket.cpp:48-61`
- `src/Addons/LuaBindingsMissions.cpp:167-182`
- `src/Addons/LuaBindingsTraining.cpp:355-374`
- `src/Addons/LuaHost.cpp:489-496`; `src/Addons/AddonPaths.cpp:69-129`
- `MODDING_GUIDE.md:139-224` (afirmación documental)
