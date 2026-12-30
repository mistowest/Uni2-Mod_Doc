# Personagens

Arquivos relacionados a personagens aparecem em `data/` e em convenções de nomes usadas pelo
UNI2-IM. A maioria dos formatos permanece **UNKNOWN**.

## O que está confirmado

- O inventário instalado de `d/` conta **773** entradas sob a pasta de nível superior `data` e
  **143** entradas terminando em `.ha6` ([evidence-log.md](../research/evidence-log.md) E-003).
- O wiki do UNI2-IM usa `data\chr002\chr002.ha6` como exemplo de caminho virtual que um File Mod
  pode sobrescrever (`wiki/Replacing-game-files.md`, afirmação de documentação). Este é um exemplo
  de documentação; o layout geral de pastas por personagem não foi auditado em todo o inventário.
- O carregador de assets `BasePals` do UNI2-IM endereça personagens pelo número 0–127 usando nomes
  `chrNNN` (`src/Game/Customize/BasePals.cpp:16-19,31-44`), e `AddonManager`/`BasePals` usam
  conjuntos 0–3 e revisões 0–3. Esta é uma **convenção de nomes de assets de mod**, confirmada no
  código-fonte; por si só não prova como o jogo armazena dados de personagens.
- O UNI2-IM expõe funções Lua relacionadas a personagens por nome: `uni2.game.character`,
  `uni2.game.character_name`, `uni2.game.moves` (`src/Addons/LuaBindingsCore.cpp:1416-1418`) e
  `uni2.training.player` (`src/Addons/LuaBindingsTraining.cpp:366`). A semântica não foi auditada.
- O módulo `CharacterArt` é descrito como "Alternate character art and the MELTY BLOOD TYPE
  LUMINA announcers." (`src/Core/Config/FeatureCatalog.cpp:17`; padrão de reparo 0, padrão de
  instalação nova 1). `GamePatches` é descrito como "Playing an older version's battle data"
  (`FeatureCatalog.cpp:16`).

## O que não se sabe

- O layout interno dos arquivos `.ha6` (Q-06) e se são scripts de personagem, tabelas de dados,
  contêineres ou outra coisa.
- Que outros dados de personagem vivem em `data/` (`.csv`, `.txt`, `.dat`, `.cg`, `.img`, etc.) e
  como estão estruturados.
- Como IDs de personagem mapeiam para nomes, retratos, golpes, vozes e palcos.
- Como `CharacterArt`, `GamePatches` e as camadas de retrato do UNI2-IM funcionam em detalhe;
  apenas o catálogo de módulos e os nomes das camadas de File Mod foram verificados
  (`src/Game/Files/ModFiles.cpp:500-518`).

## Trabalhando com arquivos de personagem hoje

A extração genérica está disponível pelo leitor de arquivos assim que uma entrada é localizada:

```bash
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json
uni2-mod-doc archive extract-path "/path/to/game/d" 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6
```

A extração é uma cópia de bytes; ela não interpreta `.ha6`. Mantenha os arquivos extraídos fora do
repositório.

## Questões abertas

- Q-06 — O que é `.ha6`?
- Q-10 — O que são as folhas PNG de `BasePals`?
- Mapeamento de ID/nome de personagem e inventário de pastas por personagem (a ser adicionado ao
  backlog quando investigado).

## Fontes

- `docs/research/evidence-log.md` E-003
- `src/Game/Customize/BasePals.cpp:16-19,31-44`
- `src/Core/Config/FeatureCatalog.cpp:16-17`
- `src/Addons/LuaBindingsCore.cpp:1416-1418`; `src/Addons/LuaBindingsTraining.cpp:366`
- `src/Game/Files/ModFiles.cpp:500-518`
- `wiki/Replacing-game-files.md` (afirmação de documentação)
- [formats/ha6.md](../formats/ha6.md)
