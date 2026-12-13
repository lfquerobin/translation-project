# Preparar, pesquisar e conferir uma unidade

Disponível desde a versão 0.2.0. Os comandos leem um projeto central v2. Se estiver na raiz do guia sem instalar o pacote, substitua `traducao` por `python -B -X utf8 -m src.translation_project`. Obras com adaptador próprio devem usar os comandos locais.

## Durante a redação independente

```powershell
traducao contexto preparar C02 --projeto "../Minha obra"
traducao contexto buscar C02 "Lua" --limite 3 --projeto "../Minha obra"
```

Use `nova` somente após a última unidade, na versão padrão do cadastro. Para começar um projeto vazio, rode `preparar nova` e confirme as fontes em LINKS.md. Reserve esse identificador para o comando. O roteiro traz as dez passagens do [guia](../AGENTS.md). A preparação mostra fontes cadastradas do alvo e até seis linhas da transição anterior. A pesquisa devolve totais e exemplos por categoria. Os capítulos são ordenados por `ordem`, dentro da mesma edição. Nenhum dos comandos abre o texto do alvo ou dos capítulos seguintes.

Os registros estruturados são opcionais. Consulte o [guia de registro](registro-e-verificador.md) para configurar os caminhos em `convencoes`. Os arquivos Markdown manuais de uma obra nova não são indexados automaticamente. Na ausência de registros, consulte apenas recortes anteriores, organizados por unidade.

- Em `glossario`, inclua a primeira unidade após a qual toda a entrada pode ser revelada. Um termo ativo pode ter uma nota curta. Exemplo de arquivo completo

```json
{"schema":1,"termos":[{"id":"lua","original":"Moon","idioma":"en","traducao":"Lua","estado":"preferencia","visivel_apos":"C01","nota":"Nome da embarcação em C01."}]}
```

- Sem `visivel_apos`, a consulta usa `escopo.inicio` quando aponta para uma ordem cadastrada. Sem os dois limites, o termo fica fora da busca. Use `indexar: false` para excluir uma entrada. Separe decisões futuras, inclusive variantes, de notas anteriores. A ferramenta confia nos limites informados.
- Em `vozes`, só entram exemplos confirmados da edição e de unidades anteriores. Tanto a voz quanto o exemplo respeitam `indexar` e `visivel_apos`. Em `memoria`, a consulta exige obra, versão, continuidade, unidade e limite anteriores, além da correspondência com o arquivo salvo. Uma memória simples continua disponível pelo comando próprio.
- Confirme o contexto na fonte. Uma busca sem resultados pode indicar falta de indexação. A consulta protege a sequência narrativa, sem isolar fisicamente os arquivos.

## Depois de congelar a redação

```powershell
traducao contexto retomar --projeto "../Minha obra"
traducao contexto retomar C02 --projeto "../Minha obra"
traducao contexto conferir C02 --projeto "../Minha obra"
```

A retomada geral lista as unidades e as etapas a rever. Com ID, inclui fontes, pendências bloqueantes e o último registro por etapa. Use esses comandos após a fase cega. Releia as decisões e pendências completas antes de propor mudanças.

O comando `status` preserva a classificação histórica. Para entregar, exija também `contexto conferir` por unidade. A saída 0 indica que a edição de trabalho passou pelos critérios documentais e estruturais. A saída 1 indica pendências e 2 indica erro de consulta. Registre evidências próprias por etapa. “Tudo certo” e a repetição da mesma evidência em duas etapas concluídas bloqueiam a conferência. “Sem falas” é uma observação válida. Uma unidade narrativa contendo apenas título, comentários ou marcadores de rascunho precisa de revisão. Configure campos de cabeçalho e delimitadores de fala conforme a obra.

Uma fonte local alterada invalida o cotejo vinculado pelo hash. Para páginas online, o adaptador pode chamar `translation_project.fontes.divergencia_cotejo(unidade, papel, ultima, validar_medicao)`. O validador da obra deve conferir unidade, URL, método, hash e data com fuso e devolver o instante ou lançar `ValueError`. A comparação usa a medição vinculada à revisão mais recente. Um resultado vazio também pode significar falta de dados comparáveis. A consulta não acessa a rede.

Confirme separadamente o alcance do cotejo com o original. As obras podem exigir fontes ou verificações adicionais. A leitura editorial continua necessária para determinar fidelidade, cobertura e vozes.
