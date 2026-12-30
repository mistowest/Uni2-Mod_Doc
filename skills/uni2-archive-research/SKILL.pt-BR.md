---
name: uni2-archive-research
description: Inspecionar índices de arquivo d/ de UNDER NIGHT IN-BIRTH II Sys:Celes e extrair entradas individuais somente leitura. Use ao localizar arquivos do jogo, validar índices de d/, planejar File Mods do UNI2-IM ou investigar o conteúdo de arquivos sem modificar a instalação.
---

# Pesquisa de arquivos do UNI2

Use esta skill para inspecionar um diretório `d/` de Sys:Celes e extrair uma única entrada para
pesquisa. Todas as operações são somente leitura em relação ao jogo; a extração grava apenas em um
caminho de saída explícito.

## Regras

- Nunca edite, renomeie nem apague nada no diretório do jogo. Execute a extração para um diretório
  temporário fora do repositório.
- Nunca faça commit de arquivos extraídos (`.pat`, `.dds`, `.wav`, `.ha6`, `.pal`, `.dat`, `.fbx`,
  etc.); o repositório rejeita extensões de assets do jogo. Registre hashes e contagens em vez disso.
- Extração não é reconstrução. Não afirme que um recurso extraído ou editado pode ser carregado pelo
  jogo; verifique
  [a matriz de prontidão de reconstrução](../../docs/pt-BR/reconstruction/readiness-matrix.md).
- Relate achados de índice com o caminho exato, contagens e quaisquer erros/avisos. Um índice inválido
  não é evidência utilizável.

## Fluxo de trabalho

1. **Localize `d/`**. É o diretório contendo os índices de arquivo do jogo e os arquivos
   referenciados, não a raiz do jogo. Não adivinhe: pergunte o caminho ao usuário se estiver incerto.
   A CLI, o exemplo e as ferramentas de arquivo do MCP aceitam `UNI2_GAME_DIR` (veja `.env.example`)
   quando `d_dir` é omitido; um caminho explícito o sobrescreve. O kit nunca carrega `.env`
   automaticamente, então carregue-o no shell ou no ambiente do servidor MCP.
2. **Escaneie os índices** com a ferramenta MCP `archive_scan` (`{"include_indexes": true}`, com
   `d_dir` opcional quando `UNI2_GAME_DIR` está definido) ou a CLI:
   ```bash
   # After setting UNI2_GAME_DIR (or pass "<game>/d" as the first argument)
   PYTHONPATH=src python3 -m uni2_mod_doc archive scan --indexes
   ```
   Verifique `indexes_found == indexes_valid`, `errors == []`, contagens de pastas/entradas e tamanhos
   de registro de entrada (a instalação verificada usa registros de 80 bytes).
3. **Inspecione um índice** com `archive_index_info`, depois liste pastas com `archive_list_folders` e
   entradas com `archive_list_entries`. Ambas as ferramentas de listagem são paginadas: `limit` tem
   padrão 200 (máx. 1000); use `offset` para paginar. O filtro de pasta é exato e não diferencia
   maiúsculas/minúsculas; `/` é aceito.
4. **Encontre um caminho virtual** como `grpdat\System\sys_combo00.pat` listando a pasta. Quando o
   mesmo caminho pode existir em vários índices, identifique o arquivo de índice específico e use a
   CLI `archive extract <index_file> <folder> <file> <output>` para seleção determinística.
   `archive_extract_path` busca índices válidos em ordem de nome de arquivo e escolhe a primeira
   correspondência.
5. **Extraia para um diretório temporário** com `archive_extract_path` ou:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc archive extract-path \
     "grpdat/System/sys_combo00.pat" "/tmp/uni2-research/sys_combo00.pat"
   ```
   `d_dir` é omitido aqui porque `UNI2_GAME_DIR` está definido; passe-o explicitamente para
   sobrescrever. Saídas existentes são recusadas a menos que `force=true`; nunca force sobre um
   arquivo de origem. Verifique o `bytes_written` relatado e o SHA-256.
6. **Encaminhe por conteúdo**. Para arquivos `.pat` use a skill `uni2-pat-inspection`. Para outras
   extensões, relate apenas o que foi verificado; layouts de `.ha6`, `.pal`, `fbxex`, áudio e replay
   não são analisados por este kit.

## Mapa de referência

- [Formato do índice de arquivo de dados](../../docs/pt-BR/formats/data-archive-index.md) — cabeçalho,
  pasta, registros de entrada e regras de validação.
- [Estrutura do jogo](../../docs/pt-BR/game-structure/README.md) — inventário observado de `d/` e
  layout de arquivos.
- [Guia de extração](../../docs/pt-BR/extraction/README.md) — comandos CLI e MCP, comportamento de
  segurança e higiene de saída.
- [File Mods do UNI2-IM](../../docs/pt-BR/improvement-mod/file-mods.md) — como caminhos virtuais e
  camadas de substituição se relacionam a mods (contexto de integração, não um escritor).
- [Servidor MCP](../../docs/pt-BR/mcp/README.md) e
  [solução de problemas](../../docs/pt-BR/troubleshooting/README.md) — configuração de ferramentas e
  erros comuns.
