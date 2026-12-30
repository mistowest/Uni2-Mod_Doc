# Desenvolvimento de add-ons

Notas práticas e fundamentadas na fonte para escrever add-ons para o **UNI2-Improvement-Mod (UNI2-IM)**
no commit fixado `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). Esta página é um guia dos pontos
de integração verificados; os detalhes autoritativos e citações de linha estão em
[addons.md](../improvement-mod/addons.md), [lua-api.md](../improvement-mod/lua-api.md),
[native-api.md](../improvement-mod/native-api.md), [modules.md](../improvement-mod/modules.md),
[asset-packs.md](../improvement-mod/asset-packs.md) e
[distribution-and-updates.md](../improvement-mod/distribution-and-updates.md).

**Confiança:** as chaves de manifesto, caminhos, tokens de módulo, registros de API e regras de carga
abaixo são **CONFIRMED (source)**. Nenhum add-on deste repositório foi executado no jogo;
comportamento em runtime, a maioria dos contratos de argumento/retorno de Lua e o threading de callbacks
nativos são **UNKNOWN** e devem ser testados pelo autor.

> **Fronteira de licença.** O UNI2-IM é GPL-3.0. Este repositório é MIT e não distribui cabeçalhos nem
> código do UNI2-IM. Se você compilar um add-on nativo contra `AddonApi.h`, obtenha esse cabeçalho do
> UNI2-IM e cumpra sua licença e quaisquer obrigações aplicáveis ao seu add-on.

## Escolha o formato do add-on

| Formato | Chaves de manifesto | O que faz | Notas de runtime |
|---|---|---|---|
| Add-on Lua | `Entry` ou `Script` | Executa um script Lua 5.4 com a API global `uni2`. | Scripts Lua podem ser recarregados pelo gerenciador; a ativação de módulos ainda acontece apenas antes do congelamento na inicialização. |
| Add-on nativo | `Native` ou `Dll` | Carrega uma DLL x86 de 32 bits que exporta `UNI2_AddonInit` (e opcional `UNI2_AddonShutdown`). | Exige reinício; sem sandbox; a versão da API é 7. |
| Ativador de módulo | `Modules`, `Module` ou `EnablesModule` | Solicita um ou mais dos 14 módulos de recursos antes do congelamento. | Somente em memória; não edita `Modules.ini`; reinicie para mudar. |
| Asset pack | Pastas convencionais (`BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`) | Contribui com assets descobertos em pastas de add-ons habilitados. | A chave `Assets = ...` é apenas exibição (D-04). Reinicie após alterar assets. |
| Combinação | Qualquer uma das acima | Entrada Lua e/ou nativa mais módulos e/ou assets. | Se `Entry` e `Native` forem declarados, Lua carrega primeiro e o nativo carrega somente se Lua tiver sucesso. |

## Pasta e manifesto

Um add-on é uma subpasta direta de `UNI2-IM\Addons\` contendo `addon.ini`:

```text
UNI2-IM/Addons/my-addon/
  addon.ini
  main.lua              # if Entry = main.lua
  my-addon.dll          # if Native = my-addon.dll (x86)
  BasePals/             # optional
  Patches/              # optional
  StageIcons/           # optional
  Shaders/              # optional
