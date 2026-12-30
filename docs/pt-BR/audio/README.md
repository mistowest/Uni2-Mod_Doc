# Áudio

Arquivos de áudio formam a maior parte dos arquivos `d/` do jogo instalado em contagem de entradas.
A inspeção somente leitura da 0.4.0 verificou o formato de contêiner `.wav` e as estruturas de
listas de áudio e auditou o código-fonte relacionado do UNI2-IM, mas o comportamento de
substituição, conversão e cache em runtime permanece **UNKNOWN**.

## O que está confirmado

- O inventário instalado de `d/` contém **11,907** entradas de arquivo terminando em `.wav`; a
  pasta de nível superior `se` sozinha guarda 11,908 entradas de todas as extensões, e `Bgm` guarda
  1 ([evidence-log.md](../research/evidence-log.md) E-003, E-020).
- **Todas as 11,907 entradas `.wav`** (4,641,533,038 B; mín 7,674, máx 2,918,422 B) são RIFF/WAVE
  com `riff_size + 8 == file size`, tag PCM 1, 48,000 Hz, 16 bits, tamanho de `fmt ` 16; mono
  11,891 / estéreo 16; a fórmula de alinhamento de bloco corresponde em 11,907/11,907; chunks de
  dados pares; 0 erros de análise (E-020). Sequências de chunks: `fmt+data` 11,873;
  `fmt+data+LIST+id3 ` 17; `fmt+data+LIST+iXML` 16; `fmt+data+_PMX+DISP` 1. Bytes de dados no
  total 4,640,988,498; quadros totais 2,318,613,765; duração total 48,304.453 s.
- Principais diretórios de áudio: `se\battle_se` 5,499 arquivos / 730,889,750 B / 7,592.137 s;
  `se\talk` 2,253 / 2,521,775,546 B / 26,267.463 s; `se\normal_se` 2,117 / 290,940,878 B /
  3,009.049 s; `se\gallery` 677 / 180,510,522 B / 1,880.008 s; `se\winner_message` 578 /
  736,835,246 B / 7,675.102 s; `se\mainmenu_se` 470 / 57,536,244 B / 599.12 s (os 10 principais
  cobrem todos os 11,907 arquivos; lista completa em E-020).
- **Listas de áudio:** 28 arquivos `chrNNN_se_list.txt` (9,972 linhas) contêm 84 chamadas
  `Path.append(` (3 por arquivo, todas associadas a `Status.resize`) e 5,791 atributos `file=`;
  `se\normal_se_list.txt` tem 229 linhas, 0 chamadas `Path.append(`, 3 atributos `file=` e 11 linhas
  de comentário. Combinado: 29 listas, 10,201 linhas, 5,794 atributos `file=` (E-013, E-020).
- **`Bgm\bgm.txt`:** 4,865 B, 291 linhas CRLF, cp932; ocorrências de chaves `File` 52, `IsLoop` 52,
  `LoopPos` 52, `Volume` 1; 16 linhas de comentário; nenhuma menção a `.ogg` ou `.wav`. O conteúdo
  de comentários/valores em japonês não é reproduzido neste repositório (E-013).
- A API Lua registra `uni2.music.*` (14 funções) e `uni2.sound.*` (6 funções); os nomes estão
  confirmados no código-fonte, a semântica não foi auditada
  (`src/Addons/LuaBindingsMedia.cpp:732-748,796-804`). Veja
  [lua-api.md](../improvement-mod/lua-api.md).
- **Auditoria do código-fonte:** `src/Game/Audio/SeList.cpp:12-15` define `Path.append(`, `file=`,
  `path=` e `};`; `SeListFile.cpp:1-30,76-165`;
  `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`;
  `AudioFile.cpp:517-536,617-663`; `ModFiles.cpp:413-431,524-531` (E-020).
- O catálogo de recursos do UNI2-IM inclui dois módulos relacionados
  (`src/Core/Config/FeatureCatalog.cpp:6,15`):
  - `Music` — "Soundpacks, your tracks and the rules for what plays where." (padrão de reparo 0)
  - `VoicesAndSound` — "Voice swaps and sound effect packs." (padrão de reparo 0)
- File Mods podem sobrescrever caminhos de arquivo; o wiki do UNI2-IM usa
  `se\normal_se\SE000.wav` como exemplo de caminho virtual (`wiki/Replacing-game-files.md`,
  afirmação de documentação).
- O kit de ferramentas **não** faz parsing, decodificação, conversão nem escrita de áudio. Apenas a
  extração genérica de arquivos se aplica. `uni2.exe` contém o token ASCII `RIFF` duas vezes (E-020);
  a presença do token é apenas evidência de string binária.

## O que o wiki do UNI2-IM afirma (apenas documentação)

De `wiki/Voices-and-sound.md` e páginas relacionadas do wiki no commit fixado:

- A engine do jogo lê WAV do próprio arquivo; arquivos WAV soltos tocam em silêncio.
- A substituição de som exige Ogg Vorbis; entradas WAV/MP3 são convertidas e armazenadas em cache.
- Pacotes de som ficam em uma pasta gerenciada por mod e são selecionados pelo overlay.

O formato do contêiner agora está verificado, mas essas afirmações de runtime/conversão **não**
foram verificadas contra o comportamento em runtime aqui. Trate-as como pistas (Q-08).

## O que não se sabe

- Regras exatas de substituição/conversão/cache em runtime, interpretação de metadados de loop,
  mixagem e comportamento de decodificação.
- Como `Bgm`, `se`, tabelas `.lst`/`.csv` e arquivos de voz são endereçados pela engine em runtime.
- Se um arquivo de áudio modificado seria aceito pelo jogo.

## Trabalho restante (somente leitura primeiro)

1. Audite os caminhos de chamada de pacotes de som e carregamento de áudio do UNI2-IM com mais
   profundidade, citando linhas exatas do código-fonte; não inferir regras de runtime apenas a
   partir do código-fonte.
2. Verifique como as camadas `Music` e `VoicesAndSound` alimentam o índice virtual de arquivos
   (`src/Game/Files/ModFiles.cpp:526-529`).
3. Testes de substituição em runtime exigem uma sessão controlada no jogo fora do kit somente
   leitura deste repositório. Nunca versione arquivos de áudio; `docs check` rejeita `.wav`, `.ogg`
   e `.mp3`.

Acompanhado como Q-08 em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003, E-013, E-020
- `src/Core/Config/FeatureCatalog.cpp:6,15`
- `src/Addons/LuaBindingsMedia.cpp:732-748,796-804`
- `src/Game/Audio/SeList.cpp:12-15`; `SeListFile.cpp:1-30,76-165`; `SoundPacks.cpp:29,64-67,151-180,182-200,492-542,692-719`; `AudioFile.cpp:517-536,617-663`
- `src/Game/Files/ModFiles.cpp:413-431,524-531`
- `wiki/Voices-and-sound.md`, `wiki/Replacing-game-files.md` (afirmações de documentação)
- [formats/README.md](../formats/README.md) (nenhum formato de áudio registrado)
