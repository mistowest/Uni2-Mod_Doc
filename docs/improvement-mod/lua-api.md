# Lua API (`uni2`)

UNI2-IM embeds Lua 5.4 for add-ons and exposes a global table named `uni2`. This page lists the
functions and subtables that are **actually registered** by the C++ binding files at commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM 1.1.4).

**Confidence:** CONFIRMED (source) for every name, table membership and source location listed
below. **UNKNOWN** for most argument/return contracts and runtime semantics: this project audited
the registration tables, not the implementation of each function. UNI2-IM's `MODDING_GUIDE.md`
documents a subset and disagrees with source in places (see
[D-02](../research/doc-source-discrepancies.md)).

## How the table is built

- `LuaHost::RegisterCoreBindings` (`src/Addons/LuaBindingsCore.cpp:1355-1493`) creates the global
  `uni2` table, registers the root functions and the subtables `config`, `fs`, `mem`, `game`,
  `steam`, `replay`, `http`, `draw`, then calls `RegisterOffsets` (`:1330-1350`), which adds an
  `offsets` table of game offsets.
- `LuaHost::RegisterMediaBindings` (`src/Addons/LuaBindingsMedia.cpp:730-813`) adds `music`,
  `image`, `ui`, and **extends** `fs` with `open_file` and `take_file`, plus `drop`, `codec`,
  `sound`.
- Additional binding files extend `ui` (`src/Addons/LuaBindingsUi.cpp:567-625`) and add `rml`
  (`src/Addons/LuaBindingsRml.cpp:255-283`), `ws` (`src/Addons/LuaBindingsSocket.cpp:48-61`),
  `missions` (`src/Addons/LuaBindingsMissions.cpp:167-182`) and `training`
  (`src/Addons/LuaBindingsTraining.cpp:355-374`).
- The entry script itself is resolved with `AddonPaths::ResolveContained`
  (`src/Addons/LuaHost.cpp:489-496`; `src/Addons/AddonPaths.cpp:69-129`), which rejects absolute
  paths, `..` segments and anything that escapes the add-on folder.

## Root functions (`uni2.*`)

Source: `src/Addons/LuaBindingsCore.cpp:1357-1372`.

| Function | Function | Function |
|---|---|---|
| `log` | `warn` | `error` |
| `time` | `clock` | `version` |
| `language` | `im_update` | `tr` |
| `toast` | `notify` | `on` |
| `setting` | | |

`MODDING_GUIDE.md:139-145` describes events for `uni2.on` as `frame`, `hud`, `game_started`,
`game_ended` and `shutdown` (documentation claim; the handler implementations were not audited
here).

## `uni2.config` (5 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1374-1381`.

`get_string`, `get_int`, `set_string`, `set_int`, `command_line`.

## `uni2.fs` (8 functions)

Core: `src/Addons/LuaBindingsCore.cpp:1383-1391` — `read`, `write`, `exists`, `mkdir`,
`addon_dir`, `mod_root`.

Media extension: `src/Addons/LuaBindingsMedia.cpp:776-780,809` — `open_file`, `take_file`.

## `uni2.mem` (11 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1393-1406`.

`rva`, `sig`, `read_i32`, `read_u32`, `read_u16`, `read_u8`, `write_i32`, `write_u16`,
`write_u8`, `read_rva_i32`, `write_rva_i32`.

> `MODDING_GUIDE.md:147` omits `write_u16` and `write_u8` (D-02). These functions read and write
> process memory; see the safety note below.

## `uni2.game` (22 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1408-1432`.

| Group | Functions |
|---|---|
| State | `scene`, `scene_frames`, `in_match`, `is_training`, `is_online`, `is_spectating`, `local_side` |
| Characters / moves | `character`, `character_name`, `moves` |
| Input / flow | `claim_pad`, `request_scene`, `enter_network`, `leave_training` |
| Rooms | `can_join_room`, `join_room`, `room_create_start`, `room_create_set_first_to`, `room_create_stop`, `room_create_step`, `room_create_stage`, `room_create_timed_out` |

## `uni2.steam` (10 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1434-1446`.

`is_ready`, `own_id`, `lobby`, `lobby_owner`, `lobby_limit`, `launch_command_line`,
`launch_query`, `set_rich_presence_note`, `auth_ticket`, `cancel_auth_ticket`.

## `uni2.replay` (12 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1448-1462`.

`folder`, `can_play`, `is_loading_patch`, `refresh`, `save_record`, `describe_header`,
`matchup_of`, `request_playback`, `is_compact`, `pack_compact`, `unpack_compact`,
`inspect_compact`.

`MODDING_GUIDE.md:139-224` does not list the compact replay functions (D-02). The replay file
layout itself is **UNKNOWN** here (see [open-questions.md](../research/open-questions.md) Q-09).

## `uni2.http` (3 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1464-1469`.

`request`, `json_decode`, `json_encode`.

## `uni2.draw` (3 functions)

Source: `src/Addons/LuaBindingsCore.cpp:1471-1476`.

`fill`, `frame`, `text`.

## `uni2.music` (14 functions)

Source: `src/Addons/LuaBindingsMedia.cpp:732-748`.

`is_ready`, `tracks`, `tags`, `user_tracks`, `soundpacks`, `apply_soundpack`, `play`, `stop`,
`now_playing`, `import`, `rescan`, `cover`, `set_cover`, `clear_cover`.

## `uni2.image` (5 functions)

