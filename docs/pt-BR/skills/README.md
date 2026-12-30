# Skills

**Status (desde 0.2.0; traduções de referência em 0.3.0; orientação de `UNI2_GAME_DIR` em 0.4.0):** o repositório distribui quatro Agent
Skills locais em [`skills/`](../../../skills). Elas codificam fluxos de trabalho apoiados pela
implementação verificada em modo somente leitura: pesquisa de arquivos, inspeção de PAT, referência
de add-ons do UNI2-IM e contribuição para este repositório. Nenhuma skill promete reconstrução,
testes de runtime de add-ons ou capacidades que não existem.

Skills são instruções Markdown simples (`SKILL.md`) carregadas sob demanda por um agente. Elas não
executam código, não concedem permissões e não substituem as ferramentas: cada skill nomeia as
ferramentas MCP correspondentes e os comandos CLI.

## Skills disponíveis

| ID da skill | Use para | Capacidades apoiadas na fonte |
|---|---|---|
| [`uni2-archive-research`](../../../skills/uni2-archive-research/SKILL.pt-BR.md) | Localizar, validar e extrair entradas de um diretório `d/`; planejar a colocação de File Mods do UNI2-IM. | `archive scan/info/list/extract/extract-path` (fallback de ambiente via `UNI2_GAME_DIR`), MCP `archive_*`, docs do formato de índice. |
| [`uni2-pat-inspection`](../../../skills/uni2-pat-inspection/SKILL.pt-BR.md) | Inspeção estrutural de `.pat`, validação, resumo RLE/DDS e extração temporária de DDS. | `pat inspect/validate/extract-dds`, MCP `pat_*`, docs de PAT/DDS. |
| [`uni2-improvement-mod-addons`](../../../skills/uni2-improvement-mod-addons/SKILL.pt-BR.md) | Responder perguntas sobre manifesto/módulo/Lua/nativo/asset-pack/distribuição do UNI2-IM e orientar a autoria de add-ons. | Docs do UNI2-IM verificados na fonte e fixados no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, registro de discrepâncias. |
| [`uni2-mod-doc-contributor`](../../../skills/uni2-mod-doc-contributor/SKILL.pt-BR.md) | Alterar este repositório: evidências, registro, docs, testes, ferramentas MCP, skills. | Metodologia de pesquisa, contrato do registro, verificações/testes, evidence log. |

Cada diretório de skill também contém cópias de referência em português do Brasil e espanhol
(`SKILL.pt-BR.md`, `SKILL.es.md`) para leitores humanos; o carregador de agentes lê o `SKILL.md`
canônico (em inglês). `docs check` exige os dois arquivos traduzidos e verifica seus links.
As mesmas skills são descritas na documentação localizada:
[Português (Brasil)](README.md) e [Español](../../es/skills/README.md).

## Descoberta e instalação

O [`opencode.json`](../../../opencode.json) do repositório registra o diretório canônico `skills/`
para o OpenCode:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["./skills"]
}
```

O OpenCode V2 resolve esse caminho relativo `./skills` a partir do **diretório de trabalho ativo do
OpenCode**, não do arquivo de configuração; portanto, inicie o OpenCode na raiz do repositório ou
use um caminho absoluto em uma configuração global. Outros clientes de Agent Skills que procuram em
`.claude/skills`, `.agents/skills` ou em um diretório configurado podem copiar ou criar links
simbólicos para as pastas `skills/<id>` nesses locais. A forma de diretório é usada para que cada
skill possa referenciar docs do repositório por caminhos relativos.

Os IDs das skills são derivados do caminho, kebab-case em minúsculas e sensível a maiúsculas
(por exemplo `uni2-pat-inspection`). O frontmatter contém `name` e `description` para exibição e
correspondência automática de relevância; `docs check` exige ambos os campos, instruções não vazias
e IDs de diretório válidos.

## Usar uma skill com o servidor MCP

1. Conecte o servidor MCP local descrito em [docs/mcp/README.md](../mcp/README.md).
2. Deixe o agente carregar a skill relevante pelo ID ou mencione-a explicitamente.
3. A skill informa ao agente quais ferramentas MCP chamar e qual página de documentação fundamenta
   cada afirmação. Se o MCP estiver indisponível, ela recorre aos comandos CLI equivalentes do
   `uni2-mod-doc` a partir da raiz do repositório.

O servidor MCP também lista o Markdown das skills como recursos somente leitura em
`uni2://skills/<id>/SKILL.md`, para que clientes sem descoberta local de skills possam lê-las.

## Regras de autoria

- Coloque uma skill em `skills/<id>/SKILL.md`; mantenha o ID em kebab-case minúsculo, com 1–64
  caracteres, alinhado ao nome do diretório.
- Comece com frontmatter contendo `name` e `description` de uma linha (descrição com no máximo 1024
  caracteres) que declare quando a skill deve ser usada.
- Mantenha as instruções acionáveis: regras, fluxo de trabalho, nomes de ferramentas, alternativas
  CLI, links de referência. Use links Markdown relativos para docs existentes; `docs check` os
  verifica.
- Descreva apenas capacidades verificadas e preserve os rótulos de confiança. Nunca inclua assets do
  jogo, dados extraídos, código GPL, segredos ou instruções para contornar verificações de
  segurança.
- Incentive diretórios temporários de extração e a exclusão dos assets extraídos. Não sugira editar
  a instalação do jogo, os arquivos `d/` ou configurações do UNI2-IM como parte de pesquisa em modo
  somente leitura.
- Adicione ou atualize testes quando uma skill adicionar um fluxo de trabalho que dependa de novas
  ferramentas; mantenha
  [docs/skills/README.md](README.md), [docs/mcp/README.md](../mcp/README.md) e os READMEs raiz
  sincronizados.

## Validação e limitações

`uni2-mod-doc docs check` executa as verificações de skills (`missing_skills_dir`, `missing_skill`,
`skill_id_invalid`, `skill_frontmatter_missing`, `skill_description_missing`,
`skill_body_empty`, `missing_skill_translation`, e códigos relacionados) junto com verificações de
links, completude de traduções e higiene de assets. `tests/test_skills.py` verifica as skills do
repositório, a configuração do OpenCode e a rejeição de skills malformadas pelo verificador.

Skills são orientação, não uma fronteira de segurança: um agente com acesso a arquivos ou shell
ainda pode tentar ações inseguras. Permissões e sandbox pertencem à configuração do MCP/cliente. O
comportamento em runtime e o desempenho de clientes de IA específicos não foram testados nesta
versão.

## Veja também

- [Servidor MCP](../mcp/README.md)
- [Metodologia de pesquisa](../research/research-methodology.md)
- [Contribuição](../../../CONTRIBUTING.pt-BR.md)
- [Política de segurança](../../../SECURITY.pt-BR.md)
