# Distribuição, catálogos e atualizações

O UNI2-IM distribui três executáveis, dois scripts de empacotamento e vários manifestos JSON/INI
distintos. Esta página os separa, descreve o fluxo de instalação/atualização verificado na fonte e
lista os controles de segurança e seus limites.

**Confiança:** CONFIRMED (source) para formatos de manifesto, verificações de host, regras de
checksum, limites de arquivo, saída de empacotamento e fluxo de atualização no commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. Comportamento de rede (redirecionamentos WinINet/TLS,
limites da API do GitHub), bloqueio de arquivos do Windows e fluxos de GUI em runtime **não foram
executados** aqui e continuam UNKNOWN.

## Os manifestos e o que lê cada um

Cinco arquivos de nome semelhante têm donos e consumidores diferentes:

| Arquivo | Escrito por | Lido por | Papel |
|---|---|---|---|
| `UNI2-IM\Addons\<folder>\addon.ini` | Autor do add-on | Jogo, loader | Manifesto de add-on instalado (seção `[Addon]`). |
| `UNI2-IM\Addons\<folder>\.addon-source.json` | Loader/store/atualizador | Store, atualizador no jogo | Metadados de origem: `url`, `tag`, `version`, `sha256`, `source`, `id` (`src/ModLoader/AddonStore.cpp:29-44,333-347`). |
| `addons/catalog.json` (repositório upstream) | Mantenedores | Apenas `tools/package_addons.ps1` | Entrada de empacotamento `{"schemaVersion":1,"externalAddons":[...]}`; versionado vazio (`addons/catalog.json:1-4`). **Não** é o catálogo de runtime. |
| `addons-manifest.json` (asset de release oficial) | `tools/package_addons.ps1` | Loader/store, atualizador no jogo | Esquema v2: pacote oficial de assets mais catálogo (`modVersion`, `assetsName`, `assetsBytes`, `assetsSha256`, `addonCount`, `addons[]`). |
| `addon-manifest.json` (fallback `manifest.json`) na release do GitHub de um add-on | Autor externo do add-on | `AddonReleaseFetch` | Metadados da release mais recente por add-on + nome/SHA-256 do asset ZIP. |
| `manifest.json` em uma release do núcleo | `tools/package.ps1` | `UNI2IMUpdater.exe` | Manifesto de checksum do núcleo com esquema v1: `version`, `tag`, `channel`, `os`, `arch`, `assetName`, `sha256`, nomes de entrada, `variants`. |

`addons/catalog.json` **não** é o catálogo ativo da store (D-07): os clientes buscam
`addons-manifest.json` da release oficial mais recente (fallback cópias locais) e acrescentam entradas
de `repo.txt` (`src/ModLoader/AddonStore.cpp:1302-1391`).

## Empacotamento

### Núcleo (`tools/package.ps1:65-118`)

- Compila `UNI2_IM.vcxproj`, `UNI2ModLoader.vcxproj`, `UNI2IMUpdater.vcxproj`, a menos que
  `-SkipBuild`.
- Prepara exatamente `dinput8.dll`, `UNI2ModLoader.exe`, `UNI2IMUpdater.exe`; remove
  `steam_appid.txt`; compacta em `export/UNI2-Improvement-Mod-<version>-dll-only.zip`.
- Grava `export/manifest.json` (esquema 1) com o SHA-256 em minúsculas do ZIP, os três nomes de
  entrada e um array `variants` (`dll-only`).

### Pacote de assets (`tools/package_addons.ps1:37-87`)

- Copia `resource/basepals`, `resource/patches`, `resource/stageicons` e
  `resource/shaders/examples` (excluindo `examples.zip`) para `export/UNI2-IM-Assets-<version>/` em
  `BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`.
- Compacta em `UNI2-IM-Assets-<version>.zip`, calcula tamanho e SHA-256 em minúsculas.
- Converte entradas de `addons/catalog.json` em itens de catálogo com `source: "github"`, `repo` e
  `url = repo`; nenhuma URL de download ou checksum por add-on é emitida aqui (`:56-75`).
- Grava `export/addons-manifest.json` (esquema 2).

### Automação do repositório

