"""Extração local de blocos de HTML e comparação sem armazenar a prosa."""
from difflib import SequenceMatcher
from hashlib import sha256
from html.parser import HTMLParser
from http.client import HTTPException


class Blocos(HTMLParser):
    vazios = set("area base br col embed hr img input link meta param source track wbr".split())
    limites = set("p li div section article tr td th h1 h2 h3 h4 h5 h6 blockquote pre".split())

    def __init__(self, classes):
        super().__init__()
        self.classes = classes
        self.pilha = []
        self.blocos = []
        self.partes = []
        self.fim = False
        self.truncado = False

    def separar(self):
        linha = " ".join("".join(self.partes).split())
        if linha:
            self.blocos.append(linha)
        self.partes.clear()

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        classes = set((atributos.get("class") or "").split())
        ativo, oculto = self.pilha[-1][1:] if self.pilha else (False, False)
        oculto = oculto or tag in {"script", "style", "nav", "noscript", "template"} or bool(
            classes & {"navigation", "sharedaddy", "post-navigation", "wp-block-buttons"})
        ativo = ativo or bool(self.classes & classes)
        if ativo and not oculto:
            if tag in self.limites or tag in ("br", "hr"):
                self.separar()
            if tag == "hr":
                self.blocos.append("<hr>")
            if tag == "br" and self.blocos and self.blocos[-1] != "<br>":
                self.blocos.append("<br>")
        if tag not in self.vazios:
            self.pilha.append((tag, ativo, oculto))

    def handle_endtag(self, tag):
        if tag == "html":
            self.fim = True
        for i in reversed(range(len(self.pilha))):
            nome, ativo, oculto = self.pilha[i]
            if nome == tag:
                if any(a for _, a, _ in self.pilha[i+1:]) and not ativo:
                    self.truncado = True
                if ativo and not oculto and tag in self.limites:
                    self.separar()
                del self.pilha[i:]
                break

    def handle_data(self, data):
        if self.pilha and self.pilha[-1][1:] == (True, False):
            self.partes.append(data)


def extrair(html, classes):
    leitor = Blocos(set(classes))
    leitor.feed(html.decode("utf8"))
    leitor.close()
    if not leitor.fim or leitor.truncado or any(a for _, a, _ in leitor.pilha) or not leitor.blocos:
        raise ValueError("HTML ou região de leitura incompleta")
    return leitor.blocos


def medir(blocos):
    return {"sha256": sha256("\n".join(blocos).encode()).hexdigest(),
            "blocos": [sha256(b.encode()).hexdigest() for b in blocos]}


def comparar(anterior, atual):
    if not anterior:
        return "primeira", []
    a, b = anterior["blocos"], atual["blocos"]
    if a == b:
        return "identica", []
    if len(b) < len(a) * .8 or (len(b) < len(a) and b == a[:len(b)]):
        return "incompleta", []
    diferencas = [{"tipo": op, "antes": [i+1, j] if j > i else [],
                   "agora": [k+1, l] if l > k else []}
                  for op, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                  if op != "equal"]
    return "mudanca", diferencas

def consultar(baixar, url, classes, anterior, *, minimo=1, caracteres=1):
    try:
        html = baixar(url)
        blocos = extrair(html, classes)
        if sum(map(len, blocos)) < caracteres or len(blocos) < minimo:
            raise ValueError("Texto insuficiente para estabelecer a referência")
    except (OSError, HTTPException) as exc:
        return dict(estado="indisponivel", erro=str(exc)), None, None
    except ValueError as exc:
        return dict(estado="incompleta", erro=str(exc)), None, None
    atual = medir(blocos)
    estado, mudancas = comparar(anterior, atual)
    return dict(estado=estado, sha256=atual["sha256"], total=len(blocos), passagens=mudancas), html, blocos


def divergencia_cotejo(unidade, papel, ultima, validar_medicao):
    """A base local pode ter sido promovida depois da revisão registrada."""
    from .roteiro import eventos_atuais

    if ultima.get("estado") not in ("primeira", "identica", "mudanca"):
        return None
    uid = unidade["id"]
    if papel in ("original", "intermediaria"):
        evento = eventos_atuais(unidade).get(f"fidelidade_{papel}", {})
        fonte = evento.get("fonte") or {}
        medida = fonte.get("medicao")
        if not medida or fonte.get("papel") != papel:
            return None
        url = unidade["fontes"][papel]["referencia"]
        try:
            anterior = validar_medicao(medida, uid, url)
            atual = validar_medicao(ultima, uid, url)
        except ValueError:
            return None  # Outra URL, unidade, método ou captura sem dados comparáveis.
        if atual >= anterior and ultima["sha256"] != medida["sha256"]:
            return (f"{papel} · {url} · cotejo {evento['id']} · captura {medida['data']} "
                    f"{medida['sha256']} · consulta {ultima['data']} {ultima['sha256']}")
    return None
