"""Consulta somente de leitura com limites narrativos por unidade."""
import re
from functools import lru_cache
from hashlib import sha256
from unicodedata import normalize

from .arquivos import hashes_texto, ler_json
from .epub import caminho_registro
from .editorial import ATIVOS, _aplicavel, _variantes
from .memoria import _fichas, validar_filtros
from .registro import indice_unico, lista, validar_registro
from .roteiro import checklist


def padrao_busca(termo):
    # Evita confundir nomes curtos como Rem com terminações verbais.
    literal = re.escape(normalize("NFC", termo).casefold())
    if re.fullmatch(r"[a-z]+", literal):
        literal = r"(?<!\w)" + literal + r"(?!\w)"
    return re.compile(literal)


def _cena_visivel(cena, permitidos, ciclo, ponto_de_vista, conhecimento):
    """Na fase independente, nenhum saber vinculado pode depender de uma unidade futura."""
    def preenchido(item, chaves):
        return all(isinstance(item.get(k), str) and item[k].strip() for k in chaves)

    if not preenchido(cena, ("id", "ciclo", "ponto_de_vista", "acontecimento")):
        return False
    if type(cena.get("ordem_interna")) is not int or cena["ordem_interna"] < 1:
        return False
    if ciclo and (cena["ciclo"] != ciclo or cena["ponto_de_vista"] != ponto_de_vista):
        return False
    saberes = cena.get("conhecimento")
    if not isinstance(saberes, list) or any(
            not preenchido(s, ("personagem", "ciclo")) or s.get("visivel_apos") not in permitidos
            for s in saberes):
        return False
    return not conhecimento or any(s["personagem"] == conhecimento and s["ciclo"] == ciclo for s in saberes)


def memoria_anterior(raiz, dados, visiveis, contem, *, ciclo=None, ponto_de_vista=None, conhecimento=None,
                     cenas=None, falhas=None):
    config = dados.get("convencoes", {}).get("memoria")
    if not config:
        return
    registro = ler_json(caminho_registro(raiz, config["segmentos"]))
    if "obra" not in registro and "versao" not in registro:
        return  # Uma memória sem identificação narrativa não é uma fonte para a fase cega.
    if (not registro.get("obra") or not registro.get("versao")
            or registro["obra"] != dados.get("obra") or registro["versao"] != dados.get("versao")):
        raise ValueError("Memória de outra obra ou versão")
    if type(registro.get("schema")) is not int or registro["schema"] != 1:
        raise ValueError("Use o schema 1 no registro de segmentos.")
    permitidos = {uid for uid, unidade in visiveis.items()
                  if (unidade.get("edicao") or dados["versao"]) == registro["versao"]
                  and uid not in config.get("excluir_unidades", [])}
    termos, vozes = _fichas(dados, raiz)

    @lru_cache(maxsize=8)
    def versao_salva(uid):
        bruto = caminho_registro(raiz, visiveis[uid]["arquivo"]).read_bytes()
        texto = bruto.decode("utf-8-sig").replace("\r\n", "\n")
        return texto, sha256(texto.encode()).hexdigest(), hashes_texto(bruto)

    def liberada(ficha, unidade):
        return (ficha.get("indexar", True) is True and ficha.get("visivel_apos") in permitidos
                and _aplicavel(ficha, unidade, registro["versao"]))

    for s in indice_unico(registro["segmentos"], "segmentos").values():
        if s.get("indexar", True) is not True or not s.get("continuidade"):
            continue
        if s["unidade"] not in permitidos:
            continue
        unidade = visiveis[s["unidade"]]
        cena = s["continuidade"]
        if cenas is not None and (cena.get("id") not in cenas or s.get("historica", False) is not False
                                  or not s.get("visivel_apos")):
            continue
        if not liberada(s, unidade) or not _cena_visivel(cena, permitidos, ciclo, ponto_de_vista, conhecimento):
            continue
        if cenas is not None and any(not all((termos.get(t, {}).get(k) or "").strip()
                                             for k in ("original", "traducao")) for t in s.get("termos", [])):
            continue
        if any(termos.get(t, {}).get("estado") not in ATIVOS or not liberada(termos[t], unidade)
               for t in s.get("termos", [])):
            continue
        if "voz" in s:
            voz = vozes.get(s["voz"]["id"], {})
            exemplo = next((e for e in voz.get("exemplos", []) if e["id"] == s["voz"]["exemplo"]), {})
            if cenas is not None and not all((exemplo.get(k) or "").strip() for k in ("original", "referencia")):
                continue
            if (not liberada(voz, unidade) or not liberada(exemplo, unidade)
                    or exemplo.get("estado") != "confirmada" or exemplo.get("edicao") != registro["versao"]
                    or exemplo.get("unidade") != s["unidade"] or exemplo.get("traducao") != s["traducao"]):
                continue
        if not (s.get("referencia") or "").strip() or not (s.get("traducao") or "").strip():
            continue
        if not contem(" ".join(str(s.get(k, "")) for k in ("traducao", "original", "cena"))):
            continue
        try:
            texto, observado, hashes = versao_salva(s["unidade"])
        except FileNotFoundError:
            if falhas is None:
                raise
            falhas.add(s["id"])
            continue
        if (s["traducao"].replace("\r\n", "\n") not in texto or s.get("hash_observado", observado) != observado
                or (s.get("hash_texto") is not None and s["hash_texto"] not in hashes)
                or (cenas is not None and not s.get("hash_texto"))):
            if falhas is not None:
                falhas.add(s["id"])
                continue
            raise ValueError(f"Confira a memória divergente em {s['id']}")
        trecho = {k: s.get(k) for k in
                  ("id", "unidade", "cena", "original", "traducao", "historica", "referencia")}
        if ciclo:
            trecho.update(ciclo=cena["ciclo"], ponto_de_vista=cena["ponto_de_vista"])
        yield trecho


