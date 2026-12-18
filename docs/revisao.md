# Fila de revisão e produtividade

Use depois da redação independente, apenas com evidências liberadas. Guarde os registros em ambiente privado, separados do manuscrito. A fila organiza achados de leitores e verificadores. Não descobre erros sozinha. Para um texto curto, faça a mesma conferência à mão.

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
