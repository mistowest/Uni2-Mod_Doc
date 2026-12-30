# Personagens

Arquivos relacionados a personagens aparecem em `data/` e em convenções de nomes usadas pelo
UNI2-IM. Muitos formatos permanecem **UNKNOWN**, mas as inspeções somente leitura da 0.4.0
registraram fatos estruturais para `.ha6`, `.cg`, `.pal`, manifestos de projeto e entradas
relacionadas (E-011–E-020).

## O que está confirmado

- O inventário instalado de `d/` conta **773** entradas sob a pasta de nível superior `data` e
  **143** entradas terminando em `.ha6` ([evidence-log.md](../research/evidence-log.md) E-003,
  E-019).
- `.ha6` (143 arquivos, 18,944,168 B) todos compartilham um prefixo exato de 49 bytes
  (`Hantei6DataFile` + preenchimento NUL, `_STR`/`1000`, `PSTR`/`0`, byte `P`) e contêm strings de
  tags brutas (`PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`, `FEND`, `AFED`, `ASED`,
  etc.). Essas são observações de presença de bytes, não uma gramática verificada. O
  `CgImage.cpp:380-459` do UNI2-IM faz varredura de bytes em `edit_chrNNN.ha6` procurando
  `PSTR`/`AFGX`/`AFOF` (E-019).
- 113 manifestos de projeto `.txt` (112 por personagem mais `data\effect.txt`) contêm 347
  referências de arquivo que todas resolvem sem diferenciar maiúsculas de minúsculas: `.ha6` 170,
  `.pat` 65, `.cg` 112 (319 diretas, 28 relativas ao pai; E-013).
- Entradas `.cg`: 112 arquivos (1,769,872,720 B), todos `BMP Cutter3`; as famílias incluem 28
  arquivos `chr` (1,636,933,352 B; 24,801 páginas, 20,819 imagens, 434,158 alinhamentos). Todas as
  imagens são `typeId 0`/8 bpp e todos os valores de alinhamento são múltiplos de 32; 0 erros de
  análise (E-012). Nenhum parser é adicionado ao kit.
- O wiki do UNI2-IM usa `data\chr002\chr002.ha6` como exemplo de caminho virtual que um File Mod
  pode sobrescrever (`wiki/Replacing-game-files.md`, afirmação de documentação).
- O carregador de assets `BasePals` do UNI2-IM endereça personagens pelo número 0–127 usando nomes
  `chrNNN` (`src/Game/Customize/BasePals.cpp:16-19,31-44`), e `AddonManager`/`BasePals` usam
  conjuntos 0–3 e revisões 0–3. Esta é uma **convenção de nomes de assets de mod**, confirmada no
  código-fonte; por si só não prova como o jogo armazena dados de personagens. Os 30 PNGs
  `BasePals` fornecidos cobrem `chr000`–`chr027`, `chr027_p1` e `chr027_p1_v1` (E-014).
- O UNI2-IM expõe funções Lua relacionadas a personagens por nome: `uni2.game.character`,
  `uni2.game.character_name`, `uni2.game.moves` (`src/Addons/LuaBindingsCore.cpp:1416-1418`) e
  `uni2.training.player` (`src/Addons/LuaBindingsTraining.cpp:366`). A semântica não foi auditada.
- O módulo `CharacterArt` é descrito como "Alternate character art and the MELTY BLOOD TYPE
  LUMINA announcers." (`src/Core/Config/FeatureCatalog.cpp:17`; padrão de reparo 0, padrão de
  instalação nova 1). `GamePatches` é descrito como "Playing an older version's battle data"
  (`FeatureCatalog.cpp:16`).

## O que não se sabe

- A gramática completa e a semântica dos arquivos `.ha6` (Q-06), incluindo se são scripts, tabelas
  de dados ou contêineres, e como a varredura `PSTR`/`AFGX`/`AFOF` é consumida em runtime.
- O que `.cg`, `.pal`, `.csv`, `.txt`, `.dat` e outras entradas de `data/` significam e como se
  relacionam a personagens, trajes, retratos e golpes.
- Como `CharacterArt`, `GamePatches` e as camadas de retrato do UNI2-IM funcionam em detalhe;
  apenas o catálogo de módulos e os nomes das camadas de File Mod foram verificados
  (`src/Game/Files/ModFiles.cpp:500-518`).

## Trabalhando com arquivos de personagem hoje

A extração genérica está disponível pelo leitor de arquivos assim que uma entrada é localizada:

```bash
uni2-mod-doc archive scan "/path/to/game/d" --indexes --json > /tmp/uni2-scan.json
uni2-mod-doc archive extract-path "/path/to/game/d" 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6
```

Se `UNI2_GAME_DIR` estiver configurado (veja `.env.example`), o argumento `d/` pode ser omitido:
`uni2-mod-doc archive extract-path 'data/chr002/chr002.ha6' /tmp/uni2/chr002.ha6`.

A extração é uma cópia de bytes; ela não interpreta `.ha6`, `.cg` ou `.pal`. Mantenha os arquivos
extraídos fora do repositório.

## Questões abertas

- Q-05 — Qual é o layout binário de `.pal`?
- Q-06 — O que é `.ha6`?
- Q-10 — O que são as folhas PNG de `BasePals`?
- Mapeamento de ID/nome de personagem e inventário de pastas por personagem além das inspeções
  acima.

## Fontes

- `docs/research/evidence-log.md` E-003, E-012, E-013, E-014, E-019
- `src/Game/Customize/BasePals.cpp:16-19,31-44`
- `src/Game/Customize/CgImage.cpp:380-459`
- `src/Core/Config/FeatureCatalog.cpp:16-17`
- `src/Addons/LuaBindingsCore.cpp:1416-1418`; `src/Addons/LuaBindingsTraining.cpp:366`
- `src/Game/Files/ModFiles.cpp:500-518`
- `wiki/Replacing-game-files.md` (afirmação de documentação)
- [formats/ha6.md](../formats/ha6.md)
