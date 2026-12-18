# Comparar uma cena no navegador

Use este protótipo opcional depois da [leitura independente](fluxo.md#leitura-independente). A página reúne as fontes disponíveis e a redação de trabalho. Quem abrir o HTML poderá ler **todo o recorte**, inclusive os blocos ocultos pelos filtros. Prepare um arquivo separado para cada autorização. Confira também nomes, decisões, sugestões e histórico. O programa verifica a ordem declarada e não consegue reconhecer uma revelação futura dentro de um texto.

## Experimente com uma cena fictícia

Salve o exemplo em `cena.json` em UTF-8, na raiz do guia.

```json
{
  "blocos": [
    {
      "ordem": 1,
      "personagem": "Lia",
      "original": "まだ？",
      "intermediaria": "Not yet?",
      "destino": "— Você ainda não terminou?",
      "decisao": "Manter a pergunta curta, sem explicitar a ação.",
      "historico": ["Primeira redação antes do cotejo."],
      "sugestao": "— Ainda não?"
    },
    {
      "ordem": 2,
      "personagem": "Nilo",
      "intermediaria": "Wait.",
      "destino": "— Espere.",
      "sugestao": "— Espera."
    }
  ]
}
```

```sh
python tools/comparar_cena.py cena.json painel.html --ate 2
```

Abra `painel.html` com JavaScript habilitado. A página funciona sem servidor e sem rede. Filtre por Lia, aceite a proposta e confira a redação anterior em **Destino inicial e histórico**. Selecione todas as personagens e filtre por **Sem original**. A fala de Nilo ainda exige cotejo com o original. Rejeite a proposta se o tratamento da cena pedir “Espere”. Use **Deixar pendente** para reabrir uma escolha. A busca abrange as duas fontes, o destino inicial e a sugestão.

**Exportar cópia JSON** baixa o recorte inteiro com `destino_inicial`, `destino`, `escolha` e a sequência de `eventos` da sessão. Só uma proposta aceita substitui o destino do respectivo bloco na cópia. Escolha um arquivo novo ao salvar. Recarregar descarta as escolhas. A exportação serve para conferência manual e tem campos adicionais que a entrada recusa. Releia a cena antes de integrar mudanças à obra. Nenhuma escolha aprova a unidade ou atualiza o registro.

## Preparar o recorte

- Use somente a chave `blocos` com uma lista não vazia. Cada bloco exige `ordem` inteira positiva, em sequência estritamente crescente, e os textos `personagem` e `destino`. Use “Narração” ou “Voz desconhecida” quando apropriado.
- São opcionais os textos `original`, `intermediaria`, `decisao`, `sugestao` e a lista de textos `historico`. Cada sugestão propõe a redação completa de um bloco. Omita campos indisponíveis. Textos em branco, chaves desconhecidas ou repetidas são inválidos. Sem as duas fontes, limite a revisão ao português.
- Informe sempre a última ordem liberada em `--ate`. Limite e ordens vão de 1 a 9007199254740991. Com `--ate 1`, o exemplo inteiro será recusado. Prepare antes um recorte contendo só o primeiro bloco.
- Escolha uma saída `.html` nova. Guarde entrada, página e cópias em local privado fora do repositório compartilhado. A ferramenta usa apenas a biblioteca padrão do Python e independe da CLI instalada.
