# Contrato de projeto v2

Use o [schema do projeto](../schemas/projeto-v2.schema.json) com um validador
JSON Schema Draft 2020-12 e habilite a verificação de formatos para conferir datas.
O registro mínimo é `{"schema": 2, "idioma_destino": "pt-BR", "unidades": []}`.

Os campos locais continuam permitidos, inclusive em objetos aninhados.
As convenções são opcionais. Em `cabecalhos`, use nomes ou objetos com
`nome` e `tipo` opcional (`texto`, `data` ou `link`). Se configurar `falas`,
informe `abertura` e `fechamento`. A migração pode preservar `revisoes_legadas`.
Um volume pode indicar só o `inventario` para o painel. A validação de entrega
com EPUB exige também o caminho `epub`.

O schema confere a estrutura. Use o [verificador](registro-e-verificador.md)
para conferir referências entre registros, arquivos e vigência das evidências.
A validação estrutural por si só não comprova revisão editorial.

## Verificação

Na raiz do repositório, com o extra `validacao` instalado, execute

```sh
python -B -X utf8 -m unittest discover -s tests -p test_contrato_v2.py -v
```

Sem `jsonschema`, o unittest ignora esses testes.
