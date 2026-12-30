# Registro de evidências

Registro datado dos experimentos por trás das afirmações CONFIRMED e STRONGLY SUPPORTED deste
repositório. As entradas são identificadas por hash; saídas extraídas nunca são commitadas. Caminhos
como `/tmp/opencode/verify` são diretórios de trabalho temporários na máquina de pesquisa.

Ambiente: host Linux, Python 3.13.5, `uni2-mod-doc` 0.1.0 (E-001–E-006) / 0.2.0 (E-007–E-008) /
0.3.0 (E-009) / 0.4.0 (E-010–E-021), fonte do UNI2-IM no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4), instalação Steam do app `2076010`.
Scripts de levantamento somente leitura e resultados JSON brutos da 0.4.0 vivem fora do repositório;
aqui são registradas apenas contagens agregadas, hashes e caminhos necessários como evidência.
Nenhum asset de jogo ou identificador de jogador é commitado.

---

## E-001 — Snapshot da fonte do UNI2-IM (2026-12-30)

- Fonte: `Zanaylo/UNI2-Improvement-Mod`, commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`
  (2026-12-27). Macros de versão: `UNI2_IM_VERSION_MAJOR 1`, `MINOR 1`, `PATCH 4`
  (`src/Core/info.h:4-8`).
- Licença: GPL-3.0. Referência somente leitura; nenhum código copiado para este repositório MIT.
- Constantes de jogo suportadas: `UNI2_IM_SUPPORTED_GAME_VERSION "Ver.0.10.0"`, stamp `0x6ad1f4af`,
  tamanho da imagem `0x44e5000` (`src/Core/info.h:17-19`).
- Principais fatos de código registrados com citações em
  [improvement-mod/overview.md](../improvement-mod/overview.md) e páginas relacionadas:
  - Leitor de índice de arquivo: `src/Game/Files/GameArchive.cpp:13-23` (tamanhos e limites), `:62-74`
    (equação exata de tamanho), `:130-200` (aceitação de índice e leitura de entrada), `:227-249`
    (busca exata e depois por sufixo), `:284-322` (caminho de leitura).
  - Leitor de PAT: `src/Screens/PatReader.cpp:7` (corpo `0x20`), `:14-17` (conjuntos de tags),
    `:25-46` (ressincronização), `:81-102` (tamanhos de superfície), `:104-137` (RLE), `:139-211`
    (atlas), `:213-299` (partes), `:301-350` (tags de sprite), `:352-409` (padrões), `:411-422`
    (laço de padrões), `:436-461` (varredura de nível superior).
  - API nativa: `src/Addons/AddonApi.h:6-8` (versão 7, nomes de export), `:86-...` (struct do host);
    `src/Addons/AddonManager.cpp:784` (`host.apiVersion`), `:976-1013` (carga nativa), `:1017-1020`
    (raiz de Addons), `:1022-1044` (ativação de módulos antes do congelamento).
  - Módulos: `src/Core/Config/FeatureCatalog.cpp:5-20` (14 entradas);
    `src/Core/Config/settings.def:285-298` (padrões de reparo); `src/Core/Config/default_ini.h:208-223`
    (padrões limpos, todos 1); `src/Core/Config/Features.cpp:60-82` (congelamento e ativação
    transitória).
  - Manifestos: `src/Addons/AddonManifest.cpp:34-71,75-138`; `src/Game/Files/ModManifest.cpp:27-44`
    e seguintes.
  - Bindings Lua: `src/Addons/LuaBindingsCore.cpp:1355-1493`; `LuaBindingsMedia.cpp:730-813`;
    `LuaBindingsUi.cpp:569-623`; `LuaBindingsRml.cpp:257-282`; `LuaBindingsSocket.cpp:50-60`;
    `LuaBindingsMissions.cpp:169-181`; `LuaBindingsTraining.cpp:357-373`.
  - Consumidores de assets: `src/Game/Customize/BasePals.cpp:16-19,87-106`;
    `src/Game/Patches/BundledPack.cpp:38-50,107-123`; `src/Game/Stages/StageIcons.cpp:21-30,91-100`;
    `src/D3D9/Post/BundledShaders.cpp:39-50,110-124`; `src/Core/utils.cpp:133-156`.
  - Distribuição: `src/Addons/AddonUpdateCheck.cpp:42-45,791-804,819-821`;
    `tools/package_addons.ps1:41-91`; `tools/package.ps1:65-118`; `addons/catalog.json`.
- **Confiança:** CONFIRMED (leitura da fonte).

---

## E-002 — Metadados da instalação do jogo (2026-12-30)

| Item | Valor |
|---|---|
| App / manifesto Steam | `2076010` / `appmanifest_2076010.acf` |
| `buildid` | `26038165` |
| `StateFlags` | `4` |
| `SizeOnDisk` | `16,468,879,529` bytes |
| Tamanho de `uni2.exe` | `6,921,216` bytes |
| SHA-256 de `uni2.exe` | `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba` |
| PE machine | `0x14c` (x86) |
| PE TimeDateStamp | `0x6ad1f4af` |
| PE SizeOfImage | `0x44e5000` |

O TimeDateStamp e o SizeOfImage coincidem com as constantes suportadas do UNI2-IM para
"Ver.0.10.0" (`src/Core/info.h:17-19`). O executável em disco é pequeno porque os recursos do jogo
ficam em `d/`; isso não é uma discrepância.

Listagem da raiz do jogo na época da pesquisa: `Movie`, `Save`, `UNI2-IM` (estado do mod
instalado), `UNI2IMUpdater.exe`, `UNI2IMUpdater.exe.old`, `UNI2ModLoader.exe`, `d`, `dinput8.dll`,
`opencode.json`, `steam_api.dll`, `uni2.exe`. Não há um diretório `bg` solto na raiz; arquivos de
palco são entradas de arquivo (veja E-003).

**Confiança:** CONFIRMED (jogo).

---

## E-003 — Inventário de `d/` e validação de índices (2026-12-30)

Comando:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc archive scan "/path/to/game/d" --json
```

Resultado na instalação de pesquisa:

| Métrica | Valor |
|---|---|
| Arquivos em `d/` | 111 |
| Total de bytes em `d/` | 16,262,962,472 |
| Índices encontrados | 27 |
| Índices válidos | 27 |
| Arquivos não índice ignorados | 84 |
| Pastas | 1,126 |
| Entradas | 20,188 |
| Bytes declarados das entradas | 16,092,311,770 |
| Tamanhos de registro de entrada observados | `[80]` |
| Faixa de tamanho dos arquivos de índice | 272 – 574,128 bytes |
| Erros | nenhum |
| Avisos | nenhum |

Todo arquivo referenciado existe, toda entrada está dentro dos limites de seu arquivo e todo índice
satisfaz a equação exata de tamanho `64 + folders*128 + files*entry_size`. O formato de linha de log
do UNI2-IM ("GameArchive: 1126 folder(s) across 27 archive(s)") concorda com essas contagens.

Contagens de entradas por pasta de nível superior (primeiro segmento do caminho):

| Pasta | Entradas | Pasta | Entradas |
|---|---:|---|---:|
| `se` | 11,908 | `___S_Chinese` | 318 |
| `grpdat` | 3,196 | `___T_Chinese` | 297 |
| `BattleRes` | 1,037 | `___Korean` | 289 |
| `bg` | 899 | `___German` | 264 |
| `data` | 773 | `___Spanish` | 264 |
| `___Italian` | 264 | `___French` | 264 |

Outras pastas de nível superior vistas: árvores de idioma (`___*`), `System` (98), `Shader` (25),
`script` (17), `DLC` (14), `Bgm` (1), `Movie` (1).

Entradas por extensão (sem diferenciar maiúsculas/minúsculas, minúsculas):

| Extensão | Contagem | Extensão | Contagem | Extensão | Contagem |
|---|---:|---|---:|---|---:|
| `.wav` | 11,907 | `.pat` | 591 | `.bin` | 29 |
| `.dds` | 2,809 | `.lst` | 170 | `.json` | 29 |
| `.csv` | 1,785 | `.ha6` | 143 | `.png` | 12 |
| `.dat` | 1,340 | `.pal` | 114 | `.fbx` | 7 |
| `.txt` | 924 | `.cg` | 112 | | |
| | | `.img` | 84 | | |
| | | `.bmp` | 56 | | |
| | | `.ini` | 43 | | |
| | | `.fnt` | 33 | | |

Observações registradas sem interpretação:

- Todo registro de entrada nos índices instalados tem seu primeiro campo de 32 bits (`field0`) igual
  a 0.
- O segundo campo (`field4`) frequentemente iguala um tamanho de superfície DDS (por exemplo
  `4,194,432` aparece 706 vezes, `262,272` aparece 180 vezes). Seu significado não está verificado.
- O terceiro dword do cabeçalho e os dois dwords desconhecidos de cada registro de pasta variam; não
  interpretados.
