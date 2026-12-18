"""Gera uma página local para cotejar blocos já liberados."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path


def objeto(pares):
    dados = dict(pares)
    if len(dados) != len(pares):
        raise ValueError("Chave repetida no JSON.")
    return dados


def inteiro(valor):
    return type(valor) is int and 1 <= valor <= 2**53 - 1


def validar(dados, ate):
    if not inteiro(ate):
        raise ValueError("Use um limite positivo representável com exatidão no navegador.")
    if not isinstance(dados, dict) or dados.keys() != {"blocos"}:
        raise ValueError("Esperado um objeto com apenas a chave blocos.")
    if not isinstance(dados["blocos"], list) or not dados["blocos"]:
        raise ValueError("Forneça uma lista de blocos não vazia.")
    obrigatorios = {"ordem", "personagem", "destino"}
    campos = obrigatorios | {"original", "intermediaria", "decisao", "historico", "sugestao"}
    anterior = 0
    for i, bloco in enumerate(dados["blocos"], 1):
        if not isinstance(bloco, dict) or not obrigatorios <= bloco.keys() <= campos:
            raise ValueError(f"Bloco {i} com campos ausentes ou desconhecidos.")
        ordem = bloco["ordem"]
        if not inteiro(ordem) or not anterior < ordem <= ate:
            raise ValueError(f"Bloco {i} fora da sequência ou do limite autorizado.")
        anterior = ordem
        historico = bloco.get("historico", [])
        if not isinstance(historico, list):
            raise ValueError(f"Histórico inválido no bloco {i}.")
        textos = [bloco[k] for k in bloco.keys() - {"ordem", "historico"}]
        for texto in textos + historico:
            if not isinstance(texto, str) or not texto.strip():
                raise ValueError(f"Texto inválido no bloco {i}.")
            texto.encode("utf-8")  # Recusa substitutos Unicode isolados.


PAGINA = """<!doctype html>
<html lang="pt-BR"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'unsafe-inline'; script-src 'sha256-@HASH@'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Comparar cena</title>
<style>
body{margin:auto;max-width:80rem;padding:3vw;background:#f5f3ed;color:#203639;font:1rem/1.5 system-ui}
h1{font:2.6rem Georgia,serif;margin:.2em 0}
header,nav,footer{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap}
header{justify-content:space-between}
nav{padding:1rem 0;border-block:1px solid #ccd3cf}
label{display:grid;font-weight:600;font-size:.9rem;max-width:100%}
select,input,button{font:inherit;border:1px solid #708888;border-radius:.5rem;padding:.6rem;background:white;color:inherit;min-width:0}
button{cursor:pointer}
button:hover,button[aria-pressed=true],#baixar{background:#135c55;color:white}
article{background:white;border-radius:.8rem;padding:1.2rem;margin:1rem 0;box-shadow:0 3px 14px #182b2a0c;overflow-wrap:anywhere}
h2{font-size:1.1rem;margin:0}
section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.2rem}
h3,small{color:#326b66;text-transform:uppercase;letter-spacing:.08em;font-size:.8rem}
section p{font:1.2rem/1.6 Georgia,serif}
p[dir]{white-space:pre-wrap;unicode-bidi:plaintext}
section div:last-child,footer{background:#eff6f3;border-radius:.5rem;padding:0 1rem}
footer{padding:1rem}summary{cursor:pointer;margin:1rem 0}
.lacuna{color:#974108;font:1rem system-ui}
@media(max-width:48rem){section{grid-template-columns:1fr;gap:0}article{padding:1rem}}
</style>
<header><div><small>Revisão local · até o bloco @ATE@</small><h1>Comparar cena</h1></div>
<button id="baixar">Exportar cópia JSON</button></header>
<p>As escolhas duram até recarregar a página. A cópia inclui todos os blocos, mesmo os ocultos pelos filtros.</p>
<nav aria-label="Filtros">
<label>Personagem<select id="quem"><option value="">Todas</option></select></label>
<label>Mostrar<select id="filtro"><option value="">Todos os blocos</option>
<option>Proposta pendente</option><option>Aceita</option><option>Rejeitada</option>
<option>Sem original</option><option>Sem intermediária</option></select></label>
<label>Buscar no texto<input type="search" dir="auto" id="busca"></label>
<output id="total"></output></nav>
<noscript>Ative o JavaScript para ler esta cópia local.</noscript>
<main></main>
<script id="dados" type="application/json">@DADOS@</script>
<script>@JS@</script></html>
"""

JS = """
"use strict";
const obter = id => document.getElementById(id);
const {blocos} = JSON.parse(obter("dados").textContent);
const quem = obter("quem"), filtro = obter("filtro"), busca = obter("busca");
const painel = document.querySelector("main");
const escolhas = new Map(), eventos = [];
const estado = b => escolhas.get(b) || (b.sugestao ? "Proposta pendente" : "");
const destino = b => estado(b) === "Aceita" ? b.sugestao : b.destino;
function incluir(pai, tipo, texto = "") {
  const item = document.createElement(tipo);
  item.textContent = texto;
  if (["p","li","option","bdi"].includes(tipo)) item.dir = "auto";
  pai.append(item);
  return item;
}
for (const nome of new Set(blocos.map(b => b.personagem))) {
  incluir(quem, "option", nome).value = nome;
}
function combinar(b) {
  if (quem.value && quem.value !== b.personagem) return false;
  const termo = busca.value.trim().toLowerCase();
  if (![b.original,b.intermediaria,b.destino,b.sugestao].some(t => t && t.toLowerCase().includes(termo))) return false;
  switch (filtro.value) {
    case "": return true;
    case "Sem original": return !b.original;
    case "Sem intermediária": return !b.intermediaria;
    default: return estado(b) === filtro.value;
  }
}
function mostrar() {
  painel.replaceChildren();
  const visiveis = blocos.filter(combinar);
  obter("total").textContent = visiveis.length + " de " + blocos.length + " blocos";
  if (!visiveis.length) incluir(painel, "p", "Nenhum bloco combina com os filtros.");
  for (const b of visiveis) {
    const ficha = incluir(painel, "article");
    incluir(incluir(ficha, "h2", "§ " + b.ordem + " · "), "bdi", b.personagem);
    const linha = incluir(ficha, "section");
    for (const [titulo, texto] of [["Original", b.original], ["Intermediária", b.intermediaria], ["Destino na cópia", destino(b)]]) {
      const coluna = incluir(linha, "div");
      incluir(coluna, "h3", titulo);
      if (texto) incluir(coluna, "p", texto);
      else incluir(coluna, "p", "Fonte ausente · sem cotejo").className = "lacuna";
    }
    if (b.decisao) {
      incluir(ficha, "h3", "Decisão editorial");
      incluir(ficha, "p", b.decisao);
    }
    const detalhes = incluir(ficha, "details");
    incluir(detalhes, "summary", "Destino inicial e histórico");
    incluir(detalhes, "p", b.destino);
    const lista = incluir(detalhes, "ol");
    for (const texto of b.historico || []) incluir(lista, "li", texto);
    for (const evento of eventos) if (evento.ordem === b.ordem) incluir(lista, "li", evento.estado);
    if (!b.sugestao) continue;
    incluir(ficha, "h3", "Sugestão · " + estado(b));
    incluir(ficha, "p", b.sugestao);
    const barra = incluir(ficha, "footer");
    for (const [rotulo, valor] of [["Aceitar","Aceita"],["Rejeitar","Rejeitada"],["Deixar pendente","Proposta pendente"]]) {
      const botao = incluir(barra, "button", rotulo);
      botao.setAttribute("aria-pressed", estado(b) === valor);
      botao.onclick = () => {
        if (estado(b) === valor) return;
        escolhas.set(b, valor);
        eventos.push({ordem:b.ordem, estado:valor});
        mostrar();
      };
    }
  }
}
for (const campo of [quem, filtro, busca]) campo.oninput = mostrar;
obter("baixar").onclick = () => {
  const copia = blocos.map(b => ({...b, destino_inicial:b.destino, destino:destino(b), escolha:estado(b) || null}));
  const json = JSON.stringify({blocos:copia, eventos}, null, 2);
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([json], {type:"application/json"}));
  link.download = "copia-cena-" + Date.now() + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
};
mostrar();
"""


def gerar(entrada: Path, saida: Path, ate: int):
    dados = json.loads(entrada.read_text(encoding="utf-8-sig"), object_pairs_hook=objeto)
    validar(dados, ate)
    if saida.suffix.lower() != ".html":
        raise ValueError("Escolha um novo arquivo .html.")
    assinatura = b64encode(sha256(JS.encode()).digest()).decode()
    pagina = PAGINA.replace("@HASH@", assinatura).replace("@ATE@", str(ate)).replace("@JS@", JS)
    # Mesmo em script de dados, o analisador HTML reconhece uma etiqueta de fechamento.
    conteudo = json.dumps(dados, ensure_ascii=True).replace("<", r"\u003c")
    with saida.open("x", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(pagina.replace("@DADOS@", conteudo))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--ate", required=True, type=int, help="Última ordem autorizada, inclusive")
    args = parser.parse_args()
    try:
        gerar(args.entrada, args.saida, args.ate)
    except (ValueError, OSError, RecursionError) as erro:
        parser.error(str(erro))


if __name__ == "__main__":
    main()
