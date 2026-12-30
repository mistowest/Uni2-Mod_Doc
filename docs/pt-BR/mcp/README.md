# Servidor MCP

**Status (desde 0.2.0; Python do Windows sob Wine verificado na 0.3.0; fallback `UNI2_GAME_DIR` na 0.4.0):**
`uni2-mod-doc mcp serve` executa um servidor local do Model Context Protocol, somente biblioteca
padrão, sobre stdio. Ele expõe apenas capacidades que já existem no kit somente leitura: varredura,
listagem e extração de arquivos, inspeção/validação de PAT e extração de DDS, inspeção/validação de
registro e ferramentas de documentação do repositório.

Ele **não** adiciona novo conhecimento de formato nem qualquer capacidade de escrita/reconstrução. As
mesmas limitações da CLI se aplicam; veja
[prontidão de reconstrução](../reconstruction/readiness-matrix.md).

## Executando

Da raiz do repositório:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

Após `pip install -e .`, use `uni2-mod-doc mcp serve --root /path/to/Uni2-Mod_Doc`. Use `--root` para
apontar as ferramentas de documentação e registro para um checkout deste repositório. As ferramentas
de arquivo e PAT recebem caminhos explícitos de arquivo/diretório em seus argumentos, então funcionam
mesmo quando `--root` aponta para outro lugar.

`archive_scan` e `archive_extract_path` aceitam `d_dir` omitido e recorrem ao `UNI2_GAME_DIR` do
processo do servidor (documentado em `.env.example`); um argumento `d_dir` explícito o sobrescreve.
`.env` não é carregado automaticamente — carregue-o no ambiente que inicia o servidor. As demais
ferramentas de arquivo ainda recebem um caminho explícito de arquivo de índice.

O servidor fala JSON-RPC 2.0 delimitado por nova linha sobre stdin/stdout (o transporte stdio do MCP).
Diagnósticos, se houver, vão para stderr; stdout carrega apenas mensagens de protocolo. Não tem
listener de rede e não realiza requisições de rede. Feche stdin (EOF) para pará-lo.

### Exemplo no OpenCode V2