- Nomes de entrada relacionados a palcos encontrados nos arquivos incluem `bg.fbx.bin`, `bg.fbx`,
  `bg.fbx.json`, `object.txt`, `stage_color.img`, `BgList.txt` e `BgList_str.txt`. As sete entradas
  `.fbx` estão em `bg\bg020`, `bg\bg021`, `bg\bg022`, `bg\bg023`, `bg\bg027`, `bg\bg028` e
  `bg\bg090`.

**Confiança:** CONFIRMED (jogo) para layout e contagens; UNKNOWN para os campos não interpretados.

---

## E-004 — Três arquivos `PAniDataFile` (`.pat`) reais (2026-12-30)

As entradas foram localizadas pela varredura de `d/` e extraídas somente leitura para
`/tmp/opencode/verify`:

| Arquivo | Arquivo de índice | Arquivo referenciado | Pasta | Deslocamento | Tamanho |
|---|---|---|---|---|---:|---:|
| `sys_combo00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\System` | `0x376d1143` | 550,550 |
| `round_d00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\Announce` | `0x0` | 8,883,349 |
| `round_tutorial00.pat` | `lzwp1onbeaejbkCh` | `Qzkdb1n` | `grpdat\Announce` | `0x8f8d15` | 1,107,989 |

A extração (`archive extract-path ... --force`) reproduziu cada tamanho declarado; SHA-256 dos
arquivos extraídos:

| Arquivo | SHA-256 |
|---|---|
| `sys_combo00.pat` | `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2` |
| `round_d00.pat` | `fdd166956752c036f3a66ac13310dc422df8be19a971af55bea1259646228cc0` |
| `round_tutorial00.pat` | `40dee8723cea1e6fa4ca966f9f216657b955e9c5eb8d958f3087794bb964ceed` |

Validação estrutural (`pat validate` e `pat inspect --json`): os três arquivos têm assinatura
`PAniDataFile` em 0, `_STR` em `0x20`, `_END` nos últimos 4 bytes, zero bytes finais e zero
problemas.

| Arquivo | Padrões | Sprites | Partes | Atlas | Partes que referenciam um ID de atlas ausente como `PGST` no arquivo | Nomes de parte vazios |
|---|---:|---:|---:|---:|---:|---:|
| `sys_combo00.pat` | 795 | 2,082 | 198 | 3 | 9 | 0 |
| `round_d00.pat` | 322 | 5,391 | 219 | 3 | 12 | 3 |
| `round_tutorial00.pat` | 23 | 639 | 37 | 1 | 8 | 1 |

Nenhum nome de padrão duplicado foi encontrado; todos os sprites referenciam IDs de parte
existentes. A observação de atlas ausente é registrada, não tratada como aviso: partes podem
referenciar IDs de atlas que não estão definidos como blocos `PGST` no mesmo arquivo (provavelmente
IDs de atlas compartilhados/globais, não verificado).

Detalhes dos atlas:

| Arquivo | ID do atlas | Nome `PGNM` | Dimensões | Formato | Armazenamento | Empacotado | Simples / stream | Bytes DDS | SHA-256 DDS |
|---:|---|---|---|---|---|---:|---:|---:|---|
| `sys_combo00.pat` | 0 | `sys_combo00.dds` | 256×256 | 21 | RLE | 111,339 | 262,272 / 111,323 | 262,272 | `7998b3349353720aee13f9a862cc802924dec3533409d23e826fa52ef4b5cdfd` |
| `sys_combo00.pat` | 2 | `sys_combo03.dds` | 256×256 | 21 | RLE | 70,974 | 262,272 / 70,958 | 262,272 | `6a4ee6a2dc5a409462b75f870962af2bdef01c0c2c1a2cff27f7ad2fa8cd6a0b` |
| `sys_combo00.pat` | 4 | `sys_combo02.dds` | 256×256 | 21 | RLE | 200,902 | 262,272 / 200,886 | 262,272 | `c837030b1082a496c5518fbd92aafce9fc93616d494a27580ab1ceaab26bebab` |
| `round_d00.pat` | 11 | `round_c00.dds` | 1024×1024 | 21 | direto | 4,194,432 | 4,194,432 / — | 4,194,432 | `ae6e2c336b2ec0aee64b1b83404094dbad74fcae7fdc7d804d86af4262aa7be1` |
| `round_d00.pat` | 12 | `round_c01.dds` | 1024×1024 | 21 | direto | 4,194,432 | 4,194,432 / — | 4,194,432 | `cc0d6344d4dcf9f7f09d7f2ac95f4926372c7eb10d2d2f983ce437fd4c179dae` |
| `round_d00.pat` | 15 | `rc_tsubu00.dds` | 256×256 | DXT5 | RLE | 57,627 | 65,664 / 57,611 | 65,664 | `26b242e4d4e1f159623974f0555397e2d7bab81d4d8865f0eb54809c22e60b4c` |
| `round_tutorial00.pat` | 1 | `round_t00.dds` | 512×512 | 21 | direto | 1,048,704 | 1,048,704 / — | 1,048,704 | `4e2ae007258cf1f11e5dc33ed72915a0019157cf8a2634d3956629f4ad6553df` |

Notas:

- "Empacotado" é o dword em `PGT2+4`. Para atlas diretos ele iguala `surface + 128` (por exemplo
  4,194,432 = 128 + 4,194,304). Para atlas RLE o comprimento de stream declarado em `PGT2+36` é 16
  bytes menor que o valor empacotado nos quatro casos observados (por exemplo 111,323 vs 111,339);
  `PatReader` lê `PGT2+36` como comprimento do stream. Isso é registrado como observado.
- Resultados da decodificação RLE: os quatro streams produziram exatamente `plainLen` bytes
  (262,272 ou 65,664), consumiram todo o stream declarado (consumido == comprimento declarado) e
  começaram com um cabeçalho DDS válido. Nenhum stream RLE incompleto foi encontrado.
- Campos de cabeçalho DDS observados:
  - Formato 21 (ARGB): bytes 0–3 `DDS `, `dwSize` 124, `dwFlags` `0x1007`, `dwHeight`/`dwWidth`
    iguais aos do atlas, pitch igual à largura, `ddspf.dwSize` 32, `ddspf.dwFlags` `0x41`,
    `dwRGBBitCount` 32, máscaras R `0x00ff0000`, G `0x0000ff00`, B `0x000000ff`, A `0xff000000`,
    `dwCaps` `0x1002`.
  - DXT5: `ddspf.dwFlags` `0x4`, fourCC `DXT5`, `dwCaps` `0x1000`.
- `pat extract-dds` também foi exercitado em diretórios `/tmp/opencode/...`; os arquivos extraídos
  são assets do jogo e não são commitados.

**Confiança:** CONFIRMED (jogo + fonte) para o subconjunto estrutural e payloads RLE/DDS.

---

## E-005 — Verificação cruzada do comportamento de `PatReader.cpp` (2026-12-30)

Leitura da fonte de `src/Screens/PatReader.cpp` no commit fixado, comparada com E-004:

- O corpo começa em `0x20` (`kBody`, linha 7). Tags de nível superior `P_ST`, `PPST`, `PGST`,
  `VEST`, `_END` (linha 14); tags de recorte linhas 15–16; tags de atlas linha 17.
- Tamanhos de superfície (linhas 81–102): tamanhos de bloco `DXT5` e `DXT1`; formatos numéricos
  21/22 → 4 bytes por pixel; 23/25/26 → 2 bytes por pixel; qualquer outro → 0 (sem DDS).
- RLE (linhas 104–137): saída preenchida com zeros até `size`; byte diferente de zero é literal;
  `0x00` exige mais dois bytes dentro tanto do stream quanto do arquivo (`value`, `count`), senão o
  laço quebra; count é limitado ao espaço restante.
- Atlas (linhas 139–211): `PGNM` pulado como `4 + 0x20`; tags desconhecidas puladas por `+= 8`;
  `PGT2` lê empacotado em +4, largura em +8, altura em +12, formato em +16; direto quando
  `packed == surface + 128`, dados em `PGT2 + 28`; caso contrário comprimento do stream em +36,
  comprimento simples em +40, dados em +44; RLE decodificado somente quando
  `128 < plainLen <= 64 MiB`; o atlas só é adicionado ao documento se o buffer DDS decodificado
  não estiver vazio; a ressincronização começa em `streamAt + streamLen` (ou na posição atual)
  usando o conjunto de tags de atlas.
- Nosso parser adiciona verificações ausentes em `PatReader`: rastreamento de conclusão/consumo de
  RLE, validação de cabeçalho DDS, consistência de dimensão e tamanho, `_END` ausente, bytes finais
  e a lista de problemas estruturais. Essas adições não alteram quais bytes são decodificados ou
  extraídos.

**Confiança:** CONFIRMED (fonte).

---

