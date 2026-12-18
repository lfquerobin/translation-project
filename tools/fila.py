"""Agrupe achados editoriais registrados sem alterar a obra."""
import argparse
import json
from pathlib import Path


PRIORITY = {"critica": 0, "alta": 1, "media": 2, "baixa": 3}
MANDATORY = {"fonte", "omissao", "revelacao"}
TYPES = MANDATORY | {"falante", "registro", "termo", "quantidade"}
ACTIVE = {"aberta", "reaberta"}
CLOSED = {"resolvida", "descartada"}
FIELDS = {"id", "unidade", "passagem", "tipo", "evidencia", "gravidade", "estado"}


def blocking(item):
    return item["tipo"] in MANDATORY or PRIORITY[item["gravidade"]] <= 1


def priority(item):
    return (not blocking(item), PRIORITY[item["gravidade"]])


def fila(data):
    if (not isinstance(data, dict) or set(data) != {"schema", "eventos"}
            or type(data["schema"]) is not int or data["schema"] != 1
            or not isinstance(data["eventos"], list)):
        raise ValueError("Registro de revisão inválido")
    latest = {}
    for number, item in enumerate(data["eventos"], 1):
        if not isinstance(item, dict):
            raise ValueError(f"Evento inválido {number}")
        state = item.get("estado")
        fields = FIELDS if state == "aberta" else FIELDS | {"justificativa"}
        if (set(item) != fields or any(not isinstance(v, str) or not v.strip() for v in item.values())
                or item["tipo"] not in TYPES or item["gravidade"] not in PRIORITY
                or any(item[k].strip() != item[k] for k in ("id", "unidade"))):
            raise ValueError(f"Evento inválido {number}")
        previous = latest.get(item["id"])
        if previous is None:
            valid = state == "aberta"
        else:
            allowed = CLOSED if previous["estado"] in ACTIVE else {"reaberta"}
            valid = state in allowed and all(previous[k] == item[k] for k in
                                             ("unidade", "tipo", "passagem", "gravidade"))
        if not valid:
            raise ValueError(f"Transição inválida {number}")
        latest[item["id"]] = item

    groups = {}
    for item in latest.values():
        if item["estado"] in ACTIVE:
            groups.setdefault(item["unidade"], []).append(item)
    units = []
    for uid, items in groups.items():
        items.sort(key=lambda row: (priority(row), row["id"]))
        units.append(dict(unidade=uid, achados=items, bloqueios=sum(map(blocking, items))))
    units.sort(key=lambda row: (priority(row["achados"][0]), row["unidade"]))
    return dict(unidades=units, bloqueios=sum(u["bloqueios"] for u in units))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Chave duplicada")
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.arquivo.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        result = fila(data)
    except (OSError, ValueError, RecursionError):
        parser.error("Confira o registro privado e a ordem dos eventos")
    print(json.dumps(result, indent=2))
    return int(result["bloqueios"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
