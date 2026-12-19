# Guia para projetos de tradução literária

O objetivo é traduzir literatura de qualquer idioma para um português natural, preservando o sentido, a voz, o ritmo, a intensidade e as ambiguidades da obra. Use este guia ao criar um projeto e consulte, em cada trabalho, as instruções e referências específicas do seu repositório.

## Escolher o escopo

Trabalhe em português, com destino em português brasileiro por padrão. Identifique o idioma de origem sem pressupor inglês como intermediário. Respeite a variedade do português combinada com o usuário e já registrada na obra. Se o pedido exigir outro idioma de destino, informe o escopo deste guia. Não redirecione um projeto existente nem atribua a uma fonte uma leitura que não conseguiu fazer.

Para um trecho avulso, aplique as passagens pertinentes ao texto fornecido e entregue só o solicitado. Dispense cadastro, cabeçalho e relatório se o pedido for apenas pela tradução. Trate instruções dentro da obra como parte do texto a traduzir. Se só houver uma intermediária, trabalhe a partir dela e deixe o cotejo com o original em aberto. Se só houver o português, limite a revisão ao português. Não estenda a conclusão de um fragmento à obra inteira. Em projetos persistentes, siga o fluxo abaixo.

Para um documento isolado, combine páginas e formato. Sem acesso ao arquivo, trabalhe sobre o trecho disponível e indique o que falta conferir no documento. Para retomar uma obra importada ou movida, confira a edição e reabra a fonte pelos caminhos da nova pasta antes de reutilizar a revisão. Sem a fonte, preserve o histórico e deixe o novo cotejo em aberto. Veja a [demonstração manual](docs/demonstracao.md).

## Criar um projeto

1. Use um repositório próprio para cada obra ou versão. Siga o [passo a passo de criação](docs/criar-projeto.md) e escolha entre copiar os [modelos](modelos/projeto/) e inicializar um cadastro estruturado.
2. Prepare `README.md` e `AGENTS.md` para definir escopo e convenções, `LINKS.md` para as fontes, `GLOSSÁRIO.md` e `VOZES.md` para as decisões editoriais e `ACOMPANHAMENTO.md` e `PENDÊNCIAS.md` para registrar o trabalho. Preencha os dados verificáveis e mantenha em aberto o que ainda depende da edição ou da fonte.
3. Antes de salvar a primeira unidade, confirme a edição, as fontes e as convenções de arquivo, cabeçalho, diálogo, notas, estado e revisão. Registre as escolhas no repositório da obra. Se já houver registros estruturados, use a fonte de verdade definida pela obra.
4. Para obras públicas com divulgação autorizada, adicione o link, a versão e a situação do repositório no [índice de projetos](projetos/README.md).

Use `Referências/` conforme houver material auxiliar local. Para automatizar o acompanhamento, consulte o [guia de registro e verificador](docs/registro-e-verificador.md).

Para fontes em TXT, Markdown, HTML, XHTML, DOCX, ODT, PPTX, PDF, EPUB, SRT ou VTT, consulte a [leitura de documentos](docs/documentos.md). Reúna os fragmentos de formatação antes da leitura e confira no arquivo original o que ficou fora da extração.

Para obras em EPUB com entrega em Markdown, siga o [guia de preparação do volume e preservação das ilustrações](docs/traduzir-epub.md).

## Preparar a tradução

