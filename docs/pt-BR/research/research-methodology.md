# Metodologia de pesquisa

Esta página define como a evidência é obtida, rotulada e registrada no Uni2-Mod_Doc. O objetivo é
que qualquer leitor saiba *como* uma afirmação é conhecida e *até onde* ela pode ser confiada.

## 1. Rótulos de confiança

Os cinco rótulos são definidos em
[`schemas/resource-formats/registry.json`](../../../schemas/resource-formats/registry.json) e usados de
forma consistente na documentação e nos metadados.

| Rótulo | Definição | Evidência típica |
|---|---|---|
| **CONFIRMED** | Verificado diretamente contra arquivos instalados do jogo e/ou código-fonte primário, com evidência reproduzível registrada em [evidence-log.md](evidence-log.md). | Layouts exatos de bytes conferidos contra arquivos reais; caminho e linha de código-fonte; contagens e hashes reproduzidos por uma ferramenta deste repositório. |
| **STRONGLY SUPPORTED** | Sustentado por múltiplas observações independentes ou fontes primárias, mas não verificado exaustivamente em todas as variantes. | Dois arquivos reais mais código-fonte, sem censo completo; ou uma observação de comunidade bem corroborada mais uma verificação local. |
| **EXPERIMENTAL** | Observado em casos limitados ou inferido de evidência parcial; as ferramentas devem rotular resultados como experimentais. | Uma amostra; uma hipótese que se ajusta às observações atuais; comportamento que depende de condições de runtime ainda não isoladas. |
| **UNKNOWN** | Sabe-se que existe (por exemplo, pela extensão de arquivo), mas o layout ou a semântica não são verificados por este projeto. | O inventário mostra 143 entradas `.ha6`; observações de cabeçalho/bytes brutos não estabelecem uma gramática. |
| **UNSUPPORTED** | Afirmado em outro lugar, mas sem suporte na evidência disponível a este projeto; não implementado. | Uma afirmação de guia ou comunidade contradita pela fonte ou não verificável com a evidência atual. |

Regras:

- Um rótulo se aplica a uma **afirmação específica**, não a um formato inteiro. Por exemplo, o
  subconjunto estrutural PAT lido por `PatReader.cpp` é CONFIRMED, enquanto o significado de flags de
  sprite é UNKNOWN.
- "CONFIRMED" em uma página de formato nunca implica que todas as variantes ou todos os arquivos
  foram verificados. A página deve declarar a amostra e os limites.
- Afirmações de ferramentas seguem a mesma regra: `tooling` no registro lista apenas o que o código
  deste repositório realmente implementa e testa.

## 2. Classes de fonte

A evidência é sempre atribuída a uma de quatro classes:

1. **Jogo** — os arquivos instalados do jogo (`uni2.exe`, índices e arquivos `d/`, arquivos soltos)
   conforme instalados pela Steam na máquina de pesquisa. A evidência do jogo é registrada como
   hashes, tamanhos, contagens e saída de comandos; os arquivos em si nunca são commitados.
2. **UNI2-IM** — o código-fonte de `Zanaylo/UNI2-Improvement-Mod` em um commit fixado, mais sua
   própria documentação (`README.md`, `MODDING_GUIDE.md`, `wiki/`). Código-fonte e documentação são
   mantidos separados: documentação é uma *afirmação sobre* a fonte ou o jogo, e é conferida contra a
   fonte. Discrepâncias vão para [doc-source-discrepancies.md](doc-source-discrepancies.md).
3. **Comunidade** — ferramentas, wikis, vídeos ou posts de terceiros. São pistas, não evidência.
   Podemos citar que uma afirmação existe, mas uma afirmação de comunidade nunca é rotulada
   CONFIRMED sem verificação direta. Código e assets da comunidade não são copiados.
4. **Este projeto** — experimentos executados com o kit deste repositório ou scripts ad-hoc somente
   leitura, registrados em [evidence-log.md](evidence-log.md).

Um achado pode combinar classes (por exemplo, código-fonte mais verificação em arquivo real). A
entrada do registro de evidências lista cada classe usada.

## 3. Fixação de versões

- **UNI2-IM** está fixado no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27, versão
  1.1.4 segundo `src/Core/info.h:4-8`). Toda citação do UNI2-IM usa caminhos e números de linha nesse
  commit. Se o upstream mudar, páginas afetadas e a lista de discrepâncias devem ser reverificadas.
