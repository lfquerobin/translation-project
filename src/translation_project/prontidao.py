"""Pré-voo de uma seleção Markdown, sem criar um EPUB."""
import re
from urllib.parse import urlsplit

from .epub import caminho_registro, caminho_local
from .markdown import analisar_links, visivel


def verificar(dados, status, raiz, plano):
    lacunas = []
    for campo in ("titulo", "idioma", "identificador", "autor", "direitos"):
        if not str(plano.get(campo) or "").strip():
            lacunas.append(f"Metadado ausente: {campo}")
    unidades = sorted(dados["unidades"], key=lambda u: u["ordem"])
    ids = [u["id"] for u in unidades]
    if not ids or len(ids) != len(set(ids)) or [u["ordem"] for u in unidades] != list(range(1, len(ids)+1)):
        lacunas.append("Ordem de leitura vazia, repetida ou com lacuna")
    if plano.get("sumario") != ids:
        lacunas.append("Sumário ausente ou divergente da ordem cadastrada")
    estados = {u["id"]: u for u in status["unidades"]}
    sumario = []
    for u in unidades:
        uid = u["id"]
        e = estados[uid]
        titulo = u.get("titulo", "").strip()
        sumario.append(dict(id=uid, titulo=titulo, arquivo=u["arquivo"]))
        if not e.get("aprovada_obra", e["estado"] == "revisada_edicao_trabalho"):
            lacunas.append(f"{uid} · revisão pendente")
        for tipo, estado in e["inspecoes"].items():
            if estado not in ("concluida", "inaplicavel"):
                lacunas.append(f"{uid} · conferir {tipo}")
        arquivo = caminho_registro(raiz, u["arquivo"])
        if not arquivo.is_file():
            lacunas.append(f"{uid} · arquivo ausente")
            continue
        corpo = arquivo.read_text("utf-8-sig")
        if not titulo or titulo not in corpo.partition("\n")[0]:
            lacunas.append(f"{uid} · título ausente ou divergente")
        corpo = visivel(corpo)
        notas = re.findall(r"^\[\^([^\]]+)\]:", corpo, re.M)
        chamadas = re.findall(r"\[\^([^\]]+)\](?!:)", corpo)
        if set(notas) != set(chamadas) or len(notas) != len(set(notas)):
            lacunas.append(f"{uid} · conferir chamadas e definições de notas")
        for link in analisar_links(corpo, html=True):
            if not link.imagem:
                continue
            destino = link.destino
            uri = urlsplit(destino)
            if uri.scheme or uri.netloc:
                lacunas.append(f"{uid} · imagem externa sem recurso local: {destino}")
                continue
            try:
                existe = caminho_local(raiz, arquivo.parent, uri.path).is_file()
            except ValueError:
                existe = False
            if not existe or corpo[link.inicio:link.fim].startswith("![]"):
                lacunas.append(f"{uid} · conferir imagem e texto alternativo: {destino}")
    return {"sumario_proposto": sumario, "lacunas": lacunas}
