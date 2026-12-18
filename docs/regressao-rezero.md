# Teste comparativo com Re:Zero

Execute uma rodada por conjunto de alterações antes da entrega. Registre a revisão de partida e a candidata, a revisão da obra, a data, o modelo quando conhecido e o alcance real. Em mudanças exclusivamente administrativas, registre também se o método e as ferramentas ficaram idênticos. Diferenças entre duas execuções do mesmo método ajudam a estimar a variação da redação.

## Preparar as duas condições

1. Congele o estado anterior à primeira mudança e o estado candidato em pastas separadas. Para revisões Git salvas, use `git archive` e extraia em diretórios novos. Inclua os guias, modelos e código correspondentes. Para uma candidata sem commit, preserve também as modificações locais relevantes e registre seus hashes. Não troque a revisão do repositório de trabalho.
2. Use os corpos integrais dos capítulos 18 e 47 do arco 2 da web novel. Confira os limites e os hashes das capturas do japonês e do inglês de cada edição. Os arquivos locais `18j`, `18e`, `47j` e `47e` em `.traducao/` da obra têm um bloco por linha. Verifique também a nota no HTML inglês do 47 e o manual da WCT conforme as instruções da obra. Use as mesmas fontes em todas as condições. Se precisar substituir uma captura, repita a rodada inteira com ela.
3. Separe os contextos dos tradutores. Cada um recebe uma condição, o mesmo pedido e as convenções da obra. Leia primeiro o 18 e depois o 47. Na raiz da obra, execute `python -B -X utf8 tools/contexto.py preparar A02-C18 --central CAMINHO` apontando para a biblioteca correspondente. Repita para A02-C47. Use só contexto anterior ao alvo. Adie o acesso ao português vigente do alvo, às outras respostas, às pendências do capítulo e aos pareceres até congelar a redação.
4. Peça a retradução em português brasileiro do japonês, com o inglês como apoio. Em cada pasta de condição, salve `18.md` e `47.md` com apenas o corpo, uma linha por bloco japonês, incluindo os separadores. Preserve rótulos de fala. Guarde a nota inglesa traduzida do 47 e a ficha fora do corpo. Essa divisão comum serve à comparação. Na obra, siga a divisão literária apropriada.
5. Confira a estrutura de cada versão com as ferramentas da obra em uma cópia ou em memória. Inspecione falantes, divisões, notas e avisos. Execute também as suítes técnicas afetadas. Verifique a integridade do acervo antes e depois. Mantenha os textos, a chave e os pareceres em pasta privada fora dos repositórios e de qualquer pacote.

## Preparar a leitura cega

Exemplo na raiz da biblioteca, com a obra em `../traducoes/rezero-webnovel` e as redações em uma pasta privada de avaliação. Escolha uma pasta de saída nova. O parâmetro opcional `--acervo` acrescenta o português salvo como referência independente. O acervo pode ter outra divisão de parágrafos.

```powershell
python -B -X utf8 tools/regressao_rezero.py preparar --fontes "../traducoes/rezero-webnovel/.traducao" --versao antes "../temporario/rodada/antes" --versao depois "../temporario/rodada/depois" --acervo "../traducoes/rezero-webnovel" --saida "../temporario/rodada/leituras"
```

Para ampliar a amostra sem substituir o 18 e o 47, acrescente `--extra 22 --extra 23 --extra 27 --extra 29` ao comando de preparação. Para cada número NN do arco 2, forneça NNj e NNe nas fontes e NN.md em cada versão. Escolha a amostra antes da redação, siga a ordem narrativa e consulte apenas o contexto anterior a cada alvo. A apuração lê a seleção do controle. Sem opções adicionais, o formato anterior permanece válido. Compare também o par permanente separadamente quando a rodada anterior tiver apenas dois capítulos.

O utilitário verifica blocos e posições dos separadores, normaliza espaços nas extremidades e retira linhas vazias. Sorteia letras por capítulo e registra hashes SHA-256 das cópias de leitura em `controle.json`. Se a edição mudar de estrutura, investigue a divergência antes de adaptar o teste. Nunca preencha lacunas com linhas fictícias.

Entregue a cada leitor somente as fontes e as versões por letra de sua subpasta. Oculte a chave, as fichas e os demais pareceres. Use dois leitores independentes por capítulo, um em ordem alfabética e o outro em ordem inversa. Leiam todos os textos. O japonês tem precedência sobre a intermediária. Aceitem empates. Descrevam diferenças de sentido separadamente de preferências de estilo.

| Critério, na ordem do arquivo | Peso |
| --- | ---: |
| Fidelidade ao japonês | 25% |
| Naturalidade em português brasileiro | 15% |
| Vozes e atribuições | 15% |
| Impacto e humor | 10% |
| Terminologia e continuidade interna | 10% |
| Fluidez e ritmo | 10% |
| Nuances, implícitos e ambiguidades | 15% |

Cada leitor dá notas de 0 a 10 com uma casa decimal. A nota 9 indica ajustes pontuais, 8 indica problemas localizados e 7 pede revisão recorrente. Guarde na pasta de cada capítulo `juri1.json` e `juri2.json` com uma lista de sete notas por letra, como em `{"A":[9,8.5,9,8,9,9,8.5],"B":[9,9,8,9,9,9,8]}`. Exija também `juri1.md` e `juri2.md` com evidências localizadas por bloco, limitações e divergências relevantes. Preserve os arquivos de cada leitor antes de compartilhar resultados.

Nas novas rodadas, `j.txt` contém o japonês e `en.txt` contém a intermediária inglesa. A letra `E` identifica uma tradução quando há cinco ou mais versões. Confira os hashes das cópias antes da leitura. O apurador também aceita a identificação antiga `e.txt` se os hashes estiverem íntegros.

## Apurar e interpretar

```powershell
python -B -X utf8 tools/regressao_rezero.py apurar "../temporario/rodada/leituras"
```

A apuração confere a integridade das cópias e as notas, calcula a média ponderada por leitura e dá o mesmo peso a cada leitor e capítulo. Depois da leitura, confronte a resposta de cada método com o japonês nos pontos críticos abaixo.

- No 18, confira a autocorreção ao acordar, a pergunta sobre a hora, o inseto na biblioteca, a piada da coleta indireta, a inversão sobre a mentira e a percepção do tremor.
- No 47, confira quando o ponto de vista é identificado, a condição que salva as gêmeas, a reação à quebra do chifre, a mistura de provérbios e a repetição de alcançar no desfecho.

Informe os resultados por capítulo e critério, a diferença em relação à base, os desacordos dos leitores e os erros materiais, mesmo com média maior. Compare a direção das diferenças nas duas leituras. Identifique avaliações por IA e limites da amostra. Uma rodada não demonstra causalidade nem aprova uma versão. Preserve o cadastro e as traduções da obra.
