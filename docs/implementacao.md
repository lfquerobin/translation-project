# Histórico técnico de translation-project-portuguese

Para executar o projeto, consulte os [testes locais](../README.md#testes-locais) e o [guia de ferramentas](registro-e-verificador.md). O histórico completo de cada alteração permanece no Git.

## Marcos da biblioteca

| Área | Mudança | Referência no Git |
| --- | --- | --- |
| EPUB | Inventário, limites de leitura, alinhamento de blocos e importação por edição. | `2a3ea4d`, `7d6f3dd` |
| Registro | Cadastro v2, vigência de revisões, migração e geração de vistas pela linha de comando. | `d061fbf`, `dbb1315` |
| Continuidade | Glossário, vozes e índice local de segmentos. | `9e5780a`, `149d17c` |
| Trabalho editorial | Memória por momento narrativo, dez passagens de revisão e painel por arco. | `7315cb8`, `c534b26`, `19e94f1` |
| Versão 1.0.0 | Consolidação do roteiro e da consulta narrativa na biblioteca central. | `d45cdba`, `c92eb03` |
| Revisão por cena | Filtros por ciclo, ponto de vista e conhecimento, busca de termos afetados e importação por bloco. | `8930da7` |
| Avaliação de alterações | [Comparação cega com Re:Zero](regressao-rezero.md) e apuração por capítulo e critério. | `f7ee2cc` |

## Compatibilidade

- A numeração do inventário v1 depende dos parágrafos XHTML e dos blocos Markdown. Para representar fusões e divisões, use o [alinhamento explícito v2](registro-e-verificador.md#alinhamento-explícito-no-inventário-v2).
- O cadastro admite dispensas legadas para leitura. Ao validar a entrega, confira a versão do texto e a aplicabilidade da dispensa segundo o [contrato de adaptação](registro-e-verificador.md#contrato-para-adaptadores-de-obra).
- A [validação automatizada](../.github/workflows/validacao.yml) cobre Windows e Linux. O [teste integrado](../tests/test_fluxo.py) exercita o fluxo com uma obra sintética.
