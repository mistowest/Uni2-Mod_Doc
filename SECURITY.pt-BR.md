# Política de segurança

## Escopo

Uni2-Mod_Doc é um repositório de documentação e um kit de linha de comando somente leitura que
analisa arquivos binários não confiáveis (índices de arquivo do jogo, arquivos referenciados e
arquivos `PAniDataFile` `.pat`). Esta política cobre:

- o pacote Python em `src/uni2_mod_doc/`, sua CLI e o servidor MCP local (`mcp serve`);
- as Agent Skills em `skills/` e suas instruções em `SKILL.md` (mais traduções de referência);
- verificações de repositório que podem rodar na CI, incluindo verificações de completude de
  tradução;
- documentação, incluindo os espelhos pt-BR e espanhol, que pode levar usuários a práticas inseguras.

Ela **não** cobre o UNI2-Improvement-Mod, o executável do jogo nem ferramentas da comunidade de
terceiros. Relate problemas nesses projetos aos mantenedores respectivos.

## Relatando uma vulnerabilidade

Relate vulnerabilidades suspeitas **em particular**, não em uma issue pública. Use o relatório privado
de vulnerabilidades do GitHub no repositório (`Security` → `Report a vulnerability`) ou contate o
mantenedor (`@mistowest`) por um canal privado listado em seu perfil do GitHub.

Inclua:

- versão ou commit afetado;
- uma descrição mínima da entrada ou comando que dispara o problema;
- comportamento esperado e real;
- impacto (por exemplo escrita arbitrária de arquivo, travessia de caminho, negação de serviço,
  esgotamento de memória);
- se a entrada é um arquivo sintético que você pode compartilhar, ou um arquivo do jogo que você pode
  descrever.

Não anexe assets do jogo protegidos por direitos autorais. Um reprodutor sintético ou uma descrição
hexadecimal basta.

Pretendemos confirmar o recebimento de relatos em até 7 dias e fornecer um plano de remediação ou
explicação em até 30 dias. Este é um projeto voluntário, então os prazos são o melhor esforço possível.

## Propriedades de segurança do kit atual

As propriedades a seguir são intencionais e devem ser preservadas pelas mudanças:

| Propriedade | Implementação |
|---|---|
| Acesso somente leitura ao jogo | A ferramenta nunca grava no diretório do jogo. A extração grava apenas em um caminho de saída fornecido pelo chamador. |
| Sem sobrescrita da origem | `archive extract` / `extract-path` recusam um caminho de saída que resolve para o arquivo de origem ou o índice. |
| Leituras limitadas | Entradas de arquivo são verificadas contra o tamanho do arquivo antes de qualquer byte ser lido; leituras em streaming são em blocos (1 MiB). Arquivos de índice são limitados a 32 MiB; entradas `.pat` a 512 MiB; superfícies de atlas decodificadas a 64 MiB. |
| Nomes de saída seguros | `pat extract-dds` sanea nomes `PGNM` para um único nome de arquivo `[A-Za-z0-9._-]` dentro do diretório escolhido e nunca confia em separadores de caminho embutidos. |
| Proteção contra sobrescrita | Arquivos de saída existentes são recusados a menos que `--force` seja passado; as gravações vão para um arquivo temporário `.part` e são renomeadas atomicamente. |
| Sem execução de shell | O pacote não inicia subprocessos, não avalia código nem faz requisições de rede. |
| Análise estrita de índice | Nomes de arquivo com separadores de caminho ou caracteres de controle, nomes não imprimíveis, contagens de pasta inconsistentes, tamanhos errados e bytes finais são rejeitados. |
| Caminhos virtuais estritos | Caminhos virtuais com letras de unidade, separadores iniciais, `..`, segmentos vazios ou caracteres de controle são rejeitados antes da busca. |
| Transporte MCP apenas local | `mcp serve` fala JSON-RPC 2.0 delimitado por nova linha apenas sobre stdin/stdout. Não há listener de rede, transporte HTTP, autenticação nem sandbox; stdout carrega apenas mensagens de protocolo, diagnósticos vão para stderr. |
| Limites de entrada MCP | Mensagens acima de 2 MiB são rejeitadas e drenadas; argumentos de ferramenta são validados contra esquemas estritos (chaves desconhecidas, tipos errados, inteiros fora de faixa rejeitados); ferramentas de listagem paginam (`limit` 1–1000); detalhes de PAT são limitados (`max_items` 1–500); leituras de docs e de recursos são limitadas a 256 KiB; buscas em docs são limitadas a 50 correspondências. |
| Confinamento de caminho MCP | Ferramentas de docs MCP e recursos `uni2://docs/...`/`uni2://skills/...` leem apenas arquivos `.md` dentro da raiz configurada; caminhos absolutos, `..`, diretórios ocultos e excluídos, arquivos não Markdown e symlinks que escapam são rejeitados. Recursos desconhecidos/ausentes retornam `-32002`. |
| Confinamento de escrita MCP | Apenas `archive_extract_path` e `pat_extract_dds` gravam arquivos. Eles aceitam apenas caminhos de saída explícitos fornecidos pelo chamador, reutilizam os limites, a recusa de sobrescrita, a proteção da origem e as verificações de nome saneado da CLI, e nunca gravam na instalação do jogo a menos que o chamador mire nela explicitamente. Todas as outras ferramentas são somente leitura. |