No commit fixado, `.github/workflows/` contém apenas `wiki.yml` (publica `wiki/*.md` na wiki do
GitHub). Não há workflow de build de release, assinatura ou atestação versionado. `README.md:85-88` diz
que toda release é construída no GitHub com uma atestação verificável; essa afirmação é uma declaração
documental não demonstrada pela automação versionada (o próprio processo de release não foi
observado). Veja [doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

## Caminhos de instalação do loader e da store

`UNI2ModLoader.exe` gerencia add-ons, File Mods, alternâncias de módulo, atualização de catálogo e
inicialização do jogo (`src/ModLoader/`). Ele encontra o jogo pelo próprio diretório,
`UNI2ModLoader.ini [Loader] GameDir`, ou pela biblioteca Steam do app `2076010`
(`src/ModLoader/LoaderConfig.cpp:61-95`; `src/Core/info.h:31-34`).

`AddonStore` aceita:

- pastas locais e ZIPs,
- URLs HTTPS e links do Google Drive,
- URLs de repositório GitHub (`https://github.com/<owner>/<repo>`),
- itens do catálogo oficial e assets de release,
- entradas de `repo.txt`.

Arrastar e soltar vai para `AddonStore` somente se a pasta solta, um filho direto ou qualquer entrada
ZIP contiver `addon.ini`; caso contrário, vai para `PackStore` como File Mod
(`src/ModLoader/LoaderUi.cpp:1554-1606,1686-1700`; `src/ModLoader/Main.cpp:80-94`).

### Instalação via repositório GitHub

- URLs de repositório devem ser analisáveis como `https://github.com/<owner>/<repo>` (owner/repo com
  1–100 caracteres de `[A-Za-z0-9._-]`, não `.`/`..`)
  (`src/ModLoader/AddonCatalog.cpp:281-338`).
- A resolução usa o `addon-manifest.json` da release mais recente (fallback `manifest.json`) e um asset
  ZIP de release (`src/ModLoader/AddonReleaseFetch.cpp:8-82`;
  `src/ModLoader/AddonStore.cpp:1161-1203`). **Não há fallback de branch nem de zipball da `main`**
  (D-06), apesar de `MODDING_GUIDE.md:313`.

### Instalação por URL direta e Google Drive

- URLs diretas devem ser HTTPS, host não vazio, sem caracteres de controle e sem userinfo `@`
  (`AddonCatalog.cpp:110-174`). O suporte a host do Google Drive é limitado a `drive.google.com` e
  `drive.usercontent.google.com` com IDs de arquivo de 1–128 caracteres `[A-Za-z0-9_-]`
  (`AddonStore.cpp:356-408`); downloads repetem uma vez pelo formulário HTML de confirmação
  (`:733-782`).
- Todo arquivo direto/do Drive recebe o aviso `"Direct archive download without a signed release
  manifest or SHA-256 checksum."`, não tem verificação de checksum e exige confirmação do usuário
  (`AddonStore.cpp:1248-1287`). Deve ser um ZIP.

### Instalação por asset de release

- URLs de download devem passar em `IsTrustedGitHubUrl` (`https://`, host exato `github.com` /
  `api.github.com` ou um host com mais de 22 caracteres terminado em `.githubusercontent.com`, sem
  userinfo `@`) (`AddonCatalog.cpp:161-187`). O parsing de asset de release usa uma allowlist de host
  ainda mais estrita (`github.com`, `api.github.com`, `objects.githubusercontent.com`,
  `release-assets.githubusercontent.com`) (`src/Web/GitHubRelease.cpp:59-86,88-135`).
- Tratamento de SHA-256 (`AddonStore.cpp:1055-1159`): uma divergência é falha dura; um checksum ausente
  ou malformado em uma instalação normal de add-on é aviso e exige confirmação. Durante a
  **inicialização oficial de assets**, qualquer aviso de inspeção aborta a instalação
  (`AddonStore.cpp:2280-2397`).

### Inspeção de arquivos e pastas

Fontes: `src/ModLoader/AddonCatalog.cpp:203-279`; `src/ModLoader/AddonStore.cpp:419-672`;
`src/Core/Formats/ZipArchive.cpp:19-22`; `src/Web/Http.cpp:19-25`.

- ZIPs devem ter magic `PK`, listagem não vazia e apenas caminhos de entrada seguros (sem barra
  inicial, `:`, caracteres de controle, `.`/`..`, segmentos com ponto/espaço final ou nomes de
  dispositivo reservados do Windows). Qualquer caminho inseguro é erro duro.
- ZIPs com 500 MiB ou mais recebem um aviso de arquivo grande.
- Extensões bloqueadas de executável/script (`.exe .com .bat .cmd .ps1 .psm1 .vbs .vbe .js .jse .wsf
  .wsh .msi .msp .scr .pif .hta .lnk .reg .inf .cpl .jar .sys .drv .ocx .url`) e extensões de binário
  nativo (`.dll .asi .pyd .node`) produzem **avisos que exigem confirmação**, não rejeição
  incondicional.
- Instalações por pasta rejeitam qualquer reparse point (`FILE_ATTRIBUTE_REPARSE_POINT`) como erro duro
  e escaneiam o conteúdo recursivamente.
- A extração prepara em `%TEMP%\uni2_addon_stage_<tick>`. Limites de ZIP: diretório central de 32 MiB,
  16.384 entradas, 64 MiB por entrada, 256 MiB extraídos no total; CRCs são verificados e alvos de
  reparse são recusados.
- Limites HTTP: timeout de conexão de 20 s, timeout de recebimento de 60 s, teto de texto de 4 MiB,
  teto de download de 512 MiB, flags no-cache/no-UI, status HTTP ≥ 400 falha. SHA-256 usa CryptoAPI.

### Layout instalado e metadados

- Uma única raiz ZIP top-level compartilhada é removida; a descoberta de `addon.ini` vai até
  profundidade 2. Vários add-ons em um ZIP instalam em pastas individuais; uma pasta única atualiza no
  lugar. Arquivos sem manifesto são copiados como árvore para uma pasta de add-on, ou para
  `<game>\mods\<fallback>.zip` quando o caminho é uma instalação de pack
  (`AddonStore.cpp:784-1053,1128-1158,1259-1286`).
- `.addon-source.json` é gravado apenas para instalações de pasta única e armazena o SHA esperado se
  fornecido, caso contrário o SHA calculado quando disponível
  (`AddonStore.cpp:1042-1048,1211-1218`).
- Nomes de pasta de add-on são saneados para alfanuméricos mais `- _ . space`, aparados, máximo de 64
  caracteres, radicais de dispositivo reservados rejeitados, com fallback `addon`
  (`AddonStore.cpp:194-256`).
- Ícones são baixados apenas de URLs GitHub confiáveis para `UNI2-IM\Cache\AddonIcons\`, devem ter de
  8 bytes a 2 MiB com magic PNG, caso contrário são apagados/pulados
  (`AddonStore.cpp:435-454,1393-1419`).

### Inicialização oficial de assets

Na inicialização do loader, se um diretório de jogo for válido, `HasImAssets` for falso (pastas
BasePals/Patches/StageIcons ausentes), `OfficialAssetsInstalled` estiver definido e a store estiver
ociosa, o loader inicia a inicialização do pacote oficial (`src/ModLoader/LoaderUi.cpp:1078-1118`;
`src/ModLoader/LoaderConfig.cpp:221-240`). Ele busca a release mais recente, analisa
`addons-manifest.json`, cai para escanear assets de release em busca de um `.zip` cujo nome contenha
`IM-Assets`, baixa para `%TEMP%`, verifica SHA-256 quando presente, inspeciona o ZIP, extrai para um
diretório temporário, verifica reparse points, copia para `UNI2-IM\Assets` e define
`[Loader] OfficialAssetsInstalled=1` (`AddonStore.cpp:2218-2397`).

## Atualizações de add-ons no jogo e `repo.txt`

- `AddonUpdateCheck::Start` roda durante `AddonManager::Initialize`. Ele inicia quando o diretório do
  jogo tem um `repo.txt` não vazio, ou quando `[Mod] CheckAddonUpdates` (padrão `1`) está habilitado e
  pelo menos um add-on está instalado (`src/Addons/AddonUpdateCheck.cpp:1472-1479`;
  `src/Core/Config/settings.def:29`).
- `repo.txt` aceita `owner/repo`, `https://github.com/owner/repo`, URLs diretas `http(s)://` e links de
  arquivo do Google Drive/GitHub direto; comentários começam com `#` ou `;`, entradas são
  deduplicadas (`src/ModLoader/RepoList.cpp:15-122,177-238`). O parser aceita URLs diretas `http://`,
  mas os caminhos de instalação exigem HTTPS, então essas entradas são efetivamente inutilizáveis
  (`RepoList.cpp:201-220`; `AddonUpdateCheck.cpp:897-898`; `AddonStore.cpp:1215-1218`).
- O loader lê `repo.txt` do diretório do jogo e do diretório do loader e os mescla; a verificação no
  jogo lê apenas o diretório do jogo (`AddonStore.cpp:1289-1300`;
  `AddonUpdateCheck.cpp:869-873`).
- Snapshots instalados vêm de `addon.ini` mais `.addon-source.json`. Add-ons sem URL de origem (ou que
  correspondem ao repositório oficial) consultam o `addons-manifest.json` oficial; outros repositórios
  GitHub consultam o próprio manifesto da release mais recente
  (`AddonUpdateCheck.cpp:1003-1027,1056-1170`).
- **Aplicar:** exige uma URL de download GitHub confiável; verifica o checksum quando presente
  (ausente/malformado avisa, divergência falha); inspeciona o ZIP; avisos de conteúdo são suprimidos
  somente quando não há avisos e o dono do repositório coincide com o dono do repositório oficial, caso
  contrário exigem confirmação (`AddonUpdateCheck.cpp:783-806,1243-1318`).
- A extração prepara em `%TEMP%\uni2_ingame_addon_<tick>` e copia sobre o alvo **sem apagar arquivos
  obsoletos** (`AddonUpdateCheck.cpp:955-1001`). Add-ons puramente Lua agendam `ReloadLua`; todos os
  outros exigem reinício (`:1220-1240`).
- Arquivos sem manifesto sincronizados de `repo.txt` viram File Mods em `<game>\mods` e são rastreados
  em `UNI2-IM\Config\RepoSync.ini [Packs]` (`AddonUpdateCheck.cpp:682-747,808-953`;
  `RepoList.cpp:124-147,277-310`).

### Comparação de versões

`AddonCatalog::NeedsUpdate` remove um `v` inicial. Se ambas as versões forem numéricas, compara até
quatro inteiros (`sscanf("%d.%d.%d.%d")`): maior atualiza, menor pula, igual cai para divergência de SHA
somente quando ambos os SHAs estão presentes. Caso contrário, compara tags sem diferenciar
maiúsculas/minúsculas, depois SHA, depois trata qualquer versão/tag remota não vazia como atualização
(`src/ModLoader/AddonCatalog.cpp:363-378,645-683`; `src/Web/GitHubRelease.cpp:14-28,167-186`).
Sufixos de pré-release ou não numéricos **não** são ordenados com regras semver.

## Verificação de atualização do núcleo e atualizador

- **Verificação:** roda quando `[Mod] CheckForUpdates` (padrão `1`) está habilitado. Requisita
  `https://api.github.com/repos/Zanaylo/UNI2-Improvement-Mod/releases?per_page=30`, filtra rascunhos e
  pré-releases, ordena por versão numérica decrescente e compara com `UNI2_IM_VERSION`
  (`src/Core/info.h:23-25`; `src/Web/UpdateCheck.cpp:20-135,230-247`;
  `src/Core/Config/settings.def:28`). Pular uma atualização armazena `[Mod] SkippedUpdate`.
- **Passagem no jogo:** `UpdateInstall` espera até 15 s para os dados de save ficarem ociosos, lança
  `UNI2IMUpdater.exe --update --parent <pid>`, descarrega o INI e sai. Exige o atualizador ao lado de
  `uni2.exe` (`src/Web/UpdateInstall.cpp:16-133`).
- **Atualizador autônomo:** localiza a pasta do jogo/Steam e lê a versão do DLL instalado nos
  metadados de versão PE (`src/Updater/Standalone.cpp:179-218,235-315`). Seleciona um ZIP de release
  não mínimo (exato `UNI2-Improvement-Mod-<version>.zip`, senão o primeiro não `-minimal.zip`, senão
  qualquer `.zip`) (`src/Web/ReleasePackage.cpp:27-41,184-195`), baixa o ZIP e o `manifest.json` da
  release, exige um SHA-256 exato de 64 hex que coincida com o arquivo, e rejeita manifestos
  ausentes/divergentes (`ReleasePackage.cpp:43-56,147-180,197-274`).
- **Entradas ZIP permitidas:** apenas `dinput8.dll`, `UNI2IMUpdater.exe`, `UNI2ModLoader.exe` e
  arquivos sob `UNI2-IM/Assets/` ou `UNI2-IM\Assets\`; `dinput8.dll` é obrigatório
  (`ReleasePackage.cpp:107-180,276-298`).
- **Aplicar/rollback:** prepara em `UNI2-IM\Updater\stage`, faz backup dos três executáveis em
  `UNI2-IM\Updater\backups\<tag>-<UTCstamp>`, copia os executáveis preparados e faz rollback dos
  arquivos tocados em caso de falha (`src/Updater/Standalone.cpp:220-233,317-378`;
  `src/Updater/Install.cpp:229-283`). O relançamento tenta `steam://rungameid/2076010`, depois
  `uni2.exe` (`src/Updater/Install.cpp:285-317`).
- **Assets preparados:** o atualizador não substitui `UNI2-IM\Assets` diretamente. Na próxima
  inicialização, `StagedAssets::Install` move `UNI2-IM\Updater\stage\UNI2-IM\Assets` para o lugar
  somente se o `dinput8.dll` preparado coincidir com o tamanho e a hora da última escrita do DLL
  instalado (`src/Core/Boot/StagedAssets.cpp:20-34,57-74`).

## Avaliação de segurança

**Controles presentes (confirmados na fonte):**

- Requisito de HTTPS e allowlists de host para downloads de add-on/atualização.
- Tetos estruturais de ZIP, verificações de CRC, rejeição de travessia de caminho e nomes reservados.
- Rejeição de reparse point durante inspeção de pasta/ZIP e instalação de assets preparados.
- Validação SHA-256 com recusa dura em divergência para assets de release e atualizações do núcleo.
- Allowlist do atualizador do núcleo, backup de executáveis e rollback.
- Prompts de confirmação do usuário para conteúdo de executável/script/nativo e downloads diretos/Drive.

**Limites (confirmados na fonte):**

- **Sem assinatura de código ou verificação de assinatura** de arquivos. O atualizador verifica
  SHA-256 contra `manifest.json` buscado por HTTPS/GitHub, não uma assinatura criptográfica.
- Checksums ausentes ou malformados em instalações normais de add-on são avisos, não falhas.
- Arquivos diretos e do Drive não têm checksum algum.
- Arquivos de executável, script e DLL nativa são avisos que os usuários podem confirmar, não
  bloqueios. Uma vez instalados, DLLs nativas e scripts Lua rodam com privilégios do jogo/usuário.
- `repo.txt` pode disparar downloads/instalações automáticos. Entradas diretas/Drive sempre avisam e
  exigem confirmação; entradas GitHub com checksum válido e sem avisos podem finalizar em alguns
  caminhos sem confirmação.
- As verificações de host confiável diferem entre `AddonCatalog` e o parsing de asset de release (veja
  acima).
- A lista de rede/privacidade no `README.md:90-102` upstream omite verificações de atualização de
  add-ons e sincronização de `repo.txt` (padrão `CheckAddonUpdates=1`), downloads de
  catálogo/manifesto/ícone/ZIP do loader e `UpdateOnStart` opcional (D-09). Nenhuma telemetria foi
  encontrada no código auditado, mas o inventário do README está incompleto.

## Comportamento de runtime não verificado

Não testado no Windows aqui: redirecionamentos/TLS/proxy WinINet, limites de taxa da API do GitHub sem
autenticação, resultados da Lixeira, relançamento por URI Steam, corridas de bloqueio de arquivo entre o
jogo, `UNI2IMUpdater.exe --update` e `StagedAssets::Install`, semântica de insensibilidade a
maiúsculas/reparse do Windows, fluxos de confirmação GUI e empacotamento PowerShell.

## Fontes

- `src/Addons/AddonUpdateCheck.cpp:42-45,783-806,869-1001,1056-1170,1210-1250,1465-1490`
- `src/ModLoader/AddonCatalog.cpp:110-338,363-378,380-476,478-643,645-683`
- `src/ModLoader/AddonStore.cpp:29-44,194-256,333-454,493-672,733-782,784-1287,1289-1300,1336-1468,2218-2397`
- `src/ModLoader/AddonReleaseFetch.cpp:8-82`
- `src/ModLoader/RepoList.cpp:15-147,177-238,277-310`
- `src/ModLoader/LoaderConfig.cpp:43-115,172-240`
- `src/ModLoader/PackStore.cpp:94-158,219-374`
- `src/Core/Formats/ZipArchive.cpp:19-22`; `src/Web/Http.cpp:19-25`
- `src/Web/GitHubRelease.cpp:14-28,59-135,167-186`; `src/Web/UpdateCheck.cpp:20-135,230-247`
- `src/Web/UpdateInstall.cpp:16-133`; `src/Web/ReleasePackage.cpp:13-56,107-180,197-300`
- `src/Updater/Standalone.cpp:179-233,235-378`; `src/Updater/Install.cpp:184-317`
- `src/Core/Boot/StagedAssets.cpp:20-34,57-74`
- `tools/package.ps1:65-118`; `tools/package_addons.ps1:37-87`; `addons/catalog.json`
- `src/Core/info.h:3-34`; `src/Core/Config/settings.def:28-29`
- `README.md:85-102`; `MODDING_GUIDE.md:277,313,317-320` (afirmações documentais)
