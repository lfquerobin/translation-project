"""Índice SQLite local e descartável de segmentos com procedência editorial."""

from contextlib import closing
from hashlib import sha256
import re
import sqlite3
import unicodedata

from .arquivos import hashes_texto, json_texto, ler_json
from .editorial import ATIVOS, _aplicavel, _padrao, _variantes, abrir_editorial, validar_glossario, validar_vozes
from .epub import caminho_registro
from .registro import calcular_status, indice_unico, lista, objeto, texto, validar_hash


INDICE = ".traducao/memoria.sqlite3"
VERSAO = 1
PALAVRAS = re.compile(r"[^\W_]+")


def _normalizar(valor):
    return unicodedata.normalize("NFC", valor).casefold()


def _fichas(dados, raiz):
    glossario = abrir_editorial(dados, raiz, "glossario")
    vozes = abrir_editorial(dados, raiz, "vozes")
    return (validar_glossario(glossario) if glossario else {},
            validar_vozes(vozes, dados) if vozes else {})


def _narrativa(entrada, item, unidade, unidades, fichas, excluidas):
    """O conjunto excerto + fichas só fica disponível no último limite declarado."""
    termos, vozes = fichas
    versao = entrada["versao"]

    def liberar(ficha):
        limite = ficha.get("visivel_apos")
        if not limite or limite in excluidas or ficha.get("indexar", True) is not True:
            return False
        if limite not in unidades or not _aplicavel(ficha, unidade, versao):
            raise ValueError("Ficha incompatível com a unidade ou a edição.")
        if (unidades[limite].get("edicao") or versao) != versao:
            raise ValueError("Revelação de outra edição.")
        entrada["ordem_visivel"] = max(entrada["ordem_visivel"], unidades[limite]["ordem"])
        return True

    c = objeto(item["continuidade"], "continuidade")
    campos = ("id", "ciclo", "acontecimento", "ponto_de_vista")
    entrada["continuidade"] = {k: texto(c.get(k), k) for k in campos}
    texto(entrada["cena"], "cena")
    if type(c.get("ordem_interna")) is not int or c["ordem_interna"] < 1:
        raise ValueError("Ordem interna inválida.")
    entrada["continuidade"]["ordem_interna"] = c["ordem_interna"]
    entrada["_saberes"] = []
    for saber in lista(c.get("conhecimento"), "conhecimento"):
        saber = objeto(saber, "saber")
        limite = texto(saber.get("visivel_apos"), "saber.visivel_apos")
        if limite not in unidades or (unidades[limite].get("edicao") or versao) != versao:
            raise ValueError("Limite de conhecimento incompatível.")
        if limite not in excluidas:
            entrada["_saberes"].append((texto(saber.get("personagem"), "personagem"),
                                        texto(saber.get("ciclo"), "ciclo"), unidades[limite]["ordem"]))
    entrada["decisoes"] = []
    for chave in entrada["termos"]:
        if chave not in termos:
            raise ValueError("Termo desconhecido na memória.")
        termo = termos[chave]
        if termo["estado"] not in ATIVOS or not liberar(termo):
            return False
        entrada["decisoes"].append({k: termo.get(k) for k in ("id", "original", "traducao", "estado", "contexto")})
    if "voz" in item:
        link = objeto(item["voz"], "voz")
        voz = vozes.get(link.get("id"))
        if not voz:
            raise ValueError("Voz desconhecida na memória.")
        ex = next((e for e in voz.get("exemplos", []) if e["id"] == link.get("exemplo")), None)
        if ex and ex["estado"] != "confirmada":
            return False
        if not ex or ex.get("unidade") != unidade["id"] or ex.get("traducao") != entrada["traducao"]:
            raise ValueError("Exemplo de voz incompatível com o segmento.")
        if not liberar(voz) or not liberar(ex):
            return False
        entrada["voz"] = {"id": voz["id"], "nome": voz["nome"], "exemplo": ex["id"],
                          "estado": ex["estado"], "situacao": ex.get("situacao"),
                          "interlocutor": ex.get("interlocutor")}
    if "retomada" in item:
        r = objeto(item["retomada"], "retomada")
        if r.get("tipo") not in ("identica", "variacao_deliberada", "semelhanca_nao_confirmada"):
            raise ValueError("Tipo de retomada inválido.")
        entrada["_relacao"] = {"origem": texto(r.get("origem"), "origem"), "tipo": r["tipo"]}
    entrada.pop("arquivo")
    entrada.pop("alinhamento")
    return True


