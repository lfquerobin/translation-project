"""Resume sessões opcionais sem sobreposição, sem coletar telemetria."""

import argparse
from collections import defaultdict
from decimal import Decimal
import json
import math
from pathlib import Path
import re


METODOS = {"direta", "completa", "seletiva", "dirigida", "especialistas"}
CONTAGENS = ("palavras", "aprovadas", "aceitas", "rejeitadas", "danos")
MEDIDORES = ("segundos", "segundos_humanos", "tokens", "custo")
OBRIGATORIOS = {"id", "unidade", "metodo", "estado", *CONTAGENS}


def exigir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)


def sem_duplicatas(pares):
    obj = dict(pares)
    exigir(len(obj) == len(pares), "Chave JSON duplicada")
    return obj


def validar(dados):
    exigir(isinstance(dados, dict) and set(dados) <= {"schema", "moeda", "sessoes"}
          and type(dados.get("schema")) is int and dados["schema"] == 1, "Esperado schema 1")
    moeda = dados.get("moeda")
    exigir(moeda is None or isinstance(moeda, str) and re.fullmatch("[A-Z]{3}", moeda),
          "Moeda inválida")
    sessoes = dados.get("sessoes")
    exigir(isinstance(sessoes, list) and sessoes, "Informe registros de sessões")
    vistos = set()
    for linha in sessoes:
        exigir(isinstance(linha, dict) and OBRIGATORIOS <= set(linha) <= OBRIGATORIOS.union(MEDIDORES),
              "Campos de sessão inválidos")
        for campo in ("id", "unidade", "metodo", "estado"):
            valor = linha[campo]
            exigir(isinstance(valor, str) and valor and valor == valor.strip(), "Identificador inválido")
        exigir(linha["id"] not in vistos, "Sessão duplicada")
        vistos.add(linha["id"])
        exigir(linha["metodo"] in METODOS and linha["estado"] in ("concluida", "interrompida"),
              "Método ou estado inválido")
        for campo in CONTAGENS + MEDIDORES:
            valor = linha.get(campo)
            if campo in MEDIDORES and valor is None:
                continue
            if campo in CONTAGENS or campo == "tokens":
                exigir(type(valor) is int and valor >= 0, "Informe uma contagem não negativa")
            else:
                exigir(type(valor) in (int, Decimal) and math.isfinite(valor) and valor >= 0,
                      "Medição inválida")
        exigir(linha["aprovadas"] <= linha["palavras"], "Palavras aprovadas excedem o total")
        exigir(linha.get("custo") is None or moeda, "Custo exige moeda")
    return sessoes


def numero(valor):
    resultado = float(valor)
    exigir(math.isfinite(resultado) and (resultado or not valor), "Medição fora da faixa numérica")
    return resultado


def totais(linhas):
    saida = {k: sum(linha[k] for linha in linhas) for k in CONTAGENS}
    saida["sessoes"] = len(linhas)
    saida["interrompidas"] = sum(linha["estado"] == "interrompida" for linha in linhas)
    taxas = {}
    for campo in MEDIDORES:
        # Uma leitura ausente não equivale a um zero medido.
        if any(linha.get(campo) is None for linha in linhas):
            continue
        total = sum(linha[campo] for linha in linhas)
        saida[campo] = total if type(total) is int else numero(total)
        if saida["aprovadas"] and not saida["interrompidas"]:
            taxas[campo] = numero(Decimal(total) * 1000 / saida["aprovadas"])
    if taxas:
        saida["por_mil"] = taxas
    return saida


def resumir(caminho):
    dados = json.loads(caminho.read_text(encoding="utf-8-sig"), parse_float=Decimal,
                      object_pairs_hook=sem_duplicatas)
    unidades = defaultdict(list)
    metodos = defaultdict(list)
    for linha in validar(dados):
        unidades[linha["unidade"], linha["metodo"]].append(linha)
        metodos[linha["metodo"]].append(linha)
    return dict(schema=1, moeda=dados.get("moeda"),
                por_unidade=[dict(unidade=u, metodo=m, **totais(unidades[u, m]))
                             for u, m in sorted(unidades)],
                por_metodo=[dict(metodo=m, **totais(metodos[m])) for m in sorted(metodos)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path, help="Arquivo JSON local de sessões")
    args = parser.parse_args()
    try:
        resultado = resumir(args.arquivo)
        print(json.dumps(resultado, indent=2, allow_nan=False))
    except (ValueError, ArithmeticError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
