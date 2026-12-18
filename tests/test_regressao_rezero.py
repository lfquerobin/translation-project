"""Casos sintéticos do protocolo. O acervo real permanece fora do repositório."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.regressao_rezero import CAPITULOS, apurar, ler, preparar


class RegressaoTest(unittest.TestCase):
    def setUp(self):
        area = TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.raiz = Path(area.name)
        self.fontes = self.raiz / "fontes"
        self.fontes.mkdir()
        self.versoes = [(nome, self.raiz / nome) for nome in ("antes", "depois")]
        self.saida = self.raiz / "leitura"
        for nome, pasta in self.versoes:
            pasta.mkdir()
            for n in CAPITULOS:
                (pasta / f"{n}.md").write_text(f"{nome} {n}\n\n※　※\nFim.\n", "utf8")
        for n in CAPITULOS:
            for idioma in ("j", "e"):
                (self.fontes / f"{n}{idioma}").write_text("Início.\n※　※\nFim.", "utf8")

    def rodada(self, extras=()):
        preparar(self.fontes, self.versoes, self.saida, extras=extras)
        for n, cap in ler(self.saida / "controle.json")["capitulos"].items():
            for i in (1, 2):
                prefixo = self.saida / n / f"juri{i}"
                notas = {}
                for letra, nome in cap["chave"].items():
                    self.assertTrue((self.saida / n / (letra + ".txt")).read_text("utf8").startswith(nome))
                    notas[letra] = [8] * 7
                    if nome == "depois" and i == 1 and n == "47":
                        notas[letra][0] = 10
                prefixo.with_suffix(".json").write_text(json.dumps(notas), "utf8")
                prefixo.with_suffix(".md").write_text("Parecer de teste.", "utf8")

    def test_amostra_ampliada_tem_o_mesmo_peso_e_nao_perde_capitulos(self):
        for n in ("22", "23", "27", "29"):
            for idioma in ("j", "e"):
                (self.fontes / f"{n}{idioma}").write_text("Uma cena.", "utf8")
            for nome, pasta in self.versoes:
                (pasta / f"{n}.md").write_text(f"{nome} {n}", "utf8")
        self.rodada(["29", "22", "27", "23"])
        r = apurar(self.saida)["depois"]
        self.assertEqual(list(r["capitulos"]), ["18", "22", "23", "27", "29", "47"])
        self.assertEqual(r["media"], 8.041667)
        arquivo = self.saida / "controle.json"
        dados = ler(arquivo)
        del dados["capitulos"]["29"]
        arquivo.write_text(json.dumps(dados), "utf8")
        with self.assertRaisesRegex(ValueError, "Protocolo"):
            apurar(self.saida)

    def test_extras_invalidos_ou_sem_fonte_nao_criam_copias(self):
        for extras in (["18"], ["22", "22"], ["../"], ["00"], ["2"], [23], ["22"]):
            with self.subTest(extras=extras), self.assertRaises((ValueError, FileNotFoundError)):
                preparar(self.fontes, self.versoes, self.saida, extras=extras)
            self.assertFalse(self.saida.exists())

    def test_apuracao_por_letra_peso_capitulo_e_leitor(self):
        self.rodada()
        r = apurar(self.saida)
        self.assertEqual(r["antes"]["media"], 8)
        self.assertEqual(r["depois"]["leituras"]["47"], [8.5, 8])
        self.assertEqual(r["depois"]["media"], 8.125)
        self.assertEqual(r["depois"]["criterios"]["fidelidade"], 8.5)
        with self.assertRaises(FileExistsError):
            preparar(self.fontes, self.versoes, self.saida)

    def test_rejeita_notas_invalidas_parecer_ausente_e_copia_alterada(self):
        self.rodada()
        pasta = self.saida / "18"
        arquivo = pasta / "juri1.json"
        original = arquivo.read_bytes()
        for valor in (True, 11, 8.55, "9"):
            arquivo.write_text(json.dumps({"A": [valor] * 7, "B": [8] * 7}), "utf8")
            with self.assertRaises(ValueError):
                apurar(self.saida)
        arquivo.write_bytes(original)
        (pasta / "juri2.md").write_bytes(b"")
        with self.assertRaises(ValueError):
            apurar(self.saida)
        (pasta / "A.txt").write_text("Outro texto.", "utf8")
        with self.assertRaisesRegex(ValueError, "alterado"):
            apurar(self.saida)

    def test_falhas_antes_da_gravacao(self):
        for conteudo in ("Um bloco", "※\nDois\nFim", "A\n※\n[TODO]"):
            (self.raiz / "antes/47.md").write_text(conteudo, "utf8")
            with self.assertRaises(ValueError):
                preparar(self.fontes, self.versoes, self.saida)
            self.assertFalse(self.saida.exists())

    def test_cinco_versoes_nao_colidem_com_a_intermediaria(self):
        for nome in ("guia", "skill", "controle"):
            pasta = self.raiz / nome
            pasta.mkdir()
            self.versoes.append((nome, pasta))
            for n in CAPITULOS:
                (pasta / f"{n}.md").write_text(f"{nome} {n}\n※　※\nFim.", "utf8")
        self.rodada()
        for n in CAPITULOS:
            nomes = [p.name.casefold() for p in (self.saida / n).glob("*.txt")]
            self.assertEqual(len(set(nomes)), 7)
            self.assertEqual((self.saida / n / "en.txt").read_bytes(), "Início.\n※　※\nFim.\n".encode())
        self.assertEqual(len(apurar(self.saida)), 5)

    def test_apura_rodada_anterior_com_nome_legado(self):
        self.rodada()
        arquivo = self.saida / "controle.json"
        dados = ler(arquivo)
        for n, cap in dados["capitulos"].items():
            cap["arquivos"]["e"] = cap["arquivos"].pop("en")
            (self.saida / n / "en.txt").rename(self.saida / n / "e.txt")
        arquivo.write_text(json.dumps(dados), "utf8")
        self.assertEqual(len(apurar(self.saida)), 2)

    def test_acervo_com_divisao_diferente_e_nota(self):
        obra = self.raiz / "obra"
        obra.mkdir()
        capitulos = [dict(id="A02-C" + n, arquivo=n + ".md") for n in CAPITULOS]
        (obra / "projeto.json").write_text(json.dumps(dict(capitulos=capitulos)), "utf8")
        for item in capitulos:
            (obra / item["arquivo"]).write_text(
                "**Título**\nLink\nData\nCrédito\n※\nUm.[^1]\nDois.\n[^1]: nota\n※\n", "utf8")
        preparar(self.fontes, self.versoes, self.saida, obra)
        chave = ler(self.saida / "controle.json")["capitulos"]["18"]["chave"]
        letra = next(k for k, v in chave.items() if v == "acervo")
        self.assertEqual((self.saida / "18" / (letra + ".txt")).read_text("utf8"), "Um.\nDois.\n")
