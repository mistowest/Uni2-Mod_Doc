---
name: uni2-mod-doc-contributor
description: Contribuir com documentação respaldada por evidências, metadados de registro, ferramentas, ferramentas MCP ou skills para o repositório Uni2-Mod_Doc. Use ao modificar este repositório, adicionar um formato ou achado de pesquisa, ou executar suas verificações; exige rótulos de confiança, citações de fonte, higiene de assets e testes.
---

# Fluxo de trabalho do contribuidor do Uni2-Mod_Doc

Use esta skill ao alterar o próprio repositório Uni2-Mod_Doc: docs, registro de formatos, código de
CLI/biblioteca, ferramentas do servidor MCP, skills, testes ou CI.

## Regras não negociáveis

- **Evidência em vez de suposições.** Rotule afirmações como CONFIRMED, STRONGLY SUPPORTED,
  EXPERIMENTAL, UNKNOWN ou UNSUPPORTED e cite a fonte (arquivo do jogo, caminho e linha do UNI2-IM no
  commit fixado, ou um experimento). Leia
  [research-methodology.md](../../docs/pt-BR/research/research-methodology.md).
- **Nunca afirme que extração é reconstrução.** Nenhuma ferramenta/afirmação de escritor/reconstrução
  sem passar pelos portões de
  [readiness-matrix.md](../../docs/pt-BR/reconstruction/readiness-matrix.md) e registrar evidência em
  [evidence-log.md](../../docs/pt-BR/research/evidence-log.md).
- **Sem assets do jogo ou código GPL.** Não faça commit de `.pat`, `.dds`, `.wav`, `.ha6`, `.pal`,
  `.fbx`, `.exe`, `.dll`, `.zip`, `.dat`, `.d`, imagens ou dados extraídos, e não copie fonte GPL do
  UNI2-IM para este repositório MIT. Use fixtures sintéticas e mantenha amostras extraídas em `/tmp`
  ou `%TEMP%`.
- **Respeite o contrato do registro.** Todo arquivo de metadados de formato precisa de evidência,
  limites, `reconstruction_implied: false` e flags de ferramenta correspondentes às entradas do
  registro; veja [CONTRIBUTING.pt-BR.md](../../CONTRIBUTING.pt-BR.md) e
  [SECURITY.pt-BR.md](../../SECURITY.pt-BR.md).
- **Registre discrepâncias** entre docs e fonte do UNI2-IM em
  [doc-source-discrepancies.md](../../docs/pt-BR/research/doc-source-discrepancies.md), e questões
  abertas em [open-questions.md](../../docs/pt-BR/research/open-questions.md).

## Fluxo de trabalho

1. **Inspecione o estado atual** (`git status`, docs/fonte/testes relevantes) e leia o registro de
   evidências. Não sobrescreva trabalho não relacionado.
2. **Adicione ou atualize evidências** antes de tirar conclusões. Para citações de fonte, verifique o
   commit fixado do UNI2-IM `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`; para observações do jogo,
   registre apenas contagens e hashes, nunca assets.
3. **Atualize o registro e a matriz de prontidão** se as capacidades de formato mudarem. Uma nova
   ferramenta MCP deve envolver uma função implementada e testada; nunca anuncie capacidades não
   implementadas.
4. **Adicione testes junto com a implementação**:
   - testes de biblioteca/CLI: `tests/test_*.py`, apenas `unittest` da biblioteca padrão;
   - verificações de jogo real devem ser opcionais via `UNI2_GAME_DIR` (veja `.env.example`) e pular
     de forma limpa;
   - mudanças no MCP precisam de testes de protocolo stdio em `tests/test_mcp.py`;
   - skills precisam de frontmatter/descrição válidos em `skills/<id>/SKILL.md` (verificado por
     `docs check`) e links relativos úteis.
5. **Execute todas as verificações** da raiz do repositório:
   ```bash
   PYTHONPATH=src python3 -m unittest discover -s tests -t . -v
   PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .
   PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .
   ```
   Opcionalmente faça source de `.env` com `UNI2_GAME_DIR` definido e execute os testes de jogo real
   ou `python3 examples/inspect_installation.py` sem repetir o caminho do jogo (um argumento de
   caminho explícito ainda funciona e sobrescreve a variável de ambiente).
6. **Documente as mudanças**: atualize as páginas afetadas em `docs/`, a skill relevante se o fluxo
   mudar, [CHANGELOG.pt-BR.md](../../CHANGELOG.pt-BR.md), [ROADMAP.pt-BR.md](../../ROADMAP.pt-BR.md)
   e o registro de evidências para novas execuções verificadas. Atualize as páginas de MCP/skills ao
   adicionar ferramentas ou skills: [servidor MCP](../../docs/pt-BR/mcp/README.md),
   [skills](../../docs/pt-BR/skills/README.md).

## Mapa de referência

- [Metodologia de pesquisa](../../docs/pt-BR/research/research-methodology.md)
- [Status da pesquisa](../../docs/pt-BR/research/research-status.md)
- [Registro de evidências](../../docs/pt-BR/research/evidence-log.md)
- [Guia do servidor MCP](../../docs/pt-BR/mcp/README.md)
- [Guia de skills](../../docs/pt-BR/skills/README.md)
- [Solução de problemas](../../docs/pt-BR/troubleshooting/README.md)