def _segmentos(dados, raiz):
    config = objeto(dados.get("convencoes", {}).get("memoria"), "convencoes.memoria")
    nome = texto(config.get("segmentos"), "convencoes.memoria.segmentos")
    registro = objeto(ler_json(caminho_registro(raiz, nome)), "segmentos")
    if type(registro.get("schema")) is not int or registro["schema"] != 1:
        raise ValueError("Use o schema 1 no registro de segmentos.")
    obra = texto(dados.get("obra"), "obra")
    excluidas = set(lista(config.get("excluir_unidades", []), "excluir_unidades"))
    estados = {u["id"]: u for u in calcular_status(dados, raiz)["unidades"]}
    unidades = {u["id"]: u for u in dados["unidades"]}
    if excluidas - unidades.keys():
        raise ValueError("A política de exclusão contém unidades desconhecidas.")
    entradas = {}
    textos_salvos = {}
    itens = indice_unico(registro.get("segmentos"), "segmentos")
    narrativa = "obra" in registro or "versao" in registro or any(
        {"continuidade", "voz", "retomada", "hash_observado"} & i.keys() for i in itens.values()
    )
    if narrativa:
        if registro.get("obra") != obra or registro.get("versao") != dados.get("versao"):
            raise ValueError("Memória de outra obra ou versão.")
        fichas = _fichas(dados, raiz)
        indice_unico([i["continuidade"] for i in itens.values() if "continuidade" in i], "continuidade")
    for item in itens.values():
        id_unidade = texto(item.get("unidade"), "segmento.unidade")
        if id_unidade not in unidades:
            raise ValueError(f"Unidade desconhecida no segmento {item['id']}: {id_unidade}")
        if type(item.get("indexar", True)) is not bool:
            raise ValueError(f"indexar precisa ser booleano no segmento {item['id']}.")
        if id_unidade in excluidas or not item.get("indexar", True):
            continue
        unidade = unidades[id_unidade]
        estado = estados[id_unidade]
        versao = texto(unidade.get("edicao") or dados.get("versao"), "versao")
        if narrativa and (not item.get("continuidade") or not item.get("visivel_apos")
                          or versao != registro["versao"] or item["visivel_apos"] in excluidas):
            continue
        limite = item.get("visivel_apos", id_unidade)
        if limite not in unidades:
            raise ValueError(f"Limite narrativo desconhecido no segmento {item['id']}.")
        if (unidades[limite].get("edicao") or dados.get("versao")) != versao:
            raise ValueError(f"Limite narrativo de outra edição no segmento {item['id']}.")
        ordem_visivel = max(unidade["ordem"], unidades[limite]["ordem"])
        original = item.get("original")
        intermediaria = item.get("intermediaria")
        if original is not None:
            texto(original, "segmento.original")
        if intermediaria is not None:
            texto(intermediaria, "segmento.intermediaria")
        traducao = texto(item.get("traducao"), "segmento.traducao")
        referencia = texto(item.get("referencia"), "segmento.referencia")
        hash_atestado = item.get("hash_texto")
        if hash_atestado is not None:
            validar_hash(hash_atestado, "segmento.hash_texto")
        campos_contexto = ("contexto", "interlocutor", "cena")
        for campo in campos_contexto:
            if item.get(campo) is not None:
                texto(item[campo], f"segmento.{campo}")
        falante = item.get("falante")
        if falante is not None:
            falante = objeto(falante, "segmento.falante")
            if falante.get("estado") not in {"confirmado", "incerto", "anonimo"}:
                raise ValueError(f"Estado de falante inválido no segmento {item['id']}.")
            if falante["estado"] == "confirmado":
                texto(falante.get("id"), "segmento.falante.id")
        termos = [texto(termo, "segmento.termos") for termo in lista(item.get("termos", []), "segmento.termos")]
        alinhamento = item.get("alinhamento")
        if alinhamento is not None:
            alinhamento = objeto(alinhamento, "segmento.alinhamento")
            for lado in ("origem", "destino"):
                ids = lista(alinhamento.get(lado), f"segmento.alinhamento.{lado}")
                if not ids or any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
                    raise ValueError(f"IDs de alinhamento inválidos no segmento {item['id']}.")
        if id_unidade not in textos_salvos:
            arquivo = caminho_registro(raiz, unidade["arquivo"])
            if arquivo.is_file():
                bruto = arquivo.read_bytes()
                salvo = bruto.replace(b"\r\n", b"\n").decode("utf-8-sig")
                textos_salvos[id_unidade] = salvo, hashes_texto(bruto)
            else:
                textos_salvos[id_unidade] = "", ()
        salvo, hashes = textos_salvos[id_unidade]
        avisos = []
        status = "em_trabalho"
        if not hash_atestado:
            avisos.append("sem_hash_de_revisao")
        if hash_atestado and hash_atestado not in hashes:
            status = "desatualizada"
            avisos.append("hash_divergente")
        if traducao.replace("\r\n", "\n") not in salvo:
            avisos.append("trecho_ausente")
        elif not avisos and estado["estado"] == "revisada_edicao_trabalho":
            status = "revisada_edicao_trabalho"
        if "hash_observado" in item:
            validar_hash(item["hash_observado"], "hash_observado")
            if sha256(salvo.encode()).hexdigest() != item["hash_observado"]:
                avisos.append("texto_alterado")
        if item.get("historica"):
            avisos.append("evidencia_historica")
        if avisos and status != "desatualizada":
            status = "em_trabalho"
        entrada = {
            "avisos": avisos, "id": item["id"], "unidade": id_unidade, "ordem": unidade["ordem"], "ordem_visivel": ordem_visivel,
            "arquivo": unidade["arquivo"], "obra": obra, "versao": versao, "estado": status,
            "fidelidade_original": estado["revisoes"]["fidelidade_original"]["estado"],
            "hash_texto": estado["hash_texto"], "referencia": referencia, "original": original,
            "intermediaria": intermediaria, "traducao": traducao,
            **{campo: item.get(campo) for campo in campos_contexto},
            "falante": falante, "termos": termos, "alinhamento": alinhamento,
        }
        if narrativa:
            if not _narrativa(entrada, item, unidade, unidades, fichas, excluidas):
                continue
            # URLs e caminhos podem conter títulos ainda não classificados.
            entrada["edicao_trabalho"] = unidade.get("edicao_trabalho")
            entrada["fontes"] = {k: sha256(json_texto(f).encode()).hexdigest()
                                 for k, f in unidade["fontes"].items() if f}
            if falante:
                entrada["falante"] = {"estado": falante["estado"]}
                if falante["estado"] == "confirmado":
                    entrada["falante"]["id"] = falante["id"]
            if rel := entrada.get("_relacao"):
                origem = itens.get(rel["origem"])
                if not origem or unidades[origem["unidade"]]["ordem"] > unidade["ordem"] or origem == item:
                    raise ValueError("Origem de retomada inválida.")
                if rel["tipo"] == "identica" and origem["traducao"] != traducao:
                    raise ValueError("Retomada idêntica com redações diferentes.")
        combinado = " ".join(v for v in (original, intermediaria, traducao, *(item.get(c) for c in campos_contexto)) if v)
        # Os itens aprovados são recalculados na busca. Um índice obsoleto nunca atesta aprovação.
        digest = sha256(json_texto(entrada).encode("utf-8")).hexdigest()
        entradas[item["id"]] = (entrada, _normalizar(combinado), digest)
    return entradas, unidades, obra


