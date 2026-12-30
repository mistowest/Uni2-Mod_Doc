# Visão do projeto

## O problema

O modding de UNDER NIGHT IN-BIRTH II Sys:Celes se apoia em uma base estreita de conhecimento. A
maior parte do que existe é código em um único mod para Windows (UNI2-Improvement-Mod, GPL-3.0), um
guia curto que se afastou desse código, ou notas da comunidade que não distinguem observação de
suposição. Um iniciante não consegue distinguir facilmente:

- quais formatos de arquivo são realmente compreendidos e com que completude;
- quais afirmações vêm do jogo, do UNI2-IM ou da memória de alguém sobre um jogo mais antigo;
- o que uma ferramenta pode fazer hoje versus o que alguém espera que ela faça;
- se extrair uma textura significa que ela pode ser editada e recolocada.

O resultado é engenharia reversa repetida, ferramentas quebradas e afirmações exageradas ("suporte
total a sprites", "conversor de palcos") que desmoronam ao contato com os arquivos reais.

## A visão

**Uni2-Mod_Doc** é uma base de conhecimento técnico durável e baseada em evidências para o modding
de UNI2, acompanhada de pequenas ferramentas somente leitura que impõem o mesmo padrão de
evidências em código.

Ela deve se tornar o lugar onde um modder pode responder, com citações:

1. Como o jogo armazena um determinado recurso? (Páginas de formato, rótulos de confiança.)
2. Como o UNI2-IM realmente carrega, sobrescreve ou estende esse recurso? (Páginas de integração,
   citações de código-fonte.)
3. O que o kit verifica ou extrai hoje, e o que ele deliberadamente se recusa a afirmar?
4. O que a reconstrução exigiria, e quais pré-requisitos ainda faltam?
   ([Matriz de prontidão](../reconstruction/readiness-matrix.md).)
5. Como relato uma nova descoberta para que ela se torne conhecimento durável?

## Princípios

1. **Evidência acima de suposição.** Toda afirmação técnica tem um rótulo de confiança e uma fonte.
   Se algo não foi verificado, a página diz isso.
2. **Separação de fontes.** O jogo, o código-fonte do UNI2-IM, a própria documentação do UNI2-IM,
   ferramentas da comunidade e os experimentos deste projeto são classes de evidência distintas. A
   documentação do UNI2-IM é auditada contra seu código-fonte, e divergências são registradas, não
   suavizadas.
3. **Extração não é reconstrução.** Suporte de leitura, validação, extração, escrita e
   compatibilidade em runtime são capacidades separadas, acompanhadas separadamente.
4. **Somente leitura até que se prove o contrário.** As ferramentas leem arquivos do jogo e gravam
   apenas em caminhos de saída escolhidos pelo chamador. Nenhum escritor ou patcher é distribuído
   até que o formato e o comportamento de round-trip sejam verificados.
5. **Nunca incluir assets do jogo.** O repositório mantém fixtures sintéticos, hashes, contagens e
   documentação. Assets extraídos ficam fora do controle de versão.
6. **Sem estrutura vazia.** Uma ferramenta, comando, entrada de registro, ferramenta MCP ou skill
   existe somente quando há implementação testada por trás. Formatos desconhecidos são documentados
   como desconhecidos e não têm parser falso.
7. **Higiene de licenças.** O UNI2-IM é GPL-3.0 e é estudado como alvo de runtime; este projeto é
   uma implementação MIT independente. Nenhum código GPL é copiado.
8. **Status honesto.** O README, o roadmap, o changelog e o registro declaram o que existe agora,
   não o que está planejado como se já funcionasse.

## Público

- **Modders** que precisam saber quais arquivos sobrescrever e como o UNI2-IM os resolve.
- **Autores de ferramentas** que precisam de detalhes verificados de formato e de um registro que
  separe o confirmado do desconhecido.
- **Pesquisadores** que querem um evidence log reproduzível e uma lista clara de questões em aberto.
- **Autores de add-ons** que precisam do comportamento real de manifesto, módulos, Lua e API nativa,
  em vez de texto de guia desatualizado.
- **Mantenedores do UNI2-IM** que querem discrepâncias entre sua documentação e seu código-fonte
  documentadas com números de linha.

## Escopo entregue (0.1.0–0.4.0)

Dentro do escopo e entregue:

- documentação verificada do índice de arquivo de dados `d/`, do subconjunto estrutural de
  `PAniDataFile` (`.pat`) lido pelo UNI2-IM, de seu stream RLE de atlas e dos payloads DDS que os
  atlas PAT produzem;
- documentação verificada dos manifestos de add-on do UNI2-IM, versão da API nativa, módulos de
  recursos, registros de binding Lua, ordem de camadas de file-mod, layout de asset-pack e mecânicas
  de distribuição/atualização;
- ferramentas somente leitura para esses formatos, um registro legível por máquina, testes, CI e
  verificações de repositório;
- na 0.2.0, um servidor MCP stdio local (15 ferramentas, recursos de docs/skills somente leitura) e
  quatro Agent Skills em `skills/` que envolvem apenas as capacidades testadas e preservam os mesmos
  limites de evidência;
- na 0.3.0, espelhos completos da documentação em português do Brasil e espanhol, documentos de
  política raiz localizados e traduções de referência das skills, exigidos por `docs check`;
  verificação do kit, CLI, testes com o jogo real e verificações stdio do MCP com Python 3.13.5 do
  Windows sob Wine 10 (E-008);
- na 0.4.0, uma passagem completa de verificação/documentação somente leitura: todas as 591
  entradas `.pat` analisadas com 0 problemas e extensões do parser de PAT para `PANA` opcional,
  `PRAS` e tamanhos de referência `PPTE`/`PGTE`; levantamentos agregados de DDS soltos, `.cg`,
  `.img`, `.ha6`, `.pal`/`BasePals`, áudio, listas, modelos de palco fbxex, agregados de replays e
  presença de tokens em `uni2.exe`; verificações cruzadas com o código-fonte; e configuração
  opcional de `UNI2_GAME_DIR` via `.env.example` compartilhada por CLI, exemplo e MCP.

Fora do escopo destas versões (e condicionados a pesquisa adicional):

- escrever, aplicar patches, reempacotar, codificar RLE, decodificar pixels, converter modelos ou
  animações;
- semântica em runtime verificada ou escritores para `.ha6`, `.pal`, `fbxex`, `.img`, arquivos de
  replay, contêineres de áudio ou scripts (os levantamentos estruturais da 0.4.0 não são parsers nem
  especificações);
- prompts MCP, sampling, elicitation, assinaturas de recursos, a extensão
  `io.modelcontextprotocol/skills` ou qualquer serviço de rede;
- runtime nativo do Windows, testes de execução de add-ons do UNI2-IM dentro do jogo ou afirmações
  de compatibilidade em runtime de qualquer tipo.

## Como o sucesso se parece

- Um modder pode apontar para um rótulo de confiança e uma linha de código-fonte ou uma entrada do
  evidence log para cada afirmação em que se baseia.
- Um autor de ferramentas pode saber pelo registro, sem ler código, quais formatos têm suporte de
  leitura verificado e quais não têm.
- Quando o UNI2-IM muda, o commit fixado e a lista de discrepâncias tornam a reverificação uma
  tarefa limitada.
- Ninguém é induzido a acreditar que extração equivale a reconstrução.

Veja [project-architecture.md](project-architecture.md) para como as peças estão organizadas, e
[ROADMAP.md](../../../ROADMAP.pt-BR.md) para a sequência de trabalhos futuros.