Configuração de projeto ou global (`opencode.jsonc`) usando o checkout do repositório:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": [
          "python3",
          "-m",
          "uni2_mod_doc",
          "mcp",
          "serve",
          "--root",
          "/path/to/Uni2-Mod_Doc"
        ],
        "environment": {
          "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src"
        },
        "protocol": "legacy"
      }
    }
  }
}
```

`protocol: "legacy"` é opcional: pula a sondagem mais nova `server/discover` e usa o handshake
clássico `initialize` descrito abaixo. As ferramentas são expostas sob nomes como
`uni2_mod_doc_archive_scan` (ou agrupadas sob `tools.uni2_mod_doc` no Modo Código).

### Exemplo genérico de cliente stdio

A maioria dos clientes MCP aceita uma configuração de comando/args/env como:

```json
{
  "mcpServers": {
    "uni2-mod-doc": {
      "command": "python3",
      "args": ["-m", "uni2_mod_doc", "mcp", "serve", "--root", "/path/to/Uni2-Mod_Doc"],
      "env": {
        "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src"
      }
    }
  }
}
```

Se o pacote estiver instalado, `command` pode ser `"uni2-mod-doc"` com
`args: ["mcp", "serve", "--root", "..."]`.

## Suporte de protocolo

- **Transporte:** stdio, um objeto JSON UTF-8 por linha, sem novas linhas embutidas. Mensagens maiores
  que 2 MiB são rejeitadas com um erro JSON-RPC.
- **Handshake:** requisição clássica `initialize`, `notifications/initialized`, `ping`, depois operação
  normal. As revisões de protocolo suportadas são `2024-11-05`, `2025-03-26` e `2025-06-18`; um
  cliente que pede uma revisão suportada recebe essa revisão de volta, caso contrário o servidor
  responde `2025-06-18`.
- **Capacidades anunciadas:** `tools` (lista estática) e `resources` (lista estática, sem
  assinaturas). Não há capacidades de `prompts`, `completions`, `logging`, `sampling` ou `elicitation`.
  O fluxo mais novo `server/discover` / 2026-07-28 não está implementado.
- **Identidade do servidor:** `serverInfo.name` é `uni2-mod-doc`; `serverInfo.version` coincide com a
  versão do pacote.
- **Erros:** métodos desconhecidos retornam JSON-RPC `-32601`; requisições malformadas `-32600`;
  parâmetros inválidos ou ferramentas desconhecidas `-32602`; falhas de parsing `-32700`; URIs de
  recurso desconhecidas `-32002`. Falhas esperadas de execução de ferramenta (arquivo ausente,
  sobrescrita recusada, PAT inválido para extração) retornam um resultado normal com `isError: true` e
  uma mensagem de texto. Ferramentas de validação como `pat_validate` retornam seus achados no payload
  JSON em vez de um erro de protocolo.
- **Saída das ferramentas:** cada resultado bem-sucedido tem um item de conteúdo `text` contendo JSON
  formatado. As respostas são determinísticas para as mesmas entradas e arquivos.

### Teste de fumaça manual

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"shell","version":"0"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' |
  PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

## Ferramentas

Quinze ferramentas são expostas. Treze são somente leitura; as duas ferramentas de extração gravam
arquivos apenas em caminhos explícitos fornecidos pelo chamador. Anotações marcam ferramentas somente
leitura com `readOnlyHint: true`; ferramentas de extração anunciam `readOnlyHint: false` e
`destructiveHint: true` porque `force` pode substituir uma saída existente.

| Ferramenta | Acesso | O que faz | Limites / notas |
|---|---|---|---|
| `archive_scan` | somente leitura | Varre e valida cada índice em um diretório `d/` do jogo; resumos opcionais por índice. | `d_dir` usa `UNI2_GAME_DIR` por padrão; o padrão omite detalhe por índice. Retorna `ok`, contagens, tamanhos de entrada, erros, avisos. |
| `archive_index_info` | somente leitura | Inspeciona um arquivo de índice, seu arquivo referenciado e limites de entrada. | Resumo mais `valid` e `issues`. |
| `archive_list_folders` | somente leitura | Lista pastas em um índice com contagens declaradas e campos desconhecidos. | `limit` 1–1000 (padrão 200), `offset` ≥ 0. |
| `archive_list_entries` | somente leitura | Lista entradas em um índice, opcionalmente filtradas por pasta exata (sem diferenciar maiúsculas/minúsculas). | `limit` 1–1000 (padrão 200), `offset` ≥ 0; retorna `total` e `truncated`. |
| `archive_extract_path` | grava arquivo de saída | Extrai uma entrada por caminho virtual de `d/` para um arquivo de saída explícito. | `d_dir` usa `UNI2_GAME_DIR` por padrão; recusa saída existente a menos que `force=true`; recusa sobrescrever o arquivo de origem; retorna SHA-256. |
| `pat_inspect` | somente leitura | Resumo estrutural de PAT: contagens, atlas, conclusão de RLE, metadados DDS, problemas. | `include_details=false` por padrão; detalhes limitados por `max_items` 1–500 (padrão 50) com totais/flags de truncamento. |
| `pat_validate` | somente leitura | Valida estrutura de PAT, conclusão de RLE e cabeçalhos DDS. | Retorna `ok`, contagens, problemas; erros são dados do payload. |
| `pat_extract_dds` | grava arquivos de saída | Valida um PAT e grava payloads DDS de atlas em `output_dir` com nomes saneados. | Recusa PATs com erros e arquivos `.dds` existentes a menos que `force=true`. |
| `registry_list` | somente leitura | Lista formatos registrados com confiança, ferramentas, spec e resumo. | Usa `--root` do servidor. |
| `registry_get` | somente leitura | Retorna uma entrada de registro e metadados completos (evidência, limites, flags). | `id` de `registry_list`. |
| `registry_validate` | somente leitura | Valida consistência/contratos de registro e metadados. | Retorna `ok` e problemas. |
| `docs_list` | somente leitura | Lista arquivos Markdown visíveis com tamanhos em bytes. | `path_prefix` relativo opcional; caminhos ocultos/build/saída excluídos. |
| `docs_search` | somente leitura | Busca de linhas sem diferenciar maiúsculas/minúsculas; todos os termos devem aparecer na mesma linha. | `query` 1–200 caracteres; `limit` 1–50 (padrão 10); retorna `total`/`truncated`. |
| `docs_read` | somente leitura | Lê um arquivo Markdown do repositório por caminho relativo. | `max_bytes` 256–262144 (padrão 131072); rejeita caminhos não `.md`, ocultos, excluídos ou que escapam. |
| `docs_check` | somente leitura | Executa verificações de arquivos/seções obrigatórios do repositório, skills, links, registro e higiene de assets. | Retorna `ok` e problemas. |

Os esquemas de entrada das ferramentas usam `additionalProperties: false`; argumentos desconhecidos ou
com tipo errado são rejeitados com JSON-RPC `-32602`. Todos os argumentos de caminho aceitam caminhos
absolutos ou relativos como interpretados pelo processo do servidor; o chamador é responsável pelas
permissões. Ferramentas de extração nunca modificam a instalação do jogo e nunca apagam arquivos não
relacionados.

## Recursos

O servidor expõe recursos Markdown somente leitura para clientes que suportam recursos MCP:

| Prefixo de URI | Conteúdo |
|---|---|
| `uni2://docs/...` | Arquivos sob `docs/` na raiz de repositório configurada, incluindo os espelhos `pt-BR/` e `es/`. |
| `uni2://skills/...` | Arquivos sob `skills/` na raiz de repositório configurada, incluindo cópias de referência localizadas. |

