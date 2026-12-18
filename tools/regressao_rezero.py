"""Prepara leituras cegas e apura notas externas. Nunca traduz nem aprova capítulos."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from random import SystemRandom
import re
from statistics import mean
import string
import sys


CAPITULOS = ("18", "47")
PESOS = {"fidelidade": 25, "naturalidade": 15, "vozes": 15, "impacto": 10,
         "terminologia": 10, "fluidez": 10, "nuances": 15}


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def objeto_unico(pares):
    exigir(len(pares) == len(dict(pares)), "Campo repetido no JSON.")
    return dict(pares)


def ler(arquivo):
    return json.loads(arquivo.read_text("utf-8-sig"), object_pairs_hook=objeto_unico)


def blocos(arquivo):
    linhas = [s.strip() for s in arquivo.read_text("utf-8-sig").splitlines() if s.strip()]
    exigir(linhas, f"Arquivo vazio em {arquivo}")
    return linhas


def resumo(linhas):
    texto = "\n".join(linhas) + "\n"
    return dict(sha256=sha256(texto.encode()).hexdigest(), blocos=len(linhas),
                divisoes=[i for i, s in enumerate(linhas, 1) if s.startswith("※")],
                falas=sum(bool(re.match(r"^.{1,45}?: \[", s)) for s in linhas))


def selecionar(extras):
    """Mantém o par permanente e admite capítulos adicionais do mesmo arco."""
    exigir(isinstance(extras, (list, tuple)) and
           all(isinstance(n, str) and re.fullmatch(r"[0-9]{2}", n) and n != "00"
               for n in extras), "Use dois dígitos por capítulo extra, de 01 a 99.")
    todos = (*CAPITULOS, *extras)
    exigir(len(todos) == len(set(todos)), "Capítulo repetido ou já obrigatório.")
    return tuple(sorted(todos))


def acervo(obra, capitulos=CAPITULOS):
    registro = ler(obra / "projeto.json")
    caminhos = {c["id"]: c["arquivo"] for c in registro["capitulos"]}
    resultado = {}
    for n in capitulos:
        arquivo = (obra / caminhos["A02-C" + n]).resolve()
        exigir(arquivo.is_relative_to(obra.resolve()), "Caminho fora da obra.")
        linhas = blocos(arquivo)
        exigir(linhas[0].startswith("**Título") and len(linhas) > 6 and
               linhas[4].startswith("※") and linhas[-1].startswith("※"),
               f"Confira o cabeçalho e as molduras de {arquivo}")
        resultado[n] = [re.sub(r"\[\^\d+\]", "", s) for s in linhas[5:-1] if not s.startswith("[^")]
    return resultado


def preparar(fontes, versoes, destino, obra=None, extras=()):
    """Espera Nj e Ne nas fontes e N.md por versão, incluindo 18 e 47."""
    capitulos = selecionar(extras)
    exigir(2 <= len(versoes) <= 5 and len(dict(versoes)) == len(versoes), "Use de duas a cinco versões distintas.")
    pastas = {nome: Path(pasta).resolve() for nome, pasta in versoes}
    exigir("acervo" not in pastas and len(set(pastas.values())) == len(pastas), "Nome reservado ou pasta repetida.")
    entradas = [fontes, *pastas.values()] + ([obra] if obra else [])
    exigir(not any(destino.resolve().is_relative_to(p.resolve()) for p in entradas),
           "Salve a rodada fora da obra, das fontes e das versões.")
    controle = {"pesos": PESOS, "capitulos": {}}
    if extras:
        controle["extras"] = sorted(extras)
    textos = {}
    referencia = acervo(obra, capitulos) if obra else {}
    for n in capitulos:
        originais = {lang: blocos(fontes / (n + lang)) for lang in ("j", "e")}
        candidatas = {nome: blocos(pasta / (n + ".md")) for nome, pasta in pastas.items()}
        for nome, linhas in candidatas.items():
            exigir(len(linhas) == len(originais["j"]), f"{nome}/{n} precisa de um bloco por linha do japonês.")
            exigir(resumo(linhas)["divisoes"] == resumo(originais["j"])["divisoes"],
                   f"{nome}/{n} tem divisões diferentes do japonês.")
            exigir(not any(s.startswith(("**Título", "<!--", "[^")) or s in ("[TODO]", "[TBD]") for s in linhas),
                   f"{nome}/{n} contém cabeçalho, nota ou marcador.")
        if referencia:
            candidatas["acervo"] = referencia[n]
        nomes = list(candidatas)
        SystemRandom().shuffle(nomes)
        chave = dict(zip(string.ascii_uppercase, nomes))
        # Em volumes que ignoram caixa, e.txt sobrescreveria a candidata E.txt.
        textos[n] = {"j": originais["j"], "en": originais["e"],
                     **{letra: candidatas[nome] for letra, nome in chave.items()}}
        controle["capitulos"][n] = dict(chave=chave, arquivos={k: resumo(t) for k, t in textos[n].items()})
    destino.mkdir(parents=True, exist_ok=False)
    for n, arquivos in textos.items():
        (destino / n).mkdir()
        for letra, linhas in arquivos.items():
            (destino / n / f"{letra}.txt").write_bytes(("\n".join(linhas) + "\n").encode())
    (destino / "controle.json").write_text(json.dumps(controle, ensure_ascii=False, indent=2) + "\n", "utf8")


def apurar(rodada):
    controle = ler(rodada / "controle.json")
    capitulos = selecionar(controle.get("extras", []))
    exigir(controle["pesos"] == PESOS and set(controle["capitulos"]) == set(capitulos), "Protocolo incompatível.")
    notas = {}
    for n in capitulos:
        pasta = rodada / n
        cap = controle["capitulos"][n]
        chave = cap["chave"]
        exigir(2 <= len(chave) <= 6 and set(chave) == set(string.ascii_uppercase[:len(chave)])
               and len(set(chave.values())) == len(chave), "Chave inválida.")
        # Rodadas anteriores identificavam a intermediária com a letra minúscula e.
        exigir(any(set(cap["arquivos"]) == set(chave) | {"j", idioma}
                   for idioma in ("en", "e")), "Faltam arquivos na chave.")
        for letra, dados in cap["arquivos"].items():
            arquivo = pasta / f"{letra}.txt"
            exigir(sha256(arquivo.read_bytes()).hexdigest() == dados["sha256"], f"Texto alterado em {arquivo}")
        for i in (1, 2):
            arquivo = pasta / f"juri{i}.json"
            avaliacoes = ler(arquivo)
            exigir(set(avaliacoes) == set(chave), f"Versões incompletas em {arquivo}")
            blocos(pasta / f"juri{i}.md")
            for letra, valores in avaliacoes.items():
                exigir(isinstance(valores, list) and len(valores) == len(PESOS) and
                       all(type(v) in (float, int) and 0 <= v <= 10 and math.isfinite(v)
                           and round(v, 1) == v for v in valores), f"Notas inválidas em {arquivo}, versão {letra}")
                notas.setdefault(chave[letra], {}).setdefault(n, []).append(valores)

    def ponderada(valores):
        return sum(v * p for v, p in zip(valores, PESOS.values())) / 100

    resultados = {}
    for nome, caps in sorted(notas.items()):
        exigir(set(caps) == set(capitulos), f"Versão incompleta {nome}")
        linhas = [linha for par in caps.values() for linha in par]
        resultados[nome] = dict(
            media=round(mean(map(ponderada, linhas)), 6),
            capitulos={n: round(mean(map(ponderada, par)), 6) for n, par in caps.items()},
            leituras={n: [round(ponderada(v), 6) for v in par] for n, par in caps.items()},
            criterios={k: round(mean(coluna), 6) for k, coluna in zip(PESOS, zip(*linhas))})
    return resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modos = parser.add_subparsers(dest="acao", required=True)
    criar = modos.add_parser("preparar")
    criar.add_argument("--fontes", type=Path, required=True)
    criar.add_argument("--versao", action="append", nargs=2, required=True, metavar=("NOME", "PASTA"))
    criar.add_argument("--acervo", type=Path, help="raiz opcional da obra para incluir o texto existente")
    criar.add_argument("--extra", action="append", default=[], metavar="NN",
                       help="capítulo adicional do arco 2, repetível. 18 e 47 são obrigatórios")
    criar.add_argument("--saida", type=Path, required=True, help="nova pasta local fora dos repositórios")
    calcular = modos.add_parser("apurar")
    calcular.add_argument("rodada", type=Path)
    args = parser.parse_args()
    try:
        if args.acao == "preparar":
            preparar(args.fontes, args.versao, args.saida, args.acervo, args.extra)
            print("Cópias preparadas. Entregue somente a subpasta do capítulo a cada leitor.")
        else:
            print(json.dumps(apurar(args.rodada), ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
