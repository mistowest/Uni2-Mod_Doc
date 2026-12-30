# Discrepâncias entre documentação e código-fonte

O `MODDING_GUIDE.md`, a pasta `wiki/` e o `README.md` do UNI2-IM são úteis, mas ficam atrás do
código-fonte. Esta página registra divergências encontradas ao auditar o repositório no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (v1.1.4). **O código-fonte é tratado como autoritativo
para o comportamento do UNI2-IM**; as afirmações documentais são listadas para que os leitores não
sejam induzidos a erro.

Ao citar esta página em outro lugar, cite o ID da discrepância (D-01, D-02, …).

## D-01 — Versão da API nativa de add-ons: guia diz 2, fonte define 7

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:238` diz para usar `UNI2_ADDON_API_VERSION = 2`; `:255` verifica `host->apiVersion < 2u`; `:269` o chama de "`Uni2AddonHost` v2". |
| Fonte | `src/Addons/AddonApi.h:6` define `UNI2_ADDON_API_VERSION 7u`; `src/Addons/AddonManager.cpp:784` define `host.apiVersion = UNI2_ADDON_API_VERSION`; a struct de host se estende a partir de `AddonApi.h:86` com muitos callbacks além da descrição v2. |

**Impacto:** add-ons criados segundo o exemplo do guia ainda funcionam (verificam `< 2u`, que v7
satisfaz), mas desconhecem campos mais novos do host. A documentação deste repositório documenta v7.

## D-02 — Omissões e erros na referência da API Lua

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:139-224` "Referência rápida da API `uni2`" lista um subconjunto de funções. `:147` lista funções de `uni2.mem` terminando em `write_i32` e `read_rva_i32`/`write_rva_i32` sem `write_u16`/`write_u8`. `:144` lista eventos `frame`, `hud`, `game_started`, `game_ended`, `shutdown`; a raiz `setting` e o estilo de registro `on` estão representados apenas parcialmente. |
| Fonte | `src/Addons/LuaBindingsCore.cpp:1357-1372` registra funções raiz, incluindo `on` e `setting`; `:1393-1405` registra `mem.write_u16` e `mem.write_u8`; `:1448-1462` registra funções compactas de replay `is_compact`, `pack_compact`, `unpack_compact`, `inspect_compact`; `LuaBindingsMedia.cpp:759-774` registra `ui.image`, `ui.draw_image`, `ui.image_button`, `ui.selectable`, `ui.progress_bar`, `ui.get_clipboard`, `ui.begin_child`, `ui.end_child`, `ui.push_id`, `ui.pop_id`, `ui.begin_group`, `ui.end_group`, `ui.input_text_multiline`, muitos ausentes da linha de `ui` do guia. |

**Impacto:** autores de add-ons que dependem apenas do guia deixam de usar funções que existem. A
lista completa de registros verificados na fonte está em
[lua-api.md](../improvement-mod/lua-api.md). Os nomes são confirmados na fonte; semânticas
individuais não foram auditadas.

## D-03 — Lista de módulos: guia lista 7 de 14 chaves

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:296-297` diz que os valores suportados de `Modules =` são `Stages`, `Graphics`, `GamePatches`, `Music`, `Subtitles`, `VoicesAndSound`, `CharacterArt`. |
| Fonte | `src/Core/Config/FeatureCatalog.cpp:5-20` define 14 módulos: esses sete mais `Privacy`, `NetcodePatches`, `NetplayWindow`, `Training`, `Palettes`, `Replays`, `ModPacks`. `src/Addons/AddonManager.cpp:960-974,1028-1042` resolve qualquer uma das 14 chaves sem diferenciar maiúsculas/minúsculas. |

**Por que a confusão:** os sete listados são os módulos "pesados" que têm padrão 0 em
`src/Core/Config/settings.def:285-298`; os outros sete têm padrão 1 ali. Todas as 14 são tokens
válidos.

## D-04 — `Assets = ...` em `addon.ini` é apenas exibição

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:283-294` apresenta `Modules = ...` e `Assets = ...` como ativação de módulos e fornecimento de assets, e `:299-303` lista pastas de assets "reconhecidas automaticamente em add-ons ativados". |
| Fonte | `src/Addons/AddonManifest.cpp:131-132` armazena `Assets` como string; o loader apenas o exibe (`src/ModLoader/LoaderUi.cpp:613-614`). Consumidores varrem `UNI2-IM\Assets\<Type>` e depois cada pasta de add-on habilitado (`BasePals.cpp:96-105`, `BundledPack.cpp:114-117`, `StageIcons.cpp:93-99`, `BundledShaders.cpp:115-118`), independentemente do campo `Assets`. |

**Impacto:** pastas de assets funcionam por convenção de diretório em qualquer add-on habilitado;
`Assets` é texto descritivo, não um portão.

