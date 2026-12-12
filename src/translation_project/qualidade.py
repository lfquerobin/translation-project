"""Resumo e comparação de achados editoriais por chave estável."""


def relatorio(itens, anterior=None):
    resultado = {"itens": itens}
    if anterior is not None:
        antes = anterior["itens"]
        resultado.update(novos=sorted(itens.keys() - antes.keys()), ausentes=sorted(antes.keys() - itens.keys()),
                         alterados=sorted(k for k in itens.keys() & antes.keys() if itens[k] != antes[k]))
    return resultado


def markdown(resultado):
    linhas = ["# Qualidade editorial", "", "Inclui revelações até o fim do acervo."]
    ultimo = None
    for item in resultado["itens"].values():
        if ultimo != item["unidade"]:
            ultimo = item["unidade"]
            linhas.extend(["", "## " + ultimo, ""])
        linhas.append("- **{gravidade} · {tipo}** — {evidencia} — {acao}".format(**item))
    for chave in ("novos", "ausentes", "alterados"):
        if chave in resultado:
            linhas.extend(["", "## " + chave.capitalize(), "", *("- " + k for k in resultado[chave])])
    return "\n".join(linhas)
