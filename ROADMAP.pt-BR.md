# Roteiro

Este roteiro descreve a evolução pretendida do Uni2-Mod_Doc. É deliberadamente conservador: cada
fase começa somente quando a evidência e os testes da fase anterior existem. Os itens não são
promessas de datas, e nada sem respaldo de evidência verificada será entregue como se tivesse.

Legenda de status: **done** · **in progress** · **planned** · **not started / gated on research**.

## Fase 1 — Metodologia de pesquisa e verificação de fontes (done)

- [x] Estabelecer rótulos de confiança e separação de fontes (jogo, UNI2-IM, comunidade, experimentos).
- [x] Fixar a fonte do UNI2-IM em um commit específico (`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`, v1.1.4).
- [x] Verificar o layout do índice de arquivo contra `src/Game/Files/GameArchive.cpp` e o jogo instalado.
- [x] Verificar o comportamento do leitor estrutural de `PAniDataFile` contra `src/Screens/PatReader.cpp`.
- [x] Verificar versão, exports, struct do host e fluxo de carga da API nativa de add-ons.
- [x] Verificar catálogo de módulos de recursos, manifestos, bindings Lua, layout de pacotes de assets e
      fluxo de atualização.
- [x] Registrar evidências e discrepâncias entre documentação e fonte.

## Fase 2 — Registro de formatos e ferramentas de arquivo de dados (done)

- [x] `schemas/resource-formats/registry.json` mais metadados por formato.
- [x] Analisador somente leitura de índice de arquivo com suporte a registros de entrada de 80 e 64 bytes.
- [x] Scanner de `d/` espelhando a descoberta de índices do UNI2-IM, com relatório de integridade mais
      estrito.
- [x] Extração em streaming limitada com proteção contra sobrescrita e sobrescrita da origem.
- [x] Testes sintéticos cobrindo regras de cabeçalho, semântica de busca, limites e caminhos inseguros.
- [x] Verificação na instalação real: 27 índices, 1.126 pastas, 20.188 entradas, zero erros.

## Fase 3 — Ferramentas estruturais de PAT (done para o subconjunto verificado)

- [x] Analisador estrutural de padrão/sprite/parte/atlas espelhando `PatReader.cpp`.
- [x] Decodificador RLE sem escape com rastreamento de conclusão e consumo do stream.
- [x] Validação de cabeçalho DDS e extração de DDS de atlas com nomes de arquivo saneados.
- [x] Verificação em arquivos reais de três arquivos `.pat` (contagens, quatro atlas RLE, hashes DDS).
- [x] Testes sintéticos para atlas diretos/RLE, entrada truncada, cabeçalhos DDS inválidos, RLE
      incompleto.

## Fase 4 — Fundação da documentação (done)

- [x] Páginas de introdução, pesquisa, integração com UNI2-IM, formatos, estrutura do jogo, extração e
      domínios com conteúdo real e citações.
- [x] Matriz de prontidão de reconstrução que separa "pode ler" de "pode reconstruir".
- [x] Pontos de entrada README em português (Brasil) e espanhol.
- [x] `docs check` e validação de registro conectados aos testes e à CI.

## Fase 5 — Portões de qualidade e distribuição da fundação (done)

- [x] Suíte `unittest` de biblioteca padrão; testes opcionais de jogo real via `UNI2_GAME_DIR`.
- [x] GitHub Actions CI em Python 3.11, 3.12 e 3.13.
- [x] Exemplo somente leitura executável (`examples/inspect_installation.py`).
- [x] Licença MIT, changelog, políticas de contribuição e segurança.

## Fase 6 — Publicação e revisão (in progress)

- [x] Inicializar repositório, commitar e enviar para `mistowest/Uni2-Mod_Doc`.
- [x] Confirmar que a CI está verde no GitHub para todas as versões de Python suportadas (3.11, 3.12, 3.13).
- [ ] Triar issues e questões de pesquisa da primeira revisão pública.

## Fase 7 — Servidor MCP e Agent Skills (done na 0.2.0)

- [x] Servidor MCP local stdio de biblioteca padrão (`uni2-mod-doc mcp serve --root .`) expondo 15
      ferramentas que envolvem funções de somente leitura/extração já implementadas e testadas.
- [x] Recursos somente leitura `uni2://docs/...` e `uni2://skills/...` com confinamento de caminho e
      limites de leitura; handshake clássico `initialize` nas revisões de protocolo 2024-11-05,
      2025-03-26 e 2025-06-18.
- [x] Quatro Agent Skills em `skills/` (pesquisa de arquivos, inspeção de PAT, referência de add-ons do
      UNI2-IM, contribuidor do repositório) e registro em `opencode.json`.
- [x] Testes de subprocesso/protocolo stdio, validação de argumentos, limites, travessia e ponta a ponta
      para cada ferramenta MCP; validação de skills em `docs check` e `tests/test_skills.py`.
- [x] Teste de fumaça MCP stdio na CI e documentação (`docs/pt-BR/mcp/`, `docs/pt-BR/skills/`,
      inícios rápidos do README).
- [x] CI verde em Python 3.11, 3.12 e 3.13 (execução 52792298162 para o commit `19d1bc4`).

## Fase 8 — Documentação completa em pt-BR e espanhol (done na 0.3.0)

- [x] Traduzir cada página em inglês sob `docs/` para português do Brasil (`docs/pt-BR/`) e espanhol
      (`docs/es/`), preservando estrutura, blocos de código e rótulos de confiança.
