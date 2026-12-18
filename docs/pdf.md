# Leitura de PDF

O comando `traducao documento livro.pdf` lê a camada de texto do PDF local e imprime JSON. Somente essa entrada requer PyMuPDF. A dependência não acompanha o guia. Confira as [condições de uso da Artifex](https://pymupdf.readthedocs.io/en/latest/about.html) (AGPL ou licença comercial). Se optar por usá-la, instale no mesmo ambiente do comando com `python -m pip install pymupdf`. Testado com PyMuPDF 2.3.

Confira o hash `sha256` da edição, o total de páginas em `pages` e a sequência `segments`. Cada item traz número de linha global (`id`), página a partir de 1 (`page`), texto (`source`) e espaço reservado para tradução (`target`). Reúna quebras tipográficas pelo contexto. Confira visualmente colunas, hifenização, texto em imagens, cabeçalhos e notas antes de definir as unidades.

Use PDFs locais confiáveis, sem senha, de até 64 MiB e 1.000 páginas. Uma página sem texto legível, mesmo em branco, interrompe a extração. O leitor não faz OCR. Para digitalizações, solicite uma cópia com texto reconhecido e confira a transcrição nas imagens. Uma camada de texto parcial, oculta ou já reconhecida por OCR pode passar sem aviso. A leitura não inclui anotações interativas nem garante cobertura integral.
