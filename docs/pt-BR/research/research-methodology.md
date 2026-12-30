# Metodologia de pesquisa

Esta página define como as evidências são reunidas, rotuladas e registradas no Uni2-Mod_Doc. O
objetivo é que qualquer leitor consiga saber *como* uma afirmação é conhecida e *até onde* ela pode ser
confiada.

## 1. Rótulos de confiança

Os cinco rótulos são definidos em
[`schemas/resource-formats/registry.json`](../../../schemas/resource-formats/registry.json) e usados
de forma consistente na documentação e nos metadados.

| Rótulo | Definição | Evidência típica |
|---|---|---|
| **CONFIRMED** | Verificado diretamente contra arquivos do jogo instalado e/ou código-fonte primário, com evidência reproduzível registrada em [evidence-log.md](evidence-log.md). | Layouts exatos de bytes verificados contra arquivos reais; caminho + linha do código-fonte; contagens e hashes reproduzidos por uma ferramenta deste repositório. |
| **STRONGLY SUPPORTED** | Apoiado por múltiplas observações independentes ou fontes primárias, mas não verificado de forma exaustiva em todas as variantes. | Dois arquivos reais mais código-fonte, sem um censo completo; ou uma observação da comunidade bem corroborada mais uma verificação local. |
| **EXPERIMENTAL** | Observado em casos limitados ou inferido de evidência parcial; as ferramentas devem rotular resultados experimentais. | Uma amostra; uma hipótese que se ajusta às observações atuais; comportamento que depende de condições de runtime ainda não isoladas. |
| **UNKNOWN** | Conhecido por existir (por exemplo, pela extensão do arquivo), mas o layout ou a semântica não foram verificados por este projeto. | O inventário mostra 143 entradas `.ha6`; nenhuma análise de layout. |
| **UNSUPPORTED** | Afirmado em outro lugar, mas não apoiado por evidência disponível a este projeto; não implementado. | Uma afirmação de guia ou da comunidade contradita pela fonte ou não verificável com a evidência atual. |

Regras:

- Um rótulo se aplica a uma **afirmação específica**, não a um formato inteiro. Por exemplo, o
  subconjunto estrutural de PAT lido por `PatReader.cpp` é CONFIRMED, enquanto o significado das flags
  de sprite é UNKNOWN.
- "CONFIRMED" em uma página de formato nunca implica que todas as variantes ou todos os arquivos foram
  verificados. A página deve declarar a amostra e os limites.
- Afirmações sobre ferramentas seguem a mesma regra: `tooling` no registro lista apenas o que o código
  deste repositório realmente implementa e testa.

## 2. Classes de fontes

A evidência é sempre atribuída a uma de quatro classes:

1. **Jogo** — os arquivos do jogo instalado (`uni2.exe`, índices e arquivos de `d/`, arquivos soltos)
   conforme instalados pela Steam na máquina de pesquisa. A evidência do jogo é registrada como hashes,
   tamanhos, contagens e saída de comandos; os arquivos em si nunca são commitados.
2. **UNI2-IM** — o código-fonte de `Zanaylo/UNI2-Improvement-Mod` em um commit fixado, mais sua
   própria documentação (`README.md`, `MODDING_GUIDE.md`, `wiki/`). Código-fonte e documentação são
   mantidos separados: a documentação é uma *afirmação sobre* a fonte ou o jogo, e é verificada contra a
   fonte. Discrepâncias vão para
   [doc-source-discrepancies.md](doc-source-discrepancies.md).
3. **Comunidade** — ferramentas, wikis, vídeos ou posts de terceiros. São pistas, não evidência.
   Podemos citar que uma afirmação existe, mas uma afirmação da comunidade nunca recebe o rótulo
   CONFIRMED sem verificação direta. Código e assets da comunidade não são copiados.
4. **Este projeto** — experimentos executados com o kit deste repositório ou scripts somente leitura
   ad-hoc, registrados em [evidence-log.md](evidence-log.md).

Uma descoberta pode combinar classes (por exemplo, código-fonte mais uma verificação em arquivo real).
A entrada do evidence log lista cada classe usada.

## 3. Fixação de versões

- **O UNI2-IM** está fixado no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27, versão
  1.1.4 segundo `src/Core/info.h:4-8`). Toda citação do UNI2-IM usa caminhos e números de linha desse
  commit. Se o upstream mudar, as páginas afetadas e a lista de discrepâncias devem ser reverificadas.