def _conexao(caminho, *, leitura=False):
    if leitura and not caminho.is_file():
        raise ValueError("O índice local ainda não existe. Execute memoria atualizar --aplicar.")
    if caminho.is_symlink():
        raise ValueError("O índice não pode ser um link simbólico.")
    uri = caminho.as_uri() + ("?mode=ro" if leitura else "?mode=rwc")
    conexao = sqlite3.connect(uri, uri=True)
    conexao.execute("PRAGMA trusted_schema=OFF")
    return closing(conexao)


def _tem_tabela(db, nome):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (nome,)).fetchone() is not None


def _fts_pendente(db):
    return _tem_tabela(db, "estado_fts") and db.execute("SELECT 1 FROM estado_fts").fetchone() is not None


def _executar_fts(db, sql):
    try:
        db.execute(sql)
    except sqlite3.OperationalError as erro:
        if str(erro) != "no such module: fts5":
            raise
        return False
    return True


def _preparar(db):
    versao = db.execute("PRAGMA user_version").fetchone()[0]
    if versao == 0 and not db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone():
        db.execute("""CREATE TABLE segmentos(
            id TEXT PRIMARY KEY, obra TEXT, versao TEXT, ordem_visivel INTEGER,
            estado TEXT, busca TEXT, digest TEXT
        )""")
        db.execute(f"PRAGMA user_version={VERSAO}")
    elif versao != VERSAO:
        raise ValueError("O arquivo existente não é um índice de memória compatível.")
    db.execute("CREATE TABLE IF NOT EXISTS estado_fts (pendente INTEGER PRIMARY KEY)")


