# Solução de problemas

Problemas comuns com o kit `uni2-mod-doc`, seu servidor MCP local e Agent Skills, verificações de
repositório e integração com o UNI2-IM. Cada entrada separa o que é **CONFIRMED** a partir da fonte ou
do código deste projeto de problemas de runtime que **não** foram reproduzidos no Windows aqui.

## Kit e repositório

### `python3 -m uni2_mod_doc` diz "No module named uni2_mod_doc"

O pacote vive sob `src/`. Defina `PYTHONPATH=src` ou instale-o:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc --version
# or
python3 -m pip install -e .
uni2-mod-doc --version
```

Exige Python 3.11 ou mais recente; não há dependências de terceiros.

### `archive scan` encontra 0 índices

Passe o diretório **`d/` do jogo**, não a raiz do jogo, ou configure `UNI2_GAME_DIR`:

```bash
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
# or copy .env.example to .env, set UNI2_GAME_DIR, source it, then:
uni2-mod-doc archive scan
```

O scanner só olha arquivos regulares diretamente no diretório que você passa ou que a variável de
ambiente fornece. Arquivos menores que 64 bytes ou maiores que 32 MiB, e arquivos que não satisfazem
as regras de cabeçalho/tamanho de índice, são contados como arquivos não índice pulados (CONFIRMED:
`src/uni2_mod_doc/archive.py`).

### `archive scan` diz `d/ directory not given`

Nem um argumento `d_dir` nem `UNI2_GAME_DIR` foi fornecido. Passe o diretório `d/` do jogo
explicitamente ou defina `UNI2_GAME_DIR` (copie `.env.example` para `.env`, edite-o e carregue-o com
`set -a; . ./.env; set +a`). O `.env` nunca é carregado automaticamente, e a CLI, o exemplo e as
ferramentas MCP de arquivo retornam erro quando nenhuma das duas fontes está presente.

### `archive extract` se recusa a sobrescrever

Saídas existentes são recusadas a menos que `--force` seja passado. A ferramenta também se recusa a
gravar sobre o arquivo de origem ou o índice mesmo com `--force`. Escolha um novo caminho de saída ou
passe `--force` somente ao substituir sua própria cópia temporária.

### `archive extract-path` diz que o caminho é inválido ou não encontrado

- O caminho virtual deve ser relativo e conter uma pasta e um nome de arquivo, por exemplo
  `grpdat/System/sys_combo00.pat`. `/` é normalizado para `\`.
- Caminhos absolutos, dois-pontos de unidade, caracteres de controle, segmentos vazios e segmentos
  `.`/`..` são rejeitados por design.
- A busca tenta primeiro o nome exato de pasta, depois o sufixo do nome de pasta, sem diferenciar
  maiúsculas/minúsculas (espelhando o UNI2-IM). Nosso `extract-path` busca índices válidos em ordem
  ordenada de nome de arquivo de índice e escolhe a primeira correspondência; ele não afirma reproduzir
  a ordem global de pastas do UNI2-IM entre arquivos.
- Rode `archive scan <d_dir> --indexes --json` para ver quais índices e pastas existem.

### `pat validate` relata erros

`pat validate` sai com código 1 quando existem problemas de nível erro. Códigos comuns:

- `missing_signature` / `file_too_short` (erros): o arquivo não começa com `PAniDataFile` ou é menor que
  o deslocamento do corpo `0x20`. Nosso parser verifica a assinatura no deslocamento 0 e espera `_END`;
  o próprio `PatReader.cpp` não verifica a assinatura.
- `missing_end_marker` / `trailing_bytes_after_end` (avisos): a varredura de topo parou sem ver `_END`,
  ou há bytes após `_END`. Eles são relatados no JSON de `pat inspect` e `pat validate`, mas por si só
  não fazem `pat validate` sair com código diferente de zero. Cabeçalhos truncados de
  pattern/part/atlas são erros (`pattern_header_truncated`, `pattern_name_truncated`,
  `part_name_truncated`, `atlas_data_outside_file`).
- `rle_incomplete` (erro) / `rle_stream_truncated` (aviso): o stream RLE terminou antes de `plainLen`
  bytes serem escritos, ou o comprimento declarado do stream ultrapassa o fim do arquivo;
  `atlas_data_outside_file` (erro) significa que o stream começa além do arquivo. `pat inspect` mostra
  `rle_complete`, `rle_written`, `rle_consumed`, `stream_bytes` e `plain_bytes`.
- `atlas_dds_header_invalid` (erro): um payload de atlas não começa com um cabeçalho `DDS ` de 128 bytes
  com `dwSize == 124`.
- `atlas_dds_dimension_mismatch` / `atlas_dds_size_mismatch` (avisos): as dimensões do cabeçalho DDS ou
  o comprimento do payload discordam do cabeçalho do atlas.

`pat inspect` sempre sai com 0 e imprime problemas; use `pat validate` para saída diferente de zero em
erros. Verifique a severidade do problema na saída ou no JSON, não apenas a presença de um problema.

### `pat extract-dds` se recusa a rodar ou não extrai nada

- Recusa documentos com qualquer problema de nível erro. Rode `pat validate` primeiro.
- Atlas com formato não suportado (qualquer coisa além de DXT1, DXT5 ou numérico 21/22/23/25/26) ou
  payload vazio não produz DDS e é relatado em `skipped`.
- Saídas `.dds` existentes são recusadas a menos que `--force`. Use um diretório de saída novo sob
  `/tmp` ou `%TEMP%`.
- Arquivos `.dds` extraídos são assets do jogo. Não os coloque neste repositório; `docs check` rejeita
  arquivos `.dds`.

### `docs check` falha com `forbidden_asset_extension`

Existe um arquivo com extensão de asset/binário (por exemplo `.pat`, `.dds`, `.wav`, `.png`, `.dll`,
`.zip`, `.dat`, `.d`) na árvore fora de diretórios de saída ignorados. Apague-o ou mova-o para fora do
repositório. A verificação é intencional; veja [SECURITY.md](../../../SECURITY.pt-BR.md).

### `docs check` falha com `broken_link`

Um link Markdown relativo aponta para um caminho que não existe. Âncoras (`#...`) e URLs externas
`http(s)://` são ignoradas. Observe que spans de código e blocos de código são removidos antes da
verificação de links.