- A evidência do **jogo** está vinculada à build instalada na máquina de pesquisa: Steam app `2076010`,
  `appmanifest_2076010.acf` buildid `26038165`, e SHA-256 de `uni2.exe`
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`. Uma atualização do jogo pode
  mudar contagens e conteúdos; espera-se que o layout seja reverificado contra a nova build.
- A evidência do **kit** declara a versão (0.3.0 nesta versão) e o comando usado.

## 4. Protocolo de evidência

Para cada experimento:

1. **Trabalhe em modo somente leitura.** Nunca modifique arquivos na instalação do jogo. Extraia para
   um diretório temporário fora do repositório (por exemplo `/tmp/opencode/verify`).
2. **Registre as entradas.** Nomes de arquivo, tamanhos em bytes e hashes SHA-256. Para entradas de
   arquivo, registre o arquivo de índice, nome do arquivo, pasta, nome da entrada, deslocamento e
   tamanho.
3. **Registre o procedimento.** O comando exato ou uma descrição mínima do script, e a versão do kit.
4. **Registre o resultado.** Contagens, campos estruturais, tamanhos decodificados, hashes de saídas
   extraídas, problemas de validação.
5. **Declare o que não foi verificado.** Tamanho da amostra, outros arquivos não examinados, campos não
   interpretados.
6. **Nunca commite conteúdo extraído.** Apenas os metadados e hashes vão para o evidence log.

Regra de verificação cruzada: quando código-fonte e arquivos reais discordam, ou quando um leitor mais
rigoroso rejeita algo que o UNI2-IM aceita, registre ambos os comportamentos. Não ajuste um
silenciosamente para coincidir com o outro. As diferenças intencionais do kit em relação a
`PatReader.cpp` e `GameArchive.cpp` estão listadas nas páginas de formato e em
[project-architecture.md](../introduction/project-architecture.md).

## 5. Evidência vs. interpretação

Alguns campos são visíveis nos arquivos, mas não são compreendidos. Exemplo: todo registro de entrada
nos índices do jogo instalado tem um primeiro campo de 32 bits que é zero e um segundo campo que muitas
vezes coincide com um tamanho de superfície DDS. Registramos esses como **observações** e explicitamente
não atribuímos significado a eles. Da mesma forma, o terceiro dword do cabeçalho e os dois dwords
desconhecidos dos registros de pasta são registrados, mas não interpretados.

Quando o significado de um campo é inferido apenas do código-fonte (por exemplo, campos de sprite lidos
por `PatReader.cpp`), a *existência e posição* do campo podem ser CONFIRMED enquanto seu *efeito em
runtime* permanece UNKNOWN ou STRONGLY SUPPORTED.

## 6. Documentação vs. código-fonte

O `MODDING_GUIDE.md` e a pasta `wiki/` do UNI2-IM são úteis, mas ficam atrás do código. Nossa regra:

- Verifique toda afirmação acionável (versão da API, chaves de manifesto, funções Lua, lista de
  módulos, carregamento de assets, fluxo de atualização) contra a fonte.
- Quando diferirem, documente o comportamento da fonte como CONFIRMED (source) e registre a discrepância
  com ambos os intervalos de linha.
- Não edite nem "corrija" os docs do UNI2-IM neste repositório; relate discrepâncias upstream quando
  apropriado.

## 7. Disciplina de segurança e licenciamento

- Nenhum código GPL é copiado do UNI2-IM. O comportamento é descrito e implementado
  independentemente.
- Nenhum asset do jogo é commitado. Os testes usam fixtures sintéticos; `docs check` rejeita arquivos
  com extensões de assets ou binários.
- Ferramentas da comunidade não são executadas nem incorporadas ao repositório. Uma pista é apenas um
  ponteiro para verificação futura.
- Recursos de extração validam limites, sanitizam nomes, recusam sobrescritas sem uma flag explícita e
  gravam apenas em locais escolhidos pelo chamador. Veja [SECURITY.md](../../../SECURITY.pt-BR.md).
- O servidor MCP é um processo stdio local sem listener de rede ou autenticação; suas ferramentas e
  recursos reutilizam as mesmas verificações e permanecem somente leitura, exceto por saídas de
  extração explícitas. Skills são instruções, não evidência ou permissões; afirmações ainda precisam de
  fontes citadas.
- **Documentação localizada.** Cada página em inglês em `docs/` é espelhada em português do Brasil
  (`docs/pt-BR/`) e espanhol (`docs/es/`), com documentos de política raiz localizados e cópias de
  referência das skills. `docs check` impõe completude e validade de links, mas a página em inglês
  permanece autoritativa se uma tradução atrasar ou divergir.

## 8. Limitações desta metodologia

- **Viés de amostra.** As verificações com arquivos reais até a 0.3.0 cobrem 3 arquivos `.pat` e todo o
  conjunto de índices `d/` instalado de uma build em uma máquina. Outros palcos, personagens, idiomas
  ou versões do jogo podem usar variantes não vistas aqui.
- **Fonte ≠ runtime.** Ler o código-fonte do UNI2-IM confirma o que o código pretende e implementa em
  C++; não prova como o jogo se comporta em runtime no Windows, nem que um mod específico funcione.
  Comportamento em runtime que não foi executado é rotulado como confirmado na fonte ou UNKNOWN,
  conforme o caso.
- **Ainda sem censo automatizado de arquivos `.pat`.** Existem 591 entradas `.pat` no jogo instalado;
  apenas 3 foram examinadas em profundidade. Um censo completo em modo somente leitura é item do
  roadmap.
- **Plataforma.** O kit é testado no Linux e com Python 3.13.5 do Windows sob Wine 10 (E-008), lendo a
  instalação Steam do Linux do jogo para Windows. Windows nativo, macOS, runtime do UNI2-IM dentro do
  jogo e execução de add-ons não foram testados. O tratamento de caminhos no UNI2-IM é específico do
  Windows; as regras de caminho da nossa ferramenta são documentadas separadamente e não se afirma que
  coincidam exatamente com a semântica do Windows.

## 9. Reproduzindo uma verificação

```bash
# 1. Scan the installation (read-only)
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

Os resultados esperados para a build de pesquisa estão em [evidence-log.md](evidence-log.md).
