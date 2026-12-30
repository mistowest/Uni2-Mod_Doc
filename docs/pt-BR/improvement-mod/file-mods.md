# File mods (substituição virtual de arquivos)

O UNI2-IM permite que mods substituam arquivos que o jogo abre por nome sem tocar em `d/`. Ele
intercepta as APIs de arquivo do Win32 (`CreateFileA/W`, `GetFileAttributesA/W`) e serve arquivos
correspondentes de um índice virtual construído a partir de várias camadas. Esta página descreve o
comportamento verificado na fonte no commit `0fb16f9d...`.

**Confiança:** CONFIRMED (source) para raízes, busca, ordem de camadas e parsing de `mod.ini`. O
momento de carga em runtime (por exemplo "captado em cerca de meio segundo") é uma afirmação da wiki
do UNI2-IM e está rotulado como tal onde mencionado.

## Raízes de substituição

| Raiz | Fonte |
|---|---|
| `UNI2-IM\Mods` | Pasta pessoal de substituições; `g_root = GetModRootPath("Mods")` (`src/Game/Files/ModFiles.cpp:615`). |
| `UNI2-IM\Packs` | Mod packs, como pastas ou arquivos `.zip` (`src/Game/Files/ModPacks.cpp:26,1039`). |
| `<game>\mods` | Mods instalados na pasta do jogo (`ModPacks.cpp:259-267`; também monitorada em `ModFiles.cpp:640-645`). |
| `UNI2-IM\Generated\ZipMods\<id>` | Cache de mods ZIP descompactados (`ModPacks.cpp:292-297`). |

`GetModRootPath(name)` resolve para `<game>\UNI2-IM\<name>` (`src/Core/utils.cpp:84,133-136`).

## Ordem de camadas

`ModFiles::Rebuild` (`src/Game/Files/ModFiles.cpp:484-530`) constrói o índice final. Como
`FileIndex::Add` usa a última escrita vencedora (`src/Core/FileIndex.cpp:113-116`), camadas
posteriores substituem anteriores para a mesma chave. Na ordem:

1. **Mod packs** (se o módulo `ModPacks` estiver carregado): `ModPacks::Layer` itera packs
   habilitados de baixo para cima na lista, então packs mais acima na ordem do usuário vencem
   (`ModPacks.cpp:846-856`; `ModFiles.cpp:497-498`).
2. **Camada de retratos** (se `CharacterArt` estiver carregado): `PortraitLayer::Layer`
   (`ModFiles.cpp:500-501`).
3. **Mods do usuário** (`UNI2-IM\Mods`), filtrados por `ModFileFilter::Keeps`
   (`ModFiles.cpp:503-509`). Esta camada vence os mod packs.
4. **Substituição da lista de palcos** (se `Stages` carregado): `BgListOverride::Layer`
   (`ModFiles.cpp:511-512`).
5. **Substituição de BGM e elenco de personagens** (se `ModPacks` carregado)
   (`ModFiles.cpp:514-518`).
6. **Seletor de BGM** (se `Music` carregado) (`ModFiles.cpp:520-521`).
7. **Missões** (`ModFiles.cpp:522`).
8. **Índice de músicas do usuário** (se `Music` carregado) e **packs de som** (se `VoicesAndSound`
   carregado) (`ModFiles.cpp:526-529`).

A wiki do UNI2-IM descreve a ordem efetiva para um usuário como: `UNI2-IM\Mods` pessoal fixado no
topo, depois packs habilitados na ordem da lista, depois o arquivo `d/` do jogo; um patch de jogo
carregado fica acima de todos eles (`wiki/Replacing-game-files.md`). O empilhamento da fonte acima é
consistente com essa descrição para arquivos comuns. O resultado exato em runtime para camadas
sintéticas sobrepostas não foi executado aqui; trate substituições combinadas (por exemplo seletor de
BGM vs. música do usuário) como STRONGLY SUPPORTED em vez de testadas independentemente em runtime.

