"""Consulta somente de leitura com limites narrativos por unidade."""
import re
from hashlib import sha256

from .arquivos import hashes_texto, ler_json
from .epub import caminho_registro
from .editorial import ATIVOS, _aplicavel, _variantes
from .memoria import _fichas
from .registro import validar_registro
from .roteiro import checklist


def padrao_busca(termo):
    # Evita confundir nomes curtos como Rem com terminações verbais.
    literal = re.escape(termo.casefold())
    if re.fullmatch(r"[a-z]+", literal):
        literal = r"(?<!\w)" + literal + r"(?!\w)"
    return re.compile(literal)


def memoria_anterior(raiz, dados, visiveis, contem):
    config = dados.get("convencoes", {}).get("memoria")
    if not config:
        return
    registro = ler_json(caminho_registro(raiz, config["segmentos"]))
    if "obra" not in registro and "versao" not in registro:
        return  # Uma memória sem identificação narrativa não é uma fonte para a fase cega.
    if (not registro.get("obra") or not registro.get("versao")
            or registro["obra"] != dados.get("obra") or registro["versao"] != dados.get("versao")):
        raise ValueError("Memória de outra obra ou versão")
    permitidos = visiveis.keys() - set(config.get("excluir_unidades", []))
    permitidos = {uid for uid in permitidos
                  if (visiveis[uid].get("edicao") or dados["versao"]) == registro["versao"]}
    termos, vozes = _fichas(dados, raiz)

    def liberada(ficha):
        return ficha.get("indexar", True) is True and ficha.get("visivel_apos") in permitidos

    for s in registro["segmentos"]:
        if s.get("indexar", True) is not True or not s.get("continuidade"):
            continue
        if s["unidade"] not in permitidos or s.get("visivel_apos") not in permitidos:
            continue
        if any(not liberada(termos.get(t, {})) for t in s.get("termos", [])):
            continue
        if "voz" in s:
            voz = vozes.get(s["voz"]["id"], {})
            exemplo = next((e for e in voz.get("exemplos", []) if e["id"] == s["voz"]["exemplo"]), {})
            if not liberada(voz) or not liberada(exemplo) or exemplo.get("unidade") != s["unidade"]:
                continue
        if not contem(" ".join(str(s.get(k, "")) for k in ("traducao", "original", "cena"))):
            continue
        arquivo = caminho_registro(raiz, visiveis[s["unidade"]]["arquivo"])
        bruto = arquivo.read_bytes()
        texto = bruto.decode("utf-8-sig").replace("\r\n", "\n")
        observado = sha256(texto.encode()).hexdigest()
        if (s["traducao"].replace("\r\n", "\n") not in texto or s.get("hash_observado", observado) != observado
                or (s.get("hash_texto") and s["hash_texto"] not in hashes_texto(bruto))):
            raise ValueError(f"Confira a memória divergente em {s['id']}")
        yield {k: s.get(k) for k in
               ("id", "unidade", "cena", "original", "traducao", "historica", "referencia")}


def consultar(raiz, dados, alvo, busca="", limite=5, *, linhas, referencias, guias,
              roteiro=checklist, formatar=dict):
    """O adaptador fornece vozes, termos e notas datados, sem ler o texto alvo."""
    if limite < 1:
        raise ValueError("Use limite positivo")
    caps = sorted(dados["unidades"], key=lambda u: u["ordem"])
    ids = [c["id"] for c in caps]
    if alvo not in ids and alvo != "nova":
        raise ValueError("Unidade desconhecida")
    ordem = {uid: i for i, uid in enumerate(ids)}
    pos = len(ids) if alvo == "nova" else ordem[alvo]
    anteriores = caps[:pos]
    saida = dict(unidade=alvo, fontes=None if alvo == "nova" else caps[pos]["fontes"],
                 ate=ids[pos-1] if pos else None,
                 consultar=guias)
    if alvo == "nova":
        saida["aviso"] = "Confirme a sequência e as fontes em LINKS.md antes de traduzir."
    if not busca:
        saida["checklist"] = roteiro()
        saida["limite"] = ("Use somente contexto anterior na fase cega. Não execute retomar "
                           "ou conferir para o alvo até encerrar essa fase.")
    if not anteriores:
        return saida
    visiveis = {c["id"]: c for c in anteriores}
    termo = busca.strip().casefold()
    padrao = padrao_busca(termo)

    def contem(texto):
        return padrao.search(texto.casefold())

    saida["transicao"] = linhas(raiz, anteriores[-1])[-6:]
    amostra = " ".join(s for _, s in saida["transicao"]).casefold()
    grupos, entradas, notas_datadas = referencias(ids[pos-1])
    vozes = []
    for nome, itens in grupos.items():
        for uid, nota, origem, _, _ in itens:
            if uid in visiveis and (contem(nome + " " + nota) if termo else padrao_busca(nome).search(amostra)):
                vozes.append((ordem[uid], nome, uid, origem, nota))
    vozes.sort(key=lambda v: -v[0])
    termos = []
    for t in entradas:
        if t["visivel_apos"] not in visiveis:
            continue
        if termo:
            incluir = t["id"].casefold() == termo or any(contem(f) for f in t["formas"])
        else:
            incluir = padrao_busca(t["traducao"]).search(amostra)
        if incluir:
            termos.append(t)
    termos.sort(key=lambda t: -ordem[t["visivel_apos"]])
    saida["glossario"] = dict(
        total=len(termos),
        exemplos=[formatar(t) for t in termos[:limite]],
        variantes_alerta=[dict(linha=t["linha"], id=t["id"], formas=t["variantes_alerta"])
                          for t in termos[:limite] if t["variantes_alerta"]])
    notas = [n for n in notas_datadas
             if n["visivel_apos"] in visiveis and
             (contem(n["texto"]) if termo else n["visivel_apos"] == saida["ate"])]
    notas.sort(key=lambda n: -ordem[n["visivel_apos"]])
    saida["notas_glossario"] = dict(total=len(notas), exemplos=notas[:limite])
    if termo and not notas and not termos:
        saida["aviso_glossario"] = "Sem correspondência no recorte indexado. Confira prosa e variantes."
    memoria = sorted(memoria_anterior(raiz, dados, visiveis, contem),
                     key=lambda s: -ordem[s["unidade"]])
    trechos = []
    if termo:
        for cap in reversed(anteriores):
            for n, texto in linhas(raiz, cap):
                if contem(texto):
                    trechos.append((cap["id"], n, texto))
    for chave, itens in [("vozes", [v[1:] for v in vozes]),
                         ("memoria", memoria), ("capitulos", trechos)]:
        saida[chave] = dict(total=len(itens), exemplos=itens[:limite])
    return saida