def _preparar_fts(db, habilitado):
    existe = _tem_tabela(db, "busca_fts")
    if not habilitado:
        return False, False
    if not existe:
        criado = _executar_fts(
            db, "CREATE VIRTUAL TABLE busca_fts USING fts5(id UNINDEXED, busca, tokenize='unicode61 remove_diacritics 0')",
        )
        return criado, criado
    if not _executar_fts(db, "SELECT rowid FROM busca_fts LIMIT 0"):
        return False, False
    return True, _fts_pendente(db)


def atualizar(dados, raiz, *, aplicar=False, reconstruir=False, sem_fts=False):
    entradas, _, _ = _segmentos(dados, raiz)
    caminho = caminho_registro(raiz, INDICE)
    if not aplicar:
        return {"aplicado": False, "segmentos_elegiveis": len(entradas), "indice": INDICE}
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with _conexao(caminho) as db, db:
        db.execute("BEGIN IMMEDIATE")
        _preparar(db)
        fts, repovoar = _preparar_fts(db, not sem_fts)
        existentes = dict(db.execute("SELECT id, digest FROM segmentos"))
        remover = set(existentes) - entradas.keys()
        mudar = {id for id, (_, _, digest) in entradas.items() if reconstruir or existentes.get(id) != digest}
        if fts and repovoar:
            db.execute("DELETE FROM busca_fts")
        elif fts:
            for id in sorted(remover | mudar):
                db.execute("DELETE FROM busca_fts WHERE id=?", (id,))
        db.executemany("DELETE FROM segmentos WHERE id=?", [(id,) for id in sorted(remover)])
        for id in sorted(mudar):
            entrada, busca, digest = entradas[id]
            db.execute("INSERT OR REPLACE INTO segmentos VALUES(?, ?, ?, ?, ?, ?, ?)", (
                id, entrada["obra"], entrada["versao"], entrada["ordem_visivel"], entrada["estado"], busca, digest,
            ))
        if fts:
            ids_fts = entradas if repovoar else mudar
            db.executemany("INSERT INTO busca_fts VALUES(?, ?)", [(id, entradas[id][1]) for id in sorted(ids_fts)])
            db.execute("DELETE FROM estado_fts")
        elif (mudar or remover) and _tem_tabela(db, "busca_fts"):
            db.execute("INSERT OR IGNORE INTO estado_fts VALUES(1)")
    return {"aplicado": True, "segmentos_elegiveis": len(entradas), "atualizados": len(mudar),
            "removidos": len(remover), "fts": fts and not sem_fts, "indice": INDICE}