### `registry validate` falha

Verifique que `schemas/resource-formats/registry.json` e cada JSON de metadados concordam em `id`,
`name`, `confidence` e `spec`/`specification`, que `reconstruction_implied` é `false`, que nenhuma flag
`write`/`reconstruct` é verdadeira, e que o `tooling` do registro é não vazio exatamente quando uma flag
de ferramenta dos metadados é verdadeira. Veja [formats/README.md](../formats/README.md).

### O cliente MCP não consegue iniciar ou conectar ao `uni2-mod-doc`

- `mcp serve` é um processo **stdio**, não um servidor de rede: escreve mensagens de protocolo em stdout
  e lê JSON-RPC delimitado por nova linha de stdin, depois sai com EOF. Não há porta ou URL para
  conectar.
- Inicie-o com `PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root /path/to/Uni2-Mod_Doc` da raiz
  do repositório, ou instale o pacote (`pip install -e .`) e use
  `uni2-mod-doc mcp serve --root ...`. O `--root` deve apontar para um checkout contendo `docs/` e
  `schemas/resource-formats/` para as ferramentas de docs/registro; ferramentas de arquivo/PAT recebem
  caminhos explícitos.
- O servidor implementa o handshake clássico `initialize` (`2024-11-05`, `2025-03-26`, `2025-06-18`).
  Não implementa `server/discover` nem o rascunho 2026-07-28. Se um cliente sondar isso primeiro,
  configure o handshake clássico; para OpenCode V2 adicione `"protocol": "legacy"` à entrada do
  servidor em `mcp.servers`. Veja [Servidor MCP](../mcp/README.md) para configurações.
- Se você executar o servidor manualmente, lembre-se de que ele espera por entrada e não produz nada
  até receber uma linha; feche stdin (Ctrl-D) para pará-lo. Logs ou tracebacks vão apenas para stderr.

### A ferramenta MCP retorna `isError: true` ou um erro JSON-RPC

- `isError: true` é uma **falha esperada de execução da ferramenta**: arquivo ausente, `.pat` inválido
  que recusa extração de DDS, sobrescrita recusada (passe `force: true` somente para sua própria saída
  temporária), caminho inseguro, entrada grande demais ou um caminho de docs que não é um arquivo `.md`
  visível. O conteúdo de texto começa com `error:` e explica a causa.
- `-32602` (parâmetros inválidos) significa que o formato da requisição está errado: ferramenta
  desconhecida, argumento obrigatório ausente, argumento extra desconhecido, tipo errado ou inteiro fora
  da faixa. Verifique a tabela de ferramentas e limites em [Servidor MCP](../mcp/README.md).
- `-32002` significa um recurso `uni2://docs/...` / `uni2://skills/...` desconhecido, ausente ou
  excluído.
- `-32601` significa que o método não está implementado (por exemplo prompts ou completions); apenas
  `initialize`, `ping`, `tools/*` e `resources/*` são suportados.
- `pat_validate` e `registry_validate` retornam seus achados no payload JSON (`ok: false` e `issues`)
  com `isError: false`; uma validação falha não é uma falha de protocolo.

### `docs_read`, `docs_search` ou um recurso se comporta de forma inesperada

