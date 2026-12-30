# Uni2-Mod_Doc

Base de conhecimento técnico baseada em evidências e ferramentas de pesquisa **somente leitura**
para modding de **UNDER NIGHT IN-BIRTH II Sys:Celes** (UNI2), construída a partir do comportamento
real do [UNI2-Improvement-Mod](https://github.com/Zanaylo/UNI2-Improvement-Mod) (UNI2-IM).

**Idiomas:** [English](README.md) · Português (Brasil) · [Español](README.es.md)

> **Status: versão 0.2.0.** Sobre a fundação 0.1.0, esta versão entrega um **servidor MCP** local
> via stdio e quatro **Agent Skills** que expõem apenas as capacidades verificadas e somente leitura
> descritas abaixo. O repositório documenta e valida o que foi verificado diretamente contra o jogo
> instalado e o código-fonte do UNI2-IM. Ainda **não há** escritor, patcher, repacker, conversor de
> modelos, compilador de animação nem distribuição de assets do jogo. Veja [ROADMAP.md](ROADMAP.md)
> e [docs/research/research-status.md](docs/research/research-status.md).

## O que é este projeto

- Uma **base de documentação primeiro**, na qual cada afirmação técnica tem um rótulo de confiança
  explícito e uma fonte rastreável (caminho e linha no código-fonte, ou experimento registrado).
- Um **kit Python somente leitura** (`uni2-mod-doc`, apenas biblioteca padrão) que valida índices
  de arquivo de `d/`, lista e extrai entradas individuais, inspeciona estruturalmente arquivos
  `PAniDataFile` (`.pat`), decodifica os streams RLE dos atlas, extrai os payloads DDS e verifica o
  registro de formatos e a documentação do repositório.
- Um **registro de formatos de recurso** (`schemas/resource-formats/`) que separa o que está
  confirmado daquilo que apenas se sabe existir.
- Um **servidor MCP** (Model Context Protocol) local (`uni2-mod-doc mcp serve`) e quatro
  **Agent Skills** em `skills/` para pesquisa de arquivos, inspeção de PAT, referência de add-ons
  do UNI2-IM e contribuição com este repositório. Eles envolvem as mesmas operações somente
  leitura já testadas; não adicionam formatos novos nem capacidades de reconstrução.

## O que este projeto ainda não é

- **Não** é um mod loader nem substitui o UNI2-IM. O UNI2-IM é o alvo de integração em runtime e é
  licenciado em GPL-3.0; este repositório é um projeto MIT independente e não contém código do UNI2-IM.
- **Não** afirma que extração implica reconstrução. Extrair um DDS de um `.pat` ou um arquivo de um
  índice de `d/` não diz nada sobre o jogo aceitar uma versão modificada ou reconstruída em runtime.
- **Não** distribui assets do jogo, conteúdo extraído, texturas, áudio ou modelos convertidos. Toda
  saída de verificação fica fora do controle de versão.
- **Não** documenta formatos não verificados. `.ha6`, `.pal` e o contêiner de modelos de palco
  `fbxex` estão registrados como `unknown`; veja [docs/formats/README.md](docs/formats/README.md).

## Verificado em resumo

Tudo nesta tabela tem evidência registrada em
[docs/research/evidence-log.md](docs/research/evidence-log.md) ou no código-fonte do UNI2-IM no
commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (UNI2-IM 1.1.4).

| Área | Constatação | Confiança |
|---|---|---|
| Índices de `d/` | Cabeçalho de 64 bytes + pastas de 128 + entradas de 80 ou 64 bytes; equação exata de tamanho; no jogo instalado: 27 índices, 1.126 pastas, 20.188 entradas, todas com registro de 80 bytes | CONFIRMED |
| `PAniDataFile` (`.pat`) | Contêiner de tags com padrões `P_ST`/`PANA`, partes `PPST` e atlas `PGST`/`PGT2`; leitura estrutural equivalente à do `PatReader.cpp` | CONFIRMED (subconjunto estrutural) |
| RLE dos atlas | Byte diferente de zero = literal; `0x00 valor contagem` = repetição; quatro atlas RLE reais decodificaram exatamente o tamanho declarado | CONFIRMED |
| Payloads DDS dos atlas | Cabeçalho `DDS ` de 128 bytes + superfície; ARGB (formato 21) e DXT5 observados | CONFIRMED |
| API nativa de add-ons do UNI2-IM | `UNI2_ADDON_API_VERSION 7u`, exports `UNI2_AddonInit` / `UNI2_AddonShutdown`; o `MODDING_GUIDE.md` ainda diz v2 | CONFIRMED (fonte) |
| Módulos do UNI2-IM | 14 entradas em `FeatureCatalog.cpp` | CONFIRMED (fonte) |
| API Lua do UNI2-IM | Tabela global `uni2` com funções raiz e subtabelas; o `MODDING_GUIDE.md` omite ou descreve errado algumas entradas | CONFIRMED (fonte) |
| Manifestos do UNI2-IM | Chaves e regras de `addon.ini` (`[Addon]`) e `mod.ini` (`[mod]`) | CONFIRMED (fonte) |
| `.ha6`, `.pal`, `fbxex` | Existem no jogo; layout interno não verificado por este projeto | UNKNOWN |

## Início rápido

Requisitos: Python 3.11 ou mais novo. Nenhum pacote de terceiros é necessário.

```bash
# Executar sem instalar
PYTHONPATH=src python3 -m uni2_mod_doc --version

# Ou instalar em modo editável (fornece o comando uni2-mod-doc)
python3 -m pip install -e .
uni2-mod-doc --version
```

### Inspecionar uma instalação do jogo (somente leitura)

```bash
uni2-mod-doc archive scan "/caminho/UNDER NIGHT IN-BIRTH II Sys Celes/d"
uni2-mod-doc archive scan "/caminho/UNDER NIGHT IN-BIRTH II Sys Celes/d" --json
uni2-mod-doc archive info  "/caminho/d/<arquivo-de-indice>" --entries
uni2-mod-doc archive extract "/caminho/d/<arquivo-de-indice>" "grpdat\\System" sys_combo00.pat /tmp/uni2/sys_combo00.pat
uni2-mod-doc archive extract-path "/caminho/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat
```

Na instalação usada na pesquisa, o scan reporta 27 índices válidos, 1.126 pastas, 20.188 entradas,
16.092.311.770 bytes declarados, sem erros nem avisos (84 arquivos que não são índices em `d/` são
ignorados, exatamente como o scanner do UNI2-IM faz). A extração recusa sobrescrever sem `--force`,
nunca escreve em `d/` e valida os limites da entrada antes de ler.

### Inspecionar um `.pat` e extrair os DDS dos atlas

```bash
uni2-mod-doc pat inspect /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat validate /tmp/uni2/sys_combo00.pat
uni2-mod-doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/sys_combo00-dds
```

> Arquivos `.dds` extraídos são assets do jogo. Mantenha-os fora deste repositório.

### Validar o repositório

```bash
uni2-mod-doc registry list --root .
uni2-mod-doc registry validate --root .
uni2-mod-doc docs check --root .
```

`docs check` verifica arquivos e seções obrigatórias, as quatro skills, links Markdown internos, o
registro de formatos e seus metadados, e rejeita arquivos com extensões de assets do jogo ou
binários.

### Usar o servidor MCP e as Skills

O servidor roda via stdio (JSON-RPC 2.0 delimitado por linhas, sem listener de rede e apenas com a
biblioteca padrão) e expõe 15 ferramentas: archive scan/info/list/extract, PAT
inspect/validate/extract-DDS, registry list/get/validate e docs list/search/read/check. Também
serve recursos `uni2://docs/...` e `uni2://skills/...`.

```bash
# Executar na raiz do repositório; stdout carrega apenas mensagens do protocolo
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

Exemplo de configuração do OpenCode (`opencode.jsonc`) para o checkout do repositório:

```jsonc
{
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": ["python3", "-m", "uni2_mod_doc", "mcp", "serve", "--root", "/caminho/Uni2-Mod_Doc"],
        "environment": { "PYTHONPATH": "/caminho/Uni2-Mod_Doc/src" },
        "protocol": "legacy"
      }
    }
  }
}
```

O [`opencode.json`](opencode.json) do repositório registra [`skills/`](skills) para o OpenCode;
outros clientes podem apontar para os mesmos arquivos `skills/<id>/SKILL.md`. Veja
[docs/mcp/README.md](docs/mcp/README.md) para esquemas de ferramentas, limites, detalhes do
protocolo e exemplos de cliente, e [docs/skills/README.md](docs/skills/README.md) para as skills e
regras de autoria. As ferramentas de extração continuam gravando apenas em caminhos explícitos
escolhidos por quem chama; mantenha assets extraídos fora do repositório.

## Documentação

Comece em [docs/README.md](docs/README.md). Os documentos técnicos estão em inglês; este README e
o [README.es.md](README.es.md) são pontos de entrada traduzidos.

- **Introdução:** [visão do projeto](docs/introduction/project-vision.md) ·
  [arquitetura](docs/introduction/project-architecture.md)
- **Pesquisa:** [metodologia](docs/research/research-methodology.md) ·
  [status](docs/research/research-status.md) · [fontes](docs/research/sources.md) ·
  [registro de evidências](docs/research/evidence-log.md) ·
  [discrepâncias doc × fonte](docs/research/doc-source-discrepancies.md) ·
  [questões abertas](docs/research/open-questions.md)
- **Integração com o UNI2-IM:** [visão geral](docs/improvement-mod/overview.md) ·
  [file mods](docs/improvement-mod/file-mods.md) · [add-ons](docs/improvement-mod/addons.md) ·
  [API Lua](docs/improvement-mod/lua-api.md) · [API nativa](docs/improvement-mod/native-api.md) ·
  [módulos](docs/improvement-mod/modules.md) · [pacotes de assets](docs/improvement-mod/asset-packs.md) ·
  [distribuição e atualizações](docs/improvement-mod/distribution-and-updates.md)
- **Formatos:** [índice](docs/formats/README.md) ·
  [índice de arquivo](docs/formats/data-archive-index.md) ·
  [PAniDataFile](docs/formats/panidatafile-pat.md) · [DDS](docs/formats/dds.md) ·
  [`.ha6`](docs/formats/ha6.md) · [`.pal`](docs/formats/pal.md) ·
  [modelo de palco](docs/formats/fbxex-stage-model.md)
- **Estrutura do jogo e extração:** [estrutura do jogo](docs/game-structure/README.md) ·
  [extração](docs/extraction/README.md)
- **Domínios:** [sprites](docs/sprites/README.md) · [paletas](docs/palettes/README.md) ·
  [animação](docs/animation/README.md) · [áudio](docs/audio/README.md) ·
  [personagens](docs/characters/README.md) · [palcos](docs/stages/README.md)
- **Reconstrução:** [visão geral](docs/reconstruction/README.md) ·
  [matriz de prontidão](docs/reconstruction/readiness-matrix.md)
- **MCP e Skills:** [servidor MCP](docs/mcp/README.md) · [Skills](docs/skills/README.md)
- **Ecossistema:** [desenvolvimento de add-ons](docs/addon-development/README.md) ·
  [solução de problemas](docs/troubleshooting/README.md) · [glossário](docs/glossary/README.md)

## Modelo de evidência

| Rótulo | Significado |
|---|---|
| **CONFIRMED** | Verificado diretamente em arquivos do jogo e/ou código-fonte primário, com evidência reproduzível registrada. |
| **STRONGLY SUPPORTED** | Sustentado por múltiplas observações independentes ou fontes primárias, sem verificação exaustiva de todas as variantes. |
| **EXPERIMENTAL** | Observado em poucos casos ou inferido de evidência parcial; ferramentas devem rotular o resultado como experimental. |
| **UNKNOWN** | Sabe-se que existe (por exemplo, pela extensão), mas layout ou semântica não foram verificados por este projeto. |
| **UNSUPPORTED** | Alegado em outro lugar, mas sem evidência disponível para este projeto; não implementado. |

Fontes são sempre separadas entre **jogo**, **UNI2-IM**, **comunidade** e **experimentos deste
projeto**. Veja [docs/research/research-methodology.md](docs/research/research-methodology.md).

## Segurança, assets e licenciamento

- **Somente leitura por padrão.** As ferramentas leem arquivos do jogo e gravam apenas nos caminhos
  de saída informados explicitamente. Recursos do jogo nunca são modificados. O servidor MCP é
  local via stdio, sem autenticação nem sandbox; execute-o como executaria a CLI. Skills são
  instruções, não permissões.
- **Nenhum asset do jogo neste repositório.** Os testes usam fixtures sintéticas construídas a partir
  dos layouts documentados. `docs check` falha se arquivos com extensões de asset forem commitados.
- **Licença:** [MIT](LICENSE) para este repositório. O UNI2-IM é GPL-3.0 e é referenciado, não
  copiado. Ferramentas da comunidade são citadas apenas como pistas; código e licenças não foram importados.
- **Segurança:** veja [SECURITY.md](SECURITY.md).
- **Contribuição:** veja [CONTRIBUTING.md](CONTRIBUTING.md).