def _impacto(dados, raiz, consulta, unidades, versao, ordem):
    """Restringe a procura de formas aos excertos já liberados pela consulta."""
    registro = abrir_editorial(dados, raiz, "glossario")
    termo = validar_glossario(registro).get(consulta) if registro else None
    if not termo or termo.get("indexar", True) is not True:
        return None
    limite = termo.get("visivel_apos")
    if limite not in unidades or limite in dados["convencoes"]["memoria"].get("excluir_unidades", []):
        return None
    if unidades[limite]["ordem"] > ordem or (unidades[limite].get("edicao") or dados["versao"]) != versao:
        return None
    formas = [termo["traducao"], *_variantes(termo, "variantes_aceitas"), *_variantes(termo, "variantes_alerta")]
    formas.extend(e["forma_anterior"] for e in termo.get("historico", []) if "forma_anterior" in e)
    padrao = _padrao(formas, termo.get("sensivel_caixa", False))
    return lambda e: ("continuidade" in e and _aplicavel(termo, unidades[e["unidade"]], versao)
                      and padrao.search(e["traducao"]))


def _corresponde(entrada, tipo, consulta, impacto):
    if tipo == "retomada":
        return entrada["id"] == consulta or entrada.get("_relacao", {}).get("origem") == consulta
    if tipo == "termo":
        return consulta in entrada["termos"] or (impacto and impacto(entrada))
    if tipo == "personagem":
        voz = entrada.get("voz", {})
        falante = entrada.get("falante") or {}
        return (consulta == voz.get("id") or
                consulta == entrada.get("continuidade", {}).get("ponto_de_vista") or
                (falante.get("estado") == "confirmado" and consulta == falante.get("id")))
    if tipo == "frase":
        return _normalizar(consulta) in _normalizar(entrada["traducao"])
    return True


def validar_filtros(ciclo, ponto_de_vista, conhecimento, *, independente=False):
    for nome, valor in (("--ciclo", ciclo), ("--ponto-de-vista", ponto_de_vista), ("--conhecimento", conhecimento)):
        if valor is not None:
            texto(valor, nome)
    if independente and (ciclo or ponto_de_vista or conhecimento) and not (ciclo and ponto_de_vista):
        raise ValueError("Na preparação independente, use --ciclo e --ponto-de-vista juntos.")
    if bool(ciclo) != bool(conhecimento or ponto_de_vista):
        raise ValueError("Combine --ciclo com --conhecimento ou --ponto-de-vista.")