Source: `src/Addons/LuaBindingsMedia.cpp:750-757`.

`load`, `size`, `failed`, `reload`, `release`.

## `uni2.ui` (60 functions)

`ui` is built in two passes.

**Media pass** (`src/Addons/LuaBindingsMedia.cpp:759-774,806-808`): `image`, `draw_image`,
`image_button`, `selectable`, `progress_bar`, `get_clipboard`, `begin_child`, `end_child`,
`push_id`, `pop_id`, `begin_group`, `end_group`, `input_text_multiline`.

**UI pass** (`src/Addons/LuaBindingsUi.cpp:567-625`), which adds:
`register_window`, `set_open`, `is_open`, `scaled`, `avail_width`, `reserve`, `dummy`,
`separator`, `same_line`, `text`, `text_wrapped`, `text_muted`, `text_warn`, `text_good`,
`button`, `small_button`, `checkbox`, `input_text`, `slider_int`, `collapsing_header`,
`set_next_item_width`, `begin_disabled`, `begin_tab_bar`, `end_tab_bar`, `begin_tab_item`,
`end_tab_item`, `end_disabled`, `is_item_hovered`, `set_tooltip`, `set_clipboard`, `set_modal`,
`is_key_down`, `begin_child_card`, `end_child_card`, `push_button_color`, `pop_style_color`,
`draw_rect_filled`, `draw_rect_filled_multi`, `draw_rect`, `draw_circle`, `draw_circle_filled`,
`draw_line`, `draw_text`, `draw_text_centered`, `calc_text_size`, `push_clip_rect`,
`pop_clip_rect`.

Many of these are absent from the guide's `ui` row (D-02).

## `uni2.drop` (1 function)

Source: `src/Addons/LuaBindingsMedia.cpp:782-785,810`: `accept`.

## `uni2.codec` (5 functions)

Source: `src/Addons/LuaBindingsMedia.cpp:787-794,811`: `base64_encode`, `base64_decode`,
`deflate`, `inflate`, `crc32`.

## `uni2.sound` (6 functions)

Source: `src/Addons/LuaBindingsMedia.cpp:796-804,812`: `play_file`, `play_archive`, `stop`,
`is_playing`, `game_volume`, `supported_formats`.

## `uni2.rml` (18 functions)

Source: `src/Addons/LuaBindingsRml.cpp:257-283`: `load`, `load_font`, `show`, `hide`,
`is_visible`, `set_interactive`, `close`, `reload`, `on`, `set_text`, `set_rml`, `set_attribute`,
`get_attribute`, `set_class`, `set_property`, `remove_property`, `get_value`, `set_value`.

## `uni2.ws` (3 functions)

Source: `src/Addons/LuaBindingsSocket.cpp:50-61`: `connect`, `send`, `close`.

## `uni2.missions` (5 functions)

Source: `src/Addons/LuaBindingsMissions.cpp:169-182`: `add`, `remove`, `clear`, `cleared`, `list`.

## `uni2.training` (9 functions)

Source: `src/Addons/LuaBindingsTraining.cpp:357-374`: `blocked`, `home_side`, `start`, `stop`,
`status`, `drain`, `drain_inputs`, `combo`, `player`.

## `uni2.offsets`

`RegisterOffsets` (`src/Addons/LuaBindingsCore.cpp:1330-1350`) populates an `offsets` subtable
with named game offsets used by the mod. The table is present in the registration code; the full
constant list is intentionally not reproduced here because offsets are version-specific and this
project has not verified them against the installed `uni2.exe`.

## What is not verified

- **Argument and return contracts.** The tables above are registration names. Types, optional
  arguments, return values, error behaviour and threading rules require reading each
  `Lua*` function body and, ideally, runtime tests on Windows.
- **Events.** The `uni2.on` event names listed in the guide are documentation claims here.
- **Offsets.** Named offsets exist; their values are tied to the supported game build and are not
  validated by this repository.
- **Lua 5.4 specifics.** The source comment/README describes embedded Lua 5.4; the exact sandbox,
  standard libraries exposed and instruction limits were not audited.

## Safety notes for add-on authors

- Lua add-ons run with the game's and user's privileges. There is no sandbox implied by this
  document.
- `uni2.mem` reads and writes process memory; `uni2.fs` reads/writes files; `uni2.http` performs
  network requests; `uni2.ws` opens WebSocket connections. Treat any add-on using these as
  untrusted code and review it before installing.
- Use `uni2.fs.addon_dir` / `uni2.fs.mod_root` rather than hard-coded absolute paths, and keep
  data inside the add-on folder or `UNI2-IM` state folders.
- UNI2-IM's loader and in-game updater warn about native DLLs and scripts but do not block them;
  see [distribution-and-updates.md](distribution-and-updates.md).

## Sources

- `src/Addons/LuaBindingsCore.cpp:1330-1493`
- `src/Addons/LuaBindingsMedia.cpp:730-813`
- `src/Addons/LuaBindingsUi.cpp:567-625`
- `src/Addons/LuaBindingsRml.cpp:255-283`
- `src/Addons/LuaBindingsSocket.cpp:48-61`
- `src/Addons/LuaBindingsMissions.cpp:167-182`
- `src/Addons/LuaBindingsTraining.cpp:355-374`
- `src/Addons/LuaHost.cpp:489-496`; `src/Addons/AddonPaths.cpp:69-129`
- `MODDING_GUIDE.md:139-224` (documentation claim)
