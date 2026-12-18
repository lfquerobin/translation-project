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