## E-006 — Suíte de testes do kit na 0.1.0 (2026-12-30)

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` executa 23 testes: 21 testes de
  arquivo/PAT/RLE/CLI/registro/docs sintéticos passam e 2 testes opcionais de jogo real são pulados
  quando `UNI2_GAME_DIR` não está definido.
- Fixtures sintéticas em `tests/fixtures.py` constroem índices com registros de 80 e 64 bytes e
  arquivos PAT mínimos com atlas diretos e RLE; nenhum dado de jogo é usado na suíte commitada.
- Testes opcionais de jogo real (`tests/test_real_game.py`) rodam somente quando `UNI2_GAME_DIR`
  aponta para um diretório `d/`. Executados contra a instalação de pesquisa com
  `UNI2_GAME_DIR=".../d" PYTHONPATH=src python3 -m unittest tests.test_real_game -v`, ambos passam:
  a varredura relata 27 índices / 1,126 pastas / 20,188 entradas sem erros, e
  `grpdat\System\sys_combo00.pat` é extraído para um diretório temporário, validado, e seus três
  payloads DDS de atlas são extraídos e removidos junto com o diretório temporário.
- `examples/inspect_installation.py <d_dir>` realiza a mesma varredura somente leitura, extração
  temporária de `.pat` e resumo de PAT, e apaga o diretório temporário.
- `PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .` e
  `PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .` passam na árvore publicada.
- GitHub Actions CI (`https://github.com/mistowest/Uni2-Mod_Doc/actions/runs/52789483616`) concluiu
  com sucesso em Python 3.11, 3.12 e 3.13 (suíte de testes, validação de registro, docs check e
  teste de fumaça da CLI). `tests/test_real_game.py` é pulado na CI porque `UNI2_GAME_DIR` não está
  definido; foi executado com sucesso na instalação de pesquisa conforme observado acima.

**Confiança:** CONFIRMED (este projeto).

---

## E-007 — Servidor MCP e Agent Skills na 0.2.0 (2026-12-30)

Escopo: apenas novas superfícies de integração de agentes. Nenhum novo formato de jogo, comportamento
do UNI2-IM ou afirmação de compatibilidade em runtime foi adicionado.

Comandos e resultados na árvore de pesquisa:

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **30 testes**: 28 testes
  sintéticos e de repositório passam; 2 testes opcionais de jogo real são pulados quando
  `UNI2_GAME_DIR` não está definido.
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → todos os
  **30 testes passam**, confirmando que a refatoração compartilhada de `inspect_index_file` não
  alterou `archive info` nem os resultados de varredura/extração do jogo real de E-003/E-004.
- `PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .` → `docs check OK` (agora também
  valida a presença de `opencode.json` e as quatro skills).
- `PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .` → `registry OK`.
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.2.0`.

Teste de fumaça MCP stdio (JSON-RPC delimitado por linhas via pipe, `mcp serve --root .`):

- `initialize` com protocolo `2025-06-18` retornou `serverInfo` `{"name":"uni2-mod-doc",
  "version":"0.2.0"}`, `capabilities.tools.listChanged=false`,
  `capabilities.resources.subscribe=false` e instruções de somente leitura/manuseio de assets.
- `ping` retornou `{}`; `tools/call` para `docs_search` retornou `isError: false` com conteúdo de
  texto JSON; stdout continha apenas linhas de protocolo e nenhum diagnóstico.
- `tools/list` retorna 15 ferramentas: `archive_scan`, `archive_index_info`, `archive_list_folders`,
  `archive_list_entries`, `archive_extract_path`, `pat_inspect`, `pat_validate`,
  `pat_extract_dds`, `registry_list`, `registry_get`, `registry_validate`, `docs_list`,
  `docs_search`, `docs_read`, `docs_check`.

Cobertura automatizada adicionada (`tests/test_mcp.py`, `tests/test_skills.py`):

- Handshake real de subprocesso `mcp serve`, notificações (sem resposta), `ping`, fallback de
  protocolo para `2025-06-18` para uma revisão solicitada não suportada, esquemas/anotações de
  `tools/list`, `resources/list` e `resources/read`, `resources/templates/list` vazio.
- Erros de protocolo: método desconhecido `-32601`, JSON malformado `-32700`, ferramenta/argumento/
  tipo/fora de faixa/argumento ausente desconhecido `-32602`, recurso desconhecido/excluído `-32002`.
- Todas as 15 ferramentas executadas de ponta a ponta: fixture sintética de arquivo (1 índice,
  2 pastas, 2 entradas) para scan/index_info/listagem paginada de pastas+entradas/extract_path; PAT
  sintético extraído para validate/inspect com limites de detalhes/extract_dds; ferramentas de
  registro e docs do repositório; `docs_check` retorna `ok: true`.
- Segurança: saída existente recusada salvo `force: true`; PAT inválido recusado para extração de DDS;
  travessia em docs/recurso, caminhos não Markdown e ocultos/excluídos rejeitados; mensagem stdio
  grande demais rejeitada com `-32600` e a mensagem seguinte ainda tratada; stderr vazio nos testes
  de subprocesso.
- Skills: quatro diretórios em `skills/` com `SKILL.md`, IDs kebab-case derivados do caminho,
  frontmatter `name`/`description`, corpos não vazios, links relativos verificados; `opencode.json`
  declara `"skills": ["./skills"]`; skills sintéticas malformadas produzem os códigos de erro
  esperados.

Convenções de protocolo/agente verificadas em `https://opencode.ai/docs/skills` (buscado em
2026-12-30): IDs de skill são derivados do caminho e recomendados em kebab-case minúsculo; o
`description` do frontmatter é o que torna uma skill descobrível; skills em formato de diretório usam
`<source>/<id>/SKILL.md`; fontes extras são adicionadas pelo array `skills` em `opencode.json`. A
configuração MCP do OpenCode (`mcp.servers`, `type: "local"`, array de comando, `cwd` opcional,
`environment`, `protocol: "legacy"`) foi usada nos exemplos documentados; `protocol: "legacy"`
seleciona o handshake clássico implementado aqui.

Limites: nenhum cliente MCP com GUI nem sessão OpenCode foi executado; o texto das skills não foi
avaliado contra um modelo na CI; caminhos e comportamento de runtime específicos do Windows continuam
não testados; o servidor não adiciona conhecimento de formato, escritores nem decodificação de
pixels.

GitHub Actions CI (`https://github.com/mistowest/Uni2-Mod_Doc/actions/runs/52792298162`, commit
`19d1bc4`) concluiu com sucesso em Python 3.11, 3.12 e 3.13 (suíte de 30 testes com testes de jogo
real pulados porque `UNI2_GAME_DIR` não está definido, `registry validate`, `docs check`, teste de
fumaça da CLI e teste de fumaça MCP stdio verificando `serverInfo.name == "uni2-mod-doc"` e 15
ferramentas).

**Confiança:** CONFIRMED (este projeto) para execuções locais; interoperabilidade de cliente de
agente com GUI é **EXPERIMENTAL/UNKNOWN** além dos testes de protocolo acima.

---

## E-008 — Verificação de Python do Windows sob Wine (2026-12-30)

Escopo: executar o mesmo kit, CLI, testes de jogo real e verificações MCP stdio a partir de um
interpretador Python do Windows sob Wine, sem iniciar nem modificar o jogo.

Ambiente:

- Host: Linux (mesma máquina de E-001–E-007), Wine 10.0 do sistema (`wine-10.0`, Debian
  `10.0~repack-6`), prefixo temporário de 64 bits `WINEPREFIX=/tmp/opencode/wineprefix`,
  `WINEARCH=win64`, `WINEDEBUG=-all`. A sessão Steam/GE-Proton em execução e os arquivos do jogo
  permaneceram intactos.
- Interpretador: ZIP embutível oficial do Python 3.13.5 amd64 de python.org, descompactado em
  `/tmp/opencode/winpy/py313` (SHA-256 do arquivo
  `7d2650fd9d1b9d002d4a315d5f354247fd6a44f30517c7ef577b08f57a0fb6d9`). Versão relatada:
  `3.13.5 (tags/v3.13.5:6cb20a2, Jun 11 2025, 16:15:46) [MSC v.1943 64 bit (AMD64)]`;
  plataforma `win32` / `Windows 10`.
- Os arquivos do jogo foram acessados somente leitura pela unidade `Z:` do Wine:
  `Z:\home\mrwest\.local\share\Steam\steamapps\common\UNDER NIGHT IN-BIRTH II Sys Celes\d`.

Comandos e resultados (executados da raiz do repositório):

- `wine python.exe -m unittest discover -s tests -t . -v` (sem `UNI2_GAME_DIR`) → **30 testes**,
  28 testes sintéticos/de repositório passam, 2 testes opcionais de jogo real pulam, `OK` (3.887 s).