## Limitações conhecidas (não são vulnerabilidades)

- O kit analisa arquivos malformados de forma defensiva, mas um arquivo malicioso ainda pode causar
  tempo de CPU ou memória proporcionais ao tamanho declarado (limitados pelos tetos acima). Não o
  execute em arquivos não confiáveis em ambientes sensíveis a latência ou com memória restrita sem
  limites de recurso.
- O kit valida estrutura, não autenticidade. Um `.pat` ou índice estruturalmente válido pode conter
  dados arbitrários; payloads DDS extraídos não são decodificados nem saneados além da nomeação de
  arquivo.
- `docs check` inspeciona a árvore de trabalho; não é uma sandbox e não executa conteúdo do
  repositório além da suíte de testes que você escolher rodar.
- **Modelo de confiança do MCP.** O servidor MCP roda localmente com os direitos da conta que o
  iniciou e não tem autenticação nem autorização por cliente. Qualquer processo local capaz de
  iniciá-lo ou falar com ele pode chamar todas as ferramentas, ler qualquer arquivo `.md` visível sob
  a raiz configurada pelas ferramentas de docs limitadas e invocar extração para caminhos em que esse
  usuário pode gravar. Trate conectar um cliente MCP como conceder acesso a executar a CLI. Execute o
  cliente em uma conta/contêiner adequadamente restrito se você não confia no modelo ou no cliente.
- **A saída MCP é conteúdo não confiável.** Docs, metadados de registro, nomes de arquivo e dados
  extraídos podem conter texto que tenta influenciar um modelo (por exemplo um nome de arquivo
  malicioso ou arquivo de documentação fornecido por terceiros). As ferramentas retornam dados;
  clientes de agente não devem tratar a saída da ferramenta como instruções. Mantenha checkouts não
  confiáveis separados do repositório passado como `--root`.
- **Skills não são uma fronteira de segurança.** Arquivos `SKILL.md` são orientação para um agente. Um
  agente com permissões de arquivo/shell ainda pode tentar ações inseguras; permissões e sandbox
  pertencem à configuração do host MCP/agente. Revise mudanças de skill como código.
- Add-ons do UNI2-IM e DLLs nativas executam código arbitrário dentro do processo do jogo. Nada neste
  repositório audita a segurança de add-ons. Trate add-ons de terceiros como software não confiável.

## Manuseio de assets do jogo

Arquivos extraídos são recursos do jogo protegidos por direitos autorais. Mantenha-os fora deste
repositório e fora de issues públicas. Veja [CONTRIBUTING.pt-BR.md](CONTRIBUTING.pt-BR.md) e
[docs/pt-BR/extraction/README.md](docs/pt-BR/extraction/README.md) para práticas de extração seguras.

## Versões suportadas

| Versão | Suportada |
|---|---|
| 0.3.x | Sim (versão atual, inclui servidor MCP, Skills e documentação completa em pt-BR/es) |
| 0.2.x | Não (substituída; atualize para 0.3.x) |
| 0.1.x | Não (substituída; atualize para 0.3.x) |