- Caminhos de `docs_read` são relativos ao repositório, devem terminar em `.md` e não podem ser
  absolutos, conter `..` ou apontar para diretórios ocultos ou `out/`, `extracted/`, `build/`, `dist/`.
  As leituras são limitadas a `max_bytes` (padrão 128 KiB, máximo 256 KiB) e relatam `truncated`.
- `docs_search` exige que **todo** termo separado por espaço apareça na **mesma linha** (sem diferenciar
  maiúsculas/minúsculas), retorna no máximo `limit` correspondências (padrão 10, máximo 50) e relata
  `total` e `truncated`. Use `path_prefix` para restringir a uma pasta como `docs/formats`.
- Recursos MCP cobrem apenas `docs/` e `skills/`. `resources/list` mostra as URIs exatas; use
  `resources/read` com uma delas em vez de construir um caminho.

### Uma Agent Skill não é descoberta pelo OpenCode

- IDs de skill vêm do caminho, não do `name` do frontmatter: `skills/uni2-pat-inspection/SKILL.md` tem
  ID `uni2-pat-inspection`. Os arquivos devem se chamar exatamente `SKILL.md` dentro do diretório da
  skill (ou ser um `.md` de nível raiz em uma fonte configurada).
- Um `description` ausente ou vazio impede o OpenCode de anunciar a skill. `docs check` exige `name`,
  `description` (≤1024 caracteres) e um corpo não vazio.
- O OpenCode resolve a entrada relativa `"./skills"` em `opencode.json` a partir do **diretório de
  trabalho ativo**, não do arquivo de configuração. Inicie o OpenCode na raiz do repositório ou use um
  caminho absoluto em uma configuração global. Verifique permissões de `skill` e procure uma fonte
  posterior sobrescrevendo o mesmo ID. Veja [Skills](../skills/README.md).

### `docs check` falha com erros de skill

A verificação exige `opencode.json`, `docs/mcp/README.md`, `docs/skills/README.md` e as quatro skills em
`REQUIRED_SKILLS`. Códigos típicos: `missing_skills_dir`, `missing_skill`, `missing_skill_manifest`,
`skill_id_invalid` (deve ser kebab-case em minúsculas, 1–64 caracteres), `skill_frontmatter_missing`
(deve começar com `---`), `skill_name_missing`, `skill_description_missing`,
`skill_description_too_long`, `skill_body_empty`. Corrija o arquivo `skills/<id>/SKILL.md` ou consulte
[Regras de autoria de skills](../skills/README.md).

### O teste do jogo real é pulado

`tests/test_real_game.py` só roda quando `UNI2_GAME_DIR` está definido para o diretório `d/` do jogo:

```bash
UNI2_GAME_DIR="/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" \
  PYTHONPATH=src python3 -m unittest tests.test_real_game -v
```

A mesma variável pode ser armazenada em `.env` (ignorado pelo git) e carregada antes da execução.
Os três testes opcionais são somente leitura, extraem arquivos `.pat` de amostra/casos extremos para
diretórios temporários e os apagam. Sem a variável, eles são pulados de forma limpa para que a CI
nunca precise de arquivos do jogo.

## Comportamento do UNI2-IM