Chaves não diferenciam maiúsculas/minúsculas e `/` é normalizado para `\` (`FileIndex::Key`,
`src/Core/FileIndex.cpp:32-45`).

## `mod.ini`

Um pack (pasta ou ZIP) pode conter um `mod.ini` com uma seção `[mod]`. O parsing está em
`src/Game/Files/ModManifest.cpp`:

- O cabeçalho de seção `[mod]` é comparado sem diferenciar maiúsculas/minúsculas (`:9,99-103`); um
  BOM UTF-8 é removido (`:11,81-84,94`).
- Comentários começam com `;` ou `#` (`:48-51`). Chaves não diferenciam maiúsculas/minúsculas
  (`:58-79`).
- Campos de texto (`:26-35`): `id`, `name`, `author`, `version`, `description`, `url` (alias
  `website`), `category`.
- `note` é fallback para um `description` vazio (`:44,114-115,120-...`).
- Campos de lista (`:37-42`), divididos em `,`, `;` ou `|` (`:10,69-76`): `requires`, `conflicts`,
  `above`, `below`.
- Padrões: `id` cai para o nome da pasta e `name` para o id (linhas finais de `ModManifest::Parse`).

`requires`, `conflicts`, `above` e `below` governam a ordenação de packs e o relato de problemas na
UI de Mods; `ModPacks::SortByRules` recusa regras contraditórias (`ModPacks.cpp:803-822`). O estado
de habilitação e a ordem são armazenados em `[Mods]` `Order`/`Off` (separados por pipe) em
`UNI2-IM\Config\ModOptions.ini` (`ModPacks.cpp:28-34`).

## Packs ZIP

- Um pack ZIP é identificado pelo nome do arquivo; o conteúdo descompactado é armazenado em cache
  em `UNI2-IM\Generated\ZipMods\<id>\files` com um arquivo `.zipstamp` derivado do timestamp e
  tamanho do arquivo (`ModPacks.cpp:269-297`). Se o stamp não mudou, o cache é reutilizado.
- O `PackStore` do loader aceita pastas e arquivos `.zip` em `UNI2-IM\Packs` e `<game>\mods`, e lê
  `mod.ini` de uma pasta ou da primeira entrada `mod.ini` de um ZIP (`src/ModLoader/PackStore.cpp:94-158`).
- O tratamento de ZIP no loader está sujeito aos limites de segurança de arquivo descritos em
  [distribution-and-updates.md](distribution-and-updates.md) (verificações de caminho de entrada,
  limites de tamanho, verificações de reparse point).

## Comportamento de seleção de arquivos (afirmações da wiki)

O seguinte vem de `wiki/Replacing-game-files.md` e não foi testado independentemente aqui:

- Arquivos colocados em `UNI2-IM\Mods` são percebidos sem reiniciar e usados na próxima vez que o
  jogo abre aquele caminho; tabelas de batalha e a lista de palcos são lidas uma vez na inicialização
  e precisam de reinício.
- Apagar uma substituição restaura o arquivo próprio do jogo.
- `UNI2-IM\Mods` está sempre habilitado e fixado acima dos packs.
- Para música, `Bgm\bgm.txt` é lido uma vez na inicialização e faixas de mods são adicionadas à lista
  do jogo em vez de substituir a cópia mais alta.

Trate isto como **STRONGLY SUPPORTED (documentation)** até verificação em runtime.

## Relação com extração e reconstrução

Conhecer o caminho virtual é o primeiro requisito para substituir um arquivo. Por exemplo, as três
entradas `.pat` verificadas têm caminhos virtuais:

- `grpdat\System\sys_combo00.pat`
- `grpdat\Announce\round_d00.pat`
- `grpdat\Announce\round_tutorial00.pat`

Para substituir um deles, um mod colocaria um arquivo no mesmo caminho relativo sob `UNI2-IM\Mods`
(ou um pack). Se um `.pat` *modificado ou reconstruído* é aceito pelo jogo é uma questão separada e
**não** está verificada — veja
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).
