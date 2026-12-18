# Orientações da obra

Abra e leia o [guia editorial do Projeto de Tradução](https://github.com/lfquerobin/translation-project-portuguese/blob/main/AGENTS.md) antes de iniciar uma tradução ou revisão. Consulte também as fontes e os registros deste repositório.

## Convenções locais

| Item | Decisão da obra |
| --- | --- |
| Escopo e edição | A definir em conjunto com as fontes. |
| Organização e numeração | A definir conforme a versão e suas unidades. |
| Cabeçalhos e nomes de arquivo | A definir com base nos dados da fonte. |
| Falas, pensamentos e citações | A definir conforme as marcações da fonte e o formato de entrega. |
| Separadores e notas | A definir conforme a fonte e o formato de entrega. |
| Acompanhamento e status | Indique o cadastro. No modo manual, edite acompanhamento e pendências. No modo estruturado, edite `projeto.json` e regenere as vistas. |
| Conferência e entrega | Cobertura, cotejo por fonte, falantes, notas e imagens aplicáveis, releitura em português, versão salva e bloqueios. |

Confirme as convenções relevantes antes de salvar a primeira unidade. Registre as escolhas neste arquivo e consulte [LINKS.md](LINKS.md) para as fontes da obra.

## Trabalho por unidade

Siga o [roteiro por atividade](https://github.com/lfquerobin/translation-project-portuguese/blob/main/docs/fluxo.md). Defina aqui quais fontes e pendências impedem a aprovação. Registre a retomada no [acompanhamento](ACOMPANHAMENTO.md) ou, se houver vistas geradas, no cadastro que as alimenta. Identifique neste guia o cadastro e os comandos locais ao adotar automação.

## Versionamento

Ao concluir alterações, faça commit neste repositório e envie os commits ao GitHub pelo remoto `origin`, seguindo o fluxo de branches da obra. Faça o mesmo em cada repositório afetado, sem pedir nova confirmação. Confira o envio. Se falhar, preserve os commits locais e informe a causa.

## Consulta com cadastro central v2

Com a versão 0.2.0 ou posterior instalada, execute `traducao contexto preparar ID --projeto .` e `traducao contexto buscar ID "termo" --projeto .`. Use `nova` apenas após o acervo. Durante uma retradução independente consulte somente referências anteriores. Preserve a redação antes de abrir o alvo salvo. Em revisão, execute `traducao contexto retomar ID --projeto .` e, antes da entrega, `traducao contexto conferir ID --projeto .`. Examine as evidências e os requisitos próprios da obra. Consulte o [roteiro da central](https://github.com/lfquerobin/translation-project-portuguese/blob/main/docs/contexto.md).