- `UNI2_GAME_DIR='Z:\home\mrwest\...\UNDER NIGHT IN-BIRTH II Sys Celes\d' wine python.exe -m
  unittest discover -s tests -t . -v` → **30 testes, todos passam**, `OK` (5.175 s). Isso cobre
  `test_mcp.py` (subprocesso stdio real do Windows), `test_skills.py`, testes sintéticos de
  arquivo/PAT e os dois testes de jogo real (varredura da instalação e extração/validação/extração
  DDS de `sys_combo00.pat`) usando APIs de caminho do Windows sob Wine.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.2.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 arquivos, 27/27 índices
  válidos, 1,126 pastas, 20,188 entradas; extraído `grpdat\System\sys_combo00.pat` (550,550 bytes,
  SHA-256 `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 padrões, 2,082
  sprites, 198 partes, 3 atlas RLE, 0 problemas — idêntico aos resultados Linux.
- Driver Python do Windows iniciando `sys.executable -m uni2_mod_doc mcp serve --root Z:\...\Uni2-Mod_Doc`:
  `initialize` retornou `serverInfo` `{"name":"uni2-mod-doc","version":"0.2.0"}`, 15 ferramentas,
  `archive_scan` no `d/` real retornou `ok`, 27 índices, 1,126 pastas, 20,188 entradas, sem
  erros/avisos; `docs_check` e `registry_validate` retornaram `ok: true`; `ping` retornou `{}`;
  stderr vazio.
- Observação somente leitura durante a verificação: o log mais recente da sessão do UNI2-IM nesta
  máquina relata `UNI2 Improvement Mod 1.1.4 starting, loaded as DINPUT8.dll`, ambiente
  `Wine/Proton 11.0 on Linux`, e `CodeSignatures: 306 of 306 game functions verified`. Isso é uma
  observação da sessão do jogo em execução do usuário, **não** um teste controlado de add-ons,
  File Mods ou comportamento de módulos.

Segurança: a listagem de arquivos com nome, tamanho e mtime do `d/` do jogo (111 arquivos) foi
idêntica antes e depois das execuções Linux e Wine; todos os testes de extração gravaram em
diretórios temporários no prefixo Wine ou em `/tmp` do host, e a árvore de trabalho do repositório
permaneceu limpa.

Limites: Wine não é Windows nativo; nenhuma execução em Windows nativo, nenhum cliente MCP/OpenCode
com GUI, nenhum lançamento do jogo, nenhum teste em jogo de add-on/File Mod do UNI2-IM e nenhuma
execução em Python de Windows 32 bits foram realizados. `test_real_game.py` e o teste de fumaça MCP
apenas leem arquivos do jogo.

**Confiança:** CONFIRMED (este projeto, Python 3.13.5 do Windows no Wine 10) para as execuções de
kit/CLI/MCP acima; Windows nativo e comportamento do runtime do UNI2-IM no jogo continuam
**UNKNOWN/untested**.

---

## E-009 — Espelhos completos de documentação em pt-BR e espanhol (2026-12-30)

Escopo: documentação localizada completa, documentos de política da raiz, cópias de referência de
skills, verificações automatizadas de tradução e verificação em Linux e Windows/Wine. Nenhum novo
conhecimento de formato ou runtime é adicionado.

Conteúdo concluído:

- Todas as 39 páginas em inglês sob `docs/` têm espelho no mesmo caminho relativo sob `docs/pt-BR/`
  e `docs/es/` (39 páginas por idioma), preservando títulos, blocos de código, comandos, caminhos,
  hashes e rótulos de confiança.
- Dez arquivos localizados na raiz: `README.pt-BR.md` / `README.es.md` correspondendo ao README
  inglês da 0.3.0, mais cópias `.pt-BR.md` e `.es.md` de `CONTRIBUTING`, `SECURITY`, `ROADMAP` e
  `CHANGELOG`.
- Oito traduções de referência de skills: `SKILL.pt-BR.md` e `SKILL.es.md` para cada uma das quatro
  skills; o `SKILL.md` em inglês continua sendo o arquivo canônico carregado pelos agentes.
- `check_translations`, `check_skills` e `check_links` exigem espelhos da raiz, espelho de cada
  página em inglês, ausência de docs localizados órfãos, texto traduzido não vazio/não idêntico,
  cópias de skills e links relativos. `tests/test_translations.py` adiciona quatro testes; caminhos
  de diagnóstico são normalizados com separadores POSIX `/` para que os resultados do Windows
  correspondam ao Linux.

Comandos e resultados no Linux (Python 3.13.5):

- `PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34 testes**: 32 testes
  sintéticos/de repositório passam, 2 testes opcionais de jogo real pulam, `OK` (0,623 s).
- `UNI2_GAME_DIR="<game>/d" PYTHONPATH=src python3 -m unittest discover -s tests -t . -v` → **34
  testes, todos passam**, `OK` (0,916 s).
- `PYTHONPATH=src python3 -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`;
  `registry validate --root .` → `registry OK`; `docs check --root .` → `docs check OK`;
  `python3 -m compileall -q src tests examples` sem erros; todos os 9 arquivos JSON em
  `schemas/resource-formats/` mais `opencode.json` são analisados.
- Teste de fumaça MCP stdio (`mcp serve --root .`): `initialize` retornou versão `0.3.0` e 15
  ferramentas; `archive_scan` no `d/` real retornou 27/27 índices válidos, 1.126 pastas, 20.188
  entradas e sem erros/avisos; `docs_search`/`docs_read` resolveram docs em inglês e localizados;
  `resources/read` retornou `uni2://docs/es/README.md` e
  `uni2://skills/uni2-pat-inspection/SKILL.es.md`; `docs_check` e `registry_validate` retornaram
  `ok: true`; `ping` retornou `{}`; stderr vazio.

Python 3.13.5 do Windows sob Wine 10 (mesmo ambiente de E-008):

- `wine python.exe -m unittest discover -s tests -t . -v` sem `UNI2_GAME_DIR` → **34 testes**, 32
  testes sintéticos/de repositório passam, 2 testes de jogo real pulam, `OK` (6,887 s).
- O mesmo comando com `UNI2_GAME_DIR` apontando para o `d/` do jogo em `Z:` somente leitura → **34
  testes, todos passam**, `OK` (8,080 s), incluindo MCP stdio em subprocesso real do Windows,
  verificações de tradução/skills e os dois testes de jogo real.
- `wine python.exe -m uni2_mod_doc --version` → `uni2-mod-doc 0.3.0`; `docs check --root .` →
  `docs check OK`; `registry validate --root .` → `registry OK`.
- `wine python.exe examples/inspect_installation.py 'Z:\...\d'` → 111 arquivos, 27/27 índices
  válidos, 1.126 pastas, 20.188 entradas; extraído `grpdat\System\sys_combo00.pat` (550.550 bytes,
  SHA-256 `d0cf4655b22b7170f81ef1114c8ca903e80f25f3b7ca4b940dfdef3026ee99a2`), 795 padrões, 2.082
  sprites, 198 partes, 3 atlas RLE, 0 problemas.
- Teste de fumaça MCP stdio do Windows retornou versão `0.3.0`, 15 ferramentas, as mesmas contagens
  de `archive_scan` real 27/27, resultados localizados de `docs_read` e `resources/read`,
  `docs_check`/`registry_validate` `ok: true`, `ping` `{}` e stderr vazio.

Segurança: a listagem ordenada dos arquivos de `d/` do jogo (nome, tamanho, mtime; 111 arquivos)
teve o mesmo SHA-256 (`7f39e7253bed521e671fd4ebdf81585fe564a0936678ea7c4c3b48ed0889694f`) antes e
depois das execuções Linux e Wine. Todos os testes de extração gravaram em diretórios temporários
fora do repositório e do diretório do jogo.

Limites: as verificações de tradução são mecânicas; nenhuma verificação automatizada de equivalência
semântica nem revisão externa por falante nativo foi realizada, e o inglês continua autoritativo.
Wine não é Windows nativo; nenhum cliente MCP/OpenCode com GUI, lançamento do jogo ou teste em
runtime do UNI2-IM no jogo foi realizado.

**Confiança:** CONFIRMED (este projeto) para espelhos completos, verificações e execuções de teste
Linux/Windows-Wine acima; a equivalência semântica das traduções além das verificações
estruturais/de links não é verificada de forma independente.

---

## E-010 — Correlações dos campos extras do índice de arquivos (2026-12-30)

Escopo: análise estatística somente leitura de todos os 27 arquivos de índice instalados (1.126
pastas, 20.188 entradas; veja E-003) usando um script de pesquisa externo. Apenas relações agregadas
foram registradas; nenhum arquivo do jogo foi modificado.

- O dword de cabeçalho em +8 é igual tanto ao tamanho do arquivo de arquivo referenciado quanto à
  soma dos tamanhos de entrada em 27/27 índices (faixa 124 – 2.046.465.225 bytes).
- O dword de pasta em +4 é igual à contagem acumulada de entradas antes daquela pasta em
  1.126/1.126 pastas.
- O dword de pasta em +8 segue `u2[0] = 0; u2[i] = (u2[i-1] + start_offset_i) mod 2^32`, onde
  `start_offset_i` é a soma dos tamanhos de entrada em pastas anteriores, em 1.126/1.126 pastas.
- As regiões de entrada das pastas são contíguas, sem lacunas e sem sobreposições em todos os
  índices; a primeira pasta começa no deslocamento 0 do arquivo em 27/27 índices.
- Grupos de pastas exatamente duplicadas: 0. Grupos de colisão de sufixo: 210 (tamanhos de grupo:
  2→4, 9→147, 10→2, 18→29, 29→28). Oito árvores com prefixo de idioma (`___English` …
  `___T_Chinese`) têm 73 pastas cada. 1.239 nomes de arquivo ocorrem em mais de uma pasta (mais
  frequente: `winmes.csv`, 224).
- `field0` da entrada (sempre 0) e `field4` (muitas vezes um tamanho de superfície DDS) continuam
  sem interpretação.

**Confiança:** CONFIRMED (este projeto) para as relações aritméticas e contagens acima;
**UNKNOWN** para a semântica pretendida dos campos e o motivo das colisões de sufixo (Q-12, Q-13).

---

## E-011 — Censo completo de `.pat` e extensões do parser (2026-12-30)

Escopo: todas as 591 entradas `.pat` de arquivo (1.689.309.167 bytes) foram extraídas uma de cada
vez para memória/armazenamento temporário e analisadas somente leitura com o parser PAT do kit mais
as extensões 0.4.0 (`PANA` opcional, payload `PRAS`, tamanhos de referência `PPTE`/`PGTE`). Apenas
contagens agregadas; nenhum conteúdo `.pat` é commitado.

Totais do censo:

- 591/591 arquivos analisados com **0 problemas**; 78.422 padrões, 675.695 sprites, 93.938 partes
  e 911 atlas; 911/911 atlas têm cabeçalho DDS válido; 480 atlas diretos + 431 RLE; todos os 431
  atlas RLE decodificaram exatamente para `plainLen` e consumiram seu fluxo.
- Formatos de atlas: numérico `21` = 583, `DXT5` = 318, `DXT1` = 10.
- 12 padrões sem nome (sem `PANA`) em 3 arquivos:
  - `data\_coloredit\edit_chr024.pat` (SHA-256
    `27efc5a85876c5efb6be0ce1c343131f7e9a13e12cafde1b07a772e77a5088dd`): 6 sem nome em 728
    padrões, 556 partes, 2 atlas.
  - `data\_csel\csel_chr007.pat` e `grpdat\Network\new\avater\ava_chr007.pat` (idênticos byte a
    byte, SHA-256 `fb9803d4b4cf2e86aafdbddd4ade880c8a0f4743ac7729a8cf9423c7fa6d44fb`): 3 sem nome
    cada em 725 padrões, 600 partes, 1 atlas.
- Payload `PRAS` (dois i32 em +4/+8): 1.772 ocorrências — 882 em cada um de
  `data\_coloredit\edit_chr027.pat` e `data\chr027\chr027.pat`, 4 em cada um de
  `data\_coloredit\edit_chr020.pat` e `data\chr020\chr020.pat`. Pares de payload: `(0,-100)` 868,
  `(0,-200)` 852, `(0,-110)` 16, `(0,-10)` 8, `(0,-114)` 8, `(0,-115)` 8, `(0,-50)` 4,
  `(0,-55)` 4, `(0,-57)` 4.
- `PPTE` (tamanho de referência da parte, dois u16 em +4) presente em 93.938/93.938 partes; faixa de
  dimensão 32–2.048, nenhuma dimensão zero. Pares mais frequentes: 1024×1024 (56.672), 2048×2048
  (19.545), 512×512 (8.137), 2048×1024 (5.842), 512×256 (1.295), 1024×2048 (908), 1024×512 (733),
  256×256 (543), 128×128 (228). `PGTE` presente em 911/911 atlas; mais frequentes: 1024×1024
  (298), 512×256 (253), 512×512 (177), 256×256 (57), 2048×2048 (55), 128×128 (38), 2048×1024
  (26).
- Nomes de padrão duplicados: 25 arquivos, 150 ocorrências extras. Referências sprite→parte
  ausentes: 0. Referências de atlas `PPTP` não zero: 88.082, das quais 64.891 (73,67%) apontam para
  um ID de atlas não embutido no mesmo arquivo; 543 arquivos têm ao menos uma dessas referências,
  44 arquivos têm todas as referências embutidas; 121 IDs de atlas ausentes distintos e 20 IDs
  presentes distintos foram observados.
- Relação de tamanho `PPSS`: `width == (PPUV.w * PPTE.width) // 256` e a fórmula equivalente para
  altura valem para 93.915/93.938 partes (99,976%). Discrepâncias: 14 largura, 21 altura, 12 ambas
  (23 partes na união; 8 grupos deduplicados). Apenas IDs de parte afetados: 117, 120, 121, 123,
  124, 175, 390, 393, 756; caminhos em `grpdat\CSel\csel00.pat` nas 8 árvores de idioma e base,
  arquivos `data\_coloredit` / `data` para `chr012` (6 partes cada) e `chr019` (1 parte cada). Nomes
  de padrão/parte não são reproduzidos intencionalmente.

Extensão do parser e testes:

- O parser do repositório agora trata `PANA` como opcional: quando ausente, registra nome vazio,
  `has_pana=false` e `counts.patterns_without_pana`, e continua a varredura estrutural. O
  `PatReader.cpp` do UNI2-IM interrompe toda a varredura de padrões quando `PANA` falta; esta é uma
  extensão intencional, registrada em
  [doc-source-discrepancies.md](doc-source-discrepancies.md).
- `PRAS` é exposto como `pras` (dois i32); os pares de 16 bits baixos de `PPTE`/`PGTE` são expostos
  como `reference_size` para partes e atlas. O significado em runtime desses campos é **UNKNOWN**.
- Teste sintético `test_optional_pana_pras_ppte_and_pgte`; teste opt-in com jogo real
  `test_edge_file_unnamed_patterns_and_reference_sizes` cobre `edit_chr024.pat`,
  `csel_chr007.pat`/`ava_chr007.pat` e `edit_chr027.pat` (882 `PRAS` com primeiro int 0).

**Confiança:** CONFIRMED (este projeto) para o censo estrutural e o comportamento do parser;
**UNKNOWN** para o significado em runtime de `PRAS`, tamanhos de referência `PPTE`/`PGTE`, resolução
compartilhada de atlas e os 8 grupos discrepantes de `PPSS`.

---

## E-012 — Levantamento `.cg` BMP Cutter3 (2026-12-30)

Escopo: todas as 112 entradas `.cg` de arquivo (1.769.872.720 bytes; mín. 465.712, máx.
143.221.416), análise agregada somente leitura; nenhuma imagem ou paleta exportada para o
repositório.

- Todas as 112 começam com a assinatura `BMP Cutter3`. Deslocamento da tabela de cabeçalho é
  `0x2014`; contagem de páginas é `u32@0x2014`, contagem de alinhamentos `u32@0x201c`, contagem de
  imagens `u32@0x2020` (8212 decimal = `0x2014`).
- Famílias: `_coloredit`/outras 28 arquivos (19.959.448 B; 309 páginas, 133 imagens, 4.394
  alinhamentos), `_csel` 28 (34.572.440 B; 528/495/9.004), `chr` 28 (1.636.933.352 B;
  24.801/20.819/434.158), `avater` 28 (78.407.480 B; 1.192/1.181/20.670). Totais: 26.830 páginas,
  22.628 imagens, 468.226 alinhamentos.
- Todas as 22.628 imagens têm `typeId 0` e 8 bpp; todos os valores de largura, altura, X de origem
  e Y de origem do alinhamento são múltiplos de 32 (e 16); colisões de célula de 16 pixels = 0;
  erros de parsing = 0; paleta embutida é não zero em 112/112 arquivos.
- Fonte UNI2-IM: `src/Game/Customize/CgImage.cpp:15-25,70-135,380-459,470-505,546+` (estruturas de
  leitor e a varredura direcionada de `edit_chrNNN.ha6` anotada em E-019).

**Confiança:** CONFIRMED (este projeto) para contagens estruturais e faixas de campos; **UNKNOWN**
para significado em runtime e semântica de decodificação. Nenhum parser é adicionado ao kit.

---

## E-013 — Listas, CSV, TXT, manifestos de projeto e outras entradas de texto/dados (2026-12-30)

Escopo: levantamento agregado somente leitura de entradas de arquivo `.lst`, `.csv`, `.txt`,
`.json`, `.dat`, `.bmp`, `.png`, `.ini` e `.fnt`. Conteúdos não são reproduzidos no repositório.

- **`.lst`**: 170 arquivos, 17.673.872 B (mín. 328, máx. 179.144); famílias `data_effect` 2,
  `_coloredit` 28, `_csel` 28, `data_chr` 84, `avater` 28. Em 168/170 arquivos o primeiro u32 LE
  iguala o número de espaços de nome `.bmp` de 32 bytes preenchidos com NUL (64.266 espaços no
  total). Dois arquivos de contagem zero (`data\effect.LST`, `data\effect_temp.LST`, 128.008 B
  cada) têm corpos diferentes. O layout restante do corpo é **UNKNOWN**.
- **`.csv`**: 1.785 arquivos, 6.756.633 B (mín. 5, máx. 510.662); famílias de idioma `jp` 145 mais
  8 idiomas × 205. Codificações: ASCII 290, cp932 76, cp1252 805, cp949 204, cp950 204, gb18030
  205, UTF-8 1 (`System\str_jp\Utf8.csv`). 12 arquivos em pastas de idioma não JP recorrem a cp932
  (inglês 6; alemão, coreano, espanhol, italiano, francês e T_Chinese 1 cada; caminhos registrados
  no JSON de pesquisa externo). Fins de linha CRLF 1.778 / nenhum 7; 70.475 registros e 372.968
  campos; 1.618 arquivos contêm aspas e 1.587 quebras de linha embutidas.
- **`.txt`**: 924 arquivos, 8.794.192 B; categorias outras 781, `bgm.txt` 1, manifestos de projeto
  113, listas SE de personagem 28, lista SE normal 1. Codificações cp932 687 / ASCII 198 / UTF-8
  39; CRLF 895 / sem EOL 29. Os 113 manifestos de projeto (112 arquivos por personagem mais
  `data\effect.txt`) contêm 347 referências de arquivo, todas resolvendo sem diferenciar maiúsculas:
  `.ha6` 170, `.pat` 65, `.cg` 112; 319 diretas e 28 relativas ao pai.
- **Listas de áudio**: 28 arquivos `chrNNN_se_list.txt` (9.972 linhas) contêm 84 chamadas
  `Path.append(` (3 por arquivo, todas associadas a `Status.resize`) e 5.791 atributos `file=`;
  `se\normal_se_list.txt` tem 14.619 B, 229 linhas, 0 `Path.append(`, 3 atributos `file=` e 11
  linhas de comentário. Combinado: 29 listas, 10.201 linhas, 5.794 atributos `file=`.
- **`Bgm\bgm.txt`**: 4.865 B, 291 linhas CRLF, cp932; ocorrências de chaves `File` 52, `IsLoop`
  52, `LoopPos` 52, `Volume` 1; 16 linhas de comentário; nenhuma menção a `.ogg` ou `.wav`.
  Comentários e valores em japonês não são reproduzidos aqui nem em nenhuma página do repositório.
- **`.json`**: 29 arquivos, todos chamados `bg.fbx.json`, 400.797.525 B (mín. 798.352, máx.
  27.205.095); chave de nível superior `fbxex` em 29/29; todos analisam como JSON (detalhes em
  E-017).
- **`.dat`**: 1.340 arquivos, 1.388.078 B (270–2.988 B), todos sob `grpdat\tutorial\chrNNN`;
  primeiros 8 bytes `0100000008000000` em 1.340/1.340.
- **`.bmp`**: 56 arquivos, todos 3.382 B, 48×48 8 bpp, sob `grpdat\Network\dot_face`.
- **`.png`**: 12 arquivos, 9.460.411 B; 9 sob `BattleRes\talk\st_bg`, 1 em cada `bg\bg007`,
  `bg\bg012`, `grpdat\System`.
- **`.ini`**: 43 arquivos, 359.342 B; **`.fnt`**: 33 arquivos, 4.590.230 B, todos começando com
  `BMF`.

**Confiança:** CONFIRMED (este projeto) para contagens, codificações, fins de linha e resolução de
referências; **UNKNOWN** para semântica dos campos e uso pela engine. Nenhum parser é adicionado ao
kit para essas extensões.

---

## E-014 — Levantamento de `.pal` e PNGs `BasePals` (2026-12-30)

Escopo: todas as 114 entradas `.pal` (133.136 B cada) e os 30 PNGs `BasePals` distribuídos
(análise agregada somente leitura; assets não copiados para o repositório).

- `.pal`: todo arquivo tem 133.136 B com cabeçalho `(65535, 1, 0, 130)` e 130 blocos de 1.024 B
  (14.820/14.820 blocos não zero). Cada bloco tem 256 entradas de 4 bytes; alfa é 255 em todas as
  entradas. Há 29 grupos SHA-256 únicos (28 grupos de 4 cópias mais `chr027_p1` em 2 cópias).
  Contagens de blocos únicos por arquivo: 40 blocos em 106 arquivos, 67 em 4 arquivos `chr008`, 79
  em 4 arquivos `chr010`. O layout comum da cauda (blocos 0, 1–39, 0) vale em 106/114 arquivos; as 8
  discrepâncias são exatamente os arquivos `chr008`/`chr010` em quatro pastas cada.
- PNGs `BasePals`: 30 arquivos (`chr000`–`chr027`, `chr027_p1`, `chr027_p1_v1`), 88.769–163.665 B,
  todos 1.500×1.300 indexados de 8 bits (tipo de cor 3), `PLTE` 768 B, `tRNS` 1 B (`00`), 256
  índices distintos, fração de pixels zero 0,3139–0,6444, 0 erros de CRC. Contagens de chunks:
  `IHDR` 30, `sBIT` 26, `PLTE` 30, `tRNS` 30, `pHYs` 29, `iTXt` 3, `IDAT` 429, `eXIf` 3, `IEND`
  30. Os 29 chunks `pHYs` são 3780×3780 unidade 1; `sBIT` é `(8,8,8)` em 26; `iTXt` aparece em
  `chr000`, `chr007`, `chr020` (marcador Photoshop em XMP de `chr007`/`chr020`); `eXIf` tem 14 B em
  3 arquivos.
- O RGB do bloco 0 coincide com as entradas RGB de `PLTE` do PNG em todos os 30 PNGs (apenas
  correlação observada; não prova como a engine usa qualquer dos arquivos).
- Fonte UNI2-IM: `src/Game/Customize/BasePals.cpp:16-19,22-38,58-118,120-176`;
  `src/Game/Customize/PngPalette.cpp:11-18,201-249,286-606,691-719,722-777`. `PngPalette::Write`
  não tem chamadores na árvore fixada; `Recolour` é chamado apenas em `PaletteWindow.cpp:105` e
  `Read` em `PaletteWindow.cpp:1238`. `src/Palette/PaletteFile.cpp:1-60,115-180,193-270` define o
  formato `.pal` do próprio UNI2-IM e não deve ser equiparado às entradas `.pal` do jogo.

**Confiança:** CONFIRMED (este projeto) para tamanhos de arquivo, estrutura de blocos, metadados PNG
e chamadas na fonte; **UNKNOWN** para mapeamento de slot/fantasia em runtime, protocolo de
compartilhamento de paletas e como a engine consome `.pal` ou PNGs. Os metadados de registro
permanecem `unknown` sem ferramentas.

---

## E-015 — Levantamento agregado de replays (2026-12-30)

Escopo: 918 arquivos `.rep` sob `UNI2-IM/Replays` (908 na raiz, 3 e 7 em subdiretórios datados),
3.232.240 B no total (mín. 1.693, máx. 9.750). Apenas contadores agregados foram registrados;
nomes, identificadores de jogador e registros não foram armazenados.

- Magic do wrapper `UNI2IMRP` versão 3 em 918/918; tamanho de registro 31.368 em 918/918; bloco de
  nome de 128 bytes presente em 918/918; descompressão zlib/deflate bem-sucedida 918/918 e tamanho
  descomprimido coincidente 918/918; erros de decodificação de registro = 0.
- Histograma de versão interna: 101 = 895, 100 = 8, 0 = 15. Tamanhos de payload 7.584–26.752 B,
  total 10.327.920 B. Flag bloqueado 0 em 918/918; vencedor 0 = 489, 1 = 429. Magic do payload
  `MBTLReplayFile\0\0` em 918/918; início de registro compacto U2CR = 0. Histograma de personagens
  cobriu IDs 0–27 apenas em agregado.
- Fonte UNI2-IM: `src/Game/Replays/ReplayRecord.h:8-35`,
  `src/Game/Replays/ReplayFiles.cpp:30-210,686-716,850-1085`,
  `src/Game/Replays/CompactReplay.cpp:1-200`, `src/Game/Replays/ReplayArchive.cpp`.

**Confiança:** CONFIRMED (este projeto) para contagens agregadas de wrapper/decodificação;
**UNKNOWN** para semântica dos registros internos e comportamento em runtime. Nenhum parser ou
extrator de replay é adicionado.

---

## E-016 — Levantamento de DDS soltos e verificação de `DdsImage.cpp` (2026-12-30)

Escopo: todas as 2.809 entradas `.dds` soltas de arquivo (7.119.518.448 B; mín. 160, máx.
21.233.792), levantamento somente leitura de cabeçalho/payload; apenas agregado.

- 2.809/2.809 começam com `DDS `, tamanho de cabeçalho 124 e tamanho de pixel-format 32. Formatos:
  ARGB32 não comprimido 1.856, `DXT5` 488, `DXT1` 443, `DXT3` 22. Flags: `0x100f` 1.833, `0x81007`
  936, `0x1007` 25, `0xa1007` 15. Profundidade: 1 em 2.070, 0 em 739. Contagens de mipmap: 1 em
  2.056, 0 em 738, 10 em 11, 9 em 3, 7 em 1. Caps: `0x1000` 2.790, `0x401008` 15, `0x1002` 4;
  caps2/3/4 todos 0.
- O comprimento do payload coincide com a superfície base (2.794) ou com a cadeia completa de
  mipmaps (15) em todos os 2.809 arquivos; discrepâncias = 0.
- Os 15 arquivos com `mipmap_count > 1` estão todos fora de `bg/`: nove cópias de
  `grpdat\MainMenuCS\option_list00.dds` (256×512, mip 10; base + 8 árvores de idioma), cinco em
  `grpdat\System` (`system_button00_steam_keycap.dds` 512×512 mip 10,
  `system_button00_steam_type1.dds` 256×256 mip 9, `system_button00_steam_type2.dds` 256×256 mip 9,
  `sys_controller_steam.dds` 512×512 mip 10, `sys_win_title0s_steam.dds` 256×256 mip 9), e
  `grpdat\Network\new\network_icon_fpslevel_steam.dds` (64×64 mip 7). Nenhum `.dds` de palco tem
  cadeia de mipmaps maior que 1.
- Bytes 68–71 são ASCII `NVT3` em 2.070 arquivos; o dword em 72 é 0 em 1.540 e 1 em 530. `NVT3`
  por formato/dword72: ARGB32|0 1.347, ARGB32|1 447, DXT1|1 38, DXT5|0 193, DXT5|1 45.
- `src/Core/Formats/DdsImage.cpp` do UNI2-IM: `kHeaderBytes = 128`, `kReservedBytes = 44` (`:29`);
  `ReadSize :134-143` verifica `DDS `, tamanho ≥ 128, altura em +12 e largura em +16; `DecodePlain
  :317-333` exige 32 bpp em +88; `Decode :335+` lê flags em +80 e FourCC em +84 e suporta apenas
  ARGB32 não comprimido mais DXT1/DXT5. Nunca lê os bytes reservados 68–71 nem o dword 72; seu
  escritor `Header()` emite 44 bytes reservados zero em 32–75 (`:152-180`).
- Os 911 payloads de atlas PAT (E-011) também têm cabeçalhos `DDS ` válidos; o validador de
  extração PAT permanece inalterado. Nenhum parser de DDS solto foi adicionado ao kit.

**Confiança:** CONFIRMED (este projeto) para contagens de cabeçalho/payload e leitura da fonte;
**UNKNOWN** para o significado de `NVT3`/dword 72, uso de mipmaps em runtime e decodificação de
pixels. Todos os 15 arquivos soltos com mipmaps são assets de UI/sistema/pasta de idioma, não
texturas de palco.

---

## E-017 — Levantamento `fbxex` de palcos e verificação binário-vs-JSON (2026-12-30)

Escopo: todos os 29 diretórios de palco contendo `bg.fbx.bin` (`bg001`–`bg028` e `bg090`;
229.909.212 B, mín. 549.192, máx. 16.314.292) e seus 29 arquivos `bg.fbx.json` (400.797.525 B).
Análise somente leitura; nenhum dado de modelo/textura commitado.

- Todo `bg.fbx.bin` começa com magic `fbxex\0\0\0` seguido de 8 bytes zero (cabeçalho de 16 bytes
  `66627865780000000000000000000000` em 29/29), contém 4 blocos e não tem bytes à direita; todos os
  29 analisam sem problemas.
- Totais agregados: 691 texturas, 5.516 materiais, 6.634 nós, 6.634 registros de anime, 1.425.937
  quadros de anime, 1.600 registros multi-quadro, 5.325 malhas, 5.516 submalhas, 5.516 referências
  de material de submalha, 2.562.679 vértices, 3.455.685 índices e 93.772 floats de material (17
  por material). Tipos de nó: 0 = 1.309, 1 = 5.325. Modo blend: 0 = 3.868, 1 = 1.457. Flag alfa:
  0 = 5.299, 1 = 26. Presença de slot de material: 1,0 = 20.178, 0,0 = 1.886.
- A fonte do UNI2-IM define os 17 floats de material como `DiffuseColor[0..3]`,
  `AmbientColor[4..7]`, `SpecularColor[8..11]`, `EmissiveColor[12..15]` e `Shininess[16]`
  (`src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`, `FbxExReader.cpp:150-166`,
  `FbxExWriter.cpp:109-117`, `FbxExWriter.h:10,31-36`). Slots 3/7/11/15 contêm apenas 0,0/1,0;
  slots 0–2 variam de 0,0699782–1 (5.511 uns); 4–6 são 0 em 3.352 e 1 em 4; 8–10 são 0 em 4.178 e
  1 em 80; 12–14 são 0 em 5.483 com máx. 0,125193; slot 16 é 0 em 1.880 com máx. 50.
- Normais variam de 0–1,0000008619446286, cores 0–1, UVs −31,411–52,3398.
- 39 entradas de textura referenciam nomes que não estão presentes como arquivos de palco (incluindo
  dois nomes vazios em `bg010`/`bg025`); 204 referências de textura de material não são arquivos de
  palco (199 em `bg020`, 3 em `bg010`, 2 em `bg025`).
- Extensões de arquivo dos diretórios de palco: `.dds` 735 (DXT1 443, DXT5 270, DXT3 22), `.bin`
  29, `.json` 29, `.img` 81, `.pat` 4, `.txt` 5, `.png` 2, `.fbx` 7. As sete entradas `.fbx` são
  FBX ASCII (prefixo `; FBX 6.0` ou `; FBX 7.0`), não FBX binário Kaydara.
- Verificação binário-vs-JSON: contagens, ordem de blocos, nomes de textura, tipos de nó,
  histogramas de blend/alfa e listas de quadros por anime coincidem com o JSON em 29/29. Os hashes
  de valores de material diferem em 6 palcos (`bg010`, `bg013`, `bg014`, `bg019`, `bg023`, `bg028`)
  apenas porque o JSON armazena decimais arredondados enquanto o binário armazena float32;
  diferença absoluta máxima ≈3,6×10⁻⁸ (efetivamente iguais). Esta é uma comparação estrutural,
  **não** uma reconstrução independente byte a byte.

**Confiança:** CONFIRMED (este projeto) para concordância estrutural contêiner/JSON e nomes de
campos da fonte; **UNKNOWN** para comportamento de conversão/runtime. A afirmação da wiki do
UNI2-IM de "28 palcos distribuídos" e a reconstrução byte a byte permanecem não verificadas: 29
diretórios carregam `bg.fbx.bin`, incluindo `bg090`. Os metadados de registro permanecem `unknown`
sem ferramentas.

---

## E-018 — Todas as entradas `.img` e verificação de `StageArchive.cpp` (2026-12-30)

Escopo: todas as 84 entradas `.img` de arquivo (2.197.160 B; mín. 24, máx. 32.788), verificação
somente leitura de cabeçalho/payload.

- Todo arquivo começa com cinco i32 LE: `(0, 7, 2, dword3, dword4)`. Histograma: `(4096,2)` ×54,
  `(4096,1)` ×26, `(1,1)` ×2, `(1,2)` ×2. O tamanho do payload `20 + dword3 * dword4 * 4` coincide
  em 84/84.
- 28 diretórios contêm `.img`: 81 arquivos em 27 diretórios de palco (três por palco:
  `stage_bokashi_alpha.img`, `stage_color.img`, `stage_specular.img`, 28 ocorrências de cada nome);
  `bg027` e `bg028` têm `bg.fbx.bin` mas nenhum `.img`. `bg\bg65535` tem 3 entradas `.img` e nenhum
  `bg.fbx.bin`/`bg.fbx.json`: `stage_bokashi_alpha.img` 24 B `(1,1)`, `stage_color.img` 32.788 B
  `(4096,2)`, `stage_specular.img` 28 B `(1,2)`.
- `src/Game/Stages/StageArchive.cpp:67-72` do UNI2-IM lista o magic de `.img`
  `"\0\0\0\0\x07\0\0\0"` (comprimento 8), verificado por `MagicFor :101-112` e `MagicOk
  :1879-1893`; `Take`/`MbtlSource :270-315`; `StageMbtlIndex.inc` lista três arquivos `.img` por
  palco.

**Confiança:** CONFIRMED (este projeto) para layout de cabeçalho, equação de payload e contagens;
**UNKNOWN** para o significado em runtime dos dois dwords de tamanho, interpretação de pixels e uso
pela engine. Nenhum parser é adicionado ao kit.

---

## E-019 — Levantamento `.ha6` e varredura direcionada de `CgImage.cpp` (2026-12-30)

Escopo: todas as 143 entradas `.ha6` (18.944.168 B; mín. 14.304, máx. 664.080), varredura
somente leitura de cabeçalho/tags brutas; nenhum dado de personagem ou script reproduzido.

- Extensões como armazenadas: `HA6` 2, `ha6` 141. Todas as 143 têm hashes SHA-256 únicos.
  Famílias: `data` 3 arquivos (515.293 B), `edit_chr` 28 (405.640), `csel_chr` 28 (447.968), `chr`
  28 (14.346.605), `chr_temp` 28 (2.731.498), `ava_chr` 28 (497.164).
- Todas as 143 compartilham um prefixo exato de 49 bytes: ASCII `Hantei6DataFile` (15 bytes) + 17
  bytes NUL até o deslocamento 32, `_STR` + u32 LE 1000 em 32–40, `PSTR` + u32 0 em 40–48, seguido
  do byte `P`.
- Presença de tags em bytes brutos (varredura de substring, não uma gramática): todas as 143 contêm
  `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED`; `AFOF` 142;
  `ASSM` 116, `AFF1` 116, `ASVX` 71, `AFD3` 62, `HRNM` 60, `FSNH` 60, `HRNS` 57, `AFJC` 57,
  `AFJH` 57. Todos os 28 arquivos `edit_chr` contêm `PSTR`, `AFGX` e `AFOF`.
- `src/Game/Customize/CgImage.cpp:380-459` do UNI2-IM varre bytes de `edit_chrNNN.ha6` em busca de
  `PSTR` (pula 8 bytes), `AFGX` (pula 16 bytes, lê três campos i32) e `AFOF` (pula 12 bytes, lê
  dois valores i32 de deslocamento). `PatchLibrary.cpp:25-37,270`, `PatchDigest.cpp:14`,
  `AddedCharacters.cpp:18` e `ModLayout.cpp:18` também referenciam caminhos `.ha6`.

**Confiança:** CONFIRMED (este projeto) para bytes de prefixo, contagens de família e presença bruta
de tags; **UNKNOWN** para a gramática completa, significados de campos, outras tags e comportamento
em runtime. O registro permanece `unknown` sem parser/ferramentas.

---

## E-020 — Levantamento `.wav`, listas de áudio e varredura de tokens de `uni2.exe` (2026-12-30)

Escopo: todas as 11.907 entradas `.wav` (4.641.533.038 B), os arquivos de lista de áudio e uma
varredura de substring ASCII/UTF-16LE em `uni2.exe` (6.921.216 B, SHA-256
`0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`). Nenhum dado de áudio ou
string do jogo além de tokens de tag é reproduzido.

- Todos os 11.907 arquivos são RIFF/WAVE com `riff_size + 8 == file size`; tag PCM 1, 48.000 Hz,
  16 bits, tamanho de `fmt ` 16; mono 11.891, estéreo 16; fórmula de block-align coincide em
  11.907/11.907; chunks de dados pares; 0 erros. Sequências de chunks: `fmt+data` 11.873;
  `fmt+data+LIST+id3 ` 17; `fmt+data+LIST+iXML` 16; `fmt+data+_PMX+DISP` 1. Chunk de dados é o
  último em 11.873 e não é o último em 34. Bytes de dados 4.640.988.498; quadros totais
  2.318.613.765; duração total 48.304,453 s.
- Diretórios de topo: `se\battle_se` 5.499 arquivos / 730.889.750 B / 7.592,137 s; `se\talk` 2.253
  / 2.521.775.546 B / 26.267,463 s; `se\normal_se` 2.117 / 290.940.878 B / 3.009,049 s;
  `se\gallery` 677 / 180.510.522 B / 1.880,008 s; `se\winner_message` 578 / 736.835.246 B /
  7.675,102 s; `se\mainmenu_se` 470 / 57.536.244 B / 599,12 s; `se\chat_se` 112 / 25.424.356 B /
  264,786 s; `se\charaselect_se` 85 / 40.217.034 B / 418,888 s; `se\rannyuu_dst` 60 / 34.570.052 B
  / 360,077 s; `se\continue_se` 56 / 22.833.410 B / 237,822 s (soma 11.907).
- Listas de áudio: 28 listas de personagem contêm 9.972 linhas, 84 chamadas `Path.append(` (3 por
  arquivo, todas com `Status.resize`) e 5.791 atributos `file=`; `se\normal_se_list.txt` tem 229
  linhas, 0 chamadas `Path.append(`, 3 atributos `file=` e 11 linhas de comentário. Totais
  combinados: 10.201 linhas e 5.794 atributos `file=`. Contagens agregadas de `Bgm\bgm.txt` estão
  em E-013 (conteúdo não citado).
- Fonte UNI2-IM: `src/Game/Audio/SeList.cpp:12-15` define `Path.append(`, `file=`, `path=` e `};`;
  `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`;
  `AudioFile.cpp:517-536,617-663`; `ModFiles.cpp:413-431,524-531`.
- Ocorrências de tokens ASCII em `uni2.exe`: `Hantei6DataFile` 1, `_STR` 4, `PSTR` 1, `PTT2` 1,
  `PDS2` 1, `AFST` 3, `AFGX` 1, `AFOF` 1, `AFED` 1, `AFJC` 1, `AFJH` 1, `AFD3` 1, `AFF1` 1,
  `ASSM` 3, `ASVX` 1, `ASED` 2, `HRNS` 5, `HRNM` 5, `FSNH` 3, `FEND` 3, `PAniDataFile` 1,
  `PPTP`/`PPTE`/`PGTE`/`PPSS`/`PPUV`/`PANA`/`PRAS` 1 cada, `stage_specular.img` 1,
  `stage_bokashi_alpha.img` 1, `fbxex` 5, `BMP Cutter3` 1, `RIFF` 2, `chr%03d` 16. Nenhuma
  ocorrência ASCII para `PENDPSTR`, `FSTR`, `NVT3`, `stage_color.img`, `bg.fbx.json`, `bg.fbx.bin`,
  `DDS `, `BasePals`, `BaseData.HA6`, `edit_chr`; todas as contagens UTF-16LE foram 0. A presença de
  tokens é apenas evidência de string no binário, não prova de comportamento em runtime; ausência
  nesta varredura não é prova de ausência no binário.

**Confiança:** CONFIRMED (este projeto) para estatísticas de contêiner/fluxo, contagens de listas e
contagens de tokens; **UNKNOWN** para regras de substituição em runtime, metadados de loop,
mixagem/decodificação e uso pela engine. Nenhum parser de áudio é adicionado.

---

## E-021 — Verificação Linux 0.4.0, testes e fallback de ambiente (2026-12-30)

Escopo: host Linux, Python 3.13.5, `uni2-mod-doc` 0.4.0, jogo instalado `d/` em
`/home/mrwest/.local/share/Steam/steamapps/common/UNDER NIGHT IN-BIRTH II Sys Celes/d`. Nenhum
arquivo do jogo foi escrito; a sessão do jogo não foi tocada.

- Suíte de testes: **38 testes no total** = 35 testes sintéticos/repositório + 3 testes opt-in com
  jogo real. Sem `UNI2_GAME_DIR`: 35 passam, 3 pulam. Com `UNI2_GAME_DIR` definido: 38 passam, 0
  pulam. Nova cobertura: campos PAT sintéticos opcionais `PANA`/`PRAS`/`PPTE`/`PGTE`; PATs de
  borda reais (`edit_chr024.pat`, `csel_chr007.pat`/`ava_chr007.pat` idênticos byte a byte,
  `edit_chr027.pat`); CLI `archive scan`/`extract-path` com `UNI2_GAME_DIR` e erro de variável
  ausente (saída 2); fallback de ambiente de MCP `archive_scan`/`archive_extract_path` e erro de
  ferramenta por variável ausente.
- Verificações do repositório: `python -m uni2_mod_doc docs check --root .` → `docs check OK`;
  `registry validate --root .` → `registry OK`; `python -m compileall -q src examples` passou.
- Fumaça de CLI/exemplo: `archive scan --json` com `d_dir` omitido e `UNI2_GAME_DIR` definido
  coincidiu com o resultado de caminho explícito (27 índices, 1.126 pastas, 20.188 entradas, 0
  erros); `examples/inspect_installation.py` rodou com `UNI2_GAME_DIR`; variável ausente produziu
  erro claro/saída 2. Variáveis de ambiente são lidas apenas do ambiente do processo; `.env` é
  ignorado pelo git e nunca carregado automaticamente pelo kit.
- Fumaça MCP stdio: o handshake de `mcp serve` relata 0.4.0 e 15 ferramentas; `archive_scan` real
  retorna 27 índices, 1.126 pastas, 20.188 entradas com 0 erros; `docs_check` e `registry_validate`
  passam; chamadas com `d_dir` omitido funcionam com `UNI2_GAME_DIR`.
- Invariante somente leitura: a listagem de `d/` (111 arquivos de topo; `name<TAB>size<TAB>mtime_ns`
  ordenados mais LF final) teve hash antes e depois dos levantamentos e testes 0.4.0 de
  `e518ec586144bd9fcdf0357a895918194756eab67582227ce058833c61b0bde3` (inalterado).
- A verificação Windows da 0.4.0 não foi reexecutada: as checagens 0.3.0 de suíte/CLI/MCP sob
  Python 3.13.5 do Windows via Wine 10 continuam registradas em E-008/E-009; o interpretador Wine
  não estava presente nesta passagem. Windows nativo, clientes MCP com GUI e runtime do UNI2-IM no
  jogo não foram testados.

**Confiança:** CONFIRMED (este projeto) para a suíte Linux, verificações do repositório, fumaças de
CLI/exemplo/MCP e listagem somente leitura inalterada; comportamento Windows nativo e no jogo
permanecem UNTESTED.

---

## Experimentos pendentes

Registrados em [open-questions.md](open-questions.md). O trabalho restante exige testes
controlados de runtime/no jogo (semântica de sprite/parte, aceitação de reconstrução PAT,
substituição de áudio, reprodução de replay, mapeamento de slot de `.pal`) ou trabalho mais
profundo de parser (censo de frequência de tags desconhecidas, gramática completa de `.ha6`, corpo
de `.lst`, semântica de runtime de `.img`, semântica de `NVT3`/dword-72, reconstrução independente
de `fbxex`).