- A evidência do **jogo** está vinculada ao build instalado na máquina de pesquisa: app Steam
  `2076010`, `appmanifest_2076010.acf` buildid `26038165`, e SHA-256 de `uni2.exe`
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`. Uma atualização do jogo pode
  mudar contagens e conteúdos; espera-se reverificar o layout contra o novo build.
- A evidência da **ferramenta** declara a versão (0.4.0 nesta versão) e o comando usado.

## 4. Protocolo de evidência

Para cada experimento:

1. **Trabalhe somente leitura.** Nunca modifique arquivos da instalação do jogo. Extraia para um
   diretório temporário fora do repositório (por exemplo `/tmp/opencode/verify`).
2. **Registre as entradas.** Nomes de arquivo, tamanhos em bytes e hashes SHA-256. Para entradas de
   arquivo, registre o arquivo de índice, nome do arquivo, pasta, nome da entrada, deslocamento e
   tamanho.
3. **Registre o procedimento.** O comando exato ou uma descrição mínima do script, e a versão do kit.
4. **Registre o resultado.** Contagens, campos estruturais, tamanhos decodificados, hashes de saídas
   extraídas, problemas de validação.
5. **Declare o que não foi verificado.** Tamanho da amostra, outros arquivos não examinados, campos
   não interpretados.
6. **Nunca commite conteúdo extraído.** Apenas metadados e hashes vão para o registro de evidências.

Regra de conferência cruzada: quando código-fonte e arquivos reais discordam, ou quando um leitor
mais estrito rejeita algo que o UNI2-IM aceita, registre ambos os comportamentos. Não ajuste um
silenciosamente para coincidir com o outro. As diferenças intencionais do kit em relação a
`PatReader.cpp` e `GameArchive.cpp` estão listadas nas páginas de formato e em
[project-architecture.md](../introduction/project-architecture.md).

## 5. Evidência vs. interpretação

Alguns campos são visíveis nos arquivos mas não compreendidos. Exemplo: todo registro de entrada nos
índices do jogo instalado tem um primeiro campo de 32 bits que é zero e um segundo campo que muitas
vezes coincide com um tamanho de superfície DDS. Registramos isso como **observações** e
explicitamente não atribuímos significado a eles. Da mesma forma, o terceiro dword do cabeçalho e os
dois dwords desconhecidos dos registros de pasta são registrados mas não interpretados.

Quando o significado de um campo é inferido apenas do código-fonte (por exemplo, campos de sprite
lidos por `PatReader.cpp`), a *existência e posição* do campo podem ser CONFIRMED enquanto seu
*efeito em runtime* permanece UNKNOWN ou STRONGLY SUPPORTED.

## 6. Documentação vs. fonte

O `MODDING_GUIDE.md` e a `wiki/` do UNI2-IM são úteis mas ficam atrás do código. Nossa regra:

- Verifique toda afirmação acionável (versão de API, chaves de manifesto, funções Lua, lista de
  módulos, carregamento de assets, fluxo de atualização) contra a fonte.
- Quando divergirem, documente o comportamento da fonte como CONFIRMED (fonte) e registre a
  discrepância com ambas as faixas de linha.
- Não edite nem "corrija" a documentação do UNI2-IM neste repositório; relate discrepâncias ao
  upstream quando apropriado.

## 7. Disciplina de segurança e licenciamento

- Nenhum código GPL é copiado do UNI2-IM. O comportamento é descrito e implementado de forma
  independente.
- Nenhum asset do jogo é commitado. Os testes usam fixtures sintéticas; `docs check` rejeita
  arquivos com extensões de asset ou binário.
- Ferramentas da comunidade não são executadas nem embutidas. Uma pista é apenas um ponteiro para
  verificação futura.
- Recursos de extração validam limites, sanitizam nomes, recusam sobrescritas sem uma flag explícita
  e gravam apenas em locais escolhidos pelo chamador. Veja [SECURITY.md](../../../SECURITY.pt-BR.md).
- O servidor MCP é um processo local stdio sem listener de rede nem autenticação; suas ferramentas
  e recursos reutilizam as mesmas verificações e permanecem somente leitura exceto por saídas de
  extração explícitas. Skills são instruções, não evidência nem permissões; afirmações ainda precisam
  de fontes citadas.
- **Documentação localizada.** Toda página em inglês sob `docs/` é espelhada em português do Brasil
  (`docs/pt-BR/`) e espanhol (`docs/es/`), com documentos de política raiz localizados e cópias de
  referência de skills. `docs check` impõe completude e validade de links, mas a página em inglês
  permanece autoritativa se uma tradução atrasar ou conflitar.

## 8. Limitações desta metodologia

- **Viés de amostra.** O conjunto de índices `d/` instalado e os levantamentos 0.4.0 cobrem um build
  em uma máquina; os 29 diretórios de palco, 591 entradas `.pat`, 2.809 `.dds` soltos, 143 `.ha6`,
  114 `.pal`, 112 `.cg`, 84 `.img` e 11.907 `.wav` foram varridos somente leitura em agregado.
  Contagens e relações de cabeçalho são específicas do build; outras plataformas, idiomas ou versões
  do jogo podem usar variantes não vistas aqui. O censo completo de `.pat` é estrutural (0 problemas
  de parsing); a semântica dos campos e o comportamento em runtime permanecem UNKNOWN.
- **Fonte ≠ runtime.** Ler a fonte do UNI2-IM confirma o que o código pretende e implementa em C++;
  não prova como o jogo se comporta em runtime no Windows, nem que um mod específico funciona.
  Comportamento em runtime não executado é rotulado como confirmado na fonte ou UNKNOWN conforme o
  caso. Varreduras de tokens de string no binário `uni2.exe` (E-020) estabelecem apenas que os bytes
  ocorrem no arquivo, não que a engine os usa; ausência em uma varredura ASCII não é prova de
  ausência no binário.
- **Scripts externos de levantamento.** Os levantamentos 0.4.0 de entradas completas foram rodados
  com scripts somente leitura mantidos fora deste repositório (resultados JSON agregados na máquina
  de pesquisa). Suas contagens estão registradas em [evidence-log.md](evidence-log.md), mas os
  scripts não fazem parte da CLI, dos testes ou do registro. Nenhuma flag de ferramenta do registro é
  definida para formatos apenas levantados.
- **Tags e semânticas desconhecidas.** `.pat`, `.ha6`, `.pal`, `fbxex`, `.cg`, `.img`, `.lst` e
  outras estruturas levantadas ainda contêm campos não interpretados. Um parsing bem-sucedido ou uma
  correspondência de cabeçalho não é uma gramática completa, e nenhum escritor/reconstrutor está
  implícito.
- **PII e manuseio de assets.** Arquivos de replay e adjacentes a saves podem conter identificadores
  de jogador; apenas contagens agregadas são registradas. Caminhos e hashes de levantamento podem ser
  registrados, nunca payloads do jogo, conteúdos de texto ou nomes de jogador.
- **Plataforma.** O kit é testado no Linux (adições 0.4.0 apenas no Linux) e a suíte 0.3.0 com Python
  3.13.5 do Windows sob Wine 10 (E-008, E-009), lendo a instalação Steam Linux do jogo do Windows.
  Windows nativo, macOS, runtime do UNI2-IM no jogo e execução de add-ons não foram testados. O
  tratamento de caminhos no UNI2-IM é específico do Windows; as regras de caminho de nossa ferramenta
  são documentadas separadamente e não se afirma que coincidam exatamente com a semântica do Windows.
- **Configuração de conveniência.** `.env.example` documenta a variável opcional `UNI2_GAME_DIR`;
  copiá-lo para `.env` é apenas uma conveniência local. O repositório nunca carrega `.env`
  automaticamente e `.env` é ignorado pelo git; comandos de shell devem carregá-lo explicitamente.

## 9. Reproduzindo uma verificação

```bash
# 0. Optional: avoid repeating the game path by configuring UNI2_GAME_DIR
#    cp .env.example .env && edit it, then: set -a; . ./.env; set +a

# 1. Scan the installation (read-only; d_dir defaults to UNI2_GAME_DIR)
PYTHONPATH=src python3 -m uni2_mod_doc archive scan "/path/to/game/d"

# 2. Extract one PAT file to a temporary directory
PYTHONPATH=src python3 -m uni2_mod_doc archive extract-path \
  "/path/to/game/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat

# 3. Validate and inspect it
PYTHONPATH=src python3 -m uni2_mod_doc pat validate /tmp/uni2/sys_combo00.pat
PYTHONPATH=src python3 -m uni2_mod_doc pat inspect /tmp/uni2/sys_combo00.pat --json

# 4. Extract DDS payloads (game assets: keep outside the repository)
PYTHONPATH=src python3 -m uni2_mod_doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/dds
```

Os resultados esperados para o build de pesquisa estão em [evidence-log.md](evidence-log.md).