## D-05 — Desativar um add-on não desliga módulos nem descarrega assets

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:305`: "Quando o add-on é desativado no `UNI2ModLoader.exe`, o módulo volta a ficar desligado e seus assets não são carregados." |
| Fonte | A ativação de módulos acontece uma vez antes do congelamento (`AddonManager.cpp:1022-1044`, `Features.cpp:60-82`). `AddonManager::SetEnabled` apenas reescreve a configuração e recarrega Lua quando aplicável; add-ons nativos exigem reinício, e módulos declarados por um add-on definem `g_needsRestart` (`AddonManager.cpp:1097-1138`). Desativar não reescreve `Modules.ini` nem limpa flags congeladas. Caches/varreduras únicas de assets persistem (`BasePals.cpp:143-176`, `BundledPack.cpp:107-123`, `StageIcons.cpp:173-176`). |

**Impacto:** trate reiniciar como obrigatório após alternar módulos ou add-ons nativos, e não espere
que `Modules.ini` mude automaticamente.

## D-06 — Instalação de repositório GitHub não tem fallback de zipball da `main`

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:313`: "Publique um `.zip` na aba **Releases** (ou deixe apenas o branch `main` — o Mod Loader também sabe baixar o zipball automaticamente!)". |
| Fonte | Instalações via GitHub resolvem o manifesto da release mais recente (`addon-manifest.json`, fallback `manifest.json`) e um asset ZIP da release (`src/ModLoader/AddonReleaseFetch.cpp:8-82`, `src/ModLoader/AddonStore.cpp:1161-1203`). Nenhum caminho de branch/zipball foi encontrado. |

