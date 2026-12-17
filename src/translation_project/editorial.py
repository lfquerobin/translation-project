"""Registros opcionais de glossário e vozes, com alertas contextuais."""

from dataclasses import asdict
import re
import unicodedata

from .arquivos import ler_json
from .epub import caminho_registro
from .markdown import visivel
from .registro import indice_unico, lista, objeto, texto
from .verificador_epub import Achado


ESTADOS_TERMO = {"obrigatorio", "preferencia", "alternativa_contextual", "em_investigacao", "proposto", "revogado"}
ATIVOS = {"obrigatorio", "preferencia", "alternativa_contextual"}
CITACAO = re.compile(r'“[^”]*”|«[^»]*»|"[^"]*"|「[^」]*」|『[^』]*』')


def _normalizar(valor):
    return unicodedata.normalize("NFC", valor)


def _textos(valor, campo):
    return [texto(item, campo) for item in lista(valor, campo)]


def abrir_editorial(dados, raiz, chave):
    arquivo = dados.get("convencoes", {}).get(chave)
    if arquivo is None:
        return None
    registro = objeto(ler_json(caminho_registro(raiz, texto(arquivo, chave))), chave)
    if type(registro.get("schema")) is not int or registro["schema"] != 1:
        raise ValueError(f"Schema inválido em {chave}. Use schema 1.")
    return registro


def _escopo(item, campo):
    escopo = objeto(item.get("escopo", {}), campo)
    inicio, fim = escopo.get("inicio"), escopo.get("fim")
    if any(v is not None and (type(v) is not int or v < 1) for v in (inicio, fim)):
        raise ValueError(f"Ordem narrativa inválida em {campo}.")
    if inicio is not None and fim is not None and inicio > fim:
        raise ValueError(f"Intervalo invertido em {campo}.")
    return inicio, fim


def _variantes(regra, campo):
    formas = []
    for entrada in lista(regra.get(campo, []), campo):
        if isinstance(entrada, str):
            formas.append(texto(entrada, campo))
        else:
            entrada = objeto(entrada, campo)
            formas.append(texto(entrada.get("forma"), campo))
            formas.extend(_textos(entrada.get("flexoes", []), "flexoes"))
    return formas


def validar_glossario(registro):
    termos = indice_unico(registro.get("termos"), "termos")
    for id_termo, termo in termos.items():
        for chave in ("original", "idioma", "traducao"):
            texto(termo.get(chave), f"{id_termo}.{chave}")
        if termo.get("estado") not in ESTADOS_TERMO:
            raise ValueError(f"Estado inválido em {id_termo}.")
        _escopo(termo, id_termo)
        if (termo["estado"] == "alternativa_contextual" and not
                any(termo.get(chave) for chave in ("contexto_busca", "excluir_contexto", "escopo", "edicao"))):
            raise ValueError(f"Informe o contexto ou escopo da alternativa {id_termo}.")
        for chave in ("nota", "visivel_apos"):
            if chave in termo:
                texto(termo[chave], f"{id_termo}.{chave}")
        for chave in ("sensivel_caixa", "incluir_citacoes", "indexar"):
            if type(termo.get(chave, False)) is not bool:
                raise ValueError(f"{chave} exige booleano em {id_termo}.")
        for chave in ("referencias", "contexto_busca", "excluir_contexto"):
            _textos(termo.get(chave, []), chave)
        for chave in ("variantes_aceitas", "variantes_alerta"):
            _variantes(termo, chave)
        for evento in lista(termo.get("historico", []), "historico"):
            evento = objeto(evento, "evento do glossário")
            if "forma_anterior" in evento:
                texto(evento["forma_anterior"], "forma_anterior")
    return termos


