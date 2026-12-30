---
name: uni2-improvement-mod-addons
description: Responder perguntas e orientar a autoria de add-ons, módulos, File Mods, pacotes de assets, APIs Lua/nativa, empacotamento e atualizações do UNI2-Improvement-Mod (UNI2-IM) usando documentação verificada na fonte fixada na v1.1.4. Use ao trabalhar com internos do UNI2-IM, addon.ini, Modules.ini, chamadas Lua uni2 ou API nativa de add-ons; nunca invente contratos de API não testados.
---

# Referência de add-ons e integração do UNI2-IM

Use esta skill quando uma tarefa envolver o UNI2-Improvement-Mod: manifestos de add-on, add-ons Lua
ou nativos, os 14 módulos de recursos, pacotes de assets (`BasePals`, `Patches`, `StageIcons`,
`Shaders`), File Mods, `repo.txt`, atualizações ou empacotamento de release.

## Regras de evidência

- A fonte de verdade fixada é `Zanaylo/UNI2-Improvement-Mod` no commit
  `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). Citações nos docs usam caminhos relativos a
  esse repositório.
- O `MODDING_GUIDE.md` e a `wiki/` do UNI2-IM são **afirmações**, não prova. Os docs registram
  divergências em
  [doc-source-discrepancies.md](../../docs/pt-BR/research/doc-source-discrepancies.md) — por exemplo,
  a API nativa é **versão 7** na fonte, não a v2 mostrada no guia (D-01), e a referência Lua omite
  várias funções registradas (D-02).
- Nomes e pertencimento a tabela de bindings Lua são auditados; tipos de argumento, contratos de
  retorno, threading e alguma semântica de evento são **UNKNOWN** a menos que os docs digam o
  contrário. Não apresente assinaturas adivinhadas como fato.
- O UNI2-IM é **GPL-3.0**; este repositório é MIT e não copia código ou cabeçalhos GPL. Ao discutir
  add-ons nativos, oriente o usuário a obter `AddonApi.h` do UNI2-IM e respeitar sua licença.
- O comportamento em runtime foi auditado na fonte, não reproduzido no Windows aqui. Rotule
  claramente afirmações de runtime específicas do Windows.

## Fluxo de trabalho

1. **Identifique a área** e pesquise/leia a página relevante com as ferramentas MCP
   `docs_search` / `docs_read` ou em `docs/improvement-mod/`:
   - Pasta de add-on, chaves de `addon.ini`, regras de carga e recarga:
     [addons.md](../../docs/pt-BR/improvement-mod/addons.md).
   - Chaves de módulo, padrões limpos vs. reparados, modo streamer e ativação transitória:
     [modules.md](../../docs/pt-BR/improvement-mod/modules.md).
   - Raízes/camadas de File Mods, `mod.ini` e descoberta de packs:
     [file-mods.md](../../docs/pt-BR/improvement-mod/file-mods.md).
   - Pastas de assets e validação:
     [asset-packs.md](../../docs/pt-BR/improvement-mod/asset-packs.md).
   - Tabelas globais `uni2` de Lua e ressalvas:
     [lua-api.md](../../docs/pt-BR/improvement-mod/lua-api.md).
   - Exports/struct do host da API nativa v7 e esqueleto ilustrativo:
     [native-api.md](../../docs/pt-BR/improvement-mod/native-api.md).
   - Store, `repo.txt`, manifestos, checksums, atualizações e empacotamento:
     [distribution-and-updates.md](../../docs/pt-BR/improvement-mod/distribution-and-updates.md).
   - Lista de verificação prática para autores e tabela de discrepâncias:
     [addon-development/README.md](../../docs/pt-BR/addon-development/README.md).
2. **Responda com detalhes fundamentados na fonte**: cite chaves de manifesto, tokens de módulo,
   caminhos, limites e referências de linha da fonte a partir dos docs. Se um detalhe não estiver
   documentado ou não foi auditado, diga **UNKNOWN** e explique como verificá-lo contra a fonte
   fixada ou um teste controlado no Windows.
3. **Sinalize armadilhas conhecidas** proativamente: `Assets = ...` é apenas exibição (D-04);
   desativar um add-on não reescreve `Modules.ini` (D-05); instalações GitHub precisam de um
   manifesto de release e ZIP, não de um zipball de branch (D-06); `addons/catalog.json` é entrada de
   empacotamento, não o catálogo ativo da store (D-07); downloads diretos exigem ZIP e mostram um
   aviso de não assinado (D-11); a ativação de módulos acontece antes do congelamento na inicialização;
   o modo streamer suprime oito módulos.
4. **Para pedidos de autoria**, siga
   [o guia de desenvolvimento de add-ons](../../docs/pt-BR/addon-development/README.md): manifesto
   mínimo, layout de pasta, requisitos de DLL x86, limites de segurança de Lua e lista de verificação
   de testes. Não afirme que um add-on funciona sem um teste em runtime. Não gere nem peça assets do
   jogo para empacotar.

## Mapa de referência

- [Visão geral do UNI2-IM](../../docs/pt-BR/improvement-mod/overview.md)
- [Discrepâncias documentação/fonte](../../docs/pt-BR/research/doc-source-discrepancies.md)
- [Status de pesquisa do projeto](../../docs/pt-BR/research/research-status.md)
- [Servidor MCP](../../docs/pt-BR/mcp/README.md)
