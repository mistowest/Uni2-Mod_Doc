# API Lua (`uni2`)

O UNI2-IM embute Lua 5.4 para add-ons e expõe uma tabela global chamada `uni2`. Esta página lista as
funções e subtabelas que são **realmente registradas** pelos arquivos de binding C++ no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM 1.1.4).

**Confiança:** CONFIRMED (source) para cada nome, pertencimento a tabela e localização na fonte listados
abaixo. **UNKNOWN** para a maioria dos contratos de argumento/retorno e semânticas em runtime: este
projeto auditou as tabelas de registro, não a implementação de cada função. O `MODDING_GUIDE.md` do
UNI2-IM documenta um subconjunto e diverge da fonte em alguns pontos (veja
[D-02](../research/doc-source-discrepancies.md)).

## Como a tabela é construída

- `LuaHost::RegisterCoreBindings` (`src/Addons/LuaBindingsCore.cpp:1355-1493`) cria a tabela global
  `uni2`, registra as funções raiz e as subtabelas `config`, `fs`, `mem`, `game`, `steam`, `replay`,
  `http`, `draw`, depois chama `RegisterOffsets` (`:1330-1350`), que adiciona uma tabela `offsets` de
  deslocamentos do jogo.
- `LuaHost::RegisterMediaBindings` (`src/Addons/LuaBindingsMedia.cpp:730-813`) adiciona `music`,
  `image`, `ui`, e **estende** `fs` com `open_file` e `take_file`, mais `drop`, `codec`, `sound`.
- Arquivos de binding adicionais estendem `ui` (`src/Addons/LuaBindingsUi.cpp:567-625`) e adicionam
  `rml` (`src/Addons/LuaBindingsRml.cpp:255-283`), `ws` (`src/Addons/LuaBindingsSocket.cpp:48-61`),
  `missions` (`src/Addons/LuaBindingsMissions.cpp:167-182`) e `training`
  (`src/Addons/LuaBindingsTraining.cpp:355-374`).
- O próprio script de entrada é resolvido com `AddonPaths::ResolveContained`
  (`src/Addons/LuaHost.cpp:489-496`; `src/Addons/AddonPaths.cpp:69-129`), que rejeita caminhos
  absolutos, segmentos `..` e qualquer coisa que escape da pasta do add-on.

## Funções raiz (`uni2.*`)

Fonte: `src/Addons/LuaBindingsCore.cpp:1357-1372`.

| Função | Função | Função |
|---|---|---|
| `log` | `warn` | `error` |
| `time` | `clock` | `version` |
| `language` | `im_update` | `tr` |
| `toast` | `notify` | `on` |
| `setting` | | |

`MODDING_GUIDE.md:139-145` descreve eventos para `uni2.on` como `frame`, `hud`, `game_started`,
`game_ended` e `shutdown` (afirmação documental; as implementações dos handlers não foram auditadas
aqui).

## `uni2.config` (5 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1374-1381`.

`get_string`, `get_int`, `set_string`, `set_int`, `command_line`.

## `uni2.fs` (8 funções)

Núcleo: `src/Addons/LuaBindingsCore.cpp:1383-1391` — `read`, `write`, `exists`, `mkdir`,
`addon_dir`, `mod_root`.

Extensão de mídia: `src/Addons/LuaBindingsMedia.cpp:776-780,809` — `open_file`, `take_file`.

## `uni2.mem` (11 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1393-1406`.

`rva`, `sig`, `read_i32`, `read_u32`, `read_u16`, `read_u8`, `write_i32`, `write_u16`,
`write_u8`, `read_rva_i32`, `write_rva_i32`.

> `MODDING_GUIDE.md:147` omite `write_u16` e `write_u8` (D-02). Essas funções leem e gravam memória
> do processo; veja a nota de segurança abaixo.

## `uni2.game` (22 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1408-1432`.