RELACOES = {"evento", "efeito", "identidade", "conhecimento", "voz", "promessa", "revelacao"}


def validar_tarefa(tarefa, obra, edicao, alvo):
    campos = {"obra", "edicao", "antes", "ciclo", "ponto_de_vista", "personagem"}
    if (set(tarefa) != campos | {"schema", "cenas", "origens", "relacoes"}
            or type(tarefa["schema"]) is not int or tarefa["schema"] != 1
            or any(not isinstance(tarefa[k], str) or not tarefa[k].strip() for k in campos)
            or (tarefa["obra"], tarefa["edicao"], tarefa["antes"]) != (obra, edicao, alvo)):
        raise ValueError("Limite de tarefa inválido")
    for campo in ("cenas", "origens"):
        ids = tarefa[campo]
        if not isinstance(ids, list) or not ids or any(not isinstance(i, str) or not i.strip() for i in ids):
            raise ValueError("Seleção ausente")
    if not isinstance(tarefa["relacoes"], list):
        raise ValueError("Relações inválidas")
    for aresta in tarefa["relacoes"]:
        if (set(aresta) != {"tipo", "de", "para"} or aresta["tipo"] not in RELACOES
                or any(not isinstance(aresta[k], str) or not aresta[k].strip() for k in ("de", "para"))):
            raise ValueError("Relação inválida")


def selecionar(tarefa, nos, limite):
    arestas = {}
    for link in tarefa["relacoes"]:
        a, b = link["de"], link["para"]
        if a in nos and b in nos:
            arestas.setdefault(a, set()).add(b)
    camada = set(tarefa["origens"]).intersection(nos)
    vistos = set()
    trechos = []
    while camada and len(trechos) < limite:
        vistos.update(camada)
        for sid in sorted(camada, key=lambda i: (-nos[i][0], i)):
            trechos.append(nos[sid][1])
            if len(trechos) == limite:
                break
        camada = {b for a in camada for b in arestas.get(a, ())} - vistos
    if not trechos:
        raise ValueError("Sem evidências autorizadas")
    return dict(schema=1, trechos=trechos, incompleto=not vistos.issuperset(tarefa["origens"])
                or bool(camada) or len(vistos) > limite)