- [x] Adicionar documentos de política localizados da raiz (`*.pt-BR.md`, `*.es.md` para `CONTRIBUTING`,
      `SECURITY`, `ROADMAP`, `CHANGELOG`) e atualizar `README.pt-BR.md`/`README.es.md`.
- [x] Adicionar cópias de referência `SKILL.pt-BR.md` e `SKILL.es.md` para as quatro skills.
- [x] Exigir completude de tradução, espelhos não vazios/não idênticos, detecção de órfãos e cópias de
      tradução de skills em `docs check`; adicionar `tests/test_translations.py`.
- [x] Registrar a verificação em Python 3.13.5 do Windows sob Wine 10 (E-008) e a execução de
      tradução/verificação (E-009).

## Próximo: aprofundar cobertura verificada (planned)

Estes itens estão ordenados por quão diretamente desbloqueiam trabalho de reconstrução, mas cada um
exige nova evidência primeiro.

1. **Censo completo de tags de PAT.** Percorrer cada `.pat` no jogo instalado em somente leitura,
   contar tags desconhecidas e eventos de ressincronização e documentar o que `PatReader` pula.
   Critério de saída: um relatório de censo (apenas contagens agregadas, sem assets) e uma lista de
   tags não resolvidas.
2. **Semântica de sprite/parte.** Verificar o que `PPUV`, `PPCC`, `PPSS`, `PPTP`, `PPPA`, `PPTE`,
   `PPPP`, `PPJP`, flags de sprite (`PRFL`, `PRRV`, `PRSP`, `APRC`, `LPRA`) e `PRA3` realmente
   significam em runtime. Exige experimentos direcionados em runtime ou verificação cruzada com o
   comportamento do jogo.
3. **Decodificação de pixels DDS.** Decodificar payloads ARGB e DXT5 para validar superfícies e
   produzir diagnósticos (por exemplo verificações de tile) sem distribuir assets decodificados.
   Precisa de texturas de referência sintéticas.
4. **Pesquisa de escritor PAT.** Somente depois de entender o censo de tags e a semântica de sprites:
   projetar um codificador para o subconjunto verificado e testar ida e volta sinteticamente. **Não
   iniciado; bloqueado.**
5. **Formato de paleta (`.pal`).** Inspecionar arquivos `.pal` reais, comparar com o código de
   paletas do UNI2-IM e a pista comunitária Hantei-kun (se a licença permitir), e verificar se `.pal`
   pode ser analisado independentemente dos assets `BasePals` baseados em PNG.
6. **Dados de personagem (`.ha6`, `data/`, `script/`).** Estabelecer se `.ha6` é um contêiner ou dados
   de script compilado, e documentar somente o que for verificado. Nenhum parser até então.
7. **Contêiner de modelos de palco (`fbxex`).** Verificar independentemente o layout descrito em
   `wiki/Stage-models.md` do UNI2-IM contra entradas `bg.fbx.bin` reais e registrá-lo como CONFIRMED
   ou corrigir a wiki. Nenhum conversor até verificação.
8. **Caminho de substituição de áudio.** A wiki do UNI2-IM descreve substituição e conversão para Ogg
   Vorbis; verificar a nomenclatura exata de arquivos, entradas aceitas e comportamento de cache a
   partir da fonte e de experimentos.
9. **Formato de replay.** Investigar funções compactas de `uni2.replay` e arquivos de replay;
   documentar somente o layout verificado.
10. **Semântica de animação.** Investigar como padrões, sprites e temporização do jogo se relacionam.
    Nenhum compilador de animação está planejado até que a semântica de `.pat` seja confirmada.

## Depois: ferramentas e ecossistema (planned, gated)

- **Auxiliares de desenvolvimento de add-ons** (linter de manifesto, referência de API gerada a partir
  de bindings verificados) depois que a superfície Lua/nativa for reverificada contra a versão alvo.
- **Biblioteca auxiliar em C++** apenas para operações com testes e uma fronteira de licença clara;
  nenhum código GPL copiado.
- **Ferramentas MCP e skills adicionais** apenas quando respaldadas por capacidades novas verificadas e
  testadas com limites de entrada explícitos. Nenhuma ferramenta não testada será publicada. (O
  servidor MCP e as quatro skills da 0.2.0 estão prontos; veja a Fase 7.)
- **Exemplos e empacotamento** para fluxos verificados; nenhum asset binário.
- **Manutenção de traduções:** manter os espelhos completos pt-BR e espanhol sincronizados com cada
  mudança em inglês; revisão por falantes nativos é bem-vinda.

## Explicitamente fora de escopo por enquanto

- Redistribuir ou empacotar assets do jogo, conteúdo descriptografado do jogo ou texturas/áudio
  extraídos.
- Modificar o executável do jogo ou contornar expectativas de anti-cheat/integridade online.
- Suportar jogo online com dados do jogo modificados quando ambos os lados não estão patchados de
  forma idêntica.
- Afirmar compatibilidade em runtime para qualquer arquivo reconstruído sem um teste de runtime
  separado.

Veja [docs/pt-BR/research/open-questions.md](docs/pt-BR/research/open-questions.md) para o backlog de
pesquisa por trás desses itens e [docs/pt-BR/research/research-status.md](docs/pt-BR/research/research-status.md)
para o estado atual.