| Grupo | Funções |
|---|---|
| Estado | `scene`, `scene_frames`, `in_match`, `is_training`, `is_online`, `is_spectating`, `local_side` |
| Personagens / golpes | `character`, `character_name`, `moves` |
| Entrada / fluxo | `claim_pad`, `request_scene`, `enter_network`, `leave_training` |
| Salas | `can_join_room`, `join_room`, `room_create_start`, `room_create_set_first_to`, `room_create_stop`, `room_create_step`, `room_create_stage`, `room_create_timed_out` |

## `uni2.steam` (10 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1434-1446`.

`is_ready`, `own_id`, `lobby`, `lobby_owner`, `lobby_limit`, `launch_command_line`,
`launch_query`, `set_rich_presence_note`, `auth_ticket`, `cancel_auth_ticket`.

## `uni2.replay` (12 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1448-1462`.

`folder`, `can_play`, `is_loading_patch`, `refresh`, `save_record`, `describe_header`,
`matchup_of`, `request_playback`, `is_compact`, `pack_compact`, `unpack_compact`,
`inspect_compact`.

`MODDING_GUIDE.md:139-224` não lista as funções de replay compacto (D-02). O layout do arquivo de
replay em si é **UNKNOWN** aqui (veja [open-questions.md](../research/open-questions.md) Q-09).

## `uni2.http` (3 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1464-1469`.

`request`, `json_decode`, `json_encode`.

## `uni2.draw` (3 funções)

Fonte: `src/Addons/LuaBindingsCore.cpp:1471-1476`.

`fill`, `frame`, `text`.

## `uni2.music` (14 funções)

Fonte: `src/Addons/LuaBindingsMedia.cpp:732-748`.

`is_ready`, `tracks`, `tags`, `user_tracks`, `soundpacks`, `apply_soundpack`, `play`, `stop`,
`now_playing`, `import`, `rescan`, `cover`, `set_cover`, `clear_cover`.

## `uni2.image` (5 funções)

Fonte: `src/Addons/LuaBindingsMedia.cpp:750-757`.

`load`, `size`, `failed`, `reload`, `release`.

## `uni2.ui` (60 funções)

`ui` é construída em duas passagens.

**Passagem de mídia** (`src/Addons/LuaBindingsMedia.cpp:759-774,806-808`): `image`, `draw_image`,
`image_button`, `selectable`, `progress_bar`, `get_clipboard`, `begin_child`, `end_child`,
`push_id`, `pop_id`, `begin_group`, `end_group`, `input_text_multiline`.

**Passagem de UI** (`src/Addons/LuaBindingsUi.cpp:567-625`), que adiciona:
`register_window`, `set_open`, `is_open`, `scaled`, `avail_width`, `reserve`, `dummy`,
`separator`, `same_line`, `text`, `text_wrapped`, `text_muted`, `text_warn`, `text_good`,
`button`, `small_button`, `checkbox`, `input_text`, `slider_int`, `collapsing_header`,
`set_next_item_width`, `begin_disabled`, `begin_tab_bar`, `end_tab_bar`, `begin_tab_item`,
`end_tab_item`, `end_disabled`, `is_item_hovered`, `set_tooltip`, `set_clipboard`, `set_modal`,
`is_key_down`, `begin_child_card`, `end_child_card`, `push_button_color`, `pop_style_color`,
`draw_rect_filled`, `draw_rect_filled_multi`, `draw_rect`, `draw_circle`, `draw_circle_filled`,
`draw_line`, `draw_text`, `draw_text_centered`, `calc_text_size`, `push_clip_rect`,
`pop_clip_rect`.

Muitas delas estão ausentes da linha `ui` do guia (D-02).

## `uni2.drop` (1 função)

Fonte: `src/Addons/LuaBindingsMedia.cpp:782-785,810`: `accept`.

## `uni2.codec` (5 funções)

Fonte: `src/Addons/LuaBindingsMedia.cpp:787-794,811`: `base64_encode`, `base64_decode`,
`deflate`, `inflate`, `crc32`.

