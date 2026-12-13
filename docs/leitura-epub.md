# Leitura de entradas do EPUB

Use `with Pacote.abrir(caminho) as pacote:` com um `Path`. Dentro do bloco,
`pacote.read(nome)` devolve a entrada inteira em `bytes`, inclusive `b""` para
uma entrada vazia. Um nome ausente gera `KeyError`.

Por padrão, o índice admite até 10 mil entradas, 32 MiB por entrada e
256 MiB no total declarado sem compressão. A leitura pede até 64 KiB por
vez, respeita o saldo declarado e solicita um byte adicional para confirmar
o fim. Se o fluxo terminar antes ou fornecer dados extras, a leitura gera
`ValueError`. Erros do próprio `zipfile` também podem interromper a leitura.

A conferência cobre apenas os bytes que o `zipfile` expõe. Ele pode encerrar
o fluxo no tamanho declarado e ocultar um excesso. A entrada inteira fica
em memória e o tamanho dos blocos não limita o uso interno de memória ou
CPU do descompressor.

Na raiz da biblioteca, execute os testes sintéticos e de integração do EPUB
com `python -B -X utf8 -m unittest discover -s tests -p "test_*epub.py"`.
