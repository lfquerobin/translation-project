"""Lembretes de leitura e conferência documental das etapas já existentes."""
import re
import unicodedata


PASSAGENS = (
    ("Preparação", "Confira edição, fontes, transição, glossário, vozes e pendências pertinentes. "
     "Na retradução independente, use apenas registros anteriores e preserve a proposta antes de abrir a versão anterior.", ()),
    ("Leitura integral", "Leia o original e a intermediária disponível por inteiro. Observe efeitos que dependem da cena completa. Em revisão, leia também o português salvo. Na retradução independente, preserve a nova versão antes de consultar a anterior.",
     ("fidelidade_original", "fidelidade_intermediaria")),
    ("Redação", "Preserve sentido, ambiguidades, ritmo, voz e efeito literário. Em revisão, justifique as mudanças.", ()),
    ("Fidelidade", "Recoteje cada fonte separadamente. Confira agentes, negações, intensidade, causalidade, imagens e perspectiva. "
     "Nas condições, confira o que depende de quê e se a hipótese ainda é possível. "
     "Antes da próxima pista, confira as leituras possíveis no original, depois na intermediária e no português. Revise sujeito, artigo e concordância.",
     ("fidelidade_original", "fidelidade_intermediaria")),
    ("Cobertura", "Confira ordem, limites das cenas, separadores, notas e imagens. Alinhe cada frase, verso e rubrica.",
     ("cobertura", "notas", "imagens")),
    ("Falantes", "Confira interrupções, pensamentos e rótulos. Separe anonimato de dúvida editorial.",
     ("falantes",)),
    ("Vozes", "Distinga o interlocutor de quem é mencionado. Compare tratamento, ritmo, emoção e ironia conforme a relação e a presença de terceiros.", ("naturalidade",)),
    ("Naturalidade", "Releia o português continuamente sem as fontes à vista. Ouça pausas e interrupções antes de suavizar uma expressão incomum. "
     "Teste a ordem das orações condicionais na voz da personagem. Compare as variações do refrão no mesmo andamento.", ("naturalidade",)),
    ("Continuidade", "Confira termos e retomadas pelo conhecimento de cada personagem. Releia a preparação e o desfecho das piadas e dos jogos de palavras. "
     "Teste a fala com e sem a réplica. Distinga o que a personagem lembra do que só o leitor reconhece. Registre a explicação só na unidade da revelação. "
     "Em teste cego, só abra o glossário completo e as pendências do alvo após a fase cega.", ()),
    ("Finalização", "Recoteje alterações, reabra o arquivo e confira título, créditos, nome e marcações. "
     "Registre evidências, regenere as vistas, valide e confira a aprovação antes da entrega.", ("formato",)),
)


def checklist(guias=("AGENTS.md", "LINKS.md"), instrucoes=None):
    instrucoes = instrucoes or {}
    return dict(
        orientacao="Confira cada item nas instruções vigentes. As etapas associadas não atestam "
                   "automaticamente a execução das dez passagens.",
        guias=list(guias),
        passagens=[dict(numero=i, nome=nome, conferir=instrucoes.get(nome, acao), etapas=etapas)
                   for i, (nome, acao, etapas) in enumerate(PASSAGENS, 1)])


# Um rótulo de etapa e uma confirmação, mesmo juntos, não descrevem a leitura.
# Aceitar observações concretas breves. A suficiência literária requer leitura.
MARCADORES = frozenset("""
    a o as os de do da dos das em e no na nos nas com por para que está esta foi foram
    n preencher todo toda todos todas tudo tbd teste pendente inaplicável inaplicavel
    ok sim feito feita conferido conferida conferi concluída concluida concluído concluido
    revisado revisada revisei aprovado aprovada verificado verificada verifiquei
    realizado realizada validado validada chequei certo certa correto correta bem normal
    conferidos conferidas revisados revisadas verificados verificadas aprovados aprovadas
    corretos corretas cotejado cotejada cotejei lido lida li
    revisão revisao conferência conferencia verificação verificacao validação validacao
    etapa etapas integral completa completo formato naturalidade falantes fidelidade
    original intermediária intermediaria cotejo leitura releitura tradução traducao
    japonês japones inglês ingles português portugues brasileiro jp ja en pt br
    idioma idiomas fonte fontes diálogo dialogo diálogos dialogos fala falas cabeçalho cabecalho
    sem nenhum nenhuma nada problema problemas erro erros ressalva ressalvas
    pendência pendências pendencia pendencias observações observacoes ajustes alterações
""".split())


def palavras(texto):
    return tuple(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", texto.casefold())))


def informativa(texto):
    # Uma medição automática identifica a versão, sem comprovar o cotejo.
    if texto.strip().casefold().startswith("medição da página no cotejo, método "):
        return False
    sem_referencias = re.sub(r"https?://\S+|\b[0-9a-f]{64}\b|\bsha-?256\b", "", texto, flags=re.I)
    tokens = palavras(sem_referencias)
    # A ausência de diálogo é uma observação concreta em trechos narrativos.
    if tokens in {("sem", "falas"), ("sem", "diálogos"), ("sem", "dialogos")}:
        return True
    return any(t not in MARCADORES and not t.isdecimal() for t in tokens)


def eventos_atuais(capitulo):
    # A ordem de inclusão prevalece mesmo quando duas revisões têm a mesma data.
    return {e["etapa"]: e for e in capitulo.get("historico", [])}


def lacunas(capitulo, estado):
    eventos = eventos_atuais(capitulo)
    falhas = []
    vistas = {}
    for etapa, revisao in estado["revisoes"].items():
        if revisao["estado"] in ("concluida", "inaplicavel", "parcial"):
            evento = eventos[etapa]
            if evento["id"] != revisao["evento"]:
                raise ValueError(f"Evento divergente em {capitulo['id']} · {etapa}")
            if not documentado(evento):
                falhas.append(etapa)
            elif revisao["estado"] == "concluida":
                # Reordenar uma lista ou acrescentar um “OK” não distingue as etapas.
                chave = frozenset(palavras(e) for e in evento["evidencias"] if informativa(e))
                if chave in vistas:
                    falhas.extend((vistas[chave], etapa))
                else:
                    vistas[chave] = etapa
    for tipo, situacao in estado["inspecoes"].items():
        if situacao in ("concluida", "inaplicavel") and not documentado(capitulo[tipo]):
            falhas.append(tipo)
    return list(dict.fromkeys(falhas))


def documentado(registro):
    if registro["estado"] == "inaplicavel":
        return informativa(registro.get("motivo", ""))
    return any(informativa(e) for e in registro.get("evidencias", []))


def pendentes(estado):
    etapas = {k: v["estado"] for k, v in estado["revisoes"].items()}
    etapas.update(estado["inspecoes"], cobertura=estado["cobertura"])
    abertas = [k for k, v in etapas.items() if v not in ("concluida", "inaplicavel", "integral")]
    return list(dict.fromkeys(abertas + estado["lacunas_evidencias"] + estado.get("etapas_locais_abertas", [])))


def aprovada(estado, papeis=()):
    """A obra pode exigir cotejos adicionais à edição de trabalho."""
    return (estado["estado"] == "revisada_edicao_trabalho"
            and not estado.get("etapas_locais_abertas")
            and not estado["lacunas_evidencias"]
            and not estado["erros_estrutura"]
            and all(estado["revisoes"][f"fidelidade_{papel}"]["estado"] == "concluida"
                    for papel in papeis))