## `uni2.sound` (6 funções)

Fonte: `src/Addons/LuaBindingsMedia.cpp:796-804,812`: `play_file`, `play_archive`, `stop`,
`is_playing`, `game_volume`, `supported_formats`.

## `uni2.rml` (18 funções)

Fonte: `src/Addons/LuaBindingsRml.cpp:257-283`: `load`, `load_font`, `show`, `hide`,
`is_visible`, `set_interactive`, `close`, `reload`, `on`, `set_text`, `set_rml`, `set_attribute`,
`get_attribute`, `set_class`, `set_property`, `remove_property`, `get_value`, `set_value`.

## `uni2.ws` (3 funções)

Fonte: `src/Addons/LuaBindingsSocket.cpp:50-61`: `connect`, `send`, `close`.

## `uni2.missions` (5 funções)

Fonte: `src/Addons/LuaBindingsMissions.cpp:169-182`: `add`, `remove`, `clear`, `cleared`, `list`.

## `uni2.training` (9 funções)

Fonte: `src/Addons/LuaBindingsTraining.cpp:357-374`: `blocked`, `home_side`, `start`, `stop`,
`status`, `drain`, `drain_inputs`, `combo`, `player`.

## `uni2.offsets`

`RegisterOffsets` (`src/Addons/LuaBindingsCore.cpp:1330-1350`) popula uma subtabela `offsets` com
deslocamentos nomeados do jogo usados pelo mod. A tabela está presente no código de registro; a lista
completa de constantes não é reproduzida intencionalmente aqui porque os deslocamentos são
específicos de versão e este projeto não os verificou contra o `uni2.exe` instalado.

## O que não está verificado

- **Contratos de argumento e retorno.** As tabelas acima são nomes de registro. Tipos, argumentos
  opcionais, valores de retorno, comportamento de erro e regras de threading exigem ler o corpo de cada
  função `Lua*` e, idealmente, testes em runtime no Windows.
- **Eventos.** Os nomes de evento de `uni2.on` listados no guia são afirmações documentais aqui.
- **Deslocamentos.** Deslocamentos nomeados existem; seus valores estão vinculados à build suportada do
  jogo e não são validados por este repositório.
- **Especificidades do Lua 5.4.** O comentário/README da fonte descreve Lua 5.4 embutido; a sandbox
  exata, as bibliotecas padrão expostas e os limites de instrução não foram auditados.

## Notas de segurança para autores de add-ons

- Add-ons Lua rodam com os privilégios do jogo e do usuário. Não há sandbox implícita neste documento.
- `uni2.mem` lê e grava memória do processo; `uni2.fs` lê/grava arquivos; `uni2.http` faz requisições
  de rede; `uni2.ws` abre conexões WebSocket. Trate qualquer add-on que use isso como código não
  confiável e revise-o antes de instalar.
- Use `uni2.fs.addon_dir` / `uni2.fs.mod_root` em vez de caminhos absolutos fixos, e mantenha dados
  dentro da pasta do add-on ou das pastas de estado `UNI2-IM`.
- O loader e o atualizador no jogo do UNI2-IM avisam sobre DLLs nativas e scripts, mas não os bloqueiam;
  veja [distribution-and-updates.md](distribution-and-updates.md).

## Fontes

- `src/Addons/LuaBindingsCore.cpp:1330-1493`
- `src/Addons/LuaBindingsMedia.cpp:730-813`
- `src/Addons/LuaBindingsUi.cpp:567-625`
- `src/Addons/LuaBindingsRml.cpp:255-283`
- `src/Addons/LuaBindingsSocket.cpp:48-61`
- `src/Addons/LuaBindingsMissions.cpp:167-182`
- `src/Addons/LuaBindingsTraining.cpp:355-374`
- `src/Addons/LuaHost.cpp:489-496`; `src/Addons/AddonPaths.cpp:69-129`
- `MODDING_GUIDE.md:139-224` (afirmação documental)