Exemplos: `uni2://docs/README.md`, `uni2://docs/pt-BR/README.md`,
`uni2://docs/es/formats/panidatafile-pat.md`,
`uni2://skills/uni2-pat-inspection/SKILL.md`.

`resources/list` retorna URI, nome relativo ao repositório, tipo MIME `text/markdown` e tamanho em
bytes para cada arquivo. `resources/read` retorna um item de conteúdo `text` (até 262.144 bytes) e
rejeita caminhos fora desses diretórios, arquivos não Markdown e arquivos ausentes com `-32002`.
`resources/templates/list` retorna uma lista vazia; não há assinaturas de recursos. Skills também estão
disponíveis como arquivos locais de skill comuns (veja [Skills](../skills/README.md)); o servidor MCP
não reivindica a extensão `io.modelcontextprotocol/skills`.

## Segurança e limitações

- **Apenas confiança local.** Não há autenticação, autorização ou isolamento multiusuário. Qualquer
  processo local que possa iniciar o servidor pode chamar suas ferramentas com os direitos da conta que
  o executa. Trate-o como uma CLI local.
- **Não é uma sandbox.** Leituras/gravações de arquivo usam permissões normais do SO e as verificações
  de caminho do kit. Nunca aponte a extração para o diretório do jogo ou do repositório; use um
  diretório temporário.
- **Assets ficam fora do repositório.** Arquivos `.pat`/`.dds` extraídos são dados de jogo protegidos
  por direitos autorais. `docs check` e a política do repositório rejeitam extensões de assets.
- **Sem reconstrução.** Nenhuma ferramenta grava arquivos ou arquivos PAT, codifica RLE, decodifica
  pixels, modifica o jogo ou o UNI2-IM, executa add-ons ou acessa a rede.
- **Testado no Wine (0.3.0), não no Windows nativo nem no jogo.** A suíte de 0.3.0, a CLI e este
  servidor MCP stdio passaram com Python 3.13.5 do Windows via Wine 10 (E-008), incluindo um
  `archive_scan` com o jogo real; as adições PAT/MCP/fallback de ambiente de 0.4.0 foram verificadas no
  Linux (E-021). Windows nativo, clientes MCP com GUI e comportamento do runtime/add-ons do UNI2-IM no
  jogo não foram testados aqui.
- **Ferramentas de documentação/registro precisam de `--root`.** Se o pacote estiver instalado fora de
  um checkout do repositório, aponte `--root` para um checkout contendo `docs/` e
  `schemas/resource-formats/`.

## Testes

`tests/test_mcp.py` inicia o servidor real sobre stdio como subprocesso e verifica o handshake
`initialize`, `ping`, listagens de ferramentas/recursos, erros de protocolo e argumento, leitura de
recursos e rejeição de travessia, fallback de `UNI2_GAME_DIR` (e seu erro de variável ausente), e
chamadas ponta a ponta de cada classe de ferramenta contra fixtures sintéticos de arquivo/PAT e este
repositório. Nenhum SDK MCP de terceiros é exigido; a matriz de CI roda os testes em Python 3.11, 3.12
e 3.13 no Linux. Os mesmos testes, mais um teste de fumaça MCP que inicia `mcp serve` e varre o `d/`
real, também foram executados com Python 3.13.5 do Windows sob Wine 10 (E-008).

## Veja também

- [Guia de skills](../skills/README.md)
- [Guia de extração](../extraction/README.md)
- [Solução de problemas](../troubleshooting/README.md)
- [Arquitetura do projeto](../introduction/project-architecture.md)
- [Política de segurança](../../../SECURITY.pt-BR.md)
