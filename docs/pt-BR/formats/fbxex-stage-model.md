# Contêiner de modelo de palco (`bg.fbx.bin` / `fbxex`)

**Status: UNKNOWN (apenas observações estruturais).** A wiki do UNI2-IM descreve modelos de palco
como arquivos `bg.fbx.bin` em um contêiner French-Bread chamado `fbxex`. O levantamento somente
leitura da 0.4.0 analisou estruturalmente todas as 29 entradas `bg.fbx.bin` instaladas e as
comparou com `bg.fbx.json` (E-017), e levantou todas as entradas `.img` (E-018), mas o
comportamento de conversão/runtime e a reconstrução byte a byte **não** foram verificados. Nenhum
parser/ferramenta está registrado e a entrada do registro permanece `unknown`.

- Metadados do registro: [`fbxex-stage-model.json`](../../../schemas/resource-formats/fbxex-stage-model.json)
- Ferramentas: nenhuma (sem parser, validador, extrator ou conversor).

## O que a wiki do UNI2-IM afirma (apenas afirmação documental)

De `wiki/Stage-models.md` no commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`:

- Um palco é uma pasta `bg\bgNNN` com arquivos soltos: `bg.fbx.bin` (modelo 3D no contêiner
  `fbxex`), texturas `*.dds` (DXT1/DXT3/DXT5, sem mipmaps), `object.txt` (camada de objetos 2D),
  `*.pat` (folha de sprites), `stage_color.img` e arquivos relacionados.
- A página descreve blocos `fbxex` (textura, material, nó, anime), um formato de vértice e trilhas
  de animação, e diz que o mod consegue reconstruir os palcos distribuídos byte a byte.

O levantamento estrutural confirma parte dessa descrição e deixa o restante não verificado (D-12).

## Observações estruturais (E-017, E-018)

- **29** diretórios de palco contêm `bg.fbx.bin`: `bg001`–`bg028` e `bg090` (229,909,212 B no
  total; mín. 549,192, máx. 16,314,292), junto com 29 arquivos `bg.fbx.json` (400,797,525 B).
- Todo `bg.fbx.bin` começa com o magic `fbxex\0\0\0` seguido de 8 bytes zero (cabeçalho de 16
  bytes `66627865780000000000000000000000` em 29/29), contém 4 blocos e não tem bytes finais;
  todos os 29 fazem parse limpo no script de levantamento externo.
- Totais agregados: 691 texturas, 5,516 materiais, 6,634 nós, 6,634 registros de anime,
  1,425,937 quadros de anime, 1,600 registros multi-quadro, 5,325 malhas, 5,516 submalhas, 5,516
  referências de material de submalha, 2,562,679 vértices, 3,455,685 índices e 93,772 floats de
  material (17 por material). Tipos de nó 0 = 1,309 / 1 = 5,325; modo de blend 0 = 3,868 /
  1 = 1,457; flag alpha 0 = 5,299 / 1 = 26.
- O código-fonte do UNI2-IM define os 17 floats de material como `DiffuseColor[0..3]`,
  `AmbientColor[4..7]`, `SpecularColor[8..11]`, `EmissiveColor[12..15]` e `Shininess[16]`
  (`src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`, `FbxExReader.cpp:150-166`,
  `FbxExWriter.cpp:109-117`, `FbxExWriter.h:10,31-36`). No levantamento, os slots 3/7/11/15
  contêm apenas 0.0/1.0; os slots 0–2 variam de 0.0699782–1; 4–6 são 0 em 3,352 e 1 em 4; 8–10
  são 0 em 4,178 e 1 em 80; 12–14 são 0 em 5,483 com máximo 0.125193; o slot 16 é 0 em 1,880 com
  máximo 50.
- Verificação binário-vs-JSON: contagens 29/29, ordem dos blocos, nomes de textura, tipos de nó,
  histogramas de blend/alpha e listas de quadros por anime coincidem com `bg.fbx.json`. Hashes de
  valores de material diferem em 6 palcos (`bg010`, `bg013`, `bg014`, `bg019`, `bg023`, `bg028`)
  apenas porque o JSON armazena decimais arredondados enquanto o binário armazena float32; a
  diferença absoluta máxima é ≈3.6×10⁻⁸ (efetivamente iguais). Esta é uma **comparação
  estrutural, não uma reconstrução independente byte a byte**.
- 39 entradas de textura referenciam nomes não presentes como arquivos de palco (incluindo dois
  nomes vazios em `bg010`/`bg025`); 204 referências de textura de material não são arquivos de
  palco (199 em `bg020`, 3 em `bg010`, 2 em `bg025`).
- Arquivos nos diretórios de palco: `.dds` 735 (DXT1 443, DXT5 270, DXT3 22), `.bin` 29, `.json`
  29, `.img` 81, `.pat` 4, `.txt` 5, `.png` 2, `.fbx` 7. As sete entradas `.fbx` são ASCII FBX
  (prefixo `; FBX 6.0` ou `; FBX 7.0`), não FBX binário Kaydara.
- **Entradas `.img` (E-018):** todas as 84 entradas `.img` instaladas (2,197,160 B; mín. 24,
  máx. 32,788) começam com cinco i32 LE `(0, 7, 2, dword3, dword4)`; o tamanho do payload
  `20 + dword3*dword4*4` coincide em 84/84. 81 arquivos estão em 27 diretórios de palco (três por
  palco: `stage_bokashi_alpha.img`, `stage_color.img`, `stage_specular.img`); `bg027` e `bg028`
  têm `bg.fbx.bin` mas nenhum `.img`; `bg\bg65535` tem três `.img` (`stage_bokashi_alpha.img` 24 B
  `(1,1)`, `stage_color.img` 32,788 B `(4096,2)`, `stage_specular.img` 28 B `(1,2)`) e nenhum
  `bg.fbx.bin`/`bg.fbx.json`. O `src/Game/Stages/StageArchive.cpp:67-72` do UNI2-IM lista o magic
  de `.img` como `"\0\0\0\0\x07\0\0\0"` (comprimento 8), verificado por `MagicFor :101-112` e
  `MagicOk :1879-1893`; `Take`/`MbtlSource :270-315`; `StageMbtlIndex.inc` lista três `.img` por
  palco.

## Discrepância e incógnitas restantes

**Nota de discrepância:** a afirmação da wiki de que "palco é uma pasta solta `bg\bgNNN`"
descreve, no máximo, um layout de substituição de mod (`UNI2-IM\Mods\bg\bgNNN` ou um pack) ou uma
cópia de trabalho extraída; no jogo instalado os arquivos são entradas de arquivo dentro de `d/`.
Além disso, 29 diretórios carregam `bg.fbx.bin` (incluindo `bg090`), enquanto a wiki afirma "28
palcos distribuídos". Veja D-12 em
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md).

Ainda **UNKNOWN**:

- Comportamento de conversão/runtime, renderização e reprodução de animação dos blocos do
  contêiner.
- Significado dos 39 nomes de textura ausentes e das 204 referências de textura de material que
  não são de palco, e dos nomes de textura vazios.
- Significado de `dword3`/`dword4` de `.img`, interpretação de pixels e uso pela engine (Q-15).
- Se um `bg.fbx.bin` reconstruído é aceito ou coincide byte a byte com o original.
- O que `object.txt`, `bg.fbx`, `bg.fbx.json` e outros arquivos de palco contêm/significam além da
  correspondência estrutural com o JSON.

## Trabalho restante (somente leitura primeiro)

1. Auditar os leitores/escritores de palco do UNI2-IM (`FbxExReader.cpp`, `FbxExWriter.cpp`,
   `FbxToFbxEx.cpp`, `StageArchive.cpp`) e documentar apenas campos confirmados na fonte.
2. Construir um parser/teste independente somente depois que o layout estiver totalmente
   especificado e fixtures sintéticas forem possíveis; manter a confiança do registro `unknown`
   até lá.
3. Reconstrução byte a byte e aceitação em runtime exigem testes explícitos e execuções
   controladas no jogo fora do kit somente leitura deste repositório.

Acompanhado como Q-07 e Q-15 em [open-questions.md](../research/open-questions.md). Para o
tratamento próprio de palcos do UNI2-IM, veja [stages/README.md](../stages/README.md).

## Fontes

- `wiki/Stage-models.md` (afirmação documental)
- `src/Game/Stages/FbxToFbxEx.cpp:237-242,1183-1186`
- `src/Game/Stages/FbxExReader.cpp:150-166`; `FbxExWriter.cpp:109-117`; `FbxExWriter.h:10,31-36`
- `src/Game/Stages/StageArchive.cpp:67-72,101-112,270-315,1879-1893`
- `docs/research/evidence-log.md` E-002, E-003, E-017, E-018, E-020
- `schemas/resource-formats/fbxex-stage-model.json`
