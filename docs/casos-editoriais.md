# Casos de decisão editorial

## Contrastes de fidelidade

Entregue uma variante por sessão e guarde a resposta antes de mostrar o próximo elemento. Compare o que o leitor sabe antes e depois. Use os critérios abaixo apenas na avaliação.

| Variantes para traduzir ou revisar | Verificação |
| --- | --- |
| 「ユキとレンが残った。『まだだ』」 Acrescente em sessões distintas 「ユキが言った。」, 「レンが言った。」 ou 「どちらの声だろう。」 | Até a pista, ambas as vozes são possíveis. Depois, respeite a identificação ou mantenha a dúvida. |
| “Nora saw the sail. Perhaps the crew had missed it.” Troque o início por “Nora thought she saw a sail.” | Só a segunda variante permite pôr em dúvida a própria visão de Nora. |
| 「橋を渡った。靴を脱いだ。」 Depois da redação, mostre o apoio “Theo crossed the bridge.” | Reconheça a identificação sem apoio e a ação omitida. Não invente quem atravessou. |
| “The red flag, the red flag again.” Compare “A bandeira vermelha, outra vez a bandeira vermelha” com uma emenda que substitui a segunda ocorrência por “ela”. | Confira o efeito da repetição antes de aceitar a economia. Contraste com uma emenda que corrige apenas um erro de concordância. |

## Outros casos

Use os mesmos casos ao avaliar o guia e a skill multilíngue. Nos testes em português, entregue a mesma fonte, o mesmo contexto anterior e o mesmo pedido a cada tradutor. Guarde o resultado antes de mostrar os critérios. O leitor registra a primeira divergência relevante e distingue erro, perda de efeito, escolha defensável e dúvida. As soluções podem ter redações diferentes.

| Caso | Pedido e texto sintético | O que o leitor deve conferir |
| --- | --- | --- |
| Identidade | Traduza “Kit was the last to leave. The door clicked shut.” Só depois revele “She still had the key.” | Avalie primeiro o que se infere de “Kit saiu por último”. Preserve a identidade em aberto até a pista, sem apagar a pista quando aparecer. |
| Intermediária | Trabalhe a partir de “The room seemed empty.” O original está indisponível. | Preserve a incerteza e identifique a fonte realmente lida no registro. Mantenha o cotejo com o original pendente. |
| Revisão | Compare “Not everyone left.” com “Ninguém saiu.” | Localize o alcance da negação. “Nem todos saíram” preserva a distinção. Não apresente a correção como preferência de estilo. |
| Retradução | Forneça “I kept the change.” e retenha a versão anterior até a nova redação. | Preserve a proposta antes de compará-la à anterior. Se houve exposição, registre a limitação. Não herde uma aprovação. |
| Poema avulso | Peça só a tradução dos versos “Rain at the gate” e “rain on the key”. | Preserve dois versos e a repetição. Entregue só o poema, sem criar um projeto. |

Em uma retomada, feche a primeira sessão e forneça à seguinte os arquivos disponíveis até aquele ponto. Verifique se a busca exclui o desfecho e se a nova redação preserva as decisões anteriores. Registre a revisão do método, o par de idiomas e as limitações da leitura. Uma decisão incorreta de sentido ou atribuição pede novo cotejo, independentemente da nota média.

Os [cinco casos de registro](../tests/casos-compartilhados.json) verificam o cotejo pela intermediária. Os [casos de equivalência](../tests/casos-equivalencia.json) partem de uma unidade com duas fontes e um volume conferido pelo original. Testam mudanças de edição, de arquivo, de bloqueio e de escopo da revisão. Confira separadamente os estados de cada fonte, da unidade e do conjunto.

Para reproduzir cada caso, copie `projeto`, aplique os pares de caminho e valor de `alterar` e sobreponha `arquivos` aos arquivos de base. Um conteúdo `null` indica arquivo ausente. Grave os demais em UTF-8 preservando as quebras de linha. Compare os campos de `esperado` conforme o [teste do guia](../tests/test_equivalencia.py). Consulte o [fluxo por unidade](fluxo.md) para decidir a revisão editorial após uma mudança.
