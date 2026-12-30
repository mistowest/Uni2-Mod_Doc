# Registro e índice de formatos

O registro legível por máquina fica em
[`schemas/resource-formats/registry.json`](../../../schemas/resource-formats/registry.json). Cada
formato tem um arquivo de metadados no mesmo diretório, e cada página de especificação abaixo é
validada por `uni2-mod-doc registry validate` e `uni2-mod-doc docs check`.

Os rótulos de confiança descrevem **evidências**, não permissão para redistribuir assets. Veja
[research-methodology.md](../research/research-methodology.md) para as definições.

## Formatos registrados

| ID | Formato | Confiança | Ler | Validar | Extrair / decodificar | Escrever / reconstruir | Especificação |
|---|---|---|---|---|---|---|---|
| `data-archive-index` | índice de arquivo de dados `d/` | **CONFIRMED** | sim | sim | extrair entradas | não | [data-archive-index.md](data-archive-index.md) |
| `panidatafile-pat` | `PAniDataFile` (`.pat`) | **CONFIRMED** (subconjunto estrutural) | sim | sim | extrair atlas DDS | não | [panidatafile-pat.md](panidatafile-pat.md) |
| `pat-rle-atlas` | stream RLE com escape zero de atlas PAT | **CONFIRMED** | sim | sim | decodificar | não | [panidatafile-pat.md](panidatafile-pat.md#atlas-payloads) |
| `dds` | contêiner de textura DDS (saída de atlas PAT) | **CONFIRMED** | cabeçalho | cabeçalho | extrair DDS | não | [dds.md](dds.md) |
| `ha6` | arquivos de dados HA6 (`.ha6`) | **UNKNOWN** (apenas observações estruturais) | não | não | não | não | [ha6.md](ha6.md) |
| `pal` | arquivos de paleta (`.pal`) | **UNKNOWN** (apenas observações estruturais) | não | não | não | não | [pal.md](pal.md) |
| `fbxex-stage-model` | contêiner de modelo de palco (`bg.fbx.bin` / `fbxex`) | **UNKNOWN** (apenas observações estruturais) | não | não | não | não | [fbxex-stage-model.md](fbxex-stage-model.md) |

Todo arquivo de metadados define `"reconstruction_implied": false`. Nenhum formato possui
ferramentas de `write` ou `reconstruct`.

## Arquivos de metadados

| Formato | Metadados |
|---|---|
| `data-archive-index` | [`data-archive-index.json`](../../../schemas/resource-formats/data-archive-index.json) |
| `panidatafile-pat` | [`panidatafile-pat.json`](../../../schemas/resource-formats/panidatafile-pat.json) |
| `pat-rle-atlas` | [`pat-rle-atlas.json`](../../../schemas/resource-formats/pat-rle-atlas.json) |
| `dds` | [`dds.json`](../../../schemas/resource-formats/dds.json) |
| `ha6` | [`ha6.json`](../../../schemas/resource-formats/ha6.json) |
| `pal` | [`pal.json`](../../../schemas/resource-formats/pal.json) |
| `fbxex-stage-model` | [`fbxex-stage-model.json`](../../../schemas/resource-formats/fbxex-stage-model.json) |

## O que "verificado" significa aqui

- Formatos **CONFIRMED** foram analisados a partir de arquivos reais do jogo instalado (hashes e
  contagens em [evidence-log.md](../research/evidence-log.md)) e verificados de forma cruzada
  com o código-fonte do UNI2-IM quando aplicável.
- **CONFIRMED (structural subset)** para `.pat` significa que o subconjunto de tags e campos lidos
  por `PatReader.cpp` do UNI2-IM foi verificado em três arquivos em profundidade (E-004) e
  estruturalmente em todas as 591 entradas instaladas com zero problemas (E-011). **Não** é uma
  gramática completa: tags desconhecidas são puladas por ressincronização, e a semântica de
  animação/render não foi verificada.
- Formatos **UNKNOWN** (`ha6`, `pal`, `fbxex-stage-model`) têm observações estruturais registradas
  em suas páginas e no evidence log, mas nenhuma gramática verificada e nenhum parser/ferramenta.
  Nenhum layout ou semântica é afirmado. Outras extensões pesquisadas (`.wav`, `.cg`, `.img`,
  `.lst`, `.csv`, `.txt`, replays) estão documentadas em páginas de domínio/evidência, mas não são
  formatos registrados e não têm parsers no kit.

A extração nunca implica reconstrução. Veja
[reconstruction/readiness-matrix.md](../reconstruction/readiness-matrix.md).

## Adicionar ou alterar uma entrada de formato

1. Adicione ou atualize o JSON de metadados em `schemas/resource-formats/`.
2. Registre-o em `registry.json` (`id`, `name`, `metadata`, `confidence`, `tooling`, `spec`).
3. Escreva ou atualize a página de especificação em `docs/formats/` com rótulos de confiança,
   evidências exatas (linhas de código ou entradas do evidence log) e limites explícitos.
4. Defina apenas flags de ferramentas que correspondam a código implementado e testado. Mantenha
   `write` e `reconstruct` como falsos, a menos que um escritor tenha evidências de round-trip e de
   aceitação em runtime.
5. Execute:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc registry validate --root .
PYTHONPATH=src python3 -m uni2_mod_doc docs check --root .
```

`registry validate` verifica se as entradas do registro e os metadados concordam em `id`, `name`,
`confidence` e `spec`, se evidências e limites não estão vazios, se `reconstruction_implied` é
falso e se as flags de ferramentas dos metadados são consistentes com a lista de ferramentas do
registro.
