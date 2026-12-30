# Contribuindo com o Uni2-Mod_Doc

Obrigado por ajudar a melhorar a base de evidências para modding de UNDER NIGHT IN-BIRTH II
Sys:Celes. Este projeto valoriza **evidência rastreável em vez de volume**: uma descoberta pequena e
reproduzível vale mais que uma grande afirmação não verificada.

## Regras fundamentais

1. **Nunca faça commit de assets do jogo.** Isso inclui arquivos extraídos de arquivos de `d/`,
   arquivos `.pat`, texturas `.dds`, áudio, `.ha6`, `.pal`, `.fbx`, capturas de tela contendo arte do
   jogo ou binários modificados do jogo. Os testes devem usar fixtures sintéticas construídas em
   código. `uni2-mod-doc docs check` rejeita arquivos com extensões de asset ou binário.
2. **Mantenha as instalações do jogo somente leitura.** Scripts de pesquisa não devem gravar no
   diretório do jogo, modificar `d/` nem substituir executáveis. Extraia para um diretório temporário
   fora do repositório.
3. **Respeite as licenças e não copie código GPL.** O UNI2-IM é GPL-3.0. Este repositório é MIT.
   Você pode ler o código-fonte do UNI2-IM para entender e citar comportamento (caminho + linha +
   commit), mas não copie seu código, comentários, tabelas ou assets para este repositório.
   Ferramentas da comunidade são pistas, a menos que sua licença seja confirmada e compatível;
   pergunte antes de importar qualquer coisa.
4. **Rotule a confiança e separe as fontes.** Cada afirmação técnica precisa de um dos rótulos abaixo
   e deve declarar se vem do **jogo**, do **UNI2-IM** (código-fonte ou sua documentação), de
   ferramentas/wikis da **comunidade** ou dos **experimentos deste projeto**. A documentação do
   próprio UNI2-IM é uma afirmação a verificar, não uma prova.
5. **Nunca afirme que extração implica reconstrução.** Não descreva um leitor ou extrator como
   evidência de que um escritor, repacker, importador ou substituição em runtime funciona. Se a
   reconstrução não foi testada, diga isso.
6. **Sem andaimes vazios.** Não adicione scripts, diretórios, ferramentas MCP, skills, esquemas ou
   comandos que não tenham uma implementação funcionando e testada por trás.

## Rótulos de confiança

| Rótulo | Use quando |
|---|---|
| **CONFIRMED** | Verificado diretamente contra arquivos do jogo instalado e/ou código-fonte primário, com evidência reproduzível registrada no repositório. |
| **STRONGLY SUPPORTED** | Múltiplas observações independentes ou fontes primárias concordam, mas nem toda variante foi verificada. |
| **EXPERIMENTAL** | Observado em uma amostra limitada ou inferido de evidência parcial; ferramentas e docs devem sinalizar isso. |
| **UNKNOWN** | A existência é conhecida, mas o layout ou a semântica não foram verificados aqui. |
| **UNSUPPORTED** | Afirmado em outro lugar, mas sem suporte de evidência disponível para este projeto. |

As definições autoritativas estão em
[schemas/resource-formats/registry.json](schemas/resource-formats/registry.json) e
[docs/pt-BR/research/research-methodology.md](docs/pt-BR/research/research-methodology.md).

## Requisitos de evidência

Para uma afirmação de formato nova ou alterada, inclua:

- **O que foi observado:** nomes de arquivo, tamanhos e hashes SHA-256 das entradas examinadas.
- **Como foi observado:** o comando ou código mínimo usado e a versão da ferramenta.
- **O que a fonte primária diz:** caminho e números de linha do UNI2-IM em um commit nomeado, ou o
  arquivo de documentação e linhas.
- **Limites:** o que você *não* verificou (outros arquivos, variantes, plataformas, versões do jogo).
- **Uma verificação reproduzível:** um teste sintético se o layout puder ser modelado, ou um teste
  opcional de jogo se precisar da instalação real.

Registre experimentos em [docs/pt-BR/research/evidence-log.md](docs/pt-BR/research/evidence-log.md) e
atualize [docs/pt-BR/research/research-status.md](docs/pt-BR/research/research-status.md) quando uma
pergunta for resolvida ou aberta.

