# Arquivos de dados HA6 (`.ha6`)

**Status: UNKNOWN.** Arquivos `.ha6` existem nos arquivos do jogo instalado, mas este projeto
não verificou seu layout interno, propósito ou relação com outros arquivos.

- Metadados do registro: [`ha6.json`](../../../schemas/resource-formats/ha6.json)
- Ferramentas: nenhuma (sem parser, validador, extrator ou escritor).

## O que está confirmado

- O inventário instalado de `d/` conta **143** entradas de arquivo cujo nome termina em `.ha6`
  ([evidence-log.md](../research/evidence-log.md) E-003).
- A wiki do UNI2-IM usa `data\chr002\chr002.ha6` como exemplo de caminho virtual que um File Mod
  pode sobrescrever (`wiki/Replacing-game-files.md`, afirmação documental).
- As entradas vivem dentro dos arquivos de `d/` e podem ser extraídas em modo somente leitura com
  `uni2-mod-doc archive extract` após serem localizadas por uma varredura de índices. A extração
  é uma cópia byte a byte; não interpreta o arquivo.

## O que não se sabe

- Se `.ha6` é um contêiner, bytecode, tabela, dado criptografado/comprimido ou texto simples.
- Seu cabeçalho/magic, endianness, estrutura de seções, versionamento e checksums.
- Se é específico de personagem, compartilhado ou referenciado por tabelas de `data/` (`.csv`,
  `.txt`).
- Como patches do UNI2-IM que afetam dados de personagem tratam arquivos `.ha6`.
- Se um `.ha6` modificado seria aceito pelo jogo (não se afirma reconstrução).

Projetos da comunidade (por exemplo Fatih120/undernightinbirth e Zanaylo/Hantei-kun) estão
listados apenas como **pistas** em [sources.md](../research/sources.md). Nenhum código ou asset
deles foi importado, e suas licenças não foram confirmadas.

## Como investigar (planejado, somente leitura)

1. Extraia uma pequena amostra de entradas `.ha6` para um diretório temporário fora do repositório,
   registrando tamanhos e hashes SHA-256 (apenas estatísticas agregadas no evidence log).
2. Inspecione os bytes de cabeçalho e as distribuições de tamanho; compare arquivos entre
   personagens e idiomas.
3. Verifique no código-fonte do UNI2-IM se existem leitores/escritores desses caminhos e cite as
   linhas exatas.
4. Somente se a estrutura for verificada em vários arquivos devem ser adicionados uma página de
   formato, uma atualização do registro e um parser.

Registrado como Q-06 em [open-questions.md](../research/open-questions.md).

## Fontes

- `docs/research/evidence-log.md` E-003
- `wiki/Replacing-game-files.md` (afirmação documental)
- `schemas/resource-formats/ha6.json`
