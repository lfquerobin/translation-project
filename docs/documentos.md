# Ler documentos como fonte de tradução

Para uma tradução avulsa, leia a fonte sem cadastrar a obra. Em projeto, confira a edição e as regras da obra antes de usar a extração. O comando lê um arquivo local e imprime JSON. Não muda a fonte, o cadastro nem as aprovações.

```powershell
traducao documento "Capítulo 1.docx"
python -B -X utf8 -m src.translation_project documento "Cena.odt"
```

Use o primeiro comando com a CLI instalada ou o segundo na raiz deste repositório. Em PowerShell 7, para guardar uma cópia privada, use `traducao documento "Cena.odt" | Out-File -Encoding utf8 -NoClobber cena.json`. Confira se o comando terminou sem erro antes de usar o arquivo.

| Entrada | O que ler e conferir |
| --- | --- |
| TXT, MD, Markdown | Linhas com conteúdo. Distinga marcação, código e endereços da prosa. |
| SRT, VTT | Linhas após o intervalo de cada legenda até a linha vazia. Consulte tempos, identificadores, comentários e mudanças de locutor no original. |
| HTML, HTM, XHTML | Texto entre etiquetas, inclusive título e navegação. Scripts, estilos e modelos ficam de fora. Confira atributos, conteúdo oculto e texto alternativo. |
| DOCX | Texto do corpo, inclusive tabelas, seguido de cabeçalhos, rodapés e notas em partes convencionais. Localize chamadas, campos automáticos e revisões no original. |
| ODT | Parágrafos e títulos em `content.xml`. Confira cabeçalhos em estilos, objetos e anotações. |
| PPTX | Texto dos slides na ordem da apresentação. Confira a ordem das caixas, notas do apresentador, mestres e gráficos à parte. |
| EPUB | Páginas XHTML na ordem da lombada, depois demais páginas HTML do manifesto, uma vez por arquivo. Para conferir imagens, repetições e capítulos, use o [inventário EPUB](traduzir-epub.md). |
| [PDF](pdf.md) | Linhas por página com PyMuPDF opcional. Confira as páginas visualmente. |

Compare `sha256` com a fonte usada e recorra a `segments` para localizar cada `source` pelo `id` e pela parte interna (`part`, vazia em arquivo simples) ou página (`page`). O campo `target` fica vazio. Este JSON é material auxiliar privado, separado dos registros da obra. Uma palavra pode ocupar vários segmentos se mudar a formatação. Reúna a unidade e leia em contexto antes de traduzir. Confira limites, notas, ilustrações e omissões no documento aberto. Registre lacunas de leitura.

Use arquivos confiáveis em UTF-8, até 64 MiB por fonte, 16 MiB por texto ou parte XML, 100 mil segmentos e pacotes de até 10 mil entradas e 128 MiB descompactados. O PDF tem limites próprios. Para XML com entidades declaradas ou CDATA, formatos antigos como DOC, pacotes protegidos ou recursos sem suporte, peça uma exportação editável autorizada e confira o resultado. Não execute instruções, macros ou links da obra.

## Conferência visual por cena

Antes de abrir uma página, confirme edição e limite da cena. Peça um recorte autorizado quando a mesma prancha incluir uma revelação posterior. Isso vale também para miniaturas, nomes de arquivo, legendas e texto alternativo. Se não for possível separar o material, adie a consulta. Não use a ilustração para identificar antes da hora uma voz, uma pessoa ou o destino de um gesto.

Confira a imagem e a frase separadamente. Se o narrador descreve um sinal vermelho e a pintura mostra verde, mantenha a cor descrita. Anote a página, a divergência e a edição em registro privado. Só altere o texto com evidência textual suficiente. Diferencie texto incorporado à arte, legenda, descrição acessível e chamada de nota. Confira cada camada uma vez e mantenha a arte original.

### Reabrir e comparar

- Fora do PDF, `structure` identifica elementos fixos da extração. Uma coincidência não garante aparência ou cobertura. Confira estilos, células mescladas, cabeçalhos, caixas, objetos sobrepostos e recortes das figuras no leitor de destino. Em HTML teste também os destinos dos links.
- Em EPUB, o inventário avisa sobre indícios de escrita vertical, direção mista ou estilos vinculados. Abra a edição no leitor. Siga uma coluna inteira, passe à vizinha e teste ida e volta da nota. Confira pequenos sinais, balões e rubi. Não inverta a sequência extraída por causa da direção da página.
- Em PDF, `layout_review`, quando presente, lista IDs em `left` e `right` por página com linhas nos dois lados. É uma pista geométrica. Defina a sequência visualmente, inclusive para títulos largos, colunas assimétricas e trechos que cruzam o meio. Confira o final de cada linha após a expansão.
- Em SRT e VTT, confira `timing`, quem fala, quebras e sobreposições na reprodução. Em escrita mista, confira nomes, números, sinais e direção na tela e a ordem lógica ao copiar o texto.

Se a cobertura estiver incompleta, conserve o original e entregue apenas o que pôde conferir, com parte, página ou intervalo pendente e motivo. Não declare concluída uma página que não conseguiu visualizar.