def validar_vozes(registro, dados):
    vozes = indice_unico(registro.get("vozes"), "vozes")
    unidades = {u["id"]: u for u in dados["unidades"]}
    for id_voz, voz in vozes.items():
        texto(voz.get("nome"), f"{id_voz}.nome")
        if voz.get("tipo") not in {"personagem", "narrativa"}:
            raise ValueError(f"Tipo inválido em {id_voz}.")
        _escopo(voz, id_voz)
        for exemplo in indice_unico(voz.get("exemplos", []), f"{id_voz}.exemplos").values():
            id_unidade = exemplo.get("unidade")
            if id_unidade is not None and id_unidade not in unidades:
                raise ValueError(f"Unidade desconhecida em {id_voz}/{exemplo['id']}.")
            _escopo(exemplo, exemplo["id"])
            if exemplo.get("estado") not in {"confirmada", "hipotese"}:
                raise ValueError(f"Estado de exemplo inválido em {id_voz}/{exemplo['id']}.")
            if exemplo["estado"] == "confirmada":
                for chave in ("referencia", "edicao", "unidade", "original", "traducao"):
                    texto(exemplo.get(chave), f"{id_voz}/{exemplo['id']}.{chave}")
    for item in dados.get("ocorrencias", []):
        id_voz = item.get("voz")
        if id_voz is not None and id_voz not in vozes:
            raise ValueError(f"Voz desconhecida na ocorrência {item['id']}.")
    return vozes


def _padrao(formas, sensivel):
    return _expressao({_normalizar(v) for v in formas}, False, 0 if sensivel else re.I)


def _expressao(formas, sem_espacos, flags=0):
    valores = sorted(formas, key=lambda v: (-len(v), v))
    if not valores:
        return None
    alternativas = "|".join(map(re.escape, valores))
    return re.compile(alternativas if sem_espacos else r"(?<!\w)(?:" + alternativas + r")(?!\w)", flags)


def _aplicavel(termo, unidade, versao):
    inicio, fim = _escopo(termo, termo["id"])
    ordem = unidade["ordem"]
    return (
        (termo.get("edicao") is None or termo["edicao"] == (unidade.get("edicao") or versao))
        and (inicio is None or inicio <= ordem) and (fim is None or ordem <= fim)
    )


def _buscas(registro, termo_id, sem_espacos):
    termos = validar_glossario(registro)
    if termo_id is not None and termo_id not in termos:
        raise ValueError(f"Termo desconhecido: {termo_id}")
    selecionados = [termos[termo_id]] if termo_id else [t for t in termos.values() if t["estado"] in ATIVOS]
    for termo in selecionados:
        def chaves(valores):
            formas = {_normalizar(v) for v in valores}
            return formas if termo.get("sensivel_caixa") else {v.casefold() for v in formas}

        formas = chaves(_variantes(termo, "variantes_alerta"))
        aceitas = chaves([termo["traducao"], *_variantes(termo, "variantes_aceitas")])
        if termo_id:
            formas |= aceitas | chaves(e["forma_anterior"] for e in termo.get("historico", []) if "forma_anterior" in e)
        else:
            formas -= aceitas
        if formas:
            contexto = _expressao(chaves(termo.get("contexto_busca", [])), sem_espacos)
            exclusoes = _expressao(chaves(termo.get("excluir_contexto", [])), sem_espacos)
            yield termo, _expressao(formas, sem_espacos), contexto, exclusoes


def _preparar_linha(linha, citar, sensivel):
    if not citar:
        linha = CITACAO.sub(lambda m: " " * len(m[0]), linha)
    busca = linha if sensivel else linha.casefold()
    # Ao ampliar ß para ss, só início e fim do caractere são limites válidos.
    colunas = None
    if len(busca) != len(linha):
        colunas = {0: 0}
        posicao = 0
        for i, caractere in enumerate(linha, 1):
            posicao += len(caractere.casefold())
            colunas[posicao] = i
    return busca, colunas


def _intervalos(padrao, busca, colunas):
    for resultado in padrao.finditer(busca):
        inicio, fim = resultado.span()
        if colunas is None:
            yield inicio, fim
        elif inicio in colunas and fim in colunas:
            yield colunas[inicio], colunas[fim]


