# Áudio

Arquivos de áudio formam a maior parte dos arquivos `d/` do jogo instalado em contagem de entradas,
mas seus formatos binários e o pipeline de substituição de áudio do UNI2-IM não foram verificados
por este projeto.

## O que está confirmado

- O inventário instalado de `d/` contém **11,907** entradas de arquivo terminando em `.wav`; a
  pasta de nível superior `se` sozinha guarda 11,908 entradas de todas as extensões, e `Bgm` guarda
  1 ([evidence-log.md](../research/evidence-log.md) E-003).
- Há 170 entradas `.lst` e 1,785 entradas `.csv` nos arquivos; sua relação com áudio não foi
  verificada.
- O catálogo de recursos do UNI2-IM inclui dois módulos relacionados
  (`src/Core/Config/FeatureCatalog.cpp:6,15`):
  - `Music` — "Soundpacks, your tracks and the rules for what plays where." (padrão de reparo 0)
  - `VoicesAndSound` — "Voice swaps and sound effect packs." (padrão de reparo 0)
- A API Lua registra `uni2.music.*` (14 funções) e `uni2.sound.*` (6 funções); os nomes estão
  confirmados no código-fonte, a semântica não foi auditada
  (`src/Addons/LuaBindingsMedia.cpp:732-748,796-804`). Veja
  [lua-api.md](../improvement-mod/lua-api.md).
- File Mods podem sobrescrever caminhos de arquivo; o wiki do UNI2-IM usa
  `se\normal_se\SE000.wav` como exemplo de caminho virtual (`wiki/Replacing-game-files.md`,
  afirmação de documentação).
- O kit de ferramentas **não** faz parsing, decodificação, conversão nem escrita de áudio. Apenas a
  extração genérica de arquivos se aplica.

## O que o wiki do UNI2-IM afirma (apenas documentação)

De `wiki/Voices-and-sound.md` e páginas relacionadas do wiki no commit fixado:

- A engine do jogo lê WAV do próprio arquivo; arquivos WAV soltos tocam em silêncio.
- A substituição de som exige Ogg Vorbis; entradas WAV/MP3 são convertidas e armazenadas em cache.
- Pacotes de som ficam em uma pasta gerenciada por mod e são selecionados pelo overlay.

Essas afirmações **não** foram verificadas contra o código-fonte ou o runtime do UNI2-IM aqui, e a
auditoria do código-fonte não cobriu o código de carregamento de áudio. Trate-as como pistas
(Q-08).

## O que não se sabe

- Se as entradas `.wav` são realmente RIFF/WAVE PCM ou outro contêiner com nome `.wav`; codec, taxa
  de amostragem, número de canais e metadados de loop.
- Como `Bgm`, `se`, tabelas `.lst`/`.csv` e arquivos de voz são endereçados pela engine.
- O layout exato dos pacotes de som, regras de conversão/cache e comportamento de substituição em
  runtime no UNI2-IM.
- Se um arquivo de áudio modificado seria aceito pelo jogo.

## Como investigar (planejado, somente leitura)

1. Extraia algumas entradas `.wav` pequenas para um diretório temporário; inspecione cabeçalhos e
   tamanhos, registre apenas estatísticas agregadas e hashes.
2. Audite o código de pacotes de som e carregamento de áudio do UNI2-IM, citando linhas exatas do
   código-fonte.
3. Verifique como as camadas `Music` e `VoicesAndSound` alimentam o índice virtual de arquivos
   (`src/Game/Files/ModFiles.cpp:526-529`).
4. Nunca versione arquivos de áudio; `docs check` rejeita `.wav`, `.ogg` e `.mp3`.

Acompanhado como Q-08 em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003
- `src/Core/Config/FeatureCatalog.cpp:6,15`
- `src/Addons/LuaBindingsMedia.cpp:732-748,796-804`
- `wiki/Voices-and-sound.md`, `wiki/Replacing-game-files.md` (afirmações de documentação)
- [formats/README.md](../formats/README.md) (nenhum formato de áudio registrado)