def pacote_tarefa(raiz, dados, alvo, tarefa, limite):
    """Filtre antes de percorrer relações. Nunca envie o registro nem o plano ao leitor."""
    unidades, _, _ = validar_registro(dados, raiz)
    if ("nova" in unidades or alvo != "nova" and alvo not in unidades or not 1 <= limite <= 100):
        raise ValueError("Alvo ou limite inválido")
    versao = dados.get("versao")
    edicao = unidades.get(alvo, {}).get("edicao") or versao
    validar_tarefa(tarefa, dados["obra"], edicao, alvo)
    corte = unidades.get(alvo, {}).get("ordem")
    anteriores = {k: u for k, u in unidades.items() if (corte is None or u["ordem"] < corte)
                  and (u.get("edicao") or versao) == edicao}
    falhas = set()
    pistas = memoria_anterior(raiz, dict(dados, versao=edicao), anteriores, lambda _: True,
                              ciclo=tarefa["ciclo"], ponto_de_vista=tarefa["ponto_de_vista"],
                              conhecimento=tarefa["personagem"], cenas=set(tarefa["cenas"]), falhas=falhas)
    nos = {s["id"]: (anteriores[s["unidade"]]["ordem"], s["traducao"]) for s in pistas}
    pacote = selecionar(tarefa, nos, limite)
    pacote["incompleto"] |= bool(falhas)
    return pacote


def consultar(raiz, dados, alvo, busca="", limite=5, *, linhas, referencias, guias,
              roteiro=checklist, formatar=dict, ciclo=None, ponto_de_vista=None, conhecimento=None,
              identificar_vozes=False):
    """O adaptador fornece vozes, termos e notas datados, sem ler o texto alvo."""
    if limite < 1:
        raise ValueError("Use limite positivo")
    validar_filtros(ciclo, ponto_de_vista, conhecimento, independente=True)
    caps = sorted(dados["unidades"], key=lambda u: u["ordem"])
    versao = dados.get("versao")
    edicao = next((u.get("edicao") for u in caps if u["id"] == alvo), None) or versao
    caps = [u for u in caps if (u.get("edicao") or versao) == edicao]
    ids = [c["id"] for c in caps]
    if alvo not in ids and alvo != "nova":
        raise ValueError("Unidade desconhecida")
    ordem = {uid: i for i, uid in enumerate(ids)}
    pos = len(ids) if alvo == "nova" else ordem[alvo]
    config = dados.get("convencoes", {}).get("memoria", {})
    excluidas = set(lista(config.get("excluir_unidades", []), "excluir_unidades"))
    if excluidas.difference(u["id"] for u in dados["unidades"]):
        raise ValueError("A política de exclusão contém unidades desconhecidas.")
    anteriores = [u for u in caps[:pos] if u["id"] not in excluidas]
    saida = dict(unidade=alvo, fontes=None if alvo == "nova" else caps[pos]["fontes"],
                 ate=anteriores[-1]["id"] if anteriores else None,
                 consultar=guias)
    if alvo == "nova":
        saida["aviso"] = "Confirme a sequência e as fontes em LINKS.md antes de traduzir."
    if not busca:
        saida["checklist"] = roteiro()
        saida["limite"] = ("Use somente contexto anterior na fase cega. Não execute retomar "
                           "ou conferir para o alvo até encerrar essa fase.")
    if ciclo:
        saida["filtro"] = dict(ciclo=ciclo, ponto_de_vista=ponto_de_vista, conhecimento=conhecimento)
        saida["memoria"] = dict(total=0, exemplos=[])
    if not anteriores:
        return saida
    visiveis = {c["id"]: c for c in anteriores}
    termo = normalize("NFC", busca.strip()).casefold()
    padrao = padrao_busca(termo)

    def contem(texto):
        return padrao.search(normalize("NFC", texto).casefold())

    memoria = sorted(memoria_anterior(raiz, dados, visiveis, contem, ciclo=ciclo,
                                      ponto_de_vista=ponto_de_vista, conhecimento=conhecimento),
                     key=lambda s: -ordem[s["unidade"]])
    saida["memoria"] = dict(total=len(memoria), exemplos=memoria[:limite])
    if ciclo:
        # Fontes sem classificação de cena não demonstram conhecimento da personagem.
        return saida

    saida["transicao"] = linhas(raiz, anteriores[-1])[-6:]
    amostra = normalize("NFC", " ".join(s for _, s in saida["transicao"])).casefold()
    grupos, entradas, notas_datadas = referencias(saida["ate"])
    vozes = []
    for nome, itens in grupos.items():
        for uid, nota, origem, voz_id, exemplo_id in itens:
            chaves = (voz_id, exemplo_id) if identificar_vozes else ()
            if uid not in visiveis:
                continue
            if termo:
                incluir = contem(nome + " " + nota) or any(termo == chave.casefold() for chave in chaves)
            else:
                incluir = padrao_busca(nome).search(amostra)
            if incluir:
                vozes.append((ordem[uid], (nome, uid, origem, nota), chaves))
    vozes.sort(key=lambda v: -v[0])
    saida["vozes"] = dict(total=len(vozes), exemplos=[v[1] for v in vozes[:limite]])
    if identificar_vozes:
        saida["vozes"]["identificadores"] = [dict(voz=v, exemplo=e) for _, _, (v, e) in vozes[:limite]]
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
    trechos = []
    if termo:
        for cap in reversed(anteriores):
            for n, texto in linhas(raiz, cap):
                if contem(texto):
                    trechos.append((cap["id"], n, texto))
    saida["capitulos"] = dict(total=len(trechos), exemplos=trechos[:limite])
    return saida