## Adicionar ou alterar um formato no registro

1. Edite `schemas/resource-formats/registry.json` (versão 1 do esquema).
2. Adicione ou atualize o JSON de metadados por formato ao lado dele. Chaves obrigatórias: `id`,
   `name`, `category`, `confidence`, `summary`, `specification`, `tooling`, `evidence`, `limits`,
   `reconstruction_implied`.
3. Escreva a especificação em `docs/formats/`. Todo caminho `spec` no registro deve existir.
4. `reconstruction_implied` deve ser `false`. A linha 0.x não suporta flags de ferramenta `write` ou
   `reconstruct`; não as defina como `true` sem um escritor implementado e testado e uma revisão de
   design separada.
5. O `tooling` do registro deve concordar com os metadados: lista de ferramentas não vazia quando
   qualquer flag de ferramenta dos metadados for `true`, vazia quando nenhuma for.
6. Execute `uni2-mod-doc registry validate --root .` e `uni2-mod-doc docs check --root .`.

## Fluxo de trabalho de desenvolvimento

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -t . -v
uni2-mod-doc docs check --root .
uni2-mod-doc registry validate --root .

# Optional: copy .env.example to .env, set UNI2_GAME_DIR to the game's d/ directory,
# source it explicitly (set -a; . ./.env; set +a), then run real-game/CLI/MCP checks
# without repeating the path. Never commit .env.
```

- Versões de Python suportadas: 3.11, 3.12, 3.13. Use apenas a biblioteca padrão; a CI não instala
  pacotes de terceiros.
- Mantenha ferramentas somente leitura como somente leitura. Novos caminhos de extração devem validar
  limites, recusar sobrescritas sem uma flag de força explícita, sanear nomes de saída e gravar via
  arquivo temporário.
- Adicione testes para cada mudança de comportamento. Use fixtures sintéticas em
  `tests/fixtures.py`.
- Mudanças no MCP precisam de testes de protocolo stdio em `tests/test_mcp.py`; mudanças em skills
  são verificadas por `docs check` e `tests/test_skills.py`; mudanças de tradução são verificadas por
  `docs check` e `tests/test_translations.py`.
- Testes dependentes do jogo são opcionais: defina `UNI2_GAME_DIR` para o diretório `d/` do jogo
  para habilitá-los (veja `.env.example` e `tests/test_real_game.py`). Eles devem ser pulados de
  forma limpa quando a variável não estiver definida. CLI `archive scan`/`archive extract-path`, o
  exemplo e as ferramentas de arquivo do MCP recorrem à mesma variável quando `d_dir` é omitido;
  caminhos explícitos ainda a sobrescrevem.
- Mantenha links de documentação relativos e válidos; `docs check` verifica links internos e
  traduções completas em pt-BR/espanhol. Toda mudança em doc inglês precisa de atualizações
  correspondentes nos espelhos.

## Servidor MCP e skills

- **Ferramentas MCP devem envolver funções já implementadas e testadas.** Não exponha uma operação de
  formato via MCP antes de ela existir na biblioteca e ter testes. Mantenha os esquemas de ferramenta
  estritos (`additionalProperties: false`), limites explícitos e anotações precisas: ferramentas
  somente leitura usam `readOnlyHint: true`; ferramentas de extração que podem gravar ou substituir
  arquivos não devem.
- Falhas de execução de ferramenta (arquivo ausente, sobrescrita recusada, PAT inválido) são
  retornadas como resultados normais de ferramenta com `isError: true`; argumentos inválidos/
  ferramentas desconhecidas retornam JSON-RPC `-32602`. Mantenha o laço stdio limpo: stdout é apenas
  protocolo, diagnósticos vão para stderr.
- Adicione ou estenda testes de subprocesso em `tests/test_mcp.py` para cada ferramenta, recurso ou
  regra de argumento nova/alterada, incluindo casos negativos (travessia, recusa de sobrescrita,
  erros de tipo/faixa). Atualize [docs/pt-BR/mcp/README.md](docs/pt-BR/mcp/README.md) e a
  contagem/descrição de ferramentas nos READMEs.
- **Skills** ficam em `skills/<id>/SKILL.md`; os IDs são kebab-case em minúsculas, 1–64 caracteres, e
  correspondem ao nome do diretório. Comece com frontmatter contendo `name` e um `description` de
  linha única (no máximo 1024 caracteres). As instruções devem ser acionáveis, nomear os comandos
  MCP/CLI e linkar para docs existentes com caminhos relativos. Nunca inclua assets do jogo, código
  GPL, segredos ou instruções para contornar verificações de segurança. Cada skill também exige
  cópias de referência traduzidas `SKILL.pt-BR.md` e `SKILL.es.md` das instruções (mantendo os mesmos
  links relativos válidos a partir do diretório da skill).
- Só adicione uma skill quando ela codificar um fluxo de trabalho verificado; atualize
  [docs/pt-BR/skills/README.md](docs/pt-BR/skills/README.md) e `REQUIRED_SKILLS` em
  `src/uni2_mod_doc/checks.py` quando o conjunto esperado mudar. Adicione ou atualize testes em
  `tests/test_skills.py`.
- Skills são instruções simples, não permissões. Mantenha o `opencode.json` do repositório
  (`"skills": ["./skills"]`) e mencione que outros clientes podem apontar para o mesmo diretório.

## Estilo de documentação

- A documentação primária é em **inglês**. Cada página em `docs/` exige um espelho em português do
  Brasil em `docs/pt-BR/` e um espelho em espanhol em `docs/es/`; os documentos de política da raiz
  (`CONTRIBUTING`, `SECURITY`, `ROADMAP`, `CHANGELOG`) têm espelhos `*.pt-BR.md` e `*.es.md`, os
  READMEs usam `README.pt-BR.md`/`README.es.md`, e cada skill tem `SKILL.pt-BR.md`/`SKILL.es.md`. O
  inglês continua autoritativo se uma tradução atrasar ou entrar em conflito. `docs check` verifica
  presença, não vacuidade, texto não idêntico, ausência de traduções órfãs e resolução de links; a
  precisão semântica ainda exige revisão humana.
- Nas traduções, mantenha títulos, blocos de código, comandos, caminhos de arquivo, hashes,
  identificadores e rótulos de confiança (`CONFIRMED`, `STRONGLY SUPPORTED`, `EXPERIMENTAL`,
  `UNKNOWN`, `UNSUPPORTED`) intactos. Adapte links para arquivos de política localizados da raiz
  quando apropriado (por exemplo `../../CONTRIBUTING.pt-BR.md` a partir de uma página pt-BR) e
  mantenha todo link relativo válido.
- Cite a fonte do UNI2-IM como `src/Path/File.cpp:line` no commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, a menos que esteja documentando outro commit (diga
  qual).
- Cite a documentação do UNI2-IM explicitamente como `MODDING_GUIDE.md` ou `wiki/<Page>.md`, e
  rotule-a como afirmação documental.
- Prefira tabelas e seções curtas. Declare os limites diretamente abaixo da afirmação que eles
  qualificam.
- Não cole conteúdos de arquivos do jogo, código descompilado longo ou grandes tabelas de dados
  extraídos.

## Relatando discrepâncias entre documentação e fonte

Se o guia ou a wiki do UNI2-IM divergir de sua fonte, adicione uma entrada em
[docs/pt-BR/research/doc-source-discrepancies.md](docs/pt-BR/research/doc-source-discrepancies.md) com
ambos os lados e números de linha, e corrija as páginas afetadas aqui. Não escolha um lado em
silêncio.

## Pull requests

- Mantenha as mudanças focadas e descreva a evidência por trás delas.
- Anote os comandos que você executou e seus resultados.
- Para mudanças de documentação, atualize a página em inglês e ambos os espelhos localizados na mesma
  mudança; execute `docs check` e a suíte de testes.
- Confirme que nenhum asset do jogo ou saída extraída está em stage (`git status`).
- Ao contribuir, você concorda que suas mudanças são licenciadas sob a [licença MIT](LICENSE) do
  repositório.

## Dúvidas e segurança

- Abra uma issue para perguntas de pesquisa ou lacunas de documentação.
- Relate comportamento de extração inseguro, travessia de caminho ou bypasses de validação em
  particular, conforme descrito em [SECURITY.pt-BR.md](SECURITY.pt-BR.md).