Estes itens vêm da leitura da fonte do UNI2-IM no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`; veja
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md). Sintomas de runtime no Windows
não foram reproduzidos aqui.

### Um módulo habilitado por um add-on não está ativo

- A ativação de módulos acontece antes do congelamento na inicialização. Habilitar um add-on após o
  lançamento exige reinício para a ativação de módulo.
- A ativação de add-on é em memória: não grava `Modules.ini`. Verifique o valor `[Modules]` do próprio
  módulo em `UNI2-IM\Config\Modules.ini`.
- Tokens de módulo desconhecidos são ignorados. Use uma das 14 chaves do catálogo; nomes internos de
  enum como `Id_Training` não são aceitos.
- O modo streamer suprime `Music`, `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`,
  `CharacterArt` e `ModPacks` no congelamento, mesmo se solicitados por um add-on.
- Instalações limpas e configurações reparadas podem ter padrões diferentes (todos os 14 ligados vs. 7
  ligados/7 desligados); não presuma que um `Modules.ini` reparado coincide com um limpo (D-10).

### Desativar um add-on não desligou seu módulo

`AddonManager::SetEnabled` atualiza a configuração e recarrega Lua quando aplicável, mas não reescreve
`Modules.ini` nem limpa flags congeladas; desativar um add-on com módulos define a necessidade de
reinício (D-05). Após reiniciar, o módulo segue `Modules.ini` a menos que outro add-on habilitado o
solicite.

### Um asset na lista `Assets = ...` de um add-on não é carregado

`Assets` em `addon.ini` é apenas armazenado e exibido; nenhum consumidor o lê (D-04). Coloque arquivos
na pasta convencional (`BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`) dentro de um add-on
habilitado. Consumidores de assets armazenam em cache ou escaneiam uma vez por processo, então reinicie
após alterar assets.

### Mudanças de shader em um add-on não surtem efeito

A pasta `Shaders/` de um add-on é apenas uma semente. `ShaderPack::InstallBundled` copia arquivos para
`UNI2-IM\Shaders` uma vez por stamp de versão e nunca sobrescreve arquivos existentes. Edite arquivos em
`UNI2-IM\Shaders` ou remova/renomeie a cópia instalada, depois reinicie.

### Um add-on nativo não carrega

Caminhos de falha confirmados na fonte (`src/Addons/AddonManager.cpp:976-1013`):

- O caminho da DLL escapa da pasta do add-on ou é absoluto (`AddonPaths::ResolveContained` rejeita).
- `LoadLibraryA` falha (arquitetura errada, dependência ausente, arquivo corrompido). O jogo é x86; a
  DLL deve ser x86 de 32 bits.
- O export `UNI2_AddonInit` está ausente, ou a função retorna `false`.
- `addon.ini` não tem uma seção `[Addon]` legível ou não tem chave `Native`/`Dll`.
- O add-on está desativado em `Config\Addons.ini`.
- Se `Entry` e `Native` forem declarados, a carga nativa acontece somente se a entrada Lua carregou com
  sucesso.

Observe que o loader não pré-verifica a versão da API; o add-on deve inspecionar `host->apiVersion`
por conta própria. A fonte diz versão 7; o exemplo v2 do guia está obsoleto (D-01).

### Instalar a partir de um repositório GitHub falha

Instalações GitHub exigem que a release mais recente exponha um `addon-manifest.json` analisável (ou
fallback `manifest.json`) e um asset ZIP de release. Não há fallback de branch/zipball da `main` (D-06).
Publique uma release com o manifesto e o ZIP. URLs diretas e links do Google Drive exigem um ZIP e
sempre mostram o aviso de download sem assinatura e confirmação (D-11).

### `repo.txt` / atualizações de add-on se comportam de forma inesperada

- A verificação no jogo inicia quando o diretório do jogo tem um `repo.txt` não vazio ou quando
  `[Mod] CheckAddonUpdates` (padrão `1`) está habilitado e pelo menos um add-on está instalado.
- `repo.txt` aceita `owner/repo`, URLs GitHub e links diretos; comentários começam com `#` ou `;`. O
  parser aceita URLs diretas `http://`, mas os caminhos de instalação exigem HTTPS, então entradas
  HTTP simples são efetivamente inutilizáveis.
- O loader mescla `repo.txt` do diretório do jogo e do diretório do loader; a verificação no jogo lê
  apenas o diretório do jogo.
- A comparação de versões é numérica até quatro inteiros ou comparação de tag sem diferenciar
  maiúsculas/minúsculas, não semver completo com ordenação de pré-release. Uma versão/tag remota não
  vazia pode ser tratada como atualização.
- A extração de atualização copia sobre o alvo sem apagar arquivos obsoletos; add-ons puramente Lua
  podem recarregar, outros precisam de reinício.
- Checksums ausentes/malformados em instalações normais de add-on avisam e pedem confirmação;
  divergências falham. A inicialização oficial de assets aborta em qualquer aviso de inspeção.

### Verificação de atualização ou expectativas de privacidade

A lista de rede do README do UNI2-IM está incompleta (D-09). A fonte mostra atividade de rede para
atualizações do núcleo, verificações de atualização de add-ons (`CheckAddonUpdates` padrão `1`),
sincronização de `repo.txt`, downloads de catálogo/manifesto/ícone/ZIP do loader e `UpdateOnStart`
opcional. Nenhuma telemetria foi encontrada no código auditado, mas esta é uma auditoria de fonte, não
uma captura de rede. Não há assinatura de código; o SHA-256 é verificado contra manifestos buscados por
HTTPS/GitHub.

### Segurança geral

- O UNI2-IM é uma modificação de jogo com hooks e execução nativa/Lua; não há sandbox. Mantenha backups
  e teste em uma cópia se possível.
- Nunca edite arquivos de `d/` diretamente para pesquisa. Use extração para um diretório temporário e
  deixe a instalação somente leitura.
- Veja [SECURITY.md](../../../SECURITY.pt-BR.md) para relatar vulnerabilidades de ferramentas.

## Ainda com problemas?

Verifique [research/open-questions.md](../research/open-questions.md) para desconhecidos conhecidos,
depois abra uma issue com o comando exato, a versão da ferramenta, a versão do Python e a saída. Não anexe
assets do jogo ou arquivos extraídos; hashes e contagens são suficientes.