```

### Manifesto mínimo de add-on Lua (sintético)

```ini
[Addon]
Id = my-lua-addon
Name = My Lua Add-on
Version = 1.0.0
Author = Your Name
Description = What it does.
Entry = main.lua
```

### Manifesto mínimo de add-on nativo (sintético)

```ini
[Addon]
Id = my-native-addon
Name = My Native Add-on
Version = 1.0.0
Native = my-native-addon.dll
```

### Manifesto mínimo de add-on de módulo/asset (sintético)

```ini
[Addon]
Id = my-stage-pack
Name = My Stage Pack
Version = 1.0.0
Modules = Stages
Assets = StageIcons
```

Lembre-se de que `Assets` é apenas descritivo: arquivos são encontrados por convenção de diretório em
qualquer add-on habilitado. `Modules = Stages` solicita o módulo `Stages` em memória para aquele
lançamento.

### Regras de manifesto a respeitar

- Apenas a seção `[Addon]` é lida por `AddonManifest::Parse` (`src/Addons/AddonManifest.cpp:75-138`).
  Outras seções são ignoradas ali; `[AddonSettings]` é tratada separadamente.
- `Id` deve ter 1–64 caracteres, não ser `.`/`..`, sem bytes ≤ 0x20 ou ≥ 0x7f e sem nenhum de
  `| [ ] / \ :`. Um id inválido ou ausente cai para o nome da pasta.
- `Entry`/`Script` e `Native`/`Dll` são resolvidos relativos à pasta do add-on com verificações de
  contenção que rejeitam caminhos absolutos, segmentos `..` e alvos de reparse que escapam
  (`src/Addons/AddonPaths.cpp:69-129`).
- Tokens de módulo são divididos por espaço, vírgula, `|` ou `;` e comparados sem diferenciar
  maiúsculas/minúsculas contra as 14 chaves do catálogo. Nomes de enum estilo `Id_Training` não são
  tokens válidos.
- Um `Name` ausente cai para o id.

## Regras de ativação de módulos

- A ativação de módulos por add-on roda **antes** de os módulos serem congelados; `Features::EnableTransient`
  altera apenas a flag em memória e nunca grava `Modules.ini` (`Features.cpp:60-82`).
- Após o congelamento, `IsLoaded` retorna o snapshot congelado; alternar um módulo em runtime exige
  reinício para afetar o comportamento carregado (`Features.cpp:98-145`).
- O modo streamer suprime oito módulos no congelamento, incluindo os ativados por add-ons: `Music`,
  `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`, `GamePatches`, `CharacterArt`, `ModPacks`.
- Desativar um add-on não desliga módulos em `Modules.ini`; trate o reinício como obrigatório (D-05).
- Tokens de módulo desconhecidos são ignorados.

## Add-ons Lua

- Lua 5.4 está embutido. Os arquivos de binding registram uma tabela global `uni2` com funções raiz e
  as subtabelas listadas em [lua-api.md](../improvement-mod/lua-api.md): `config`, `fs`, `mem`,
  `game`, `steam`, `replay`, `http`, `draw`, `music`, `image`, `ui`, `drop`, `codec`, `sound`,
  `rml`, `ws`, `missions`, `training` e `offsets`.
- A auditoria confirma **nomes e pertencimento a tabela** a partir das tabelas de registro. Ela **não**
  auditou tipos de argumento, valores de retorno, comportamento de erro ou threading de cada função.
  Não trate a lista curta do guia como completa: `MODDING_GUIDE.md` omite funções como
  `mem.write_u16`/`write_u8`, auxiliares de replay compacto e muitas funções de `ui` (D-02).
- Funções de `uni2.mem` leem e gravam memória do processo e `uni2.http` realiza requisições de rede;
  ambos são poderosos e inseguros se usados incorretamente. Não há sandbox.
- `uni2.fs.write` grava arquivos como o processo do jogo; mantenha execuções de teste isoladas e nunca
  mire os arquivos originais do jogo.
- Os nomes de evento de `uni2.on` no guia (`frame`, `hud`, `game_started`, `game_ended`, `shutdown`)
  são afirmações documentais; a semântica dos handlers não foi auditada.

Esta base não distribui um exemplo de add-on Lua testado porque os contratos por função não foram
verificados. Ao escrever um, inspecione a implementação correspondente em `LuaBindings*.cpp` no commit
fixado e teste em uma instalação controlada do jogo.

## Add-ons nativos

- O jogo é x86 de 32 bits (`uni2.exe` PE machine `0x14c`). A DLL deve corresponder a essa arquitetura e
  à convenção de chamada `__stdcall`.
- Exports: obrigatório `UNI2_AddonInit(const Uni2AddonHost*, const char* addonDir)` retornando `bool`;
  opcional `UNI2_AddonShutdown()`.
- A tabela do host é a versão **7** da API, não a v2 descrita em `MODDING_GUIDE.md` (D-01). Verifique
  `host->apiVersion` contra a versão que seu add-on realmente precisa.
- O loader chama `LoadLibraryA` e depois `UNI2_AddonInit`; ele não pré-verifica sua versão necessária.
  Se `UNI2_AddonInit` estiver ausente ou retornar `false`, o add-on falha e o módulo é liberado.
- A struct do host tem 66 campos cobrindo logging, handles de renderização, memória/assinaturas,
  callbacks, auxiliares de UI, hooks, estado do jogo, Steam/replay, config, netplay/espectador e
  display/entrada. Veja [native-api.md](../improvement-mod/native-api.md) para a lista de campos e o
  esqueleto ilustrativo (não testado).
- Threading de callbacks, tempo de vida de ponteiros, momento do shutdown e segurança de hooks **não**
  foram auditados nem testados. Hooks e escritas de memória podem travar o jogo ou corromper o estado.

## Pastas de assets

Coloque arquivos na pasta convencional dentro do diretório do add-on; eles são carregados de cada add-on
habilitado na ordem persistida:

| Pasta | Conteúdo esperado | Limites e notas |
|---|---|---|
| `BasePals/` | `chrNNN.png`, `chrNNN_v1.png`…, `chrNNN_p1.png`…, `chrNNN_p1_v1.png`… | Personagens 0–127, conjuntos 0–3, revisões 0–3. Sem validação de PNG; a primeira fonte vence; em cache por busca. |
| `Patches/` | Arquivos `*.pack` de nível superior | O id do pack é o nome completo do arquivo; duplicados: o primeiro vence; escaneado uma vez; formato interno não auditado. |
| `StageIcons/` | Exatamente `stage-icons.pack` | Magic `SICN`, versão 1, stamp/contagem no cabeçalho e diretório de cartões; escaneado uma vez. |
| `Shaders/` | `.hlsl`, `.ps`, `.fx`, `.slang`, `.glsl`, `.frag`, `.fsh` | A pasta do add-on é uma **semente**: copiada uma vez para `UNI2-IM\Shaders` e nunca sobrescrita; o runtime escaneia somente `UNI2-IM\Shaders`. |

Veja [asset-packs.md](../improvement-mod/asset-packs.md) para a ordem de busca exata e validação.

## Empacotamento e publicação

1. Coloque `addon.ini` na raiz da pasta do add-on (ou uma pasta ZIP de nível superior compartilhada; o
   loader a remove e busca até profundidade 2).
2. Publique uma GitHub Release com um asset ZIP e um `addon-manifest.json` (ou fallback
   `manifest.json`) descrevendo o asset de release e o SHA-256. Instalações GitHub resolvem o manifesto
   da release mais recente e um ZIP de release; **não há fallback de zipball do branch `main`** (D-06).
3. URLs diretas e links do Google Drive funcionam apenas para arquivos ZIP e sempre disparam o aviso
   `"Direct archive download without a signed release manifest or SHA-256 checksum."` e uma confirmação
   do usuário (D-11).
4. Listar no `addons/catalog.json` upstream é uma entrada de empacotamento para futuros pacotes oficiais
   de assets, não o catálogo ativo da store (D-07).
5. Add-ons instalados podem receber `.addon-source.json` (`url`, `tag`, `version`, `sha256`, `source`,
   `id`) do loader/store. Não o edite manualmente a menos que você saiba como o atualizador o comparará.
6. A higiene de arquivos importa: caminhos de entrada inseguros (absolutos, dois-pontos de unidade, `..`,
   caracteres de controle, nomes de dispositivo reservados do Windows) são erros duros; arquivos de
   executável/script/nativo disparam avisos de confirmação. Não há assinatura de código.

## Lista de verificação de testes para autores

- Teste em uma cópia ou com backups; nunca edite arquivos em `d/` e mantenha assets extraídos do jogo
  fora de qualquer repositório que você publique.
- Reinicie o jogo após alterar módulos, DLLs nativas, `addon.ini` ou pastas de assets; a recarga Lua
  não reexecuta a ativação de módulos e não descarrega plugins nativos.
- Verifique que um módulo do qual você depende está realmente habilitado em `UNI2-IM\Config\Modules.ini`
  (padrões limpos vs. reparados diferem; D-10) e não suprimido pelo modo streamer.
- Para add-ons nativos, verifique que a DLL é x86, exporta `UNI2_AddonInit`, verifica `apiVersion` e
  retorna `false` de forma limpa em hosts não suportados.
- Para add-ons Lua, verifique cada chamada `uni2` contra a fonte fixada e a versão alvo do UNI2-IM;
  nomes podem mudar entre versões.
- Nunca inclua assets do jogo ou dados extraídos em um add-on publicado, a menos que você tenha o
  direito de distribuí-los.

## Discrepâncias conhecidas entre guia e fonte relevantes para autores

| ID | Resumo |
|---|---|
| D-01 | A API nativa é versão 7 na fonte; o guia diz v2. |
| D-02 | A referência Lua do guia omite/descreve incorretamente funções. |
| D-03 | O guia lista 7 de 14 chaves de módulo. |
| D-04 | `Assets = ...` em `addon.ini` é apenas exibição. |
| D-05 | Desativar um add-on não desliga módulos nem descarrega assets imediatamente. |
| D-06 | Instalações GitHub exigem manifesto/ZIP de release; sem fallback de zipball da `main`. |
| D-07 | `addons/catalog.json` é uma entrada de empacotamento, não o catálogo ativo da store. |
| D-11 | Downloads diretos/Drive exigem ZIP e mostram um aviso de download sem assinatura. |

Detalhes completos e referências de linha:
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).