def linhas_texto(raiz, cap):
    arquivo = caminho_registro(raiz, cap["arquivo"])
    return [(n, s) for n, s in enumerate(arquivo.read_text("utf-8-sig").splitlines(), 1)
            if s.strip() and not s.startswith(("#", "[^", "!["))]


def preparar(raiz, dados, alvo, busca="", limite=5, *, ciclo=None, ponto_de_vista=None, conhecimento=None):
    unidades, _, _ = validar_registro(dados, raiz)
    if "nova" in unidades:
        raise ValueError("O identificador nova é reservado à preparação após o acervo.")
    versao = dados.get("versao")
    edicao = unidades.get(alvo, {}).get("edicao") or versao
    recorte = [u for u in unidades.values() if (u.get("edicao") or versao) == edicao]
    por_ordem = {u["ordem"]: u["id"] for u in recorte}
    divergencias = []

    @lru_cache(maxsize=8)
    def salvo(uid):
        return caminho_registro(raiz, unidades[uid]["arquivo"]).read_text("utf-8-sig")

    def referencias(ate):
        anterior = unidades[ate]
        destino = unidades.get(alvo) or dict(anterior, ordem=max(por_ordem) + 1)
        grupos, termos, notas = {}, [], []
        excluidas = dados.get("convencoes", {}).get("memoria", {}).get("excluir_unidades", [])
        liberadas = {u["id"] for u in recorte if u["ordem"] <= anterior["ordem"]} - set(excluidas)

        def visivel(item, unidade):
            return (item.get("indexar", True) is True and _aplicavel(item, unidade, versao)
                    and ("visivel_apos" not in item or item["visivel_apos"] in liberadas))

        gl, vozes = _fichas(dados, raiz)
        for t in gl.values():
            if not visivel(t, destino) or t["estado"] not in ATIVOS:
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
            for e in v.get("exemplos", []):
                if (e["estado"] == "confirmada" and e["edicao"] == edicao
                        and e["unidade"] in liberadas and visivel(v, unidades[e["unidade"]])
                        and visivel(e, unidades[e["unidade"]])):
                    if e["traducao"].replace("\r\n", "\n") not in salvo(e["unidade"]):
                        divergencias.append(dict(voz=v["id"], exemplo=e["id"], unidade=e["unidade"]))
                        continue
                    grupos.setdefault(v["nome"], []).append(
                        (e["unidade"], e["traducao"], e["referencia"], v["id"], e["id"]))
        return grupos, termos, notas

    resultado = consultar(raiz, dados, alvo, busca, limite, linhas=linhas_texto, referencias=referencias,
                          guias=["AGENTS.md", "LINKS.md"], identificar_vozes=True,
                          ciclo=ciclo, ponto_de_vista=ponto_de_vista, conhecimento=conhecimento)
    if divergencias:
        resultado["vozes"]["exemplos_divergentes"] = divergencias
    return resultado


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
