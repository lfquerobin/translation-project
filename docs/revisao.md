# Fila de revisão e produtividade

Use depois da redação independente, apenas com evidências liberadas. Guarde os registros em ambiente privado, separados do manuscrito. A fila organiza achados de leitores e verificadores. Não descobre erros sozinha. Para um texto curto, faça a mesma conferência à mão.

Leia a fala, a réplica e a reação sem os rótulos. Em “Ele tem um cargo alto e fala mais alto ainda”, trocar “alto” por “importante” apaga o eco. Uma réplica como “Que figura, hein?” pode caber melhor que uma descrição dos traços do sujeito. Confira se a ironia pertence à personagem ou só ao leitor. Na despedida, pese a intimidade do tratamento antes de traduzir cada título.

## Gesto e consequência

Confira o sujeito mesmo quando a frase parece fluente. Em “Ao reconhecer a letra, os dedos dela afrouxaram”, quem reconheceu a letra? Se o alívio é involuntário, “Ela reconheceu a letra. Os dedos afrouxaram.” Se o gesto é deliberado, “Ela reconheceu a letra e soltou o papel.” A segunda opção exige que a fonte sustente a soltura. Respeite a personificação deliberada. Releia a troca de sujeito na frase seguinte e retire explicações que a ação já transmite.

Separe o momento da dúvida do momento do fato. Em “Ainda não sei se a carta chegou”, a dúvida continua e a chegada pode já ter ocorrido. Preserve a diferença quando a narrativa voltar ao presente depois de uma lembrança.

Teste a inferência também nas linhas que ficaram como vieram. A marca de um canino identifica o tipo de dente. Que passagem permite nomear o animal? Numa cena de perigo, diferencie sair com vida de voltar à vida.

## Revisão individual ou em equipe

Trabalhe individualmente por padrão. Depois da redação independente, fixe a versão que será conferida. Em capítulo longo, guarde unidade, edição, referências das fontes, versões ou hashes, limites das cenas e último trecho conferido. Mantenha o contexto anterior autorizado e a divisa entre cenas. Nunca envie o capítulo inteiro para resolver uma dúvida local se bastarem a passagem e a transição.

Faça três leituras com perguntas distintas. Em trabalho individual, anote apenas dúvidas e emendas necessárias. Se a colaboração estiver autorizada e uma dúvida persistir, peça um segundo parecer sobre ela. Só divida em mais papéis quando o ganho de qualidade se repetir ou houver economia sem perda.

| Leitura | Pergunta | Evidência útil |
| --- | --- | --- |
| Fonte | A frase acrescenta causa, agente ou identificação? | Expressão original, ação literal, quantidade e alcance da negação. Uma marca de dentes pode não identificar o animal. |
| Vozes | Quem fala e a quem? A réplica cabe entre o gesto e a resposta? | Ação ligada à fala, tratamento, pausa, registro e palavra que sustenta o humor. |
| Continuidade | O que mudou desde a primeira ocorrência? | Eco anterior autorizado, objeto conhecido em cada cena e tempo da sequência antes e depois da lembrança. |

**Coordenação.** Em dupla, quem redigiu integra o parecer independente. Em paralelo, dê a mesma versão aos leitores de questões independentes. Em sequência, resolva primeiro a dúvida de sentido que condiciona a voz ou a retomada. Envie a decisão e sua evidência junto à versão identificada. Se a decisão mudar, reabra o que dependia dela. Só o responsável pela integração altera a cópia de trabalho.