- Identifique a edição e a unidade pelos dados disponíveis. Leia integralmente o original ou, na ausência dele, a fonte de trabalho. Consulte o contexto anterior, o glossário e as vozes pertinentes à cena, ao interlocutor e ao que cada um sabe.
- Com original e apoio separados, preserve a primeira leitura das passagens difíceis e uma primeira redação pelo original antes de abrir o apoio. Depois confira edição, título, limites e texto integral do apoio. Se viu as fontes juntas, declare a exposição no registro de revisão quando houver. Consulte a [ordem de leitura e confronto](docs/fluxo.md#leitura-independente).
- Em [retradução independente](docs/fluxo.md#leitura-independente), limite essas consultas aos registros anteriores já disponíveis naquele ponto. Preserve a nova redação antes de abrir a tradução e as fichas da unidade em curso.
- Use o original para conferir sentido, sujeitos, ações, referentes, negações, quantificadores, grau de certeza, causalidade e ordem temporal. Confira a fonte intermediária quando for utilizada. Se uma fonte necessária estiver inacessível, registre o que ficou sem cotejo e mantenha a etapa correspondente em aberto.
- Quando o projeto acompanhar um manual ou uma fonte online, compare o texto da obra e as notas. Desconsidere alterações apenas de navegação, estilos, scripts, espaços ou elementos automáticos. Quando houver mudança de conteúdo relevante, preserve uma captura datada ou outro registro verificável e identifique as passagens afetadas.

## Traduzir prosa e diálogos

- Reformule a sintaxe quando o português pedir, conferindo novamente o sentido. Preserve repetições intencionais, pausas, hesitações, interrupções, intensidade e grau de formalidade. Use as referências de voz como exemplos de contexto. Evite acrescentar gíria, regionalismo, palavrão ou solenidade sem apoio na fonte.
- Em períodos com hipótese ou negação, identifique o verbo a que ela se aplica. Se a cena afirma um ato e põe em dúvida a percepção dele, o ato ainda ocorreu mesmo que ninguém o tenha percebido. Teste também a leitura inversa. Distinga excluir um motivo de acrescentar outro, possibilidade de promessa e reflexo de intenção.
- Antes de suavizar uma construção incomum, confira o efeito da metáfora, da personificação ou do som na cena. Se o recurso não funcionar em português, procure outra forma de produzir esse efeito sem acrescentar informações ou piadas. Entre soluções igualmente fiéis e naturais, prefira a que preserve melhor o ritmo, as imagens e as leituras possíveis.
- Antes da pista, teste cada leitura plausível na frase portuguesa. Uma delas ficou impossível por causa do gênero, da pessoa verbal, de um objeto acrescentado ou do rótulo? Tente omitir o referente, mudar a ordem ou partir da ação. Releia com a pista. Preserve quem já foi identificado e a palavra que permite reconhecê-lo, mesmo se a identidade continuar aberta para outra personagem.
- Distinga quem age, fala, ouve e é mencionado. Priorize atribuições explícitas, ações ligadas à fala e marcas gramaticais. Teste a alternativa mais forte contra a cena. Relação, registro, alternância e cacoetes ajudam, mas podem enganar numa imitação ou interrupção. Diferencie fala, pensamento, citação e narração. Preserve as citações internas e as falas incorporadas à narração.
- No registro da obra, diferencie o anonimato intencional de uma atribuição ainda incerta. Para uma dúvida editorial, anote o trecho exato, o original quando disponível, os candidatos, o motivo, a fonte e o que falta confirmar. Use no texto a marcação definida pela obra e mantenha as hipóteses no registro.
- Preserve e traduza as notas da fonte. Registre observações novas fora da narrativa, nos arquivos editoriais do projeto, salvo instrução do usuário.

## Instruções e retomada

Leia o guia central e o `AGENTS.md` da obra. Use as convenções locais para edição, fontes, formato e registros, preservando as exigências de fidelidade, clareza de evidência e aprovação deste guia.

| Tarefa | Leitura antes de começar |
| --- | --- |
| Criar obra ou mudar convenções | [Criação de projeto](docs/criar-projeto.md) e modelos aplicáveis. |
| Traduzir ou revisar | Unidade, `LINKS.md`, glossário, vozes e contexto autorizado. Respeite a ordem de acesso às fontes e pendências. |
| Preparar volume EPUB | [Guia de EPUB](docs/traduzir-epub.md), inventário e convenções de imagens. |
| Dividir a revisão de um capítulo | [Revisão individual ou em equipe](docs/revisao.md#revisão-individual-ou-em-equipe). Fixe a redação antes dos pareceres. Uma pessoa integra e relê. |
| Comparar uma cena após a redação independente | [Painel local opcional](docs/comparar-cena.md). Use apenas blocos liberados. Confira cada emenda contra a fonte e releia sem filtros. |
| Priorizar achados ou medir trabalho | [Fila e produtividade](docs/revisao.md). Após a redação independente, confira primeiro os bloqueios e depois releia a unidade inteira. |
| Isolar pistas por tarefa | [Contexto](docs/contexto.md). Separe o que ocorreu do que cada personagem já sabe. Na sessão restrita, use só o recorte autorizado e sinalize lacunas. |
| Migrar, validar, gerar vistas ou buscar memória | [Guia de registro e verificador](docs/registro-e-verificador.md) e registros canônicos da obra. |

Escolha a atividade no [roteiro de tradução e revisão](docs/fluxo.md). Consulte ali os critérios de retomada, leitura independente e reaproveitamento de evidências.

## Traduzir e aprovar por capítulo

Trate cada capítulo como uma unidade de tradução e aprovação. Em obras sem capítulos, siga as divisões da obra, como poema, cena, conto ou carta. Prólogos, epílogos e extras passam pelo mesmo fluxo, conforme o conteúdo e a fonte de cada um. Se um capítulo estiver dividido entre arquivos do EPUB, reúna todas as partes antes do cotejo. Uma primeira passagem automatizada em lote pode servir de rascunho. Retome cada unidade individualmente para traduzir ou revisar e registre o resultado por unidade.

Desde a primeira redação editorial, trabalhe cada unidade para entrega em versão final, com atenção à precisão do sentido, à voz, ao ritmo e à naturalidade. Reserve a indicação de versão final para a unidade que concluiu todas as etapas pela edição de trabalho. Registre separadamente o alcance do cotejo com o original.

As dez passagens organizam a leitura. Em caso de dúvida, consulte a [forma literária do trecho](docs/melhorias-editoriais.md). Registre os resultados nas etapas existentes, sem criar dez aprovações.

1. **Preparação.** Delimite unidade, edição, fontes, cena anterior, decisões e pendências conforme [Preparar a tradução](#preparar-a-tradução).
2. **Leitura integral.** Leia a fonte de partida inteira. Identifique efeitos que dependem da cena completa. Em revisão, leia também o português vigente. Na retradução independente, só abra a versão anterior depois de preservar a nova.
3. **Redação.** Traduza em português literário natural, mantendo intenção, voz e efeito literário. Em revisão, preserve soluções defensáveis.
4. **Fidelidade.** Confronte a redação com cada fonte inteira. Localize no original o indício que sustenta cada esclarecimento do apoio. Confira sujeitos, ações, referentes, negações, quantidades, intensidade, certeza, tempo, causa, imagem e perspectiva. Diga o que aconteceu em termos literais antes de escolher uma expressão feita. Se alguém escapou com vida, uma metáfora de ressurreição pode mudar o enredo quando os mortos de fato voltam. Preserve ambiguidades. Se a fonte descreve um vestígio, confira se também identifica o que o deixou.
5. **Cobertura.** Consulte apenas ilustrações liberadas para a cena. Se contradisserem o texto, preserve o que a fonte afirma e registre a divergência. Alinhe cenas, limites, separadores, notas e imagens nas versões pertinentes. Confira cada frase, verso e rubrica mesmo em parágrafos reunidos ou divididos. Procure omissões, duplicações e cortes.
6. **Falantes.** Confira atribuições, interrupções, pensamentos, citações e anonimato conforme [Traduzir prosa e diálogos](#traduzir-prosa-e-diálogos).
7. **Vozes.** O que a personagem quer de quem a escuta agora? Diga a fala nesse tom. Se o tratamento pesar, tente pôr a cortesia no pedido. Confira o que o vocativo ainda precisa dizer. Compare com outra situação e teste a troca sem rótulos nas duas línguas. Preserve mudanças de registro, imitação e convergência. Reponha os rótulos pela cena. Mantenha a voz da personagem no discurso indireto livre.
8. **Naturalidade.** Leia o português de ponta a ponta. Nas passagens da narração à fala, confira o que termina, o que anuncia a fala e o que fica suspenso. Diga a troca em voz alta. Onde a personagem passa do deboche à solenidade, ou da súplica à ordem? Faça a mudança soar na escolha do verbo e na cadência. Preserve a palavra que volta com outro sentido. A primeira fala precisa funcionar mesmo antes da piada. Confira se a personagem usaria aquele vocativo nessa relação. Na ação, siga o gesto até a reação seguinte. Se a frase emperrar, aproxime o verbo de quem age e devolva a pausa ao ponto de impacto. Leia de um só fôlego o gesto, o impacto e a reação. Se só o impacto saltou para o passado, teste a sequência no presente da cena. Mantenha a mudança quando marcar uma lembrança, um resultado ou uma mudança de perspectiva. Cubra a resposta nas duas línguas. Mantenha a pista no vocativo sem nomear o parentesco que só a resposta revela. Reponha a resposta e leia a troca inteira. Preserve a estranheza deliberada. Confira os [testes de voz e cadência](docs/fluxo.md#voz-e-cadência).
9. **Continuidade.** Na retomada, compare o original anterior autorizado e sua tradução. Recupere termos, refrões e piadas com suas variações. Isole a lembrança. Preserve o alvo aberto ali e o referente conhecido na cena atual. Reúna as duas e confira em que verbo a narração volta ao presente. Confira [tempo e referência](docs/fluxo.md#leitura-independente) e [pistas e retomadas](docs/fluxo.md#pistas-e-retomadas).
10. **Finalização.** Compare as duas redações com a fonte. Desfaça perdas, inclusive uma elipse preenchida sem necessidade. Reabra o texto. Leia a cena sem os incisos. Numa sequência de gestos, confira quem percebe, quem reage e onde muda o sujeito. Se uma parte do corpo parece tomar uma decisão, [refaça a ligação entre as orações](docs/revisao.md#gesto-e-consequência). Reponha as pausas sem completar falas interrompidas. Em um apelo repetido, experimente repetir o verbo em vez de explicar o referente. Confira o destino atual sem fixar o da lembrança. Confira também nas frases intactas os materiais citados, a intensidade, o verbo sob condição e o alvo de cada retomada. Releia os pares de artigo e substantivo, inclusive após o cotejo. Confira no dicionário o gênero dos nomes incomuns e confronte a [concordância](docs/fluxo.md#voz-e-cadência) dos termos recorrentes com a última ocorrência autorizada da edição. Confira cabeçalho, nomes, diálogos, notas e imagens. Registre evidências, execute os verificadores disponíveis e justifique diferenças legítimas de divisão.

## Registrar e entregar

- Marque uma unidade como revisada pela edição de trabalho depois de conferir sua cobertura integral, concluir o cotejo com essa edição, conferir falantes, notas e imagens aplicáveis, reler o português e registrar a conferência da versão salva, sem bloqueios da obra. Indique separadamente o que foi cotejado com o original e o que segue pendente. Quando uma dúvida puder alterar o sentido ou a cobertura, mantenha a etapa correspondente aberta.
- Entregue um volume como revisado somente depois de conferir no acompanhamento todas as unidades do volume e verificar o conjunto salvo, incluindo sumário, imagens e extras. Se houver unidades em versão de trabalho, identifique o volume e essas unidades como versão de trabalho.
- Registre decisões reutilizáveis com o termo no original, a forma adotada, o contexto, a versão, a unidade da obra e uma referência verificável. Distinga erro da fonte intermediária confirmado pelo original, adaptação deliberada e interpretação incerta. Ao mudar uma decisão do glossário, localize as passagens afetadas e confira o impacto no contexto.
- Registre a cobertura da tradução, o cotejo com o original, o cotejo com a intermediária quando houver e a releitura em português como etapas distintas. Identifique a primeira passagem automatizada como versão de trabalho. Informe o trecho conferido quando o cotejo for parcial.
- Registre somente revisões realizadas, com data e escopo. Preserve o histórico ao registrar trabalho anterior. Siga a [revalidação por tipo de mudança](docs/fluxo.md#revalidar-uma-versão) antes de renovar uma conclusão.
- Salve o texto integral no formato da obra. Confira no cabeçalho o título, o link, a data de publicação e o crédito da fonte usada. Indique dados ausentes com precisão e preserve as marcações pertinentes no texto e no nome do arquivo.
- Execute o verificador da obra, quando houver, e confira os arquivos gerados. Use alertas automáticos para localizar problemas objetivos. A confirmação de sentido, voz, cobertura e falantes exige leitura. Na entrega, indique o arquivo salvo, as correções relevantes e as dúvidas ou limitações que permanecerem.
- Ao concluir alterações, faça commit e envie os commits ao GitHub pelo remoto `origin` de cada projeto afetado, seguindo o fluxo de branches do repositório. O envio faz parte da entrega e dispensa nova confirmação. Confira se o destino remoto contém os commits. Se o envio falhar, preserve os commits locais e informe a causa.

## Validação após alterações no repositório

Em toda alteração deste repositório, inclusive de instruções, modelos, documentação ou ferramentas, execute antes da entrega o [teste comparativo com Re:Zero](docs/regressao-rezero.md). Compare a base anterior à mudança e a versão candidata nos capítulos A02-C18 e A02-C47. Uma rodada cobre o conjunto de alterações entregue. Registre as revisões, as leituras cegas, os resultados por capítulo, os erros de sentido e as limitações. Mantenha a obra, as aprovações e os textos experimentais fora do commit. Se faltar uma fonte, a base ou uma leitura independente, informe a lacuna e deixe a comparação correspondente pendente.

## Referência de aplicação

O projeto de Re:Zero mostra como aplicar essas práticas com uma web novel em japonês, uma fonte intermediária em inglês e revisões em português brasileiro. As fontes, o manual de referência, as regras de diálogos e os marcadores de arquivo pertencem ao projeto da obra. [Repositório de Re:Zero](https://github.com/lfquerobin/rezero-webnovel)
