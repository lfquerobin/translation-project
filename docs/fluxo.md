# Tradução e revisão por unidade

Escolha uma atividade. Use as [dez passagens](../AGENTS.md#traduzir-e-aprovar-por-capítulo) para conduzir a leitura e os [critérios de entrega](../AGENTS.md#registrar-e-entregar) para decidir o que pode encerrar. A obra pode exigir cotejos adicionais.

| Atividade e entradas | Ações | Evidência mínima | Quando encerrar | Se houver impedimento |
| --- | --- | --- | --- | --- |
| Tradução nova · edição, fontes, contexto e decisões | Confirme os limites, leia, redija e percorra as conferências até o arquivo salvo. | Caminho, cobertura e alcance por fonte, releitura, falantes e formato. | Unidade integral com etapas aplicáveis vigentes e sem bloqueios. | Busque outra via legítima da mesma edição. Delimite o que ficou sem cotejo e deixe a etapa aberta. |
| Revisão · português vigente, fontes integrais e histórico | Verifique a versão, confronte a cena e corrija só o demonstrável. Releia o português. | Trecho, evidência, decisão e alcance reconferido, mesmo se a redação ficar igual. | Escopo combinado conferido e registrado. Uma revisão parcial só encerra esse recorte. | Registre a dúvida e a próxima verificação. Mantenha aberta a etapa afetada. |
| Retradução · versão anterior, motivo e fontes integrais | Preserve a versão anterior, refaça a leitura e a redação e compare as soluções em contexto. | Referência à versão anterior, motivo das diferenças e novas evidências por fonte. | Nova versão passou pelas conferências integrais da tradução nova. | Preserve o texto anterior e identifique a proposta como trabalho. |
| Mudança de glossário · entrada, fonte e variantes | Busque no acervo e na memória disponível. Confira cada ocorrência na cena, inclusive flexões e citações. | Forma anterior e nova, motivo, fonte, unidades afetadas e exceções em `GLOSSÁRIO.md`. | Todas as candidatas decididas, mudanças reconferidas e fichas e índice atualizados quando usados. | Liste ocorrências abertas e a evidência que falta. Evite substituição global. |
| Revisão de volume · inventário, estados e arquivos | Compare ordem, limites, sumário, extras, notas e imagens conforme o [guia de EPUB](traduzir-epub.md#acompanhar-e-conferir-a-entrega). | Resultado por unidade e conferência datada do conjunto salvo. | Todas as unidades e o conjunto foram conferidos e aprovados. | Identifique o volume como trabalho e localize a primeira lacuna no inventário. |
| Retomada · última anotação, fontes e versão salva | Confira a vigência e releia a transição antes de prosseguir. | Intervalo recuperado, última passagem confirmada e próximo trecho. | Ponto de partida confirmado. Volte à atividade interrompida. | Se a versão divergir, compare as mudanças e reabra o escopo incerto. |

## Leitura independente

Em trechos difíceis, reserve a justificativa anterior. Releia o original com a cena, identifique o que a gramática permite e formule outra leitura antes de consultar a primeira análise. Compare depois as duas hipóteses com a intermediária e o contexto. Registre na evidência da etapa o trecho, as leituras, o indício decisivo ou a ambiguidade preservada. Se a dúvida editorial alterar o sentido, mantenha a etapa aberta. Uma segunda leitura própria continua sendo do mesmo responsável.

Priorize omissões e erros de sentido antes de ajustar voz, ritmo e apresentação. Não troque uma formulação defensável por preferência. Preserve alterações expressas do usuário. Se houver conflito com a fonte, registre o trecho e a divergência para decisão, sem desfazer a escolha.

## Registro e retomada

Em projetos simples, use o [acompanhamento](../modelos/projeto/ACOMPANHAMENTO.md) e as [pendências](../modelos/projeto/PENDÊNCIAS.md). Com automação, escreva no cadastro canônico e regenere as vistas pela ferramenta da obra. Para o [contrato v2](registro-e-verificador.md#revisões-e-vigência-no-schema-central-v2), distribua os resultados assim.

- **1 a 3** identificam unidade, edição, fontes e versão de trabalho. Não geram aprovação.
- **4 e 5** alimentam `fidelidade_original` e `fidelidade_intermediaria` separadamente, além de `cobertura`, `notas` e `imagens`. Cobertura integral não comprova cotejo.
- **6 a 9** alimentam `falantes` e `naturalidade`. Anote decisões de voz e continuidade nas respectivas evidências, no glossário ou nas referências de voz. Reabra fidelidade se a continuidade revelar erro de sentido.
- **10** registra `formato` e confirma a vigência das etapas afetadas. Consulte o status e investigue avisos. Uma consulta bem-sucedida não aprova prosa.

Ao interromper, registre data, unidade, edição, versão salva (hash quando disponível), cena, última passagem confirmada, limites por fonte, dúvida e próximo trecho identificável. Em v2, acrescente ao histórico um evento `parcial` da etapa executada com `escopo` em intervalos e próximo passo em `evidencias`. Como vale o último evento, inclua todos os intervalos ainda comprovados nessa versão. Sem leitura, deixe pendente. Ao retornar, confira também as fontes e as decisões que mudaram. Se interrompeu a releitura contínua, refaça-a por inteiro antes de concluí-la.

Aproveite evidência apenas para o escopo, a edição e a versão comprovados. Histórico sem versão orienta a investigação. Uma URL estável não garante conteúdo idêntico. Compare a redação vigente antes de editar, inclusive em lote. Recoteje a passagem inteira e suas transições em cada fonte e confira efeitos em falas e retomadas. Mudanças extensas pedem revisão integral. Mesmo uma alteração de apresentação pode mudar o hash. Confira o arquivo e reavalie a releitura. Preserve eventos antigos e nunca transfira uma conclusão integral para outro hash com base apenas no recorte revisto.

## Cinco simulações

Casos fictícios e independentes, sem efeito sobre o acervo. V1 e V2 abreviam versões, não são hashes para preencher no cadastro.

| Situação | Onde fica registrada | Como retomar |
| --- | --- | --- |
| C01, duas fontes da edição E1 | Em `unidades`, duas entradas em `fontes` e eventos distintos no histórico para original e intermediária de V1. | Compare as duas referências e o hash com o status. Confira as demais etapas antes de encerrar. |
| C01, revisão interrompida | Em `historico`, fidelidade ao original parcial de V1, `escopo` igual a `["cena 1, §§ 1–4"]`. Evidência indica passagem 4 e próxima fala do § 5. | Releia a ligação entre §§ 4 e 5 e prossiga pelo § 5 se a versão coincidir. |
| C01, original inacessível | No acompanhamento, original pendente em toda a unidade. Registre tentativas e edição. Mantenha o resultado da intermediária separado. | Recupere E1 por via legítima, confira os limites e coteje desde a abertura. |
| “Farol” passa a “Torre” | No glossário, decisão e candidatas C01 e C02. Em C01, V2 pede reconferência. Em C02, a citação preserva a forma anterior. | Confira a cena alterada em C01 e as etapas invalidadas. Documente a exceção em C02. |
| Volume V01 sem epílogo traduzido | Inventário e acompanhamento indicam epílogo pendente. Em v2, mantenha a unidade vinculada e o conjunto aberto. | Complete o epílogo, confira sua aprovação, depois reabra sumário e arquivos e valide o conjunto. |