def _ocorrencias_linha(linha, aplicaveis, incluir_citacoes):
    cache = {}
    for regra, padrao, contexto, exclusoes in aplicaveis:
        modo = (incluir_citacoes or regra.get("incluir_citacoes", False), regra.get("sensivel_caixa", False))
        if modo not in cache:
            cache[modo] = _preparar_linha(linha, *modo)
        busca, colunas = cache[modo]
        if contexto and not any(_intervalos(contexto, busca, colunas)):
            continue
        if exclusoes and any(_intervalos(exclusoes, busca, colunas)):
            continue
        for inicio, fim in _intervalos(padrao, busca, colunas):
            yield regra, inicio + 1, linha[inicio:fim]


def _pesquisar(registro, dados, raiz, termo_id, unidade_id, volume, *, explicita, incluir_citacoes=False,
               sem_espacos=False):
    buscas = list(_buscas(registro, termo_id, sem_espacos))
    selecionadas = [u for u in dados["unidades"] if (unidade_id is None or u["id"] == unidade_id)
                    and (volume is None or u.get("volume") == volume)]
    if explicita and not selecionadas:
        raise ValueError("Nenhuma unidade selecionada para a consulta de glossário.")
    versao = dados.get("versao")
    examinadas, ocorrencias = [], []
    for unidade in sorted(selecionadas, key=lambda u: u["ordem"]):
        aplicaveis = [item for item in buscas if _aplicavel(item[0], unidade, versao)]
        if not aplicaveis:
            continue
        caminho = caminho_registro(raiz, unidade["arquivo"])
        if not caminho.is_file():
            if explicita:
                raise ValueError(f"Arquivo ausente para {unidade['id']}: {unidade['arquivo']}")
            continue
        conteudo = caminho.read_text(encoding="utf-8-sig")
        examinadas.append(unidade["id"])
        linhas = visivel(_normalizar(conteudo)).split("\n")
        for n, (original, linha) in enumerate(zip(conteudo.split("\n"), linhas), 1):
            for regra, coluna, forma in _ocorrencias_linha(linha, aplicaveis, incluir_citacoes):
                ocorrencias.append(dict(termo=regra["id"], estado=regra["estado"], forma=forma,
                                        unidade=unidade["id"], arquivo=unidade["arquivo"],
                                        edicao=unidade.get("edicao") or versao, linha=n,
                                        coluna=coluna, contexto=original.strip()))
    return len(selecionadas), examinadas, ocorrencias


def _diagnosticos(ocorrencias, termo_id):
    codigo = "GLOSSARIO_AFETADA" if termo_id else "GLOSSARIO_VARIANTE"
    for item in ocorrencias:
        mensagem = f"{item['termo']} · {item['forma']} · {item['contexto']}"
        yield Achado(codigo, "aviso", item["arquivo"], mensagem, item["unidade"], item["linha"])


def ocorrencias_glossario(registro, dados, raiz, *, termo_id=None, unidade_id=None, volume=None):
    """Na validação geral, o verificador de arquivos já informa as ausências."""
    _, _, ocorrencias = _pesquisar(registro, dados, raiz, termo_id, unidade_id, volume, explicita=False)
    return list(_diagnosticos(ocorrencias, termo_id))


def consultar_glossario(registro, dados, raiz, *, termo_id=None, unidade_id=None, volume=None,
                        incluir_citacoes=False, sem_espacos=False):
    """Consulta explícita com cobertura e posições a partir de 1 no texto NFC."""
    selecionadas, examinadas, ocorrencias = _pesquisar(
        registro, dados, raiz, termo_id, unidade_id, volume, explicita=True,
        incluir_citacoes=incluir_citacoes, sem_espacos=sem_espacos)
    return dict(schema=1, selecionadas=selecionadas, examinadas=examinadas, ocorrencias=ocorrencias,
                diagnosticos=[asdict(d) for d in _diagnosticos(ocorrencias, termo_id)])
