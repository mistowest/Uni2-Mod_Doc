# Registro de evidências

Registro datado dos experimentos por trás das afirmações CONFIRMED e STRONGLY SUPPORTED deste
repositório. As entradas são identificadas por hash; saídas extraídas nunca são commitadas. Caminhos
como `/tmp/opencode/verify` são diretórios de trabalho temporários na máquina de pesquisa.

Ambiente: host Linux, Python 3.13.5, `uni2-mod-doc` 0.1.0 (E-001–E-006) / 0.2.0 (E-007–E-008) /
0.3.0 (E-009), fonte do UNI2-IM no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4),
instalação Steam do app `2076010`.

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
  laço quebra; `count` é limitado ao espaço restante.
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
  com sucesso em Python 3.11, 3.12 e 3.13 (suíte de testes, validação de registro, `docs check` e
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

## Experimentos pendentes

Registrados em [open-questions.md](open-questions.md). O próximo experimento planejado é um censo de
tags somente leitura em todas as 591 entradas `.pat` (apenas contagens agregadas), seguido de
verificação independente da descrição do contêiner `fbxex` na wiki do UNI2-IM.
