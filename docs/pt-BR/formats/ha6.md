# Arquivos de dados HA6 (`.ha6`)

**Status: UNKNOWN.** Arquivos `.ha6` existem nos arquivos do jogo instalado, e um levantamento
somente leitura da 0.4.0 registrou um prefixo compartilhado e ocorrências brutas de bytes de tag
(E-019). O layout completo, o propósito, os significados dos campos e a relação em runtime com
outros arquivos **não** foram verificados, então a entrada do registro permanece `unknown` sem
ferramentas.

- Metadados do registro: [`ha6.json`](../../../schemas/resource-formats/ha6.json)
- Ferramentas: nenhuma (sem parser, validador, extrator ou escritor).

## Observações estruturais (E-019)

- **143** entradas de arquivo terminam em `.ha6` (18,944,168 bytes; mín. 14,304, máx. 664,080;
  extensões como armazenadas: `HA6` 2, `ha6` 141); todas as 143 têm hashes SHA-256 únicos.
- Famílias: `data` 3 arquivos (515,293 B), `edit_chr` 28 (405,640), `csel_chr` 28 (447,968),
  `chr` 28 (14,346,605), `chr_temp` 28 (2,731,498), `ava_chr` 28 (497,164).
- Todas as 143 compartilham um prefixo exato de 49 bytes: ASCII `Hantei6DataFile` (15 bytes) + 17
  bytes NUL até o deslocamento 32, `_STR` + u32 LE `1000` em 32–40, `PSTR` + u32 `0` em 40–48,
  seguidos pelo byte `P`.
- Presença de substrings de bytes brutos (não uma gramática; `PSTR` também ocorre dentro de
  `PENDPSTR`): todas as 143 contêm `PSTR`, `PENDPSTR`, `PTT2`, `PDS2`, `FSTR`, `AFST`, `AFGX`,
  `FEND`, `AFED`, `ASED`; `AFOF` 142; `ASSM` 116, `AFF1` 116, `ASVX` 71, `AFD3` 62, `HRNM` 60,
  `FSNH` 60, `HRNS` 57, `AFJC` 57, `AFJH` 57. Todos os 28 arquivos `edit_chr` contêm `PSTR`,
  `AFGX` e `AFOF`.
- O `src/Game/Customize/CgImage.cpp:380-459` do UNI2-IM faz varredura de bytes em
  `edit_chrNNN.ha6` em busca de `PSTR` (pula 8 bytes), `AFGX` (pula 16 bytes, lê três campos i32)
  e `AFOF` (pula 12 bytes, lê dois valores i32 de deslocamento). `PatchLibrary.cpp:25-37,270`,
  `PatchDigest.cpp:14`, `AddedCharacters.cpp:18` e `ModLayout.cpp:18` também referenciam caminhos
  `.ha6`.
- `uni2.exe` contém o token ASCII `Hantei6DataFile` uma vez e vários tokens de tag (E-020). A
  presença de tokens é apenas evidência de string binária e não prova uso em runtime.

As entradas vivem dentro dos arquivos `d/` e podem ser extraídas em modo somente leitura com
`uni2-mod-doc archive extract` após serem localizadas por uma varredura de índices. A extração é
uma cópia byte a byte; não interpreta o arquivo.

## O que não se sabe

- A gramática completa, a estrutura de seções, a endianness (além dos campos LE observados), o
  versionamento e os checksums.
- Se `.ha6` é um contêiner, bytecode, tabela, dado criptografado/comprimido ou uma mistura; o que
  as strings brutas de tag significam e como os campos varridos por `CgImage.cpp` são usados em
  runtime.
- Se é específico de personagem, compartilhado ou referenciado por tabelas de `data/` (`.csv`,
  `.txt`).
- Como patches do UNI2-IM que tocam dados de personagem tratam arquivos `.ha6` além da varredura
  de `CgImage.cpp`.
- Se um `.ha6` modificado seria aceito pelo jogo (não se afirma reconstrução).

Projetos da comunidade (por exemplo Fatih120/undernightinbirth e Zanaylo/Hantei-kun) estão
listados apenas como **pistas** em [sources.md](../research/sources.md). Nenhum código ou asset
deles foi importado, e suas licenças não foram confirmadas.

## Trabalho restante (somente leitura)

1. Instrumentar a estrutura de tags/quebras de linha somente se um modelo de parser puder ser
   fundamentado na fonte ou em experimentos controlados; manter apenas estatísticas agregadas no
   evidence log.
2. Auditar os chamadores de caminhos `.ha6` no UNI2-IM e nas tabelas de dados do jogo, citando
   linhas exatas.
3. Somente se a estrutura for verificada em vários arquivos uma página de formato/confiança no
   registro deve mudar ou um parser deve ser adicionado; a semântica de runtime exige testes
   controlados no jogo.

Acompanhado como Q-06 em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003, E-019, E-020
- `src/Game/Customize/CgImage.cpp:380-459`
- `wiki/Replacing-game-files.md` (afirmação documental)
- `schemas/resource-formats/ha6.json`