def buscar(dados, raiz, consulta, *, obra, versao, ate, futuro=False, trabalho=False, limite=10, sem_fts=False,
           tipo="texto", conhecimento=None, ciclo=None, ponto_de_vista=None):
    if tipo not in ("texto", "frase", "termo", "personagem", "retomada"):
        raise ValueError("Tipo de busca desconhecido.")
    validar_filtros(ciclo, ponto_de_vista, conhecimento)
    entradas, unidades, obra_atual = _segmentos(dados, raiz)
    texto(versao, "versao")
    if obra != obra_atual or ate not in unidades:
        raise ValueError("Informe a obra exata e uma unidade cadastrada como limite narrativo.")
    edicao_limite = unidades[ate].get("edicao") or dados.get("versao")
    if edicao_limite != versao:
        raise ValueError("O limite narrativo precisa pertencer à versão consultada.")
    termos = list(dict.fromkeys(PALAVRAS.findall(_normalizar(consulta))))
    if not termos or len(termos) > 20 or not 1 <= limite <= 20:
        raise ValueError("Use entre 1 e 20 termos de busca e limite de 1 a 20 resultados.")
    ordem = max(u["ordem"] for u in unidades.values()) if futuro else unidades[ate]["ordem"]
    filtro = """s.obra=? AND s.versao=? AND s.ordem_visivel<=? AND
                (s.estado='revisada_edicao_trabalho' OR (? AND s.estado IN ('em_trabalho','desatualizada')))"""
    valores = (obra, versao, ordem, trabalho)
    caminho = caminho_registro(raiz, INDICE)
    with _conexao(caminho, leitura=True) as db:
        if db.execute("PRAGMA user_version").fetchone()[0] != VERSAO:
            raise ValueError("O índice tem um formato incompatível.")
        fts = (not sem_fts and _tem_tabela(db, "busca_fts") and not _fts_pendente(db)
               and _executar_fts(db, "SELECT rowid FROM busca_fts LIMIT 0"))
        encontrados = []
        if tipo != "texto":
            encontrados = db.execute(
                f"SELECT s.id, s.digest FROM segmentos s WHERE {filtro} ORDER BY s.id", valores,
            ).fetchall()
        elif fts:
            expressao = " AND ".join(f'"{t}"' for t in termos)
            encontrados = db.execute(
                f"""SELECT s.id, s.digest FROM busca_fts JOIN segmentos s ON busca_fts.id=s.id
                    WHERE {filtro} AND busca_fts MATCH ? ORDER BY rank, s.id""", (*valores, expressao),
            ).fetchall()
        if not encontrados and tipo == "texto":
            trechos = " AND ".join("instr(s.busca, ?) > 0" for _ in termos)
            encontrados = db.execute(
                f"SELECT s.id, s.digest FROM segmentos s WHERE {filtro} AND {trechos} ORDER BY s.id",
                (*valores, *termos),
            ).fetchall()
    impacto = _impacto(dados, raiz, consulta, unidades, versao, ordem) if tipo == "termo" else None
    visiveis = {}
    pendente = False
    for id, digest in encontrados:
        if id not in entradas:
            continue
        entrada = entradas[id][0]
        if (entrada["versao"] != versao or entrada["obra"] != obra or entrada["ordem_visivel"] > ordem):
            continue
        cena = entrada.get("continuidade", {})
        if ponto_de_vista and (cena.get("ciclo") != ciclo or cena.get("ponto_de_vista") != ponto_de_vista):
            continue
        if conhecimento and not any(p == conhecimento and c == ciclo and o <= ordem
                                    for p, c, o in entrada.get("_saberes", [])):
            continue
        if not _corresponde(entrada, tipo, consulta, impacto):
            continue
        if entradas[id][2] != digest:
            pendente = True
            continue
        if trabalho or entrada["estado"] == "revisada_edicao_trabalho":
            visiveis[id] = entrada

    resultados = []
    for id, entrada in sorted(visiveis.items(), key=lambda par: (par[1]["ordem"], par[0])):
        resumo = {k: v for k, v in entrada.items() if not k.startswith("_")}
        if tipo == "retomada":
            rel = entrada.get("_relacao")
            if consulta not in visiveis:
                continue
            if id != consulta:
                resumo["retomada"] = rel
        if tipo == "termo":
            if consulta in entrada["termos"]:
                resumo["motivo"] = f"Passagem vinculada à decisão {consulta}. Conferir no contexto."
            else:
                resumo["motivo"] = f"Forma atual, variante ou anterior de {consulta}. Verificar possível homônimo."
        for campo in ("original", "intermediaria", "traducao", "contexto", "interlocutor", "cena", "referencia"):
            if resumo[campo] and len(resumo[campo]) > 240:
                resumo[campo] = resumo[campo][:237] + "…"
        resultados.append(resumo)
        if len(resultados) == limite:
            break
    return {"schema": 1, "obra": obra, "versao": versao, "ate": ate, "inclui_futuro": futuro, "resultados": resultados,
            "atualizar_indice": pendente}

def avisos_indice(dados, raiz):
    """Confronta a memória com o texto e o SQLite sem reconstruir o índice."""
    entradas, _, _ = _segmentos(dados, raiz)
    caminho = caminho_registro(raiz, INDICE)
    existentes = {}
    if caminho.exists():
        with _conexao(caminho, leitura=True) as db:
            existentes = dict(db.execute("SELECT id, digest FROM segmentos"))
    for chave, (entrada, _, digest) in entradas.items():
        avisos = list(entrada["avisos"])
        if existentes.pop(chave, None) != digest:
            avisos.append("indice_desatualizado")
        if avisos:
            yield entrada["unidade"], chave, avisos
    if existentes:
        yield "geral", INDICE, ["segmentos_removidos"]
