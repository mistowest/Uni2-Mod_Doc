# Asset packs (BasePals, Patches, StageIcons, Shaders)

Além de add-ons Lua/nativos, o UNI2-IM carrega quatro tipos de **asset packs** de
`UNI2-IM\Assets\<Type>` e de cada pasta de add-on habilitado. A descoberta de assets é por convenção
de diretório; a chave `Assets = ...` em `addon.ini` é apenas armazenada e exibida e **não** controla o
carregamento (D-04; `src/Addons/AddonManifest.cpp:131-132`; `src/ModLoader/LoaderUi.cpp:613-614`).

**Confiança:** CONFIRMED (source) para caminhos, regras de nomeação, ordem de busca, validação e
cache no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`. O formato interno dos arquivos `.pack`,
o conteúdo dos PNG e os resultados renderizados reais não são verificados aqui.

## Ordem de busca e cache

`AddonManager::EnabledFolders()` retorna cada pasta de add-on habilitado na ordem persistida,
independentemente do texto `Modules` ou `Assets` do manifesto
(`src/Addons/AddonManager.cpp:877-886,941-957,1324-1330`).

Cada consumidor prefere a pasta de assets principal primeiro, depois add-ons habilitados em ordem,
depois recursos embutidos compilados em `dinput8.dll` (quando `UNI2_IM_FULL_EMBEDS` está habilitado):

| Consumidor | Ordem de busca |
|---|---|
| BasePals | `UNI2-IM\Assets\BasePals` → `BasePals` de cada add-on habilitado → `UNI2-IM\Packs\<folder>\BasePals` → RCDATA embutido |
| Patches | `UNI2-IM\Assets\Patches` → `Patches` de cada add-on habilitado → `PATCHPACK` embutido |
| StageIcons | `UNI2-IM\Assets\StageIcons\stage-icons.pack` → `StageIcons\stage-icons.pack` de cada add-on habilitado → `STAGEICONS` embutido |
| Shaders | `UNI2-IM\Assets\Shaders` + `Shaders` de cada add-on habilitado → copiados uma vez para `UNI2-IM\Shaders`; o runtime escaneia somente `UNI2-IM\Shaders` |

Cache:

- BasePals armazena em cache cada busca por `(character, set, revision)` (`BasePals.cpp:143-176`).
- Patches e StageIcons escaneiam uma vez por processo (`BundledPack.cpp:107-123`;
  `StageIcons.cpp:173-177`).
- Exemplos de shaders são instalados uma vez por stamp de versão (`ShaderPack.cpp:456-491`).

**Reinicie após alterar arquivos de asset.** A remoção ou substituição em tempo real não é confiável
por causa desses caches. Apenas scripts Lua têm um caminho de recarga a quente.

## BasePals

Fonte: `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105,109-176`.

BasePals são imagens PNG buscadas por número de personagem, conjunto e revisão. Limites:

| Dimensão | Faixa | Notas |
|---|---|---|
| Character | 0–127 (`kMaxChara 128`) | Número de 3 dígitos com zeros à esquerda. |
| Set | 0–3 (`kMaxSets 4`) | Conjunto 0 é o conjunto base do personagem. |
| Revision | 0–3 (`kMaxRevisions 4`) | Revisão 0 é a atual. |

Nomeação de arquivos (minúsculas para arquivos em disco):

| Set | Revision | Nome do arquivo |
|---:|---:|---|
| 0 | 0 | `chrNNN.png` |
| 0 | 1–3 | `chrNNN_v1.png` … `chrNNN_v3.png` |
| 1–3 | 0 | `chrNNN_p1.png` … `chrNNN_p3.png` |
| 1–3 | 1–3 | `chrNNN_p1_v1.png` … (sufixo de conjunto depois sufixo de revisão) |

Exemplos: `chr002.png`, `chr002_v2.png`, `chr002_p1.png`, `chr003_p2_v1.png`.

Nomes de recursos embutidos usam os mesmos radicais em maiúsculas (`CHR002`, `CHR002_V2`,
`CHR002_P1`, `CHR003_P2_V1`) como `RT_RCDATA`.

Regras e limites:

- Os arquivos são lidos por inteiro; arquivos vazios são ignorados (`:50`). **Não há validação de
  magic, dimensão ou tamanho de PNG** neste código; quaisquer bytes não vazios são aceitos.
- `UNI2-IM\Packs\<folder>\BasePals` é escaneado um nível de pasta em profundidade, pulando pastas
  iniciadas por ponto (`:58-85`).
- A primeira fonte existente vence; não há mesclagem entre camadas.
- O que o PNG contém (layout da folha, amostras, miniaturas) é **UNKNOWN** aqui; veja
  [open-questions.md](../research/open-questions.md) Q-10.

## Patches

Fonte: `src/Game/Patches/BundledPack.cpp:38-123`.

- Apenas arquivos de nível superior que correspondem a `*.pack` diretamente dentro de `Patches\` são
  considerados (sem recursão).
- O ID do pack é o nome completo do arquivo incluindo `.pack`. IDs duplicados: o primeiro vence, sem
  diferenciar maiúsculas/minúsculas (`:27-36,51-54`).
- Arquivos vazios são ignorados (`:58-59`).
- Packs embutidos são enumerados a partir do tipo de recurso `RT_RCDATA` `PATCHPACK` (`:72-105`).
- O escaneamento acontece uma vez (`g_scanned`); o formato interno do pack não é auditado aqui.

O que esses packs corrigem no jogo está fora da evidência verificada deste projeto; veja o resumo do
módulo `GamePatches` em [modules.md](modules.md).

## StageIcons

Fonte: `src/Game/Stages/StageIcons.cpp:21-30,91-177`.

- Exatamente um arquivo: `StageIcons\stage-icons.pack` (assets principais primeiro, depois add-ons
  habilitados, depois o recurso embutido `STAGEICONS` chamado `"stage-icons"`).
- O arquivo deve ter pelo menos 16 bytes e começar com o magic `SICN` e versão little-endian `1`
  (`:138-143`). O cabeçalho tem um stamp no deslocamento 8 e uma contagem de cartões no deslocamento
  12 (`:145,166`).
- Entradas de cartão após o cabeçalho de 16 bytes são: comprimento da chave de 1 byte, bytes da
  chave, `uint32` little-endian de deslocamento, `uint32` little-endian de tamanho (`:148-164`).
  Entradas fora dos limites são puladas; diretórios truncados interrompem o parsing.
- Carregado uma vez por processo (`:173-177`).
- Como as chaves mapeiam para palcos (o relatório descreve `"<game-key>/<source>"` em minúsculas) e
  como os cartões são desenhados não foram testados em runtime aqui.

## Shaders

Fontes: `src/D3D9/Post/BundledShaders.cpp:39-124`;
`src/D3D9/Post/ShaderPack.cpp:21-28,109-154,456-499`;
`src/D3D9/Post/ShaderSource.cpp:17-27`.

Dois estágios:

1. **Semeadura.** `BundledShaders::Scan` coleta arquivos de nível superior não vazios de
   `UNI2-IM\Assets\Shaders` e da pasta `Shaders` de cada add-on habilitado (mais recursos `SHADERS`
   embutidos). Na atualização, `ShaderPack::InstallBundled` os copia para `UNI2-IM\Shaders` somente
   se `UNI2-IM\Shaders\installed.txt` não corresponder ao stamp `"<UNI2_IM_VERSION> packs 3"`, nunca
   sobrescrevendo arquivos existentes (`ShaderPack.cpp:463-487`).
2. **Runtime.** `ShaderPack` escaneia somente `UNI2-IM\Shaders`, plano (sem subpastas), com extensões
   `.hlsl`, `.ps`, `.fx`, `.slang`, `.glsl`, `.frag`, `.fsh`, ordenadas, limitadas a 64 packs
   (`kMaxPacks 64`; `ShaderPack.cpp:21,109-154`; `ShaderSource.cpp:17-25`). `.hlsl`/`.ps` são pixel
   shaders HLSL, `.fx` é analisado como fonte no estilo ReShade, e
   `.slang`/`.glsl`/`.frag`/`.fsh` são traduzidos (`ShaderSource.cpp:17-25`).

A pasta `Shaders\` de um add-on é, portanto, uma **semente**, não um diretório de runtime ao vivo.
Editar um arquivo na pasta `Shaders` de um add-on após a primeira instalação não substituirá a cópia
já presente em `UNI2-IM\Shaders`.

## `Assets` em `addon.ini` é apenas exibição

`AddonManifest::Parse` armazena `Assets` como string livre (`AddonManifest.cpp:131-132`). O loader a
exibe nos detalhes do add-on (`LoaderUi.cpp:613-614`), mas nenhum consumidor de assets a lê. Coloque
arquivos nas pastas convencionais `BasePals\`, `Patches\`, `StageIcons\` ou `Shaders\` na pasta do
add-on; eles carregam enquanto o add-on estiver habilitado.

## Assets oficiais e atualizações preparadas

- O loader pode inicializar o pacote oficial de assets em `UNI2-IM\Assets` (veja
  [distribution-and-updates.md](distribution-and-updates.md)).
- Uma atualização do núcleo prepara assets em `UNI2-IM\Updater\stage\UNI2-IM\Assets`. Na próxima
  inicialização, `StagedAssets::Install` os move para `UNI2-IM\Assets` somente se o `dinput8.dll`
  preparado coincidir com o tamanho e a hora da última escrita do DLL instalado
  (`src/Core/Boot/StagedAssets.cpp:20-34,57-74`).

## Higiene de assets

Não copie PNGs derivados do jogo, arquivos `.pack`, dumps de shader ou outros assets extraídos para
este repositório. `uni2-mod-doc docs check` rejeita extensões comuns de assets. Veja
[CONTRIBUTING.md](../../../CONTRIBUTING.pt-BR.md) e [SECURITY.md](../../../SECURITY.pt-BR.md).

## Fontes

- `src/Game/Customize/BasePals.cpp:16-19,31-55,87-105,109-176`
- `src/Game/Patches/BundledPack.cpp:38-123`
- `src/Game/Stages/StageIcons.cpp:21-30,91-177`
- `src/D3D9/Post/BundledShaders.cpp:39-124`
- `src/D3D9/Post/ShaderPack.cpp:21-28,109-154,456-499`
- `src/D3D9/Post/ShaderSource.cpp:17-27`
- `src/Core/Boot/StagedAssets.cpp:20-34,57-74`
- `src/Addons/AddonManifest.cpp:131-132`; `src/ModLoader/LoaderUi.cpp:613-614`
- `MODDING_GUIDE.md:283-303` (afirmação documental, simplificada; D-04)