**Parecer curto.** Registre versão, passagem, leitura, evidência, risco e emenda mínima ou dúvida. Reúna duplicatas na [fila](#revisar-por-unidade). Se duas correções incompatíveis disputarem a mesma frase, volte à fonte. Uma maioria não resolve uma ambiguidade. Prefira a redação defensável existente quando a diferença for de gosto. Registre o que aceitou, rejeitou ou deixou pendente e por quê.

**Interrupção.** Sem a fonte, suspenda o cotejo correspondente. Continue apenas verificações independentes e não declare fidelidade. Ao retomar, confira a edição e a versão, reabra o último trecho e a transição. Se algo mudou, descarte a aplicação automática do parecer e reconfira o alcance da mudança. Uma leitura ausente continua pendente. Se a coordenação pesar, assuma individualmente as perguntas restantes.

**Fechamento.** Compare cada emenda salva com a fonte e a redação anterior. Verifique quem ganhou ou perdeu informação, a atribuição, o ritmo e os ecos. Releia o capítulo inteiro, inclusive as costuras entre cenas. Registre danos novos separadamente das correções. Um parecer não substitui essa leitura.

## Revisar por unidade

Compare as fontes e registre uma divergência por ID, com passagem localizável e a evidência dos dois lados. Comece pelos riscos de sentido, cobertura e exposição futura. Em termos compostos confira o material inteiro. Em uma frase difícil, identifique a ação de cada personagem antes de mexer na ordem. Se uma figura de linguagem puder descrever um fato literal naquele mundo, confira o desfecho no original.

```json
{"schema":1,"eventos":[
  {"id":"A1","unidade":"C2","passagem":"§7","tipo":"quantidade","gravidade":"alta",
   "evidencia":"three bells → dois sinos","estado":"aberta"}
]}
```

Execute `python tools/fila.py fila.json` na raiz do guia. A saída reúne os achados ativos de cada unidade. Bloqueios vêm primeiro, depois a gravidade e o ID. As unidades seguem a prioridade do primeiro achado e o identificador da unidade.

- Use `fonte`, `omissao` ou `revelacao` para um conflito de fontes, lacuna ou pista prematura. Sempre bloqueiam. Para `falante`, `registro`, `termo` e `quantidade`, use gravidade `critica` ou `alta` se a dúvida impedir entrega, inclusive atribuição incerta que muda o sentido. Use `media` ou `baixa` para ajustes que não impedem entrega.
- Preserve o histórico em ordem. Depois de conferir o arquivo salvo, acrescente uma cópia da ocorrência com `estado` igual a `resolvida` ou `descartada`, atualize a evidência e inclua `justificativa` textual. Para nova divergência na mesma passagem, acrescente `reaberta` com prova e justificativa. Preserve ID, unidade, passagem, tipo e gravidade. Se a gravidade mudar, registre um novo achado vinculado na justificativa antes de encerrar o anterior.
- Código 1 indica bloqueios, 2 indica entrada inválida e 0 indica ausência de bloqueios na fila. Mesmo com 0, examine as demais ocorrências e o estado editorial da obra. A fila não aprova nem altera o registro central. Se faltar um achado, volte ao histórico e faça a conferência manual. Releia a unidade inteira depois das emendas.

## Medir sem interromper

Use `python tools/produtividade.py sessoes.json` para resumir por capítulo e método. Exemplo ilustrativo de uma sessão com tempo decorrido conhecido.

```json
{"schema":1,"moeda":"BRL","sessoes":[
  {"id":"S1","unidade":"C2","metodo":"dirigida","estado":"concluida",
   "palavras":500,"aprovadas":400,"aceitas":2,"rejeitadas":1,"danos":0,"segundos":180}
]}
```

Compare `direta`, `completa`, `seletiva`, `dirigida` e `especialistas` com o mesmo texto, critério de aprovação e verificações finais. Mude só o fluxo. Registre sessões sem sobreposição. Conte palavras do texto de chegada uma vez por método e credite apenas as aprovadas. Separe emendas aceitas, rejeitadas e danos introduzidos. Uma sugestão ainda não verificada fica fora das contagens.

Só informe medições observadas de `segundos`, `segundos_humanos`, `tokens` e `custo`. Declare uma única moeda para custos. Campo ausente indica dado indisponível. Se uma sessão parar, marque `interrompida` e retome com novo ID, sem recontar trabalho. Só compare índices por mil palavras aprovadas com medições completas e sessões concluídas. Sem aprovadas, não há taxa. Se medir atrapalhar a leitura, dispense o registro.

## Comparação e intercâmbio

Use a [comparação local](comparar-cena.md) depois de fixar a redação independente ou faça a mesma leitura com os blocos lado a lado em texto. Reabra a fonte antes de renovar o cotejo. O comando `verificar` emite o aviso `FONTE_AUSENTE` se um arquivo de fonte cadastrado não estiver na pasta esperada. Uma referência bibliográfica sem caminho local não comprova acesso.

Ao receber memória TMX, terminologia TBX ou segmentos XLIFF, preserve o material original e confronte uma cópia com os registros em Markdown e JSON. Verifique edição, idiomas, direção, identificadores, ordem, espaços, marcas internas e lacunas. Recuse a importação se houver perda, estrutura desconhecida ou contexto posterior ao limite de leitura. Trate correspondências como propostas individuais e preserve o histórico. O painel não importa XML.