## D-07 — `addons/catalog.json` é uma entrada de empacotamento, não o catálogo ativo

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:277` diz que um add-on pode anexar `addon-manifest.json` à sua GitHub Release e "ser listado em `addons/catalog.json` para aparecer na loja do UNI2 Mod Loader". |
| Fonte | `addons/catalog.json` é lido apenas por `tools/package_addons.ps1:56-75` para emitir entradas no asset de release `addons-manifest.json`; clientes buscam `addons-manifest.json` na release oficial mais recente (fallback arquivo local) e/ou `repo.txt` (`AddonStore.cpp:1302-1391`). O `addons/catalog.json` versionado é `{"schemaVersion":1,"externalAddons":[]}`. |

**Impacto:** o `addon-manifest.json` da release é o que os clientes leem para um add-on externo;
listar em `catalog.json` afeta apenas futuros pacotes oficiais.

## D-08 — Contagem de arquivos de instalação/desinstalação e local das configurações

| Lado | Evidência |
|---|---|
| Docs | `README.md:19` lista três executáveis (`dinput8.dll`, `UNI2ModLoader.exe`, `UNI2IMUpdater.exe`), mas `README.md:27,29` diz "delete those files"/"Same two files"; `wiki/Installing.md:9,17` diz "two files" e "delete both files". `README.md:60` diz que toda configuração vive no ini ao lado da DLL; `wiki/The-ini-file.md:9-24` omite `Addons.ini`, `ModLoader.ini` e `RepoSync.ini`. |
| Fonte | `tools/package.ps1:77-91` empacota três executáveis. As configurações estão divididas entre `UNI2-IM\Config\*.ini` e `Data\*.ini` (`src/Core/Config/ConfigLayout.cpp:17-53`), incluindo `Config\Addons.ini` (`:27`); o loader também armazena `Config\ModLoader.ini` e `UNI2ModLoader.ini` ao lado do loader. |

## D-09 — A lista de rede/privacidade está incompleta

| Lado | Evidência |
|---|---|
| Docs | `README.md:90-102` diz "This is everything it does over the network" e lista verificação de atualizações, atualizações, compartilhamento de paletas e envio de replays. |
| Fonte | Também ativos na rede: verificações de atualização de add-ons e sincronização de `repo.txt` (padrão `CheckAddonUpdates=1`, `src/Core/Config/settings.def:29`; `AddonUpdateCheck.cpp:1472-1479`), downloads de catálogo/manifesto/ícone/ZIP do loader (`AddonStore.cpp:1336-1468`) e `UpdateOnStart` opcional (`LoaderConfig.cpp:196-205`). |

**Impacto:** nenhuma evidência de telemetria foi encontrada, mas o inventário de rede documentado não
é exaustivo.

## D-10 — Padrões de módulos de instalação limpa vs. reparo não documentados

| Lado | Evidência |
|---|---|
| Docs | Nenhum doc revisado do UNI2-IM explica a diferença. |
| Fonte | Uma divisão realmente limpa grava `default_ini.h:208-223` com todas as 14 chaves de `[Modules]` = 1; reparo posterior/chaves ausentes usam `settings.def:285-298`, onde 7 são 1 e 7 são 0 (`ConfigBoot.cpp:22-46`, `ConfigFiles.cpp:135-174`, `Settings.cpp:202-218,348-369`). A base limpa do loader espelha a divisão de 7 ativas (`LoaderConfig.cpp:132-170`). |

## D-11 — "Fallback de branch" de manifesto de release externa e pacotes do Drive

| Lado | Evidência |
|---|---|
| Guia | `MODDING_GUIDE.md:317-320` diz que colar um link do Google Drive instala um pacote de vários add-ons "de uma só vez". |
| Fonte | Downloads diretos/do Drive são suportados (`AddonStore.cpp:733-782,1205-1287`) e ZIPs de múltiplos add-ons são detectados, mas todo arquivo direto/do Drive dispara o aviso "Direct archive download without a signed release manifest or SHA-256 checksum" e exige confirmação do usuário; o arquivo deve ser um ZIP. |

## D-12 — Afirmações de formato da wiki do UNI2-IM: partes verificadas e incógnitas restantes

Estas não são contradições com a fonte; são afirmações documentais verificadas contra o jogo
instalado e a fonte onde possível. Os levantamentos somente leitura da 0.4.0 (E-010–E-020) mudaram
o status de vários itens:

- `wiki/Stage-models.md` descreve o contêiner `fbxex`, formatos DDS (DXT1/3/5, sem mipmaps),
  cabeçalhos `.img`, e afirma que palcos são pastas soltas em `bg\bgNNN`.
  - **Verificado estruturalmente (CONFIRMED para os bytes observados):** 29 diretórios de palco
    (`bg001`–`bg028`, `bg090`) contêm `bg.fbx.bin`; todos os 29 começam com `fbxex\0\0\0` + 8 bytes
    zero de cabeçalho, contêm 4 blocos e são analisados sem problemas; contagens/ordem/nomes/tipos/
    quadros de animação coincidem com `bg.fbx.json` em 29/29 (valores de material coincidem até o
    arredondamento decimal do JSON em 6 palcos). Os diretórios de palco contêm 735 `.dds` (DXT1
    443, DXT5 270, DXT3 22; nenhum DDS de palco tem `mipmap_count > 1`). Todas as 84 entradas
    `.img` têm cabeçalho de cinco i32 `(0, 7, 2, dword3, dword4)`, e `StageArchive.cpp:67-72`
    verifica os primeiros 8 bytes como magic. Veja
    [fbxex-stage-model.md](../formats/fbxex-stage-model.md), E-017 e E-018.
  - **Não verificado / corrigido:** na instalação inspecionada, os arquivos de palco são entradas
    de arquivo dentro de `d/`, não um diretório `bg\` solto; a descrição de "pasta solta" se
    aplica, no máximo, a pastas de overlay de mods (`UNI2-IM\Mods\bg\...`). A afirmação de que o
    mod "rebuilds all 28 shipped stages byte for byte" não foi verificada aqui: 29 diretórios
    contêm `bg.fbx.bin` (incluindo `bg090`), e este projeto não tem escritor de modelos nem teste
    independente de reconstrução byte a byte. A semântica de conversão/renderização em runtime
    permanece **UNKNOWN**.
- `wiki/Voices-and-sound.md` afirma que a engine só lê WAV de seu próprio arquivo, WAV solto toca em
  silêncio e Ogg Vorbis é necessário (WAV/MP3 são convertidos e armazenados em cache).
  - **Observado (CONFIRMED apenas para o contêiner):** todas as 11.907 entradas `.wav` são
    RIFF/WAVE PCM, tag 1, 48 kHz, 16 bits, 0 erros de parsing (E-020). As afirmações de
    substituição/arquivo solto em runtime não são verificadas aqui; nosso kit não processa áudio.
- `wiki/Palettes.md` afirma que `.pal` é o formato próprio do jogo "the one Hantei-kun writes".
  - **Observado (CONFIRMED apenas para a estrutura):** 114 arquivos `.pal` têm 133.136 B cada, com
    cabeçalho `(65535, 1, 0, 130)` e 130 blocos de 1.024 B; o RGB do bloco 0 coincide com as
    entradas RGB de `PLTE` dos 30 PNGs `BasePals` distribuídos (apenas correlação observada). O
    formato binário de `.pal` e a semântica de slot/fantasia em runtime permanecem **UNKNOWN**; o
    registro permanece `unknown` sem ferramentas. Veja E-014.

## Relatando novas discrepâncias

Adicione uma entrada com um ID, os dois lados, referências de linha e o impacto. Verifique primeiro
contra o commit fixado; se o upstream mudou, anote o novo commit.