def linhas_texto(raiz, cap):
    arquivo = caminho_registro(raiz, cap["arquivo"])
    return [(n, s) for n, s in enumerate(arquivo.read_text("utf-8-sig").splitlines(), 1)
            if s.strip() and not s.startswith(("#", "[^", "!["))]


def preparar(raiz, dados, alvo, busca="", limite=5):
    unidades, _, _ = validar_registro(dados, raiz)
    if "nova" in unidades:
        raise ValueError("O identificador nova é reservado à preparação após o acervo.")
    versao = dados.get("versao")
    edicao = unidades.get(alvo, {}).get("edicao") or versao
    recorte = [u for u in unidades.values() if (u.get("edicao") or versao) == edicao]
    por_ordem = {u["ordem"]: u["id"] for u in recorte}

    def referencias(ate):
        anterior = unidades[ate]
        grupos, termos, notas = {}, [], []
        excluidas = dados.get("convencoes", {}).get("memoria", {}).get("excluir_unidades", [])
        liberadas = {u["id"] for u in recorte if u["ordem"] <= anterior["ordem"]} - set(excluidas)

        def visivel(item):
            return (item.get("indexar", True) is True and _aplicavel(item, anterior, versao)
                    and ("visivel_apos" not in item or item["visivel_apos"] in liberadas))

        gl, vozes = _fichas(dados, raiz)
        for t in gl.values():
            if not visivel(t) or t["estado"] not in ATIVOS:
                continue
            uid = t.get("visivel_apos") or por_ordem.get(t.get("escopo", {}).get("inicio"))
            if uid not in liberadas:
                continue
            alertas = _variantes(t, "variantes_alerta")
            formas = [t["original"], t["traducao"], *_variantes(t, "variantes_aceitas"), *alertas]
            termos.append(dict(id=t["id"], visivel_apos=uid, original=t["original"],
                               traducao=t["traducao"], formas=formas, variantes_alerta=alertas,
                               linha=t["id"]))
            if t.get("nota"):
                notas.append(dict(visivel_apos=uid, texto=t["nota"], id=t["id"]))
        for v in vozes.values():
            if not visivel(v):
                continue
            for e in v.get("exemplos", []):
                if (e["estado"] == "confirmada" and e["edicao"] == edicao
                        and e["unidade"] in liberadas and visivel(e)):
                    grupos.setdefault(v["nome"], []).append(
                        (e["unidade"], e["traducao"], e["referencia"], None, None))
        return grupos, termos, notas

    return consultar(raiz, dict(dados, unidades=recorte), alvo, busca, limite,
                     linhas=linhas_texto, referencias=referencias, guias=["AGENTS.md", "LINKS.md"])


def retomar(raiz, dados, alvo=None):
    from .roteiro import aprovada, eventos_atuais, lacunas, pendentes
    from .validacao import verificar_projeto

    status, achados = verificar_projeto(dados, raiz, unidade=alvo)
    unidades = {u["id"]: u for u in dados["unidades"]}
    for item in status["unidades"]:
        cap = unidades[item["id"]]
        item["lacunas_evidencias"] = lacunas(cap, item)
        item["erros_estrutura"] = [a.codigo for a in achados
                                   if a.gravidade == "erro" and a.unidade == item["id"]]
        item["etapas_a_rever"] = pendentes(item)
        item["aprovada_edicao_trabalho"] = aprovada(item)
        if alvo:
            item["registros_por_etapa"] = eventos_atuais(cap)
            item["fontes"] = cap["fontes"]
            item["pendencias"] = [o for o in dados.get("ocorrencias", [])
                                  if o["id"] in item["bloqueios"]]
    return dict(checklist=checklist(), unidades=status["unidades"],
                aprovadas=sum(u["aprovada_edicao_trabalho"] for u in status["unidades"]))
