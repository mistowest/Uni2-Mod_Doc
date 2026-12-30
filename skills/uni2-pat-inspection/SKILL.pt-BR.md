---
name: uni2-pat-inspection
description: Inspecionar e validar arquivos PAniDataFile (.pat) somente leitura, resumir padrões, sprites, partes e atlas, e extrair payloads DDS embutidos para um diretório temporário. Use para pesquisa de sprite/atlas; nunca para reconstruir ou aplicar patch em arquivos .pat.
---

# Inspeção de PAT do UNI2

Use esta skill para inspeção estrutural de um arquivo `.pat` (`PAniDataFile`) extraído de um arquivo
`d/` de Sys:Celes ou fornecido pelo usuário. O analisador espelha a caminhada de tags do
`PatReader.cpp` do UNI2-IM para o subconjunto verificado, valida cabeçalhos DDS de atlas e decodifica
o stream RLE sem escape do PAT para verificar a conclusão.

## O que esta skill pode e não pode fazer

- **Pode:** relatar status de assinatura/marcador de fim, contagens de padrão/sprite/parte/atlas,
  dimensões/formato/armazenamento de atlas, conclusão de RLE, hashes DDS, problemas de validação e
  extrair payloads DDS de atlas byte a byte.
- **Não pode:** decodificar pixels, editar ou gravar arquivos `.pat`, recodificar RLE, reempacotar
  arquivos ou provar compatibilidade em runtime. Não há compilador de animação. Veja
  [a matriz de prontidão](../../docs/pt-BR/reconstruction/readiness-matrix.md).

## Fluxo de trabalho

1. **Obtenha um arquivo em um local temporário** (normalmente pela skill `uni2-archive-research`).
   Nunca aponte a extração para o repositório ou o diretório do jogo.
2. **Valide primeiro** com a ferramenta MCP `pat_validate` (`{"file": "..."}`) ou a CLI:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc pat validate "/tmp/uni2-research/sample.pat" --json
   ```
   Separe **erros** de **avisos**. Problemas de nível erro fazem o documento falhar na validação e
   bloqueiam a extração de DDS. Avisos incluem `missing_end_marker`, `trailing_bytes_after_end`,
   `atlas_without_dds` e divergências de dimensão/tamanho de DDS.
3. **Inspecione a estrutura** com `pat_inspect`: mantenha o resumo padrão (`include_details` false)
   para arquivos grandes; com `include_details=true`, `max_items` limita as amostras retornadas de
   partes e padrões (padrão 50, máx. 500) e um bloco `details` relata totais e truncamento.
4. **Extraia atlas DDS apenas quando necessário**, para um diretório temporário:
   ```bash
   PYTHONPATH=src python3 -m uni2_mod_doc pat extract-dds \
     "/tmp/uni2-research/sample.pat" "/tmp/uni2-research/dds"
   ```
   `pat_extract_dds` recusa documentos com erros e arquivos `.dds` existentes a menos que
   `force=true`; os nomes de arquivo são saneados. Arquivos DDS extraídos são assets do jogo
   protegidos por direitos autorais: mantenha-os fora do repositório e apague-os ao terminar.
5. **Interprete com cuidado.** Dois formatos de atlas foram observados e validados (ARGB numérico
   formato 21 e DXT5), e tanto armazenamento direto quanto RLE aparecem; `packed == surface + 128`
   distingue armazenamento direto. Referências de atlas ausentes em partes, tags desconhecidas e
   semântica de animação são questões abertas de pesquisa. Relate contagens/hashes e cite os docs de
   formato; não infira significado de jogo apenas a partir de nomes.

## Mapa de referência

- [Formato PAniDataFile](../../docs/pt-BR/formats/panidatafile-pat.md) — tags, payloads de atlas,
  regras RLE, limites e questões abertas.
- [Saída DDS](../../docs/pt-BR/formats/dds.md) — cabeçalhos observados, validação e limites.
- [Guia de extração](../../docs/pt-BR/extraction/README.md) — opções CLI/MCP e regras de recusa.
- [Registro de evidências](../../docs/pt-BR/research/evidence-log.md) — verificações em arquivos reais
  e seus hashes/contagens exatos.
- [Servidor MCP](../../docs/pt-BR/mcp/README.md) — esquemas de ferramentas e configuração de cliente.
