# Registro estruturado e verificador

Use esta estrutura como referência ao automatizar um projeto. O [modelo inicial](../modelos/projeto/) usa Markdown. O [verificador de Re:Zero](https://github.com/lfquerobin/rezero-webnovel/tree/main/tools) é um exemplo que aplica as convenções daquela obra.

Execute os exemplos de PowerShell na raiz de `translation-project-portuguese` com os [pré-requisitos do guia](../README.md#ferramentas-locais). Substitua os caminhos de exemplo. Use uma cópia para testar escritas. Em obras com adaptador, siga o procedimento local, como o [guia de Re:Zero](https://github.com/lfquerobin/rezero-webnovel/blob/main/docs/ferramentas.md#integração-central).

## Registro da obra

Re:Zero mantém esquema e verificador próprios. O [adaptador da obra](https://github.com/lfquerobin/rezero-webnovel/blob/main/README.md#integração-central) projeta as evidências em memória. Consulte o [roteiro editorial](fluxo.md) para relacionar passagens e estados.

### Contrato de projeto v2

Para um novo projeto estruturado, o [esquema central v2](../schemas/projeto-v2.schema.json) aceita este `projeto.json` mínimo.

```json
{"schema": 2, "idioma_destino": "pt-BR", "unidades": []}
```

O esquema permite campos locais inclusive em objetos aninhados. As convenções são opcionais. Em `cabecalhos`, use nomes ou objetos com `nome` e `tipo` opcional (`texto`, `data` ou `link`). Se configurar `falas`, informe `abertura` e `fechamento`. A migração pode preservar `revisoes_legadas`. Um volume pode indicar só o `inventario` para o painel. A validação de entrega com EPUB exige também o caminho `epub`.

Use JSON Schema Draft 2020-12 com verificação de formatos para conferir datas. Para testar o contrato, instale o extra `validacao` e rode `python -B -X utf8 -m unittest discover -s tests -p test_contrato_v2.py -v`. Sem `jsonschema`, a suíte pula esses testes. Use o [verificador](#verificador) para conferir referências, arquivos e vigência das evidências. A avaliação editorial exige leitura.

### Exemplo legado v1

Em obras que ainda usam o esquema v1, o cadastro inicial pode ter esta forma.

```json
{
  "schema": 1,
  "obra": null,
  "versao": null,
  "idioma_destino": "pt-BR",
  "unidades": [],
  "ocorrencias": [],
  "variantes_terminologicas": []
}
```

Ao cadastrar uma unidade, use um ID que continue valendo se o arquivo for renomeado. Use um caminho relativo à raiz do repositório. Registre original e intermediária em campos próprios, com idioma, referência, data de publicação e crédito quando aplicáveis. Use `null` para o que estiver ausente ou pendente. Atribua datas de revisão somente conforme o trabalho realizado.

```json
{
  "id": "V01-C01",
  "arquivo": "Volume 01/001. Capítulo 1.md",
  "fontes": {
    "original": null,
    "intermediaria": null
  },
  "cobertura": {"estado": "pendente", "escopo": null},
  "revisoes": {
    "fidelidade_original": {"estado": "pendente", "data": null, "escopo": null},
    "fidelidade_intermediaria": {"estado": "pendente", "data": null, "escopo": null},
    "naturalidade": {"estado": "pendente", "data": null, "escopo": null},
    "falantes": {"estado": "pendente", "data": null, "escopo": null},
    "formato": {"estado": "pendente", "data": null, "escopo": null}
  }
}
```

Use `cobertura` para registrar se a unidade tem tradução integral ou parcial e se o texto está em versão de trabalho. Nos campos de revisão, indique o trecho conferido de cada fonte ou por que a etapa continua aberta. Indique que o cotejo com a intermediária é inaplicável quando a tradução partir diretamente do original. Distinga etapas pendentes, concluídas, históricas e com questões em investigação. Uma ocorrência deve ter ID próprio, ID da unidade, trecho exato, tipo, motivo e fonte. Para atribuição pendente, registre também original quando disponível, candidatos, estado e próximo passo. Ao resolver, preserve a conclusão e sua evidência.

### Revisões e vigência no schema central v2

- A unidade mantém um ID ao ser renomeada. Registre `ordem`, `tipo`, `fontes`, `edicao_trabalho` como o papel `original` ou `intermediaria`, e o histórico em ordem de inclusão. Campos desconhecidos permanecem `null` ou ausentes. Use a referência da edição de trabalho também nas evidências de naturalidade, falantes e formato para detectar mudanças nessa edição.
- Um evento de revisão tem `id`, `etapa` e `estado`. Revisões concluídas exigem `data`, `escopo: "integral"`, `hash_texto` e `evidencias`. Revisões parciais também exigem data, hash e evidências. Em `escopo`, use uma lista não vazia de intervalos descritos em texto. Registre o responsável quando conhecido. A revisão de formato usa `arquivo_conferido`. Use `motivo` ao registrar uma etapa inaplicável.
- O objeto `fonte` da revisão informa `papel`, `referencia`, `edicao` e o SHA-256 dos bytes da fonte local ou captura, quando existente. Sem captura, o estado deriva do registro editorial e da referência declarada. Uma URL não comprova a permanência do conteúdo remoto. O cálculo de status é local.
- `cobertura` integral e inspeções `imagens` ou `notas` concluídas usam `hash_texto`. Registre `motivo` e `hash_texto` ao dispensar falantes, imagens ou notas. Uma unidade revisada exige cotejo integral com a edição de trabalho, releitura, formato, falantes quando aplicável e ausência de dúvida bloqueante. O cotejo original continua visível mesmo quando a edição de trabalho é outra.
- Se a obra usar volumes, registre cada ID em `volumes` e associe as unidades. Liste os arquivos de conjunto, como sumário e inventário, em `arquivos_conjunto`. Após conferir o conjunto, registre a data, as evidências e o `hash_conjunto` exibido pelo status no objeto `conjunto`, sob a chave `hash`.

Para obter `hash_texto`, use `status --json`. O cálculo do SHA-256 substitui apenas CRLF por LF e conserva todos os demais bytes. A comparação aceita também o hash anterior em CRLF ou o dos bytes exatos. Arquivos binários continuam sujeitos à comparação byte a byte. Mudanças de texto invalidam conservadoramente as revisões associadas. Renomear preserva os hashes de texto e exige reconferir o formato. O estado deriva da evidência mais recente de cada etapa. A restauração dos mesmos bytes pode restabelecer a vigência enquanto não houver uma invalidação explícita registrada.

```powershell
python -B -m src.translation_project status --projeto "../traducoes/obra" --json
python -B -m src.translation_project invalidar --projeto "../traducoes/obra" --dry-run
python -B -m src.translation_project invalidar --projeto "../traducoes/obra" --aplicar --saida projeto-reavaliado.json
```

A cópia produzida por `invalidar` acrescenta eventos de invalidação e mantém as evidências anteriores. A obra decide quando adotar a cópia como registro. A saída exige um nome novo dentro do projeto. A mesma regra vale para `migrar`.

### Arquivos e retomadas que sustentam uma revisão

Ao concluir ou conferir parcialmente uma etapa, registre os arquivos consultados que podem mudar o resultado. O campo opcional `dependencias` cabe no evento de `historico` e em `cobertura`, `imagens` e `notas`. Use um objeto como `{"vozes.json": "<sha256>", "glossario.json": "<sha256>"}`, substituindo cada marcador pelo SHA-256 hexadecimal minúsculo do arquivo relativo à obra. Use as mesmas regras de quebra de linha das fontes. Vincule também imagens, notas externas ou o próprio registro de segmentos quando necessários. Um arquivo ausente ou alterado reabre cada conferência vinculada. Uma ficha alterada pode reabrir outras conferências que usaram o mesmo arquivo. Registros sem o vínculo exigem levantamento manual.

Quando a memória configurada existe, `retomada.origem` liga o segmento à passagem anterior pelo ID. Retomadas marcadas como históricas documentam o passado e não criam uma dependência de revisão vigente. Confira `hash_texto` da origem e, se houver, `hash_observado`. Uma origem sem comprovação, de outra edição ou em unidade anterior com revisão pendente ou desatualizada reabre em cadeia as conferências de fidelidade, naturalidade e falantes, inclusive na consulta por unidade. Formato, inspeções e cobertura conservam seus próprios critérios. A ausência de uma memória opcional ou a remoção do vínculo impede essa inferência. Para preservar a relação verificada, inclua o arquivo de segmentos em `dependencias`. Não atualize hashes de eventos antigos. Releia a passagem e registre nova evidência.

### Contrato para adaptadores de obra

Converta os dados locais em memória para o schema central v2 e chame `calcular_status(dados, raiz)` com a raiz da obra como `Path`. Pela CLI, use `status --json` sobre uma cópia v2 com os arquivos correspondentes. O resultado usa `schema: 1` e identifica cada unidade por `id`. Leia `estado` para a aprovação pela edição de trabalho e `revisoes.fidelidade_original.estado` para o alcance no original. Um comando de status bem-sucedido indica que a consulta foi possível.

Exemplo mínimo de unidade para o arquivo com os três bytes ASCII `abc`, sem quebra final. A ausência de falas foi conferida nessa versão. A dispensa antiga de notas continua legível e exige nova inspeção.

```json
{
  "id": "C1", "ordem": 1, "arquivo": "Texto.md",
  "fontes": {}, "cobertura": {"estado": "pendente"},
  "historico": [{
    "id": "F1", "etapa": "falantes", "estado": "inaplicavel",
    "motivo": "Sem falas.",
    "hash_texto": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
  }],
  "notas": {"estado": "inaplicavel", "motivo": "Sem notas."}
}
```

| Evidência | O que exige reavaliação |
| --- | --- |
| Cobertura integral, inspeções concluídas e dispensas de falantes, imagens ou notas | Texto ausente, bytes diferentes ou falta de comprovação por hash. |
| Revisões concluídas ou parciais | Texto alterado ou ausente. Em formato, também mudança de caminho. |
| Cotejo com cada fonte | Mudança de referência, edição ou hash da respectiva fonte, inclusive captura local ausente. |
| Naturalidade, formato e falantes revisados | Mudança de papel ou identidade da edição de trabalho ou falta da referência na evidência. |
| Dispensa de cotejo intermediário | Cadastro da intermediária. Enquanto ausente, a dispensa motivada independe dos bytes da tradução. |
| Volume | Unidade sem aprovação ou conjunto pendente, alterado ou com arquivo ausente. |

Leia `revisoes.falantes` pelos campos `estado`, `evento` e `motivo`. Para `inspecoes.imagens`, `inspecoes.notas` e `cobertura`, o estado é uma string. Quando desatualizadas, essas etapas trazem a causa em `motivos_desatualizacao` na unidade, pela mesma chave. A dispensa sem hash ou com `null` deriva `desatualizada`. Um hash malformado é erro de registro. O motivo editorial original continua no registro.

Preserve datas, escopos e justificativas antigos. Nunca preencha um hash histórico com o valor da consulta atual. Se o alcance de uma revisão antiga for incerto, conserve-a como histórica e mantenha os cotejos sem comprovação em aberto. Depois de conferir a nova versão, acrescente um evento com ID novo para falantes. Para imagens e notas, guarde o registro anterior no histórico da obra e atualize a inspeção correspondente. Use o hash dos bytes efetivamente conferidos. Se agora houver falas, imagens ou notas, faça a revisão aplicável.

`invalidar` acrescenta eventos somente para etapas de `historico`. Cobertura e inspeções têm estado derivado diretamente de seus próprios registros. Confira também `status --json`, mesmo que o mapeamento de invalidações esteja vazio. Após a atualização, confira as colunas de imagens e notas em `ACOMPANHAMENTO.md` e os totais no painel opcional. Regenere as vistas com `sincronizar --aplicar` após avaliar as diferenças.

## Vistas e migração

A migração automática atende ao cadastro central v1. A transcrição de Markdown exige conferência editorial. Para revalidar o texto, siga o [fluxo por mudança](fluxo.md#revalidar-uma-versão).

1. Migre as unidades já existentes e as dúvidas abertas do Markdown para o registro, preservando caminhos, fontes, datas e decisões.
2. Gere `ACOMPANHAMENTO.md` e `PENDÊNCIAS.md` a partir do registro. Identifique nos dois arquivos a origem dos dados e o comando de geração. Gerar sempre os mesmos arquivos facilita a comparação no Git.
3. Compare as vistas com as informações anteriores antes de adotar a automação como fluxo padrão. Daí em diante, edite o registro quando houver mudanças e regenere as vistas.

Para migrar o registro central v1, examine o mapeamento em modo de leitura. A opção explícita `--aplicar` grava uma cópia nova. A migração preserva campos locais e o objeto anterior em `revisoes_legadas`. Ela conserva o cotejo de escopo único sem atribuí-lo ao original ou à intermediária. Revise os tipos, as edições e as evidências antes de adotar a cópia.

```powershell
python -B -m src.translation_project migrar --projeto "../traducoes/obra" --dry-run
python -B -m src.translation_project migrar --projeto "../traducoes/obra" --aplicar --saida projeto-v2.json
```

## Verificador

Se criar `tools/verificar_projeto.py`, siga as convenções documentadas pela obra. Uma implementação pode verificar:

- Existência dos caminhos, IDs únicos e registros sem arquivos associados. Mantenha os arquivos de texto dentro da pasta da obra.
- Campos do cabeçalho, correspondência entre título e nome de arquivo, fontes cadastradas e datas válidas.
- Separadores, delimitadores de fala, rótulos repetidos e outros problemas objetivos previstos pelo formato. Dê contexto às marcações ambíguas para revisão humana.
- Correspondência entre as ocorrências de falante anônimo e o registro, incluindo repetições idênticas na mesma unidade. A identidade ocultada pela narrativa e a dúvida editorial têm tratamentos distintos.
- Variantes do glossário explicitamente cadastradas como alertas, com indicação de arquivo e trecho. A decisão de substituição depende do contexto.
- Para volumes ilustrados, destinos dos links do sumário e referências a imagens. Quando houver um inventário da edição, compare também a cobertura e a sequência registradas.
- Correspondência entre o registro e as vistas geradas.

Mantenha a conferência comum em modo de leitura. Separe a opção de regenerar vistas e limite as escritas aos arquivos gerados. Documente os comandos e a distinção entre erro, aviso e pendência editorial. Se o projeto não usar determinado cabeçalho, marcador ou separador, adapte a validação à convenção local.

### Verificação geral e vistas locais

```powershell
traducao verificar --projeto "../traducoes/obra" --unidade V01-C01 --estrito --json
traducao sincronizar --projeto "../traducoes/obra" --dry-run
traducao sincronizar --projeto "../traducoes/obra" --conferir
traducao sincronizar --projeto "../traducoes/obra" --aplicar
traducao validar-entrega --projeto "../traducoes/obra" --volume V01
```

`verificar` confere a estrutura da obra e os vínculos do registro central. Configure `convencoes.cabecalhos` com os nomes de campos exigidos. Um campo pode ser um texto ou um objeto com `nome` e `tipo` (`texto`, `data` ou `link`). Declare `pastas_texto` para localizar arquivos Markdown órfãos. A comparação de ocorrências de fala é opcional e usa `convencoes.falas` com os delimitadores `abertura` e `fechamento`, `rotulos` conhecidos e `rotulo_anonimo` quando usado. O registro associa uma ocorrência por repetição e guarda a identificação incerta separada do anonimato intencional.

`sincronizar` gera vistas locais de `projeto.json`. A conferência sinaliza divergências sem gravar. O comando de escrita preserva arquivos manuais e interrompe a geração se encontrar anotações ainda não migradas. Após migrá-las, arquive a vista manual para liberar seu nome à vista gerada. Defina `convencoes.vistas: true` ou use `verificar --conferir-vistas` para incluir as vistas na validação geral.

Defina `convencoes.painel: true` para incluir `PAINEL.md` nas vistas e na conferência. Abra o arquivo em qualquer leitor Markdown, inclusive no Obsidian. O painel mostra unidades por volume, cobertura, etapas concluídas sobre etapas aplicáveis, inspeções de imagem, revisões desatualizadas e pendências bloqueantes. Se um volume declarar `inventario`, o painel conta cada ocorrência de imagem pelos estados registrados. Quando faltar inventário, ele informa a indisponibilidade da contagem de imagens. A aprovação pela edição de trabalho e a conferência do conjunto aparecem separadamente.

`validar-entrega` usa a revisão registrada de todas as unidades e os arquivos de conjunto do volume. A partir de 1.1.1, aplica a cada unidade do volume a mesma conferência de evidências de [`contexto conferir`](contexto.md#depois-de-congelar-a-redação). O diagnóstico `EVIDENCIA_INSUFICIENTE` bloqueia a entrega sem alterar o status histórico. Se o volume declarar `epub` e `inventario` com caminhos dentro da obra, o comando também confere a estrutura do EPUB e do Markdown. A edição original pendente aparece no status mesmo quando a entrega pela edição de trabalho estiver apta.

O resultado é 0 se o modo escolhido passar, 1 se houver divergência ou pendência bloqueante para aquele modo e 2 para uso ou dados inválidos. Em modo estrito, avisos e pendências também falham. `--json` retorna um objeto versionado com códigos de diagnóstico.

### Painel por arco e comparação editorial

Com o painel habilitado, o campo opcional `arco` em cada unidade acrescenta seções na ordem de leitura. O denominador inclui apenas o cadastro. O mesmo capítulo pode participar de um arco e de um volume. Os dois agrupamentos são independentes. O painel omite hipóteses, excertos e nomes de personagens. Em adaptadores que mantêm vistas próprias, chame `vistas.painel(dados, status, raiz)` e use `inspecionar_vistas` e `aplicar_vistas` só para o painel. A aprovação específica deve vir de `aprovada_obra` no status do adaptador.

A função `fontes.consultar(baixar, url, classes, anterior)` recebe a leitura fornecida pela obra. Use apenas referências cadastradas e mantenha o acesso online em comando explícito. `fontes.medir` produz hashes de blocos em UTF-8. O comparador sinaliza cortes de sufixo ou perdas superiores a 20% dos blocos como suspeitos. Uma página bem formada ainda pode omitir trechos. Verifique os limites e as notas antes de adotar uma base. Nunca atualize uma aprovação a partir da comparação.

Combine `memoria.avisos_indice`, `editorial.ocorrencias_glossario` e as evidências locais com `qualidade.relatorio(itens, anterior)`. Use uma chave por ocorrência, sem data de execução, e os campos `unidade`, `tipo`, `gravidade`, `evidencia` e `acao`. A função `qualidade.markdown` apresenta o mesmo conjunto. Compare relatórios com o mesmo escopo. Uma ausência pode refletir mudança no filtro ou no cadastro.

### Entrega independente

Em cada raiz confira `git status -sb`, `git remote -v`, `git diff`, `git diff --cached` e `git log --oneline origin/main..HEAD`. Revise também os commits anteriores que acompanham o envio. Adicione caminhos explícitos, confira `git diff --cached --check` e faça um commit por projeto. Na branch principal use `git push origin main` e compare `git rev-parse HEAD` com `git ls-remote origin refs/heads/main`. Confira o estado final nas duas raízes. Preserve o histórico em caso de divergência. Não há hook de envio.

### Glossário e vozes opcionais

Para adotar registros estruturados, configure os caminhos relativos em `convencoes.glossario` e `convencoes.vozes`. Os contratos são [glossário v1](../schemas/glossario-v1.schema.json) e [vozes v1](../schemas/vozes-v1.schema.json). Migre decisões, referências e notas antes de gerar as vistas Markdown correspondentes. Em um projeto que use apenas Markdown, mantenha os arquivos editoriais editáveis normalmente.

```powershell
traducao glossario verificar --projeto "../traducoes/obra" --estrito
traducao glossario afetadas --projeto "../traducoes/obra" --termo TERMO-001
traducao glossario afetadas --projeto "../traducoes/obra" --termo TERMO-001 --volume V01 --incluir-citacoes
traducao vozes verificar --projeto "../traducoes/obra"
```

Cadastre formas inteiras em `variantes_alerta`. Uma forma pode ser texto ou um objeto com `forma` e `flexoes` explicitamente registradas. A busca normaliza Unicode em NFC sem retirar acentos. Use `sensivel_caixa` para exigir a caixa registrada. `contexto_busca` e `excluir_contexto` limitam a busca na mesma linha. `edicao` e `escopo.inicio`/`fim` delimitam a aplicação narrativa. Citações entre aspas e código são ignorados por padrão. Os alertas localizam candidatas para revisão humana. A busca de afetadas também considera a forma adotada, variantes aceitas e formas anteriores do histórico.

O campo opcional `politicas` de uma ficha ativa detalha as formas na conferência pós-redação. Cada regra herda os filtros da ficha e pode restringi-los com `edicao`, `escopo`, `contexto_busca` e `excluir_contexto`. Exemplo de fragmento de ficha.

```json
{
  "politicas": [
    {"politica": "obrigatoria", "forma": "guardião", "flexoes": ["guardiã"], "contexto_busca": ["posto"]},
    {"politica": "obrigatoria", "forma": "norte", "contexto_busca": ["posto"]},
    {"politica": "contextual", "forma": "Gui", "contexto_busca": ["irmã"], "substitui": "guardião", "justificativa": "Apelido entre irmãos"},
    {"politica": "proibida", "forma": "Rosa", "escopo": {"fim": 7}, "excluir_contexto": ["flor"]}
  ]
}
```

- Cada `obrigatoria` exige a forma ou uma de suas `flexoes` na linha com uma das pistas explícitas. A `protegida` exige grafia e caixa exatas, sem flexões. Ambas exigem pistas. Quando falta a forma, `ausente` vale `true`, `forma` indica o que se esperava e a coluna aponta para a pista.
- A `contextual` exige pista e `justificativa`. Gera alerta fora da cena indicada pelas pistas. Dentro dela, se aparecer, pode dispensar somente a obrigatória indicada por `substitui`. Em “A irmã chamou Gui no posto”, ainda falta “norte”.
- A `preferencial` integra as sugestões `preferenciais` dos alertas comuns. A `alternativa` também é aceita. Ambas afastam o alerta comum da mesma ocorrência dentro do escopo.
- A `proibida` sinaliza uso indevido e a `provisoria` pede reavaliação. A `historica` serve ao rastreio de mudanças. A busca de afetadas inclui todas as grafias da ficha, mesmo fora dos filtros individuais das políticas, respeitando os filtros da ficha.

Use pistas independentes da forma esperada. Confira manualmente cenas sem pista textual, falantes, homônimos e regras conflitantes. Para reverter, retire `politicas` e mantenha as listas anteriores de variantes.

Faça a consulta depois da redação independente. Use `--unidade` ou `--volume` para limitar os arquivos. Na mudança de uma decisão, repita a busca com `--incluir-citacoes` para investigar exceções sem editar a regra. A detecção cobre pares de aspas na mesma linha, inclusive 「 」 e 『 』. Confira à parte citações aninhadas ou divididas entre linhas. Para escritas sem espaços, `--sem-espacos` busca trechos literais também nos critérios de contexto. Confira os resultados parciais dentro de outras palavras.

Compare a contagem de `selecionadas` com os IDs de `examinadas`. Só são abertas unidades com formas de busca aplicáveis. Uma seleção vazia ou um arquivo aplicável ausente encerra a consulta com código 2. Os `diagnosticos` continuam disponíveis e cada item de `ocorrencias` traz o termo, a forma encontrada, a unidade, a linha e a coluna. Ambas as posições começam em 1 no texto normalizado em NFC.

Vozes usam IDs próprios, inclusive para personagens com o mesmo nome. Uma hipótese pode ficar sem referência. Um exemplo confirmado exige edição, unidade, referência e os trechos original e traduzido. Associe as ocorrências confirmadas ao ID da voz quando útil. Preserve no registro candidatos e contexto e mantenha o tratamento independente do anonimato narrativo.

### Memória local de tradução

Defina `convencoes.memoria.segmentos` como caminho relativo para um registro conforme o [schema de segmentos v1](../schemas/segmentos-v1.schema.json). Cada trecho vincula unidade, tradução salva, referência e, se conferido, o SHA-256 do arquivo da unidade. Registre os campos de contexto conforme o que o leitor já sabe. Use `visivel_apos` para adiar resultados que dependem de uma revelação posterior.

```powershell
traducao memoria atualizar --projeto "../traducoes/obra" --dry-run
traducao memoria atualizar --projeto "../traducoes/obra" --aplicar
traducao memoria buscar "uma expressão" --projeto "../traducoes/obra" --obra "Nome da obra" --versao "E1" --ate V01-C01
```

Por padrão, a busca retorna trechos vigentes e revisados até a unidade indicada, inclusive. `--incluir-trabalho` inclui trechos em trabalho. `--incluir-futuro` amplia o limite dentro da mesma versão e deve ser usado apenas quando a tarefa exigir esse contexto. O resultado indica a situação do cotejo original separadamente. A busca lexical usa FTS5 quando disponível, com alternativa local por substrings. `--sem-fts` força a alternativa e `atualizar --aplicar --reconstruir` reconstrói o índice.

Mantenha `.traducao/` fora do Git. O banco é derivado e contém excertos da obra. Use `convencoes.memoria.excluir_unidades` ou `indexar: false` nos segmentos para omitir material. A consulta já respeita a exclusão, e a próxima atualização retira as linhas correspondentes do índice.

Teste com exemplos artificiais de arquivos válidos, registros incompletos, caminhos divergentes, falas repetidas e vistas desatualizadas. Verifique também que a regeneração preserva os textos e que um registro vazio é tratado como um projeto em preparação. A leitura das fontes e a revisão em português continuam a cargo da revisão editorial.


#### Memória por momento narrativo

Para ativar a classificação narrativa, declare `obra` e `versao` na raiz de segmentos v1, iguais aos do cadastro. Os registros v1 simples continuam com a política anterior. Um adaptador pode chamar `configurar_memoria(parser, integrado=True)` e `executar_memoria(args, dados, raiz)` de `translation_project.__main__` com a projeção v2 em memória. A raiz é a da obra, inclusive para o SQLite.

1. Cadastre a unidade com ordem de leitura, edição e fontes. Dê ao segmento um ID permanente, excerto mínimo, referência, cena e `visivel_apos`. O limite é o **fim** da unidade. Durante uma cena, consulte até a última unidade terminada. Adie a liberação se o contexto exigir mais informação. Use IDs opacos e apenas rótulos, referências e comentários seguros nesse limite.
2. Em `continuidade`, dê um ID à observação. Registre o ID do acontecimento, ciclo, ordem interna no ciclo e ponto de vista. Em `conhecimento`, liste trios de personagem, ciclo de recuperação e unidade de liberação. Use uma lista vazia na dúvida. Uma lembrança em outro ciclo exige outro trio. O resultado omite a lista, os títulos e os caminhos. Os hashes em `fontes` identificam os metadados de cada papel na unidade, sem consultar páginas remotas.
3. Vincule `termos` aos IDs do glossário e `voz` ao ID da voz e do exemplo na mesma unidade. Declare `visivel_apos` em cada ficha e exemplo usado. O conjunto aguarda o último limite. Sem classificação do segmento ou de uma ficha vinculada, o conjunto fica oculto. Confira a edição, o escopo e a igualdade do excerto com o exemplo. Para uma identidade revelada mais tarde, use uma ficha separada.
4. No trecho posterior, aponte `retomada.origem` para o ID do segmento inicial. Use `identica` para redação igual, `variacao_deliberada` para mudança intencional ou `semelhanca_nao_confirmada` para investigação. A consulta por origem mostra apenas relações cujas duas pontas passaram pelos filtros.

Acrescente ao comando de busca acima `--tipo frase` para sequência literal no português, ignorando caixa. Com `--tipo personagem`, passe o ID exato da voz, do falante confirmado ou do ponto de vista. Com `--tipo retomada`, passe o ID de origem. Os resultados seguem a ordem de leitura.

Use `--conhecimento ID --ciclo ID` para limitar a busca ao que a personagem sabe nesse ciclo, inclusive lembranças de outros ciclos. Com `--ponto-de-vista ID --ciclo ID`, o ciclo e o ponto de vista da própria cena devem coincidir. Combine os três filtros para exigir ambas as condições. Durante a redação independente, use a [consulta por cena](contexto.md#consulta-por-cena), que dispensa o índice e restringe a leitura aos arquivos anteriores.

O índice narrativo omite segmentos vinculados a decisões inativas ou exemplos de voz sem confirmação. Após mudar esses vínculos, atualize o índice. Para localizar formas de uma decisão revogada em todo o texto, use `glossario afetadas --termo ID --incluir-citacoes`.

Ao mudar uma decisão, preserve a forma anterior em `historico`, atualize o índice e consulte `--tipo termo` com o ID. Confira os vínculos e as coincidências de forma atual, anterior ou variante nos excertos classificados. A busca ampla `glossario afetadas` percorre capítulos inteiros sem limite de revelação. Nenhuma das consultas altera o português.

Use `historica: true` para evidência reaproveitada. O campo opcional `hash_observado` é o SHA-256 do texto UTF-8 sem BOM, com quebras LF. Reserve `hash_texto` do segmento para os bytes efetivamente revisados. O hash retornado pela consulta é o atual. Se `atualizar_indice` for verdadeiro, atualize e repita a busca. Com `--incluir-trabalho`, verifique também os avisos de evidência histórica, trecho ausente ou hash divergente antes de reutilizar uma passagem.

## Verificador de EPUB e Markdown

Preencha o [inventário do volume](../modelos/epub/inventario-epub.json) ao lado do sumário em Markdown. Consulte o [schema dos inventários](../schemas/inventario-epub.schema.json).

- Em `sumario`, informe o caminho do sumário em relação ao inventário. Liste as `unidades` na ordem de leitura, com o caminho de cada `markdown` relativo ao inventário.
- Em `paginas_epub`, liste os caminhos internos completos, incluindo continuações e páginas de imagem. Use a ordem do `spine` do EPUB. Declare em `paginas_de_navegacao` as páginas de índice do `spine` representadas pelo sumário Markdown.
- Em `blocos_iniciais`, informe quantos blocos Markdown separados por linhas em branco precedem o texto traduzido, incluindo o título e o cabeçalho editorial. O padrão é zero. Para as imagens, siga o [registro de inspeção](traduzir-epub.md#registrar-a-inspeção-de-cada-imagem).
- Após conferir o texto de uma divisão legítima, registre-a em `divisoes_de_paragrafo` na unidade. Por exemplo, `{"9": 2}` indica que o nono parágrafo da fonte corresponde a dois blocos em português. A numeração começa em 1, segue todas as continuações na ordem do EPUB e conta apenas os parágrafos com texto. O verificador usa a divisão para conferir a posição das imagens e medir o tamanho conjunto dos blocos.

Execute com Python 3.10 ou mais recente, da raiz do projeto principal.

```powershell
python -B tools/verificar_epub.py "caminho/volume.epub" "caminho/Volume 02/inventario-epub.json"
```

O verificador compara a sequência de todas as ocorrências do `spine`, inclusive itens não lineares, com o inventário. Exclui apenas as páginas explicitamente cadastradas como navegação. Consulta o sumário nav ou NCX quando disponível. Um destino pode aparecer várias vezes, e o verificador sinaliza quando uma página do sumário corresponde a mais de uma unidade.

O parser aceita links em linha e por referência, imagens, escapes e destinos percent-encoded. A conferência ignora links em cercas de código, código inline e comentários. Valida âncoras de títulos Markdown por slug e IDs HTML quando `permitir_html` estiver habilitado. O parser cobre o subconjunto editorial documentado e não promete compatibilidade com todas as extensões ou construções multilinha do CommonMark. Recursos externos nunca são buscados.

No inventário v1, a numeração permanece restrita aos parágrafos XHTML com texto. O verificador desconta os blocos de cabeçalho e os de tradução de imagem e avisa quando há conteúdo que requer a contagem ampliada. A comparação de palavras usa 20 palavras como mínimo de origem e 60% como limiar padrão. No v1, um idioma ausente preserva a heurística anterior. Informe `metrica_palavras.idioma_fonte` para substituir o idioma do OPF, ou `metrica_palavras.habilitada: false` para desativar. Ajuste `minimo_fonte` e `proporcao_minima` no mesmo objeto. A métrica é desativada para idiomas sem contagem comparável, como o japonês.

### Alinhamento explícito no inventário v2

Use `schema: 2` e informe `alinhamento` em cada unidade. O extrator mantém eventos de texto, imagem e separador na ordem de ocorrência. Títulos, células, itens de lista e notas contam como blocos de origem. Em contêineres aninhados, o texto já atribuído a um bloco não é repetido. A leitura principal de ruby conta o texto base. A inspeção de arte SVG vetorial, mídia e texto alternativo continua editorial.

Os IDs posicionais da edição são `e1`, `e2`, … na origem e `m1`, `m2`, … no Markdown. Eles permanecem iguais em reexecuções com a mesma estrutura. Imagens e separadores ocupam posição na sequência, mas só os IDs de texto entram nos grupos. Revise o mapa quando inserir ou remover um evento. No Markdown, cada bloco é delimitado por linha em branco, e traduções de imagem seguem o campo `blocos_traducao`. A métrica do v2 é calculada por grupo quando os idiomas forem compatíveis. Sem idioma de origem declarado, ela fica desativada. Registre grupos consecutivos e justifique divisões e uniões:

```json
[
  {"origem": ["e1", "e2"], "destino": ["m1"], "justificativa": "O par de frases forma um bloco contínuo."},
  {"origem": ["e4"], "destino": ["m3", "m4"], "justificativa": "A fala e a ação ficam em blocos separados."}
]
```

Nesse exemplo, `e3` e `m2` são ocorrências da mesma imagem. O verificador compara arquivos de imagem por SHA-256. Uma conversão exige o objeto `conversao` com `metodo`, `justificativa`, `sha256_origem` e `sha256_destino`. A equivalência visual e o estado de inspeção exigem revisão editorial.

### Diagnósticos e limites

Use `--json` para receber códigos estáveis, gravidade, unidade, caminho e linha quando disponível. A execução retorna 0 se os critérios técnicos do modo escolhido forem atendidos, 1 para divergências e 2 para entrada inválida ou ilegível. Em `--estrito`, avisos e pendências também retornam 1. Use `--debug` para ver rastreamento de falhas de leitura.

O verificador limita o ZIP a 10.000 entradas, 32 MiB por entrada e 256 MiB descompactados. Ajuste com `--limite-entradas`, `--limite-bytes-entrada` e `--limite-bytes-total`. A leitura rejeita escapes da raiz, colisões portáveis, links simbólicos no ZIP e declarações XML DOCTYPE. Nenhum arquivo é extraído durante a conferência.

### Leitura de entradas do EPUB em Python

No [módulo de EPUB](../src/translation_project/epub.py), use `with Pacote.abrir(caminho) as pacote:` com um `Path`. Dentro do bloco, `pacote.read(nome)` devolve a entrada inteira em `bytes`, inclusive `b""` para uma entrada vazia. Um nome ausente gera `KeyError`.

A leitura solicita até 64 KiB por vez, respeita o saldo declarado e pede um byte adicional para confirmar o fim. Um fim prematuro ou dados extras visíveis geram `ValueError`. O próprio `zipfile` pode interromper a leitura ou ocultar bytes excedentes ao atingir o tamanho declarado. A entrada inteira fica em memória. O tamanho dos blocos não limita a memória nem o tempo de CPU do descompressor.

Execute os testes de leitura e integração com `python -B -X utf8 -m unittest discover -s tests -p "test_*epub.py"`.

## Preparação para uma futura exportação

`prontidao.verificar(dados, status, raiz, plano)` recebe a seleção em ordem contínua a partir de 1. Devolve o sumário proposto e as lacunas. O exemplo em [test_recursos.py](../tests/test_recursos.py) testa um livro sintético válido e depois introduz falhas. Execute `python -B -m unittest discover -s tests -p test_recursos.py -v`.

Mapeie título, idioma, identificador, autor e direitos para os metadados do pacote. Cada ID do sumário referencia um XHTML no manifesto, na sequência de leitura e na navegação. Preserve prólogos, interlúdios e seções internas. Confira os títulos no primeiro cabeçalho, separe créditos do corpo, vincule notas a chamadas com retorno e inclua recursos de imagem locais com tipo e descrição. O teste reconhece chamadas Markdown `[^id]` e referências de imagem. Confira manualmente notas em prosa, numeração, texto alternativo, direitos, capa, ordem de cenas e correspondência de títulos. Uma sequência renumerada pode ocultar omissões.

O verificador de EPUB existente compara um EPUB de origem com o Markdown e o inventário. A preparação parte do cadastro. Nenhum dos dois cria o pacote, inspeciona a renderização futura ou certifica a edição.
