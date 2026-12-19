# Tradução literária para o português

Guia para traduzir literatura de qualquer idioma para o português. O padrão é o português brasileiro. Respeite a variedade escolhida para a obra. Cada obra ou versão em trabalho tem seu próprio repositório, com os textos, as fontes, o glossário e o registro das revisões.

## Comece com uma cena

> Traduza para PT-BR, só o diálogo. “You promised!” “I promised to try.”

- **Trecho** — cole o texto na conversa. Basta responder “Você prometeu!” e “Prometi tentar.” A promessa tem um limite. Não precisa instalar nada.
- **Documento** — indique páginas e formato de entrega. Se só puder colar o texto, identifique onde entram as imagens. Guarde o original e confira a cópia no formato de destino.
- **Obra em andamento** — abra a pasta existente ou siga o [projeto demonstrativo de duas cenas](docs/demonstracao.md). Para retomar, indique a edição, a última unidade conferida e a próxima tarefa.

## Skill multilíngue na Agensi

Este guia tem como foco a tradução literária **para o português**. A skill [Literary Translation](https://agensi.io/skills/literary-translation), à venda na Agensi, amplia o mesmo método de tradução, revisão e retradução para **qualquer par de idiomas** que seu agente de IA domine.

Você pode, por exemplo, pedir ao agente que traduza um conto do japonês para o francês e discutir as escolhas de tradução em português.

A assinatura é opcional. Você pode usar este guia e suas ferramentas locais sem adquirir a skill.

## Referências

- [Guia editorial](AGENTS.md)
- [Comparar uma cena e avaliar sugestões em painel local](docs/comparar-cena.md)
- [Roteiro para traduzir, revisar e retomar](docs/fluxo.md)
- [Revisão por forma literária e exemplos de ambiguidades](docs/melhorias-editoriais.md)
- [Consulta por cena, ciclo e ponto de vista](docs/contexto.md#consulta-por-cena)
- [Teste de tradução antes e depois de cada alteração](docs/regressao-rezero.md)
- [Como criar um projeto e preencher os arquivos](docs/criar-projeto.md)
- [Como ler documentos, páginas, apresentações, livros e legendas](docs/documentos.md)
- [Como traduzir um EPUB para Markdown](docs/traduzir-epub.md)
- [Inventário e verificação de EPUB](docs/registro-e-verificador.md#verificador-de-epub-e-markdown)
- [Modelos iniciais copiáveis](modelos/projeto/)
- [Registro estruturado e verificador](docs/registro-e-verificador.md)
- [Índice de projetos](projetos/README.md)
- [Histórico técnico](docs/implementacao.md)

O guia reúne práticas adotadas no trabalho com *Re:Zero*. As convenções de uma obra ficam no seu próprio repositório e podem variar conforme a edição, os idiomas e a forma de publicação.

## Escolha a tarefa

- **Traduzir** uma obra ou um trecho a partir de uma fonte que seja possível ler com segurança.
- **Revisar** uma tradução, localizando no original a evidência de cada correção.
- **Retraduzir** de modo independente, preservando a redação antes de compará-la à anterior.

Para um trecho avulso, informe o original e o resultado desejado. A tradução pode ser entregue diretamente na conversa, sem arquivos nem instalação. Para continuidade entre sessões, siga as etapas abaixo. Veja [casos de decisão editorial](docs/casos-editoriais.md).

## Início rápido

**Versão das ferramentas.** A versão de referência é a 1.1.1. A branch `main` inclui ajustes posteriores de revisão e continuidade. Para reproduzir um resultado, registre também o commit usado com `git rev-parse --short HEAD` na raiz do guia.

1. Leia o [guia editorial](AGENTS.md) e defina a edição e as fontes no [roteiro de criação](docs/criar-projeto.md). Para trabalhar só em Markdown, copie os sete [modelos](modelos/projeto/) para uma raiz vazia e preencha as convenções. Esse caminho dispensa Python.
2. Para automatizar, use Python 3.10 ou superior. Na raiz de `translation-project-portuguese`, simule a criação de uma pasta por obra dentro de `../traducoes/`. O nome da obra e o caminho são livres. No PowerShell, execute o comando a seguir.

   ```powershell
   $nova = Join-Path (Split-Path -Parent $PWD.Path) "traducoes/Minha obra"
   $nova
   python -B -m src.translation_project init --projeto $nova --estruturado --dry-run
   ```

   Confira o destino e a lista. Troque `--dry-run` por `--aplicar` para criar o cadastro v2 e os documentos. Edite `projeto.json` e gere as vistas conforme o [contrato](docs/registro-e-verificador.md#vistas-e-migração). O comando preserva arquivos existentes, inclusive vistas manuais. Escolha o modo antes de copiar modelos.
3. Se a obra for pública e tiver divulgação autorizada, registre-a no [índice](projetos/README.md). Para retomar uma obra existente, abra seu README e escolha a atividade no [fluxo](docs/fluxo.md). Confira se ela usa um adaptador próprio antes de executar comandos de escrita.

## Contexto e revisão

Em obras com cadastro v2, comece com `traducao contexto preparar nova --projeto "../traducoes/Minha obra"`. Para uma unidade cadastrada, substitua `nova` pelo ID. O [roteiro de consulta](docs/contexto.md) mostra como pesquisar sem antecipar revelações e conferir a versão salva.

## Testes locais

Com Python 3.10 ou mais recente, execute na raiz do guia:

```powershell
python -B -m unittest discover -s tests -v
```

Os testes usam EPUBs sintéticos gerados em pastas temporárias.

Para validar os esquemas, os links e a instalação, use um ambiente virtual ativo com a pasta de executáveis no PATH. A instalação pode precisar de rede. No PowerShell, a partir da raiz do guia, use um diretório de ambiente novo.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install ".[validacao]"
python -B tools/validar_repositorio.py
python -B tools/validar_repositorio.py --instalacao
```

O teste de instalação procura `traducao` no PATH. A demonstração integrada usa uma obra sintética e roda com `python -B -m unittest discover -s tests -p test_fluxo.py -v`. O teste cobre inicialização, importação EPUB, migração, validação, vistas e consulta à memória.

## Ferramentas locais

Use `python -m pip install .` para instalar o comando `traducao` em um ambiente Python 3.10 ou mais recente. Sem instalação, execute `python -B -m src.translation_project` na raiz deste repositório. Depois de instalar, execute `traducao` de qualquer diretório e indique a obra com `--projeto`.

```powershell
traducao init --help
traducao verificar --projeto "../traducoes/Minha obra" --estrito
traducao status --projeto "../traducoes/Minha obra" --json
traducao sincronizar --projeto "../traducoes/Minha obra" --conferir
```

Consulte os guias de [criação de projeto](docs/criar-projeto.md), [importação de EPUB](docs/traduzir-epub.md) e [registro, migração e verificação](docs/registro-e-verificador.md).

## Licenças

O projeto é público e permite uso não comercial. Cada licença cobre uma parte do repositório.

| Material | Licença |
| --- | --- |
| Código, testes, ferramentas, esquemas e configurações | [PolyForm Noncommercial 1.0.0](LICENSE-CODE) |
| Guia editorial, instruções para agentes, documentação e modelos de conteúdo | [CC BY-NC-SA 4.0](LICENSE-DOCS) · [Resumo em português](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br) |

Usar a ferramenta não altera, por si só, a licença da sua tradução. Se compartilhar um modelo adaptado, confira o [exemplo de atribuição e o escopo das licenças](LICENSE). Os direitos sobre as obras de origem permanecem com os respectivos titulares.

Para usos comerciais fora dessas permissões, [solicite autorização ao autor](https://github.com/lfquerobin/translation-project-portuguese/issues/new) sem expor informações confidenciais.
